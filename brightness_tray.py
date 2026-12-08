"""
Brightness + Dim — System Tray Tool v10 (Windows)
======================================================
Sudu eitukui thakbe, ar kichu noy:
  1. BACKLIGHT — display er ASOL ALO (SBC -> WMI -> DDC/CI)
  2. DIM — rong GARO, iPhone style (gamma, aloo same thake)
  3. SCREEN OFF — monitor er power bondho. Mouse/key tei jolbe.
  Footer e branding: Developed by Nur Mohammad Manik

v6 te ja bodleche (final):
  * Room Dark BAD — kaj korchilo na bole soriye deoa holo.
  * Scroll BAD — upore-niche korar dorkar nei; popup er size
    adjust kora, sob option ek screen ei dekha jabe.
  * "Auto-start" lekha BAD — auto-start code chupchap vitore
    cholbe (restart eo asbe), kintu kothao lekha thakbe na.
  * FAST, glassy dark design, no Python taskbar icon — ager motoi.

v10 te ja bodleche (safe install):
  * Code ar Downloads e thake na — lukano safe folder e jay:
    %LOCALAPPDATA%\\BrightnessTray (AppData\\Local\\BrightnessTray),
    folder + file duitai Hidden attribute, sahoje khuje paoa
    ba copy kora jay na.
  * Settings o ekhon oi folder ei thake (settings.json); purono
    %APPDATA%\\BrightnessTray\\settings.json thakle ekbar migrate
    kore nebe.
  * App chalu holei nijer folder/file ke Hidden kore dey.
  * One-click install (install.bat / install command) ar one-click
    uninstall (uninstall.bat / uninstall command) — uninstall e
    auto-start registry, folder, settings sob muche jay.
"""

import ctypes
import json
import os
import subprocess
import sys
import threading
import time
import tkinter as tk

if sys.platform != "win32":
    print("Ye tool sirf Windows ke liye hai.")
    sys.exit(1)

import winreg

MIN_BRIGHT = 5
MAX_BRIGHT = 100
STEP = 10
APP_NAME = "BrightnessTray"

BG = "#0e1013"
CARD = "#1c1f26"
CARD_HI = "#262a33"
TEXT = "#f5f7fa"
MUTED = "#9aa3b2"
ACCENT = "#ffd60a"
BRAND = "Developed by Nur Mohammad Manik"


# ---------- 1. BACKLIGHT ----------
_METHOD = None
_sbc = None
try:
    import screen_brightness_control as _sbc
except Exception:
    _sbc = None


def _run_ps(command):
    out = subprocess.run(["powershell", "-NoProfile", "-Command", command],
                         capture_output=True, text=True, timeout=15)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip() or "PowerShell failed")
    return out.stdout.strip()


def _sbc_get():
    return int(_sbc.get_brightness()[0])


def _sbc_set(level):
    _sbc.set_brightness(level)


def _wmi_get():
    return int(_run_ps(
        "(Get-CimInstance -Namespace root/wmi -ClassName WmiMonitorBrightness"
        " | Select-Object -First 1).CurrentBrightness"))


def _wmi_set(level):
    _run_ps(
        "Invoke-CimMethod -Namespace root/wmi -ClassName WmiMonitorBrightnessMethods"
        " -MethodName WmiSetBrightness"
        f" -Arguments @{{Timeout=1; Brightness={level}}}")


class _PhysicalMonitor(ctypes.Structure):
    _fields_ = [("hPhysicalMonitor", ctypes.c_void_p),
                ("szPhysicalMonitorDescription", ctypes.c_wchar * 128)]


