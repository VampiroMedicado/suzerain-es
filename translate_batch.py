"""Traducción completa de Suzerain con Claude Haiku 5.5 y la Message Batches API (50 % más barata).

Cada conversación se traduce de a bloques. Un lote ("ronda") lleva el bloque siguiente de TODAS
las conversaciones a la vez; así cada pedido recibe como memoria las últimas líneas ya traducidas
del bloque anterior. Una ronda suele tardar de minutos a una hora; el juego entero son ~40 rondas.

Preparación (PowerShell, desde esta carpeta):
    pip install anthropic UnityPy
    python extract.py                      # genera corpus.json (una sola vez)
    ant auth login                         # o:  $env:ANTHROPIC_API_KEY = "sk-ant-..."

Uso:
    python translate_batch.py estimar                 # cuántos pedidos, rondas y costo aproximado
    python translate_batch.py auto --limite 5         # prueba barata: solo las 5 primeras conversaciones
    python translate_batch.py auto                    # todo; se puede cortar (Ctrl+C) y retomar
    python translate_batch.py estado                  # progreso y costo acumulado
    python translate_batch.py exportar                # translation_es.json + revision.csv

Opciones: --esfuerzo low|medium|high (por defecto low), --limite N (muestra de N conversaciones
          medianas de las tres campañas), --escena "Dinner", --solo dialogos|textos,
          --espera SEG (cada cuánto consulta el lote en "auto", por defecto 60).
Comandos sueltos (lo que hace "auto" por pasos): enviar, recibir. 'reintentar' libera tramos bloqueados.
"""
import argparse
import collections
import csv
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(HERE, *a)

MODEL = "claude-haiku-5-5"
CHUNK = 30            # líneas por pedido
CHUNK_WORDS = 1500    # o menos líneas si el bloque supera estas palabras (documentos largos)
MEMORY = 8            # líneas anteriores (original + traducción) como contexto
MAX_RONDAS = 40       # conversaciones más largas se parten en tramos que avanzan en paralelo
MAX_FALLOS = 3        # reintentos de un bloque antes de aceptarlo incompleto
MAX_TOKENS = 16000
# Precios de Haiku 5.5 en Batch (USD por millón de tokens): mitad del precio normal ($0.10 / $0.50)
PRICE = {"input": 0.05, "output": 0.25, "cache_write": 0.0625, "cache_read": 0.005}

GUIDES = {"Sordland": "guide_sordland.md", "Rizia": "guide_rizia.md",
          "StoryPack_Stories_NeutralLens": "guide_neutrallens.md"}
DOC_KIND = {"NewsData": "noticia", "CodexEntryData": "códex/enciclopedia", "ReportData": "informe",
            "DecisionData": "decisión", "JournalEntryData": "diario", "SituationData": "situación",
            "DecreeData": "decreto", "PolicyData": "política de gobierno", "BillData": "proyecto de ley",
            "ConversationData": "título de escena", "TokenStatusEffectData": "efecto de estado"}

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["lines"],
          "properties": {"lines": {"type": "array", "items": {
              "type": "object", "additionalProperties": False, "required": ["id", "menu", "text"],
              "properties": {"id": {"type": "string"}, "menu": {"type": "string"},
                             "text": {"type": "string"}}}}}}

MARKUP = re.compile(r"<[^>]{1,40}>|\{[^}]{1,60}\}")


# ---------------------------------------------------------------- utilidades de archivos

