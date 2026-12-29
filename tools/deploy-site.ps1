<#
.SYNOPSIS
    Stage the RobRun Enhancer website with gated serverless functions and deploy it to Vercel production.

.DESCRIPTION
    Static pages from site\ are copied to a throwaway staging folder under %TEMP%\opencode.
    The API functions from server\api\ are added under api\, with the release zip embedded
    as base64 in api\_release.js (built at deploy time; never committed, never a static file).
    Vercel treats files starting with "_" inside api\ as shared modules, not routes.

    Optional -SyncEnv pushes LICENSE_SIGNING_KEY_B64, FRIEND_CODE_SHA256 and any optional
    CRYPTO_BEP20_ADDRESS / CRYPTO_BTC_ADDRESS from secrets\deploy.env to the Vercel production
    environment before deploying. The values are never printed. Crypto checkout reads the
    deposit wallet addresses from server\api\_crypto.js (public values, no payment processor).

    After deploying, the live site is verified: pages return 200, /api/status reports the
    right release + a configured crypto checkout, the old public download paths return 404,
    a wrong friend code is rejected, an invalid order token is rejected, and a freshly signed
    test license downloads a zip matching the local SHA-256. The staging folder is always deleted.

.PRECONDITIONS
    - release\RobRunEnhancer-<build>-v<version>.zip and its .sha256 sidecar match
    - site\assets\js\config.js release metadata matches that zip
    - secrets\license-key.txt holds the PKCS#8 base64 ECDSA P-256 signing key
    - Vercel CLI installed and logged in

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File tools\deploy-site.ps1
    powershell -ExecutionPolicy Bypass -File tools\deploy-site.ps1 -SyncEnv