def _ddc_get_set(level=None):
    user32 = ctypes.windll.user32
    dxva2 = ctypes.windll.dxva2
    hmonitor = user32.MonitorFromPoint(ctypes.c_long(0), ctypes.c_long(0), 1)
    count = ctypes.c_ulong(0)
    if not dxva2.GetNumberOfPhysicalMonitorsFromHMONITOR(hmonitor, ctypes.byref(count)):
        raise RuntimeError("No physical monitor")
    monitors = (_PhysicalMonitor * count.value)()
    if not dxva2.GetPhysicalMonitorsFromHMONITOR(hmonitor, count, monitors):
        raise RuntimeError("GetPhysicalMonitors failed")
    try:
        if level is None:
            mn, cur, mx = ctypes.c_ulong(), ctypes.c_ulong(), ctypes.c_ulong()
            ok = dxva2.GetMonitorBrightness(monitors[0].hPhysicalMonitor,
                                            ctypes.byref(mn), ctypes.byref(cur), ctypes.byref(mx))
            if not ok:
                raise RuntimeError("GetMonitorBrightness failed")
            return int(cur.value)
        ok = dxva2.SetMonitorBrightness(monitors[0].hPhysicalMonitor,
                                        ctypes.c_ulong(level))
        if not ok:
            raise RuntimeError("SetMonitorBrightness failed")
        return level
    finally:
        dxva2.DestroyPhysicalMonitors(ctypes.c_ulong(count), monitors)


def get_brightness():
    global _METHOD
    if _METHOD == "sbc":
        return _sbc_get()
    if _METHOD == "wmi":
        return _wmi_get()
    if _METHOD == "ddc":
        return _ddc_get_set()
    if _sbc is not None:
        try:
            v = _sbc_get()
            _METHOD = "sbc"
            return v
        except Exception:
            pass
    try:
        v = _wmi_get()
        _METHOD = "wmi"
        return v
    except Exception:
        pass
    v = _ddc_get_set()
    _METHOD = "ddc"
    return v


def set_brightness(level):
    level = max(MIN_BRIGHT, min(MAX_BRIGHT, int(level)))
    if _METHOD == "sbc":
        _sbc_set(level)
    elif _METHOD == "wmi":
        _wmi_set(level)
    elif _METHOD == "ddc":
        _ddc_get_set(level)
    else:
        get_brightness()
        set_brightness(level)
    return level


def backlight_method_name():
    return {"sbc": "screen-brightness-control",
            "wmi": "WMI (laptop screen)",
            "ddc": "DDC/CI (external monitor)"}.get(_METHOD, "not detected")


# ---------- 2. DIM: gamma ramp ----------
def set_gamma(level):
    level = max(MIN_BRIGHT, min(MAX_BRIGHT, int(level)))
    factor = level / 100.0
    ramp = (ctypes.c_ushort * (256 * 3))()
    for i in range(256):
        v = int(min(65535, i * 256 * factor))
        ramp[i] = v
        ramp[256 + i] = v
        ramp[512 + i] = v
    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32
    hdc = user32.GetDC(0)
    try:
        gdi32.SetDeviceGammaRamp(hdc, ctypes.byref(ramp))
    finally:
        user32.ReleaseDC(0, hdc)
    return level


# ---------- 3. SCREEN OFF ----------
def screen_off():
    ctypes.windll.user32.SendMessageW(0xFFFF, 0x0112, 0xF170, 2)


# ---------- FAST applier ----------
class Applier(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.cond = threading.Condition()
        self.pending_back = None
        self.pending_dim = None
        self.running = True

    def request_back(self, level):
        with self.cond:
            self.pending_back = max(MIN_BRIGHT, min(MAX_BRIGHT, int(level)))
            self.cond.notify()

    def request_dim(self, level):
        with self.cond:
            self.pending_dim = max(MIN_BRIGHT, min(MAX_BRIGHT, int(level)))
            self.cond.notify()

    def stop(self):
        with self.cond:
            self.running = False
            self.cond.notify()

    def run(self):
        while True:
            with self.cond:
                if not self.running and self.pending_back is None and self.pending_dim is None:
                    return
                if self.pending_back is None and self.pending_dim is None:
                    self.cond.wait(timeout=0.2)
                    continue
                self.cond.wait(timeout=0.07)
                if self.pending_back is None and self.pending_dim is None:
                    continue
                back, dim = self.pending_back, self.pending_dim
                self.pending_back = None
                self.pending_dim = None
            if back is not None:
                try:
                    set_brightness(back)
                except Exception:
                    pass
            if dim is not None:
                try:
                    set_gamma(dim)
                except Exception:
                    pass


# ---------- Auto-start (chupchap — kothao lekha thakbe na) ----------
def _startup_command():
    exe = sys.executable.replace("python.exe", "pythonw.exe")
    script = os.path.abspath(__file__)
    return f'"{exe}" "{script}"'


def autostart_enabled():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\CurrentVersion\Run") as k:
            winreg.QueryValueEx(k, APP_NAME)
            return True
    except Exception:
        return False


def set_autostart(on):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                        r"Software\Microsoft\Windows\CurrentVersion\Run",
                        0, winreg.KEY_SET_VALUE) as k:
        if on:
            winreg.SetValueEx(k, APP_NAME, 0, winreg.REG_SZ, _startup_command())
        else:
            try:
                winreg.DeleteValue(k, APP_NAME)
            except FileNotFoundError:
                pass


