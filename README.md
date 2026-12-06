# suzerain-es

AI-assisted Spanish (Latin American neutral) translation of [Suzerain](https://store.steampowered.com/app/1207650/Suzerain/)
covering all three campaigns: Sordland, Rizia and The Neutral Lens.

Most of the text was translated by **Claude Haiku 5.5** (Message Batches API); **Claude Opus 5.5** handled
review, terminology consistency, the BepInEx plugin and packaging.

**Players:** download the zip from [Releases](../../releases) and follow the `LEEME_Suzerain_Espanol.txt` inside.

## How it works

No game file is modified. The release zip is extracted into the game folder and contains:

- **BepInEx 6 (IL2CPP)** as the mod loader.
- **`SuzerainEspanol.dll`** (`plugin/`): hooks the game's `VeinsDatabaseManager` and swaps the articy:draft
  JSON (dialogue, news, codex, reports, decisions...) for the translated version in memory at startup.
- **XUnity.AutoTranslator** with our own dictionary only (no online translator) for fixed UI text, text
  built by code and values the game uses as internal keys.

Game updates don't break it: if an English text changes, that text stays in English (fingerprints check)
instead of showing an outdated translation.

## Building

Requirements: Windows, the game (Steam), Python 3.11+ with `pip install UnityPy`, .NET SDK 6+.

1. Clone this repository **inside the game folder** (next to `Suzerain.exe`).
2. Download the third-party packages into `third_party/`:
   - `bepinex.zip` — [BepInEx-Unity.IL2CPP-win-x64-6.0.0-be.793](https://builds.bepinex.dev/projects/bepinex_be/793/BepInEx-Unity.IL2CPP-win-x64-6.0.0-be.793%2Bdbc82f0.zip)
     (sha256 `5b63d7d0e92a2448ccd13b738ff95ff1cc1026c6d718555d4df8e6c824953ac4`)
   - `xunity.zip` — [XUnity.AutoTranslator-BepInEx-IL2CPP-5.6.4](https://github.com/bbepis/XUnity.AutoTranslator/releases/download/v5.6.4/XUnity.AutoTranslator-BepInEx-IL2CPP-5.6.4.zip)
     (sha256 `0f3419c7c68bb0aa664bb594efeae15ad7c557e912f9d079f59d184282e7af6d`)
3. Extract `bepinex.zip` into the game folder and launch the game once (BepInEx generates
   `BepInEx/interop`, which the plugin compiles against).
4. Extract the original English text from your copy of the game (not distributed here):
   ```
   python extract_all.py
   ```
5. Build everything:
   ```
   python build_all.py              # -> out/Suzerain_Espanol_vX.Y.zip
   python build_all.py --instalar   # also copies it into the game (game closed)
   ```

## Layout

| Path | What |
|---|---|
| `translation_es.json` | AI translation output (dialogue by Id, story texts by file\|Id\|field) |
| `review_fixes.py`, `terminology.py`, `polish.py` | Manual fixes, unified terminology, final polish |
| `extra_es_*.py`, `extra_variables.py`, `ui_es.py` | UI/data texts, script variable values, menus |
| `build_*.py`, `build_all.py` | Build pipeline |
| `extract*.py` | Extract English text from the installed game |
| `plugin/` | BepInEx plugin (C#) |
| `translate_batch.py`, `guide_*.md` | Original batch translation script and style guides |
| `difficulty.py`, `term_check.py` | Review helpers |
| `tools/` | In-game testing helpers (capture, click, open/close, IL2CPP string literals) |
| `legacy/` | Earlier `.exe` installer that patched game files (kept as reference; has the report mode) |
| `CLAUDE.md` | Development guide (Spanish) |

Code comments and docs are in Spanish.

## Disclaimer

Unofficial fan project, not affiliated with Torpor Games. Suzerain and its content belong to Torpor Games;
this repository does not include the game's original text or assets. Third-party components: BepInEx
(LGPL-2.1) and XUnity.AutoTranslator (MIT).
