$ErrorActionPreference='Continue'
$root='C:\Users\Abdelli\Projects\RobRunEnhancer'
$log=Join-Path $root 'tools\restart-overlay.log'
Start-Transcript -Path $log -Force | Out-Null
whoami /groups | Select-String 'S-1-16-12288' | ForEach-Object { 'ELEVATED ok' }
$old = Get-Process -Id 7408 -ErrorAction SilentlyContinue
if ($old) { try { Stop-Process -Id 7408 -Force -ErrorAction Stop; 'stopped old overlay 7408' } catch { 'stop ERR: ' + $_.Exception.Message } } else { 'old overlay already gone' }
Start-Sleep -Milliseconds 900
'old 7408 still alive: ' + [bool](Get-Process -Id 7408 -ErrorAction SilentlyContinue)
$ov=Join-Path $root 'vendor\RobRunExternal\build\overlay'
$p = Start-Process -FilePath (Join-Path $ov 'RobRun.exe') -WorkingDirectory $ov -PassThru
'started new overlay pid ' + $p.Id
Start-Sleep -Seconds 5
Get-Process -Name 'RobRun','ROB RUN' -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,Responding,@{n='CPU';e={[math]::Round($_.CPU,1)}},@{n='MB';e={[math]::Round($_.WorkingSet64/1MB)}},MainWindowTitle | Format-Table -AutoSize | Out-String
Stop-Transcript | Out-Null