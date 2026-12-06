"""Prioriza qué revisar de la traducción: puntaje por línea según errores detectables y dificultad.

    python difficulty.py [N_por_lote]
      -> revision_prioridad.json   todas las unidades con puntaje > 0, de mayor a menor
      -> revision/lote_001.json…   las unidades a revisar, agrupadas por conversación, en lotes

Errores (peso alto, casi seguro hay que corregir):
  etiquetas/variables distintas ({…}, <…>, [[…]]), números distintos, texto igual al inglés,
  inglés sin traducir, largo desproporcionado, menú vacío, mezcla tú/usted del mismo personaje.
Dificultad (peso medio/bajo, conviene revisar):
  expresiones idiomáticas, registro coloquial (contracciones, insultos), juegos de palabras y
  comillas, versos/canciones, largo de la frase.
"""
import collections
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, n)

TAG = re.compile(r"\{[^}]*\}|<[^>]*>|\[\[[^\]]*\]\]")
NUM = re.compile(r"\d+(?:[.,]\d+)*")
PAL = re.compile(r"[A-Za-zÀ-ÿ']+")
EN_STOP = {"the", "and", "you", "with", "that", "this", "is", "are", "was", "were", "of", "to", "have",
           "has", "what", "your", "will", "would", "it's", "don't", "i'm", "we", "they", "but", "for"}
# Palabras de función en inglés que también existen en español o en nombres propios.
EN_STOP_FALSO = {"a", "no", "me", "he", "son", "solo", "era", "come", "dime"}
IDIOMS = [r"\blike a\b", r"\bas if\b", r"\bthe hell\b", r"\bdamn", r"\bpiece of\b", r"\bon the line\b",
          r"\bcall it\b", r"\bget it\b", r"\bpull(?:ed|ing)? (?:it )?off\b", r"\bbreak a leg\b",
          r"\bfor (?:god|heaven)'?s sake\b", r"\bend of the day\b", r"\bin the dark\b",
          r"\bcut (?:it|that) out\b", r"\bmake (?:it|do)\b", r"\bback(?:ed)? down\b", r"\bgive (?:it|up)\b",
          r"\bkeep (?:it|up|an eye)\b", r"\bbite\b", r"\bblow\b", r"\bcatch\b", r"\bdeal with\b",
          r"\btake (?:it|care|over|a hit)\b", r"\bfigure (?:it )?out\b", r"\bcome on\b", r"\bgo ahead\b",
          r"\bhell\b", r"\bbloody\b", r"\bshit\b", r"\bfuck", r"\bass\b", r"\bbastard", r"\bdrop it\b",
          r"\bsort of\b", r"\bkind of\b", r"\bwhatever\b", r"\bat stake\b", r"\bbottom line\b",
          r"\bfair enough\b", r"\bno way\b", r"\bfor good\b", r"\bon (?:my|your|our) watch\b",
          r"\bcard\w*\b", r"\bball\b", r"\bgame\b", r"\bplay(?:ing)? (?:it|along|the)\b"]
IDIOM_RE = re.compile("|".join(IDIOMS), re.I)
CONTRAC = re.compile(r"\b\w+'(?:s|re|ll|ve|d|t|m)\b|\b(?:gonna|wanna|gotta|ain't|y'all|'em)\b", re.I)
TU = re.compile(r"\b(?:tú|eres|tienes|puedes|quieres|sabes|estás|vienes|crees|hiciste|dijiste|tuyo|tuya|contigo)\b", re.I)
PROPIO = re.compile(r"\b[A-Z][\w'’-]+(?:\s+(?:of|the|and|for|de|del|la)?\s*[A-Z][\w'’-]+)+")
USTED = re.compile(r"\b(?:usted|su merced)\b", re.I)


def norm_tags(s):
    return sorted(t.strip() for t in TAG.findall(s or ""))


def cargar():
    corpus = json.load(open(P("corpus.json"), encoding="utf-8"))
    tr = json.load(open(P("translation_es_final.json"), encoding="utf-8"))
    return corpus, tr


