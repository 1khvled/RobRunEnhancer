<#
.SYNOPSIS
    Build and package a customer-ready RobRun Enhancer release zip.

.DESCRIPTION
    Rebuilds the overlay, driver and mapper (unless -SkipBuild), refreshes
    dist/, then creates:
      release\RobRunEnhancer-<build>-v<version>.zip
      release\RobRunEnhancer-<build>-v<version>.zip.sha256
    The zip contains one top-level folder with every runtime file, a
    customer README and a VERSION.txt with per-file SHA256 hashes.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File tools\package-release.ps1
    powershell -ExecutionPolicy Bypass -File tools\package-release.ps1 -Version 1.2.1 -SkipBuild
#>
[CmdletBinding()]
param(
    [string]$Version = '1.4.0',
    [string]$GameBuild = '27754565',
    [switch]$SkipBuild
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$external = Join-Path $root 'vendor\RobRunExternal'
$buildScript = Join-Path $external 'build.ps1'
$dist = Join-Path $external 'dist'
$releaseDir = Join-Path $root 'release'
$stageRoot = Join-Path $releaseDir '_stage'
$folderName = "RobRunEnhancer-$GameBuild-v$Version"
$stageDir = Join-Path $stageRoot $folderName
$zip = Join-Path $releaseDir "$folderName.zip"
$shaFile = "$zip.sha256"

$required = @(
    'RobRun.exe', 'RobRun.sys', 'RobRunMapper.exe', 'WebView2Loader.dll',
    'RobRun.ico', 'RobRunEnhancer.cmd', 'Install.cmd', 'Uninstall.cmd',
    'map-driver.cmd', 'run.cmd', 'README.md'
)

if (-not $SkipBuild) {
    Write-Host "==> Building overlay, driver and mapper" -ForegroundColor Cyan
    & $buildScript -Target All -Deploy
    if (-not $?) { throw 'build.ps1 failed' }
}

if (-not (Test-Path $dist)) { throw "dist folder not found: $dist" }
foreach ($name in $required) {
    $p = Join-Path $dist $name
    if (-not (Test-Path $p)) { throw "Missing required dist file: $name" }
}

New-Item -ItemType Directory -Force -Path $releaseDir | Out-Null
if (Test-Path $stageRoot) { Remove-Item -Recurse -Force $stageRoot }
New-Item -ItemType Directory -Force -Path $stageDir | Out-Null

Write-Host "==> Staging $folderName" -ForegroundColor Cyan
Copy-Item (Join-Path $dist '*') $stageDir -Recurse -Force
# Never ship a test/activation license.key that happened to sit beside the exe.
Remove-Item (Join-Path $stageDir 'license.key') -Force -ErrorAction SilentlyContinue

$packaged = (Get-Date).ToString('yyyy-MM-dd')
$lines = New-Object System.Collections.Generic.List[string]
$lines.Add('RobRun Enhancer')
$lines.Add('===============')
$lines.Add('')
$lines.Add("Version:       $Version")
$lines.Add("Game build:    $GameBuild")
$lines.Add("Packaged:      $packaged")
$lines.Add('')
$lines.Add('Files (SHA256):')
Get-ChildItem $stageDir -File | Sort-Object Name | ForEach-Object {
    $hash = (Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLower()
    $lines.Add(("{0}  {1}  {2}" -f $hash, $_.Length, $_.Name))
}
$lines.Add('')
$lines.Add('Quick start: extract the folder, verify the archive SHA-256 against the')
$lines.Add('Security page, then double-click Install.cmd (or run RobRunEnhancer.cmd')
$lines.Add('directly). The launcher asks for administrator rights, maps the driver,')
$lines.Add('starts ROB RUN if needed and opens the overlay. Press F1 for the menu,')
$lines.Add('Insert to pause/resume, End to save and exit.')
$lines.Add('')
$lines.Add('License: each purchase covers one PC. Buy Full Access on the website')
$lines.Add('checkout page: enter your Machine ID before paying, then paste the signed')
$lines.Add('license key from the success page into the activation screen. Friends can')
$lines.Add('paste their friend code on the same screen. See README.md for details.')
$utf8 = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllLines((Join-Path $stageDir 'VERSION.txt'), $lines, $utf8)

if (Test-Path $zip) { Remove-Item -Force $zip }
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory($stageRoot, $zip, [System.IO.Compression.CompressionLevel]::Optimal, $false)
Remove-Item -Recurse -Force $stageRoot

$zipHash = (Get-FileHash $zip -Algorithm SHA256).Hash.ToLower()
$shaLine = "$zipHash  $(Split-Path -Leaf $zip)"
[System.IO.File]::WriteAllText($shaFile, $shaLine + [Environment]::NewLine, $utf8)

$zipItem = Get-Item $zip
Write-Host ''
Write-Host "Release packaged: $($zipItem.FullName)" -ForegroundColor Green
Write-Host ("Size: {0:N0} bytes  SHA256: {1}" -f $zipItem.Length, $zipHash)
