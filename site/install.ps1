# RobRun Enhancer - one-line web installer (v1.3.2 / game build 27672270)
# Usage:  irm https://robrun-enhancer.vercel.app/install.ps1 | iex
#
# Downloads the official release archive, checks its SHA-256 against the
# published hash, unblocks and extracts it, then starts the normal Install.cmd.
# It never disables Defender, SmartScreen or any other security setting.

& {
  $ErrorActionPreference = 'Stop'
  $ProgressPreference = 'SilentlyContinue'

  $version   = '1.3.2'
  $gameBuild = '27672270'
  $zipName   = "RobRunEnhancer-$gameBuild-v$version.zip"
  $expected  = '90a74cb9e0dac4c97b8f8b9021c7dde7ace3bde9d440f4d9167ee22235965782'
  $urls = @(
    "https://robrun-enhancer.vercel.app/downloads/$zipName",
    "https://github.com/1khvled/RobRunEnhancer/releases/download/v$version/$zipName"
  )
  $work    = Join-Path $env:TEMP "RobRunEnhancer-Setup-$version"
  $zipPath = Join-Path $work $zipName
  $extract = Join-Path $work 'extracted'
  $noLaunch = ($env:ROBRUN_SETUP_NO_LAUNCH -eq '1')

  Write-Host ''
  Write-Host " RobRun Enhancer $version - one-line installer " -ForegroundColor White
  Write-Host ''

  try {
    # TLS 1.2 on Windows PowerShell 5.1
    try {
      [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
    } catch { }

    if (Test-Path -LiteralPath $work) {
      Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
    }
    New-Item -ItemType Directory -Force -Path $extract | Out-Null

    $ok = $false
    $lastError = $null
    foreach ($url in $urls) {
      try {
        Write-Host "==> Downloading $zipName (819 KB)..."
        $wc = New-Object Net.WebClient
        $wc.Headers.Add('User-Agent', "RobRunEnhancer-Setup/$version")
        $wc.DownloadFile($url, $zipPath)
        $wc.Dispose()

        $actual = (Get-FileHash -LiteralPath $zipPath -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($actual -ne $expected) {
          Remove-Item -LiteralPath $zipPath -Force -ErrorAction SilentlyContinue
          throw "SHA-256 mismatch (got $actual)"
        }
        $ok = $true
        break
      } catch {
        $lastError = $_.Exception.Message
        Write-Host "    attempt failed: $lastError" -ForegroundColor Yellow
      }
    }
    if (-not $ok) {
      throw "Could not download a verified copy of $zipName. Check your internet connection and try again. Last error: $lastError"
    }

    Write-Host '==> SHA-256 verified against the published release hash' -ForegroundColor Green

    # The hash matched, so this is the reviewed archive: clear the Mark-of-the-Web
    # on it and on the extracted files so SmartScreen does not block each one.
    Unblock-File -LiteralPath $zipPath -ErrorAction SilentlyContinue
    Expand-Archive -LiteralPath $zipPath -DestinationPath $extract -Force
    Get-ChildItem -LiteralPath $extract -Recurse -File | Unblock-File -ErrorAction SilentlyContinue

    $installCmd = Get-ChildItem -LiteralPath $extract -Recurse -Filter 'Install.cmd' -File | Select-Object -First 1
    if (-not $installCmd) { throw 'Install.cmd was not found inside the archive.' }
    $folder = $installCmd.DirectoryName

    Write-Host '==> Archive extracted and verified' -ForegroundColor Green
    if ($noLaunch) {
      $count = (Get-ChildItem -LiteralPath $folder -File | Measure-Object).Count
      Write-Host "==> Test mode: extraction OK ($count files in $folder)"
      return
    }

    Write-Host '==> Starting Install.cmd - approve the administrator (UAC) prompt...'
    Write-Host ''
    $p = Start-Process -FilePath $env:ComSpec -ArgumentList '/c', ('"' + $installCmd.FullName + '"') -WorkingDirectory $folder -Wait -PassThru
    if ($p.ExitCode -ne 0) {
      throw "Install.cmd exited with code $($p.ExitCode). Run it again from $folder if needed."
    }
    Write-Host ''
    Write-Host 'Done. RobRun Enhancer is installed and launching.' -ForegroundColor Green
  } finally {
    if (-not $noLaunch) {
      Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
    }
  }
}