def ensure_autostart():
    try:
        if not autostart_enabled():
            set_autostart(True)
    except Exception:
        pass


# ---------- Safe install folder: Downloads noy, lukano folder ----------
# %LOCALAPPDATA%\BrightnessTray — AppData\Local er vitore, Hidden.
# Downloads e thakle je keu file ta khuje copy korte pare; ekhane pare na.
def _install_dir():
    base = os.environ.get("LOCALAPPDATA")
    if not base:
        base = os.path.join(os.path.expanduser("~"), "AppData", "Local")
    return os.path.join(base, "BrightnessTray")


def _hide_path(path):
    try:
        ctypes.windll.kernel32.SetFileAttributesW(path, 0x02)  # Hidden
    except Exception:
        pass


def _hide_install_folder():
    # App chalu holei nijer folder + file ke Hidden kore dey.
    try:
        _hide_path(os.path.dirname(os.path.abspath(__file__)))
        _hide_path(os.path.abspath(__file__))
    except Exception:
        pass


# ---------- Settings save/load — shutdown er poreo same setting firbe ----------
def _settings_path():
    return os.path.join(_install_dir(), "settings.json")


def _old_settings_path():
    # v9 porjonto settings ekhane thakto — thakle ekbar migrate hobe
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    return os.path.join(base, "BrightnessTray", "settings.json")


def _read_settings_file(path):
    with open(path, "r", encoding="utf-8") as f:
        d = json.load(f)
    return {"backlight": int(d.get("backlight", 60)),
            "dim": int(d.get("dim", 100))}


def load_settings():
    try:
        return _read_settings_file(_settings_path())
    except Exception:
        pass
    try:
        s = _read_settings_file(_old_settings_path())
        save_settings(s["backlight"], s["dim"])  # notun folder e migrate
        return s
    except Exception:
        return {"backlight": 60, "dim": 100}


def save_settings(backlight, dim):
    try:
        path = _settings_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"backlight": int(backlight), "dim": int(dim)}, f)
        _hide_path(os.path.dirname(path))
    except Exception:
        pass


# ---------- Tray icon ----------
try:
    import pystray
    from PIL import Image, ImageDraw
except ImportError as e:
    print("Age eta install koro:\n  pip install pystray pillow screen-brightness-control")
    print("Missing:", e)
    sys.exit(1)


def make_icon(level):
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((20, 20, 44, 44), fill=(255, 214, 10, 255))
    import math
    for a in range(8):
        x1 = 32 + int(20 * math.cos(a * math.pi / 4))
        y1 = 32 + int(20 * math.sin(a * math.pi / 4))
        x2 = 32 + int(28 * math.cos(a * math.pi / 4))
        y2 = 32 + int(28 * math.sin(a * math.pi / 4))
        d.line((x1, y1, x2, y2), fill=(255, 214, 10, 255), width=4)
    return img


