$ErrorActionPreference='Continue'
$root='C:\Users\Abdelli\Projects\RobRunEnhancer'
$log=Join-Path $root 'tools\wdk-install.log'
Start-Transcript -Path $log -Force | Out-Null
whoami; whoami /groups | Select-String 'S-1-16-|S-1-5-32-544' | ForEach-Object { $_.Line }
$wg='C:\Users\Abdelli\AppData\Local\Microsoft\WindowsApps\winget.exe'
if (!(Test-Path $wg)) { $wg=(Get-Command winget.exe).Source }
& $wg install -e --id Microsoft.WindowsWDK.10.0.26100 --accept-package-agreements --accept-source-agreements --disable-interactivity
Write-Output "WINGET_EXIT=$LASTEXITCODE"
Get-ChildItem 'C:\Program Files (x86)\Windows Kits\10\Include' -Directory | ForEach-Object { $_.Name + ' km=' + (Test-Path (Join-Path $_.FullName 'km\ntddk.h')) }
Stop-Transcript | Out-Null