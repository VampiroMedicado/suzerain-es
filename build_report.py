"""Arma out/report_data.json.gz: [[clave, inglés, español], ...] para la herramienta de reportes.

    python build_report.py   (después de build_ui.py)
"""
import gzip
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, n)


def main():
    tr = json.load(open(P("translation_es_final.json"), encoding="utf-8"))
    corpus = json.load(open(P("corpus.json"), encoding="utf-8"))
    filas = []
    for d in corpus["dialogos"]:
        for l in d["lineas"]:
            es = tr["dialogos"].get(l["id"])
            if not es:
                continue
            if l.get("text") and es["text"] and es["text"] != l["text"]:
                filas.append([l["id"], l["text"], es["text"]])
            if l.get("menu") and es["menu"] and es["menu"] != l["menu"] and es["menu"] != es["text"]:
                filas.append([l["id"] + "|menu", l["menu"], es["menu"]])
    en_txt = {}
    for t in corpus["textos"]:
        for c in t["campos"]:
            en_txt[f"{t['file']}|{t['id']}|{c['ptr']}"] = c["text"]
    for f, i, p, en in json.load(open(P("extra_ptr.json"), encoding="utf-8")):
        en_txt.setdefault(f"{f}|{i}|{p}", en)
    es_txt = dict(tr["textos"])
    for f, i, p, es in tr["extra"]:
        es_txt[f"{f}|{i}|{p}"] = es
    for k, es in es_txt.items():
        en = en_txt.get(k, "")
        if isinstance(es, str) and es and es != en:
            filas.append([k, en, es])
    vistos = set()
    for b, lst in tr.get("ui", {}).items():
        for pid, off, en, es in lst:
            if en not in vistos:
                vistos.add(en)
                filas.append([f"UI|{en}", en, es])
    json.dump(filas, gzip.open(P("out/report_data.json.gz"), "wt", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))
    print(f"reporte: {len(filas):,} textos")


if __name__ == "__main__":
    main()
