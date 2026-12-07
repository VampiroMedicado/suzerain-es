"""Une las traducciones de interfaz (extra_es_*.py) y arma la sección "extra" del paquete.

Uso: python build_extra.py   (después de extract_extra.py y polish.py)

Agrega a translation_es_final.json:
  "extra":    [[archivo, Id, ruta, texto_es], ...]  textos de interfaz/datos
  "keywords": {Id_codex: [palabras clave en español]}  se SUMAN a las inglesas, para que
              el códex resalte los términos en el texto traducido.
"""
import collections
import importlib.util
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, n)


DIRECTO = []  # entradas [archivo, id, ruta, es] de los extra_es_*.py (lista D)


def load_T():
    T = {}
    for i in range(1, 10):
        f = P(f"extra_es_{i}.py")
        if not os.path.exists(f):
            continue
        spec = importlib.util.spec_from_file_location(f"t{i}", f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        DIRECTO.extend(getattr(m, "D", []))
        for k, v in m.T.items():
            if k in T and T[k] != v:
                print("Duplicado con distinto valor:", k)
            T[k] = v
    return T


def main():
    T = load_T()
    tr = json.load(open(P("translation_es_final.json"), encoding="utf-8"))
    ptrs = json.load(open(P("extra_ptr.json"), encoding="utf-8"))
    corpus = json.load(open(P("corpus.json"), encoding="utf-8"))
    textos = tr["textos"]

    # Títulos del códex: inglés -> español (los traducidos en la tanda principal)
    codex_title = {}
    codex_items = {}
    for t in corpus["textos"]:
        if t["file"] == "CodexEntryData":
            codex_items[t["id"]] = t
            for c in t["campos"]:
                if c["ptr"].endswith("CodexEntryProperties.Title"):
                    es = textos.get(f"CodexEntryData|{t['id']}|{c['ptr']}")
                    if es:
                        codex_title[c["text"]] = es

    extra, sin = [], collections.Counter()
    for f, iid, ptr, en in ptrs:
        if ptr.endswith("CodexEntryTitle"):
            es = codex_title.get(en)
        else:
            es = T.get(en)
        if es is None:
            sin[en] += 1
            continue
        if es != en:
            extra.append([f, iid, ptr, es])

    # Palabras clave del códex: se agregan variantes en español que aparecen en el texto traducido.
    import terminology  # las palabras clave se comparan con el texto ya unificado
    es_text = terminology.aplicar("\n".join(v["text"] for v in tr["dialogos"].values()) + "\n"
                                  + "\n".join(textos.values()))
    # Cargo + nombre ("President Rayne" -> "presidente Rayne"/"presidenta Rayne"): todas las formas,
    # en minúscula y mayúscula; solo quedan las que aparecen en el texto traducido.
    pref = [("Vice President ", "vicepresidente", "vicepresidenta"), ("President ", "presidente", "presidenta"),
            ("King ", "rey"), ("Queen Mother ", "reina madre"), ("Queen ", "reina"), ("Prince ", "príncipe"),
            ("Princess ", "princesa"), ("General ", "general"), ("Chancellor ", "canciller"),
            ("Grand Duke ", "gran duque"), ("Duke ", "duque"), ("Colonel ", "coronel"),
            ("Mr. ", "señor"), ("Mrs. ", "señora"), ("Ms. ", "señora", "señorita"), ("Dr. ", "doctor", "doctora"),
            ("Prime Minister ", "primer ministro", "primera ministra"), ("Minister ", "ministro", "ministra"),
            ("Lord ", "lord"), ("Lady ", "lady"), ("Duchess ", "duquesa"), ("Captain ", "capitán", "capitana"),
            ("Governor ", "gobernador", "gobernadora"), ("Chairman ", "presidente", "camarada"),
            ("Comrade ", "camarada"), ("Chief Justice ", "presidente de la Corte"), ("Justice ", "juez", "jueza"),
            ("Baroness ", "baronesa"), ("Baron ", "barón"), ("Countess ", "condesa"), ("Count ", "conde"),
            ("Supreme Wiseman ", "sabio supremo", "Sabio Supremo"), ("Grand Wiseman ", "gran sabio", "Gran Sabio"),
            ("St. ", "San", "Santa"), ("Aunt ", "tía"), ("Uncle ", "tío"), ("Father ", "padre"),
            ("Sister ", "hermana"), ("Senator ", "senador", "senadora"), ("Mayor ", "alcalde", "alcaldesa")]
    # Gentilicios e ideologías: el español los declina (sordlandés, sordlandesa, sordlandeses...), así que
    # la palabra clave inglesa ("Sordish") no aparece en el texto traducido. Se suman todas las formas.
    def formas(*raices):
        out = []
        for r in raices:
            out += [r, r[0].upper() + r[1:]]
        return out
    G = {"Sordish": formas("sordlandés", "sordlandesa", "sordlandeses", "sordlandesas"),
         "Rizian": formas("riziano", "riziana", "rizianos", "rizianas"),
         "Arcasian": formas("arcasiano", "arcasiana", "arcasianos", "arcasianas"),
         "Palesian": formas("palesiano", "palesiana", "palesianos", "palesianas"),
         "Lespian": formas("lespiano", "lespiana", "lespianos", "lespianas"),
         "Contanan": formas("contanés", "contanesa", "contaneses", "contanesas", "contanano"),
         "Valgish": formas("valgos"),  # "valgo"/"valga" también son verbos (valer)
         "Kyrutean": formas("kyruteano", "kyruteana", "kyruteanos", "kyruteanas"),
         "Rumburgian": formas("rumburgués", "rumburguesa", "rumburgueses", "rumburguesas"),
         "Agnolian": formas("agnoliano", "agnoliana", "agnolianos", "agnolianas"),
         "Morellan": formas("morellano", "morellana", "morellanos", "morellanas"),
         "Derdian": formas("derdiano", "derdiana", "derdianos", "derdianas"),
         "Zanzan": formas("zanzano", "zanzana", "zanzanos", "zanzanas"),
         "Nibiyan": formas("nibiyano", "nibiyana", "nibiyanos", "nibiyanas"),
         "Qinali": formas("qinalí", "qinalíes"),
         "Anrakan": formas("anrakano", "anrakana", "anrakanos", "anrakanas"),
         "Galmish": formas("galmés", "galmesa", "galmeses", "galmesas"),
         "Bludish": formas("bludo", "bluda", "bludos", "bludas"),
         "Wehlish": formas("wehlenés", "wehlenesa", "wehleneses", "wehlenesas")}
    for raiz, es_ in (("Golcondist", "golcondista"), ("Sollist", "sollista"), ("Wruhecist", "wruhecista"),
                      ("Dastnurist", "dastnurista"), ("Malenyevist", "malenyevista"), ("Zaranist", "zaranista"),
                      ("Nurist", "nurista"), ("Totalist", "totalista"), ("Wruhecist", "wruhecista")):
        G[raiz] = G[raiz + "s"] = formas(es_, es_ + "s")
    G["Contana"] = ["Contana Unida"]
    # Nombres que la traducción usa más cortos o con artículo
    G.update({"Special Zone": ["Zona Especial"], "The Assembly": ["la Asamblea", "La Asamblea"],
              "The Court": ["la Corte", "La Corte"], "Markian Empire": ["Imperio markiano"],
              "Rezenid Empire": ["Imperio rezénida"], "Kingdom of Sordland": ["Reino de Sordland"],
              "Contanan Security Pact": ["Pacto de Seguridad Contanano"],
              "Rizian Intelligence": ["Inteligencia de Rizia", "Inteligencia Riziana"],
              "the Azaros": ["los Azaro", "Los Azaro"], "the Sazons": ["los Sazon", "Los Sazon"],
              "the Toras": ["los Toras", "Los Toras"], "Toras'": ["los Toras", "Los Toras"]})
    G["United Contana"] = ["Contana Unida"]
    vistos = {}

    def aparece(c):
        if c not in vistos:
            vistos[c] = re.search(r"(?<!\w)" + re.escape(c) + r"(?!\w)", es_text) is not None
        return vistos[c]

    keywords = {}
    import UnityPy  # leer las palabras clave originales
    env = UnityPy.load(P("original_en.bundle"))
    for o in env.objects:
        if o.type.name == "TextAsset" and o.read().m_Name == "CodexEntryData":
            items = json.loads(o.read().m_Script)["items"]
            break
    for it in items:
        props = it.get("CodexEntryProperties", {})
        kws = props.get("Keywords") or []
        if not kws:
            continue
        cand = []
        es_title = codex_title.get(props.get("Title", ""))
        if es_title:
            cand.append(es_title)
            # "3 - (1113-1630) Imperio markiano" / "El Pacto de..." -> sin número ni artículo
            corto = re.sub(r"^(?:\d+ - )?(?:\([^)]*\) )?(?:El |La |Los |Las )?", "", es_title)
            cand += [corto, corto[0].upper() + corto[1:]] if corto else []
        for k in kws:
            k = k.strip()
            if k in T:
                cand.append(T[k])
            if k in codex_title:
                cand.append(codex_title[k])
            cand += G.get(k, [])
            for a, *bs in pref:
                if k.startswith(a):
                    for b in bs:
                        cand += [b + " " + k[len(a):], b[0].upper() + b[1:] + " " + k[len(a):]]
                    break
            if k.startswith("The ") and k[4:] in codex_title:
                cand.append(codex_title[k[4:]])
        nuevos = []
        for c in cand:
            c = terminology.aplicar(c.strip())
            if c and c not in kws and c not in nuevos and aparece(c):
                nuevos.append(c)
        if nuevos:
            keywords[it["Id"]] = nuevos

    # Variables de texto y retoques de frase
    spec = importlib.util.spec_from_file_location("vars", P("extra_variables.py"))
    mv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mv)
    usos = collections.Counter()
    for a, b in mv.FRASES:
        for k, v in tr["dialogos"].items():
            for f in ("text", "menu"):
                if a in v[f]:
                    v[f] = v[f].replace(a, b); usos[a] += 1
        for k, v in list(textos.items()):
            if a in v:
                textos[k] = v.replace(a, b); usos[a] += 1
    for a, _ in mv.FRASES:
        print(f"  retoque x{usos[a]}: {a[:60]}")

    ya = {(f, i, p) for f, i, p, _ in extra}
    extra += [d for d in DIRECTO if tuple(d[:3]) not in ya]
    # Terminología unificada (terminology.py) en todo: diálogos, menús, textos y extras
    import terminology
    tusos = collections.Counter()
    for v in tr["dialogos"].values():
        v["text"] = terminology.aplicar(v["text"], tusos)
        v["menu"] = terminology.aplicar(v["menu"], tusos)
    for k in textos:
        textos[k] = terminology.aplicar(textos[k], tusos)
    for e in extra:
        if e[0] != "CodexEntryData" or not e[2].endswith("Keywords"):
            e[3] = terminology.aplicar(e[3], tusos)
    print(f"  terminología: {sum(tusos.values())} reemplazos en {len(tusos)} reglas")

    # Comillas: si la línea inglesa entera va entre comillas, la española también
    en_lin = {l["id"]: l for d in corpus["dialogos"] for l in d["lineas"]}
    Q = '"“”'
    ncom = 0
    for i, v in tr["dialogos"].items():
        l = en_lin.get(i)
        if not l:
            continue
        for f, ef in (("text", "text"), ("menu", "menu")):
            e, s_ = (l.get(ef) or "").strip(), v[f].strip()
            if len(e) > 2 and e[0] in Q and e[-1] in Q and e[1:-1].count('"') + e[1:-1].count("“") == 0                     and s_ and s_[0] not in Q + "«":
                v[f] = '"' + s_ + '"'
                ncom += 1
    print(f"  comillas repuestas: {ncom}")

    # Correcciones a mano de la revisión (review_fixes.py)
    import review_fixes as cr
    for i, campos in cr.DIALOGOS.items():
        if i in tr["dialogos"]:
            tr["dialogos"][i].update(campos)
        else:
            print("  corrección para Id inexistente:", i)
    for k, v in cr.TEXTOS.items():
        f, i, p_ = k.split("|", 2)
        extra = [e for e in extra if (e[0], e[1], e[2]) != (f, i, p_)]
        extra.append([f, i, p_, v])
    print(f"  correcciones a mano: {len(cr.DIALOGOS)} diálogos, {len(cr.TEXTOS)} textos")

    # Subtítulo de región de las ciudades del mapa ("Lorren Region"): solo el nombre. El gráfico de
    # Demografía agrupa por este texto y lo corta a ~10 letras ("Región de ..."); además tiene que ser
    # idéntico en todas las ciudades de la región o la región sale partida en dos.
    n = 0
    for k, v in tr["textos"].items():
        if k.endswith("|MapTokenProperties.Subtitle") and v.startswith("Región de "):
            tr["textos"][k] = {"Holsord Mayor": "Gran Holsord"}.get(v[10:], v[10:])
            n += 1
    print(f"  regiones del mapa: {n}")
    # Campos que el código usa como claves internas: no se traducen en los datos (se traducen en
    # pantalla con BepInEx, ver build_bepinex.py). Una sola definición, en el parcheador.
    import sys
    from internal_keys import NO_TRADUCIR
    antes = len(extra)
    extra = [e for e in extra if not NO_TRADUCIR.search(e[2])]
    print(f"  campos enum excluidos: {antes - len(extra)}")
    tr["extra"] = extra
    tr["keywords"] = keywords
    tr["variables"] = mv.V
    json.dump(tr, open(P("translation_es_final.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"extra: {len(extra)} textos · palabras clave nuevas en {len(keywords)} entradas del códex "
          f"({sum(len(v) for v in keywords.values())} en total)")
    print(f"Sin traducción (quedan igual): {len(sin)}")
    for k, n in sin.most_common():
        print("   ", repr(k))


if __name__ == "__main__":
    main()
