// Aplica la traducción a un JSON del juego. Es la misma lógica que tenía el instalador (legacy/installer.py,
// install()); si se cambia una, cambiar la otra. Datos: translation_es.json.gz que arma build_plugin.py
// (ya sin los campos NO_TRADUCIR, que el juego usa como claves internas).
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.Encodings.Web;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using BepInEx.Logging;

namespace SuzerainEspanol
{
    public class Translator
    {
        const string Dialogos = "FlowDialogueFragmentData";
        readonly ManualLogSource log;

        readonly Dictionary<string, (string text, string menu)> dial = new();
        // archivo -> Id -> [(ruta, texto)] en orden (textos de la historia y después los extras)
        readonly Dictionary<string, Dictionary<string, List<(string ptr, string v)>>> porArchivo = new();
        readonly Dictionary<string, List<string>> keywords = new();
        readonly Dictionary<string, Dictionary<string, string>> variables = new();
        readonly Dictionary<string, string> huellaD = new(), huellaT = new();

        // asignaciones (X = "...") y comparaciones (X == "..."): se traducen juntas para que las condiciones coincidan
        static readonly Regex Asign = new(@"(\w+Text\.\w+)(\s*(?:==|!=|=)\s*)""([^""]*)""", RegexOptions.Compiled);
        static readonly Regex Partes = new(@"[^.\[\]]+|\[\d+\]", RegexOptions.Compiled);
        static readonly JsonSerializerOptions Salida = new()
        {
            Encoder = JavaScriptEncoder.UnsafeRelaxedJsonEscaping,
            WriteIndented = true,
        };

        public Translator(string datos, ManualLogSource log)
        {
            this.log = log;
            var sw = Stopwatch.StartNew();
            using var doc = JsonDocument.Parse(new GZipStream(File.OpenRead(datos), CompressionMode.Decompress));
            var r = doc.RootElement;
            foreach (var p in r.GetProperty("dialogos").EnumerateObject())
                dial[p.Name] = (Str(p.Value, "text"), Str(p.Value, "menu"));
            foreach (var p in r.GetProperty("textos").EnumerateObject())
            {
                var k = p.Name.Split('|', 3);
                Agregar(k[0], k[1], k[2], p.Value.GetString());
            }
            if (r.TryGetProperty("extra", out var extra))
                foreach (var e in extra.EnumerateArray())
                    Agregar(e[0].GetString(), e[1].GetString(), e[2].GetString(), e[3].GetString());
            if (r.TryGetProperty("keywords", out var kw))
                foreach (var p in kw.EnumerateObject())
                    keywords[p.Name] = p.Value.EnumerateArray().Select(x => x.GetString()).ToList();
            if (r.TryGetProperty("variables", out var vars))
                foreach (var p in vars.EnumerateObject())
                    variables[p.Name] = p.Value.EnumerateObject().ToDictionary(x => x.Name, x => x.Value.GetString());
            if (r.TryGetProperty("en_hash", out var hu))
            {
                foreach (var p in hu.GetProperty("d").EnumerateObject()) huellaD[p.Name] = p.Value.GetString();
                foreach (var p in hu.GetProperty("t").EnumerateObject()) huellaT[p.Name] = p.Value.GetString();
            }
            log.LogInfo($"Traducción cargada: {dial.Count:N0} diálogos, {porArchivo.Count} archivos de textos " +
                        $"({sw.ElapsedMilliseconds} ms).");
        }

        static string Str(JsonElement e, string k) =>
            e.TryGetProperty(k, out var v) && v.ValueKind == JsonValueKind.String ? v.GetString() : "";

        void Agregar(string f, string id, string ptr, string v)
        {
            if (!porArchivo.TryGetValue(f, out var ids)) porArchivo[f] = ids = new();
            if (!ids.TryGetValue(id, out var l)) ids[id] = l = new();
            l.Add((ptr, v));
        }

        public bool Interesa(string nombre) => nombre != null;

        static string Sha1(byte[] b) => Convert.ToHexString(SHA1.HashData(b)).ToLowerInvariant();
        static string Huella(string s) => Sha1(Encoding.UTF8.GetBytes(s)).Substring(0, 10);

        /// Devuelve el JSON traducido, o null si no hay nada que cambiar.
        public string Traducir(string nombre, string json)
        {
            bool tieneVars = nombre != Dialogos && json.Contains("Text.");
            if (nombre != Dialogos && !porArchivo.ContainsKey(nombre) && !tieneVars) return null;

            var sw = Stopwatch.StartNew();
            var st = new Stats();
            var salida = Aplicar(nombre, json, tieneVars, st);
            if (st.desactualizados > 0 || st.sinCambio > 0 || nombre == Dialogos)
                log.LogInfo($"{nombre}: {st} ({sw.ElapsedMilliseconds} ms)");
            return salida;
        }

        class Stats
        {
            public int dialogos, textos, sinCambio, variables, claves, desactualizados;
            public bool Algo => dialogos + textos + variables + claves > 0;
            public override string ToString() =>
                $"{dialogos:N0} diálogos, {textos:N0} textos, {variables} variables, {claves} claves" +
                (desactualizados > 0 ? $", {desactualizados} cambiaron en el juego (quedan en inglés)" : "") +
                (sinCambio > 0 ? $", {sinCambio} no coincidieron" : "");
        }

