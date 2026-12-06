"""Lista los textos literales del código del juego (global-metadata.dat de IL2CPP).

Sirve para saber si un texto en inglés que se ve en pantalla lo arma el código (no está en los
bundles): en ese caso solo se puede traducir con BepInEx/XUnity (build_bepinex.py).

    python tools/literals.py              -> tools/literals.json (todos)
    python tools/literals.py "Options"    -> busca (sin distinguir mayúsculas)

Formato v39 (Unity 6): después de sanity+versión vienen secciones (offset, tamaño, cantidad).
Sección 0 = tabla de inicios (uint32 por literal), sección 1 = datos UTF-8 concatenados.
(v31 y anteriores usaban pares {largo, índice}: no soportado.)
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
META = os.path.join(HERE, "..", "..", "Suzerain_Data", "il2cpp_data", "Metadata", "global-metadata.dat")


def literales():
    md = open(META, "rb").read()
    _, ver = struct.unpack_from("<Ii", md, 0)
    if ver < 38:
        sys.exit(f"global-metadata versión {ver}: formato viejo, no soportado")
    tab_off, _, n, dat_off, dat_size, _ = struct.unpack_from("<6i", md, 8)
    inicios = list(struct.unpack_from(f"<{n}I", md, tab_off)) + [dat_size]
    return [md[dat_off + inicios[i]: dat_off + inicios[i + 1]].decode("utf-8", "replace") for i in range(n)]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    lits = literales()
    if len(sys.argv) > 1:
        q = sys.argv[1].lower()
        for s in lits:
            if q in s.lower():
                print(repr(s))
        return
    salida = os.path.join(HERE, "literals.json")
    json.dump(lits, open(salida, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"{len(lits)} literales -> {salida}")


if __name__ == "__main__":
    main()
