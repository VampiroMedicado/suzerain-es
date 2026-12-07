"""Pule translation_es.json y genera translation_es_final.json (lo que usa el mod).

Uso:  python polish.py

- Comillas tipográficas (« » “ ”) -> comillas rectas; comillas escapadas (\") -> simples (').
- Encabezados de lugar "Lugar|Momento" del narrador: una sola traducción por encabezado.
- Menús que el modelo dejó vacíos: se restauran (los de solo espacios quedan como en el original).
- Correcciones a mano de las pocas líneas que salieron mal (MANUAL).
"""
import collections
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, n)

MESES = {"January": "Enero", "February": "Febrero", "March": "Marzo", "April": "Abril", "May": "Mayo",
         "June": "Junio", "July": "Julio", "August": "Agosto", "September": "Septiembre",
         "October": "Octubre", "November": "Noviembre", "December": "Diciembre"}

# Encabezados que el voto mayoritario no resuelve bien.
ENCABEZADOS = {
    "Geopolitico|Coverage Room": "Geopolitico|Sala de cobertura",
    "Geopolitico Studios|Friday Evening": "Geopolitico Studios|Viernes por la noche",
    "Ilias' Apartment|Little Valgos": "Apartamento de Ilias|Little Valgos",
    "Ilias' Apartment|Weekday In Konstantium": "Apartamento de Ilias|Día de semana en Konstantium",
    "Apartment|Friday Evening": "Apartamento|Viernes por la noche",
    "Pub Manos|Friday Evening": "Pub Manos|Viernes por la noche",
    "The Press Club|Friday Evening": "The Press Club|Viernes por la noche",
    "The Alliance Bar|Friday Evening": "The Alliance Bar|Viernes por la noche",
    "1964|Antel Rock Prison": "1964|Prisión de Antel Rock",
}

# id -> {"menu": ..., "text": ...} (solo las claves que cambian)
MANUAL = {
    # Opciones de una escena que volvieron vacías
    "0x010000EC0000C2A9": {"text": "Avanzar entre las filas de contenedores. (Éxito)"},
    "0x010000EC0000C2C1": {"text": "Cruzar rápido el muelle abierto. (Éxito arriesgado)"},
    "0x010000EC0000C2C7": {"text": "Subirse a los contenedores para ver mejor. (Camino alternativo)"},
    "0x010000EC0000C2BB": {"text": "Seguir el camino de un montacargas hacia el fondo del patio. (Posible fracaso)"},
    "0x010000EC0000C2B5": {"text": "Dirigirse al edificio de oficinas. (Éxito)"},
    "0x010000EC0000C2CD": {"text": "Esperar a que pase la patrulla. (Éxito más seguro)"},
    "0x010000EC0000C2D3": {"text": "Ir hacia el edificio cruzando el patio. (Riesgo)"},
    "0x010000EC0000C2D9": {"text": "Entrar en un depósito cercano. (Desvío temporal)"},
    "0x010000EC0000C266": {"text": "Fotografiar los documentos. (Éxito)"},
    "0x010000EC0000C26C": {"text": "Robar los archivos directamente. (Riesgo de que lo descubran después)"},
    "0x010000EC0000C272": {"text": "Memorizar los datos clave. (Menos pruebas después)"},
    "0x010000EC0000C278": {"text": "Buscar más registros. (Riesgo de que aparezca un guardia)"},
    # Corchetes de efecto
    "0x010000C800032CFA": {"text": "\"Usted admitió en una ocasión que entró en política para evitar las acusaciones de "
                                   "corrupción mientras sus negocios estaban bajo investigación. ¿Se arrepiente de "
                                   "esa declaración ahora que ocupa el cargo?\""},
    "0x010000C800033B74": {"text": "\"Señor primer ministro, unos hombres me golpearon y me advirtieron expresamente "
                                   "que no diera nombres. Eso pasó después de que mencioné a Sarconi en nuestro "
                                   "debate. Rezio Sarconi, su donante.\" [Fuera del guion]"},
    "0x010000980000EE0B": {"text": "\"Comprendo su preocupación por Wehlen, Hugo, pero creo que no nos queda más "
                                   "remedio que cambiar el foco y convertir a Pales en nuestra prioridad número "
                                   "uno.\" [-1 Presupuesto]"},
    # Etiqueta inventada
    "0x010000520004DD03": {"text": "\"Es una lástima que no podamos usar el {RiziaDLCText.RoyalJet} aquí. Ya me había "
                                   "acostumbrado a viajar con estilo.\""},
    # Menús de jugador que faltaban
    "0x010000EC000207BF": {"menu": "No responder."},
    "0x010000C80002D0A6": {"menu": "No insistir."},
    "0x0100002F000007D3": {"menu": "\"No está autorizado a asistir a esta reunión. Continuemos.\"\r\n"},
    # Sin traducir / demasiado recortadas
    "0x0100009E00009345": {"text": "\"No. Por ahora no.\""},
    "0xE82A76926B348A60": {"text": "...\"El primer ministro de Qinal promete el proyecto del siglo\"."},
    "0x0100000000020403": {"menu": "\"Symon, usted se merece buena parte del mérito. Después de todo, la idea fue suya.\"",
                           "text": "\"Symon, usted se merece buena parte del mérito. Después de todo, la idea fue suya.\""},
    "0x010000060005010A": {"menu": "\"No me preocupa. Esperemos a que pase. En algún momento van a parar y todo va a estar bien.\"",
                           "text": "\"No me preocupa. Esperemos a que pase. En algún momento van a parar y todo va a estar bien.\""},
    "0x0100000600048F1C": {"text": "\"Muy bien. Le tomo la palabra.\""},
    "0x0100000300044DBD": {"menu": "\"¿Está todo bien contigo?\"", "text": "\"¿Está todo bien contigo?\""},
}

