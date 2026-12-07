"""Arma los archivos de XUnity.AutoTranslator (BepInEx) para traducir en pantalla lo que no se puede
traducir en los datos: valores que el juego usa como claves internas y textos que arma el código.

    python build_bepinex.py   ->  out/bepinex_es/BepInEx/{config,Translation}/...

Sin traductor automático: Endpoint vacío, solo usa nuestro diccionario.
"""
import gzip
import importlib.util
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *n: os.path.join(HERE, *n)
SALIDA = P("out", "bepinex_es", "BepInEx")

# Campos que no se traducen en los datos: una sola definición, en el parcheador
import sys
from internal_keys import NO_TRADUCIR  # noqa: E402

# Textos que arma el código (literales de global-metadata.dat) o etiquetas fijas de la interfaz
UI = {
    # Ficha de país, mapa y avisos (textos del código; reportados en v1.0.1)
    "Leader:": "Líder:",
    "Government:": "Gobierno:",
    "Capital:": "Capital:",
    "Official Language(s):": "Idioma(s) oficial(es):",
    "GDP World Rank:": "Puesto mundial en PIB:",
    "Open Country Information": "Ver información del país",
    "Open Event Information": "Ver información del evento",
    "Situations Updated": "Situaciones actualizadas",
    "Policies Updated": "Políticas actualizadas",
    "Stat Decreased": "Estadística en baja",
    "Stat Increased": "Estadística en alza",
    "National Map": "Mapa nacional",
    "Regional Map": "Mapa regional",
    "Last 5 Changes": "Últimos 5 cambios",
    "Last 10 Changes": "Últimos 10 cambios",
    "Last 15 Changes": "Últimos 15 cambios",
    "All Time": "Todo",
    "In Memory Of": "En memoria de",
    "LAUNCHING": "INICIANDO",
    "Turn Save": "Guardado de turno",
    "Autosave": "Autoguardado",
    "Volunteer": "Voluntario",
    "Suzerain Stories: The Neutral Lens OUT NOW!": "¡Suzerain Stories: The Neutral Lens ya disponible!",
    "OPTIONS": "OPCIONES",
    "Options": "Opciones",
    "Windowed": "Ventana",
    "Fullscreen": "Pantalla completa",
    "Borderless": "Sin bordes",
    "On": "Sí",
    "Off": "No",
    "Yes": "Sí",
    "Disabled": "Desactivado",
    "Very Low": "Muy baja",
    "Low": "Baja",
    "Medium": "Media",
    "High": "Alta",
    "Very High": "Muy alta",
    "Hair": "Pelo",
    "Facial Hair": "Vello facial",
    "Attire": "Atuendo",
    "Background": "Fondo",
    "Accessories": "Accesorios",
    "Back": "Volver",
    "Cancel": "Cancelar",
    "Continue": "Continuar",
    "Delete": "Eliminar",
    "Confirm Change": "Confirmar cambio",
    "Confirm Deletion": "Confirmar eliminación",
    "Continue without saving": "Continuar sin guardar",
    "Exit to Main Menu": "Salir al menú principal",
    "Loading...": "Cargando...",
    "Loading map": "Cargando mapa",
    "New Save": "Nueva partida guardada",
    "Return to Bill": "Volver al proyecto de ley",
    "Return to Conversation": "Volver a la conversación",
    "Return to Decision": "Volver a la decisión",
    "Save Limit Reached": "Límite de partidas guardadas",
    "Save File Conflict": "Conflicto de partida guardada",
    "Delete some saves to continue saving your progress.": "Borra algunas partidas guardadas para seguir guardando tu progreso.",
    "You must delete some saves before you can save again.": "Debes borrar algunas partidas guardadas antes de volver a guardar.",
    "You must enter a name.": "Debes escribir un nombre.",
    "You have already signed this decree.": "Ya firmaste este decreto.",
    "Ready for your signature.": "Listo para tu firma.",
    "Decree Available": "Decreto disponible",
    "You still have moves left. Do you want to end the turn?": "Todavía te quedan movimientos. ¿Quieres terminar el turno?",
    "Select one of the following options:": "Elige una de estas opciones:",
    "Select one or none of the following options:": "Elige una de estas opciones o ninguna:",
    "Select any, all or none of the following options:": "Elige las opciones que quieras (todas, algunas o ninguna):",
    "Pick one of the options below to continue the story.": "Elige una de estas opciones para continuar la historia.",
    "Pick one of the options below to start the story.": "Elige una de estas opciones para empezar la historia.",
    "Open City Information":"Ver información de la ciudad",
    "Read the report.": "Leer el informe.",
    "Population:": "Población:",
    "GDP:": "PIB:",
    "Population Ranking:": "Puesto en población:",
    "GDP Ranking:": "Puesto en PIB:",
    "Others": "Otros",
    "You": "Tú",  # nombre del jugador como hablante en los diálogos (se ve «YOU:»)
    "You:": "Tú:",
    "YOU": "TÚ",
    "YOU:": "TÚ:",
    "Currently Active:": "Activo actualmente:",  # en bundles de UI, el extractor no lo levantó
    "Currently Active": "Activo actualmente",
    "Sign": "Firmar",  # botón de las leyes (junto a Veto)
    "SIGN": "FIRMAR",
    "Your Turn": "Tu turno",
    "Week": "Semana",
    "Your Country Calls!": "¡Tu país te llama!",
    "Your people need their leader!": "¡Tu pueblo necesita a su líder!",
    "Do you want to reset the deployment?": "¿Quieres reiniciar el despliegue?",
    "You have unsaved changes in the Training Queue. Are you sure you want to cancel?":
        "Tienes cambios sin guardar en la cola de entrenamiento. ¿Seguro que quieres cancelar?",
    "Are you enjoying Suzerain?": "¿Estás disfrutando de Suzerain?",
    "Are you sure about clearing your notes?": "¿Seguro que quieres borrar tus notas?",
    "Are you sure about signing this decree?": "¿Seguro que quieres firmar este decreto?",
    "Are you sure about your customization choices?": "¿Confirmas tu personalización?",
    "Are you sure about your decisions?": "¿Confirmas tus decisiones?",
    "Are you sure about your initial deployment?": "¿Confirmas tu despliegue inicial?",
    "Are you sure you are done with the decrees you want to enact?": "¿Terminaste con los decretos que quieres promulgar?",
    "Are you sure you want overwrite the save file?": "¿Seguro que quieres sobrescribir la partida guardada?",
    "Are you sure you want to Exit to Desktop?": "¿Seguro que quieres salir al escritorio?",
    "Are you sure you want to change the affiliation?": "¿Seguro que quieres cambiar la afiliación?",
    "Are you sure you want to change the profile picture?": "¿Seguro que quieres cambiar la foto de perfil?",
    "Are you sure you want to change your email?": "¿Seguro que quieres cambiar tu correo electrónico?",
    "Are you sure you want to change your profile name?": "¿Seguro que quieres cambiar tu nombre de perfil?",
    "Are you sure you want to delete the entire campaign?": "¿Seguro que quieres eliminar toda la campaña?",
    "Are you sure you want to delete the entire campaign?<br><br>": "¿Seguro que quieres eliminar toda la campaña?<br><br>",
    "Are you sure you want to delete the save file?": "¿Seguro que quieres eliminar la partida guardada?",
    "Are you sure you want to delete the save file?<br><br>": "¿Seguro que quieres eliminar la partida guardada?<br><br>",
    "Are you sure you want to end the game?": "¿Seguro que quieres terminar la partida?",
    "Are you sure you want to go back to Main Menu?": "¿Seguro que quieres volver al menú principal?",
    "Are you sure you want to keep the settings?": "¿Quieres conservar esta configuración?",
    "Are you sure you want to load the last checkpoint?": "¿Seguro que quieres cargar el último punto de control?",
    "Are you sure you want to request deletion of your data?": "¿Seguro que quieres solicitar la eliminación de tus datos?",
    "Are you sure you want to restart the tutorial?": "¿Seguro que quieres reiniciar el tutorial?",
    "Are you sure you want to restore defaults?": "¿Seguro que quieres restablecer los valores predeterminados?",
}

