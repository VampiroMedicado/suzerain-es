# Captura la ventana de Suzerain (aunque esté tapada) en tools\game.png.
#   powershell -File captura.ps1 [salida.png]
# Imprime "win X,Y": esquina de la ventana en pantalla. Las coordenadas de game.png incluyen la barra de título.
param([string]$salida = "$PSScriptRoot\game.png")
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;using System.Runtime.InteropServices;
public class W5{[DllImport("user32.dll")]public static extern bool PrintWindow(IntPtr h,IntPtr hdc,uint f);[DllImport("user32.dll")]public static extern bool GetWindowRect(IntPtr h,out R r);public struct R{public int L,T,Ri,B;}}
"@
$h = (Get-Process Suzerain).MainWindowHandle; $r = New-Object W5+R; [W5]::GetWindowRect($h, [ref]$r) | Out-Null
$bmp = New-Object System.Drawing.Bitmap ($r.Ri - $r.L), ($r.B - $r.T); $g = [System.Drawing.Graphics]::FromImage($bmp)
$hdc = $g.GetHdc(); [W5]::PrintWindow($h, $hdc, 2) | Out-Null; $g.ReleaseHdc($hdc)
$bmp.Save($salida); "win $($r.L),$($r.T)"
