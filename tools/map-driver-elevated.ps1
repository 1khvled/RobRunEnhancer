$ErrorActionPreference='Continue'
$root='C:\Users\Abdelli\Projects\RobRunEnhancer'
$log=Join-Path $root 'tools\map-driver.log'
Start-Transcript -Path $log -Force | Out-Null
whoami /groups | Select-String 'S-1-16-12288|S-1-16-8192' | ForEach-Object { 'GROUP: ' + $_.Line.Trim() }
$mapper=Join-Path $root 'vendor\RobRunExternal\build\mapper\RobRunMapper.exe'
$sys=Join-Path $root 'vendor\RobRunExternal\build\driver\RobRun.sys'
'mapper: ' + $mapper + ' [' + (Get-Item $mapper).Length + '] sha=' + (Get-FileHash $mapper -Algorithm SHA256).Hash
'sys: ' + $sys + ' [' + (Get-Item $sys).Length + '] sha=' + (Get-FileHash $sys -Algorithm SHA256).Hash
Set-Location (Split-Path $mapper)
$out = & $mapper $sys 2>&1
$out | ForEach-Object { 'MAP: ' + $_ }
'MAPPER_EXIT=' + $LASTEXITCODE
Start-Sleep -Seconds 1
'device present: ' + (Test-Path '\\.\RobRun')
$rp = Get-Process -Name 'RobRun*' -ErrorAction SilentlyContinue | Select-Object -Expand Id
'RobRun procs: ' + ($rp -join ',')
try { $tok=(Get-ItemProperty 'HKLM:\SYSTEM\RobRun' -Name RingToken -ErrorAction Stop).RingToken; 'token present: ' + $tok } catch { 'token check ERR: ' + $_.Exception.Message }
Stop-Transcript | Out-Null