"""Textos que la extracción no tomó: descripciones de las historias y títulos de capítulo/turno.

D = [[archivo, id, ruta, texto_es]]  (se agregan tal cual a la sección "extra")
"""
T = {}

SORD = "0xD6FA8EE957B481AD"
RIZ = "0x1D46D30C34279837"
TNL = "0x5375F874320B8BE7"

_turnos = {
    SORD: ["Capítulo I:<br>Presidente Rayne", "Unos días después...", "Las pruebas de la democracia",
           "Capítulo II: Una nueva Sordland", "Equilibrio de poder en Merkopa Oriental",
           "La riqueza de las naciones", "Capítulo III: Víctimas del cambio", "Revelaciones",
           "Capítulo IV: Jaque mate", "La voluntad del Estado", "Un tiempo después..."],
    RIZ: ["Capítulo I:<br>Rey Romus", "El Reino Dorado", "Lazos rotos", "Capítulo II:<br>Entre mares",
          "Meditaciones", "En costas de oro", "El arte de la guerra", "Capítulo III: Leviatán",
          "El príncipe", "Capítulo IV: Sila Orica", None],  # el último es una variable
    TNL: ["Capítulo I:", "La primera temporada", "Capítulo II: La opinión pública", "Noticias de Rika",
          "Capítulo III: La fabricación del consenso"],
}

D = [["_GameFlow", gid, f"Turns[{i}].TransitionTitle", t]
     for gid, ts in _turnos.items() for i, t in enumerate(ts) if t]

D += [
    ["StoryPackDetails", "0x0100006A000017BC", "StoryPackProperties.LeaderDescription",
     "Anton Rayne fue elegido 4.º presidente de Sordland en plena recesión, entre reclamos de reformas y "
     "presiones externas. Su victoria llegó tras una campaña centrada en dar vuelta la página y en "
     "recuperarse de las penurias económicas, un mensaje que caló hondo en un electorado dividido.\n\n"
     "Ahora, mientras su gobierno toma forma, la incertidumbre ronda los pasillos del poder. Rayne se "
     "enfrenta a una nación agobiada por el desgaste de sus instituciones, un optimismo cauteloso y la "
     "silenciosa urgencia del cambio."],
    ["StoryPackDetails", "0x0100006A000017CE", "StoryPackProperties.LeaderDescription",
     "El rey Romus Toras ha ascendido al trono. Su reinado comienza entre conflictos geopolíticos, "
     "disputas entre las casas nobles y reclamos para recuperar las tierras perdidas. Nacido en el "
     "privilegio pero coronado en plena crisis, Romus hereda un reino convulsionado y la carga de "
     "restaurar el prestigio quebrado del Reino Dorado.\n\n"
     "La economía de recursos naturales está estancada, el gasto social ahoga al tesoro y los rumores de "
     "reforma suenan cada vez más fuerte en la corte y en el país. Heredero de un legado tan venerado "
     "como discutido, deberá conducir un reino atrapado entre la tradición y la transformación."],
    ["StoryPackDetails", "0x3D2D3EDEEFB2CFD0", "StoryPackProperties.LeaderDescription",
     "Ilias Moris ocupa la silla de conductor de The Neutral Lens, el nuevo programa de televisión de "
     "Geopolitico, emitido desde la neutral Konstantium. Periodista de oficio, ahora se pone frente a la "
     "cámara mientras la cadena apuesta por la televisión para llegar a un público más amplio.\n\n"
     "Sede de embajadas, bancos y de la Alianza de Naciones, Konstantium no escasea de gente interesada "
     "en cómo se cuentan las noticias. Con un equipo pequeño y un espacio semanal que llenar, Moris "
     "deberá decidir qué clase de periodista quiere ser y cuánto vale la neutralidad."],
    ["StoryPackDetails", "0x0100006A000017CE", "StoryPackProperties.QuoteAuthor", "Anónimo"],
]

# Traducciones que la tanda principal dejó cortadas (detectadas por difficulty.py: "largo raro").
D += [
    ["CodexEntryData", "0x0100006500009979", "CodexEntryProperties.Description",
     "En el año 684 AH, San Dast, una figura espiritual de la región de Jathlas, afirmó haber recibido una "
     "revelación divina, lo que marcó el inicio de la fe nurista y la conmemoración del Día del Descenso. "
     "Durante 16 años, Dast reunió a 30 discípulos, entre ellos el destacado Wruhec, y difundió los "
     "\"11 Pilares\", que formaron la base de su doctrina. Este período fue crucial para establecer las "
     "creencias y prácticas fundamentales que darían forma al futuro del Nurity.\n\n"
     "El cisma entre Dast y Wruhec, conocido como la Divergencia, surgió por diferencias sobre cómo difundir "
     "el mensaje divino. Dast prefería la transmisión oral, dado el analfabetismo generalizado, mientras que "
     "Wruhec insistía en ponerlo por escrito. El desacuerdo provocó una ruptura: Wruhec y 9 discípulos se "
     "marcharon para propagar su propia interpretación del Nurity. Dast, aunque no se opuso abiertamente, "
     "tampoco respaldó su viaje. Los discípulos restantes se quedaron con él, y Dast envió a 15 de ellos por "
     "toda Merkopa a difundir sus enseñanzas, aprovechando la tradición oral que predominaba en la región.\n\n"
     "Al final de su vida, San Dast intentó reconciliarse con Wruhec, pero su muerte prematura durante el "
     "viaje lo impidió. Su partida fue llorada por multitudes, con un gran funeral, y Wruhec guardó un ayuno "
     "de un mes en su honor, práctica que con el tiempo se convirtió en el ayuno tradicional del Día del "
     "Descenso.\n\n"
     "El posterior asesinato de Wruhec, que se sospecha fue orquestado por Karav, un discípulo desencantado, "
     "ahondó aún más la división dentro del Nurity y desembocó en las primeras guerras santas entre las "
     "facciones dastnurista y wruhecista, con lo que comenzó el turbulento Período de las Lágrimas."],
    ["TokenStatusEffectData", "0x010000900000014D", "TokenStatusEffectProperties.Subtitle",
     "A Lachaven se la suele llamar \"La Puerta\", ya que es uno de los mayores puertos comerciales y centros "
     "de comercio de Merkopa Oriental. Este estatus simbólico se ha consolidado tras décadas de intensa y "
     "constante actividad económica, cultural y diplomática."],
]
