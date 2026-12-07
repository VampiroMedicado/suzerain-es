"""Terminología unificada: cada término con una sola forma en español.

Criterio:
  - Personas, marcas, medios y empresas con nombre propio: en inglés, como en el códex
    (Voice of Rizia, Royal Herald, Nedam Mining Group, Pavilion Funds, Little Valgos).
  - Instituciones, partidos, organizaciones, lugares descriptivos y operaciones: en español,
    con la forma del título del códex cuando existe.
REEMPLAZOS se aplica en orden (regex, reemplazo) a diálogos, menús, textos y extras.
"""
import re

B = r"(?<![\wáéíóúñÁÉÍÓÚÑ])"   # borde de palabra que entiende tildes
E = r"(?![\wáéíóúñÁÉÍÓÚÑ])"

_R = [
    # Partidos y organizaciones
    (r"Workers'? Party of Bludia", "Partido de los Trabajadores de Bludia"),
    (r"Partido Obrero de Bludia", "Partido de los Trabajadores de Bludia"),
    (r"Partido Obrero", "Partido de los Trabajadores"),
    (r"Workers'? Party", "Partido de los Trabajadores"),
    (r"Bludish Freedom Front", "Frente de Libertad Bluda"),
    (r"Frente de Liberación Blud[oa]", "Frente de Libertad Bluda"),
    (r"Frente de Libertad Bludo", "Frente de Libertad Bluda"),
    (r"Frente por la Libertad Blud[oa]", "Frente de Libertad Bluda"),
    (r"Bludish Freedom Party", "Partido de la Libertad Bluda"),
    (r"Partido de la Libertad Blud[oi]", "Partido de la Libertad Bluda"),
    (r"National Front Party", "Partido del Frente Nacional"),
    (r"Partido Frente Nacional", "Partido del Frente Nacional"),
    (r"People's Front", "Frente Popular"),
    (r"Radical Equity Front", "Frente de Equidad Radical"),
    (r"Frente Radical por la Equidad", "Frente de Equidad Radical"),
    (r"Red Youth", "Juventud Roja"),
    (r"Old Guards?", "Vieja Guardia"),
    (r"Jóvenes Sordlandeses", "Young Sords"),
    (r"Jóvenes Sords", "Young Sords"),
    (r"Sordish State Corporation", "Corporación Estatal Sordlandesa"),
    (r"Sordish Petroleum", "Petróleo Sordlandés"),
    (r"Petróleo Sordish", "Petróleo Sordlandés"),
    (r"Gasom Corporation", "Corporación Gasom"),
    (r"Lotherberg Group", "Grupo Lotherberg"),
    (r"Alphonso Foundation", "Fundación Alphonso"),
    (r"Ariana Toras Association", "Asociación Ariana Toras"),
    (r"Holsord State University", "Universidad Estatal de Holsord"),
    (r"Magical Eight", "Ocho Mágicos"),
    # Siglas: en inglés, como en la interfaz del juego (USP, BFF, NFP, ATO, MFI)
    (r"PUS", "USP"),
    (r"FLB", "BFF"),
    (r"PFN", "NFP"),
    (r"OTA", "ATO"),
    (r"IFM", "MFI"),
    # Marcas y medios: en inglés
    (r"[Ll]a Voz de Rizia", "Voice of Rizia"),
    (r"Voz de Rizia", "Voice of Rizia"),
    (r"Heraldo Real", "Royal Herald"),
    (r"Grupo Minero Nedam", "Nedam Mining Group"),
    (r"Fondos del Pabellón", "Pavilion Funds"),
    (r"Pequeño Valgos", "Little Valgos"),
    # Lugares
    (r"United Contana", "Contana Unida"),
    (r"Maroon Palace", "Palacio Maroon"),
    (r"Palacio (?:Marrón|Granate)", "Palacio Maroon"),
    (r"Meftiem International Trade Zone", "Zona Comercial Internacional de Meftiem"),
    (r"Zona de Comercio Internacional", "Zona Comercial Internacional"),
    (r"Zona de Comercio", "Zona Comercial"),
    (r"Soll Dam", "Presa Soll"),
    (r"[Pp]resa de Soll", "Presa Soll"),
    (r"presa Soll", "Presa Soll"),
    (r"Camp Domus", "Campamento Domus"),
    (r"(?:[Cc]ampo|campamento) Domus", "Campamento Domus"),
    (r"Blue Mansion", "Mansión Azul"),
    (r"Royal Grounds", "Terrenos Reales"),
    (r"Capitol Park", "Parque del Capitolio"),
    (r"Long Coast", "Costa Larga"),
    (r"Press Club", "Club de Prensa"),
    (r"del Casco Antiguo", "de la Ciudad Vieja"),
    (r"al Casco Antiguo", "a la Ciudad Vieja"),
    (r"[Ee]l Casco Antiguo", "la Ciudad Vieja"),
    (r"Casco Antiguo", "Ciudad Vieja"),
    (r"Old Town", "Ciudad Vieja"),
    # Personas, títulos, operaciones, religión
    (r"Saint Dast", "San Dast"),
    (r"Romus the Red", "Romus el Rojo"),
    (r"Golden Shield", "Escudo Dorado"),
    (r"Total Tranquility", "Tranquilidad Total"),
    (r"nurismo", "Nurity"),
    (r"Nurismo", "Nurity"),
    # Códex vs textos (revisión de congruencia de términos del códex)
    (r"Sordlandia", "Sordland"),
    (r"Jóvenes Sord(?:os|s)?", "Young Sords"),
    (r"Sordish State Corp(?:oration|\.)?", "Corporación Estatal Sordlandesa"),
    (r"Corporación Estatal Sordish", "Corporación Estatal Sordlandesa"),
    (r"(?:la )?Sordish Grid Corporation", "la Corporación de Redes Sordlandesa"),
    (r"Corporaciones Sordish de la Red", "Corporación de Redes Sordlandesa"),
    (r"(mercado|gas natural) sordish", r"\1 sordlandés"),
    (r"Sueño Sordish", "Sueño sordlandés"),
    (r"Partido Popular Rizi(?:an|án)", "Partido Popular Riziano"),
    (r"(oro|vino) rizi(?:an|án)", r"\1 riziano"),
    (r"(sucesión|economía|familia real|nobleza) rizi(?:an|án|ans|na)", r"\1 riziana"),
    (r"F\.S\.R\. de Contana Unida", "R.S.F. de Contana Unida"),
    (r"Contania Unida", "Contana Unida"),
    (r"Pacto de Seguridad Contancano", "Pacto de Seguridad Contanano"),
    (r"contancano", "contanés"),
    (r"contano", "contanés"),
    (r"contanano", "contanés"),
    (r"contanana", "contanesa"),
    (r"contananas", "contanesas"),
    (r"contana(?:no|ne)s|contanenses|contanos", "contaneses"),
    (r"Rumburgo", "Rumburg"),
    (r"kyrutenos", "kyruteanos"),
    (r"morel(?:l?i)?ano", "morellano"),
    (r"morelanos", "morellanos"),
    (r"golconditas", "golcondistas"),
    (r"[Aa]rzobispos", "arciprestes"),       # el original siempre dice Archpriest
    (r"Arzobispo", "Arcipreste"),
    (r"arzobispo", "arcipreste"),
    (r"Día de la Descensión", "Día del Descenso"),
    (r"Festividad del Descenso", "Día del Descenso"),
    (r"de la Descensión", "del Descenso"),
    (r"Imperio [Rr]ezenid", "Imperio rezénida"),
    (r"Imperio Markiano", "Imperio markiano"),
    (r"[Mm]alenyevist", "malenyevista"),
    # Wehlen: el gentilicio es wehlenés/wehlenesa
    (r"Guerra Civil wehlen", "Guerra Civil de Wehlen"),
    (r"wehlena", "wehlenesa"),
    (r"wehlenas", "wehlenesas"),
    (r"wehlenos", "wehleneses"),
    (r"wehleno", "wehlenés"),
    (r"soldados wehlen", "soldados wehleneses"),
    (r"(ejército|bandera|savia|gobierno|pueblo) wehlen", r"\1 de Wehlen"),
]
REEMPLAZOS = [(re.compile(B + a + E), b) for a, b in _R]

# Casos donde el término inglés debe quedar tal cual (nombres que no se tocan aunque coincidan).
EXCEPCIONES = ("FC ", "http")


def aplicar(s, usos=None):
    if not s:
        return s
    for rx, rep in REEMPLAZOS:
        nuevo, n = rx.subn(rep, s)
        if n:
            s = nuevo
            if usos is not None:
                usos[rx.pattern] += n
    return s
