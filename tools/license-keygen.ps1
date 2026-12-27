<#
.SYNOPSIS
    RobRun Enhancer offline license keygen (seller side only).

.DESCRIPTION
    Issues one-device licenses signed with the seller's ECDSA P-256 private
    key. The overlay embeds only the matching public key and verifies every
    license offline, bound to the buyer's Machine ID.

    The private key is never stored in git. By default it lives at
    secrets\license-key.txt under the repo root (gitignored) and is backed
    up to %USERPROFILE%\.local\share\opencode\files\robrun-license\.

    If the private key is lost, existing licenses still work but no new
    license can be signed for the embedded public key. Keep the backup safe.

.PARAMETER Init
    Create a new key pair and write the private key + backup. Refuses to
    overwrite an existing key unless -Force is also passed. Prints the
    public key blob hex used by the overlay.

.PARAMETER MachineCode
    Buyer Machine ID from the overlay activation screen (or
    "RobRun.exe --machine-code"), e.g. ABCD-EFGH-JKMN-PQRS.

.PARAMETER Buyer
    Optional buyer name embedded in the signed payload (letters, digits,
    spaces, . _ - only; max 32 characters).

.PARAMETER Order
    Optional order reference embedded in the signed payload (letters,
    digits, . _ - only; max 32 characters).

.PARAMETER Output
    File to write the issued license key to (default: .\license.key).

