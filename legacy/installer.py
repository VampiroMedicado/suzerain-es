"""Suzerain en español: instala o quita la traducción.

Reescribe el bundle de Addressables donde el juego guarda los textos de articy:draft
(diálogos, noticias, códex, informes, decisiones...) con los textos en español de
translation_es.json.gz. Antes guarda una copia del original para poder volver al inglés.

    suzerain_es.exe                 menú
    suzerain_es.exe instalar [carpeta_del_juego]
    suzerain_es.exe ingles   [carpeta_del_juego]
"""
import gzip
import hashlib
import json
import os
import re
import shutil
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from internal_keys import NO_TRADUCIR  # noqa: E402

BUNDLE_REL = os.path.join("Suzerain_Data", "StreamingAssets", "aa", "StandaloneWindows64",
                          "6a3ab0140c3b400647df52886c717f4a.bundle")
BACKUP_DIR = "_espanol_respaldo"
VERSION = "1.3"
FILTRO_PRUEBA = os.environ.get("SUZ_FILTRO_PRUEBA")  # solo para depurar: archivos de "extra" a omitir


def base_dir():
    return os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))


def data_file():
    for d in (getattr(sys, "_MEIPASS", ""), base_dir()):
        p = os.path.join(d, "translation_es.json.gz")
        if d and os.path.exists(p):
            return p
    sys.exit("No encuentro translation_es.json.gz junto al programa.")


def steam_libraries():
    roots = []
    for pf in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles")):
        if pf:
            roots.append(os.path.join(pf, "Steam"))
    libs = []
    for r in roots:
        vdf = os.path.join(r, "steamapps", "libraryfolders.vdf")
        if os.path.exists(vdf):
            for m in re.finditer(r'"path"\s+"([^"]+)"', open(vdf, encoding="utf-8", errors="replace").read()):
                libs.append(m.group(1).replace("\\\\", "\\"))
        libs.append(r)
    return libs


def find_game(arg=None):
    if arg:  # ruta indicada a mano: no buscar en otro lado
        return os.path.abspath(arg) if os.path.exists(os.path.join(arg, BUNDLE_REL)) else None
    cands = []
    here = base_dir()
    cands += [here, os.path.dirname(here), os.path.dirname(os.path.dirname(here))]
    cands += [os.path.join(l, "steamapps", "common", "Suzerain") for l in steam_libraries()]
    for c in cands:
        if c and os.path.exists(os.path.join(c, BUNDLE_REL)):
            return os.path.abspath(c)
    return None


