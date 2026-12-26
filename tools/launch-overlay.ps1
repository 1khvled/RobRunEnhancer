$ErrorActionPreference='Continue'
$root='C:\Users\Abdelli\Projects\RobRunEnhancer'
$ov=Join-Path $root 'vendor\RobRunExternal\build\overlay'
$exe=Join-Path $ov 'RobRun.exe'
$env:ROBRUN_DIAG='1'
Get-Process -Name RobRun -ErrorAction SilentlyContinue | ForEach-Object { try { Stop-Process -Id $_.Id -Force -ErrorAction Stop } catch { } }
Start-Sleep -Milliseconds 800
$p=Start-Process -FilePath $exe -WorkingDirectory $ov -PassThru
'started overlay pid ' + $p.Id
Start-Sleep -Seconds 6
Get-Process -Name RobRun,'ROB RUN' -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,Responding,MainWindowTitle | Format-Table -AutoSize | Out-String
