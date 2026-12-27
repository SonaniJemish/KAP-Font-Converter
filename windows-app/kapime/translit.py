"""Roman (phonetic / Hinglish) -> Gujarati Unicode transliteration (port of translit.js)."""
import re

C = {'k':'ક','kh':'ખ','g':'ગ','gh':'ઘ','ch':'ચ','chh':'છ','j':'જ','jh':'ઝ','T':'ટ','Th':'ઠ','D':'ડ','Dh':'ઢ','N':'ણ',
     't':'ત','th':'થ','d':'દ','dh':'ધ','n':'ન','p':'પ','f':'ફ','ph':'ફ','b':'બ','bh':'ભ','m':'મ','y':'ય','r':'ર','l':'લ','L':'ળ',
     'v':'વ','w':'વ','s':'સ','sh':'શ','shh':'ષ','h':'હ','z':'ઝ','q':'ક','c':'ક','x':'ક્ષ','gn':'જ્ઞ','ksh':'ક્ષ','gy':'જ્ઞ','tr':'ત્ર','shr':'શ્ર'}
V = {'a':('અ',''),'aa':('આ','ા'),'A':('આ','ા'),'i':('ઇ','િ'),'ee':('ઈ','ી'),'ii':('ઈ','ી'),'I':('ઈ','ી'),'u':('ઉ','ુ'),
     'oo':('ઊ','ૂ'),'uu':('ઊ','ૂ'),'U':('ઊ','ૂ'),'e':('એ','ે'),'ai':('ઐ','ૈ'),'o':('ઓ','ો'),'au':('ઔ','ૌ'),'ou':('ઔ','ૌ'),
     'ri':('ઋ','ૃ'),'ae':('ઍ','ૅ'),'ao':('ઑ','ૉ')}
DIG = {str(i): "૦૧૨૩૪૫૬૭૮૯"[i] for i in range(10)}
VIR = "\u0ACD"
cKeys = sorted(C, key=lambda k: -len(k))
vKeys = sorted(V, key=lambda k: -len(k))
_cons_next = re.compile(r"[bcdfghjklpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ]")


def _matchC(s, i):
    for k in cKeys:
        if s.startswith(k, i):
            return k
    return None


def _matchV(s, i):
    for k in vKeys:
        if s.startswith(k, i):
            return k
    return None


def word(s):
    out, i, prev_cons = "", 0, False
    while i < len(s):
        ch = s[i]
        if ch in DIG:
            out += DIG[ch]; i += 1; prev_cons = False; continue
        if ch == "M":
            out += "\u0A82"; i += 1; prev_cons = False; continue
        if ch == "H":
            out += "\u0A83"; i += 1; prev_cons = False; continue
        ck = _matchC(s, i)
        if (ck in ("n", "m") and prev_cons is False and out and i + 1 < len(s) and _cons_next.match(s[i + 1])
                and not re.match(r"(n|m)(y|h)", s[i:]) and "\u0A80" <= out[-1] <= "\u0AFF" and out[-1] != VIR):
            out += "\u0A82"; i += 1; prev_cons = False; continue
        if ck:
            if prev_cons:
                last = out[-1]
                if last == "ર" and re.match(r"(n|v|w|l|r|h)", s[i:]):
                    pass
                else:
                    out += VIR
            out += C[ck]; i += len(ck); prev_cons = True; continue
        vk = _matchV(s, i)
        if vk:
            out += V[vk][1] if prev_cons else V[vk][0]
            i += len(vk); prev_cons = False; continue
        out += ch; i += 1; prev_cons = False
    return out


CG = r"(?:chh|shh|kh|gh|ch|jh|th|dh|ph|bh|sh|Th|Dh|[bcdfgjklmnpqrstvwxyzDLNT])"
_penult = re.compile(r"([^aeiouAEIOU])a(" + CG + r")(aa|ee|[iu])$")


def normalize(w, final=True, penult=True):
    x = w
    if final:
        if re.search(r"[^aeiouAEIOU]a$", x):
            x += "a"
        elif re.search(r"[^aeiouAEIOU]i$", x):
            x = x[:-1] + "ee"
    if penult:
        x = _penult.sub(lambda m: m.group(1) + "aa" + m.group(2) + m.group(3), x, count=1)
    return x


def suggest(w):
    out = []
    def add(t):
        if t and t not in out:
            out.append(t)
    add(word(normalize(w)))
    add(word(normalize(w, penult=False)))
    add(word(normalize(w, penult=False, final=False)))
    idx = [i for i in range(len(w) - 1) if w[i] == "a" and (i == 0 or w[i - 1] != "a") and w[i + 1] != "a"]
    for i in idx[:3]:
        add(word(normalize(w[:i] + "aa" + w[i + 1:], penult=False)))
    add(word(w))
    if re.search(r"ch(?!h)", w):
        add(word(normalize(re.sub(r"ch(?!h)", "chh", w))))
    if re.search(r"sh(?!h)", w):
        add(word(normalize(re.sub(r"sh(?!h)", "shh", w))))
    return out[:6]
