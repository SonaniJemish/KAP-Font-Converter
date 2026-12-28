import base64, json, os
import pathlib; R=str(pathlib.Path(__file__).resolve().parent)+'/'; S=R+'site/'
rd=lambda p:open(p,encoding='utf-8').read()
head=rd(S+'head.part'); css=rd(S+'common.css'); i18n=rd(S+'i18n.js')
b=base64.b64encode(open(R+'fonts/kap127.ttf','rb').read()).decode()
font="@font-face{font-family:'KAP127';src:url(data:font/ttf;base64,%s) format('truetype');}"%b
geom=json.dumps(json.load(open(R+'engine/geom127.json')),separators=(',',':'))
def build(tpl,c1,c2,full):
    h=head.replace('{{c1}}',c1).replace('{{c2}}',c2)
    s=rd(S+tpl).replace('{{HEAD}}',h).replace('/*COMMON_CSS*/',css).replace('/*I18N_JS*/',i18n).replace('/*TRANSLIT_JS*/',rd(R+'engine/translit.js'))
    if full:
        s=s.replace('/*FONTS_CSS*/',font).replace('/*DATA_JS*/',rd(R+'engine/kapdata.js')).replace('/*ENGINE_JS*/',rd(R+'engine/kapengine.js')).replace('/*GEOMS*/',geom)
    return s
os.makedirs(R+'..',exist_ok=True)
open(R+'../index.html','w',encoding='utf-8').write(build('index.tpl.html','on','',True))
open(R+'../keys.html','w',encoding='utf-8').write(build('keys.tpl.html','','on',False))
print('ok')
