"""Unicode Gujarati -> KAP legacy encoding (port of the web converter engine)."""
import json, os, re, unicodedata

_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
D = json.load(open(os.path.join(_DIR, "kapdata.json"), encoding="utf-8"))
M = D["MARKS"]
_geoms = {}


def load_geom(font):
    font = font.lower()
    if font not in _geoms:
        _geoms[font] = json.load(open(os.path.join(_DIR, "geom%s.json" % font[3:]), encoding="utf-8"))
    return _geoms[font]


def available_fonts():
    return sorted("kap" + f[4:7] for f in os.listdir(_DIR) if f.startswith("geom"))


STEMS = {0x46, 0x4C, 0x4D}
VIRAMA, ZWNJ = "\u0ACD", "\u200C"
_cons_re = re.compile("[\u0A95-\u0AB9]")
_sign_re = re.compile("[\u0A81-\u0A83\u0ABC\u0ABE-\u0AC5\u0AC7-\u0AC9\u0ACB\u0ACC]")
DIGITS = "૦૧૨૩૪૫૬૭૮૯"


def is_cons(ch):
    return bool(ch) and bool(_cons_re.fullmatch(ch))


def K(c):
    return chr(c)


class _Conv:
    def __init__(self, geom):
        self.G = geom

    def adv(self, c):
        g = self.G.get(str(c))
        return g["adv"] if g else 500

    def glyph_width(self, lst):
        return sum(self.adv(c) for c in lst)

    def last_base(self, lst):
        for c in reversed(lst):
            if self.adv(c) > 0:
                return c
        return lst[-1]

    # anchors
    @staticmethod
    def top_center(g):
        return (g["top"][0] + g["top"][1]) / 2 if g.get("top") else g["adv"] * 0.5

    @staticmethod
    def top_right(g):
        return g["top"][1] if g.get("top") else g["adv"] * 0.9

    @staticmethod
    def bot_right(g):
        return (g["bot"][0] + 3 * g["bot"][1]) / 4 if g.get("bot") else g["adv"] * 0.7

    def pick_mark(self, variants, base, anchor):
        gb = self.G.get(str(base), {"adv": 500})
        W = gb["adv"]
        target = anchor(gb)
        best, bd = None, 1e9
        for v in variants:
            cx = W + (v["lo"] + v["hi"]) / 2
            d = abs(cx - target)
            if d < bd:
                bd, best = d, v
        return best["code"]

    def convert(self, text, prev=""):
        chars = list(unicodedata.normalize("NFC", text).replace("\u200D", ""))
        out = []
        i = 0
        while i < len(chars):
            ch = chars[i]
            if is_cons(ch):
                s, i = self.syllable(chars, i); out.append(s); continue
            if ch in D["VOWEL"]:
                s, i = self.vowel_syl(chars, i); out.append(s); continue
            if "0" <= ch <= "9":
                out.append(K(D["DIGIT"][DIGITS[int(ch)]])); i += 1; continue
            if ch in D["DIGIT"]:
                out.append(K(D["DIGIT"][ch])); i += 1; continue
            if ch in ('"', "'"):
                pv = chars[i - 1] if i > 0 else prev
                op = pv == "" or pv.isspace() or pv in "([{<\u2018\u201C\u2013\u2014-/"
                g = 0xEF if op else 0xF0
                out.append("".join(K(g) for _ in range(2 if ch == '"' else 1))); i += 1; continue
            if ch in D["PUNCT"]:
                out.append("".join(K(c) for c in D["PUNCT"][ch])); i += 1; continue
            if ch == ZWNJ:
                i += 1; continue
            out.append(ch); i += 1
        return "".join(out)

    def vowel_syl(self, chars, i):
        ch = chars[i]; i += 1
        g = list(D["VOWEL"][ch])
        return self.finish(chars, i, g, False, [])

    def syllable(self, chars, i):
        cons = []
        trailing = False
        n = len(chars)
        while True:
            cons.append(chars[i]); i += 1
            if i < n and chars[i] == VIRAMA and i + 1 < n and is_cons(chars[i + 1]):
                i += 1; continue
            break
        if i < n and chars[i] == VIRAMA:
            trailing = True; i += 1
            if i < n and chars[i] == ZWNJ:
                i += 1
        reph = False
        lst = list(cons)
        if len(lst) > 1 and lst[0] == "ર":
            reph = True; lst = lst[1:]
        g = self.build_cluster(lst)
        if trailing:
            g.append(M["VIRAMA_BELOW"])
        return self.finish(chars, i, g, reph, lst)

    def build_cluster(self, lst):
        g = []
        n = len(lst)
        i = 0
        LIG = D.get("LIG", {})
        while i < n:
            done = False
            for ln in range(min(4, n - i), 1, -1):
                if done:
                    break
                L = LIG.get("".join(lst[i:i + ln]))
                if not L:
                    continue
                last = (i + ln == n)
                if last and L.get("full"):
                    g.append(L["full"]); i += ln; done = True
                elif (not last) and L.get("half"):
                    g.append(L["half"]); i += ln; done = True
            if done:
                continue
            c = lst[i]
            if c not in D["FULL"]:
                g.append(ord(c) + 0x100000); i += 1; continue
            if i == n - 1:
                g.append(D["FULL"][c]); i += 1; continue
            nx = lst[i + 1]
            if nx == "ર":
                g.append(D["FULL"][c])
                g.append(self.pick_mark(M["RAKAR"], D["FULL"][c], self.bot_right))
                i += 2; continue
            if c in D["HALF"]:
                g.append(D["HALF"][c]); i += 1; continue
            g.append(D["FULL"][c]); g.append(M["VIRAMA_BELOW"]); i += 1
        return g

    def pick_i(self, w, anu):
        V = M["I_ANU"] if anu else M["I"]
        best = V[0]
        for v in V:
            if v["reach"] <= w + 60:
                best = v
        return best["code"]

    def finish(self, chars, i, g, reph, lst):
        pre = []
        signs = []
        n = len(chars)
        while i < n and _sign_re.fullmatch(chars[i]):
            signs.append(chars[i]); i += 1
        has = lambda s: s in signs
        anu, cb, vis = has("\u0A82"), has("\u0A81"), has("\u0A83")
        base = lambda: self.last_base(g)
        width_before = self.glyph_width(g)

        if len(lst) == 1 and len(g) == 1:
            key = lst[0] + ("\u0AC1" if has("\u0AC1") else "\u0AC2" if has("\u0AC2") else "")
            if key in D["CV"]:
                g[0] = D["CV"][key]
                signs.remove(key[-1]) if len(key) > 1 else None

        if len(lst) == 1 and lst[0] == "\u0A9C" and len(g) == 1 and g[0] == 0x48:
            if "\u0ABE" in signs:
                g[0] = 0x2022; signs.remove("\u0ABE")
            elif "\u0AC0" in signs:
                g[0] = 0x5F; signs.remove("\u0AC0")

        for s in list(signs):
            if s == "\u0ABF":
                pre = [self.pick_i(width_before, anu)]
            elif s == "\u0ABE":
                g.append(0x46)
            elif s == "\u0AC0":
                g.append(0x4C)
            elif s == "\u0AC1":
                g.append(self.pick_mark(M["U"], base(), self.bot_right))
            elif s == "\u0AC2":
                g.append(self.pick_mark(M["UU"], base(), self.bot_right))
            elif s == "\u0AC3":
                g.append(self.pick_mark(M["R"], base(), self.bot_right))
            elif s == "\u0AC4":
                g.append(M["RR"][0]["code"])
            elif s == "\u0AC5":
                g.append(self.pick_mark(M["CANDRA"], base(), self.top_center))
            elif s == "\u0AC7":
                if not reph:
                    g.append(self.pick_mark(M["E"], base(), self.top_center))
            elif s == "\u0AC8":
                if not reph:
                    g.append(self.pick_mark(M["AI"], base(), self.top_center))
            elif s == "\u0AC9":
                g.append(0x46)
                g.append(self.pick_mark(M["CANDRA"], g[-2] if len(g) > 1 else base(), self.top_center))
            elif s == "\u0ACB":
                g.append(0x4D)
            elif s == "\u0ACC":
                b = base(); g.append(0x46); g.append(self.pick_mark(M["AI"], b, self.top_center))

        anu_done = False
        if reph:
            with_e, with_ai = has("\u0AC7"), has("\u0AC8")
            if with_e:
                g.append(M["REPH_E_ANU"] if anu else M["REPH_E"]); anu_done = anu
            elif with_ai:
                g.append(M["REPH_AI_ANU"] if anu else M["REPH_AI"]); anu_done = anu
            elif has("\u0AC0") and not anu:
                g.append(M["REPH_II"])
            else:
                g.append(M["REPH_ANU"] if anu else M["REPH"]); anu_done = anu
        if anu and not anu_done:
            b = self.last_base(g)
            if b in STEMS:
                g.append(M["ANU_STEM"])
            else:
                g.append(self.pick_mark(M["ANU"], b, self.top_right))
        if cb:
            g.append(M["CHANDRA_BINDU"])
        if vis:
            g.append(M["VISARGA"])
        s = "".join(chr(c - 0x100000) if c >= 0x100000 else K(c) for c in pre + g)
        return s, i


def convert(text, font="kap127", prev=""):
    return _Conv(load_geom(font)).convert(text, prev)
