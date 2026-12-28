"""Platform independent typing state machine (Roman -> Gujarati -> KAP).

feed(key) is called for every physical key press. It returns (block, effects):
  block   - True if the original key press must be swallowed
  effects - list of ("paste", kap_text) / ("send", key_name) actions for the output side
"""
from . import engine, translit

US_SHIFT = {"1": "!", "2": "@", "3": "#", "4": "$", "5": "%", "6": "^", "7": "&", "8": "*", "9": "(", "0": ")",
            "`": "~", "-": "_", "=": "+", "[": "{", "]": "}", "\\": "|", ";": ":", "'": '"', ",": "<", ".": ">", "/": "?"}
PUNCT_KEYS = set(US_SHIFT) - set("0123456789")
NAV_KEYS = {"left", "right", "home", "end", "page up", "page down", "delete", "insert"}


class Session:
    def __init__(self, font="kap127", convert=None):
        self.font = font
        self._convert = convert or engine.convert
        self.enabled = True
        self.buf = ""
        self.cands = []
        self.sel = 0
        self.last = " "           # last typed character (context for opening / closing quotes)
        self.version = 0          # bumps whenever buf changes (used to drop stale Google answers)

    # ---- helpers -------------------------------------------------------
    def kap(self, text):
        try:
            return self._convert(text, self.font, self.last)
        except TypeError:                       # custom converters without the context argument
            return self._convert(text, self.font)

    def _reset(self):
        self.buf, self.cands, self.sel = "", [], 0
        self.version += 1

    def _selected(self):
        return self.cands[self.sel] if self.cands else self.buf

    def _flush_text(self):
        """Gujarati unicode of the currently selected candidate; clears buffer."""
        t = self._selected()
        self._reset()
        return t

    def set_google(self, buf, version, items):
        """Merge dictionary suggestions (called from a worker thread)."""
        if version != self.version or buf != self.buf:
            return False
        local = [c for c in self.cands if c not in items]
        self.cands = (list(items) + local)[:7]
        self.sel = 0
        return True

    def toggle(self):
        self.enabled = not self.enabled
        self._reset()
        return self.enabled

    # ---- main entry ----------------------------------------------------
    def feed(self, name, shift=False, caps=False, mods=False):
        res = self._feed(name, shift, caps, mods)
        if mods:
            self.last = " "
        elif len(name) == 1 and name.isalnum() and name.isascii() and not (shift and name.isdigit()):
            self.last = "a"
        elif name in PUNCT_KEYS or (len(name) == 1 and name.isdigit() and shift):
            self.last = US_SHIFT[name] if shift else name
        elif name in ("shift", "left shift", "right shift", "caps lock", "ctrl", "left ctrl", "right ctrl",
                      "alt", "left alt", "right alt", "alt gr", "left windows", "right windows", "windows"):
            pass
        else:
            self.last = " "                      # space / enter / navigation: next quote opens
        return res

    def _feed(self, name, shift=False, caps=False, mods=False):
        """name: normalised key name (letters lowercase, 'space', 'enter', ...)."""
        if not self.enabled:
            return False, []
        if mods:                                   # Ctrl / Alt / Win combos are never ours
            self._reset()
            return False, []

        if len(name) == 1 and name.isalpha() and name.isascii():
            ch = name.upper() if (shift != caps) else name.lower()
            self.buf += ch
            self.cands = translit.suggest(self.buf)
            self.sel = 0
            self.version += 1
            return True, []

        if len(name) == 1 and name.isdigit():
            if shift:
                return self._symbol(US_SHIFT[name])
            text = self._flush_text() if self.buf else ""
            return True, [("paste", self.kap(text + name))]

        if name in PUNCT_KEYS:
            return self._symbol(US_SHIFT[name] if shift else name)

        if name == "space":
            if self.buf:
                return True, [("paste", self.kap(self._flush_text()) + " ")]
            return False, []
        if name in ("enter", "tab"):
            if self.buf:
                return True, [("paste", self.kap(self._flush_text())), ("send", name)]
            return False, []
        if name == "backspace":
            if self.buf:
                self.buf = self.buf[:-1]
                self.cands = translit.suggest(self.buf) if self.buf else []
                self.sel = 0
                self.version += 1
                return True, []
            return False, []
        if name == "esc":
            if self.buf:
                self._reset()
                return True, []
            return False, []
        if name in ("up", "down") and self.buf and self.cands:
            self.sel = (self.sel + (1 if name == "down" else -1)) % len(self.cands)
            return True, []
        if name in ("shift", "left shift", "right shift", "caps lock", "ctrl", "left ctrl", "right ctrl",
                    "alt", "left alt", "right alt", "alt gr", "left windows", "right windows", "windows"):
            return False, []
        # navigation / anything else: abandon the composing word and let the key through
        self._reset()
        return False, []

    def _symbol(self, ch):
        """Punctuation: always written through the KAP table (the raw key would show a wrong glyph)."""
        text = self._flush_text() if self.buf else ""
        out = self.kap(text + ch)
        # characters KAP has no glyph for are passed straight through by the engine
        return True, [("paste", out)]
