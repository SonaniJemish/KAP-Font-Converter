"""Glue between the global keyboard hook and the Session state machine.

Kept free of Tk so it can be unit-tested with a fake keyboard backend.
"""
import json
import queue
import threading
import time
import urllib.parse
import urllib.request

from .ime import Session

MOD_NAMES = {"ctrl", "left ctrl", "right ctrl", "alt", "left alt", "right alt", "alt gr",
             "windows", "left windows", "right windows"}
SHIFT_NAMES = {"shift", "left shift", "right shift"}
# keys that our own injected Ctrl+V / Enter / Tab produce – they must pass through while injecting
SELF_KEYS = MOD_NAMES | {"v", "enter", "tab"}


class Controller:
    def __init__(self, kb, clip, font="kap127", use_google=True, caps_state=lambda: False, on_change=lambda: None):
        self.kb = kb                      # object with .send(keyname)
        self.clip = clip                  # object with .paste() / .copy(text)
        self.session = Session(font=font)
        self.use_google = use_google
        self.caps_state = caps_state
        self.on_change = on_change
        self.lock = threading.RLock()
        self.injecting = threading.Event()
        self.pending = []                 # (name, shift, caps) typed while we were pasting
        self.swallowed = set()            # scan codes whose key-down we blocked (their key-up is blocked too)
        self.mods = set()
        self.shift = False
        self.wq = queue.Queue()
        self.gq = queue.Queue()
        threading.Thread(target=self._worker, daemon=True).start()
        threading.Thread(target=self._google_worker, daemon=True).start()

    # ---- keyboard hook entry: return True to let the event through, False to block ----
    def on_event(self, event_type, name, scan_code):
        name = (name or "").lower()
        if event_type == "up":
            self._track(name, False)
            if scan_code in self.swallowed:
                self.swallowed.discard(scan_code)
                return False
            return True
        self._track(name, True)
        if self.injecting.is_set():
            if name in SELF_KEYS or name in SHIFT_NAMES:
                return True
            if len(name) == 1 or name in ("space", "backspace", "esc", "up", "down"):
                self.pending.append((name, self.shift, self.caps_state()))
                self.swallowed.add(scan_code)
                return False
            return True
        with self.lock:
            block, effects = self.session.feed(name, shift=self.shift, caps=self.caps_state(),
                                               mods=bool(self.mods))
        if effects:
            self.wq.put(effects)
        if block:
            self.swallowed.add(scan_code)
        self._changed(block)
        return not block

    def _track(self, name, down):
        if name in MOD_NAMES:
            (self.mods.add if down else self.mods.discard)(name)
        elif name in SHIFT_NAMES:
            self.shift = down

    def _changed(self, block):
        if block or self.session.buf == "":
            self.on_change()
        if self.use_google and self.session.buf:
            self.gq.put((self.session.buf, self.session.version))

    # ---- output side (own thread: never block the hook callback) ----
    def _worker(self):
        while True:
            effects = self.wq.get()
            self.injecting.set()
            try:
                self._run(effects)
                while self.pending:                       # replay keys typed during the paste
                    name, shift, caps = self.pending.pop(0)
                    with self.lock:
                        _, eff = self.session.feed(name, shift=shift, caps=caps, mods=False)
                    if eff:
                        self._run(eff)
                    self.on_change()
            except Exception as e:                       # never kill the worker
                print("output error:", e)
            finally:
                time.sleep(0.03)
                self.injecting.clear()

    def _run(self, effects):
        for kind, val in effects:
            if kind == "paste":
                self._paste(val)
            elif kind == "send":
                self.kb.send(val)
                time.sleep(0.03)
        self.on_change()

    def _paste(self, text):
        try:
            old = self.clip.paste()
        except Exception:
            old = None
        self.clip.copy(text)
        time.sleep(0.03)
        self.kb.send("ctrl+v")
        time.sleep(0.15)
        if old is not None:
            try:
                self.clip.copy(old)
            except Exception:
                pass

    # ---- dictionary suggestions (Google Input Tools) ----
    def _google_worker(self):
        while True:
            buf, ver = self.gq.get()
            time.sleep(0.12)                              # debounce while the user keeps typing
            while not self.gq.empty():
                buf, ver = self.gq.get()
            if not self.use_google or buf != self.session.buf:
                continue
            try:
                url = ("https://inputtools.google.com/request?text=" + urllib.parse.quote(buf) +
                       "&itc=gu-t-i0-und&num=5&cp=0&cs=1&ie=utf-8&oe=utf-8&app=kapime")
                with urllib.request.urlopen(url, timeout=2.5) as r:
                    j = json.loads(r.read().decode("utf-8"))
                if j[0] == "SUCCESS":
                    items = (j[1][0][1] or [])[:5]
                    with self.lock:
                        if self.session.set_google(buf, ver, items):
                            self.on_change()
            except Exception:
                pass                                        # offline: local suggestions stay

    def toggle(self):
        with self.lock:
            on = self.session.toggle()
        self.on_change()
        return on
