@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
cl /nologo /O2 /MT /D_CRT_SECURE_NO_WARNINGS /I vendor\RobRunExternal\src\overlay /I vendor\RobRunExternal\src\shared tools\memsniff.c vendor\RobRunExternal\build\memtool\rr_mem.obj /Fe:tools\memsniff.exe advapi32.lib
