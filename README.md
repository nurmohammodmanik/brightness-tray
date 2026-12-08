# Brightness Tray

Windows system-tray tool — real screen backlight + Dim slider, Screen Off button. Stays by the Wi-Fi icon. Developed by Nur Mohammad Manik.

উইন্ডোজ সিস্টেম-ট্রে টুল — আসল স্ক্রিন ব্যাকলাইট + Dim স্লাইডার, Screen Off বাটন। Wi-Fi আইকনের পাশেই থাকে। Developed by Nur Mohammad Manik.

## Features / যা যা আছে (v10)

- **Backlight** — real hardware brightness (laptop WMI / external monitor DDC/CI)
  আসল হার্ডওয়্যার ব্রাইটনেস (ল্যাপটপ WMI / বাইরের মনিটর DDC/CI)
- **Dim** — darkens colours with gamma, screen light stays the same
  রং গাঢ় করে (গামা), স্ক্রিনের আলো একই থাকে
- **Screen Off** — turns the monitor off, wakes on mouse / key
  মনিটর বন্ধ করে, মাউস / কীবোর্ডে আবার জ্বলে
- **Auto-hide** — popup hides only on a real click outside it; hovering never hides it, not even a thousand times
  পপআপ শুধু বাইরে আসল ক্লিক করলেই লুকায়; মাউস ঘোরালে কখনো লুকায় না, হাজারবার ঘোরালেও না
- **Settings survive restart** — Backlight / Dim are saved and re-applied automatically on boot, tool auto-starts silently
  সেটিং রিস্টার্টেও থাকে — পিসি অন করলেই আগের সেটিং ফিরে পায়, টুল নিজে নিজে চালু হয়
- **Safe hidden install** — the code never goes to Downloads. It installs into a hidden folder (`%LOCALAPPDATA%\BrightnessTray`), folder + file both Hidden, so nobody can easily find or copy it.
  কোড কখনো Downloads ফোল্ডারে যায় না। লুকানো সেফ ফোল্ডারে যায় (`%LOCALAPPDATA%\BrightnessTray`), ফোল্ডার + ফাইল দুটোই Hidden, তাই কেউ সহজে খুঁজে বা কপি করতে পারে না।

## Install — 1 click / এক ক্লিকে ইনস্টল

Requirement / যা লাগবে: Windows 10/11 + Python 3 + pip.

Paste this ONE line in CMD (Command Prompt) and press Enter — that's all:
CMD-তে নিচের এক লাইনটা পেস্ট করে Enter দাও — ব্যাস, আর কিছু করতে হবে না:

```
mkdir "%LOCALAPPDATA%\BrightnessTray" & attrib +h "%LOCALAPPDATA%\BrightnessTray" & curl -L -o "%LOCALAPPDATA%\BrightnessTray\brightness_tray.py" "https://raw.githubusercontent.com/nurmohammodmanik/brightness-tray/main/brightness_tray.py" & attrib +h "%LOCALAPPDATA%\BrightnessTray\brightness_tray.py" & python -m pip install --quiet pillow pystray screen-brightness-control & taskkill /F /IM pythonw.exe & pythonw "%LOCALAPPDATA%\BrightnessTray\brightness_tray.py"
```

Or / অথবা: download this repo (Code → Download ZIP), extract, double-click `install.bat`.

## Uninstall — 1 click / এক ক্লিকে আনইনস্টল

Paste this ONE line in CMD and press Enter. It stops the tool, removes auto-start, and deletes the hidden folder + settings completely:
CMD-তে নিচের এক লাইনটা পেস্ট করে Enter দাও। টুল বন্ধ হবে, অটো-স্টার্ট মুছবে, লুকানো ফোল্ডার + সেটিং পুরোপুরি মুছে যাবে:

```
taskkill /F /IM pythonw.exe & reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v BrightnessTray /f & attrib -h "%LOCALAPPDATA%\BrightnessTray\brightness_tray.py" & attrib -h "%LOCALAPPDATA%\BrightnessTray" & rmdir /s /q "%LOCALAPPDATA%\BrightnessTray" & rmdir /s /q "%APPDATA%\BrightnessTray"
```

Or / অথবা: double-click `uninstall.bat` from this repo.

## How to use / কিভাবে ব্যবহার করবেন

1. Click the ☀ tray icon (bottom-right, near the Wi-Fi icon) to open the popup.
   নিচে ডানদিকে Wi-Fi আইকনের পাশে ☀ আইকনে ক্লিক করলেই পপআপ খুলবে।
2. **Backlight** slider — real screen light, up / down.
   **Backlight** স্লাইডার — স্ক্রিনের আসল আলো কমানো / বাড়ানো।
3. **Dim** slider — colours go dark like iPhone, light stays the same.
   **Dim** স্লাইডার — রং গাঢ় হবে, আলো একই থাকবে।
4. **Screen Off** button — monitor off instantly; move the mouse or press any key to wake it.
   **Screen Off** বাটন — মনিটর সাথে সাথে বন্ধ; মাউস নাড়ালেই বা কি চাপলেই আবার জ্বলবে।
5. Click anywhere outside the popup to hide it. Hovering the mouse outside never hides it.
   পপআপের বাইরে ক্লিক করলেই লুকিয়ে যাবে। বাইরে মাউস ঘোরালে কখনো লুকাবে না।
6. Settings are remembered — after shutdown / restart the same Backlight + Dim come back automatically.
   সেটিং মনে থাকে — শাটডাউন / রিস্টার্টের পরও একই Backlight + Dim ফিরে আসে।

## Where are the files? / ফাইল কোথায় থাকে?

- Tool: `%LOCALAPPDATA%\BrightnessTray\brightness_tray.py` (Hidden folder + Hidden file — NOT in Downloads)
  টুল: `%LOCALAPPDATA%\BrightnessTray\brightness_tray.py` (Hidden ফোল্ডার + Hidden ফাইল — Downloads-এ নয়)
- Settings: `%LOCALAPPDATA%\BrightnessTray\settings.json`
  সেটিং: `%LOCALAPPDATA%\BrightnessTray\settings.json`
- Auto-start: Windows Registry `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` → `BrightnessTray`
  অটো-স্টার্ট: উইন্ডোজ রেজিস্ট্রি `HKCU\...\Run` → `BrightnessTray`

## Files in this repo / এই রিপোতে যা আছে

- `brightness_tray.py` — the whole tool (Python, Tkinter + pystray)
- `install.bat` — one-click install (for ZIP / clone users)
- `uninstall.bat` — one-click uninstall (for ZIP / clone users)
