
$ErrorActionPreference='Continue'
$log='C:\Users\Abdelli\Projects\RobRunEnhancer\tools\close-overlay.log'
Start-Transcript -Path $log -Force | Out-Null
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class WClose {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc p, IntPtr l);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool PostMessageW(IntPtr h, uint m, IntPtr w, IntPtr l);
  public static int Close(uint pid) {
    int n = 0;
    EnumWindows((h,l) => { uint wp; GetWindowThreadProcessId(h, out wp); if (wp==pid) { if (PostMessageW(h, 0x0010, IntPtr.Zero, IntPtr.Zero)) n++; } return true; }, IntPtr.Zero);
    return n;
  }
}
"@
$procs = Get-Process -Name 'RobRun' -ErrorAction SilentlyContinue
foreach ($p in $procs) {
  "overlay pid=$($p.Id) start=$($p.StartTime.ToString('HH:mm:ss'))"
  $n = [WClose]::Close([uint32]$p.Id)
  "posted WM_CLOSE to $n windows"
  if ($p.WaitForExit(6000)) { "overlay $($p.Id) exited gracefully" } else { "still alive after 6s, forcing"; try { Stop-Process -Id $p.Id -Force -ErrorAction Stop; "force-killed" } catch { "kill ERR: $($_.Exception.Message)" } }
}
Start-Sleep -Milliseconds 600
"remaining RobRun procs: " + ((Get-Process -Name 'RobRun' -ErrorAction SilentlyContinue | ForEach-Object { $_.Id }) -join ',')
$cfg = Join-Path $env:APPDATA 'RobRun\RobRun.ini'
if (Test-Path $cfg) { "=== INI saved [$((Get-Item $cfg).Length) bytes] ==="; Get-Content $cfg } else { "NO ini saved" }
Stop-Transcript | Out-Null
