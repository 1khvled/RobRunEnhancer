@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title RobRun Driver Mapper

if not exist "RobRunMapper.exe" (
    echo RobRunMapper.exe is missing.
    echo Extract the full RobRun Enhancer archive and try again.
    pause
    exit /b 1
)
if not exist "RobRun.sys" (
    echo RobRun.sys is missing.
    echo Extract the full RobRun Enhancer archive and try again.
    pause
    exit /b 1
)

fltmc >nul 2>&1
if errorlevel 1 (
    echo Requesting administrator rights...
    powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process -FilePath '%~f0' -Verb RunAs" >nul 2>&1
    if errorlevel 1 (
        echo Administrator rights are required to map the RobRun driver.
        echo Right-click map-driver.cmd and choose "Run as administrator".
        pause
    )
    exit /b
)

if exist "RobRun.exe" (
    "%~dp0RobRun.exe" --driver-check >nul 2>&1
    if not errorlevel 1 (
        echo The RobRun driver is already mapped and ready.
        pause
        exit /b 0
    )
)

echo Mapping RobRun.sys...
"RobRunMapper.exe" "RobRun.sys"
if errorlevel 1 (
    echo Driver mapping failed.
    pause
    exit /b 1
)
echo RobRun driver mapped successfully.
pause
exit /b 0
