"""KAP live typing for Windows: type Roman (kem cho) or Gujarati-phonetic anywhere (CorelDRAW...) and
get KAP-encoded text typed into the focused program.

Run:  python app.py            (pip install -r requirements.txt first)
Toggle on/off: Ctrl+Alt+K (changeable in the window)  |   Pick any KAP font inside CorelDRAW (all KAP fonts share one encoding).
"""
import argparse
import ctypes
import json
import os
import sys
import threading
from ctypes import wintypes

from kapime import engine


def selftest():
    for w in ["ગુજરાતી", "કેમ છો", "૨૦૨૬", "શક્તિ", "જી"]:
        print(w, "->", repr(engine.convert(w)))
    from kapime import translit
    print("kem cho ->", translit.suggest("kem"), translit.suggest("cho"))


CONFIG = os.path.join(os.path.expanduser("~"), ".kapime.json")
DEFAULT_HOTKEY = "ctrl+alt+k"


def load_hotkey():
    try:
        with open(CONFIG, encoding="utf-8") as f:
            return json.load(f).get("hotkey") or DEFAULT_HOTKEY
    except Exception:
        return DEFAULT_HOTKEY


def save_hotkey(hk):
    try:
        with open(CONFIG, "w", encoding="utf-8") as f:
            json.dump({"hotkey": hk}, f)
    except Exception:
        pass


def valid_hotkey(hk):
    """Needs at least one modifier + one normal key (a bare letter would block typing)."""
    parts = [p.strip() for p in hk.lower().split("+") if p.strip()]
    mods = {"ctrl", "alt", "shift", "windows", "win"}
    return len(parts) >= 2 and any(p in mods for p in parts[:-1]) and parts[-1] not in mods


# ---------------------------------------------------------------- Windows helpers
user32 = ctypes.windll.user32 if sys.platform == "win32" else None


def caret_or_mouse_pos():
    """Screen position for the suggestion popup: system caret if the app has one, else the mouse."""
    class GTI(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("flags", wintypes.DWORD), ("hwndActive", wintypes.HWND),
                    ("hwndFocus", wintypes.HWND), ("hwndCapture", wintypes.HWND), ("hwndMenuOwner", wintypes.HWND),
                    ("hwndMoveSize", wintypes.HWND), ("hwndCaret", wintypes.HWND), ("rcCaret", wintypes.RECT)]
    try:
        info = GTI(); info.cbSize = ctypes.sizeof(GTI)
        if user32.GetGUIThreadInfo(0, ctypes.byref(info)) and info.hwndCaret:
            pt = wintypes.POINT(info.rcCaret.left, info.rcCaret.bottom)
            user32.ClientToScreen(info.hwndCaret, ctypes.byref(pt))
            if pt.x or pt.y:
                return pt.x, pt.y + 4
    except Exception:
        pass
    pt = wintypes.POINT(); user32.GetCursorPos(ctypes.byref(pt))
    return pt.x + 16, pt.y + 22


def make_noactivate(win):
    """Popup must never steal keyboard focus from CorelDRAW."""
    try:
        win.update_idletasks()
        hwnd = user32.GetParent(win.winfo_id()) or win.winfo_id()
        GWL_EXSTYLE, WS_EX_NOACTIVATE, WS_EX_TOOLWINDOW, WS_EX_TOPMOST = -20, 0x08000000, 0x80, 0x8
        style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW | WS_EX_TOPMOST)
    except Exception:
        pass


def caps_on():
    return bool(user32.GetKeyState(0x14) & 1)


