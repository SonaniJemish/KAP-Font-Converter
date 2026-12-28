"""Rebuild index.html from tools/template.html. Run from the repo root: python3 tools/build.py
Needs fonts/kap127.ttf (not included in the repo)."""
import base64, json
tpl = open("tools/template.html", encoding="utf-8").read()
b = base64.b64encode(open("fonts/kap127.ttf", "rb").read()).decode()
css = "@font-face{font-family:'KAP127';src:url(data:font/ttf;base64,%s) format('truetype');}" % b
geom = json.dumps(json.load(open("src/geom127.json")), separators=(",", ":"))
data = open("src/kapdata.js").read(); eng = open("src/kapengine.js").read(); tr = open("src/translit.js").read()
html = (tpl.replace("/*FONTS_CSS*/", css).replace("/*DATA_JS*/", data).replace("/*ENGINE_JS*/", eng)
        .replace("/*TRANSLIT_JS*/", tr).replace("/*GEOMS*/", geom))
open("index.html", "w", encoding="utf-8").write(html); print(len(html))
