"""Extrae todo el texto traducible de Suzerain a corpus.json (no modifica el juego).

Uso (PowerShell, desde esta carpeta):
    pip install UnityPy
    python extract.py

Lee el bundle de Addressables donde están los JSON de articy:draft y arma:
  - "dialogos": una entrada por conversación, con las líneas en orden de lectura
                (recorrido del grafo), para traducir con memoria por rondas.
  - "textos":   noticias, códex, informes, decisiones, etc. Cada campo traducible
                con su "puntero" (archivo, Id, ruta del campo) para reinsertarlo luego.
"""
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
BUNDLE = os.path.join(GAME, "Suzerain_Data", "StreamingAssets", "aa", "StandaloneWindows64",
                      "6a3ab0140c3b400647df52886c717f4a.bundle")

# Campos de texto visibles en los archivos de "documentos". Todo lo demás
# (condiciones, instrucciones, variables, rutas, notas internas) se deja igual.
TEXT_KEYS = {"Title", "Subtitle", "Description", "HubTitle", "HubDescription", "Text",
             "CostText", "ErrorMessage", "DefaultSegmentText"}
DOC_FILES = ["NewsData", "CodexEntryData", "ReportData", "DecisionData", "JournalEntryData",
             "SituationData", "DecreeData", "PolicyData", "TokenStatusEffectData", "BillData",
             "SummarySegmentData", "ConversationData", "MapTokenData", "CarouselChoiceOptionData",
             "CarouselChoicePageData", "MultipleChoicePageData", "MultipleChoiceOptionData",
             "CollectionItemData", "HUDPeriodicStatModifierData", "ArchetypeData", "OperationData",
             "TimelineElementData", "TutorialPageData", "CompassTitleData", "FactionData"]


def load_assets(path):
    try:
        import UnityPy
    except ImportError:
        sys.exit("Falta UnityPy: ejecuta  pip install UnityPy")
    env = UnityPy.load(path)
    out = {}
    for obj in env.objects:
        if obj.type.name != "TextAsset":
            continue
        d = obj.read()
        s = d.m_Script if isinstance(d.m_Script, str) else d.m_Script.decode("utf-8", "replace")
        try:
            out[d.m_Name] = json.loads(s)
        except ValueError:
            pass
    return out


def items(data, name):
    v = data.get(name, {})
    return v.get("items", []) if isinstance(v, dict) else []


def pack_of(story_packs, path=""):
    p = " ".join(story_packs or []) + " " + (path or "")
    if "Rizia" in p:
        return "Rizia"
    if "Sordland" in p or "Main" in p:
        return "Sordland"
    return "Sordland" if not p.strip() else p.strip().split()[0]


