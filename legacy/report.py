"""Modo reporte: con el juego abierto, Ctrl+F8 marca el texto que está en pantalla como erróneo.

Captura la ventana de Suzerain, la lee con el OCR de Windows, busca qué textos de la traducción
están en pantalla y, tras elegirlos (y opcionalmente comentar), los agrega a
reportes/reportes_traduccion.txt junto con la captura.
"""
import ctypes
import ctypes.wintypes as wt
import collections
import gzip
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata

OCR_PS1 = r'''param([string]$img)
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [Text.Encoding]::UTF8
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Globalization.Language, Windows.Foundation, ContentType = WindowsRuntime]
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($op, [Type]$t) { $task = $asTask.MakeGenericMethod($t).Invoke($null, @($op)); $task.Wait(); $task.Result }
$file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($img)) ([Windows.Storage.StorageFile])
$stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
$dec = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
$bmp = Await ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$eng = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new("es"))
if ($eng -eq $null) { $eng = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages() }
$res = Await ($eng.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult])
foreach ($l in $res.Lines) { $l.Text }
'''

TECLA = "Ctrl+F8"
MOD_CONTROL, MOD_NOREPEAT, VK_F8, WM_HOTKEY = 0x0002, 0x4000, 0x77, 0x0312


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def palabras(s):
    s = re.sub(r"<[^>]*>|\{[^}]*\}|\[[^\]]*\]", " ", s)
    return re.findall(r"[a-z0-9]{3,}", norm(s))


class Indice:
    def __init__(self, filas):
        self.filas = filas
        self.pals = []
        inv = collections.defaultdict(list)
        for i, (_, _, es) in enumerate(filas):
            ws = set(palabras(es))
            self.pals.append(ws)
            for w in ws:
                inv[w].append(i)
        self.inv = inv
        self.n = len(filas)

    def buscar(self, texto, maximo=8):
        W = set(palabras(texto))
        votos = collections.Counter()
        for w in W:
            lst = self.inv.get(w, ())
            if 0 < len(lst) <= 5000:
                peso = math.log(self.n / len(lst))
                for i in lst:
                    votos[i] += peso
        res = []
        for i, _ in votos.most_common(400):
            ws = self.pals[i]
            if not ws:
                continue
            comunes = len(ws & W)
            cobertura = comunes / len(ws)
            if cobertura >= 0.65 and (comunes >= 2 or len(ws) == 1):
                res.append((comunes * cobertura, i))
        res.sort(reverse=True)
        # descartar UI y textos muy cortos si hay coincidencias largas
        return [self.filas[i] for _, i in res[:maximo]]


def ventana_juego():
    user32 = ctypes.windll.user32
    h = user32.GetForegroundWindow()
    buf = ctypes.create_unicode_buffer(256)
    user32.GetWindowTextW(h, buf, 256)
    r = wt.RECT()
    if buf.value.strip().lower() == "suzerain" and user32.GetWindowRect(h, ctypes.byref(r)):
        return (r.left, r.top, r.right, r.bottom)
    return None


def ruta_larga(p):
    p = os.path.abspath(p)
    buf = ctypes.create_unicode_buffer(1024)
    return buf.value if ctypes.windll.kernel32.GetLongPathNameW(p, buf, 1024) else p


def ocr(png, ps1):
    png = ruta_larga(png)
    out = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1, png],
                         capture_output=True, creationflags=0x08000000, timeout=60)
    if out.returncode:
        print("  (el OCR de Windows falló:", out.stderr.decode("mbcs", "replace").strip().splitlines()[:1], ")")
    return out.stdout.decode("utf-8", "replace")


