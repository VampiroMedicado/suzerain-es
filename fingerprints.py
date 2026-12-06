"""Huellas (hashes) del texto inglés, para saber qué cambió entre versiones del juego.

    python fingerprints.py generar            agrega tr["en_hash"] a translation_es_final.json
                                         (a partir de original_en.bundle)
    python fingerprints.py comparar NUEVO.bundle [salida.json]
                                         compara un bundle (p. ej. tras una actualización del
                                         juego) con las huellas guardadas y lista lo nuevo,
                                         lo cambiado y lo eliminado, listo para retraducir.

La huella de cada unidad es sha1(texto)[:10]:
  diálogos:  "d" -> {Id: huella de Text + "\\x00" + MenuText}
  textos:    "t" -> {"archivo|Id|ruta": huella del valor inglés}
El parcheador usa las mismas huellas: si el inglés del juego no coincide, deja ese texto en
inglés en vez de poner una traducción desactualizada.
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, n)


def h(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:10]


def h_dialogo(it):
    return h((it.get("Text") or "") + "\x00" + (it.get("MenuText") or ""))


def get_path(obj, ptr):
    for p in re.findall(r"[^.\[\]]+|\[\d+\]", ptr):
        obj = obj[int(p[1:-1])] if p.startswith("[") else obj[p]
    return obj


def cargar_bundle(path):
    import UnityPy
    env = UnityPy.load(open(path, "rb").read())
    out = {}
    for o in env.objects:
        if o.type.name != "TextAsset":
            continue
        d = o.read()
        s = d.m_Script if isinstance(d.m_Script, str) else d.m_Script.decode("utf-8", "replace")
        try:
            out[d.m_Name] = json.loads(s)
        except ValueError:
            pass
    return out


def unidades_tr(tr):
    """Claves de texto que cubre la traducción: {archivo: {Id: [ruta, ...]}}."""
    por = {}
    for k in tr["textos"]:
        f, i, ptr = k.split("|", 2)
        por.setdefault(f, {}).setdefault(i, []).append(ptr)
    for f, i, ptr, _ in tr.get("extra", []):
        por.setdefault(f, {}).setdefault(i, []).append(ptr)
    return por


def huellas_de(data, por):
    d = {}
    for it in data.get("FlowDialogueFragmentData", {}).get("items", []):
        if it.get("Text") or it.get("MenuText"):
            d[it["Id"]] = h_dialogo(it)
    t = {}
    for f, ids in por.items():
        for it in data.get(f, {}).get("items", []):
            iid = it.get("Id") or it.get("id")
            for ptr in ids.get(iid, []):
                try:
                    v = get_path(it, ptr)
                except (KeyError, IndexError, TypeError):
                    continue
                if isinstance(v, str):
                    t[f"{f}|{iid}|{ptr}"] = h(v)
    return {"d": d, "t": t}


def generar():
    tr = json.load(open(P("translation_es_final.json"), encoding="utf-8"))
    data = cargar_bundle(P("original_en.bundle"))
    hs = huellas_de(data, unidades_tr(tr))
    tr["en_hash"] = hs
    json.dump(tr, open(P("translation_es_final.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    sin = [k for k in tr["dialogos"] if k not in hs["d"]]
    print(f"huellas: {len(hs['d']):,} diálogos, {len(hs['t']):,} textos "
          f"(diálogos traducidos sin huella: {len(sin)})")


def comparar(nuevo, salida):
    tr = json.load(open(P("translation_es_final.json"), encoding="utf-8"))
    viejas = tr.get("en_hash") or sys.exit("Primero: python fingerprints.py generar")
    data = cargar_bundle(nuevo)
    por = unidades_tr(tr)
    nuevas = huellas_de(data, por)
    frag = {it["Id"]: it for it in data.get("FlowDialogueFragmentData", {}).get("items", [])}
    res = {"dialogos": {"nuevos": [], "cambiados": [], "eliminados": []},
           "textos": {"cambiados": [], "eliminados": []}}
    for i, hv in nuevas["d"].items():
        it = frag[i]
        en = {"text": it.get("Text") or "", "menu": it.get("MenuText") or "", "speaker": it.get("Speaker")}
        if i not in viejas["d"]:
            res["dialogos"]["nuevos"].append({"id": i, **en})
        elif viejas["d"][i] != hv:
            res["dialogos"]["cambiados"].append({"id": i, **en, "es_actual": tr["dialogos"].get(i)})
    res["dialogos"]["eliminados"] = [i for i in viejas["d"] if i not in nuevas["d"]]
    es_t = dict(tr["textos"])
    es_t.update({f"{f}|{i}|{p}": v for f, i, p, v in tr.get("extra", [])})
    for k, hv in viejas["t"].items():
        if k not in nuevas["t"]:
            res["textos"]["eliminados"].append(k)
        elif nuevas["t"][k] != hv:
            f, i, p = k.split("|", 2)
            it = next(x for x in data[f]["items"] if (x.get("Id") or x.get("id")) == i)
            res["textos"]["cambiados"].append({"clave": k, "en": get_path(it, p), "es_actual": es_t.get(k)})
    # Documentos nuevos (Ids que no existían): los detecta extract.py sobre el bundle nuevo.
    json.dump(res, open(salida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for g, v in res.items():
        print(g, {k: len(x) for k, x in v.items()})
    print("Guardado", salida)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["generar"]:
        generar()
    elif a[:1] == ["comparar"] and len(a) >= 2:
        comparar(a[1], a[2] if len(a) > 2 else P("cambios_version.json"))
    else:
        print(__doc__)