.PARAMETER Verify
    Verify an existing token (-Token) or license file (-Output) instead of
    issuing. If -MachineCode is given, the bound Machine ID must match too.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File tools\license-keygen.ps1 -Init

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File tools\license-keygen.ps1 -MachineCode ABCD-EFGH-JKMN-PQRS -Buyer "Jane D." -Order "EBAY-1234" -Output license.key

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File tools\license-keygen.ps1 -Verify -Output license.key -MachineCode ABCD-EFGH-JKMN-PQRS
#>
[CmdletBinding()]
param(
    [switch]$Init,
    [switch]$Force,
    [string]$MachineCode = '',
    [string]$Buyer = '',
    [string]$Order = '',
    [string]$Output = '',
    [switch]$Verify,
    [string]$Token = '',
    [string]$KeyFile = '',
    [string]$BackupDir = ''
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
if (-not $KeyFile) { $KeyFile = Join-Path $repoRoot 'secrets\license-key.txt' }
if (-not $BackupDir) { $BackupDir = Join-Path $env:USERPROFILE '.local\share\opencode\files\robrun-license' }

$Alphabet = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'

function ConvertTo-B64Url([byte[]]$Bytes) {
    return ([Convert]::ToBase64String($Bytes)).TrimEnd('=').Replace('+', '-').Replace('/', '_')
}

function ConvertFrom-B64Url([string]$Text) {
    if ($Text -notmatch '^[A-Za-z0-9_-]+$') { throw 'not valid base64url' }
    $s = $Text.Replace('-', '+').Replace('_', '/')
    switch ($s.Length % 4) {
        2 { $s += '==' }
        3 { $s += '=' }
        1 { throw 'invalid base64url length' }
    }
    return [Convert]::FromBase64String($s)
}

function Get-PrivateKey([string]$Path) {
    if (-not (Test-Path $Path)) {
        throw "Private key not found: $Path. Run tools\license-keygen.ps1 -Init first or pass -KeyFile."
    }
    $text = (Get-Content -LiteralPath $Path -Raw).Trim()
    try {
        $blob = [Convert]::FromBase64String($text)
        $cng = [System.Security.Cryptography.CngKey]::Import($blob, [System.Security.Cryptography.CngKeyBlobFormat]::Pkcs8PrivateBlob)
        return New-Object System.Security.Cryptography.ECDsaCng($cng)
    } catch {
        throw "Could not load private key from $Path : $($_.Exception.Message)"
    }
}

function Get-PublicHex($Ecdsa) {
    $pub = $Ecdsa.Key.Export([System.Security.Cryptography.CngKeyBlobFormat]::EccPublicBlob)
    return ([BitConverter]::ToString($pub) -replace '-', '').ToLowerInvariant()
}

function Normalize-MachineCode([string]$Code) {
    $compact = ($Code -replace '[^0-9A-Za-z]', '').ToUpperInvariant()
    if ($compact.Length -ne 16) { throw "Machine ID must have 16 symbols (XXXX-XXXX-XXXX-XXXX), got '$Code'." }
    foreach ($ch in $compact.ToCharArray()) {
        if ($Alphabet.IndexOf($ch) -lt 0) {
            throw "Machine ID contains '$ch', which is not in the Crockford alphabet ($Alphabet)."
        }
    }
    return ($compact -replace '(.{4})(?=.)', '$1-')
}

function Test-Field([string]$Value, [string]$Name, [int]$Max) {
    if ($Value -notmatch '^[A-Za-z0-9 ._-]+$') {
        throw "$Name may only contain letters, digits, spaces, dot, underscore and hyphen."
    }
    if ($Value.Length -gt $Max) { throw "$Name is longer than $Max characters." }
}

function Split-LicenseToken([string]$Text) {
    $t = $Text.Trim()
    if ($t.StartsWith('RR1.')) { $t = $t.Substring(4) }
    $parts = $t.Split('.')
    if ($parts.Length -ne 2) { throw 'License key must look like RR1.<payload>.<signature>.' }
    $payload = ConvertFrom-B64Url $parts[0]
    $sig = ConvertFrom-B64Url $parts[1]
    if ($sig.Length -ne 64) { throw "Signature must be 64 bytes, got $($sig.Length)." }
    $payloadText = [Text.Encoding]::ASCII.GetString($payload)
    if ($payloadText -match '[^\x20-\x7E]') { throw 'Payload contains non-printable characters.' }
    return @{ PayloadText = $payloadText; Payload = $payload; Signature = $sig }
}

if ($Init) {
    if ((Test-Path $KeyFile) -and -not $Force) {
        throw "A private key already exists at $KeyFile. Pass -Force to replace it (this invalidates every previously issued license)."
    }
    $ec = New-Object System.Security.Cryptography.ECDsaCng 256
    $privB64 = [Convert]::ToBase64String($ec.Key.Export([System.Security.Cryptography.CngKeyBlobFormat]::Pkcs8PrivateBlob))
    $pubHex = Get-PublicHex $ec
    $keyDir = Split-Path -Parent $KeyFile
    if (-not (Test-Path $keyDir)) { New-Item -ItemType Directory -Force -Path $keyDir | Out-Null }
    [IO.File]::WriteAllText($KeyFile, $privB64 + [Environment]::NewLine, (New-Object Text.ASCIIEncoding))
    try {
        if (-not (Test-Path $BackupDir)) { New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null }
        [IO.File]::WriteAllText((Join-Path $BackupDir 'private-key.txt'), $privB64 + [Environment]::NewLine, (New-Object Text.ASCIIEncoding))
        $note = @(
            'RobRun Enhancer license signing key backup',
            '==========================================',
            '',
            'private-key.txt in this folder signs one-device license keys for RobRun Enhancer.',
            'It matches the public key embedded in RobRun.exe (v1.3.0+).',
            '',
            'Issue a license:',
            '  powershell -ExecutionPolicy Bypass -File tools\license-keygen.ps1 -MachineCode XXXX-XXXX-XXXX-XXXX -Output license.key',
            '',
            'Restore after moving to a new PC:',
            '  copy private-key.txt to <repo>\secrets\license-key.txt',
            '',
            'Never share this file or commit it. Losing it does not break existing',
            'licenses, but you can no longer sign new ones for the embedded public key.'
        )
        [IO.File]::WriteAllLines((Join-Path $BackupDir 'README.txt'), $note, (New-Object Text.UTF8Encoding($false)))
        Write-Host "Backup written: $BackupDir"
    } catch {
        Write-Warning "Could not write backup to $BackupDir : $($_.Exception.Message)"
    }
    Write-Host "Private key: $KeyFile"
    Write-Host "Public key blob (72 bytes hex):"
    Write-Host $pubHex
    return
}

if ($Verify) {
    $ec = Get-PrivateKey $KeyFile
    $text = $Token
    if (-not $text) {
        if (-not $Output) { throw 'Pass -Token <key> or -Output <license.key> with -Verify.' }
        if (-not (Test-Path $Output)) { throw "License file not found: $Output" }
        $text = Get-Content -LiteralPath $Output -Raw
    }
    $parsed = Split-LicenseToken $text
    $sigOk = $false
    try { $sigOk = $ec.VerifyData($parsed.Payload, $parsed.Signature) } catch { $sigOk = $false }
    Write-Host "Payload: $($parsed.PayloadText)"
    Write-Host ("Signature: " + $(if ($sigOk) { 'VALID' } else { 'INVALID' }))
    if ($MachineCode) {
        $mc = Normalize-MachineCode $MachineCode
        $m = [regex]::Match($parsed.PayloadText, '(?:^|;)mc=([^;]+)')
        $bound = if ($m.Success) { $m.Groups[1].Value } else { '' }
        $boundOk = ($bound -eq $mc)
        Write-Host "Machine ID: $bound ($(if ($boundOk) { 'MATCH' } else { 'MISMATCH, expected ' + $mc }))"
        if (-not ($sigOk -and $boundOk)) { exit 1 }
    } elseif (-not $sigOk) {
        exit 1
    }
    return
}

if (-not $MachineCode) {
    throw 'Pass -MachineCode XXXX-XXXX-XXXX-XXXX to issue a license, or -Init to create the signing key.'
}
$mc = Normalize-MachineCode $MachineCode
if ($Buyer) { Test-Field $Buyer 'Buyer' 32 }
if ($Order) { Test-Field $Order 'Order' 32 }
$ec = Get-PrivateKey $KeyFile
$iat = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
$fields = @('v=1', "mc=$mc", 'plan=full', "iat=$iat")
if ($Order) { $fields += "ord=$Order" }
if ($Buyer) { $fields += "name=$Buyer" }
$payloadText = $fields -join ';'
$payload = [Text.Encoding]::ASCII.GetBytes($payloadText)
$sig = $ec.SignData($payload)
if ($sig.Length -ne 64) { throw "Unexpected ECDSA signature length $($sig.Length) (expected raw r||s 64 bytes)." }
if (-not $ec.VerifyData($payload, $sig)) { throw 'Self-check of the fresh signature failed.' }
$tokenText = 'RR1.' + (ConvertTo-B64Url $payload) + '.' + (ConvertTo-B64Url $sig)
if (-not $Output) { $Output = Join-Path (Get-Location).Path 'license.key' }
[IO.File]::WriteAllText($Output, $tokenText + [Environment]::NewLine, (New-Object Text.ASCIIEncoding))
Write-Host "Machine ID: $mc"
Write-Host "Payload:    $payloadText"
Write-Host "License key written to: $Output"
Write-Host ''
Write-Host $tokenText
