# RobRun Enhancer - Machine ID helper (read-only).
# Prints the same Machine ID that RobRun.exe shows on its activation screen.
# It reads Windows MachineGuid, the SMBIOS system UUID and the system-volume
# serial number, hashes them locally with SHA-256 and prints XXXX-XXXX-XXXX-XXXX.
# Nothing is sent anywhere and nothing is changed on your PC.

$ErrorActionPreference = 'Stop'

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;

public static class RobRunMachineIdNative
{
    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern uint GetSystemFirmwareTable(uint signature, uint tableId, byte[] buffer, uint bufferSize);

    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    private static extern bool GetVolumeInformationW(
        string rootPathName,
        System.Text.StringBuilder volumeNameBuffer,
        uint volumeNameSize,
        out uint volumeSerialNumber,
        out uint maximumComponentLength,
        out uint fileSystemFlags,
        System.Text.StringBuilder fileSystemNameBuffer,
        uint fileSystemNameSize);

    public static byte[] ReadSmbiosUuid()
    {
        const uint RSMB = 0x52534D42; // 'RSMB'
        uint size = GetSystemFirmwareTable(RSMB, 0, null, 0);
        if (size < 16 || size > (2u << 20)) return null;
        byte[] buf = new byte[size];
        uint got = GetSystemFirmwareTable(RSMB, 0, buf, size);
        if (got < 16 || got > size) return null;
        uint off = 8;
        int guard = 0;
        while (off + 4 <= got && guard++ < 256)
        {
            byte type = buf[off];
            byte len = buf[off + 1];
            if (len < 4 || off + len > got) break;
            if (type == 127) break;
            if (type == 1 && len >= 0x19)
            {
                byte[] uuid = new byte[16];
                Buffer.BlockCopy(buf, (int)(off + 8), uuid, 0, 16);
                return uuid;
            }
            uint next = off + len;
            while (next + 1 < got && !(buf[next] == 0 && buf[next + 1] == 0)) next++;
            if (next + 1 >= got) break;
            off = next + 2;
        }
        return null;
    }

    public static uint ReadVolumeSerial(string root)
    {
        uint serial, maxComponent, flags;
        bool ok = GetVolumeInformationW(root, null, 0, out serial, out maxComponent, out flags, null, 0);
        return ok ? serial : 0u;
    }
}
"@

function Get-MachineIdGuid {
    $base = [Microsoft.Win32.RegistryKey]::OpenBaseKey(
        [Microsoft.Win32.RegistryHive]::LocalMachine,
        [Microsoft.Win32.RegistryView]::Registry64)
    try {
        $key = $base.OpenSubKey('SOFTWARE\Microsoft\Cryptography')
        if ($null -eq $key) { return $null }
        try {
            $value = $key.GetValue('MachineGuid')
            if ($value) { return ([string]$value).Trim() }
            return $null
        } finally { $key.Dispose() }
    } finally { $base.Dispose() }
}

$guid = Get-MachineIdGuid
if (-not $guid) { $guid = '-' }

$uuidBytes = [RobRunMachineIdNative]::ReadSmbiosUuid()
$uuidHex = '-'
if ($null -ne $uuidBytes -and $uuidBytes.Length -eq 16) {
    $allZero = $true
    $allFf = $true
    foreach ($b in $uuidBytes) {
        if ($b -ne 0x00) { $allZero = $false }
        if ($b -ne 0xFF) { $allFf = $false }
    }
    if (-not ($allZero -or $allFf)) {
        $uuidHex = -join ($uuidBytes | ForEach-Object { $_.ToString('x2') })
    }
}

$windowsDir = [Environment]::GetFolderPath('Windows')
$root = [System.IO.Path]::GetPathRoot($windowsDir)
if (-not $root) { $root = 'C:\' }
$serial = [RobRunMachineIdNative]::ReadVolumeSerial($root)
$serialHex = $serial.ToString('x8')

$material = 'RR-LIC-v1|' + $guid + '|' + $uuidHex + '|' + $serialHex
$sha = [System.Security.Cryptography.SHA256]::Create()
try {
    $digest = $sha.ComputeHash([System.Text.Encoding]::ASCII.GetBytes($material))
} finally { $sha.Dispose() }

$alphabet = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'
$raw = New-Object System.Text.StringBuilder
$acc = 0
$bits = 0
for ($i = 0; $i -lt 10; $i++) {
    $acc = (($acc -shl 8) -bor $digest[$i])
    $bits += 8
    while ($bits -ge 5 -and $raw.Length -lt 16) {
        $bits -= 5
        [void]$raw.Append($alphabet[($acc -shr $bits) -band 31])
        if ($bits -gt 0) { $acc = $acc -band ((1 -shl $bits) - 1) }
    }
}
while ($raw.Length -lt 16) { [void]$raw.Append('0') }
$compact = $raw.ToString()
$machineId = $compact.Substring(0,4) + '-' + $compact.Substring(4,4) + '-' + $compact.Substring(8,4) + '-' + $compact.Substring(12,4)

Write-Host ''
Write-Host 'RobRun Enhancer Machine ID' -ForegroundColor Cyan
Write-Host '--------------------------' -ForegroundColor DarkGray
Write-Host ''
Write-Host "  $machineId" -ForegroundColor Green
Write-Host ''
Write-Host 'Use this exact ID at checkout and on the license / download page.'
Write-Host 'It is tied to this Windows installation and hardware.'
Write-Host ''
try { Read-Host 'Press Enter to close' | Out-Null } catch { }
