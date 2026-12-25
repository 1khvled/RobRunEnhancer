$ErrorActionPreference='Continue'
$root='C:\Users\Abdelli\Projects\RobRunEnhancer'
$env:ROBRUN_DIAG='1'
$log=Join-Path $root 'tools\rebuild-restart.log'
Start-Transcript -Path $log -Force | Out-Null
whoami /groups | Select-String 'S-1-16-12288' | ForEach-Object { 'ELEVATED ok' }
Get-Process -Name RobRun -ErrorAction SilentlyContinue | ForEach-Object { try { Stop-Process -Id $_.Id -Force -ErrorAction Stop; 'stopped overlay ' + $_.Id } catch { 'stop ERR: ' + $_.Exception.Message } }
Start-Sleep -Milliseconds 1200
'overlay left: ' + @(Get-Process -Name RobRun -ErrorAction SilentlyContinue).Count
$ov=Join-Path $root 'vendor\RobRunExternal\build\overlay'
$exe=Join-Path $ov 'RobRun.exe'
$newExe=Join-Path $ov 'RobRun_new.exe'
$src=Join-Path $root 'vendor\RobRunExternal\src'
$ready=$false
if (Test-Path $newExe) {
  $t=(Get-Item $newExe).LastWriteTime
  $stale=@(Get-ChildItem $src -Recurse -Include *.c,*.cpp,*.h,*.rc | Where-Object { $_.LastWriteTime -gt $t })
  if ($stale.Count -eq 0) {
    Move-Item $newExe $exe -Force
    'using prebuilt exe ' + (Get-Item $exe).Length + ' bytes ' + (Get-Item $exe).LastWriteTime
    $ready=$true
  } else { 'prebuilt exe stale (' + $stale.Count + ' files newer); rebuilding' }
}
if (-not $ready) {
  & (Join-Path $root 'vendor\RobRunExternal\build.ps1') -Target Overlay 2>&1 | ForEach-Object { $_ }
  'build exit=' + $LASTEXITCODE
  if ($LASTEXITCODE -eq 0) { $ready=$true }
}
if (Test-Path $exe) {
  (Get-Item $exe) | Select-Object Length,LastWriteTime | Format-List
  if ($ready) {
    $p=Start-Process -FilePath $exe -WorkingDirectory $ov -PassThru
    'started overlay pid ' + $p.Id
    Start-Sleep -Seconds 4
    Get-Process -Name RobRun,'ROB RUN' -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,Responding,MainWindowTitle | Format-Table -AutoSize | Out-String
  } else { 'not starting: build failed' }
}
Stop-Transcript | Out-Null