# Textos con datos variables (expresiones regulares de XUnity)
REGEX = [
    (r"^([0-9]+) selected$", "$1 seleccionados"),
    (r"^([0-9]+/[0-9]+) Assigned$", "$1 asignados"),
    (r"^File Name: (.+)$", "Nombre del archivo: $1"),
    (r"^Version: (.+)$", "Versión: $1"),
    (r"^Campaign: (.+)$", "Campaña: $1"),
    (r"^Current Story: (.+?)\s*Date: (.+)$", "Historia actual: $1\\nFecha: $2"),
    (r"^In Story Selection\s*Date: (.+)$", "En la selección de historia\\nFecha: $1"),
    (r"^Date: (.+)$", "Fecha: $1"),
    (r"^Turn ([0-9]+)$", "Turno $1"),
    (r"^Select at least ([0-9]+) and up to ([0-9]+) of the following options:$", "Elige entre $1 y $2 de estas opciones:"),
    (r"^Select at least ([0-9]+) of the following options:$", "Elige al menos $1 de estas opciones:"),
    (r"^Select none or up to ([0-9]+) of the following options:$", "Elige hasta $1 de estas opciones (o ninguna):"),
    (r"^Select ([0-9]+) of the following options:$", "Elige $1 de estas opciones:"),
    (r"^([0-9]+)(?:st|nd|rd|th)$", "$1.º"),
    (r"^([0-9.,]+) Million$", "$1 millones"),
    (r"^([0-9.,]+) Billion SR$", "$1 mil millones SR"),
    (r"^([0-9.,]+) Million SR$", "$1 millones SR"),
]