# ---------------------------------------------------------------- UI
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-google", action="store_true")
    ap.add_argument("--hotkey", default=None, help="on/off shortcut, e.g. ctrl+alt+space")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest(); return
    if sys.platform != "win32":
        sys.exit("This live-typing app is for Windows. Use --selftest to check the converter.")

    import tkinter as tk
    from tkinter import ttk
    import keyboard
    import pyperclip
    from kapime.controller import Controller

    root = tk.Tk()
    root.title("KAP Typing")
    root.attributes("-topmost", True)
    root.geometry("320x190+40+40")
    root.resizable(False, False)

    ctl = Controller(keyboard, pyperclip, use_google=not args.no_google, caps_state=caps_on,
                     on_change=lambda: None)
    status = tk.StringVar()
    on_var = tk.BooleanVar(value=True)
    ggl_var = tk.BooleanVar(value=not args.no_google)

    def refresh_status():
        status.set(("ON  - type Roman letters (%s = off)" % hk_var.get() if ctl.session.enabled else "OFF (%s = on)" % hk_var.get()))
        on_var.set(ctl.session.enabled)
    hk_var = tk.StringVar(value=(args.hotkey or load_hotkey()).lower())
    refresh_status()

    ttk.Label(root, textvariable=status, wraplength=280).pack(pady=(10, 4))
    ttk.Checkbutton(root, text="KAP typing on", variable=on_var,
                    command=lambda: (ctl.toggle() if on_var.get() != ctl.session.enabled else None, refresh_status())).pack()
    ttk.Checkbutton(root, text="Google suggestions", variable=ggl_var,
                    command=lambda: setattr(ctl, "use_google", ggl_var.get())).pack()
    hk_row = ttk.Frame(root); hk_row.pack(pady=4)
    ttk.Label(hk_row, text="On/Off key:").pack(side="left")
    hk_entry = ttk.Entry(hk_row, textvariable=hk_var, width=16)
    hk_entry.pack(side="left", padx=4)
    hk_msg = tk.StringVar()
    handle = {"h": None}

    def apply_hotkey(*_):
        hk = hk_var.get().strip().lower()
        if not valid_hotkey(hk):
            hk_msg.set("Modifier + key chahiye, jaise ctrl+alt+k"); return
        try:
            new = keyboard.add_hotkey(hk, lambda: ctl.toggle())
        except Exception as e:
            hk_msg.set("Ye key nahi chali: %s" % e); return
        if handle["h"] is not None:
            try:
                keyboard.remove_hotkey(handle["h"])
            except Exception:
                pass
        handle["h"] = new
        hk_var.set(hk); save_hotkey(hk); hk_msg.set("Saved: " + hk); refresh_status()

    def record_hotkey():
        hk_msg.set("Ab nayi shortcut dabao..."); was = ctl.session.enabled
        ctl.session.enabled = False                 # let keys pass while recording
        def work():
            try:
                combo = keyboard.read_hotkey(suppress=False)
                root.after(0, lambda: (hk_var.set(combo), apply_hotkey()))
            finally:
                ctl.session.enabled = was
        threading.Thread(target=work, daemon=True).start()

    ttk.Button(hk_row, text="Set", width=4, command=apply_hotkey).pack(side="left")
    ttk.Button(hk_row, text="Record", width=7, command=record_hotkey).pack(side="left", padx=2)
    ttk.Label(root, textvariable=hk_msg, foreground="#a33", wraplength=300).pack()
    ttk.Label(root, text="CorelDRAW me koi bhi KAP font chuno (sab me encoding same)", foreground="#555").pack()

    # ---- suggestion popup (never takes focus)
    pop = tk.Toplevel(root)
    pop.overrideredirect(True)
    pop.attributes("-topmost", True)
    pop.withdraw()
    lbl_buf = tk.Label(pop, text="", font=("Segoe UI", 9), fg="#666", bg="#fff", anchor="w")
    lbl_buf.pack(fill="x")
    rows = [tk.Label(pop, text="", font=("Nirmala UI", 15), bg="#fff", anchor="w", padx=10) for _ in range(7)]
    for r in rows:
        r.pack(fill="x")
    pop.configure(bg="#999", padx=1, pady=1)
    made = {"noact": False, "shown": False}

    def refresh_popup():
        s = ctl.session
        if not s.enabled or not s.buf:
            if made["shown"]:
                pop.withdraw(); made["shown"] = False
            return
        lbl_buf.config(text=" " + s.buf)
        for i, r in enumerate(rows):
            if i < len(s.cands):
                r.config(text="%s" % s.cands[i], bg="#cfe0f7" if i == s.sel else "#fff"); r.pack(fill="x")
            else:
                r.pack_forget()
        if not made["shown"]:
            x, y = caret_or_mouse_pos()
            pop.geometry("+%d+%d" % (x, y))
            pop.deiconify(); made["shown"] = True
            if not made["noact"]:
                make_noactivate(pop); made["noact"] = True

    def tick():
        refresh_popup()
        refresh_status()
        root.after(40, tick)

    apply_hotkey()
    keyboard.hook(lambda e: ctl.on_event(e.event_type, e.name, e.scan_code), suppress=True)
    root.protocol("WM_DELETE_WINDOW", lambda: (keyboard.unhook_all(), root.destroy()))
    tick()
    root.mainloop()


if __name__ == "__main__":
    main()
