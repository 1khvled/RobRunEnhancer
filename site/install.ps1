# RobRun Enhancer - one-line web installer (v1.3.3 / game build 27672270)
# Usage:  irm https://robrun-enhancer.vercel.app/install.ps1 | iex
#
# What it does:
#   1. Asks for administrator approval once (UAC).
#   2. Adds a Microsoft Defender exclusion for the install folder and the
#      temporary setup folder ONLY - Defender stays fully enabled elsewhere.
#      (Set ROBRUN_NO_DEFENDER_EXCLUSION=1 to skip this step.)
#   3. Downloads the official release archive and verifies its SHA-256.
#   4. Unblocks it, extracts it, runs the normal Install.cmd and cleans up.

param([switch]$Elevated)

& {
  $ErrorActionPreference = 'Stop'
  $ProgressPreference = 'SilentlyContinue'

  $version   = '1.3.3'
  $gameBuild = '27672270'
  $zipName   = "RobRunEnhancer-$gameBuild-v$version.zip"
  $expected  = 'a92a8e73ccec2526aff3612729e6c53cc73abcfd46a2548a3ce569aa855c4c5e'
  $siteBase  = 'https://robrun-enhancer.vercel.app'
  $zipUrls = @(
    "$siteBase/downloads/$zipName",
    "https://github.com/1khvled/RobRunEnhancer/releases/download/v$version/$zipName"
  )
  $scriptUrls = @(
    "$siteBase/install.ps1",
    "https://raw.githubusercontent.com/1khvled/RobRunEnhancer/master/site/install.ps1"
  )
  $work     = Join-Path $env:TEMP "RobRunEnhancer-Setup-$version"
  $zipPath  = Join-Path $work $zipName
  $extract  = Join-Path $work 'extracted'
  $target   = Join-Path $env:LOCALAPPDATA 'Programs\RobRunEnhancer'
  $noLaunch = ($env:ROBRUN_SETUP_NO_LAUNCH -eq '1')

  function Test-Admin {
    $id = [Security.Principal.WindowsIdentity]::GetCurrent()
    (New-Object Security.Principal.WindowsPrincipal($id)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
  }

  Write-Host ''
  Write-Host " RobRun Enhancer $version - one-line installer " -ForegroundColor White
  Write-Host ''

  if (-not $Elevated -and -not $noLaunch -and -not (Test-Admin)) {
    # Bootstrap: fetch a copy of this script, then re-run it elevated (one UAC prompt).
    if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue }
    New-Item -ItemType Directory -Force -Path $work | Out-Null
    $bootScript = Join-Path $work 'install-elevated.ps1'
    $fetched = $false
    foreach ($u in $scriptUrls) {
      try {
        $wc = New-Object Net.WebClient
        $wc.Headers.Add('User-Agent', "RobRunEnhancer-Setup/$version")
        $wc.DownloadFile($u, $bootScript)
        $wc.Dispose()
        if ((Get-Item -LiteralPath $bootScript).Length -gt 1000) { $fetched = $true; break }
      } catch { }
    }
    if (-not $fetched) { throw 'Could not download the installer script. Check your internet connection and try again.' }
    Write-Host '==> Requesting administrator approval (one UAC prompt)...'
    $argLine = '-NoProfile -ExecutionPolicy Bypass -File "' + $bootScript + '" -Elevated'
    try {
      $p = Start-Process -FilePath 'powershell.exe' -Verb RunAs -ArgumentList $argLine -Wait -PassThru
    } catch {
      Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
      throw 'Administrator approval was cancelled. Nothing was installed.'
    }
    $code = $null
    if ($p) { $code = $p.ExitCode }
    Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
    if ($null -ne $code -and $code -ne 0) { throw "Installer exited with code $code. Nothing was changed." }
    return
  }

  try {
    # TLS 1.2 on Windows PowerShell 5.1
    try {
      [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
    } catch { }

    if (Test-Path -LiteralPath $work) {
      Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
    }
    New-Item -ItemType Directory -Force -Path $extract | Out-Null

    # --- Narrow Defender exclusion: install folder + temporary setup folder only ---
    $addedExclusions = @()
    $installStarted = $false
    $skipExclusion = ($env:ROBRUN_NO_DEFENDER_EXCLUSION -eq '1')
    if (-not $noLaunch) {
      if ($skipExclusion) {
        Write-Host '==> Skipping Defender exclusion (ROBRUN_NO_DEFENDER_EXCLUSION=1)'
      } else {
        try {
          $existing = @()
          try { $existing = @((Get-MpPreference).ExclusionPath) } catch { }
          foreach ($exPath in @($target, $work)) {
            if ($existing -notcontains $exPath) {
              Add-MpPreference -ExclusionPath $exPath -ErrorAction Stop
              $addedExclusions += $exPath
            }
          }
          Write-Host "==> Defender exclusion added for $target" -ForegroundColor Green
          Write-Host '    Defender stays fully enabled everywhere else - this only stops the RobRunMapper.exe heuristic false positive.'
        } catch {
          Write-Host "==> Could not add the Defender exclusion automatically: $($_.Exception.Message)" -ForegroundColor Yellow
          Write-Host '    Continuing without it. If Defender removes RobRunMapper.exe, add the folder exclusion manually:'
          Write-Host "    Windows Security > Virus & threat protection > Manage settings > Exclusions > Add folder > $target"
        }
      }
    }

    # --- Download + verify (two mirrors, same pinned SHA-256) ---
    $ok = $false
    $lastError = $null
    foreach ($url in $zipUrls) {
      try {
        Write-Host "==> Downloading $zipName (823 KB)..."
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

    if (-not (Test-Path -LiteralPath (Join-Path $folder 'RobRunMapper.exe'))) {
      throw "RobRunMapper.exe is missing after extraction - Defender may have quarantined it. Add the folder exclusion ($target) as described at $siteBase/setup.html#defender and run this installer again."
    }

    Write-Host '==> Archive extracted and verified' -ForegroundColor Green
    if ($noLaunch) {
      $count = (Get-ChildItem -LiteralPath $folder -File | Measure-Object).Count
      Write-Host "==> Test mode: extraction OK ($count files in $folder)"
      return
    }

    Write-Host '==> Starting Install.cmd...'
    Write-Host ''
    $installStarted = $true
    $p = Start-Process -FilePath $env:ComSpec -ArgumentList '/c', ('"' + $installCmd.FullName + '"') -WorkingDirectory $folder -Wait -PassThru
    $code = $null
    if ($p) { $code = $p.ExitCode }
    if ($null -ne $code -and $code -ne 0) {
      throw "Install.cmd exited with code $code. See the installer window, or run this installer again."
    }
    Write-Host ''
    Write-Host 'Done. RobRun Enhancer is installed and launching.' -ForegroundColor Green
  } finally {
    if (-not $noLaunch) {
      # Remove the temporary setup-folder exclusion. Keep the install-folder exclusion
      # once installation started; remove it too if this run failed before installing.
      foreach ($ex in $addedExclusions) {
        if ($ex -eq $work -or (-not $installStarted -and $ex -eq $target)) {
          try { Remove-MpPreference -ExclusionPath $ex -ErrorAction SilentlyContinue } catch { }
        }
      }
      Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
    }
  }
}
