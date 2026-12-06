# Trae Suzerain al frente y hace clic en (x, y) medidos sobre game.png (ver captura.ps1).
#   powershell -File clic.ps1 1230 330
# Puntos útiles (ventana 1616x939): CONTINUAR 1230,330 · pantalla de aviso 800,450 · ciudad Holsord 805,515.
param([int]$x, [int]$y)
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(int f, int x, int y, int d, int e);
  public struct RECT { public int L, T, R, B; }
}
"@
$h = (Get-Process Suzerain | Select-Object -First 1).MainWindowHandle
[W]::ShowWindow($h, 9) | Out-Null
[W]::SetForegroundWindow($h) | Out-Null
Start-Sleep -Milliseconds 400
$r = New-Object W+RECT
[W]::GetWindowRect($h, [ref]$r) | Out-Null
[W]::SetCursorPos($r.L + $x, $r.T + $y) | Out-Null
Start-Sleep -Milliseconds 150
[W]::mouse_event(2, 0, 0, 0, 0); Start-Sleep -Milliseconds 60; [W]::mouse_event(4, 0, 0, 0, 0)
"clic $($r.L + $x),$($r.T + $y)"
