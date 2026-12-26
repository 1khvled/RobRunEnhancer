@echo off
setlocal EnableExtensions
title Uninstall RobRun Enhancer

rem --- Administrator rights (needed to stop the elevated overlay) ----------
fltmc >nul 2>&1
if errorlevel 1 (
    echo Requesting administrator rights...
    powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process -FilePath '%~f0' -Verb RunAs" >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] Administrator approval was cancelled or PowerShell is unavailable.
        echo         Right-click Uninstall.cmd and choose "Run as administrator".
        pause
    )
    exit /b
)

echo Uninstalling RobRun Enhancer...
taskkill /IM RobRun.exe /F >nul 2>&1

set "TARGET=%LOCALAPPDATA%\Programs\RobRunEnhancer"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ws=New-Object -ComObject WScript.Shell; Remove-Item -LiteralPath (Join-Path ([Environment]::GetFolderPath('Desktop')) 'RobRun Enhancer.lnk') -Force -ErrorAction SilentlyContinue; Remove-Item -LiteralPath (Join-Path ([Environment]::GetFolderPath('Programs')) 'RobRun Enhancer') -Recurse -Force -ErrorAction SilentlyContinue"
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\RobRunEnhancer" /f >nul 2>&1

set "DELCFG="
set /p "DELCFG=Delete saved settings (%APPDATA%\RobRun) too? [y/N]: "
if /I "%DELCFG%"=="y" rmdir /S /Q "%APPDATA%\RobRun" >nul 2>&1

set "HERE=%~dp0"
if "%HERE:~-1%"=="\" set "HERE=%HERE:~0,-1%"
if /I not "%HERE%"=="%TARGET%" (
    if exist "%TARGET%" rmdir /S /Q "%TARGET%" >nul 2>&1
    echo.
    echo RobRun Enhancer has been removed.
    echo Note: RobRun.sys stays mapped in the kernel until the next reboot.
    pause
    exit /b 0
)

cd /d "%TEMP%"
set "RR_TARGET=%TARGET%"
echo.
echo RobRun Enhancer has been removed.
echo Note: RobRun.sys stays mapped in the kernel until the next reboot.
start "" /b powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -Command "$parent=(Get-CimInstance Win32_Process -Filter ('ProcessId=' + $PID)).ParentProcessId; Wait-Process -Id $parent -Timeout 120 -ErrorAction SilentlyContinue; Start-Sleep -Milliseconds 500; Remove-Item -LiteralPath $env:RR_TARGET -Recurse -Force -ErrorAction SilentlyContinue"
timeout /t 4 >nul 2>&1
exit /b 0