def dialogues(data):
    flow = {}
    for name in data:
        if name.startswith("Flow"):
            for it in items(data, name):
                if isinstance(it, dict) and "Id" in it:
                    it["_t"] = name
                    flow[it["Id"]] = it
    children = collections.defaultdict(list)
    for it in flow.values():
        children[it.get("Parent")].append(it["Id"])
    chars = {c["Id"]: c.get("CharacterProperties", {}) for c in items(data, "CharacterData")}

    # Contexto de la conversación (título/subtítulo/pack) desde ConversationData
    conv_by_name = {}
    for c in items(data, "ConversationData"):
        cp = c.get("ConversationProperties", {})
        last = (cp.get("Dialogue") or "").split("/")[-1]
        if last:
            conv_by_name.setdefault(last, c)

    def unit_of(fid):
        top, i = None, flow[fid].get("Parent")
        while i in flow:
            if flow[i]["_t"] == "FlowDialogueData":
                top = i
            i = flow[i].get("Parent")
        return top or flow[fid].get("Parent")

    def order(container):
        """Orden de lectura dentro de un contenedor: DFS por los pines; entra en sub-contenedores."""
        sib = set(children[container])
        nxt = {i: [n for p in flow[i].get("OutputPins", []) or [] for n in p.get("NextNodeIds", []) or [] if n in sib]
               for i in sib}
        inc = collections.Counter(n for v in nxt.values() for n in v)
        pos = lambda i: (flow[i].get("Position", {}).get("x", 0), flow[i].get("Position", {}).get("y", 0))
        seen, out = set(), []

        def dfs(s):
            st = [s]
            while st:
                x = st.pop()
                if x in seen:
                    continue
                seen.add(x)
                if flow[x]["_t"] == "FlowDialogueFragmentData":
                    out.append(x)
                if children.get(x):
                    out.extend(order(x))
                st.extend(reversed(nxt[x]))
        for s in sorted((i for i in sib if inc[i] == 0), key=pos):
            dfs(s)
        for s in sorted(sib, key=pos):
            dfs(s)
        return out

    units = collections.OrderedDict()
    for fid, it in flow.items():
        if it["_t"] == "FlowDialogueFragmentData":
            units.setdefault(unit_of(fid), None)
    result = []
    for u in units:
        ids = order(u) if u in flow else []
        lines = []
        for i in ids:
            n = flow[i]
            if not (n.get("Text") or n.get("MenuText")):
                continue
            sp = chars.get(n.get("Speaker"), {})
            lines.append({"id": i, "speaker": sp.get("CharacterName", "?"),
                          "title": sp.get("CharacterTitle", ""),
                          "menu": n.get("MenuText", "") or "", "text": n.get("Text", "") or ""})
        if not lines:
            continue
        top = flow.get(u, {})
        name = top.get("DisplayName", "") or ""
        conv = conv_by_name.get(name, {})
        cp = conv.get("ConversationProperties", {})
        result.append({"key": u, "nombre": name,
                       "pack": pack_of(conv.get("StoryPacks"), conv.get("Path", "")) if conv else None,
                       "titulo": cp.get("Title", ""), "subtitulo": cp.get("Subtitle", ""),
                       "resumen": top.get("Text", "") or "", "lineas": lines})
    # Conversaciones sin ficha (prólogos, epílogos, eventos): la campaña se deduce por
    # votación de los personajes que hablan, según en qué campaña aparecen en el resto.
    votes = collections.defaultdict(collections.Counter)
    for d in result:
        if d["pack"]:
            for l in d["lineas"]:
                votes[l["speaker"]][d["pack"]] += 1
    for d in result:
        if d["pack"]:
            continue
        tally = collections.Counter()
        # Los eventos del canal (emisiones, corresponsales, noches en Konstantium) son de NeutralLens.
        if re.search(r"Broadcast|Correspondent|CORRESPONDENT|AfterHours|Konstantium|Ilias|^DECISION_", d["nombre"]):
            tally["StoryPack_Stories_NeutralLens"] += 1000
        for l in d["lineas"]:
            if l["speaker"] not in ("Player", "Narrator", "?") and votes[l["speaker"]]:
                tally[votes[l["speaker"]].most_common(1)[0][0]] += 1
        text = " ".join(l["text"] for l in d["lineas"])
        if not tally:
            # Sin personajes conocidos (solo jugador y narrador): palabras clave de cada campaña.
            markers = {"Sordland": r"\b(Sordland|Sordish|Petr|Anton|Lucian|Holsord|Lachaven|Soll|USP)\b",
                       "Rizia": r"\b(Rizia|Rizian|Majesty|Vina|Hugo|Toras|Palas Rezna|Wruhec|throne|crown)\b",
                       "StoryPack_Stories_NeutralLens": r"\b(Lens|Konstantium|Renata|Tuomas|Ilias|Geopolitico|"
                                                        r"broadcast|studio|newsroom)\b"}
            for p, rx in markers.items():
                tally[p] = len(re.findall(rx, text))
            tally = +tally
        d["pack"] = tally.most_common(1)[0][0] if tally else "Sordland"
    return result


def documents(data):
    out = []
    for name in DOC_FILES:
        for it in items(data, name):
            if not isinstance(it, dict) or "Id" not in it:
                continue
            campos = []

            def walk(o, ptr):
                if isinstance(o, dict):
                    for k, v in o.items():
                        if isinstance(v, str):
                            if k in TEXT_KEYS and ptr and v.strip() and not v.startswith("0x"):
                                campos.append({"ptr": f"{ptr}.{k}", "text": v})
                        elif k.endswith("Properties") or k.endswith("Datas") or isinstance(v, list) \
                                or k in ("Options", "SegmentConditions"):
                            walk(v, f"{ptr}.{k}" if ptr else k)
                elif isinstance(o, list):
                    for j, v in enumerate(o):
                        walk(v, f"{ptr}[{j}]")
            walk(it, "")
            if campos:
                out.append({"file": name, "id": it["Id"], "path": it.get("Path", ""),
                            "pack": pack_of(it.get("StoryPacks"), it.get("Path", "")), "campos": campos})
    return out


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else BUNDLE
    print("Leyendo", src)
    data = load_assets(src)
    dl = dialogues(data)
    docs = documents(data)
    chars = sorted({(c.get("CharacterProperties", {}).get("CharacterName", ""),
                     c.get("CharacterProperties", {}).get("CharacterTitle", ""))
                    for c in items(data, "CharacterData")})
    corpus = {"version": (data.get("database_version") or {}), "dialogos": dl, "textos": docs,
              "personajes": [{"nombre": n, "cargo": t} for n, t in chars if n]}
    with open(os.path.join(HERE, "corpus.json"), "w", encoding="utf-8") as f:
        json.dump(corpus, f, ensure_ascii=False, indent=1)
    w = lambda s: len(s.split())
    dw = sum(w(l["text"]) + w(l["menu"]) for d in dl for l in d["lineas"])
    tw = sum(w(c["text"]) for t in docs for c in t["campos"])
    print(f"Diálogos: {len(dl)} conversaciones, {sum(len(d['lineas']) for d in dl)} líneas, {dw:,} palabras")
    print(f"Textos:   {len(docs)} entradas, {sum(len(t['campos']) for t in docs)} campos, {tw:,} palabras")
    print("Guardado corpus.json")


if __name__ == "__main__":
    main()