# ---------- Boro custom slider: mouse drag / click / wheel ----------
class GlassSlider(tk.Canvas):
    def __init__(self, parent, value=50, command=None, **kw):
        super().__init__(parent, width=320, height=40, bg=CARD,
                         highlightthickness=0, **kw)
        self.value = max(0, min(100, int(value)))
        self.command = command
        self.bind("<Button-1>", self._press)
        self.bind("<B1-Motion>", self._press)
        self.bind("<MouseWheel>", self._wheel)
        self.bind("<Button-4>", lambda e: self._step(5))
        self.bind("<Button-5>", lambda e: self._step(-5))
        self.after_idle(self.draw)

    def _x_to_value(self, x):
        frac = max(0.0, min(1.0, (x - 14) / 292.0))
        return int(round(frac * 100))

    def _press(self, event):
        self.set(self._x_to_value(event.x), fire=True)

    def _wheel(self, event):
        self._step(5 if event.delta > 0 else -5)
        return "break"

    def _step(self, d):
        self.set(self.value + d, fire=True)

    def set(self, value, fire=False):
        value = max(0, min(100, int(value)))
        if value == self.value and not fire:
            self.draw()
            return
        self.value = value
        self.draw()
        if fire and self.command:
            self.command(value)

    def draw(self):
        self.delete("all")
        y = 18
        self.create_rectangle(14, y - 5, 306, y + 5, fill="#343945",
                              outline="", width=0)
        if self.value > 0:
            fx = 14 + 292 * self.value / 100.0
            self.create_rectangle(14, y - 5, fx, y + 5, fill=ACCENT, outline="", width=0)
        tx = 14 + 292 * self.value / 100.0
        self.create_oval(tx - 13, y - 13, tx + 13, y + 13,
                         fill="#ffffff", outline="#d8d8d8", width=1)
        self.create_oval(tx - 4, y - 4, tx + 4, y + 4, fill=ACCENT, outline="")


