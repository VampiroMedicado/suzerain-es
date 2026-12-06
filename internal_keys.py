"""Campos de los datos del juego que el código usa como claves internas: NO se traducen en los datos
(solo en pantalla, con XUnity). Única definición: la usan build_extra.py, build_bepinex.py, build_plugin.py
y legacy/installer.py."""
import re

# Campos que el código usa como valores internos: enums (CountryRelationsType, MilitaryStrengthType) y los
# nombres de etnias/religiones del mapa (si se traducen, el panel de personaje del capítulo 1 no aparece).
NO_TRADUCIR = re.compile(r"(?:^|\.)(?:Relations|MilitaryStrengthConditions\[\d+\]\.Result|CharacterCustomizationOptionProperties\.Title|DemographicsProperties\.(?:Ethnicity|Religion)Datas\[\d+\]\.Name)$")