        string Aplicar(string nombre, string json, bool tieneVars, Stats st)
        {
            var js = JsonNode.Parse(json);
            var items = js?["items"] as JsonArray ?? new JsonArray();

            bool Vigente(string clave, string actual, Dictionary<string, string> tabla)
            {
                if (!tabla.TryGetValue(clave, out var esperado) || esperado == Huella(actual)) return true;
                st.desactualizados++;
                return false;
            }

            string TraducirAsignaciones(string s) => Asign.Replace(s, m =>
            {
                if (variables.TryGetValue(m.Groups[1].Value, out var vs) && vs.TryGetValue(m.Groups[3].Value, out var es))
                {
                    st.variables++;
                    return $"{m.Groups[1].Value}{m.Groups[2].Value}\"{es}\"";
                }
                return m.Value;
            });

            void Recorrer(JsonNode x)
            {
                if (x is JsonObject o)
                {
                    foreach (var k in o.Select(p => p.Key).ToList())
                    {
                        var v = o[k];
                        if (EsTexto(v, out var s)) { if (s.Contains("Text.")) o[k] = TraducirAsignaciones(s); }
                        else if (v != null) Recorrer(v);
                    }
                }
                else if (x is JsonArray a)
                {
                    for (int i = 0; i < a.Count; i++)
                    {
                        var v = a[i];
                        if (EsTexto(v, out var s)) { if (s.Contains("Text.")) a[i] = TraducirAsignaciones(s); }
                        else if (v != null) Recorrer(v);
                    }
                }
            }

            if (nombre == "_Variables")  // valores iniciales de las variables de texto
            {
                foreach (var it in items.OfType<JsonObject>())
                {
                    if (EsTexto(it["name"], out var n) && EsTexto(it["value"], out var val)
                        && variables.TryGetValue(n, out var vs) && vs.TryGetValue(val, out var es))
                    {
                        it["value"] = es;
                        st.variables++;
                    }
                }
            }
            else if (tieneVars && !porArchivo.ContainsKey(nombre))
            {
                Recorrer(items);
            }

            if (nombre == Dialogos)
            {
                foreach (var it in items.OfType<JsonObject>())
                {
                    if (!EsTexto(it["Id"], out var id) || !dial.TryGetValue(id, out var t)) continue;
                    EsTexto(it["Text"], out var text);
                    EsTexto(it["MenuText"], out var menu);
                    if (!Vigente(id, (text ?? "") + "\0" + (menu ?? ""), huellaD)) continue;
                    if (!string.IsNullOrEmpty(text)) it["Text"] = t.text;
                    if (!string.IsNullOrEmpty(menu)) it["MenuText"] = t.menu;
                    st.dialogos++;
                }
            }
            else if (porArchivo.TryGetValue(nombre, out var cambios))
            {
                if (tieneVars) Recorrer(items);  // antes de poner los textos, para no tocar textos ya traducidos
                foreach (var it in items.OfType<JsonObject>())
                {
                    if (EsTexto(it["Id"], out var idKw) && keywords.TryGetValue(idKw, out var kw)
                        && it["CodexEntryProperties"] is JsonObject props && props["Keywords"] is JsonArray lista)
                    {
                        var actuales = lista.Select(x => EsTexto(x, out var s) ? s : null).ToHashSet();
                        foreach (var k in kw.Where(k => !actuales.Contains(k)).Distinct())
                        {
                            lista.Add(k);
                            st.claves++;
                        }
                    }
                    string iid = EsTexto(it["Id"], out var a) && a != "" ? a : EsTexto(it["id"], out var b) ? b : null;
                    if (iid == null || !cambios.TryGetValue(iid, out var lista2)) continue;
                    var originales = new Dictionary<string, bool>();  // una corrección posterior pisa a la anterior
                    foreach (var (ptr, v) in lista2)
                    {
                        try
                        {
                            if (!originales.TryGetValue(ptr, out var ok))
                            {
                                var actual = Leer(it, ptr);
                                ok = !EsTexto(actual, out var s) || Vigente($"{nombre}|{iid}|{ptr}", s, huellaT);
                                originales[ptr] = ok;
                            }
                            if (!ok) continue;
                            Escribir(it, ptr, v);
                            st.textos++;
                        }
                        catch (Exception e) when (e is KeyNotFoundException or ArgumentOutOfRangeException
                                                      or InvalidOperationException or NullReferenceException)
                        {
                            st.sinCambio++;
                        }
                    }
                }
            }

            if (!st.Algo) return null;
            return js.ToJsonString(Salida);
        }

        static bool EsTexto(JsonNode n, out string s)
        {
            s = null;
            if (n is JsonValue v && v.TryGetValue(out string t)) { s = t; return true; }
            return false;
        }

        static JsonNode Paso(JsonNode o, string p)
        {
            if (p[0] == '[')
            {
                var a = o as JsonArray ?? throw new InvalidOperationException();
                return a[int.Parse(p.AsSpan(1, p.Length - 2))];
            }
            var obj = o as JsonObject ?? throw new InvalidOperationException();
            if (!obj.TryGetPropertyValue(p, out var r)) throw new KeyNotFoundException(p);
            return r;
        }

        static JsonNode Leer(JsonNode o, string ptr)
        {
            foreach (Match m in Partes.Matches(ptr)) o = Paso(o, m.Value);
            return o;
        }

        static void Escribir(JsonNode o, string ptr, string valor)
        {
            var ps = Partes.Matches(ptr).Select(m => m.Value).ToList();
            for (int i = 0; i < ps.Count - 1; i++) o = Paso(o, ps[i]);
            var last = ps[^1];
            if (last[0] == '[')
            {
                var a = o as JsonArray ?? throw new InvalidOperationException();
                a[int.Parse(last.AsSpan(1, last.Length - 2))] = valor;
            }
            else
            {
                var obj = o as JsonObject ?? throw new InvalidOperationException();
                if (!obj.ContainsKey(last)) throw new KeyNotFoundException(ptr);
                obj[last] = valor;
            }
        }
    }
}
