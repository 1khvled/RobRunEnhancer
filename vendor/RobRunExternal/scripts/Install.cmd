@echo off
setlocal EnableExtensions
title RobRun Enhancer Setup
set "SRC=%~dp0"
if "%SRC:~-1%"=="\" set "SRC=%SRC:~0,-1%"
set "TARGET=%LOCALAPPDATA%\Programs\RobRunEnhancer"

for %%F in (RobRun.exe RobRun.sys RobRunMapper.exe WebView2Loader.dll RobRun.ico RobRunEnhancer.cmd Uninstall.cmd) do (
    if not exist "%SRC%\%%F" (
        echo [ERROR] "%%F" is missing from "%SRC%".
        echo         Extract the full RobRun Enhancer archive and run Install.cmd again.
        pause
        exit /b 1
    )
)

echo Installing RobRun Enhancer for %USERNAME%...
echo   from: %SRC%
echo   to:   %TARGET%
echo.

taskkill /IM RobRun.exe /F >nul 2>&1

if /I "%SRC%"=="%TARGET%" goto already_in_place
if not exist "%TARGET%" mkdir "%TARGET%"
if errorlevel 1 (
    echo [ERROR] Could not create "%TARGET%".
    pause
    exit /b 1
)
for %%F in (RobRun.exe RobRun.sys RobRunMapper.exe WebView2Loader.dll RobRun.ico RobRunEnhancer.cmd map-driver.cmd run.cmd Uninstall.cmd README.md VERSION.txt) do (
    if exist "%SRC%\%%F" copy /Y "%SRC%\%%F" "%TARGET%\" >nul
)
if not exist "%TARGET%\RobRun.exe" (
    echo [ERROR] Copying the RobRun Enhancer files failed.
    pause
    exit /b 1
)

:already_in_place
set "RR_TARGET=%TARGET%"
set "RR_ICON=%TARGET%\RobRun.ico"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; $target=$env:RR_TARGET; $icon=$env:RR_ICON; $ws=New-Object -ComObject WScript.Shell; function New-Link($path,$file,$desc,$ico){ $s=$ws.CreateShortcut($path); $s.TargetPath=$file; $s.WorkingDirectory=$target; $s.IconLocation=$ico; $s.Description=$desc; $s.Save() }; $desktop=[Environment]::GetFolderPath('Desktop'); New-Link (Join-Path $desktop 'RobRun Enhancer.lnk') (Join-Path $target 'RobRunEnhancer.cmd') 'RobRun Enhancer' $icon; $folder=Join-Path ([Environment]::GetFolderPath('Programs')) 'RobRun Enhancer'; New-Item -ItemType Directory -Force -Path $folder | Out-Null; New-Link (Join-Path $folder 'RobRun Enhancer.lnk') (Join-Path $target 'RobRunEnhancer.cmd') 'RobRun Enhancer' $icon; $un=Join-Path $folder 'Uninstall RobRun Enhancer.lnk'; $s=$ws.CreateShortcut($un); $s.TargetPath=(Join-Path $target 'Uninstall.cmd'); $s.WorkingDirectory=$target; $s.IconLocation=(Join-Path $target 'RobRun.exe')+',0'; $s.Description='Uninstall RobRun Enhancer'; $s.Save()"
if errorlevel 1 echo [WARNING] Desktop / Start Menu shortcuts could not be created.

set "RR_VER="
if exist "%TARGET%\VERSION.txt" (
    for /f "tokens=2 delims=:" %%V in ('findstr /b /c:"Version:" "%TARGET%\VERSION.txt"') do set "RR_VER=%%V"
)
set "RR_VER=%RR_VER: =%"
if not defined RR_VER set "RR_VER=1.4.0"
set "UNKEY=HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\RobRunEnhancer"
reg add "%UNKEY%" /v DisplayName /d "RobRun Enhancer" /f >nul
reg add "%UNKEY%" /v DisplayVersion /d "%RR_VER%" /f >nul
reg add "%UNKEY%" /v Publisher /d "RobRun Enhancer" /f >nul
reg add "%UNKEY%" /v InstallLocation /d "%TARGET%" /f >nul
reg add "%UNKEY%" /v DisplayIcon /d "%TARGET%\RobRun.ico" /f >nul
reg add "%UNKEY%" /v UninstallString /d "\"%TARGET%\Uninstall.cmd\"" /f >nul
reg add "%UNKEY%" /v NoModify /t REG_DWORD /d 1 /f >nul
reg add "%UNKEY%" /v NoRepair /t REG_DWORD /d 1 /f >nul

echo Existing license and settings in %APPDATA%\RobRun are kept.
echo Installation complete. Launching RobRun Enhancer...
echo.
call "%TARGET%\RobRunEnhancer.cmd"
exit /b %errorlevel%