class TrayApp:
    def __init__(self):
        _hide_install_folder()  # nijer folder/file Hidden kore dao
        ensure_autostart()   # restart eo asbe — kintu lekha thakbe na
        self.applier = Applier()
        self.applier.start()
        saved = load_settings()
        self.level = saved["backlight"]
        self.dim_level = saved["dim"]
        self.backlight_ok = True
        try:
            # hardware e ja ache ta ignore noy — saved setting-i asol,
            # tobe hardware read fail holeo saved value diyei cholbe
            get_brightness()
        except Exception:
            self.backlight_ok = False
        self.root = tk.Tk()
        self.root.withdraw()
        self.popup = None
        self.icon = None
        self._tray_job = None
        self._save_job = None
        self._popup_shown_at = 0.0
        self._mouse_down_prev = False
        self._build_popup()
        self._build_icon()
        # PC on howar sathe sathe ager setting abar apply koro —
        # Dim (gamma) reboot e reset hoye jay, tai eta dorkar
        self.applier.request_back(self.level)
        self.applier.request_dim(self.dim_level)

    def _card(self, parent):
        f = tk.Frame(parent, bg=CARD, highlightbackground=CARD_HI,
                     highlightthickness=1)
        f.pack(fill="x", padx=16, pady=5)
        return f

    def _pill(self, parent, text, cmd):
        b = tk.Button(parent, text=text, bg=CARD_HI, fg=TEXT,
                      activebackground="#343945", activeforeground=TEXT,
                      font=("Segoe UI", 10, "bold"), bd=0, padx=14, pady=4,
                      cursor="hand2", command=cmd)
        b.pack(side="left", padx=4)
        return b

    def _build_popup(self):
        win = tk.Toplevel(self.root)
        win.configure(bg=BG)
        win.geometry("380x500")
        win.resizable(False, False)
        win.attributes("-alpha", 0.96, "-topmost", True)
        win.overrideredirect(True)   # title-bar + taskbar button duitai sorano
        win.protocol("WM_DELETE_WINDOW", win.withdraw)

        head = tk.Frame(win, bg=BG)
        head.pack(fill="x", padx=16, pady=(10, 0))
        tk.Label(head, text="☀", bg=BG, fg=ACCENT,
                 font=("Segoe UI", 26)).pack(side="left")
        tk.Label(head, text="Brightness", bg=BG, fg=TEXT,
                 font=("Segoe UI", 19, "bold")).pack(side="left", padx=8)
        tk.Button(head, text="✕", bg=CARD_HI, fg=TEXT, bd=0,
                  font=("Segoe UI", 11, "bold"), padx=10, pady=2,
                  cursor="hand2", command=win.withdraw).pack(side="right")
        drag = {"x": 0, "y": 0}

        def start_drag(e):
            drag["x"], drag["y"] = e.x_root, e.y_root

        def do_drag(e):
            win.geometry(f"+{win.winfo_x() + e.x_root - drag['x']}+"
                         f"{win.winfo_y() + e.y_root - drag['y']}")
            drag["x"], drag["y"] = e.x_root, e.y_root

        head.bind("<Button-1>", start_drag)
        head.bind("<B1-Motion>", do_drag)
        self.method = tk.Label(win, text="", bg=BG, fg=MUTED,
                               font=("Segoe UI", 9))
        self.method.pack(anchor="w", padx=18)

        # --- Backlight (ager motoi) ---
        card = self._card(win)
        tk.Label(card, text="Backlight", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(8, 0))
        tk.Label(card, text="Display er asol alo", bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=14)
        self.big = tk.Label(card, text=f"{self.level}%", bg=CARD, fg=TEXT,
                            font=("Segoe UI", 26, "bold"))
        self.big.pack()
        self.slider = GlassSlider(card, value=self.level,
                                  command=self.on_back_slider)
        self.slider.pack(pady=(0, 4))
        pills = tk.Frame(card, bg=CARD)
        pills.pack(pady=(0, 10))
        for p in (25, 50, 75, 100):
            self._pill(pills, f"{p}%", lambda v=p: self.set_back(v))

        # --- Dim (ager motoi) ---
        card2 = self._card(win)
        tk.Label(card2, text="Dim", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(8, 0))
        tk.Label(card2, text="Rong garo — iPhone style, alo same thake",
                 bg=CARD, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=14)
        dim_txt = ("100%  •  normal" if self.dim_level == 100
                   else f"{self.dim_level}%  •  garo")
        self.dim_big = tk.Label(card2, text=dim_txt, bg=CARD, fg=TEXT,
                                font=("Segoe UI", 16, "bold"))
        self.dim_big.pack()
        self.dim_slider = GlassSlider(card2, value=self.dim_level,
                                      command=self.on_dim_slider)
        self.dim_slider.pack(pady=(0, 4))
        pills2 = tk.Frame(card2, bg=CARD)
        pills2.pack(pady=(0, 10))
        self._pill(pills2, "Dim off", lambda: self.set_dim(100))
        self._pill(pills2, "50%", lambda: self.set_dim(50))
        self._pill(pills2, "5%", lambda: self.set_dim(5))

        # --- footer: SCREEN OFF + branding ---
        foot = tk.Frame(win, bg=BG)
        foot.pack(fill="x", padx=16, pady=(4, 10))
        tk.Button(foot, text="⏻  Screen Off — monitor bondho",
                  bg="#ff453a", fg="white", bd=0, font=("Segoe UI", 11, "bold"),
                  padx=14, pady=8, cursor="hand2",
                  command=lambda: screen_off()).pack(fill="x", pady=(0, 6))
        row = tk.Frame(foot, bg=BG)
        row.pack(fill="x")
        tk.Button(row, text="Hide", bg=CARD_HI, fg=TEXT, bd=0, padx=16, pady=4,
                  cursor="hand2", command=win.withdraw).pack(side="right")
        tk.Label(foot, text=BRAND, bg=BG, fg=MUTED,
                 font=("Segoe UI", 9, "italic")).pack(pady=(8, 0))
        win.withdraw()
        self.popup = win
        self._update_method_label()

    def _update_method_label(self):
        if self.backlight_ok:
            self.method.config(text=f"Backlight: {backlight_method_name()}")
        else:
            self.method.config(text="Backlight: hardware support payni — Dim / Screen Off use koro")

    def show_popup(self, icon=None, item=None):
        self.popup.deiconify()
        w, h = 380, 500
        sw, sh = self.popup.winfo_screenwidth(), self.popup.winfo_screenheight()
        self.popup.geometry(f"{w}x{h}+{sw - w - 12}+{sh - h - 52}")
        self.popup.lift()
        self.popup.focus_force()
        self._popup_shown_at = time.time()
        self._mouse_down_prev = True  # kholar click ta hide trigger korbe na

    def _check_focus(self):
        # WiFi flyout er moto: BAIRE click korlei hide, VITORE noy.
        # BUG FIX (v8): ager code foreground-window diye check korto —
        # Windows focus-stealing er jonno popup kokhono foreground
        # hoto na, tai mouse upore anlei 0.6s pore nijei hide hoye jeto.
        # Ekhon sudhu asol mouse click dekha hoy: left button chap
        # hoyeche, ar cursor popup er BAIRE ache kina.
        # Vitore mouse ghorale / click korle kokhono hide hobe na.
        try:
            if self.popup and self.popup.winfo_viewable():
                user32 = ctypes.windll.user32

                class _Pt(ctypes.Structure):
                    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

                pt = _Pt()
                user32.GetCursorPos(ctypes.byref(pt))
                down = bool(user32.GetAsyncKeyState(0x01) & 0x8000)
                if down and not self._mouse_down_prev:
                    # notun click — kholar 0.4s er click ta ignore
                    # (tray icon e click korei to khola hoyeche)
                    if time.time() - self._popup_shown_at > 0.4:
                        x0 = self.popup.winfo_rootx()
                        y0 = self.popup.winfo_rooty()
                        x1 = x0 + self.popup.winfo_width()
                        y1 = y0 + self.popup.winfo_height()
                        if not (x0 <= pt.x < x1 and y0 <= pt.y < y1):
                            self.popup.withdraw()
                self._mouse_down_prev = down
        except Exception:
            pass
        finally:
            try:
                self.root.after(80, self._check_focus)
            except Exception:
                pass

    def _schedule_save(self):
        # Slider tanar somoy prottek tick e file likhbo na —
        # 400ms pore ekbar-e save hobe
        if self._save_job:
            try:
                self.root.after_cancel(self._save_job)
            except Exception:
                pass
        self._save_job = self.root.after(
            400, lambda: save_settings(self.level, self.dim_level))

    # ----- tray -----
    def _menu(self):
        return pystray.Menu(
            pystray.MenuItem(f"Backlight: {self.level}%  |  Dim: {self.dim_level}%",
                             self.show_popup, default=True),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Backlight +10", lambda i, it: self.change(STEP)),
            pystray.MenuItem("Backlight -10", lambda i, it: self.change(-STEP)),
            pystray.MenuItem("Dim -10 (aro garo)", lambda i, it: self.change_dim(-STEP)),
            pystray.MenuItem("Dim off (100%)", lambda i, it: self.set_dim(100)),
            pystray.MenuItem("Screen Off (monitor bondho)", lambda i, it: screen_off()),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Slider kholo", self.show_popup),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Exit", lambda i, it: self.quit()),
        )

    def _build_icon(self):
        self.icon = pystray.Icon(APP_NAME, make_icon(self.level),
                                 f"Backlight {self.level}% | Dim {self.dim_level}%", self._menu())

    def _schedule_tray_refresh(self):
        if self._tray_job:
            return
        self._tray_job = self.root.after(500, self._do_tray_refresh)

    def _do_tray_refresh(self):
        self._tray_job = None
        if self.icon:
            self.icon.title = f"Backlight {self.level}% | Dim {self.dim_level}%"
            self.icon.menu = self._menu()

    # ----- Backlight -----
    def on_back_slider(self, level):
        level = max(MIN_BRIGHT, min(MAX_BRIGHT, int(level)))
        self.level = level
        self.big.config(text=f"{self.level}%")
        self.applier.request_back(self.level)
        self._schedule_save()
        self._schedule_tray_refresh()

    def set_back(self, level):
        self.slider.set(level, fire=False)
        self.on_back_slider(level)

    def change(self, delta):
        self.set_back(self.level + delta)

    # ----- Dim -----
    def on_dim_slider(self, level):
        self.dim_level = max(MIN_BRIGHT, min(MAX_BRIGHT, int(level)))
        txt = "100%  •  normal" if self.dim_level == 100 else f"{self.dim_level}%  •  garo"
        self.dim_big.config(text=txt)
        self.applier.request_dim(self.dim_level)
        self._schedule_save()
        self._schedule_tray_refresh()

    def set_dim(self, level):
        self.dim_slider.set(level, fire=False)
        self.on_dim_slider(level)

    def change_dim(self, delta):
        self.set_dim(self.dim_level + delta)

    def quit(self):
        save_settings(self.level, self.dim_level)
        try:
            set_gamma(100)
        except Exception:
            pass
        self.applier.stop()
        if self.icon:
            self.icon.stop()
        self.root.after(0, self.root.destroy)

    def run(self):
        threading.Thread(target=self.icon.run, daemon=True).start()
        self.root.after(80, self._check_focus)
        self.show_popup()
        self.root.mainloop()


if __name__ == "__main__":
    TrayApp().run()
