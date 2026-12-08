@echo off
REM Brightness Tray — one-click install
REM Copies the tool into the hidden safe folder (NOT Downloads),
REM installs requirements and starts it.
set "DEST=%LOCALAPPDATA%\BrightnessTray"
mkdir "%DEST%" 2>nul
copy /y "%~dp0brightness_tray.py" "%DEST%\brightness_tray.py"
attrib +h "%DEST%"
attrib +h "%DEST%\brightness_tray.py"
python -m pip install --quiet pillow pystray screen-brightness-control
taskkill /F /IM pythonw.exe 2>nul
start /min "" pythonw "%DEST%\brightness_tray.py"
echo Brightness Tray installed — look for the sun icon in the system tray.
pause
