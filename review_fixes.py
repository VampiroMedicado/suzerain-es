"""Correcciones a mano de la revisión de textos difíciles (difficulty.py) y del voseo peninsular.

DIALOGOS = {Id: {"text": ..., "menu": ...}}   (solo las claves presentes se reemplazan)
TEXTOS   = {"archivo|Id|ruta": texto}
Se aplican en build_extra.py después de la terminología.
Fórmulas ceremoniales que se dejan con "vosotros" a propósito: "os proclamo soberano rey",
"Levantaos, rey Romus", "¡...uníos!", "Vuestra Majestad".
"""

DIALOGOS = {
    # "Gentlemen's Club" quedó en inglés
    "0x0100003100004CBD": {"text": "\"Me importa el fondo, no la forma, Lucian. La imagen no significa nada para mí.\"", "menu": "\"Me importa el fondo, no la forma, Lucian. La imagen no significa nada para mí.\""},  # man of substance
    "0x010000310000408A": {"text": "\"Me importa el fondo, no la forma, Lucian. La imagen no significa nada para mí.\"", "menu": "\"Me importa el fondo, no la forma, Lucian. La imagen no significa nada para mí.\""},  # man of substance
    "0x01000031000043D3": {"text": "\"Me importa el fondo, no la forma, Lucian. La imagen no significa nada para mí.\"", "menu": "\"Me importa el fondo, no la forma, Lucian. La imagen no significa nada para mí.\""},  # man of substance
    "0x0100003100005596": {"text": "\"Me importa el fondo, no la forma, Lucian. La imagen no significa nada para mí.\"", "menu": "\"Me importa el fondo, no la forma, Lucian. La imagen no significa nada para mí.\""},  # man of substance
    "0x010000060007B25B": {"text": "\"Muy bien. Aceptemos su oferta.\"", "menu": "\"Muy bien. Aceptemos su oferta.\""},  # Accept their offer (orden a Wisci)
    "0x010000170000144C": {"text": "\"Yo era su única hija, ¿sabe? Mi nacimiento la dejó médicamente incapaz de volver a concebir.\""},  # Giving birth to me left her...
    "0x010000020000017A": {"text": "\"Creía que esto era un club de *caballeros*.\"",
                           "menu": "\"Creía que esto era un club de *caballeros*.\""},
    "0x6D0638CDD5BCC2A2": {"text": "Renata se había comprado un vestido exquisito. Al mirarla, descubrí que mi productora "
                                   "se había transformado en una *dama* que parecía capaz de medirse con Dara-Kiri."},
    "0x010000C80001EAAB": {"text": "\"Vi tu programa. Hizo honor a su nombre: fue de verdad *neutral*.\""},
    # Opciones de menú (versión corta del texto) que quedaron en inglés
    "0x010000E8000010CA": {"menu": "No dije nada."},
    "0x010000E8000010FC": {"menu": "No dije nada."},
    "0x0100000E00005E88": {"menu": "No decir nada."},
    "0x010000C800033166": {"menu": "Obligarte a pasar a otro tema."},
    "0x010000C800033151": {"menu": "Intentar mantener la profesionalidad."},
    "0x010000C800032CFA": {"menu": "\"Usted admitió en una ocasión que entró en política para evitar las acusaciones de "
                                   "corrupción mientras sus negocios estaban bajo investigación. ¿Se arrepiente de "
                                   "esa declaración ahora que ocupa el cargo?\" [Fuera del guion]"},
    "0x0100000000094E52": {"menu": "\"Detendré las reformas en breve.\" [Seguir adelante con el trato]"},
    "0x0100000000094E5A": {"menu": "\"No puedo prometerle eso, señor Hawker. No tenemos ningún trato.\" "
                                   "[Seguir con las reformas]"},
    "0x010000040000CE5F": {"menu": "\"Quizás no deberíamos convertir a la Corte Suprema en nuestra enemiga todavía.\""},
    "0x010000EC0000DEC4": {"menu": "Este era el momento: el tipo de historia que hacía que todo lo demás valiera la pena."},
    "0x010000EC0000DED5": {"menu": "No tenía idea de adónde llevaría esta investigación, pero ya no pensaba echarme atrás."},
    "0x010000EC0000DECA": {"menu": "No lograba sacudirme la sensación de que cuanto más profundo llegáramos, "
                                   "menos control tendríamos."},
    "0x010000EC0000DED0": {"menu": "Si creían que podían enterrar esto, se equivocaban."},
    # --- Revisión de líneas difíciles ---
    "0x0100003100001FB8": {"text": "\"Ya basta, Kesaro.\""},
    "0x8407FC384282936F": {"text": "Le dijiste que sí."},
    "0x010000030005D333": {"text": "Bajé del estrado."},
    "0x0100005200033ECD": {"text": "\"Yo... nosotros... nos aseguraremos de que cumpla su palabra.\""},
    "0x010000980005A238": {"text": "\"Usted lo llama innecesario, pero yo lo llamo lealtad. Algunos todavía creemos en eso.\""},
    "0x0100009800059F83": {"text": "\"Usted lo llama terquedad, pero yo lo llamo lealtad. Algunos todavía creemos en eso.\""},
    "0x6A359162F8B4A0B1": {"text": "\"Tenía la esperanza de que confesara todo.\""},
    "0x01000052000017D7": {"text": "Cada vez sentías más presión para compensar los defectos de tu padre.\n\nEntre eso y tu matrimonio sin amor, tenías pocas fuentes de alegría en la vida, salvo Vina.\n\nPara su décimo cumpleaños, les pidió a ti y a Lena que la llevaran a dar un paseo en velero. Tú..."},
    # --- Voseo peninsular -> ustedes ---
    "0x6176EB27A11D46A9": {"text": "Entraron juntos a la sala."},
    "0x254C39D49C42FC93": {"text": "Aunque a veces te preguntabas qué más podrías haber conseguido, poco a poco tú y Renata encontraron satisfacción en la vida que habían construido juntos."},
    "0x64F6DBCCFA05A78A": {"text": "Fueran cuales fuesen las incertidumbres que quedaban, tú y Renata encontraban motivos de sobra para estar contentos con la vida que compartían."},
    "0x86BE0EC33E45DDA8": {"text": "Las exigencias del trabajo y de compartir la vida pusieron a prueba tu relación con Renata.\n\nAmbos estaban agotados. Hasta el problema más pequeño podía terminar en discusión.\n\nTú..."},
    "0xDD13CF9A9DCE3E50": {"text": "Costó acostumbrarse a compartir un espacio tan reducido, pero poco a poco se fueron adaptando a vivir juntos."},
    "0xADB2C1E2B4C93096": {"text": "Las exigencias del trabajo y de compartir la vida pusieron a prueba tu relación con Renata.\n\nEstaban agotados. Hasta el problema más pequeño podía terminar en discusión.\n\nTú..."},
    "0xEF8544FCAFA6AF24": {"text": "...chocaban constantemente por el conflicto de intereses entre sus carreras."},
    "0xBDA281E30C2E506B": {"text": "...acordaron de mutuo acuerdo que lo mejor era no hablar de trabajo."},
    "0x8F9A13AF756E89A2": {"text": "Cuando te alejabas de la mesa del contanés, uno de los arcasianos se separó de su grupo y se acercó a ti. Era un hombre delgado con traje gris que enseguida se puso a tu lado, como si llevara toda la noche queriendo hacerlo.\n\nDijo que esperaba cruzarse contigo. Desde hacía algunas semanas admiraba la emisión.\n\nEn su mesa, Tenovtl los observó a los dos y escribió una línea en su libreta."},
    "0x010000030003F956": {"text": "\"Comparto su odio y su rabia. Yo también lo siento, se lo aseguro. Como un hierro al rojo vivo, tarda mucho en enfriarse. Pero miro las vidas perdidas y me pregunto: ¿qué querrían ellos?\"",
                           "menu": "\"Comparto su odio y su rabia. Yo también lo siento, se lo aseguro. Como un hierro al rojo vivo, tarda mucho en enfriarse. Pero miro las vidas perdidas y me pregunto: ¿qué querrían ellos?\""},
    "0x0100005200000A6D": {"text": "...pronto se hicieron amigos íntimos."},
    "0x0100005200000C7C": {"text": "Tú y Lena empezaron a mantener conversaciones de horas sobre su educación real, sus esperanzas y sus sueños.\n\nCuando le levantaste el velo, supiste que era amor verdadero.\n\nLos años posteriores a su boda y al nacimiento de tu hija Vina fueron los más felices de tu vida.\n\nEl único problema era..."},
    "0x0100005200000E9A": {"text": "Al día siguiente, el rey Valero Toras ya no estaba.\n\nTú y Vina viajaron a Porte Drazon para consolar a tu madre.\n\nEla te entregó una nota que tu padre te había escrito."},
    "0x01000052000384B3": {"text": "\"¡Que Dios los bendiga a todos!\""},
    "0x010000520003846F": {"text": "\"Les imploro que mantengan firme su identidad. Recuerden los valores sobre los que se fundó esta nación. Solo así podremos encontrar un camino hacia el futuro.\""},
    "0x01000052000384A4": {"text": "\"Les pido que participen en un diálogo constructivo. No abandonen sus convicciones, pero tampoco cedan al camino de la violencia.\""},
    "0x01000052000382EE": {"text": "\"Tengan fe en su casa gobernante. Puede que tarde, pero el orden prevalecerá.\""},
    "0x0100005200044D08": {"text": "\"Para empezar, me opongo a que tú y el duque de Pales lo discutan sin contar conmigo. En cuanto al matrimonio en sí...\""},
    "0x010000520007A97C": {"text": "\"Ustedes dos nunca fueron precisamente sinceros el uno con el otro, ¿verdad?\""},
    "0x010000520005B125": {"text": "\"Qué apropiado, ¿no? Que tú y tu hijo fracasado mueran juntos.\""},
    "0x0100009E00008F93": {"text": "\"Que el Señor los perdone a ti y a tu hijo.\""},
    "0x0100009E0000D5BF": {"text": "Tú, Vina y tu madre fueron llevados a las instalaciones de emergencia ocultas en las afueras de Porte Drazon.\n\nSupiste que los conspiradores ya habían tomado el control de puntos clave alrededor de la capital, mientras fuerzas dispersas acechaban en las sombras de la ciudad."},
    "0x0100009E0000D5B8": {"text": "Tú y tu madre fueron llevados a las instalaciones de emergencia ocultas en las afueras de Porte Drazon.\n\nSupiste que los conspiradores ya habían tomado el control de puntos clave alrededor de la capital, mientras fuerzas dispersas acechaban en las sombras de la ciudad."},
    "0x010000650000D567": {"text": "Tu madre, Lucita y tú recibieron un conjunto de habitaciones exquisitamente lujoso en el castillo, junto con Axel, Vina y el resto de la casa real.\n\nSe sentía como el lujo de los viejos tiempos, y pasar tiempo con Vina resultaba agradable.\n\nAxel acudió a ti para pedirte un favor. Solicitaban tu presencia en una fiesta a la que asistirían diplomáticos arcasianos."},
    "0x010000520005997E": {"text": "Con el tiempo, Vina y tú retomaron la correspondencia. Sentías pesar por todos los años que te habías perdido, pero también gratitud por tener de nuevo a tu hija en tu vida.\n\nA medida que pasaba el tiempo, envejeciste con la sabiduría y la serenidad que tus decisiones te habían traído."},
    "0x010000BE0000626A": {"text": "La música cambió a un himno solemne mientras tú y tu hijo se situaban ante Sal.\n\nLe trazó tres gotas de aceite sagrado en la frente: una por el camino recorrido por tus antepasados, otra por tu propio viaje y otra por quienes seguirían tus pasos.\n\nTú..."},
    "0x010000650000A8BA": {"text": "\"Su valor y su sacrificio son el cimiento sobre el que descansa el futuro de nuestra nación. Les debemos una deuda de gratitud incalculable.\""},
    "0x010000650000B3BB": {"text": "\"Al encontrarnos al borde del cambio, les pido, pueblo mío, que se aferren a la convicción de que nuestro futuro será de prosperidad y paz. Pales y Rizia se reunirán bajo una sola bandera.\""},
    "0x010000650000B764": {"text": "\"Por delante se extiende un camino de gloria. Les pido que me acompañen en él.\""},
    "0x010000650000B76A": {"text": "\"Pueblo mío, el llamado a servir a Rizia nos reclama. ¿Están dispuestos a responderlo?\""},
    "0x010000650000B379": {"text": "\"Con el corazón afligido, declaro que la guerra ha caído sobre nosotros. Y les pido su compasión.\""},
    "0x01000098000598D0": {"text": "\"Los pondré al corriente más tarde, cuando sea el momento oportuno.\""},
    "0x01000098000597F4": {"text": "\"Basta de cortesías. Casa Azaro, vengan conmigo. Necesito hablar con ustedes. Ahora.\""},
    "0x010000740001192D": {"text": "\"Basta de cortesías. Casa Azaro y los hombres de la Casa Toras, vengan conmigo. Necesito hablar con ustedes. Ahora.\""},
    "0x010000BE00001B07": {"text": "\"No dije una palabra cuando tú y tu mayordomo le revelaron al mundo sus vergonzosas *inclinaciones*.\""},
    "0x010000520006D365": {"text": "\"Tú y la reina consorte Lucita tienen mis más sinceras felicitaciones.\""},
    "0x01000098000517BF": {"text": "\"Para eso lo tengo a usted: para que esos capítulos ni siquiera lleguen a escribirse.\""},
    "0x010000B800010CDE": {"text": "\"Quisieron una Rizia fuerte y próspera, y depositaron toda su confianza en mí, su rey, para devolverle a nuestro país su gloria.\""},
    "0x010000B800010C8A": {"text": "\"Me dirijo a ustedes hoy, igual que lo hicieron mi amado padre y los monarcas que lo precedieron.\""},
    "0x010000580000708B": {"text": "Tú y Monica vivieron los alegres años sesenta como una de las parejas de poder más destacadas de Sordland, codeándose con celebridades mientras promocionaban tus vinos y sus causas.\n\nFinalmente, decidieron sentar cabeza. Entregaste el control del negocio del vino y..."},
    "0x0100005800006B0E": {"text": "Tú y Monica fueron, durante los vibrantes años sesenta, una de las parejas de poder más destacadas de Sordland, mientras llevabas al FC Anrica de victoria en victoria.\n\nFinalmente, decidiste sentar cabeza. Cediste el control del equipo y..."},
    "0x0100005800006AFC": {"text": "Tú y Monica volvieron a hablarse, aunque ella se negó a considerar volver juntos."},
    "0x0100005800006DAD": {"text": "Pasó el tiempo. Una serie de inventos revolucionarios convirtió a Armadine en una de las corporaciones más ricas de Arcasia.\n\nTú y tu familia de pronto tenían más dinero del que jamás habían podido disfrutar en Sordland. Tú..."},
    "0x0100005800006793": {"text": "El Partido Sordland Unido resultó ganador, mientras que el Partido Liberal apenas superó el umbral mínimo que tú habías fijado durante tu mandato. Obtuviste un escaño en la Asamblea.\n\nLileas Graf te denunció a ti y a tu partido, y pidió que los aislaran y silenciaran a todos."},
    "0x0100005800005C20": {"text": "El equipo perdió más partidos en un año que en toda la década anterior. Tanto el equipo como tú pasaron a ser el hazmerreír de todos.\n\nTu impopularidad en Anrica frustró cualquier esperanza de Monica de retomar su labor política donde la había dejado. Finalmente, pidió el divorcio y se mudó con Deana a Holsord.\n\nUna vez en la capital, Monica se convirtió en una valiosa aliada de la nueva administración, representando a las mujeres sordlandesas mientras se diseñaban y aplicaban las políticas de igualdad de género. Tú..."},
    "0x010000C80000EF2E": {"text": "No lo sabías en ese momento, pero iba a ser el último año que pasarían juntos.\n\nIncluso ahora no sabes cómo describir lo que significó. Pero cuando piensas en ella, recuerdas..."},
    "0x010000C80000EF84": {"text": "Los dos sabían que aquello no podía durar, pero ninguno se atrevía a decirlo."},
    "0x010000C800036291": {"text": "Algunos de los periodistas intercambiaron miradas. Uno de ellos anotó algo en una libreta de bolsillo.\n\nOtro, el corresponsal eventual que hasta entonces había permanecido callado, preguntó qué pensaban hacer a continuación. Si The Neutral Lens iba a seguir tirando del hilo lespiano o si pasaría a otra cosa.\n\nLe respondiste..."},
    "0x010000C8000362B4": {"text": "El grupo se disolvió poco después. Cada cual se fue hacia su rincón de la sala, excepto el hombre del Defender, que se presentó como Lyonel Ardent. Solía venir casi todos los viernes, dijo.\n\nSacó de la chaqueta una hoja doblada. Era la copia del Defender de la directiva que el gobierno envió a todos los grandes editores dos días después de su emisión sobre Lespia. Tenía otra, dijo. Esta sí podría salir en televisión."},
    "0x4788619F8CA8BBE2": {"text": "Preparen solo las cifras y no incluyan ningún nombre."},
    "0x8D9ED2EC11A089E3": {"text": "Se contaron cosas que nunca le habían contado a nadie, y hablaron hasta que los camareros empezaron a apilar las sillas."},
}

