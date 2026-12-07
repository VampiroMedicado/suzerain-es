// Suzerain en español: plugin de BepInEx 6 (IL2CPP).
//
// El juego guarda sus textos (diálogos, noticias, códex, fichas...) como JSON en TextAssets y los lee con
// VeinsDatabaseManager, que los deja en el diccionario estático jsonByName (nombre -> JSON) y los entrega
// con GetJson(nombre). Este plugin traduce esos JSON en memoria antes de que el juego los use:
// no se modifica ningún archivo del juego, así que una actualización no lo rompe y se desinstala
// borrando winhttp.dll (o la carpeta BepInEx).
//
// Los menús fijos y los textos que arma el código los traduce XUnity.AutoTranslator con nuestro diccionario.
using System;
using System.Collections.Generic;
using System.IO;
using BepInEx;
using BepInEx.Logging;
using BepInEx.Unity.IL2CPP;
using HarmonyLib;

namespace SuzerainEspanol
{
    [BepInPlugin("ar.fans.suzerain.espanol", "Suzerain en español", Version)]
    public class Plugin : BasePlugin
    {
        public const string Version = "1.0.2";
        internal static ManualLogSource L;
        internal static Translator Tr;

        public override void Load()
        {
            L = Log;
            try
            {
                var dir = Path.GetDirectoryName(typeof(Plugin).Assembly.Location);
                Tr = new Translator(Path.Combine(dir, "translation_es.json.gz"), L);
                new Harmony("ar.fans.suzerain.espanol").PatchAll(typeof(Parches));
                L.LogInfo($"Suzerain en español {Version}: listo.");
            }
            catch (Exception e)
            {
                L.LogError("No se pudo iniciar la traducción: " + e);
            }
        }
    }

    [HarmonyPatch]
    static class Parches
    {
        // nombre -> largo del JSON ya traducido que dejamos en jsonByName
        static readonly Dictionary<string, int> hechos = new();
        static readonly object candado = new();

        /// Traduce todo lo que haya en jsonByName y todavía esté en inglés.
        static void Asegurar(string origen)
        {
            if (Plugin.Tr == null) return;
            lock (candado)
            {
                try
                {
                    var d = VeinsDatabaseManager.jsonByName;
                    if (d == null || d.Count == 0) return;
                    var claves = new List<string>();
                    foreach (var kv in d) claves.Add(kv.Key);
                    var sw = System.Diagnostics.Stopwatch.StartNew();
                    int n = 0;
                    foreach (var nombre in claves)
                    {
                        if (hechos.ContainsKey(nombre) || !Plugin.Tr.Interesa(nombre)) continue;
                        var tr = Plugin.Tr.Traducir(nombre, d[nombre]);
                        hechos[nombre] = tr?.Length ?? -1;
                        if (tr != null) { d[nombre] = tr; n++; }
                    }
                    if (n > 0) Plugin.L.LogInfo($"{n} archivos de textos traducidos ({sw.ElapsedMilliseconds} ms, desde {origen}).");
                }
                catch (Exception e)
                {
                    Plugin.L.LogError($"Error traduciendo ({origen}): {e}");
                }
            }
        }

        [HarmonyPrefix, HarmonyPatch(typeof(VeinsDatabaseManager), nameof(VeinsDatabaseManager.GetJson))]
        static void GetJsonAntes() => Asegurar("GetJson");

        // Por si el juego vuelve a cargar los datos o GetJson lee de otro lado: traducir lo que se entrega.
        [HarmonyPostfix, HarmonyPatch(typeof(VeinsDatabaseManager), nameof(VeinsDatabaseManager.GetJson))]
        static void GetJsonDespues(string name, ref string __result)
        {
            if (Plugin.Tr == null || __result == null || name == null || !Plugin.Tr.Interesa(name)) return;
            lock (candado)
            {
                if (hechos.TryGetValue(name, out var largo) && (largo == -1 || largo == __result.Length)) return;
                try
                {
                    var tr = Plugin.Tr.Traducir(name, __result);
                    hechos[name] = tr?.Length ?? -1;
                    if (tr != null) __result = tr;
                }
                catch (Exception e)
                {
                    Plugin.L.LogError($"Error traduciendo {name}: {e}");
                }
            }
        }

        [HarmonyPrefix, HarmonyPatch(typeof(VeinsDatabaseManager), nameof(VeinsDatabaseManager.ParseFlowNodes))]
        static void ParseFlowNodesAntes() => Asegurar("ParseFlowNodes");

        // AddFlowNodes<T> y AddEntities<T> son genéricos: Harmony no puede engancharlos en IL2CPP.

        [HarmonyPrefix, HarmonyPatch(typeof(VeinsDatabaseManager), nameof(VeinsDatabaseManager.LoadRuntimeData))]
        static void LoadRuntimeDataAntes() => Asegurar("LoadRuntimeData");

        [HarmonyPrefix, HarmonyPatch(typeof(VeinsDatabaseManager), nameof(VeinsDatabaseManager.DropConsumedJson))]
        static void DropConsumedJsonAntes() => Asegurar("DropConsumedJson");

        // El hablante "Player" del guion se muestra como «YOU:». El código arma ese texto con el literal "You"
        // y lo dibuja por un camino que XUnity no intercepta, así que se traduce acá.
        static readonly System.Text.RegularExpressions.Regex Etiquetas = new("<[^>]*>");
        static readonly System.Text.RegularExpressions.Regex PalabraYou = new(@"\b(?:You|YOU)\b");

        // Personajes sin nombre propio (CharacterData.CharacterName). Se traducen solo en pantalla: en los datos
        // el nombre puede servir de clave interna.
        static readonly Dictionary<string, string> Genericos = new(StringComparer.OrdinalIgnoreCase)
        {
            ["Reporter"] = "Reportera", ["Waiter"] = "Mesero", ["Policeman"] = "Policía",
            ["Man"] = "Hombre", ["Man's Voice"] = "Voz de hombre", ["Masked Man"] = "Hombre enmascarado",
            ["Boy"] = "Niño", ["Girl"] = "Niña", ["Moderator"] = "Moderadora", ["Archpriest"] = "Arcipreste",
            ["Principal"] = "Director",
        };

        [HarmonyPostfix, HarmonyPatch(typeof(TemplateConversationText), nameof(TemplateConversationText.GetFormattedSpeakerName))]
        static void NombreHablante(ref string __result)
        {
            if (string.IsNullOrEmpty(__result)) return;
            var visible = Etiquetas.Replace(__result, "").Trim().TrimEnd(':').Trim();
            if (visible == "You" || visible == "YOU")
            {
                __result = PalabraYou.Replace(__result, m => m.Value == "YOU" ? "TÚ" : "Tú");
                return;
            }
            if (!Genericos.TryGetValue(visible, out var es)) return;
            if (visible == visible.ToUpperInvariant()) es = es.ToUpperInvariant();
            var i = __result.IndexOf(visible, StringComparison.Ordinal);
            if (i >= 0) __result = __result.Substring(0, i) + es + __result.Substring(i + visible.Length);
        }
    }
}
