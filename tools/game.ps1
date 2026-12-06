# Abrir y cerrar el juego para pruebas.
#   powershell -File juego.ps1 abrir     lanza Suzerain y espera a que cargue (con BepInEx, ~30 s)
#   powershell -File juego.ps1 cerrar    cierre normal (CloseMainWindow). No usar Stop-Process: puede cortar un guardado.
param([string]$accion = "abrir")
$G = Resolve-Path "$PSScriptRoot\..\.."
if ($accion -eq "cerrar") {
    $p = Get-Process Suzerain -ErrorAction SilentlyContinue
    if ($p) { $p.CloseMainWindow() | Out-Null; Start-Sleep 8 }
    "abiertos: " + (Get-Process Suzerain -ErrorAction SilentlyContinue | Measure-Object).Count
} else {
    Start-Process "$G\Suzerain.exe" -WorkingDirectory $G
    Start-Sleep 28
    "ok"
}
