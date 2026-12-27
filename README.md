# KAP Font Converter

Gujarati Unicode → KAP (Kap Multimedia) legacy font encoding converter. Runs fully in the browser; no server needed.

Live site: enable GitHub Pages (Settings → Pages → Deploy from branch → `main` / root). `index.html` is a single self-contained file (engine + glyph geometry + embedded KAP fonts).

## Structure
- `index.html` – the converter page
- `src/kapdata.js` – glyph mapping tables derived from the KAP fonts
- `src/kapengine.js` – syllable parser / converter
- `src/translit.js` – Roman (Hinglish) → Gujarati Unicode typing suggestions (plus optional Google Input Tools suggestions)
- `src/geom*.json` – per-font glyph geometry (used to choose mark variants)
- `tools/build.py` – rebuilds `index.html` (put the KAP `.ttf` files in `fonts/`, run from repo root: `python3 tools/build.py`)

## Notes
Rare conjuncts without a known ligature glyph (e.g. ક્ત, દ્ય) are built from half-form + virama mark. Tested on KAP043/053/127/129.

## Windows live typing
`windows-app/` – CorelDRAW etc. me seedha Roman typing → KAP text (Python app). Dekho `windows-app/README.md`.
