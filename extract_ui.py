"""Lista los textos fijos de la interfaz (menús, botones, paneles) de todos los bundles.

Toma solo el texto de los componentes TextMeshProUGUI / TextMeshPro / StaticUIText /
TMP_InputField (primer string serializado después del nombre del componente). Sin typetree
(IL2CPP) no se pueden leer los campos, pero Unity guarda cada string como int32 largo +
UTF-8 + relleno a 4 bytes, así que se ubica y reemplaza en binario.

    python extract_ui.py                  -> ui_en.json  {texto: [[bundle, path_id, offset, clase], ...]}
"""
import json
import os
import re
import struct
import sys
import collections

import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
AA = os.path.join(GAME, "Suzerain_Data", "StreamingAssets", "aa", "StandaloneWindows64")
SCRIPTS_CAB = "2fde369bf223cbd69a6e130fbd1fe871"  # bundle con los MonoScript
CLASES = {"TextMeshProUGUI", "TextMeshPro", "StaticUIText"}
ARTICY = "6a3ab0140c3b400647df52886c717f4a"


def leer_str(raw, i):
    (ln,) = struct.unpack_from("<i", raw, i)
    if not (0 <= ln <= 20000) or i + 4 + ln > len(raw):
        return None
    try:
        return raw[i + 4:i + 4 + ln].decode("utf-8")
    except UnicodeDecodeError:
        return None


def offset_texto(raw):
    """Offset del primer string después de m_Name (cabecera: PPtr 12, bool 4, PPtr 12, string)."""
    i = 12 + 4 + 12
    nombre = leer_str(raw, i)
    if nombre is None:
        return None
    i += 4 + len(nombre.encode("utf-8"))
    i += (-i) % 4
    # Buscar el primer string plausible a partir de ahí (los campos previos son numéricos/PPtr).
    j = i
    while j + 4 <= len(raw):
        s = leer_str(raw, j)
        if s is not None and len(s) >= 1 and all(c.isprintable() or c in "\n\r\t" for c in s) \
                and re.search(r"[A-Za-z]", s):
            return j
        j += 4
    return None


def scripts():
    env = UnityPy.load(os.path.join(AA, SCRIPTS_CAB + ".bundle"))
    return {o.path_id: o.read().m_ClassName for o in env.objects if o.type.name == "MonoScript"}


def recorrer(bundles=None):
    ms = scripts()
    res = collections.defaultdict(list)
    lista = bundles or sorted(f[:-7] for f in os.listdir(AA) if f.endswith(".bundle"))
    for n, b in enumerate(lista):
        if b == ARTICY:
            continue
        try:
            env = UnityPy.load(os.path.join(AA, b + ".bundle"))
        except Exception:
            continue
        for o in env.objects:
            if o.type.name != "MonoBehaviour":
                continue
            try:
                mb = o.read(check_read=False)
                sc = mb.m_Script
                if sc.m_FileID == 0:
                    continue
                ext = o.assets_file.externals[sc.m_FileID - 1].path
                if SCRIPTS_CAB not in ext.lower():
                    continue
                cls = ms.get(sc.m_PathID)
                if cls not in CLASES:
                    continue
                raw = o.get_raw_data()
                off = offset_texto(raw)
                if off is None:
                    continue
                s = leer_str(raw, off)
                yield b, o, cls, off, s
            except Exception:
                continue
        if n % 300 == 0:
            print(n, len(lista), file=sys.stderr, flush=True)


def main():
    res = collections.defaultdict(list)
    for b, o, cls, off, s in recorrer(sys.argv[1:] or None):
        res[s].append([b, o.path_id, off, cls])
    json.dump(res, open(os.path.join(HERE, "ui_en.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(len(res), "textos distintos en", len({x[0] for v in res.values() for x in v}), "bundles")


if __name__ == "__main__":
    main()