TEXTOS = {
    "DecisionData|0xFD2748C6A2A714CE|DecisionProperties.Options[3].Text": "Pedir que el Gran Sabio lo bendiga [+4 Autoridad]",
    "CollectionItemData|0x010000A3000011AE|CollectionItemProperties.Description":
        "La Corona de Pales, aunque inferior a la suya, es no obstante un espectáculo impresionante. Hecha de oro "
        "macizo y adornada con grandes perlas blancas y piedras preciosas, en otro tiempo fue símbolo del reinado de "
        "los Reinhart sobre un gran ducado independiente.\n\nAhora descansa sobre su escritorio, como muestra de la "
        "legítima recuperación de la provincia separatista por parte de Rizia.",
    "CollectionItemData|0x01000053000004C5|CollectionItemProperties.Description":
        "Aunque quizá aún haya margen de mejora en lo poético, este poema que le regaló su amigo y mayordomo Pabel "
        "sirve de recuerdo de los momentos que han compartido y da esperanza sobre lo que está por venir.",
    "CollectionItemData|0x0100005300000457|CollectionItemProperties.Description":
        "El anillo de bodas de su esposa Lena, recuperado de su cuerpo tras el fatídico paseo en barco. La gran "
        "amatista azul aún le recuerda sus ojos, y sus nombres grabados en el oro son un recordatorio de lo que "
        "debió durar para siempre.",
}