TIPOGRAFICAS = str.maketrans({"«": '"', "»": '"', "“": '"', "”": '"', "„": '"'})

# Letras cirílicas que el modelo coló en palabras latinas ("rizianа", "Ellа"): se ven iguales pero
# rompen búsquedas y palabras clave del códex.
CIRILICAS = str.maketrans("аеорсхуіАЕОРСХТМНКВ", "aeopcxyiAEOPCXTMHKB") | {ord("т"): "t"}
import re as _re
_MIXTA = _re.compile(r"\w*[a-zA-Záéíóúñ]\w*[Ѐ-ӿ]\w*|\w*[Ѐ-ӿ]\w*[a-zA-Záéíóúñ]\w*")


def latinizar(s):
    return _MIXTA.sub(lambda m: m.group(0).translate(CIRILICAS), s) if s else s


def main():
    corpus = json.load(open(P("corpus.json"), encoding="utf-8"))
    tr = json.load(open(P("translation_es.json"), encoding="utf-8"))
    D, T = tr["dialogos"], tr["textos"]

    # 1) Encabezados de lugar: voto mayoritario + correcciones
    votos = collections.defaultdict(collections.Counter)
    lineas = {}
    for d in corpus["dialogos"]:
        for l in d["lineas"]:
            lineas[l["id"]] = l
            m = l["menu"].strip()
            if "|" in m and D[l["id"]]["menu"].strip():
                votos[m][D[l["id"]]["menu"].strip()] += 1
    mapa = {}
    for src, c in votos.items():
        es = ENCABEZADOS.get(src) or c.most_common(1)[0][0]
        a, _, b = es.partition("|")
        b = MESES.get(src.partition("|")[2], b)  # "1961|May" -> "1961|Mayo"
        b = b.replace("Antel Rock Prison", "Prisión de Antel Rock")  # "1958|Antel Rock Prison"
        mapa[src] = f"{a}|{b}"
    for src in ENCABEZADOS:
        mapa.setdefault(src, ENCABEZADOS[src])

    cambios = collections.Counter()
    for k, t in D.items():
        l = lineas[k]
        m = l["menu"]
        if "|" in m.strip():
            nuevo = mapa.get(m.strip(), t["menu"].strip() or m.strip())
            # conserva el espacio en blanco original alrededor
            nuevo = m[:len(m) - len(m.lstrip())] + nuevo + m[len(m.rstrip()):]
            if nuevo != t["menu"]:
                t["menu"] = nuevo
                cambios["encabezado"] += 1
        elif m and not m.strip():
            if t["menu"] != m:
                t["menu"] = m
                cambios["menu en blanco"] += 1
        for f in ("menu", "text"):
            # El modelo escapó las comillas internas (\"...\"); el inglés usa comillas simples para citas internas.
            v = latinizar(t[f].replace('\\"', "'").translate(TIPOGRAFICAS))
            if v != t[f]:
                t[f] = v
                cambios["comillas"] += 1
        # Menú que quedó en inglés: si en el original es idéntico al texto y el texto sí se tradujo, se copia.
        if (m.strip() and m.strip() == l["text"].strip() and t["menu"].strip().strip('"') == m.strip().strip('"')
                and t["text"].strip() and t["text"].strip() != l["text"].strip()):
            t["menu"] = m[:len(m) - len(m.lstrip())] + t["text"].strip() + m[len(m.rstrip()):]
            cambios["menú en inglés"] += 1
        if k in MANUAL:
            t.update(MANUAL[k])
            cambios["manual"] += 1
    for k, v in T.items():
        nv = latinizar(v.translate(TIPOGRAFICAS))
        if nv != v:
            T[k] = nv
            cambios["comillas (textos)"] += 1

    # 2) Controles: nada vacío donde el original tiene texto, menús presentes
    faltan = [k for k, l in lineas.items() if l["text"].strip() and not D[k]["text"].strip()]
    sin_menu = [k for k, l in lineas.items() if l["menu"] and not D[k]["menu"]]
    with open(P("translation_es_final.json"), "w", encoding="utf-8") as f:
        json.dump(tr, f, ensure_ascii=False, indent=0)
    print("Cambios:", dict(cambios))
    print(f"Textos vacíos: {len(faltan)} · menús faltantes: {len(sin_menu)}")
    print("Guardado translation_es_final.json")


if __name__ == "__main__":
    main()
