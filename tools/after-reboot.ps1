$ErrorActionPreference='Continue'
$root='C:\Users\Abdelli\Projects\RobRunEnhancer'
$log=Join-Path $root 'tools\after-reboot.log'
Start-Transcript -Path $log -Force | Out-Null
whoami /groups | Select-String 'S-1-16-12288' | ForEach-Object { 'ELEVATED: ' + $_.Line.Trim() }
'=== post-reboot state ==='
try { $dg = Get-CimInstance -ClassName Win32_DeviceGuard -Namespace root\Microsoft\Windows\DeviceGuard; 'VBS status=' + $dg.VirtualizationBasedSecurityStatus + ' configured=' + ($dg.SecurityServicesConfigured -join ',') + ' running=' + ($dg.SecurityServicesRunning -join ',') + ' CIPolicyEnf=' + $dg.CodeIntegrityPolicyEnforcementStatus } catch { 'DeviceGuard query ERR: ' + $_.Exception.Message }
'blocklist = ' + (Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\CI\Config' -Name VulnerableDriverBlocklistEnable -ErrorAction SilentlyContinue).VulnerableDriverBlocklistEnable
'HVCI Enabled = ' + (Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\DeviceGuard\Scenarios\HypervisorEnforcedCodeIntegrity' -Name Enabled -ErrorAction SilentlyContinue).Enabled
'game running: ' + [bool](Get-Process -Name 'ROB RUN' -ErrorAction SilentlyContinue)
'EAC service: ' + ((Get-Service -Name 'EasyAntiCheat_EOS' -ErrorAction SilentlyContinue | ForEach-Object { $_.Status }) -join ',')
'=== map driver ==='
$mapper = Join-Path $root 'vendor\RobRunExternal\build\mapper\RobRunMapper.exe'
$sys = Join-Path $root 'vendor\RobRunExternal\build\driver\RobRun.sys'
'mapper: ' + (Get-Item $mapper).Length + ' bytes; sys: ' + (Get-Item $sys).Length + ' bytes'
Set-Location (Split-Path $mapper)
$out = & $mapper $sys 2>&1
$out | ForEach-Object { 'MAP: ' + $_ }
'MAPPER_EXIT=' + $LASTEXITCODE
Start-Sleep -Seconds 1
'device \\.\RobRun present: ' + (Test-Path '\\.\RobRun')
try { $t = Get-ItemProperty 'HKLM:\SYSTEM\RobRun' -Name RingToken -ErrorAction Stop; 'RingToken present, len=' + $t.RingToken.Length } catch { 'RingToken ERR: ' + $_.Exception.Message }
Get-Process -Name 'RobRun*' -ErrorAction SilentlyContinue | Select-Object Id,ProcessName | Format-Table -AutoSize | Out-String
Stop-Transcript | Out-Null