"""Agrega la tabla de interfaz a translation_es_final.json.

    python build_ui.py   (después de extract_ui.py; usa ui_en.json + ui_es.py)

tr["ui"] = {bundle: [[path_id, offset, en, es], ...]}
El parcheador comprueba que en ese offset esté el texto inglés antes de reemplazarlo.
"""
import collections
import json
import os

import terminology
import ui_es

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, n)


def main():
    tr = json.load(open(P("translation_es_final.json"), encoding="utf-8"))
    en = json.load(open(P("ui_en.json"), encoding="utf-8"))
    ui = collections.defaultdict(list)
    n = 0
    for s, usos in en.items():
        es = ui_es.T.get(s)
        if not es or es == s:
            continue
        es = terminology.aplicar(es)
        for b, pid, off, cls in usos:
            ui[b].append([pid, off, s, es])
            n += 1
    falta = [k for k in ui_es.T if k not in en]
    tr["ui"] = ui
    json.dump(tr, open(P("translation_es_final.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"interfaz: {len(ui_es.T)} textos traducidos, {n} componentes en {len(ui)} bundles")
    if falta:
        print("No encontrados en ui_en.json:", falta[:10])


if __name__ == "__main__":
    main()