def jload(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def jsave(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def append_jsonl(path, rows):
    with open(path, "a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_translations():
    tr = {}
    if os.path.exists(P("traducciones.jsonl")):
        with open(P("traducciones.jsonl"), encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    r = json.loads(line)
                    tr[r["key"]] = r
    return tr


# ---------------------------------------------------------------- plan (unidades, bloques, tramos)

def build_units(corpus):
    """Unidad = secuencia de líneas con contexto común. Diálogos: una por conversación.
    Textos: una por (tipo de archivo, carpeta), p. ej. todas las noticias de un mismo turno."""
    units = []
    for d in corpus["dialogos"]:
        units.append({"tipo": "dialogo", "pack": d["pack"], "nombre": d["nombre"],
                      "contexto": {"titulo": d["titulo"] or d["nombre"], "subtitulo": d["subtitulo"],
                                   "resumen": d["resumen"]},
                      "lineas": [{"key": l["id"], "speaker": l["speaker"], "title": l["title"],
                                  "menu": l["menu"], "text": l["text"]} for l in d["lineas"]]})
    groups = collections.OrderedDict()
    for t in corpus["textos"]:
        groups.setdefault((t["file"], t["path"], t["pack"]), []).append(t)
    for (fn, path, pack), entries in groups.items():
        lines = []
        for t in entries:
            for c in t["campos"]:
                field = c["ptr"].split(".")[-1]
                lines.append({"key": f"{fn}|{t['id']}|{c['ptr']}",
                              "speaker": f"Documento ({DOC_KIND.get(fn, fn)}; campo {field})",
                              "title": "", "menu": "", "text": c["text"]})
        units.append({"tipo": "texto", "pack": pack,
                      "contexto": {"titulo": f"{DOC_KIND.get(fn, fn)} — {path}", "subtitulo": "", "resumen": ""},
                      "lineas": lines})
    return units


def chunk_unit(lines):
    chunks, cur, words = [], [], 0
    for i, l in enumerate(lines):
        w = len(l["text"].split()) + len(l["menu"].split())
        if cur and (len(cur) >= CHUNK or words + w > CHUNK_WORDS):
            chunks.append(cur)
            cur, words = [], 0
        cur.append(i)
        words += w
    if cur:
        chunks.append(cur)
    return chunks


units_cache = []


def build_plan(corpus):
    units = build_units(corpus)
    units_cache[:] = units
    streams = []
    for ui, u in enumerate(units):
        chunks = chunk_unit(u["lineas"])
        for s in range(0, len(chunks), MAX_RONDAS):
            streams.append({"sid": len(streams), "unit": ui, "tipo": u["tipo"],
                            "chunks": chunks[s:s + MAX_RONDAS]})
    return units, streams


# ---------------------------------------------------------------- armado de pedidos

_guides = {}


def system_for(pack):
    if pack not in _guides:
        comun = open(P("guide_common.md"), encoding="utf-8").read()
        extra = GUIDES.get(pack)
        text = comun + ("\n\n" + open(P(extra), encoding="utf-8").read() if extra else "")
        # cache_control: la guía es idéntica en miles de pedidos; el caché la cobra al 10 %.
        _guides[pack] = [{"type": "text", "text": text, "cache_control": {"type": "ephemeral"}}]
    return _guides[pack]


def user_prompt(unit, chunk, tr):
    lines = unit["lineas"]
    start = chunk[0]
    memory = [{"speaker": l["speaker"], "original": l["text"],
               "traduccion": tr.get(l["key"], {}).get("text", "")}
              for l in lines[max(0, start - MEMORY):start]]
    ctx = unit["contexto"]
    people = collections.OrderedDict()
    for i in chunk:
        l = lines[i]
        if l["speaker"] not in ("Player", "Narrator", "?") and not l["speaker"].startswith("Documento"):
            people[l["speaker"]] = l["title"]
    head = f"Escena: {ctx['titulo']}" + (f" ({ctx['subtitulo']})" if ctx["subtitulo"] else "")
    if ctx["resumen"]:
        head += f"\nNotas del guion (contexto, no se traducen): {ctx['resumen'][:1200]}"
    if people:
        head += "\nPersonajes que hablan en este bloque: " + "; ".join(
            f"{n} ({t})" if t and t != "-" else n for n, t in people.items())
    block = [{"id": f"L{k + 1}", "speaker": lines[i]["speaker"], "menu": lines[i]["menu"], "text": lines[i]["text"]}
             for k, i in enumerate(chunk)]
    block_json = "[\n" + ",\n".join(json.dumps(b, ensure_ascii=False) for b in block) + "\n]"
    mem = (f"Líneas anteriores (solo contexto, NO las devuelvas):\n{json.dumps(memory, ensure_ascii=False)}\n\n"
           if memory else "")
    order = ("en orden de la conversación; puede haber ramas por elecciones del jugador"
             if unit["tipo"] == "dialogo" else "textos independientes del mismo tipo")
    return f"{head}\n\n{mem}Traduce estas líneas ({order}):\n{block_json}"


def request_for(stream, idx, units, tr, effort):
    unit = units[stream["unit"]]
    return {"custom_id": f"s{stream['sid']}-c{idx}",
            "params": {"model": MODEL, "max_tokens": MAX_TOKENS,
                       "system": system_for(unit["pack"]),
                       "output_config": {"effort": effort, "format": {"type": "json_schema", "schema": SCHEMA}},
                       "messages": [{"role": "user", "content": user_prompt(unit, stream["chunks"][idx], tr)}]}}


# ---------------------------------------------------------------- validación

def check_line(src, out):
    issues = []
    if src["text"].count('"') != out["text"].count('"'):
        issues.append("comillas")
    if src["text"].count("*") != out["text"].count("*"):
        issues.append("asteriscos")
    if sorted(MARKUP.findall(src["text"])) != sorted(MARKUP.findall(out["text"])):
        issues.append("etiquetas/variables")
    if src["text"].count("[") != out["text"].count("["):
        issues.append("corchetes")
    if bool(src["menu"]) != bool(out["menu"]):
        issues.append("menu")
    if src["text"].strip() and not out["text"].strip():
        issues.append("vacía")
    return issues


# ---------------------------------------------------------------- estado

def load_state():
    st = jload(P("estado.json"))
    if st is None:
        st = {"next": {}, "fallos": {}, "lote": None, "ronda": 0,
              "uso": {"input": 0, "output": 0, "cache_write": 0, "cache_read": 0}, "costo": 0.0}
    return st


def save_state(st):
    jsave(P("estado.json"), st)


def active_streams(streams, st, args):
    out = []
    for s in streams:
        if args.solo and s["tipo"] != {"dialogos": "dialogo", "textos": "texto"}[args.solo]:
            continue
        if str(s["sid"]) in st.get("bloqueados", {}):
            continue
        if st["next"].get(str(s["sid"]), 0) < len(s["chunks"]):
            out.append(s)
    if args.escena:
        q = args.escena.lower()
        out = [s for s in out if q in (units_cache[s["unit"]]["contexto"]["titulo"] + " "
                                       + units_cache[s["unit"]].get("nombre", "")).lower()]
    if args.limite:
        # Muestra para probar: conversaciones medianas (2 a 6 bloques), alternando campañas.
        tipo = "texto" if args.solo == "textos" else "dialogo"
        by_pack = collections.defaultdict(list)
        for s in streams:
            if s["tipo"] == tipo and 2 <= len(s["chunks"]) <= 6 and s["unit"] not in by_pack[s["tipo"] + units_cache[s["unit"]]["pack"]]:
                by_pack[s["tipo"] + units_cache[s["unit"]]["pack"]].append(s["unit"])
        allowed, lists = [], list(by_pack.values())
        while len(allowed) < args.limite and any(lists):
            for l in lists:
                if l and len(allowed) < args.limite:
                    allowed.append(l.pop(0))
        out = [s for s in out if s["unit"] in allowed]
    return out


# ---------------------------------------------------------------- comandos

def client():
    try:
        import anthropic
    except ImportError:
        sys.exit("Falta el SDK: ejecuta  pip install anthropic")
    return anthropic.Anthropic()


def cmd_estimar(units, streams, st, args):
    act = active_streams(streams, st, args)
    tr = load_translations()
    n_req = sum(len(s["chunks"]) - st["next"].get(str(s["sid"]), 0) for s in act)
    rondas = max((len(s["chunks"]) - st["next"].get(str(s["sid"]), 0) for s in act), default=0)
    sample = [request_for(s, st["next"].get(str(s["sid"]), 0), units, tr, args.esfuerzo) for s in act[:200]]
    words = sum(len(units[s["unit"]]["lineas"][i]["text"].split()) + len(units[s["unit"]]["lineas"][i]["menu"].split())
                for s in act for c in s["chunks"][st["next"].get(str(s["sid"]), 0):] for i in c)
    sys_tok = {p: len(system_for(p)[0]["text"]) / 3.2 for p in GUIDES}
    avg_user = sum(len(r["params"]["messages"][0]["content"]) for r in sample) / max(1, len(sample)) / 3.2
    # Medido en el piloto (esfuerzo low): ~6 tokens de salida por palabra, incluido el razonamiento.
    out_tok = words * 6.2 if args.esfuerzo == "low" else words * 11.7
    in_tok = n_req * avg_user
    cache_tok = n_req * (sum(sys_tok.values()) / len(sys_tok))
    cost_lo = (in_tok * PRICE["input"] + cache_tok * PRICE["cache_read"] + out_tok * PRICE["output"]) / 1e6
    cost_hi = (in_tok * PRICE["input"] + cache_tok * PRICE["input"] + out_tok * PRICE["output"]) / 1e6
    print(f"Pendiente: {len(act)} tramos, {n_req:,} pedidos, {words:,} palabras, ~{rondas} rondas")
    print(f"Costo estimado en Batch (esfuerzo {args.esfuerzo}): ${cost_lo:,.2f} – ${cost_hi:,.2f}"
          f"  (el rango depende de cuánto aproveche el caché de la guía)")


def cmd_enviar(units, streams, st, args):
    if st["lote"]:
        print("Ya hay un lote en curso:", st["lote"], "— usa 'recibir' o 'auto'.")
        return False
    act = active_streams(streams, st, args)
    if not act:
        print("No queda nada pendiente. Usa 'exportar'.")
        return False
    tr = load_translations()
    reqs = [request_for(s, st["next"].get(str(s["sid"]), 0), units, tr, args.esfuerzo) for s in act]
    batch = client().messages.batches.create(requests=reqs)
    st["lote"] = batch.id
    st["ronda"] += 1
    save_state(st)
    print(f"Ronda {st['ronda']}: lote {batch.id} con {len(reqs)} pedidos enviado.")
    return True


def cmd_recibir(units, streams, st, args, quiet=False):
    if not st["lote"]:
        if not quiet:
            print("No hay lote en curso.")
        return "nada"
    c = client()
    b = c.messages.batches.retrieve(st["lote"])
    rc = b.request_counts
    if b.processing_status != "ended":
        if not quiet:
            print(f"Lote {b.id}: {b.processing_status} — en proceso {rc.processing}, listos {rc.succeeded}, "
                  f"errores {rc.errored}")
        return "esperando"
    by_sid = {s["sid"]: s for s in streams}
    new_tr, review, ok, bad, first_err = [], [], 0, 0, None
    for res in c.messages.batches.results(b.id):
        m = re.match(r"s(\d+)-c(\d+)$", res.custom_id)
        sid, idx = int(m.group(1)), int(m.group(2))
        s = by_sid[sid]
        unit = units[s["unit"]]
        chunk = s["chunks"][idx]
        key = str(sid)
        err, out = None, {}
        if res.result.type != "succeeded":
            err = res.result.type
            if res.result.type == "errored":
                err += f": {str(getattr(res.result, 'error', ''))[:300]}"
        else:
            msg = res.result.message
            u = msg.usage
            for k, v in (("input", u.input_tokens), ("output", u.output_tokens),
                         ("cache_write", getattr(u, "cache_creation_input_tokens", 0) or 0),
                         ("cache_read", getattr(u, "cache_read_input_tokens", 0) or 0)):
                st["uso"][k] += v
                st["costo"] += v * PRICE[k] / 1e6
            text = next((blk.text for blk in msg.content if blk.type == "text"), "")
            if msg.stop_reason not in ("end_turn", "stop_sequence"):
                err = f"stop_reason={msg.stop_reason}"
            else:
                try:
                    out = {o["id"]: o for o in json.loads(text)["lines"]}
                except Exception as e:
                    err = f"JSON inválido: {e}"
        missing = [k for k in range(len(chunk)) if f"L{k + 1}" not in out]
        fallos = st["fallos"].get(key, 0)
        if (err or missing) and fallos + 1 < MAX_FALLOS:
            st["fallos"][key] = fallos + 1
            bad += 1
            first_err = first_err or err or f"faltan {len(missing)} líneas"
            continue  # el bloque se repite en la ronda siguiente
        if not out:
            # Sin ninguna línea tras varios intentos: no se avanza; queda bloqueado para 'reintentar'.
            st.setdefault("bloqueados", {})[key] = err
            review.append({"tramo": sid, "bloque": idx, "error": err, "bloqueado": True})
            bad += 1
            continue
        if err or missing:
            review.append({"tramo": sid, "bloque": idx, "error": err or f"faltan {len(missing)} líneas"})
        for k, i in enumerate(chunk):
            src = unit["lineas"][i]
            o = out.get(f"L{k + 1}")
            if not o:
                continue
            o = {"menu": o.get("menu", "") if src["menu"] else "", "text": o.get("text", "")}
            issues = check_line(src, o)
            new_tr.append({"key": src["key"], "menu": o["menu"], "text": o["text"]})
            if issues:
                review.append({"key": src["key"], "problemas": issues, "original": src["text"],
                               "traduccion": o["text"]})
        st["next"][key] = idx + 1
        st["fallos"].pop(key, None)
        ok += 1
    append_jsonl(P("traducciones.jsonl"), new_tr)
    append_jsonl(P("revisar.jsonl"), review)
    st["lote"] = None
    save_state(st)
    print(f"Ronda {st['ronda']} recibida: {ok} bloques OK, {bad} para reintentar, "
          f"{len(review)} avisos en revisar.jsonl · costo acumulado ${st['costo']:.2f}")
    if first_err:
        print("  Primer error:", first_err)
    if bad > max(5, ok):
        print("Más de la mitad de los bloques fallaron: revisa el error antes de seguir (corre 'recibir'/'auto' de nuevo"
              " si fue algo pasajero).")
        return "parar"
    return "listo"


def cmd_auto(units, streams, st, args):
    while True:
        r = cmd_recibir(units, streams, st, args, quiet=True)
        if r == "parar":
            break
        if r == "esperando":
            b = client().messages.batches.retrieve(st["lote"])
            rc = b.request_counts
            print(f"  {time.strftime('%H:%M')} ronda {st['ronda']}: en proceso {rc.processing}, "
                  f"listos {rc.succeeded}, errores {rc.errored}", flush=True)
            time.sleep(args.espera)
            continue
        if not cmd_enviar(units, streams, st, args):
            break
    cmd_estado(units, streams, st, args)


def cmd_estado(units, streams, st, args):
    total = sum(len(s["chunks"]) for s in streams)
    done = sum(min(st["next"].get(str(s["sid"]), 0), len(s["chunks"])) for s in streams)
    tr = load_translations()
    print(f"Bloques traducidos: {done:,}/{total:,} ({done / max(1, total):.1%}) · líneas: {len(tr):,}"
          f" · rondas: {st['ronda']} · lote en curso: {st['lote'] or '—'}")
    if st.get("bloqueados"):
        print(f"Tramos bloqueados por errores: {len(st['bloqueados'])} (ver revisar.jsonl; 'reintentar' los libera)")
    u = st["uso"]
    print(f"Tokens: entrada {u['input']:,} · caché escrito {u['cache_write']:,} · caché leído {u['cache_read']:,}"
          f" · salida {u['output']:,} · costo ≈ ${st['costo']:.2f}")


def cmd_reintentar(units, streams, st, args):
    n = len(st.get("bloqueados", {}))
    st["bloqueados"], st["fallos"] = {}, {}
    save_state(st)
    print(f"{n} tramos liberados; corre 'auto' para seguir.")


def cmd_exportar(units, streams, st, args):
    tr = load_translations()
    out = {"dialogos": {}, "textos": {}}
    with open(P("revision.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["escena", "personaje", "menu_en", "texto_en", "menu_es", "texto_es"])
        for u in units:
            for l in u["lineas"]:
                t = tr.get(l["key"])
                if not t:
                    continue
                (out["dialogos"] if u["tipo"] == "dialogo" else out["textos"])[l["key"]] = \
                    {"menu": t["menu"], "text": t["text"]} if u["tipo"] == "dialogo" else t["text"]
                w.writerow([u["contexto"]["titulo"], l["speaker"], l["menu"], l["text"], t["menu"], t["text"]])
    jsave(P("translation_es.json"), out)
    print(f"translation_es.json: {len(out['dialogos']):,} líneas de diálogo, {len(out['textos']):,} textos."
          f"  revision.csv para revisar en una planilla.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("comando", choices=["estimar", "enviar", "recibir", "auto", "estado", "exportar", "reintentar"])
    ap.add_argument("--esfuerzo", default="low", choices=["low", "medium", "high"])
    ap.add_argument("--limite", type=int, default=0, help="solo las N primeras conversaciones (prueba)")
    ap.add_argument("--solo", choices=["dialogos", "textos"])
    ap.add_argument("--escena", help="solo conversaciones cuyo título contenga este texto")
    ap.add_argument("--espera", type=int, default=60)
    args = ap.parse_args()
    corpus = jload(P("corpus.json"))
    if corpus is None:
        sys.exit("Falta corpus.json: ejecuta primero  python extract.py")
    units, streams = build_plan(corpus)
    st = load_state()
    sig = [len(s["chunks"]) for s in streams]
    if st.get("plan") and st["plan"] != sig:
        sys.exit("corpus.json o los parámetros de bloques cambiaron desde que empezaste; "
                 "renombra estado.json/traducciones.jsonl para empezar de nuevo.")
    st["plan"] = sig
    {"estimar": cmd_estimar, "enviar": cmd_enviar, "recibir": cmd_recibir, "auto": cmd_auto,
     "estado": cmd_estado, "exportar": cmd_exportar, "reintentar": cmd_reintentar}[args.comando](units, streams, st, args)


if __name__ == "__main__":
    main()
