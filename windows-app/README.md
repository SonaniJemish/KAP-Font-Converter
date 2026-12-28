# KAP Live Typing (Windows)

(English guide: see HOW_TO_USE.md)

CorelDRAW (ya kisi bhi program) me seedha type karo: Roman letters me `kem cho` likho, popup me Gujarati suggestion aata hai,
Space dabane par **KAP encoding wala text** us program me type ho jata hai. Program me koi KAP font select hona chahiye.

## Setup (ek baar)
1. Python 3.10+ install karo (python.org, "Add to PATH" tick karke).
2. Is folder me terminal kholo: `pip install -r requirements.txt`
3. Apne KAP fonts Windows me install karo (right-click → Install).
4. `run.bat` double-click karo (ya `python app.py`). Check ke liye: `python app.py --selftest`.

## Use
- Chhota "KAP Typing" window dikhega. **Ctrl+Alt+K** se on/off.
- CorelDRAW me Text tool se click karo aur apna koi bhi KAP font chuno (sab KAP fonts me encoding same hai, app me font chunna nahi padta).
- Letters type karo → popup. **Space/Enter/Tab** = pehla suggestion lag jata hai. **Up/Down** = doosra suggestion. **Esc** = cancel. **Backspace** = edit.
- Digits (0-9) aur punctuation (. , ? ! ( ) -) apne aap KAP glyphs me type hote hain. English letters type karne ho to Ctrl+Alt+K se off kar do.
- Capital letters ke liye Shift: `T` = ટ, `D` = ડ, `N` = ણ, `L` = ળ, `Th`, `Dh`; `M` = anusvara (ં), `H` = visarga.
  Long vowels explicitly: `aa`, `ee`, `oo`. `chh` = છ, `shh` = ષ, `gn` = જ્ઞ, `ksh` = ક્ષ.

## Dhyan rahe
- Ye app Windows par hi chalta hai (`keyboard` library). Agar CorelDRAW "Run as administrator" me chal raha ho to ye app bhi administrator se chalao.
- English keyboard layout active rakho (Gujarati/Hindi IME band).
- Typing paste (Ctrl+V) ke through hoti hai, isliye clipboard ka text thoda der ke liye badalta hai (turant restore ho jata hai).
- Google suggestions ke liye internet chahiye; band ho to apna offline engine chalta hai.
- Antivirus kabhi keyboard hook wale scripts par warning de sakta hai; code open hai, `kapime/` folder me.


## Changing the on/off hotkey
If Ctrl+Alt+K clashes with a shortcut in your program, start the app with another key: `python app.py --hotkey ctrl+alt+j` (or edit `run.bat`).