MESES = {"Jan": "ene.", "Feb": "feb.", "Mar": "mar.", "Apr": "abr.", "May": "may.", "Jun": "jun.", "Jul": "jul.",
         "Aug": "ago.", "Sep": "sept.", "Oct": "oct.", "Nov": "nov.", "Dec": "dic."}


def regex_fechas():
    """Fechas que arma el código ("Dec 6, 2026, 1:04 PM") en guardados, menú principal y perfil."""
    r = []
    for en, es in MESES.items():
        f = rf"{en} ([0-9]+), ([0-9]+), ([0-9:]+) (AM|PM)"
        d = lambda a, b, c: f"${a} {es} ${b}, ${c}"
        r += [(rf"^Current Story: (.+?)\s*Date: {f}$", "Historia actual: $1\\nFecha: " + d(2, 3, 4) + " $5"),
              (rf"^In Story Selection\s*Date: {f}$", "En la selección de historia\\nFecha: " + d(1, 2, 3) + " $4"),
              (rf"^Date: {f}$", "Fecha: " + d(1, 2, 3) + " $4"),
              (rf"^Last Login: {f}$", "Último inicio de sesión: " + d(1, 2, 3) + " $4"),
              (rf"^Turn ([0-9]+) - {f}$", "Turno $1 - " + d(2, 3, 4) + " $5"),
              (rf"^(.+) - {f}$", "$1 - " + d(2, 3, 4) + " $5"),
              (rf"^{f}$", d(1, 2, 3) + " $4")]
    return r


CONFIG = """[Service]
Endpoint=
FallbackEndpoint=

[General]
Language=es
FromLanguage=en

[Files]
Directory=Translation\\{Lang}\\Text
OutputFile=Translation\\{Lang}\\Text\\_AutoGeneratedTranslations.txt

[TextFrameworks]
EnableUGUI=True
EnableUIElements=True
EnableNGUI=True
EnableTextMeshPro=True
EnableTextMesh=False
EnableIMGUI=False

[Behaviour]
EnableUIResizing=False
ForceUIResizing=False
UseStaticTranslations=False
EnableSilentMode=True
TranslationPostProcessing=ReplaceHtmlEntities
OutputUntranslatableText=False

[Texture]
EnableTextureTranslation=False
EnableTextureDumping=False
"""


