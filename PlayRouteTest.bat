@echo off
rem Starts the route test: pick preset paths on a map in the mist, with coal, food, parts, mystery events, battles and the black fog. The first start gets Godot 4.8 if this PC doesn't have it, and prepares the models.
setlocal
set "FOLDER=%LOCALAPPDATA%\Programs\Godot-4.8"
set "GODOT_EXE=%FOLDER%\Godot_v4.8-stable_win64.exe"
set "ZIP=%TEMP%\godot-4.8.zip"
set "EXPECTED=77434f7784af1cdec189904028a8ba1fe491c101d95eed480f9fe09d960eb33c06bd1115b03f5ad70a644315973b869296eb1cc9b8be45940b0acce4a0dd9b7a"

if exist "%GODOT_EXE%" goto :prepare
echo Getting Godot 4.8 from its official page, about 70 MB...
curl.exe -L --fail -o "%ZIP%" https://github.com/godotengine/godot/releases/download/4.8-stable/Godot_v4.8-stable_win64.exe.zip || goto :failed
powershell -NoProfile -Command "if ((Get-FileHash -Algorithm SHA512 -LiteralPath $env:ZIP).Hash -ne $env:EXPECTED) { exit 1 }" || goto :failed
if not exist "%FOLDER%" mkdir "%FOLDER%"
tar.exe -xf "%ZIP%" -C "%FOLDER%" || goto :failed
del "%ZIP%"

:prepare
echo Preparing the models. The first time takes a few minutes, later it is quick.
"%GODOT_EXE%" --headless --path "%~dp0Game" --import >nul 2>&1
start "" "%GODOT_EXE%" --path "%~dp0Game" res://levels/routes/route_trip.tscn
exit /b 0

:failed
echo Couldn't get Godot. Check the internet connection and try again.
pause
exit /b 1
