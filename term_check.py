"""Detecta términos (nombres propios de varias palabras) traducidos de forma inconsistente.

    python term_check.py  -> terminos_inconsistentes.json + resumen

Para cada término inglés frecuente (p. ej. "Workers Party of Bludia") mira las líneas que lo
contienen y si el español lo deja igual o lo traduce; si hay mezcla, lista ejemplos.
"""
import collections
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, n)
TERM = re.compile(r"\b(?:The )?[A-Z][\w'’-]+(?:\s+(?:of|the|and|for|de)\s+[A-Z][\w'’-]+|\s+[A-Z][\w'’-]+)+")
NO = {"Mr", "Mrs", "Ms", "Dr", "President", "King", "Queen", "Prince", "Princess", "General", "Minister",
      "Chancellor", "Colonel", "Duke", "Grand", "Lord", "Vice", "Prime", "Sir", "Your", "His", "Her", "I", "We"}


def pares():
    corpus = json.load(open(P("corpus.json"), encoding="utf-8"))
    tr = json.load(open(P("translation_es_final.json"), encoding="utf-8"))
    for conv in corpus["dialogos"]:
        for ln in conv["lineas"]:
            t = tr["dialogos"].get(ln["id"])
            if t:
                yield ln["id"], ln["text"], t["text"]
    for t in corpus["textos"]:
        for c in t["campos"]:
            k = f"{t['file']}|{t['id']}|{c['ptr']}"
            if k in tr["textos"]:
                yield k, c["text"], tr["textos"][k]


def main():
    datos = list(pares())
    frec = collections.Counter()
    for _, en, _ in datos:
        for m in set(TERM.findall(en)):
            m = re.sub(r"^The ", "", m)
            if m.split()[0] in NO or len(m.split()) < 2:
                continue
            frec[m] += 1
    res = []
    for term, n in frec.most_common():
        if n < 4:
            break
        igual = [(k, es) for k, en, es in datos if term in en and term in es]
        dist = [(k, es) for k, en, es in datos if term in en and term not in es]
        if igual and dist:
            res.append({"term": term, "n": n, "igual": len(igual), "traducido": len(dist),
                        "ej_traducido": [es[:220] for _, es in dist[:4]]})
    json.dump(res, open(P("terminos_inconsistentes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(res), "términos mezclados (igual en inglés en unas líneas, traducidos en otras)")
    for r in res[:80]:
        print(f"{r['n']:>5} {r['igual']:>4}/{r['traducido']:<4} {r['term']}")


if __name__ == "__main__":
    main()
