@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
set ROOT=C:\Users\Abdelli\Projects\RobRunEnhancer\vendor\RobRunExternal
cl /nologo /c /O2 /W4 /MT /utf-8 /D_CRT_SECURE_NO_WARNINGS /DNDEBUG /I%ROOT%\src\overlay /I%ROOT%\src\shared /I%ROOT%\resources /Fo"%ROOT%\build\overlay\obj\rr_game.obj" "%ROOT%\src\overlay\rr_game.c" || exit /b 1
cl /nologo /c /O2 /W4 /MT /utf-8 /D_CRT_SECURE_NO_WARNINGS /DNDEBUG /I%ROOT%\src\overlay /I%ROOT%\src\shared /I%ROOT%\resources /Fo"%ROOT%\build\overlay\obj\rr_esp.obj" "%ROOT%\src\overlay\rr_esp.c" || exit /b 1
link /nologo /OUT:"%ROOT%\build\overlay\RobRun_new.exe" /SUBSYSTEM:WINDOWS /MACHINE:X64 "%ROOT%\build\overlay\obj\*.obj" "%ROOT%\build\overlay\obj\app.res" kernel32.lib user32.lib gdi32.lib comctl32.lib advapi32.lib ole32.lib oleaut32.lib uuid.lib shell32.lib winmm.lib dwmapi.lib d3d11.lib dxgi.lib d2d1.lib dwrite.lib dcomp.lib d3dcompiler.lib dbghelp.lib "/LIBPATH:%ROOT%\third_party\webview2\lib\x64" WebView2Loader.dll.lib
