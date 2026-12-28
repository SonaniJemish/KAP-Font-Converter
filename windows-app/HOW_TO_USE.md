# KAP Live Typing for Windows – Setup and Usage Guide

Type Gujarati phonetically in English letters (for example `kem cho`) in ANY Windows program.
The app shows Gujarati suggestions and types the text in **KAP legacy font encoding** into the program you are working in.
You then only need to set a KAP font on that text.

## 1. Requirements
- Windows 10 or 11
- Python 3.10 or newer (https://www.python.org/downloads/ – tick **"Add Python to PATH"** during install)
- A KAP font installed on the PC (any one: right-click the `.ttf` file → **Install**)
- English (US) keyboard layout active (not a Gujarati/Hindi IME)
- Internet is optional (only used for extra Google suggestions)

## 2. One-time setup
1. Download and **extract** the zip (right-click → Extract All). Do not run it from inside the zip.
2. Open the extracted `windows-app` folder, click the address bar, type `cmd` and press Enter.
3. Run: `pip install -r requirements.txt`
4. Optional check: `python app.py --selftest` – it should print converted text without errors.

## 3. Start it
- Double-click `run.bat` (or run `python app.py`).
- A small "KAP Typing" window appears (always on top). Keep it open while you work.
- If your target program runs **as Administrator**, start this app as Administrator too (right-click `run.bat` → Run as administrator).

## 4. How to type
1. Open your program (CorelDRAW, Word, Notepad, Photoshop, InDesign, PageMaker, ...).
2. Click where you want the text. In design programs, create a text box with the Text tool first.
3. Choose a KAP font (any KAP font) for that text.
4. Type English letters, e.g. `kem` – a suggestion box appears near the cursor/mouse.
5. Press **Space** (or Enter/Tab) – the first suggestion is typed in KAP encoding. If the program shows strange Latin-looking letters, that is normal: they become Gujarati only in a KAP font.
6. **Up / Down** = choose another suggestion, **Esc** = cancel the word, **Backspace** = edit the word.
7. **Ctrl+Alt+K** = turn the app on/off (turn it off when you want to type normal English).
8. **Change that shortcut:** in the app window use the *On/Off key* box – click **Record** and press your new combination (or type e.g. `ctrl+alt+space` and click **Set**). It needs at least one modifier (Ctrl/Alt/Shift/Win) plus a key. The choice is saved in `.kapime.json` in your user folder. You can also start with `python app.py --hotkey ctrl+alt+space`.
   If CorelDRAW already uses a combination, pick another one (check Tools → Options → Customization → Commands → Shortcut Keys).

## 5. Typing cheat sheet
| Type | Result |
|---|---|
| `kem cho` | કેમ છો |
| `gujarati` | ગુજરાતી |
| `chh` / `shh` | છ / ષ |
| `T Th D Dh N L` (capitals) | ટ ઠ ડ ઢ ણ ળ |
| `aa ee oo` | ા ી ૂ (long vowels) |
| `gn` / `ksh` / `tr` | જ્ઞ / ક્ષ / ત્ર |
| `M` / `H` | ં (anusvara) / ઃ (visarga) |
| digits 0-9 | Gujarati digits (KAP has no English digits) |
| `. , ? ! ( ) -` | KAP punctuation |

If the first suggestion is not what you want, press Down to see more, or type long vowels explicitly (`kaarya`).

## 6. Which programs work?
It works in any Windows program that accepts normal text paste (Ctrl+V): CorelDRAW, Word, Excel, Notepad, Photoshop, Illustrator, InDesign, PageMaker, browsers, etc.
It may not work in: programs running as Administrator (unless this app is too), password fields, some games, or programs that block pasted text.

## 7. Troubleshooting
- **Nothing happens:** check the app window says ON; check keyboard layout is English; run as Administrator if the target program does.
- **Letters appear as normal English:** the app is OFF (Ctrl+Alt+K), or the target app blocks the keyboard hook.
- **Text looks like random Latin letters:** the text does not have a KAP font set. Select it and apply a KAP font.
- **Clipboard:** typing works via paste, so the clipboard is used briefly and then restored.
- **Antivirus warning:** keyboard-hook scripts are sometimes flagged. The code is open (`kapime/` folder).
- **Popup in the wrong place:** it follows the text cursor if the program has one, otherwise the mouse pointer.
