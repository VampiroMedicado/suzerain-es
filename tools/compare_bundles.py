"""Compara cada bundle parcheado con su original (en _espanol_respaldo) archivo interno por archivo interno.

Sirve para descartar que el parche rompa gráficos: lo esperable es que solo cambie el SerializedFile
principal (los textos) y que texturas (.resS) y sharedAssets queden idénticos.

    python tools/compare_bundles.py
"""
import json
import os
import sys

import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.normpath(os.path.join(HERE, "..", ".."))
A = os.path.join(G, "Suzerain_Data", "StreamingAssets", "aa", "StandaloneWindows64")
B = os.path.join(G, "_espanol_respaldo")


def contenido(f):
    return f.bytes if hasattr(f, "bytes") else f.save()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    meta = json.load(open(os.path.join(B, "estado.json"), encoding="utf-8"))
    for nombre in meta["parcheado"]:
        o = UnityPy.load(os.path.join(B, nombre)).file
        p = UnityPy.load(os.path.join(A, nombre)).file
        print(nombre)
        for k, f in o.files.items():
            a, b = contenido(f), contenido(p.files[k]) if k in p.files else None
            estado = "igual" if a == b else ("FALTA" if b is None else f"distinto ({len(a):,} -> {len(b):,} bytes)")
            print(f"  {k}: {estado}")


if __name__ == "__main__":
    main()
