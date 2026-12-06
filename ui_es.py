"""Traducción de los textos fijos de la interfaz (ui_en.json -> ui_es).

Se dejan sin tocar: créditos (nombres y cargos), textos de prueba que el juego reemplaza en
tiempo de ejecución (asdasd, Lorem ipsum, HEADER...), siglas y nombres propios.
"""
T = {
    # Menú principal y selección de historia
    "New Game": "Nueva partida", "Load": "Cargar", "LOAD": "CARGAR", "Options": "Opciones",
    "Credits": "Créditos", "Exit": "Salir", "CONTINUE": "CONTINUAR", "Continue": "Continuar",
    "Continue...": "Continuar...", "Collections": "Colecciones", "Story Selection": "Selección de historia",
    "Campaign": "Campaña", "Stories": "Historias", "START STORY": "EMPEZAR HISTORIA", "Leader": "Líder",
    "Country": "País", "Torpor Mode": "Modo Torpor", "Torpor Mode Enabled": "Modo Torpor activado",
    "Torpor Mode Disabled": "Modo Torpor desactivado", "Main Story": "Historia principal",
    "Story Packs": "Paquetes de historia", "Story Points": "Puntos de historia", "STORY POINTS": "PUNTOS DE HISTORIA",
    "Not Enough Story Points": "No tienes suficientes puntos de historia", "Skip Prologue": "Saltar prólogo",
    "Prologue Choices": "Decisiones del prólogo", "Welcome to Suzerain": "Bienvenido a Suzerain",
    "MAIN MENU": "MENÚ PRINCIPAL", "Main Menu": "Menú principal", "Menu": "Menú", "MENU": "MENÚ",
    "Version": "Versión", "Version:": "Versión:", "New Version Available!": "¡Hay una nueva versión!",
    "Suzerain Completed": "Suzerain completado", "Rizia Completed": "Rizia completado", "COMPLETED": "COMPLETADO",
    "Locked": "Bloqueado", "Owned": "Adquirido", "Store": "Tienda", "Bundles": "Paquetes", "Tickets": "Pases",
    "1-Day Ticket": "Pase de 1 día", "3-day ticket": "Pase de 3 días", "PURCHASE": "COMPRAR",
    "Restore Purchases": "Restaurar compras", "Daily Rewards": "Recompensas diarias", "Reward:": "Recompensa:",
    "Reward in 5s": "Recompensa en 5 s", "Watch Ads": "Ver anuncios", "Ads": "Anuncios",
    "Gift Codes": "Códigos de regalo", "To receive your gift, enter your code below.": "Para recibir tu regalo, introduce tu código abajo.",
    "Achievements": "Logros", "ACHIEVEMENTS:": "LOGROS:", "Achievement Unlocked!": "¡Logro desbloqueado!",
    "Sync Achievements": "Sincronizar logros", "Leveled Up": "Subiste de nivel", "EXPERIENCE": "EXPERIENCIA",
    "Experience": "Experiencia", "Finish 10 Actions": "Completa 10 acciones", "CAP REACHED": "LÍMITE ALCANZADO",
    "Choose Your Own": "Elige el tuyo", "Randomize": "Aleatorio", "Character Customization": "Personalización del personaje",
    "CHOOSE A POLITICAL AFFILIATION": "ELIGE UNA AFILIACIÓN POLÍTICA", "CHOOSE A PROFILE PICTURE": "ELIGE UNA FOTO DE PERFIL",
    "Affiliation": "Afiliación", "AFFILIATION:": "AFILIACIÓN:", "Load Archetype": "Cargar arquetipo",
    "Select an Archetype: Anton Rayne": "Elige un arquetipo: Anton Rayne",
    "Choose the main character archetype for the parallel story. This will influence the story you are starting.":
        "Elige el arquetipo del protagonista para la historia paralela. Influirá en la historia que vas a empezar.",
    "Import from existing completed save": "Importar desde una partida completada",
    "You can select a completed Sordland save to carry over your choices into the next story.":
        "Puedes elegir una partida completada de Sordland para trasladar tus decisiones a la siguiente historia.",
    "You haven't finished the Main Story.\nStarting a DLC Story will automatically generate a default save file for the main story. Are you sure you want to continue?":
        "No terminaste la historia principal.\nAl empezar una historia DLC se generará automáticamente una partida predeterminada de la historia principal. ¿Seguro que quieres continuar?",
    "This mode disables manual saving and enables achievements. You can only turn it off after completing the story once.":
        "Este modo desactiva el guardado manual y activa los logros. Solo puedes desactivarlo después de completar la historia una vez.",
    "You must complete the Main Story once to disable Torpor Mode.":
        "Debes completar la historia principal una vez para desactivar el Modo Torpor.",
    "You won't be able to change how Anton Rayne looks after starting the story.":
        "No podrás cambiar el aspecto de Anton Rayne después de empezar la historia.",
    "Use Story Points to start or continue playing a story. \r\n\r\nEarn more by watching ads, leveling up, and completing in-game actions.":
        "Usa puntos de historia para empezar o seguir jugando una historia. \r\n\r\nConsigue más viendo anuncios, subiendo de nivel y completando acciones en el juego.",
    "Watch ads to earn Story Points. Use them to advance in the story.":
        "Mira anuncios para ganar puntos de historia. Úsalos para avanzar en la historia.",
    "Level up by earning XP to unlock rewards and story points. \r\n\r\nGain XP through completing actions and achievements in the game.":
        "Sube de nivel ganando experiencia para desbloquear recompensas y puntos de historia. \r\n\r\nGana experiencia completando acciones y logros en el juego.",
    "Get full access to all story packs for 1 day, ad-free.": "Acceso completo a todos los paquetes de historia durante 1 día, sin anuncios.",
    "Purchase a ticket to keep access to all stories and to remove ads.": "Compra un pase para mantener el acceso a todas las historias y quitar los anuncios.",
    "Permanently removes Ads from Sordland Story Pack & unlocks premium Save/Load":
        "Quita para siempre los anuncios del paquete de Sordland y desbloquea el guardado/carga premium",
    "Purchasing... please do not close the app. ": "Comprando... no cierres la aplicación. ",
    "Play the Sordland Story Pack to unlock this item.": "Juega el paquete de historia de Sordland para desbloquear este objeto.",
    "Congratulations. You've unlocked the daily reward for today.\n\n\nKeep up the good work.":
        "Felicitaciones. Desbloqueaste la recompensa diaria de hoy.\n\n\nSigue así.",
    "History will remember you as a...": "La historia te recordará como...",
    '"Suzerain" is a work of fiction and any resemblance to actual persons, living or dead, or actual events is purely coincidental. While the game may illustrate various perspectives on political subjects, these depictions are purely for artistic exploration and do not indicate an endorsement or promotion of these viewpoints by the creators. \n\nThis game employs mature themes including instances of violence, death and suicide as part of its narrative.':
        '"Suzerain" es una obra de ficción y cualquier parecido con personas reales, vivas o muertas, o con hechos reales es pura coincidencia. Aunque el juego puede mostrar distintas perspectivas sobre temas políticos, estas representaciones tienen un fin puramente artístico y no implican que los creadores respalden o promuevan esos puntos de vista. \n\nEste juego trata temas para adultos, como la violencia, la muerte y el suicidio, como parte de su narrativa.',
    # Guardar / cargar
    "Save": "Guardar", "Manual Save": "Guardado manual", "Autosave": "Guardado automático", "New Save": "Nueva partida guardada",
    "Load Save": "Cargar partida", "Load Last Checkpoint": "Cargar último punto de control", "SAVING...": "GUARDANDO...",
    "Enter save file name...": "Nombre de la partida...", "Enter game name...": "Nombre de la partida...",
    "File Name: ": "Nombre del archivo: ", "New Game Name": "Nombre de la nueva partida", "Date: ": "Fecha: ",
    "Saved on a different version": "Guardada en otra versión", "Saved on a different version.": "Guardada en otra versión.",
    "Save file uploaded.": "Partida subida.", "1/2 Cloud Saves": "1/2 partidas en la nube",
    "You must delete save files to free up space on your device.": "Debes borrar partidas para liberar espacio en tu dispositivo.",
    "Restart": "Reiniciar", "Current": "Actual", "New": "Nueva", "All": "Todo",
    # Opciones
    "Settings": "Ajustes", "Graphics": "Gráficos", "Resolution": "Resolución", "Window Mode": "Modo de ventana",
    "V Sync": "Sincronización vertical", "Target FPS": "FPS objetivo", "Anti-Aliasing": "Antialiasing",
    "Shadows": "Sombras", "Textures": "Texturas", "Lighting": "Iluminación", "Post-processing": "Posprocesado",
    "Render Scale": "Escala de renderizado", "UI Scaling\n": "Escala de la interfaz\n", "Camera Motion": "Movimiento de cámara",
    "Master Volume": "Volumen general", "Music Volume": "Volumen de la música", "SFX Volume": "Volumen de efectos",
    "Font": "Fuente", "Font Size": "Tamaño de fuente", "Typewriter": "Máquina de escribir", "Language": "Idioma",
    "Language (Q)": "Idioma (Q)", "Secondary Language (E)": "Idioma secundario (E)",
    "Skip Read Dialogue Text": "Saltar diálogos ya leídos", "Hyperlinks": "Hipervínculos",
    "<size=19>(Press)</size> Hyperlinks": "<size=19>(Pulsar)</size> Hipervínculos",
    "<size=19>(Press)</size> Gamepad Menu": "<size=19>(Pulsar)</size> Menú del mando",
    "GAMEPAD CONTROLS": "CONTROLES DEL MANDO", "Map Movement/Scroll": "Mover mapa/desplazarse",
    "Map Switch/Open Login Page": "Cambiar mapa/abrir inicio de sesión", "Minimize/Unminimize/\nOpen Profile Page": "Minimizar/restaurar/\nabrir perfil",
    "Next Token/Panel": "Siguiente ficha/panel", "Previous Token/Panel": "Ficha/panel anterior",
    "Restore Defaults": "Restablecer valores", "Apply": "Aplicar", "High": "Alta", "Low": "Baja",
    "Disabled": "Desactivado", "Analytics Consent": "Consentimiento de análisis", "Ad Privacy Options": "Privacidad de anuncios",
    "Delete Analytics Data": "Borrar datos de análisis", "Delete Personal Data": "Borrar datos personales",
    "Receive news and updates from Torpor Games": "Recibir noticias y novedades de Torpor Games",
    "Data Collection\n\nThis game collects gameplay data through Torpor Games' analytics service, A/B testing and service providers. The information gathered will aid us in enhancing game balance for a better game experience. For further information see the Torpor Games Privacy Policy.":
        "Recopilación de datos\n\nEste juego recopila datos de juego mediante el servicio de análisis de Torpor Games, pruebas A/B y proveedores de servicios. La información obtenida nos ayudará a mejorar el equilibrio del juego para ofrecer una mejor experiencia. Para más información, consulta la Política de privacidad de Torpor Games.",
    # Botones genéricos
    "Accept": "Aceptar", "Decline": "Rechazar", "Confirm": "Confirmar", "Cancel": "Cancelar", "Back": "Volver",
    "BACK": "VOLVER", "Return": "Volver", "Next": "Siguiente", "Done": "Listo", "Finish": "Terminar",
    "Select": "Seleccionar", "SELECT": "SELECCIONAR", "Delete": "Borrar", "Clear\n": "Limpiar\n", "Info": "Info",
    "Error": "Error", "Warning": "Advertencia", "Warn": "Aviso", "OR": "O", "Loading...": "Cargando...",
    "Loading ad…\r": "Cargando anuncio…\r", "Reconnect": "Reconectar", "No Internet Connection": "Sin conexión a internet",
    "To access this page, please reconnect to the internet.": "Para acceder a esta página, vuelve a conectarte a internet.",
    "Type here to search...": "Escribe aquí para buscar...", "Zoom In": "Acercar", "Zoom Out": "Alejar",
    "ROTATE": "ROTAR", "Tutorial": "Tutorial", "Return to Conversation": "Volver a la conversación",
    "There is already an active scene.": "Ya hay una escena activa.",
    # Cuenta Torpor
    "Torpor Account": "Cuenta Torpor", "Torpor Account Login": "Iniciar sesión en Torpor", "Login": "Iniciar sesión",
    "Click to Login": "Haz clic para iniciar sesión", "Log Out": "Cerrar sesión", "Create Account": "Crear cuenta",
    "Account Settings": "Ajustes de la cuenta", "Profile": "Perfil", "Profile Details": "Datos del perfil",
    "Profile Name": "Nombre de perfil", "profile name": "nombre de perfil", "Invalid Profile Name": "Nombre de perfil no válido",
    "Profile Name already exists.": "Ese nombre de perfil ya existe.", "Profile Name is required.": "El nombre de perfil es obligatorio.",
    "Edit Name:": "Editar nombre:", "Edit Username": "Editar nombre de usuario", "Edit Email": "Editar correo",
    "E-Mail Address": "Correo electrónico", "email": "correo", "New E-Mail Address": "Nuevo correo electrónico",
    "new email address": "nuevo correo electrónico", "E-mail is required.": "El correo es obligatorio.",
    "Enter a valid e-mail address.": "Introduce un correo válido.", "password": "contraseña", "Password": "Contraseña",
    "Re-Enter Password": "Repite la contraseña", "Set Password": "Establecer contraseña", "Reset Password": "Restablecer contraseña",
    "Forgot Password?": "¿Olvidaste la contraseña?", "Password is required.": "La contraseña es obligatoria.",
    "Passwords need to match.": "Las contraseñas deben coincidir.", "Enter a valid password.": "Introduce una contraseña válida.",
    "Incorrect email or password.": "Correo o contraseña incorrectos.", "Back to Login": "Volver al inicio de sesión",
    "If the email is found, you will receive an email shortly.": "Si el correo está registrado, recibirás un mensaje en breve.",
    "Link Account": "Vincular cuenta", "Link Account with Email": "Vincular cuenta con correo",
    "Continue with Apple": "Continuar con Apple", "Continue with Google": "Continuar con Google",
    "Sign up with Apple": "Registrarse con Apple", "Sign up with Google": "Registrarse con Google",
    "You have previously signed in with ...": "Antes iniciaste sesión con ...",
    "You are currently playing as a guest.\nLogin to use your Suzerain profile across devices.":
        "Estás jugando como invitado.\nInicia sesión para usar tu perfil de Suzerain en varios dispositivos.",
    "Delete Torpor Account": "Borrar cuenta Torpor",
    "Are you sure you want to delete Torpor Games Account?\nYou will lose your game backups and any associated data.":
        "¿Seguro que quieres borrar la cuenta de Torpor Games?\nPerderás las copias de seguridad de tus partidas y todos los datos asociados.",
    "Torpor Games Privacy Policy": "Política de privacidad de Torpor Games",
    "By using this service you agree to the Torpor Games\n<link=\"https://www.torporgames.com/terms-of-service\"><color=#D9D6D6><u>Terms of Service</color></u></link> and <link=\"https://www.torporgames.com/privacy-policy\"><color=#D9D6D6><u>Privacy Policy</color></u></link>":
        "Al usar este servicio aceptas los\n<link=\"https://www.torporgames.com/terms-of-service\"><color=#D9D6D6><u>Términos del servicio</color></u></link> y la <link=\"https://www.torporgames.com/privacy-policy\"><color=#D9D6D6><u>Política de privacidad</color></u></link> de Torpor Games",
    "By using this service you agree to the Torpor Games\n<link=\"https://www.torporgames.com/\"><color=#D9D6D6><u>Terms of Service</color></u></link> and <link=\"https://www.torporgames.com/\"><color=#D9D6D6><u>Privacy Policy</color></u></link>":
        "Al usar este servicio aceptas los\n<link=\"https://www.torporgames.com/\"><color=#D9D6D6><u>Términos del servicio</color></u></link> y la <link=\"https://www.torporgames.com/\"><color=#D9D6D6><u>Política de privacidad</color></u></link> de Torpor Games",
    "RECENT ACTIVITY": "ACTIVIDAD RECIENTE",
    # Juego: escritorio, paneles
    "Codex": "Códex", "Codex Entry": "Entrada del códex", "Back to Codex": "Volver al códex",
    "Open Codex Entry": "Abrir entrada del códex", "Previous Entry": "Entrada anterior", "Next Entry": "Entrada siguiente",
    "Journal": "Diario", "Notepad": "Bloc de notas", "Notes:": "Notas:",
    "Feel free to take notes here to help you remember important points throughout the story...\n":
        "Puedes tomar notas aquí para recordar los puntos importantes de la historia...\n",
    "News": "Noticias", "Latest News": "Últimas noticias", "There are no news available yet...": "Todavía no hay noticias...",
    "Past Reports": "Informes anteriores", "Decisions": "Decisiones", "Cabinet": "Gabinete", "Connections": "Contactos",
    "Characters": "Personajes", "Locations": "Lugares", "Organisations": "Organizaciones", "Organization": "Organización",
    "History": "Historia", "Overview": "Resumen", "Country Overview": "Resumen del país", "World Map": "Mapa mundial",
    "Go to Location": "Ir al lugar", "Open City Information": "Ver información de la ciudad",
    "Open Demographics": "Ver demografía", "Demographics": "Demografía", "Ethnicity": "Etnia", "Religion": "Religión",
    "Official Language(S):": "Idioma(s) oficial(es):", "Political Party:": "Partido político:", "Elected In:": "Elegido en:",
    "Vice President:": "Vicepresidente:", "PRESIDENT": "PRESIDENTE", "LEGISLATIVE REPRESENTATIVE": "REPRESENTANTE LEGISLATIVO",
    "NOTABLE MEMBERS": "MIEMBROS DESTACADOS", "(CONTRIBUTING MEMBERS)": "(MIEMBROS COLABORADORES)",
    "Economy": "Economía", "ECONOMY": "ECONOMÍA", "Economical Growth": "Crecimiento económico", "Trade": "Comercio",
    "Production": "Producción", "Construction": "Construcción", "Under Construction": "En construcción",
    "Military": "Ejército", "Diplomacy": "Diplomacia", "Law": "Ley", "Welfare": "Bienestar", "Order": "Orden",
    "STABILITY": "ESTABILIDAD", "UNSTABLE": "INESTABLE", "STATUS": "ESTADO", "INFLUENCE": "INFLUENCIA",
    "POLICIES": "POLÍTICAS", "SITUATIONS": "SITUACIONES", "CHANGES OVER TIME": "EVOLUCIÓN EN EL TIEMPO",
    "In the graph below, you can track the economy's growth over time and use the timeline filter to explore historical data.":
        "En el gráfico de abajo puedes seguir la evolución de la economía y usar el filtro de la línea de tiempo para explorar datos históricos.",
    "EMERGENCY DECLARED": "EMERGENCIA DECLARADA", "ENACTED": "PROMULGADO", "AVAILABLE": "DISPONIBLE",
    "Royal Decrees": "Decretos reales", "No decrees currently available in this category": "No hay decretos disponibles en esta categoría",
    "None available.": "Ninguno disponible.", "No tooltips available.": "No hay información disponible.",
    "Veto": "Veto", "You have given away your powers to veto bills.": "Renunciaste a tu poder de vetar proyectos de ley.",
    "The new constitution will allow for the Assembly to override a veto only with a 2/3 (66%) supermajority.":
        "La nueva constitución permitirá a la Asamblea anular un veto solo con una supermayoría de 2/3 (66 %).",
    "Action Points": "Puntos de acción", "Negotiating Power": "Poder de negociación", "Current Turn": "Turno actual",
    "Turn": "Turno", "Between 1954-1958": "Entre 1954 y 1958", "Topic": "Tema", "Send Correspondents": "Enviar corresponsales",
    "Show Sordish Politicans": "Mostrar políticos sordlandeses", "Republic of Sordland": "República de Sordland",
    "Republic of Lespia": "República de Lespia", "The Grand National Assembly": "La Gran Asamblea Nacional",
    "United Sordland Party": "Partido Unido de Sordland", "GREATER HOLSORD REGION": "REGIÓN DEL GRAN HOLSORD",
    "4th President of Sordland": "4.º presidente de Sordland", "Rizian Army": "Ejército riziano",
    "Rizian Armed Forces": "Fuerzas Armadas rizianas", "Commission for Fair Trade and Competition": "Comisión de Comercio Justo y Competencia",
    "Ministry of Community Surveillance": "Ministerio de Vigilancia Comunitaria",
    "SOLLISM": "SOLLISMO", "SORDISH REFORMISM": "REFORMISMO SORDLANDÉS", "ARCASIAN CAPITALISM": "CAPITALISMO ARCASIANO",
    "MALENYEVISM": "MALENYEVISMO", "Malenyevist": "Malenyevista", "\"Neo Sollist\"": "\"Neosollista\"",
    "The Idealist": "El idealista", "Simple Peasant": "Simple campesino",
    "Regionalist, Pragmatic, Man of the People": "Regionalista, pragmático, hombre del pueblo",
    "A charismatic leader who's promising grand reforms.\nHe navigates between Sollist traditions and populist reforms.":
        "Un líder carismático que promete grandes reformas.\nSe mueve entre las tradiciones sollistas y las reformas populistas.",
    "The nationalist general who led a military coup and declared martial law in 1927.":
        "El general nacionalista que encabezó un golpe militar y declaró la ley marcial en 1927.",
    "Old Guard refer to the Sollists from the old administration who defends the status quo and promotes conservative politics. Some claim that they established a deep state that controls the state apparatus.":
        "La Vieja Guardia son los sollistas de la antigua administración que defienden el statu quo y promueven una política conservadora. Algunos afirman que establecieron un Estado profundo que controla el aparato estatal.",
    "Anton Rayne has been elected the 4th President of Sordland amidst a deep recession, demands for reform and external pressures. \r\n\r\nAs the United Sordland Party's candidate in 1954, he inherits a nation at a crucial turning point in its history.":
        "Anton Rayne fue elegido 4.º presidente de Sordland en plena recesión, entre reclamos de reformas y presiones externas. \r\n\r\nComo candidato del Partido Unido de Sordland en 1954, hereda una nación en un momento decisivo de su historia.",
    "Benfi, nicknamed “The Jewel of Gruni”, is the 7th biggest and 3rd wealthiest city in Republic of Sordland. It is located in the south-eastern region of Gruni by the Ves Sea. \r\n\r\nIt is internationally renowned for its beaches and wine, and very popular as a cheaper alternative to the luxurious coasts of Lespia. It produces 1/5 of Sordland’s tourism income alone. ":
        "Benfi, apodada \"la Joya de Gruni\", es la 7.ª ciudad más grande y la 3.ª más rica de la República de Sordland. Está en la región sudoriental de Gruni, junto al mar Ves. \r\n\r\nEs famosa internacionalmente por sus playas y su vino, y muy popular como alternativa más barata a las lujosas costas de Lespia. Ella sola genera 1/5 de los ingresos turísticos de Sordland. ",
    # Guerra
    "Attack": "Ataque", "Defence": "Defensa", "Support": "Apoyo", "Manpower": "Efectivos", "Equipment": "Equipamiento",
    "Units": "Unidades", "Resources & Units": "Recursos y unidades", "Infantry": "Infantería", "Tank": "Tanque",
    "Tanks": "Tanques", "Trucks": "Camiones", "Scout": "Explorador", "Paratrooper": "Paracaidista",
    "Battle Ships": "Acorazados", "Submarines": "Submarinos", "Fighter Planes": "Cazas", "Bomber Planes": "Bombarderos",
    "Air Strike": "Ataque aéreo", "Air Support": "Apoyo aéreo", "Naval Invasion": "Invasión naval",
    "Reinforcements": "Refuerzos", "Fortify": "Fortificar", "Train": "Entrenar", "In Training": "En entrenamiento",
    "Cancel Training": "Cancelar entrenamiento", "(Add to Trainining Queue)": "(Añadir a la cola de entrenamiento)",
    "Deploying": "Desplegando", "DEPLOYED": "DESPLEGADO", "Select to Deploy": "Selecciona para desplegar",
    "Reset Deployment": "Reiniciar despliegue", "Deploy additional units": "Desplegar unidades adicionales",
    "Select a Tile": "Selecciona una casilla", "Deselect current unit": "Deseleccionar la unidad actual",
    "Enemy Turn": "Turno enemigo", "Enemy Unit": "Unidad enemiga", "End Turn": "Terminar turno",
    "Movement locked!": "¡Movimiento bloqueado!", "Toggle Unit Stats": "Mostrar estadísticas de unidades",
    "Toggle whether unit stats should be displayed or not": "Muestra u oculta las estadísticas de las unidades",
    "All land border tiles must have a unit.": "Todas las casillas de frontera terrestre deben tener una unidad.",
    "Invade a shore tile with a marine": "Invade una casilla costera con infantería de marina",
    "Air drop a paratrooper": "Lanza un paracaidista",
    "Armored Divisions can move faster on supply lines but will suffer when attacking mountains.  ":
        "Las divisiones blindadas se mueven más rápido por las líneas de suministro, pero sufren al atacar montañas.  ",
    "Armored Divisions manufactared by the Rizian Tank Company.\n\nGets -1 Attack Penalty when attacking mountains":
        "Divisiones blindadas fabricadas por la Rizian Tank Company.\n\nRecibe -1 de penalización de ataque al atacar montañas",
    "Air supports for 1 turn\n+{0} <sprite name=\"attack\">\n+{0} <sprite name=\"defence\">\n+{0} <sprite name=\"support\">":
        "Apoyo aéreo durante 1 turno\n+{0} <sprite name=\"attack\">\n+{0} <sprite name=\"defence\">\n+{0} <sprite name=\"support\">",
    "Disables a unit\nInflicts {0} <sprite name=\"organization\"> damage": "Inutiliza una unidad\nInflige {0} <sprite name=\"organization\"> de daño",
    "Fortify a unit \nHeal {0} <sprite name=\"organization\"> per turn \nAdd {1} <sprite name=\"defence\"> defence":
        "Fortifica una unidad \nCura {0} <sprite name=\"organization\"> por turno \nSuma {1} <sprite name=\"defence\"> de defensa",
    "Support Mechanic": "Mecánica de apoyo",
    "The Crown orders the establishment of a state-of-the-art bomber jet factory in Jales, within Brenas province. Specializing in the production of advanced bombers, the facility will significantly enhance the Kingdom’s offensive air capabilities. These bombers are designed for precision strikes on both land and sea targets, ensuring strategic dominance in future operations.\n\nThis decree strengthens the Kingdom’s military power, focusing on long-range strike capabilities and operational flexibility.":
        "La Corona ordena construir en Jales, en la provincia de Brenas, una fábrica de bombarderos a reacción de última generación. Especializada en bombarderos avanzados, la planta mejorará notablemente la capacidad aérea ofensiva del Reino. Estos bombarderos están diseñados para ataques de precisión contra objetivos terrestres y marítimos, lo que asegura el dominio estratégico en futuras operaciones.\n\nEste decreto refuerza el poder militar del Reino, con foco en la capacidad de ataque de largo alcance y la flexibilidad operativa.",
    "The criteria for the allocation of public funds shall no longer be according to the number of votes won in the general election by a political party. The new criteria shall be the proportion of seats won by a political party in the Assembly. Political parties shall receive an annual amount of 500.000 ren per Member of Assembly.\n\n\n(This results in a doubling of the USP election budget and a slight increase in the other parties in the Assembly while effectively removing all funding from parties that are below the 10% election threshold.)":
        "Los fondos públicos ya no se asignarán según la cantidad de votos que obtenga cada partido en las elecciones generales, sino según la proporción de escaños que obtenga en la Asamblea. Los partidos recibirán 500.000 ren anuales por cada diputado.\n\n\n(Esto duplica el presupuesto electoral del USP, aumenta levemente el de los demás partidos de la Asamblea y deja sin financiación a los partidos por debajo del umbral electoral del 10 %.)",
    "Campaing Finance Bill": "Ley de Financiación de Campañas",
    "Excavation of Topes Ancient Rezenid City\n": "Excavación de la antigua ciudad rezenida de Topes\n",
    "FC ANRICA CUP": "COPA FC ANRICA", "Eastern Merkopa Bundle": "Paquete de Merkopa Oriental",
}
