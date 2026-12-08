@echo off
REM Brightness Tray — one-click uninstall
REM Stops the tool, removes auto-start, deletes the hidden folder + settings.
taskkill /F /IM pythonw.exe 2>nul
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v BrightnessTray /f 2>nul
attrib -h "%LOCALAPPDATA%\BrightnessTray\brightness_tray.py" 2>nul
attrib -h "%LOCALAPPDATA%\BrightnessTray" 2>nul
rmdir /s /q "%LOCALAPPDATA%\BrightnessTray" 2>nul
rmdir /s /q "%APPDATA%\BrightnessTray" 2>nul
echo Brightness Tray uninstalled completely.
pause