def puntuar(en, es, menu_en="", menu_es="", speaker=""):
    pts, mot = 0.0, []
    if not es:
        return 50, ["vacío"]
    if norm_tags(en) != norm_tags(es):
        # Las variables de texto deben coincidir exactamente; las etiquetas de formato también.
        pts += 40; mot.append("etiquetas/variables distintas")
    if menu_en and norm_tags(menu_en) != norm_tags(menu_es):
        pts += 30; mot.append("etiquetas del menú distintas")
    if menu_en.strip() and not menu_es.strip():
        pts += 40; mot.append("menú vacío")
    nen = [n.replace(",", "").replace(".", "") for n in NUM.findall(TAG.sub("", en))]
    nes = [n.replace(",", "").replace(".", "") for n in NUM.findall(TAG.sub("", es))]
    if sorted(nen) != sorted(nes):
        falta = sorted(set(nen) - set(nes)); sobra = sorted(set(nes) - set(nen))
        pts += 12; mot.append(f"números distintos (-{' '.join(falta[:3])} +{' '.join(sobra[:3])})")
    pen = PAL.findall(TAG.sub("", en))
    # Los nombres propios en inglés que se dejan igual ("Heart of Sordland") no cuentan como restos.
    es_sin_nombres = PROPIO.sub(" ", TAG.sub("", es))
    pes = [w.lower() for w in PAL.findall(es_sin_nombres)]
    if len(pen) >= 4 and es.strip() == en.strip():
        pts += 45; mot.append("sin traducir")
    else:
        restos = [w for w in pes if w in EN_STOP and w not in EN_STOP_FALSO]
        if len(restos) >= 2:
            pts += 30; mot.append("restos en inglés: " + " ".join(sorted(set(restos))[:5]))
    if len(pen) >= 6:
        r = len(es) / max(1, len(en))
        if r < 0.6 or r > 2.0:
            pts += 20; mot.append(f"largo raro ({r:.2f}x)")
    # Dificultad
    idi = IDIOM_RE.findall(en)
    if idi:
        pts += 6 * min(3, len(idi)); mot.append("modismos: " + ", ".join(sorted(set(i.lower() for i in idi))[:4]))
    c = len(CONTRAC.findall(en))
    if c >= 3:
        pts += 3; mot.append("coloquial")
    if TAG.sub("", en).count('"') >= 4 or re.search(r"[‘“]", en):  # citas dentro de la línea
        pts += 3; mot.append("citas/juegos de palabras")
    if en.count("\n") >= 2 and len(pen) < 80:
        pts += 5; mot.append("verso/estructura")
    pts += min(8, math.log2(1 + len(pen)))  # largo: 1 palabra ~1, 30 palabras ~5, 255 ~8
    return round(pts, 1), mot


def main():
    lote_n = int(sys.argv[1]) if len(sys.argv) > 1 else 150
    corpus, tr = cargar()
    out = []
    # Diálogos, por conversación (para chequear tú/usted por personaje)
    for conv in corpus["dialogos"]:
        modo = collections.defaultdict(lambda: [0, 0])
        filas = []
        for ln in conv["lineas"]:
            t = tr["dialogos"].get(ln["id"])
            if not t:
                continue
            p, m = puntuar(ln["text"], t["text"], ln.get("menu", ""), t.get("menu", ""), ln["speaker"])
            if ln["speaker"] not in ("Narrator", "Player", ""):
                modo[ln["speaker"]][0] += len(TU.findall(t["text"]))
                modo[ln["speaker"]][1] += len(USTED.findall(t["text"]))
            filas.append({"tipo": "dialogo", "id": ln["id"], "conv": conv["nombre"], "pack": conv["pack"],
                          "speaker": ln["speaker"], "en": ln["text"], "es": t["text"],
                          "menu_en": ln.get("menu", ""), "menu_es": t.get("menu", ""), "puntaje": p, "motivos": m})
        mezcla = {s for s, (a, b) in modo.items() if a >= 1 and b >= 1}
        for f in filas:
            if f["speaker"] in mezcla and (TU.search(f["es"]) or USTED.search(f["es"])):
                f["puntaje"] += 8; f["motivos"].append("mezcla tú/usted en la conversación")
        out += filas
    # Documentos (las correcciones de "extra" pisan a la tanda principal, como en el parche)
    tr["textos"].update({f"{f}|{i}|{p}": v for f, i, p, v in tr.get("extra", [])})
    for t in corpus["textos"]:
        for c in t["campos"]:
            k = f"{t['file']}|{t['id']}|{c['ptr']}"
            es = tr["textos"].get(k)
            if es is None:
                continue
            p, m = puntuar(c["text"], es)
            out.append({"tipo": "texto", "id": k, "conv": t.get("path", ""), "pack": t.get("pack", ""),
                        "speaker": t["file"], "en": c["text"], "es": es, "puntaje": p, "motivos": m})
    out.sort(key=lambda x: -x["puntaje"])
    json.dump(out, open(P("revision_prioridad.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)

    # Estadística
    errores = [x for x in out if any(not m.startswith(("modismos", "coloquial", "citas", "verso")) for m in x["motivos"])]
    cnt = collections.Counter(m.split(":")[0].split(" (")[0] for x in out for m in x["motivos"])
    print(f"unidades: {len(out):,} · con algún indicio de error: {len(errores):,}")
    for k, v in cnt.most_common():
        print(f"  {v:>7,}  {k}")
    cortes = [80, 60, 40, 30, 20, 15]
    for c in cortes:
        print(f"  puntaje >= {c}: {sum(1 for x in out if x['puntaje'] >= c):,}")

    # Lotes: lo que pasa el umbral, agrupado por conversación para revisar con contexto
    umbral = float(os.environ.get("UMBRAL", 20))
    sel = [x for x in out if x["puntaje"] >= umbral]
    sel.sort(key=lambda x: (x["pack"], x["conv"]))
    os.makedirs(P("revision"), exist_ok=True)
    for f in os.listdir(P("revision")):
        if f.startswith("lote_"):
            os.remove(os.path.join(P("revision"), f))
    for i in range(0, len(sel), lote_n):
        json.dump(sel[i:i + lote_n], open(P(f"revision/lote_{i // lote_n + 1:03d}.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    print(f"{len(sel):,} unidades con puntaje >= {umbral} en {math.ceil(len(sel) / lote_n)} lotes (revision/)")


if __name__ == "__main__":
    main()
