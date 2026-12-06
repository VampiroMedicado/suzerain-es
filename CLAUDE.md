# Suzerain en español — guía de desarrollo

Traducción por IA de Suzerain (las tres campañas: Sordland, Rizia, The Neutral Lens) al español
neutro latinoamericano (tú, ustedes; sin voseo ni vosotros salvo fórmulas ceremoniales).
Repositorio: github.com/VampiroMedicado/suzerain-es (nombres de archivos en inglés; código y comentarios en español).
Se distribuye como `out/Suzerain_Espanol_vX.Y.zip` (release en GitHub), que se descomprime en la carpeta del juego:
BepInEx + nuestro plugin (`plugin/`, C#) que traduce los datos en memoria + XUnity.AutoTranslator con
nuestro diccionario para menús y textos del código. **No se modifica ningún archivo del juego.**
(Las pruebas previas, hasta la «v1.3», eran un instalador .exe que parcheaba los bundles: `legacy/installer.py`;
sigue en el repo porque tiene el modo reporte y la lógica de referencia. Paquetes viejos en `archive/versiones/`.)

## Armar después de un cambio

```
python extract_all.py             # solo después de clonar o si el juego se actualiza: textos en inglés
python build_all.py               # todo: datos, plugin, diccionario, zip (~2 min)
python build_all.py --instalar    # además lo copia en el juego (cerrado); respeta el modo captura
python build_all.py --exe         # además compila el instalador viejo (modo reporte) en out/dist
```
Necesita el SDK de .NET (hay 10.x) y que el juego se haya abierto una vez con BepInEx (`BepInEx/interop`).
Al cambiar de versión: `Version` en `plugin/Plugin.cs` y la primera línea de
`package/LEEME_Suzerain_Espanol.txt`.

## Dónde va cada corrección

| Qué hay que corregir | Dónde |
|---|---|
| Una línea de diálogo o un texto de la historia | `review_fixes.py` (DIALOGOS por Id, TEXTOS por `archivo\|Id\|ruta`) |
| Un término que aparece con varias traducciones | `terminology.py` (regex en orden; se aplica a todo) |
| Fichas, cargos, paneles, tooltips (textos de datos) | `extra_es_1..5.py` (`T` = inglés -> español) |
| Valores de variables insertadas en diálogos (`{RiziaDLCText.X}`) | `extra_variables.py` |
| Menús fijos de la interfaz (bundles de UI) | `ui_es.py` (desde la v1.0 van al diccionario de XUnity) |
| Textos que arma el código o claves internas (Off/On, fechas, etnias, «Select one of…») | `build_bepinex.py` (`UI` y `REGEX`) |
| Encabezados de lugar, comillas, menús vacíos | `polish.py` |

El texto en inglés de un Id está en `corpus.json` (diálogos y textos) o `extra_ptr.json` (extras).
Los reportes de jugadores (modo reporte, Ctrl+F8) traen el Id o la clave en `reportes_traduccion.txt`.

## Cómo funciona el juego por dentro (lo aprendido)

- Unity 6000.3.27f2, IL2CPP, Addressables en `Suzerain_Data/StreamingAssets/aa/StandaloneWindows64/`.
- Textos de articy:draft: TextAssets JSON en `6a3ab0140c3b400647df52886c717f4a.bundle`
  (`FlowDialogueFragmentData` = diálogos; el resto = noticias, códex, mapa, etc.).
  Copia del original en inglés: `original_en.bundle`.
- Menús: componentes TMP/StaticUIText en 4 bundles (`1dcfc8bb…`, `307d8cd3…`, `4182ee87…`, `6aee6a9e…`).
  Sin typetree; se reemplaza el string en binario (int32 largo + UTF-8 + relleno a 4) en el offset
  registrado, verificando antes el inglés. Las texturas no se tocan (`tools/compare_bundles.py`).
- **Campos que el código usa como claves internas: NO traducir en los datos** (`NO_TRADUCIR` en
  `internal_keys.py`, única definición):
  `Relations`, `MilitaryStrengthConditions[].Result` (enums CountryRelationsType / MilitaryStrengthType),
  `DemographicsProperties.EthnicityDatas/ReligionDatas[].Name` (traducirlos hacía desaparecer el panel de
  personaje del capítulo 1) y `CharacterCustomizationOptionProperties.Title`.
  Esos se traducen solo en pantalla con BepInEx.
- Las condiciones del guion comparan texto (`RiziaDLCText.SaltanaToPlayer == "Your Majesty"`):
  el parcheador traduce asignaciones y comparaciones juntas para que sigan coincidiendo.
- Textos que arma el código: están en `global-metadata.dat` (`python tools/literals.py "texto"`).
  Hay claves tipo `Menu.Options`, `Options.Windowed` (posible tabla de localización: sin investigar).
- Huellas (`fingerprints.py`): si una actualización del juego cambia un texto inglés, el parcheador deja ese
  texto en inglés en vez de poner una traducción vieja. `fingerprints.py comparar NUEVO.bundle` lista qué retraducir.
- La franja negra arriba de los paneles y el fondo negro del recuadro de diálogo son del juego original
  (verificado con el juego sin modificar).

## Plugin: `plugin/`

- `VeinsDatabaseManager` (Assembly-CSharp) carga todos los JSON en el diccionario estático `jsonByName`
  (nombre -> JSON) y los entrega con `GetJson(nombre)`. El plugin engancha con Harmony los prefijos de
  `ParseFlowNodes`, `GetJson`, `LoadRuntimeData`, `DropConsumedJson` y reemplaza los valores de
  `jsonByName` por la versión traducida (y un postfijo de `GetJson` por si acaso). Se traduce una vez al
  iniciar el juego (~5 s, 65 archivos). `AddFlowNodes<T>`/`AddEntities<T>` son genéricos: no se pueden
  enganchar (Harmony da «generic instantiation was invalid» y no aplica nada).
- `Translator.cs` es la misma lógica que `install()` de `legacy/installer.py` (diálogos por Id, textos por
  ruta, extras, variables y comparaciones del guion, palabras clave del códex, huellas). **Si se cambia
  una, cambiar la otra.** Verificado: produce exactamente los mismos 92 JSON que el instalador
  (comparación fuera del juego con un arnés de consola que compila Translator.cs).
- Datos: `build_plugin.py` copia `out/translation_es.json.gz` sin `ui` y sin los campos NO_TRADUCIR.
- Compila contra el .NET 6 que trae BepInEx (`dotnet/` del juego) y `BepInEx/interop`, sin packs de NuGet
  (`DisableImplicitFrameworkReferences`). Para inspeccionar tipos del juego: Mono.Cecil
  (`BepInEx/core/Mono.Cecil.dll`) sobre `BepInEx/interop/Assembly-CSharp.dll`.
- Con el plugin, la partida tarda ~70 s en cargar igual que sin él. Una vez quedó colgada en «CARGANDO…»
  y no se pudo repetir: si vuelve a pasar, mirar `BepInEx/LogOutput.log`.

## BepInEx + XUnity.AutoTranslator (v1.3+)

- BepInEx 6.0.0-be.793 IL2CPP y XUnity.AutoTranslator 5.6.4 (zips en `third_party/`).
- `BepInEx.cfg`: `UnityBaseLibrariesSource = https://unity.bepinex.dev/libraries/6000.3.26.zip` (la 6000.3.27
  da 404) y consola apagada. El primer arranque tarda 1-2 min y necesita internet.
- Sin traductor en línea (`Endpoint=` vacío): solo nuestro diccionario `Translation/es/Text/suzerain_es.txt`.
  Formato `inglés=español`, escapar `=` y saltos (`\n`); regex `r:"^...$"=...$1`.
- **Modo captura** para encontrar textos sin traducir: en el `AutoTranslatorConfig.ini` del juego poner
  `Endpoint=Passthrough`, jugar, cerrar, y leer `BepInEx/Translation/es/Text/_AutoGeneratedTranslations.txt`.
  Reinstalar vuelve a `Endpoint=` vacío. Alt+R recarga el diccionario en el juego.
- Pendiente: el título «OPTIONS» no se traduce (aviso «Could not hook TMP_Text_SetCharArray_Hook3» en el log).
- Volver al inglés = borrar `winhttp.dll`. El `.exe` viejo (v1.x) borra `winhttp.dll` al «volver al inglés».

## Probar en el juego

- `tools/game.ps1 abrir|cerrar` — cerrar siempre con CloseMainWindow, nunca matar el proceso
  (el usuario puede estar jugando: preguntar antes de cerrar).
- `tools/capture.ps1` -> `tools/game.png` (captura la ventana aunque esté tapada).
- `tools/click.ps1 X Y` — clic en coordenadas de game.png (CONTINUAR 1230,330; aviso inicial 800,450).
- `tools/bisect_extras.py "regex"` — reinstala omitiendo extras para aislar qué traducción rompe algo.

## Archivos

- Fuente de la traducción por IA: `translation_es.json` (exportada de `archive/traducciones.jsonl`;
  `translate_batch.py` + `guide_*.md` la generaron con Claude Haiku 5.5 en Batches, ~$5.80).
- Generados (no editar a mano): `translation_es_final.json`, `out/*.gz`, `out/bepinex_es*`, `out/dist`,
  `plugin/bin`, `plugin/obj`, zips.
- Análisis/revisión: `difficulty.py` (prioriza líneas a revisar), `term_check.py` (términos inconsistentes).
- Extracción (solo si el juego se actualiza): `extract.py` -> corpus.json, `extract_extra.py` -> extra_*.json,
  `extract_ui.py` -> ui_en.json.
- `archive/`: versiones viejas, corridas de prueba y salidas intermedias. No hace falta para armar.
- No van al repositorio (`.gitignore`): el texto en inglés del juego (`corpus.json`, `extra_en.json`,
  `extra_ptr.json`, `ui_en.json`, `original_en.bundle`; se regeneran con `extract_all.py`), `out/`,
  `archive/` y los zips de `third_party/` (ver README).
