@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
cl /nologo /c /O2 /W4 /MT /utf-8 /D_CRT_SECURE_NO_WARNINGS /DNDEBUG /Ivendor\RobRunExternal\src\overlay /Ivendor\RobRunExternal\src\shared /Ivendor\RobRunExternal\resources /Fo"%TEMP%\rr_game_chk.obj" vendor\RobRunExternal\src\overlay\rr_game.c
