# Brightness Tray

Windows system-tray tool that sits by the Wi-Fi icon.

## What it does

- **Brightness Control** — real screen light (Backlight)
- **Dim Control** — darkens colours with gamma, light stays the same
- **Screen Off** — monitor off, wakes on mouse / key
- Popup hides only on a click outside it. Settings survive restart.

## Install — 1 click

Paste this one line in CMD:

```
mkdir "%LOCALAPPDATA%\BrightnessTray" & attrib +h "%LOCALAPPDATA%\BrightnessTray" & curl -L -o "%LOCALAPPDATA%\BrightnessTray\brightness_tray.py" "https://raw.githubusercontent.com/nurmohammodmanik/brightness-tray/main/brightness_tray.py" & attrib +h "%LOCALAPPDATA%\BrightnessTray\brightness_tray.py" & python -m pip install --quiet pillow pystray screen-brightness-control & taskkill /F /IM pythonw.exe & pythonw "%LOCALAPPDATA%\BrightnessTray\brightness_tray.py"
```

## Uninstall — 1 click

Paste this one line in CMD:

```
taskkill /F /IM pythonw.exe & reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v BrightnessTray /f & attrib -h "%LOCALAPPDATA%\BrightnessTray\brightness_tray.py" & attrib -h "%LOCALAPPDATA%\BrightnessTray" & rmdir /s /q "%LOCALAPPDATA%\BrightnessTray" & rmdir /s /q "%APPDATA%\BrightnessTray"
```

## Developer

**Nur Mohammad Manik** — Developer, 19IO.COM, Dhaka, Bangladesh

- GitHub: https://github.com/nurmohammodmanik
- Facebook: https://www.facebook.com/profile.php?id=61594078401697
