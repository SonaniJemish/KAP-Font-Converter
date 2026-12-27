"""KAP live typing for Windows: type Roman (kem cho) or Gujarati-phonetic anywhere (CorelDRAW...) and
get KAP-encoded text typed into the focused program.

Run:  python app.py            (pip install -r requirements.txt first)
Toggle on/off: Ctrl+Alt+K   |   Choose the same KAP font inside CorelDRAW that is selected here.
"""
import argparse
import ctypes
import sys
from ctypes import wintypes

from kapime import engine


def selftest():
    for w in ["ગુજરાતી", "કેમ છો", "૨૦૨૬", "શક્તિ", "જી"]:
        print(w, "->", repr(engine.convert(w)))
    from kapime import translit
    print("kem cho ->", translit.suggest("kem"), translit.suggest("cho"))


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
    ap.add_argument("--font", default="kap127")
    ap.add_argument("--no-google", action="store_true")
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
    root.geometry("300x150+40+40")
    root.resizable(False, False)

    ctl = Controller(keyboard, pyperclip, font=args.font, use_google=not args.no_google, caps_state=caps_on,
                     on_change=lambda: None)
    status = tk.StringVar()
    on_var = tk.BooleanVar(value=True)
    ggl_var = tk.BooleanVar(value=not args.no_google)
    font_var = tk.StringVar(value=args.font)

    def refresh_status():
        status.set(("ON  - type Roman letters (Ctrl+Alt+K = off)" if ctl.session.enabled else "OFF (Ctrl+Alt+K = on)"))
        on_var.set(ctl.session.enabled)
    refresh_status()

    ttk.Label(root, textvariable=status, wraplength=280).pack(pady=(10, 4))
    ttk.Checkbutton(root, text="KAP typing on", variable=on_var,
                    command=lambda: (ctl.toggle() if on_var.get() != ctl.session.enabled else None, refresh_status())).pack()
    ttk.Checkbutton(root, text="Google suggestions", variable=ggl_var,
                    command=lambda: setattr(ctl, "use_google", ggl_var.get())).pack()
    row = ttk.Frame(root); row.pack(pady=4)
    ttk.Label(row, text="KAP font:").pack(side="left")
    cb = ttk.Combobox(row, textvariable=font_var, values=[f.upper() for f in engine.available_fonts()], width=9, state="readonly")
    cb.pack(side="left", padx=4)
    cb.bind("<<ComboboxSelected>>", lambda e: setattr(ctl.session, "font", font_var.get().lower()))
    ttk.Label(root, text="CorelDRAW me wahi KAP font select karo", foreground="#555").pack()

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

    keyboard.add_hotkey("ctrl+alt+k", lambda: ctl.toggle())
    keyboard.hook(lambda e: ctl.on_event(e.event_type, e.name, e.scan_code), suppress=True)
    root.protocol("WM_DELETE_WINDOW", lambda: (keyboard.unhook_all(), root.destroy()))
    tick()
    root.mainloop()


if __name__ == "__main__":
    main()
