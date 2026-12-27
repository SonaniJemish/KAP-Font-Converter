import base64, json, re, glob
fonts=sorted(glob.glob("fonts/*.ttf"))
names=[f.split("/")[-1][:-4].upper() for f in fonts]
css="";geoms={}
for f,n in zip(fonts,names):
    b=base64.b64encode(open(f,"rb").read()).decode()
    css+=f"@font-face{{font-family:'{n}';src:url(data:font/ttf;base64,{b}) format('truetype');}}\n"
    geoms[n]=json.load(open(f"src/geom{n[3:]}.json"))
data=open("src/kapdata.js").read(); eng=open("src/kapengine.js").read()
html=f"""<!DOCTYPE html><html lang="gu"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Gujarati Unicode to KAP Converter</title>
<style>
{css}
*{{box-sizing:border-box}}body{{font-family:system-ui,sans-serif;margin:0;background:#f6f5f1;color:#222}}
header{{padding:16px 24px;background:#1f3a5f;color:#fff}}header h1{{margin:0;font-size:20px}}header p{{margin:4px 0 0;font-size:13px;opacity:.85}}
.bar{{display:flex;gap:16px;flex-wrap:wrap;align-items:center;padding:12px 24px}}
label{{font-size:13px}}select,input[type=number]{{padding:6px;font-size:14px}}
.wrap{{display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:0 24px 24px}}
@media(max-width:800px){{.wrap{{grid-template-columns:1fr}}}}
.box h2{{font-size:14px;margin:0 0 6px;display:flex;justify-content:space-between;align-items:center}}
textarea{{width:100%;height:55vh;min-height:260px;padding:12px;border:1px solid #bbb;border-radius:8px;resize:vertical;background:#fff}}
#src{{font-size:22px;font-family:'Noto Sans Gujarati','Shruti','Nirmala UI',sans-serif}}
#out{{font-size:26px}}
button{{padding:7px 14px;font-size:13px;border:0;border-radius:6px;background:#1f3a5f;color:#fff;cursor:pointer}}button.sec{{background:#777}}
#warn{{padding:0 24px 16px;font-size:13px;color:#a33}}
.note{{padding:0 24px 24px;font-size:12px;color:#555;line-height:1.5}}
</style></head><body>
<header><h1>Gujarati Unicode → KAP font converter</h1><p>Ek taraf Gujarati (Unicode) type karo, dusri taraf KAP encoding me text milega. Copy karke Word/CorelDRAW/PageMaker me paste karo aur wahan KAP font select karo.</p></header>
<div class="bar"><label>KAP font: <select id="font"></select></label><label>Size: <input id="size" type="number" value="26" min="10" max="80" style="width:64px"> px</label>
<button id="copy">Copy KAP text</button><button class="sec" id="clear">Clear</button><button class="sec" id="sample">Sample</button></div>
<div class="wrap"><div class="box"><h2>Gujarati (Unicode)</h2><textarea id="src" placeholder="અહીં ગુજરાતીમાં લખો..." spellcheck="false"></textarea></div>
<div class="box"><h2>KAP output (preview in selected font)</h2><textarea id="out" readonly spellcheck="false"></textarea></div></div>
<div id="warn"></div>
<div class="note">Note: output me jo characters dikhte hain wo KAP ke legacy codes hain (Latin/Windows-1252 jaise). Unhe sirf KAP font me hi sahi Gujarati dikhega. Kuchh rare conjuncts (jaise ક્ત) abhi half-form + virama chinh se banaye jate hain, jo dikhne me sahi rehte hain.</div>
<script>
{data}
{eng}
const GEOMS={json.dumps(geoms,separators=(',',':'))};
const sel=document.getElementById('font'),src=document.getElementById('src'),out=document.getElementById('out'),sz=document.getElementById('size'),warn=document.getElementById('warn');
Object.keys(GEOMS).forEach(n=>{{const o=document.createElement('option');o.value=n;o.textContent=n;if(n==='KAP127')o.selected=true;sel.appendChild(o);}});
function run(){{
  out.style.fontFamily="'"+sel.value+"'";out.style.fontSize=sz.value+'px';
  try{{
    const t=src.value;const r=KAPENGINE.convertText(t,GEOMS[sel.value]);out.value=r;
    const bad=new Set();for(const ch of t){{if(/[A-Za-z]/.test(ch))bad.add(ch);else if(/[\\u0A80-\\u0AFF]/.test(ch)&&!/[\\u0A81-\\u0A83\\u0A85-\\u0A94\\u0A95-\\u0AB9\\u0ABC\\u0ABE-\\u0AC5\\u0AC7-\\u0AC9\\u0ACB-\\u0ACD\\u0AD0\\u0AE0\\u0AE6-\\u0AEF]/.test(ch))bad.add(ch);}}
    warn.textContent=bad.size?'Dhyan: ye characters direct pass hue hain (KAP me alag dikhenge): '+[...bad].join(' '):'';
  }}catch(e){{warn.textContent='Error: '+e.message}}
}}
[src,sel,sz].forEach(e=>e.addEventListener('input',run));
document.getElementById('copy').onclick=async()=>{{try{{await navigator.clipboard.writeText(out.value)}}catch(e){{out.select();document.execCommand('copy')}};const b=document.getElementById('copy');b.textContent='Copied!';setTimeout(()=>b.textContent='Copy KAP text',1200)}};
document.getElementById('clear').onclick=()=>{{src.value='';run()}};
document.getElementById('sample').onclick=()=>{{src.value='ગુજરાતી ભાષા ખૂબ સુંદર છે.\\nવિદ્યાર્થી, સંસ્કૃતિ, કાર્યાલય, શ્રેષ્ઠ, ક્ષમા, જ્ઞાન, પ્રેમ.\\n૧૨૩૪૫૬૭૮૯૦';run()}};
run();
</script></body></html>"""
open("index.html","w").write(html); print(len(html))
