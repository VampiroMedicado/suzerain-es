"""Genera, desde el juego instalado, los archivos con el texto original en inglés que necesita el armado.
No van en el repositorio (son contenido del juego): correr esto una vez después de clonar y cada vez
que el juego se actualice.

    python extract_all.py

El repositorio tiene que estar dentro de la carpeta del juego (junto a Suzerain.exe) y el juego, en inglés
original (la v1.0+ no modifica archivos; si se instaló alguna versión vieja con .exe, verificar la
integridad de los archivos en Steam antes).

-> original_en.bundle  copia del bundle de textos de articy:draft
-> corpus.json         diálogos y textos de la historia (extract.py)
-> extra_en.json, extra_ptr.json   textos de interfaz y datos (extract_extra.py)
-> ui_en.json          menús fijos de los bundles de interfaz (extract_ui.py)
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
BUNDLE = os.path.join(GAME, "Suzerain_Data", "StreamingAssets", "aa", "StandaloneWindows64",
                      "6a3ab0140c3b400647df52886c717f4a.bundle")


def main():
    if not os.path.exists(BUNDLE):
        sys.exit(f"No encuentro el juego: falta {BUNDLE}\nEl repositorio tiene que estar dentro de la carpeta del juego.")
    shutil.copy2(BUNDLE, os.path.join(HERE, "original_en.bundle"))
    print("original_en.bundle")
    for script in ("extract.py", "extract_extra.py", "extract_ui.py"):
        print(f"== {script}")
        if subprocess.run([sys.executable, script], cwd=HERE,
                          env=dict(os.environ, PYTHONIOENCODING="utf-8")).returncode:
            sys.exit(f"Falló {script}")


if __name__ == "__main__":
    main()