def dialogo(candidatos):
    """Ventana para elegir qué textos reportar y escribir un comentario. Devuelve (elegidos, comentario) o None."""
    import tkinter as tk
    root = tk.Tk()
    root.title("Reportar texto - Suzerain en español")
    root.attributes("-topmost", True)
    tk.Label(root, text="Marca los textos con errores:", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=10, pady=(10, 4))
    vars_ = []
    for n, (clave, en, es) in enumerate(candidatos):
        v = tk.BooleanVar(value=(n == 0))
        corto = es.replace("\n", " ")
        corto = corto if len(corto) <= 140 else corto[:137] + "..."
        tk.Checkbutton(root, text=corto, variable=v, wraplength=700, justify="left", anchor="w").pack(fill="x", padx=10)
        vars_.append(v)
    if not candidatos:
        tk.Label(root, text="(No reconocí ningún texto de la traducción; se guarda igual la captura.)").pack(anchor="w", padx=10)
    tk.Label(root, text="Comentario (opcional): qué está mal o cómo debería decir").pack(anchor="w", padx=10, pady=(10, 2))
    com = tk.Text(root, height=4, width=90, font=("Segoe UI", 10))
    com.pack(padx=10)
    res = {}

    def guardar(_=None):
        res["ok"] = ([c for c, v in zip(candidatos, vars_) if v.get()], com.get("1.0", "end").strip())
        root.destroy()

    f = tk.Frame(root)
    f.pack(pady=10)
    tk.Button(f, text="Guardar reporte", command=guardar, width=18).pack(side="left", padx=5)
    tk.Button(f, text="Cancelar", command=root.destroy, width=12).pack(side="left", padx=5)
    root.bind("<Control-Return>", guardar)
    root.bind("<Escape>", lambda e: root.destroy())
    root.after(100, lambda: (root.lift(), root.focus_force(), com.focus_set()))
    root.mainloop()
    return res.get("ok")


def reportar(indice, carpeta, ps1):
    from PIL import ImageGrab
    rect = ventana_juego()
    img = ImageGrab.grab(bbox=rect, all_screens=True)
    os.makedirs(carpeta, exist_ok=True)
    marca = time.strftime("%Y%m%d_%H%M%S")
    png = os.path.join(carpeta, f"captura_{marca}.png")
    img.save(png)
    texto = ocr(png, ps1)
    cands = indice.buscar(texto)
    r = dialogo(cands)
    if r is None:
        os.remove(png)
        print("  cancelado")
        return
    elegidos, comentario = r
    with open(os.path.join(carpeta, "reportes_traduccion.txt"), "a", encoding="utf-8") as f:
        f.write(f"=== {time.strftime('%Y-%m-%d %H:%M:%S')} · captura_{marca}.png\n")
        if comentario:
            f.write(f"Comentario: {comentario}\n")
        for clave, en, es in elegidos:
            f.write(f"ID: {clave}\nEN: {en}\nES: {es}\n\n")
        if not elegidos:
            f.write("(sin texto identificado)\n\n")
    print(f"  guardado: {len(elegidos)} texto(s)" + (" con comentario" if comentario else ""))


def main(base):
    datos = None
    for d in (getattr(sys, "_MEIPASS", ""), base):
        p = os.path.join(d, "report_data.json.gz")
        if d and os.path.exists(p):
            datos = p
            break
    if not datos:
        print("No encuentro report_data.json.gz junto al programa.")
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass
    print("Cargando textos...")
    indice = Indice(json.load(gzip.open(datos, "rt", encoding="utf-8")))
    ps1 = os.path.join(tempfile.gettempdir(), "suzerain_es_ocr.ps1")
    with open(ps1, "w", encoding="utf-8-sig") as f:
        f.write(OCR_PS1)
    carpeta = os.path.join(base, "reportes")
    user32 = ctypes.windll.user32
    if not user32.RegisterHotKey(None, 1, MOD_CONTROL | MOD_NOREPEAT, VK_F8):
        print(f"No pude registrar {TECLA} (¿otro programa la usa?).")
        return
    print(f"\nModo reporte activo. Juega normalmente y, cuando veas un texto mal traducido, presiona {TECLA}.")
    print(f"Los reportes se guardan en {carpeta}\\reportes_traduccion.txt")
    print("Cierra esta ventana para terminar.\n")
    msg = wt.MSG()
    try:
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            if msg.message == WM_HOTKEY:
                print(time.strftime("%H:%M:%S"), "capturando...")
                try:
                    reportar(indice, carpeta, ps1)
                except Exception as e:
                    print("  error:", e)
    finally:
        user32.UnregisterHotKey(None, 1)


if __name__ == "__main__":
    main(os.path.dirname(os.path.abspath(__file__)))
