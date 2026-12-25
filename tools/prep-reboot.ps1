$ErrorActionPreference='Continue'
$root='C:\Users\Abdelli\Projects\RobRunEnhancer'
$log=Join-Path $root 'tools\prep-reboot.log'
Start-Transcript -Path $log -Force | Out-Null
whoami; whoami /groups | Select-String 'S-1-16-12288' | ForEach-Object { 'ELEVATED: ' + $_.Line.Trim() }
$ci='HKLM:\SYSTEM\CurrentControlSet\Control\CI\Config'
$hv='HKLM:\SYSTEM\CurrentControlSet\Control\DeviceGuard\Scenarios\HypervisorEnforcedCodeIntegrity'
try { Set-ItemProperty -Path $ci -Name VulnerableDriverBlocklistEnable -Value 0 -ErrorAction Stop; 'blocklist set OK' } catch { 'blocklist ERR: ' + $_.Exception.Message }
try { Set-ItemProperty -Path $hv -Name Enabled -Value 0 -ErrorAction Stop; 'HVCI set OK' } catch { 'HVCI ERR: ' + $_.Exception.Message }
'readback blocklist = ' + (Get-ItemProperty $ci -Name VulnerableDriverBlocklistEnable).VulnerableDriverBlocklistEnable
'readback HVCI Enabled = ' + (Get-ItemProperty $hv -Name Enabled).Enabled
Stop-Transcript | Out-Null