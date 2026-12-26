@echo off
rem Starts the fuel and brake test in Godot, or another level given after the name.
setlocal
set "LEVEL=%~1"
if "%LEVEL%"=="" set "LEVEL=res://coal/levels/test_coal.tscn"
set "GODOT_EXE=%~dp0Saved\Godot\Godot_v4.8-stable_win64.exe"
if not exist "%GODOT_EXE%" set "GODOT_EXE=%LOCALAPPDATA%\Programs\Godot-4.8\Godot_v4.8-stable_win64.exe"
if exist "%GODOT_EXE%" goto :play
echo Godot 4.8 isn't on this PC yet. Run PlayTestingArea.bat once to get it.
pause
exit /b 1

:play
"%GODOT_EXE%" --headless --path "%~dp0Game" --import >nul 2>&1
start "" "%GODOT_EXE%" --path "%~dp0Game" %LEVEL%
