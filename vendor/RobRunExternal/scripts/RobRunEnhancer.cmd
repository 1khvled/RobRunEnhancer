@echo off
setlocal EnableExtensions
title RobRun Enhancer
cd /d "%~dp0"

rem --- Required files -------------------------------------------------------
for %%F in (RobRun.exe RobRun.sys RobRunMapper.exe WebView2Loader.dll) do (
    if not exist "%%F" (
        echo [ERROR] "%%F" is missing from this folder.
        echo         Extract the full RobRun Enhancer archive and try again.
        pause
        exit /b 1
    )
)

rem --- Administrator rights --------------------------------------------------
fltmc >nul 2>&1
if errorlevel 1 (
    echo Requesting administrator rights...
    powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process -FilePath '%~f0' -Verb RunAs" >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] Administrator approval was cancelled or PowerShell is unavailable.
        echo         Right-click RobRunEnhancer.cmd and choose "Run as administrator".
        pause
    )
    exit /b
)

rem --- Kernel driver ---------------------------------------------------------
"%~dp0RobRun.exe" --driver-check >nul 2>&1
if not errorlevel 1 goto driver_ready

echo Mapping the RobRun kernel driver...
"%~dp0RobRunMapper.exe" "%~dp0RobRun.sys"
"%~dp0RobRun.exe" --driver-check >nul 2>&1
if errorlevel 1 (
    echo [ERROR] The RobRun driver could not be mapped.
    echo         Run map-driver.cmd as administrator to see the mapper output.
    pause
    exit /b 1
)

:driver_ready
echo RobRun driver is ready.

rem --- WebView2 runtime (used by the in-game menu) --------------------------
set "WV2_GUID={F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
set "WV2_OK="
reg query "HKLM\SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\%WV2_GUID%" /v pv >nul 2>&1 && set "WV2_OK=1"
if not defined WV2_OK reg query "HKLM\SOFTWARE\Microsoft\EdgeUpdate\Clients\%WV2_GUID%" /v pv >nul 2>&1 && set "WV2_OK=1"
if not defined WV2_OK reg query "HKCU\Software\Microsoft\EdgeUpdate\Clients\%WV2_GUID%" /v pv >nul 2>&1 && set "WV2_OK=1"
if not defined WV2_OK (
    echo [WARNING] Microsoft Edge WebView2 Runtime was not found.
    echo           The overlay still works, but the F1 menu needs WebView2:
    echo           https://developer.microsoft.com/microsoft-edge/webview2/
)

rem --- ROB RUN process -------------------------------------------------------
set "GAME_RUNNING="
tasklist /FI "IMAGENAME eq ROB RUN.exe" /NH 2>nul | find /I "ROB RUN.exe" >nul && set "GAME_RUNNING=1"
if defined GAME_RUNNING goto game_ready

echo ROB RUN is not running. Launching it through Steam...
start "" "steam://rungameid/4262460"
set /a WAIT=0
:wait_game
tasklist /FI "IMAGENAME eq ROB RUN.exe" /NH 2>nul | find /I "ROB RUN.exe" >nul && goto game_ready
set /a WAIT+=1
if %WAIT% GEQ 60 goto game_timeout
if %WAIT% EQU 1 echo Waiting for ROB RUN to start ^(up to 60 seconds^)...
timeout /t 1 /nobreak >nul 2>&1 || ping -n 2 127.0.0.1 >nul
goto wait_game

:game_timeout
echo [ERROR] ROB RUN did not start within 60 seconds.
echo         Open Steam, start ROB RUN, then run RobRunEnhancer.cmd again.
pause
exit /b 1

:game_ready
rem --- One-device license note ---------------------------------------------
if not exist "%APPDATA%\RobRun\license.key" if not exist "%~dp0license.key" (
    echo.
    echo License: this PC is not activated yet.
    echo   The overlay opens on its activation screen: copy your Machine ID,
    echo   send it to the seller, paste the license key you receive and press Activate.
)
if not defined GAME_RUNNING timeout /t 2 /nobreak >nul 2>&1
tasklist /FI "IMAGENAME eq RobRun.exe" /NH 2>nul | find /I "RobRun.exe" >nul && goto overlay_ready
echo Starting the RobRun overlay...
start "" "%~dp0RobRun.exe"
timeout /t 2 /nobreak >nul 2>&1
:overlay_ready
echo.
echo RobRun Enhancer is running.
echo   F1     Settings menu       Insert   Pause / resume ESP
echo   End    Save and exit
echo.
timeout /t 4 >nul 2>&1
exit /b 0
