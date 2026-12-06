"""Arma el plugin de BepInEx (plugin/, C#) y sus datos.

    python build_plugin.py

-> out/bepinex_es/BepInEx/plugins/SuzerainEspanol/SuzerainEspanol.dll
-> out/bepinex_es/BepInEx/plugins/SuzerainEspanol/translation_es.json.gz
   (out/translation_es.json.gz sin los campos NO_TRADUCIR y sin "ui": los menús van al diccionario de XUnity)

Necesita el SDK de .NET (cualquiera >= 6) y el juego abierto una vez con BepInEx (para BepInEx/interop).
"""
import gzip
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *n: os.path.join(HERE, *n)
DESTINO = P("out", "bepinex_es", "BepInEx", "plugins", "SuzerainEspanol")
from internal_keys import NO_TRADUCIR  # noqa: E402


def datos():
    tr = json.load(gzip.open(P("out", "translation_es.json.gz"), "rt", encoding="utf-8"))
    tr.pop("ui", None)
    antes = len(tr.get("extra", []))
    tr["extra"] = [e for e in tr.get("extra", []) if not NO_TRADUCIR.search(e[2])]
    os.makedirs(DESTINO, exist_ok=True)
    with gzip.GzipFile(os.path.join(DESTINO, "translation_es.json.gz"), "wb", mtime=0) as fh:
        fh.write(json.dumps(tr, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    print(f"plugin: datos ({len(tr['dialogos']):,} diálogos, {len(tr['textos']):,} textos, "
          f"{len(tr['extra'])} extras; {antes - len(tr['extra'])} quedan para XUnity)")


def compilar():
    juego = os.path.dirname(HERE)
    r = subprocess.run(["dotnet", "build", "-c", "Release", "-o", "bin", "-nologo", "-v", "q",
                        f"-p:Juego={juego}"], cwd=P("plugin"))
    if r.returncode:
        sys.exit("Falló la compilación del plugin")
    shutil.copy2(P("plugin", "bin", "SuzerainEspanol.dll"), DESTINO)
    print("plugin: SuzerainEspanol.dll")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    datos()
    compilar()