def esc(s):
    return s.replace("\\", "\\\\").replace("=", "\\=").replace("\n", "\\n")


def main():
    T = {}
    for i in range(1, 10):
        f = P(f"extra_es_{i}.py")
        if os.path.exists(f):
            spec = importlib.util.spec_from_file_location(f"t{i}", f)
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            T.update(m.T)
    pares = {}
    for f, i, p, en in json.load(open(P("extra_ptr.json"), encoding="utf-8")):
        if NO_TRADUCIR.search(p) and T.get(en) and T[en] != en:
            pares[en] = T[en]
    datos = len(pares)
    for k, v in UI.items():
        pares.setdefault(k, v)
    # Menús fijos de los bundles de interfaz (ui_es.py): desde la v2.0 no se parchean los archivos, van acá.
    menus = 0
    tr = json.load(gzip.open(P("out", "translation_es.json.gz"), "rt", encoding="utf-8"))
    for lista in tr.get("ui", {}).values():
        for _pid, _off, en, es in lista:
            if es and es != en and en not in pares:
                pares[en] = es
                menus += 1
    os.makedirs(os.path.join(SALIDA, "config"), exist_ok=True)
    tdir = os.path.join(SALIDA, "Translation", "es", "Text")
    os.makedirs(tdir, exist_ok=True)
    with open(os.path.join(SALIDA, "config", "AutoTranslatorConfig.ini"), "w", encoding="utf-8") as fh:
        fh.write(CONFIG)
    with open(os.path.join(tdir, "suzerain_es.txt"), "w", encoding="utf-8") as fh:
        fh.write("// Suzerain en español: textos que se traducen en pantalla (no en los datos del juego)\n")
        for en, es in pares.items():
            fh.write(f"{esc(en)}={esc(es)}\n")
        # porcentajes de etnias y religiones ("Sordish: 43.8%"): el nombre es un valor interno
        for en, es in list(pares.items())[:datos]:
            fh.write(f'r:"^{re.escape(en)}: ([0-9.,]+%)$"={esc(es)}: $1\n')
        for a, b in regex_fechas() + REGEX:
            fh.write(f'r:"{a}"={b}\n')
    print(f"bepinex: {datos} valores internos + {len(pares) - datos - menus} textos de interfaz + {menus} menús + "
          f"{len(REGEX)} regex")
    empaquetar()


# Ajustes de BepInEx.cfg: Unity 6000.3.27 no tiene librerías base publicadas (404); las de 6000.3.26 sirven.
CFG_BEPINEX = """[IL2CPP]
UnityBaseLibrariesSource = https://unity.bepinex.dev/libraries/6000.3.26.zip

[Logging.Console]
Enabled = false
"""


def empaquetar():
    """out/bepinex_es.zip = BepInEx 6 IL2CPP + XUnity.AutoTranslator + nuestra configuración y diccionario."""
    import zipfile
    destino = P("out", "bepinex_es.zip")
    vistos = set()
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        def poner(nombre, datos):
            if nombre not in vistos:
                vistos.add(nombre)
                z.writestr(nombre, datos)
        # primero lo nuestro, para que gane sobre lo de terceros
        poner("BepInEx/config/BepInEx.cfg", CFG_BEPINEX)
        for raiz, _, archivos in os.walk(SALIDA):
            for a in archivos:
                p = os.path.join(raiz, a)
                poner("BepInEx/" + os.path.relpath(p, SALIDA).replace("\\", "/"), open(p, "rb").read())
        for zf in ("bepinex.zip", "xunity.zip"):
            with zipfile.ZipFile(P("third_party", zf)) as src:
                for i in src.infolist():
                    if not i.is_dir():
                        poner(i.filename, src.read(i))
    print(f"paquete: {destino} ({len(vistos)} archivos, {os.path.getsize(destino) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
