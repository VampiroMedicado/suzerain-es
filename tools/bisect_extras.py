"""Reinstala la traducción omitiendo los textos "extra" cuyo "archivo|ruta" coincida con una regex.

Sirve para encontrar qué traducción rompe algo del juego (así se halló que traducir los nombres de
etnias/religiones hacía desaparecer el panel de personaje del capítulo 1): omitir la mitad, probar
en el juego, y seguir partiendo.

    python tools/bisect_extras.py "Demographics|MapToken"
    python tools/bisect_extras.py ""        (reinstala normal)
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.normpath(os.path.join(HERE, "..", ".."))


def main():
    filtro = sys.argv[1] if len(sys.argv) > 1 else ""
    estado = os.path.join(G, "_espanol_respaldo", "estado.json")
    if os.path.exists(estado):  # forzar que se reaplique aunque los datos no cambiaron
        m = json.load(open(estado, encoding="utf-8"))
        m.pop("datos", None)
        json.dump(m, open(estado, "w", encoding="utf-8"), indent=1)
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    if filtro:
        env["SUZ_FILTRO_PRUEBA"] = filtro
    subprocess.run([sys.executable, os.path.join(HERE, "..", "legacy", "installer.py"), "instalar", G], env=env)


if __name__ == "__main__":
    main()