def sha1(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def set_path(obj, ptr, value):
    """ptr como 'ReportProperties.Description' o 'Options[2].Text'."""
    parts = re.findall(r"[^.\[\]]+|\[\d+\]", ptr)
    for p in parts[:-1]:
        obj = obj[int(p[1:-1])] if p.startswith("[") else obj[p]
    last = parts[-1]
    if last.startswith("["):
        obj[int(last[1:-1])] = value
    else:
        if last not in obj:
            raise KeyError(ptr)
        obj[last] = value


def get_path(obj, ptr):
    for p in re.findall(r"[^.\[\]]+|\[\d+\]", ptr):
        obj = obj[int(p[1:-1])] if p.startswith("[") else obj[p]
    return obj


def leer_meta(bdir):
    """estado.json; convierte el formato de la v1.0/1.1 (un solo bundle) al de varios bundles."""
    p = os.path.join(bdir, "estado.json")
    meta = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    if isinstance(meta.get("parcheado"), str):
        nombre = os.path.basename(BUNDLE_REL)
        meta["parcheado"] = {nombre: meta["parcheado"]}
        meta["original"] = {nombre: meta.get("original")}
    meta.setdefault("parcheado", {})
    meta.setdefault("original", {})
    return meta


def preparar(game, bdir, meta, nombre):
    """Devuelve (ruta_del_bundle, ruta_de_origen). Respaldar si el bundle actual es el original."""
    bundle = os.path.join(game, os.path.dirname(BUNDLE_REL), nombre)
    respaldo = os.path.join(bdir, nombre)
    cur = sha1(bundle)
    if meta["parcheado"].get(nombre) == cur and os.path.exists(respaldo):
        return bundle, respaldo  # ya parcheado por una versión anterior: partir del original
    os.makedirs(bdir, exist_ok=True)
    shutil.copy2(bundle, respaldo)
    meta["original"][nombre] = cur
    return bundle, bundle


def reemplazar(tmp, bundle):
    for intento in range(10):
        try:
            os.replace(tmp, bundle)
            return
        except PermissionError:
            if intento == 9:
                raise PermissionError("No pude reemplazar los archivos del juego. ¿Está abierto Suzerain? Ciérralo y "
                                      "vuelve a intentarlo.")
            time.sleep(1)


def parchear_ui(game, bdir, meta, ui):
    """Menús y botones: reemplaza en binario el texto de los componentes TextMeshPro/StaticUIText."""
    import struct
    import UnityPy
    hechos = fallidos = 0
    for nombre, lista in ui.items():
        nombre_b = nombre + ".bundle"
        bundle, origen = preparar(game, bdir, meta, nombre_b)
        env = UnityPy.load(open(origen, "rb").read())
        por_obj = {}
        for pid, off, en, es in lista:
            por_obj.setdefault(pid, []).append((off, en, es))
        for o in env.objects:
            cambios = por_obj.get(o.path_id)
            if not cambios or o.type.name != "MonoBehaviour":
                continue
            raw = bytearray(o.get_raw_data())
            for off, en, es in sorted(cambios, reverse=True):  # de atrás hacia adelante: offsets válidos
                eb = en.encode("utf-8")
                viejo = struct.pack("<i", len(eb)) + eb
                if raw[off:off + len(viejo)] != viejo:
                    fallidos += 1
                    continue
                fin = off + 4 + len(eb)
                fin += (-fin) % 4
                nb = es.encode("utf-8")
                nuevo = struct.pack("<i", len(nb)) + nb
                nuevo += b"\0" * ((-len(nuevo)) % 4)
                raw[off:fin] = nuevo
                hechos += 1
            o.set_raw_data(bytes(raw))
        tmp = bundle + ".tmp"
        with open(tmp, "wb") as f:
            f.write(env.file.save(packer="lz4"))
        reemplazar(tmp, bundle)
        meta["parcheado"][nombre_b] = sha1(bundle)
        print(f"  interfaz {nombre[:8]}: listo")
    return hechos, fallidos


def paquete_bepinex():
    for d in (getattr(sys, "_MEIPASS", ""), base_dir()):
        p = os.path.join(d, "bepinex_es.zip")
        if d and os.path.exists(p):
            return p
    return None


def winhttp_nuestro(game, paq):
    """True si el winhttp.dll del juego es el cargador de BepInEx que trae este mod."""
    import zipfile
    w = os.path.join(game, "winhttp.dll")
    if not (paq and os.path.exists(w)):
        return False
    with zipfile.ZipFile(paq) as z:
        return hashlib.sha1(z.read("winhttp.dll")).hexdigest() == sha1(w)


def instalar_bepinex(game, meta):
    """Copia BepInEx + XUnity.AutoTranslator: traduce en pantalla los textos que el juego usa como claves
    internas (etnias, relaciones, opciones de personaje) y los que arma el código (fechas, menús)."""
    import zipfile
    paq = paquete_bepinex()
    if not paq:
        print("(No está bepinex_es.zip junto al programa: algunos textos del mapa y menús quedan en inglés.)")
        return False
    w = os.path.join(game, "winhttp.dll")
    if os.path.exists(w) and not winhttp_nuestro(game, paq) and not meta.get("bepinex"):
        print("(Ya hay otro winhttp.dll/BepInEx en el juego: no lo toco. Algunos textos quedan en inglés.)")
        return False
    with zipfile.ZipFile(paq) as z:
        for i in z.infolist():
            if i.is_dir():
                continue
            dest = os.path.join(game, *i.filename.split("/"))
            if i.filename.endswith("_AutoGeneratedTranslations.txt") and os.path.exists(dest):
                continue
            datos = z.read(i)
            if os.path.exists(dest) and os.path.getsize(dest) == len(datos) and open(dest, "rb").read() == datos:
                continue
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as fh:
                fh.write(datos)
    meta["bepinex"] = True
    return True


def install(game):
    import UnityPy
    bdir = os.path.join(game, BACKUP_DIR)
    meta_p = os.path.join(bdir, "estado.json")
    meta = leer_meta(bdir)
    nombre = os.path.basename(BUNDLE_REL)
    bundle = os.path.join(game, BUNDLE_REL)
    datos = sha1(data_file())
    print("Instalando el traductor de pantalla (BepInEx + XUnity.AutoTranslator)...")
    bep = instalar_bepinex(game, meta)
    if (meta["parcheado"].get(nombre) == sha1(bundle) and meta.get("version_mod") == VERSION
            and meta.get("datos") == datos):
        os.makedirs(bdir, exist_ok=True)
        json.dump(meta, open(meta_p, "w", encoding="utf-8"), indent=1)
        print("El español ya está instalado.")
        return
    if meta.get("version_mod") == VERSION:
        print("Reaplicando la traducción (datos actualizados)...")
    elif meta.get("version_mod"):
        print(f"Actualizando la traducción {meta['version_mod']} -> {VERSION}...")
    bundle, origen = preparar(game, bdir, meta, nombre)
    print("Copia de los originales en", bdir)

    print("Cargando la traducción...")
    tr = json.load(gzip.open(data_file(), "rt", encoding="utf-8"))
    dial, textos = tr["dialogos"], tr["textos"]
    porarchive = {}
    for k, v in textos.items():
        f, i, ptr = k.split("|", 2)
        porarchive.setdefault(f, {}).setdefault(i, []).append((ptr, v))
    for f, i, ptr, v in tr.get("extra", []):  # interfaz: perfiles, cargos, paneles, tooltips...
        if NO_TRADUCIR.search(ptr) or (FILTRO_PRUEBA and re.search(FILTRO_PRUEBA, f + "|" + ptr)):
            continue
        porarchive.setdefault(f, {}).setdefault(i, []).append((ptr, v))
    keywords = tr.get("keywords", {})
    variables = tr.get("variables", {})
    huellas = tr.get("en_hash", {"d": {}, "t": {}})
    stats = {"dialogos": 0, "textos": 0, "sin_cambio": 0, "variables": 0, "claves": 0, "desactualizados": 0}
    desact = []  # textos cuyo inglés cambió desde que se tradujo: quedan en inglés

    def h(s):
        return hashlib.sha1(s.encode("utf-8")).hexdigest()[:10]

    def vigente(clave, actual, tabla):
        esperado = huellas[tabla].get(clave)
        if esperado is None or esperado == h(actual):
            return True
        stats["desactualizados"] += 1
        desact.append(clave)
        return False
    # asignaciones (X = "...") y también comparaciones (X == "..."), para que las condiciones sigan coincidiendo
    asign = re.compile(r'(\w+Text\.\w+)(\s*(?:==|!=|=)\s*)"([^"]*)"')

    def traducir_asignaciones(s):
        def r(m):
            es = variables.get(m.group(1), {}).get(m.group(3))
            if es is None:
                return m.group(0)
            stats["variables"] += 1
            return f'{m.group(1)}{m.group(2)}"{es}"'
        return asign.sub(r, s)

    def recorrer(x):
        pares = x.items() if isinstance(x, dict) else enumerate(x) if isinstance(x, list) else []
        for k, v in list(pares):
            if isinstance(v, str):
                if "Text." in v:
                    x[k] = traducir_asignaciones(v)
            else:
                recorrer(v)

    print("Leyendo los textos del juego (tarda un minuto)...")
    with open(origen, "rb") as f:
        env = UnityPy.load(f.read())  # en memoria: Windows no deja reemplazar un archivo abierto
    for obj in env.objects:
        if obj.type.name != "TextAsset":
            continue
        data = obj.read()
        name = data.m_Name
        raw = data.m_Script
        was_bytes = not isinstance(raw, str)
        txt = raw.decode("utf-8", "replace") if was_bytes else raw
        tiene_vars = name != "FlowDialogueFragmentData" and "Text." in txt
        if name != "FlowDialogueFragmentData" and name not in porarchive and not tiene_vars:
            continue
        js = json.loads(txt)
        items = js.get("items", [])
        if name == "_Variables":  # valores iniciales de las variables de texto
            for it in items:
                es = variables.get(it.get("name"), {}).get(it.get("value"))
                if es is not None:
                    it["value"] = es
                    stats["variables"] += 1
        elif tiene_vars and name not in porarchive:
            recorrer(items)
        if name == "FlowDialogueFragmentData":
            for it in items:
                t = dial.get(it.get("Id"))
                if t and vigente(it["Id"], (it.get("Text") or "") + "\x00" + (it.get("MenuText") or ""), "d"):
                    if it.get("Text"):
                        it["Text"] = t["text"]
                    if it.get("MenuText"):
                        it["MenuText"] = t["menu"]
                    stats["dialogos"] += 1
        elif name in porarchive:
            if tiene_vars:
                recorrer(items)  # antes de poner los textos, para no tocar textos ya traducidos
            cambios = porarchive[name]
            for it in items:
                props = it.get("CodexEntryProperties")
                kw = keywords.get(it.get("Id"))
                if kw and isinstance(props, dict) and isinstance(props.get("Keywords"), list):
                    nuevos = [k for k in kw if k not in props["Keywords"]]
                    props["Keywords"] += nuevos
                    stats["claves"] += len(nuevos)
                iid = it.get("Id") or it.get("id")
                originales = {}  # una corrección posterior pisa a la anterior: comparar siempre con el inglés
                for ptr, v in cambios.get(iid, []):
                    try:
                        if ptr not in originales:
                            originales[ptr] = get_path(it, ptr)
                            if isinstance(originales[ptr], str):
                                originales[ptr] = vigente(f"{name}|{iid}|{ptr}", originales[ptr], "t")
                        if originales[ptr] is False:
                            continue
                        set_path(it, ptr, v)
                        stats["textos"] += 1
                    except (KeyError, IndexError, TypeError):
                        stats["sin_cambio"] += 1
        out = json.dumps(js, ensure_ascii=False, indent=1)
        data.m_Script = out.encode("utf-8") if was_bytes else out
        data.save()
        print(f"  {name}: listo")

    print("Escribiendo el juego en español...")
    tmp = bundle + ".tmp"
    with open(tmp, "wb") as f:
        f.write(env.file.save(packer="lz4"))
    reemplazar(tmp, bundle)
    meta["parcheado"][nombre] = sha1(bundle)
    del env
    ui_ok = ui_mal = 0
    if tr.get("ui"):
        print("Traduciendo menús e interfaz...")
        ui_ok, ui_mal = parchear_ui(game, bdir, meta, tr["ui"])
    meta["version_mod"] = VERSION
    meta["datos"] = datos
    meta["fecha"] = time.strftime("%Y-%m-%d %H:%M")
    json.dump(meta, open(meta_p, "w", encoding="utf-8"), indent=1)
    print(f"\nListo: {stats['dialogos']:,} líneas de diálogo, {stats['textos']:,} textos, "
          f"{stats['variables']:,} valores de variables y {stats['claves']:,} palabras clave del códex en español.")
    if desact:
        rep = os.path.join(bdir, "textos_desactualizados.json")
        json.dump(desact, open(rep, "w", encoding="utf-8"), indent=0)
        print(f"({stats['desactualizados']:,} textos cambiaron en el juego desde la traducción y quedan en inglés; "
              f"lista en {rep}.)")
    if stats["sin_cambio"]:
        print(f"({stats['sin_cambio']} textos no coincidieron: puede que el juego se haya actualizado.)")
    if ui_ok or ui_mal:
        print(f"Interfaz: {ui_ok:,} textos de menús en español" +
              (f" ({ui_mal} no coincidieron y quedan en inglés)." if ui_mal else "."))
    if bep:
        print("\nLa primera vez que abras el juego tarda 1-2 minutos más (BepInEx prepara sus archivos).")


def restore(game):
    bdir = os.path.join(game, BACKUP_DIR)
    meta_p = os.path.join(bdir, "estado.json")
    meta = leer_meta(bdir)
    w = os.path.join(game, "winhttp.dll")
    if (meta.get("bepinex") or winhttp_nuestro(game, paquete_bepinex())) and os.path.exists(w):
        os.remove(w)  # sin el cargador, BepInEx no arranca; la carpeta BepInEx queda por si vuelves al español
        print("Translator de pantalla desactivado (se quitó winhttp.dll).")
    nombres = list(meta["parcheado"]) or [os.path.basename(BUNDLE_REL)]
    hecho = cambiado = 0
    for nombre in nombres:
        bundle = os.path.join(game, os.path.dirname(BUNDLE_REL), nombre)
        src = os.path.join(bdir, nombre)
        if not os.path.exists(src):
            continue
        esperado = meta["parcheado"].get(nombre)
        if esperado and os.path.exists(bundle) and sha1(bundle) != esperado:
            cambiado += 1  # el juego lo actualizó: ya es la versión inglesa nueva
            continue
        shutil.copy2(src, bundle)
        hecho += 1
    if not hecho and not cambiado:
        print("No hay copia del original. Usa en Steam: Propiedades > Archivos instalados > "
              "Verificar integridad de los archivos.")
        return
    if cambiado and not hecho:
        print("El juego parece haberse actualizado desde que instalaste el español; ya está en inglés.")
    else:
        print("Listo: el juego vuelve a estar en inglés.")
    if os.path.exists(meta_p):
        os.remove(meta_p)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    args = sys.argv[1:]
    cmd = args[0].lower() if args else None
    game = find_game(args[1] if len(args) > 1 else None)
    print(f"Suzerain en español {VERSION}\n")
    if not game:
        print("No encontré la carpeta de Suzerain. Copia este programa dentro de la carpeta del juego\n"
              "(Steam: clic derecho en Suzerain > Administrar > Ver archivos locales) y vuelve a abrirlo.")
        input("\nEnter para salir.")
        return
    print("Juego:", game)
    interactive = cmd is None
    if interactive:
        print("\n  1) Poner el juego en español\n  2) Volver al inglés\n"
              "  3) Modo reporte: marcar textos mal traducidos mientras juegas (Ctrl+F8)\n")
        cmd = {"1": "instalar", "2": "ingles", "3": "reportar"}.get(input("Elige 1, 2 o 3: ").strip(), "")
    try:
        if cmd in ("instalar", "install", "es"):
            install(game)
        elif cmd in ("ingles", "inglés", "en", "restaurar"):
            restore(game)
        elif cmd in ("reportar", "reporte"):
            import report
            report.main(base_dir())
        else:
            print("Opción no válida.")
    except Exception as e:  # mostrar el error en vez de cerrar la ventana
        print("\nError:", repr(e))
    if interactive:
        input("\nEnter para salir.")


if __name__ == "__main__":
    main()
