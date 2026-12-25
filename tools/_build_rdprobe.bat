@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
cl /nologo /O2 /MT /D_CRT_SECURE_NO_WARNINGS /I vendor\RobRunExternal\src\overlay /I vendor\RobRunExternal\src\shared tools\rdprobe.c vendor\RobRunExternal\build\overlay\obj\rr_mem.obj vendor\RobRunExternal\build\overlay\obj\rr_unity.obj /Fe:tools\rdprobe.exe advapi32.lib