#>
[CmdletBinding()]
param(
    [string]$Version = '1.3.3',
    [string]$GameBuild = '27672270',
    [string]$Project = 'robrun-enhancer',
    [string]$Scope = 'obisidans-projects',
    [string]$SiteUrl = 'https://robrun-enhancer.vercel.app',
    [string]$EnvFile = '',
    [switch]$SyncEnv,
    [switch]$SkipVerify
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$site = Join-Path $root 'site'
$serverApi = Join-Path $root 'server\api'
$releaseDir = Join-Path $root 'release'
$zipName = "RobRunEnhancer-$GameBuild-v$Version.zip"
$zip = Join-Path $releaseDir $zipName
$shaFile = "$zip.sha256"
$configPath = Join-Path $site 'assets\js\config.js'
$keyFile = Join-Path $root 'secrets\license-key.txt'
if (-not $EnvFile) { $EnvFile = Join-Path $root 'secrets\deploy.env' }

function Convert-CliOutput($raw) {
    return @($raw | ForEach-Object {
        if ($_ -is [System.Management.Automation.ErrorRecord]) { $_.Exception.Message } else { "$_" }
    })
}

if (-not (Test-Path (Join-Path $site 'index.html'))) { throw "Site folder not found: $site" }
if (-not (Test-Path $serverApi)) { throw "Server functions folder not found: $serverApi" }
if (-not (Test-Path $zip)) { throw "Release zip not found: $zip (run tools\package-release.ps1 first)" }
if (-not (Test-Path $shaFile)) { throw "Release hash sidecar not found: $shaFile" }
if (-not (Test-Path $keyFile)) { throw "License signing key not found: $keyFile" }
if (-not (Get-Command vercel -ErrorAction SilentlyContinue)) { throw 'Vercel CLI not found on PATH. Install it with: npm install -g vercel' }
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { throw 'Node.js not found on PATH.' }

# 0. Crypto wallet + no-Paddle pre-flight
$cryptoPath = Join-Path $serverApi '_crypto.js'
if (-not (Test-Path $cryptoPath)) { throw "Crypto module not found: $cryptoPath" }
$cryptoText = Get-Content $cryptoPath -Raw -Encoding UTF8
$walletMatch = [regex]::Match($cryptoText, "CRYPTO_BEP20_ADDRESS\s*\|\|\s*'([^']*)'")
if ($env:CRYPTO_BEP20_ADDRESS) { $bep20Wallet = $env:CRYPTO_BEP20_ADDRESS.Trim() } elseif ($walletMatch.Success) { $bep20Wallet = $walletMatch.Groups[1].Value } else { $bep20Wallet = '' }
if ($bep20Wallet -notmatch '^0x[0-9a-fA-F]{40}$') {
    throw 'BEP20 deposit wallet is not configured. Replace the placeholder in server\api\_crypto.js (or set CRYPTO_BEP20_ADDRESS) with the real 0x wallet address before deploying.'
}
$paddleScan = @((Join-Path $site '*.html')) + @((Join-Path $site 'assets\js\main.js'), (Join-Path $site 'assets\js\config.js')) + @(Get-ChildItem $serverApi -Filter '*.js' | ForEach-Object { $_.FullName })
foreach ($scan in $paddleScan) {
    $hits = Select-String -Path $scan -Pattern 'paddle' -SimpleMatch -CaseSensitive:$false -ErrorAction SilentlyContinue
    if ($hits) { throw ("Legacy payment-processor reference still present in {0}:{1} - remove it before deploying." -f $hits[0].Path, $hits[0].LineNumber) }
}

# 1. Release zip integrity
$expectedHash = ((Get-Content $shaFile -Raw).Trim() -split '\s+')[0].ToLowerInvariant()
$actualHash = (Get-FileHash $zip -Algorithm SHA256).Hash.ToLowerInvariant()
$zipBytes = (Get-Item $zip).Length
if ($actualHash -ne $expectedHash) {
    throw "Release zip hash mismatch: sidecar $expectedHash vs actual $actualHash"
}

# 2. Public config metadata must match the release zip
$configText = Get-Content $configPath -Raw -Encoding UTF8
$mName = [regex]::Match($configText, 'zipName:\s*"([^"]+)"')
$mSize = [regex]::Match($configText, 'sizeBytes:\s*(\d+)')
$mSha = [regex]::Match($configText, 'sha256:\s*"([0-9a-fA-F]{64})"')
$mVer = [regex]::Match($configText, 'release:\s*\{\s*version:\s*"([^"]+)"')
if (-not $mName.Success -or $mName.Groups[1].Value -ne $zipName) { throw "site\assets\js\config.js release.zipName does not match $zipName" }
if (-not $mSize.Success -or [int64]$mSize.Groups[1].Value -ne $zipBytes) { throw "site\assets\js\config.js release.sizeBytes does not match $zipBytes" }
if (-not $mSha.Success -or $mSha.Groups[1].Value.ToLowerInvariant() -ne $actualHash) { throw 'site\assets\js\config.js release.sha256 does not match the release zip' }
if (-not $mVer.Success -or $mVer.Groups[1].Value -ne $Version) { throw "site\assets\js\config.js release.version does not match $Version" }
if ($configText -match 'downloads/') { throw 'site\assets\js\config.js still references a public downloads/ path' }

# 3. Stage in a throwaway folder
$stageParent = Join-Path ([IO.Path]::GetTempPath()) ("opencode\robrun-site-" + [Guid]::NewGuid().ToString('N').Substring(0, 8))
$stage = Join-Path $stageParent 'site'

try {
    New-Item -ItemType Directory -Force -Path $stage | Out-Null
    Write-Host "==> Staging static site" -ForegroundColor Cyan
    Copy-Item (Join-Path $site '*') $stage -Recurse -Force

    foreach ($junk in @('downloads', '.vercel', 'node_modules', 'api', 'README.md')) {
        $junkPath = Join-Path $stage $junk
        if (Test-Path $junkPath) { Remove-Item -Recurse -Force $junkPath }
    }

    $stageApi = Join-Path $stage 'api'
    New-Item -ItemType Directory -Force -Path $stageApi | Out-Null
    Copy-Item (Join-Path $serverApi '*.js') $stageApi -Force

    Write-Host "==> Embedding release archive into api\_release.js" -ForegroundColor Cyan
    $b64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes($zip))
    $payload = [ordered]@{
        version    = $Version
        build      = $GameBuild
        filename   = $zipName
        size       = $zipBytes
        sha256     = $actualHash
        zip_base64 = $b64
    }
    $releaseJs = 'module.exports = ' + ($payload | ConvertTo-Json -Compress) + ';' + [char]10
    [IO.File]::WriteAllText((Join-Path $stageApi '_release.js'), $releaseJs, [Text.Encoding]::ASCII)

    $vercelJson = '{"functions":{"api/*.js":{"maxDuration":15}}}'
    [IO.File]::WriteAllText((Join-Path $stage 'vercel.json'), $vercelJson, [Text.Encoding]::ASCII)

    $stageFiles = Get-ChildItem $stage -Recurse -File
    $stageBytes = ($stageFiles | Measure-Object -Property Length -Sum).Sum
    $stageMb = [math]::Round($stageBytes / 1MB, 2)
    Write-Host ("==> Stage size: {0} MB ({1} files)" -f $stageMb, $stageFiles.Count) -ForegroundColor Cyan
    if ($stageBytes -gt 95MB) { throw "Staged site is $stageMb MB; Vercel Hobby static upload limit is 95 MB" }

    # 4. Optionally push server env vars (never printed)
    if ($SyncEnv) {
        if (-not (Test-Path $EnvFile)) { throw "Env file not found: $EnvFile" }
        $envValues = @{}
        foreach ($line in (Get-Content $EnvFile -Encoding UTF8)) {
            if ($line -match '^\s*#') { continue }
            if ($line -match '^\s*([A-Za-z0-9_]+)\s*=\s*(.*)$') {
                $value = $Matches[2].Trim()
                if ($value.Length -ge 2 -and (($value[0] -eq '"' -and $value[-1] -eq '"') -or ($value[0] -eq "'" -and $value[-1] -eq "'"))) {
                    $value = $value.Substring(1, $value.Length - 2)
                }
                $envValues[$Matches[1]] = $value
            }
        }
        $requiredEnv = @('LICENSE_SIGNING_KEY_B64', 'FRIEND_CODE_SHA256')
        $optionalEnv = @('CRYPTO_BEP20_ADDRESS', 'CRYPTO_BTC_ADDRESS')
        foreach ($name in $requiredEnv) {
            if (-not $envValues.ContainsKey($name) -or [string]::IsNullOrWhiteSpace($envValues[$name])) {
                throw "Env file $EnvFile is missing a value for $name"
            }
        }
        $syncNames = @()
        foreach ($name in ($requiredEnv + $optionalEnv)) {
            if ($envValues.ContainsKey($name) -and -not [string]::IsNullOrWhiteSpace($envValues[$name])) { $syncNames += $name }
        }
        Write-Host '==> Syncing Vercel production environment variables' -ForegroundColor Cyan
        foreach ($name in $syncNames) {
            $vcArgs = @('env', 'add', $name, '--environment', 'production', '--force', '--sensitive', '--value', $envValues[$name], '--project', $Project, '--scope', $Scope, '--yes')
            $previousEnvEap = $ErrorActionPreference
            $ErrorActionPreference = 'Continue'
            try {
                $rawEnv = & vercel @vcArgs 2>&1
                $envExit = $LASTEXITCODE
            } finally {
                $ErrorActionPreference = $previousEnvEap
            }
            $envLines = Convert-CliOutput $rawEnv
            if ($envExit -ne 0) {
                $envLines | ForEach-Object { Write-Host $_ }
                throw "vercel env add $name failed with exit code $envExit"
            }
            Write-Host "    $name updated"
        }
    }

    # 5. Deploy to production
    Write-Host "==> Deploying to Vercel project '$Project' (production)" -ForegroundColor Cyan
    $previousEap = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $deployArgs = @('deploy', $stage, '--prod', '--yes', '--project', $Project, '--scope', $Scope, '--create-if-missing')
        $raw = & vercel @deployArgs 2>&1
        $deployExit = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $previousEap
    }
    $lines = Convert-CliOutput $raw
    $lines | ForEach-Object { Write-Host $_ }
    if ($deployExit -ne 0) { throw "vercel deploy failed with exit code $deployExit" }

    $allText = ($lines -join [Environment]::NewLine)
    $urlMatches = [regex]::Matches($allText, 'https://[A-Za-z0-9._-]+\.vercel\.app')
    if ($urlMatches.Count -gt 0) {
        Write-Host ("Deployment URL: {0}" -f $urlMatches[$urlMatches.Count - 1].Value) -ForegroundColor Green
    }

    if ($SkipVerify) {
        Write-Host '==> Skipping live verification (-SkipVerify)' -ForegroundColor Yellow
    } else {
        # 6. Verify live site
        $base = $SiteUrl.TrimEnd('/')
        Write-Host "==> Verifying $base" -ForegroundColor Cyan

        function Get-UrlStatus([string]$url) {
            try {
                $resp = Invoke-WebRequest -Uri $url -UseBasicParsing -MaximumRedirection 5 -TimeoutSec 30 -ErrorAction Stop
                return [int]$resp.StatusCode
            } catch {
                if ($_.Exception.Response) { return [int]$_.Exception.Response.StatusCode }
                throw
            }
        }

        foreach ($path in @('/', '/features.html', '/pricing.html', '/compare.html', '/demo.html', '/checkout.html', '/friends.html', '/success.html', '/setup.html', '/security.html', '/faq.html', '/sitemap.xml', '/machine-id.ps1')) {
            $code = Get-UrlStatus "$base$path"
            if ($code -ne 200) { throw "Page check failed for $path : HTTP $code" }
        }
        Write-Host '    pages: 200 OK' -ForegroundColor Green

        $status = Invoke-RestMethod -Uri "$base/api/status" -UseBasicParsing -TimeoutSec 30 -Headers @{ 'Cache-Control' = 'no-cache' }
        if (-not $status.ok) { throw '/api/status did not report ok' }
        if (-not $status.release -or $status.release.filename -ne $zipName -or [int64]$status.release.size -ne $zipBytes -or $status.release.sha256 -ne $actualHash) {
            throw '/api/status release metadata does not match the staged release zip'
        }
        if (-not $status.checkout.configured) { throw '/api/status reports crypto checkout as not configured (no wallet address available)' }
        if (-not $status.friends.configured) { throw '/api/status reports friends download as not configured (FRIEND_CODE_SHA256 missing)' }
        $availableCoins = @($status.checkout.coins | Where-Object { $_.available } | ForEach-Object { $_.id })
        if ($availableCoins -notcontains 'usdt') { throw '/api/status does not report USDT (BEP20) as available' }
        Write-Host ("    api/status: release + crypto checkout ({0}) + friends configured" -f ($availableCoins -join ', ')) -ForegroundColor Green

        $badOrderStatus = 0
        try {
            Invoke-WebRequest -Uri "$base/api/license" -Method Post -ContentType 'application/json' -Body '{"order":"RRO1.bad.token"}' -UseBasicParsing -TimeoutSec 30 -ErrorAction Stop | Out-Null
            $badOrderStatus = 200
        } catch {
            if ($_.Exception.Response) { $badOrderStatus = [int]$_.Exception.Response.StatusCode } else { throw }
        }
        if ($badOrderStatus -ne 400) { throw "Invalid order token should return 400, got HTTP $badOrderStatus" }
        Write-Host '    api/license rejects invalid order token: 400' -ForegroundColor Green

        foreach ($blocked in @("/downloads/$zipName", "/downloads/$zipName.sha256", '/install.ps1', '/api/_common.js', '/api/_release.js')) {
            $code = Get-UrlStatus "$base$blocked"
            if ($code -ne 404) { throw "Blocked path check failed for $blocked : expected 404, got HTTP $code" }
        }
        Write-Host '    old public downloads and shared server modules: 404' -ForegroundColor Green

        $badCodeStatus = 0
        try {
            Invoke-WebRequest -Uri "$base/api/download" -Method Post -ContentType 'application/json' -Body '{"code":"wrong-code-deploy-check"}' -UseBasicParsing -TimeoutSec 30 -ErrorAction Stop | Out-Null
            $badCodeStatus = 200
        } catch {
            if ($_.Exception.Response) { $badCodeStatus = [int]$_.Exception.Response.StatusCode } else { throw }
        }
        if ($badCodeStatus -ne 401) { throw "Wrong friend code should return 401, got HTTP $badCodeStatus" }
        Write-Host '    api/download rejects wrong friend code: 401' -ForegroundColor Green

        $commonPath = (Join-Path $serverApi '_common.js').Replace('\', '/')
        $keyPath = $keyFile.Replace('\', '/')
        $nodeScript = "const fs=require('fs');process.env.LICENSE_SIGNING_KEY_B64=fs.readFileSync(process.argv[1],'utf8').replace(/\s+/g,'');const c=require(process.argv[2]);process.stdout.write(c.signLicense('0000-0000-0000-0000'));"
        $testToken = (& node -e $nodeScript $keyPath $commonPath).Trim()
        if (-not $testToken.StartsWith('RR1.')) { throw 'Could not generate a local test license for download verification' }
        $tmpZip = Join-Path $stageParent 'downloaded.zip'
        $bodyJson = @{ license = $testToken } | ConvertTo-Json -Compress
        Invoke-WebRequest -Uri "$base/api/download" -Method Post -ContentType 'application/json' -Body $bodyJson -OutFile $tmpZip -UseBasicParsing -TimeoutSec 60 -ErrorAction Stop | Out-Null
        $remoteBytes = (Get-Item $tmpZip).Length
        $remoteHash = (Get-FileHash $tmpZip -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($remoteBytes -ne $zipBytes -or $remoteHash -ne $actualHash) {
            throw "Gated download mismatch: remote $remoteBytes bytes / $remoteHash vs local $zipBytes bytes / $actualHash"
        }
        Write-Host ("    gated api/download with signed license: {0} bytes, SHA-256 matches" -f $remoteBytes) -ForegroundColor Green

        Write-Host "Deployment verified: $base" -ForegroundColor Green
    }
} finally {
    if ($stageParent -and (Test-Path $stageParent)) {
        Remove-Item -Recurse -Force $stageParent -ErrorAction SilentlyContinue
    }
}
