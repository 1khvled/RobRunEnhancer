$ErrorActionPreference='Continue'
$root='C:\Users\Abdelli\Projects\RobRunEnhancer'
$log=Join-Path $root 'tools\defender-and-map.log'
Start-Transcript -Path $log -Force | Out-Null
$build=Join-Path $root 'vendor\RobRunExternal\build'
try { Add-MpPreference -ExclusionPath $build -ErrorAction Stop; 'exclusion path added' } catch { 'exclusion path ERR: ' + $_.Exception.Message }
try { Add-MpPreference -ExclusionProcess 'RobRunMapper.exe' -ErrorAction Stop; 'exclusion process added' } catch { 'exclusion process ERR: ' + $_.Exception.Message }
try { Add-MpPreference -ExclusionProcess 'RobRun.exe' -ErrorAction SilentlyContinue } catch { }
Start-Sleep -Seconds 2
$pref=Get-MpPreference
'ExclusionPath: ' + ($pref.ExclusionPath -join ' | ')
'ExclusionProcess: ' + ($pref.ExclusionProcess -join ' | ')
$mapper=Join-Path $build 'mapper\RobRunMapper.exe'
$sys=Join-Path $build 'driver\RobRun.sys'
if (!(Test-Path $mapper)) { 'MISSING mapper' } elseif (!(Test-Path $sys)) { 'MISSING sys' } else {
  'mapper sha256: ' + (Get-FileHash $mapper -Algorithm SHA256).Hash
  'sys sha256: ' + (Get-FileHash $sys -Algorithm SHA256).Hash
  $out = & $mapper $sys 2>&1
  $out | ForEach-Object { 'MAP: ' + $_ }
  'MAPPER_EXIT=' + $LASTEXITCODE
}
'device present: ' + (Test-Path '\\.\RobRun')
$rp = Get-Process -Name 'RobRun*' -ErrorAction SilentlyContinue | Select-Object -Expand Id
'RobRun procs: ' + ($rp -join ',')
try { $dev = [IO.Directory]::GetFiles('\\.\', '*') } catch { }
Stop-Transcript | Out-Null