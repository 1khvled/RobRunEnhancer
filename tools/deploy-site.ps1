<#
.SYNOPSIS
    Stage the static RobRun Enhancer site with the release zip and deploy it to Vercel.

.DESCRIPTION
    Copies site/ to a throwaway staging folder under %TEMP%\opencode, adds
    release\RobRunEnhancer-<build>-v<version>.zip and its .sha256 sidecar
    under downloads/, then runs a production deployment with the Vercel CLI.

    The release zip is never committed: /site/downloads/ is gitignored and is
    only assembled at deploy time. The staging folder is always deleted.

    Preconditions:
      - release zip + .sha256 exist and match each other
      - site\assets\js\config.js downloadUrl points at downloads/<zip>
      - Vercel CLI is installed and logged in (vercel whoami)

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File tools\deploy-site.ps1
    powershell -ExecutionPolicy Bypass -File tools\deploy-site.ps1 -Version 1.3.0
#>
[CmdletBinding()]
param(
    [string]$Version = '1.3.0',
    [string]$GameBuild = '27672270',
    [string]$Project = 'robrun-enhancer',
    [switch]$SkipDownloadCheck
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$site = Join-Path $root 'site'
$releaseDir = Join-Path $root 'release'
$zipName = "RobRunEnhancer-$GameBuild-v$Version.zip"
$zip = Join-Path $releaseDir $zipName
$sha = "$zip.sha256"
$configPath = Join-Path $site 'assets\js\config.js'

if (-not (Test-Path (Join-Path $site 'index.html'))) { throw "Site folder not found: $site" }
if (-not (Test-Path $zip)) { throw "Release zip not found: $zip (run tools\package-release.ps1 first)" }
if (-not (Test-Path $sha)) { throw "Release hash sidecar not found: $sha" }

$configText = Get-Content $configPath -Raw
$expectedDownload = "downloads/$zipName"
if ($configText -notmatch [regex]::Escape($expectedDownload)) {
    throw "site\assets\js\config.js downloadUrl does not point to '$expectedDownload'"
}

$expectedHash = ((Get-Content $sha -Raw).Trim() -split '\s+')[0].ToLowerInvariant()
$actualHash = (Get-FileHash $zip -Algorithm SHA256).Hash.ToLowerInvariant()
if ($actualHash -ne $expectedHash) {
    throw "Release zip hash mismatch: sidecar $expectedHash vs actual $actualHash"
}

if (-not (Get-Command vercel -ErrorAction SilentlyContinue)) {
    throw 'Vercel CLI not found on PATH. Install it with: npm install -g vercel'
}

$stageParent = Join-Path ([IO.Path]::GetTempPath()) ("opencode\robrun-site-" + [Guid]::NewGuid().ToString('N').Substring(0, 8))
$stage = Join-Path $stageParent 'site'

try {
    New-Item -ItemType Directory -Force -Path $stage | Out-Null
    Write-Host "==> Staging site files in $stage" -ForegroundColor Cyan
    Copy-Item (Join-Path $site '*') $stage -Recurse -Force

    # Never publish local-only folders if they happen to exist in the working tree.
    foreach ($junk in @('downloads', '.vercel', 'node_modules')) {
        $junkPath = Join-Path $stage $junk
        if (Test-Path $junkPath) { Remove-Item -Recurse -Force $junkPath }
    }

    $dlDir = Join-Path $stage 'downloads'
    New-Item -ItemType Directory -Force -Path $dlDir | Out-Null
    Copy-Item $zip (Join-Path $dlDir $zipName) -Force
    Copy-Item $sha (Join-Path $dlDir "$zipName.sha256") -Force

    $stageBytes = (Get-ChildItem $stage -Recurse -File | Measure-Object -Property Length -Sum).Sum
    $stageMb = [math]::Round($stageBytes / 1MB, 2)
    Write-Host ("==> Stage size: {0} MB ({1} files)" -f $stageMb, (Get-ChildItem $stage -Recurse -File).Count) -ForegroundColor Cyan
    if ($stageBytes -gt 95MB) { throw "Staged site is $stageMb MB; Vercel Hobby static upload limit is 100 MB" }

    Write-Host "==> Deploying to Vercel project '$Project' (production)" -ForegroundColor Cyan
    $previousEap = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $raw = & vercel deploy $stage --prod --yes --project $Project --create-if-missing 2>&1
        $deployExit = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $previousEap
    }
    $lines = @($raw | ForEach-Object {
        if ($_ -is [System.Management.Automation.ErrorRecord]) { $_.Exception.Message } else { "$_" }
    })
    $lines | ForEach-Object { Write-Host $_ }
    if ($deployExit -ne 0) { throw "vercel deploy failed with exit code $deployExit" }

    $allText = ($lines -join "`n")
    $urlMatches = [regex]::Matches($allText, 'https://[A-Za-z0-9._-]+\.vercel\.app')
    if ($urlMatches.Count -eq 0) { throw 'Deployment finished but no *.vercel.app URL was printed' }
    $prodUrl = $urlMatches[$urlMatches.Count - 1].Value.TrimEnd('.', ',', ')')
    Write-Host "Production URL: $prodUrl" -ForegroundColor Green

    if (-not $SkipDownloadCheck) {
        Write-Host '==> Verifying production pages and release download' -ForegroundColor Cyan
        $homeResp = Invoke-WebRequest -Uri "$prodUrl/" -Method Head -UseBasicParsing
        if ($homeResp.StatusCode -ne 200) { throw "Home page check failed: HTTP $($homeResp.StatusCode)" }

        $dlUrl = "$prodUrl/downloads/$zipName"
        $head = Invoke-WebRequest -Uri $dlUrl -Method Head -UseBasicParsing
        if ($head.StatusCode -ne 200) { throw "Download check failed: HTTP $($head.StatusCode)" }
        $contentLength = $head.Headers['Content-Length']
        if ($contentLength -and [int64]$contentLength -ne (Get-Item $zip).Length) {
            throw "Download Content-Length mismatch: remote $contentLength vs local $((Get-Item $zip).Length)"
        }

        $tmpZip = Join-Path $stageParent 'downloaded.zip'
        Invoke-WebRequest -Uri $dlUrl -OutFile $tmpZip -UseBasicParsing
        $remoteHash = (Get-FileHash $tmpZip -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($remoteHash -ne $actualHash) { throw "Downloaded zip hash mismatch: $remoteHash vs $actualHash" }

        $shaUrl = "$dlUrl.sha256"
        $shaResp = Invoke-WebRequest -Uri $shaUrl -UseBasicParsing
        $sidecar = if ($shaResp.Content -is [byte[]]) { [Text.Encoding]::UTF8.GetString($shaResp.Content) } else { [string]$shaResp.Content }
        if ($sidecar -notmatch [regex]::Escape($actualHash)) { throw "Remote .sha256 sidecar does not contain $actualHash" }

        Write-Host ("Download verified: HTTP {0}, {1} bytes, SHA-256 {2}" -f $head.StatusCode, (Get-Item $zip).Length, $remoteHash) -ForegroundColor Green
        Write-Host "Download URL: $dlUrl" -ForegroundColor Green
    }
} finally {
    if ($stageParent -and (Test-Path $stageParent)) {
        Remove-Item -Recurse -Force $stageParent -ErrorAction SilentlyContinue
    }
}
