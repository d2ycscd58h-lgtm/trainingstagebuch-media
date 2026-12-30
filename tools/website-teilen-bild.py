import base64
from playwright.sync_api import sync_playwright
W='/home/claude/training-pro/';b=lambda f,t:f'data:image/{t};base64,'+base64.b64encode(open(f,'rb').read()).decode()
T={'de':('Jedes Training<br>ein bisschen','stärker.','Übungen in 3D · Sätze in Sekunden','Kostenlos starten · kein Abo','hoch','og-image.png'),
   'en':('Get a little<br>stronger every','workout.','Exercises in 3D · log sets in seconds','Start free · no subscription','en','og-image-en.png')}
with sync_playwright() as p:
    br=p.chromium.launch()
    for k,(a,c,s,k1,d,o) in T.items():
        g=br.new_page(viewport=dict(width=1200,height=630));g.set_content(f'''<style>*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;overflow:hidden;font-family:Inter,sans-serif;color:#f4f5f7;background:radial-gradient(760px 620px at 92% 8%,#285a9c,#1b3a63 45%,transparent 100%),#0d0f12}}
.l{{position:absolute;left:70px;top:58px}}.n{{display:flex;align-items:center;gap:20px;font-size:34px;font-weight:600}}.n img{{width:76px;height:76px;border-radius:18px}}h1{{margin:44px 0 0;font-size:75px;line-height:86px;font-weight:800;letter-spacing:-1.5px}}h1 b{{color:#5a9ff0;font-weight:800}}p{{margin:20px 0 20px;font-size:31px;color:#c9ced6}}.k{{display:inline-block;background:#3987e5;color:#fff;font-weight:700;font-size:27px;padding:13px 26px;border-radius:40px}}
.h{{position:absolute;left:770px;top:36px;width:372px;height:830px;border-radius:52px;background:#050608;border:2px solid #39404e;padding:10px;box-shadow:0 30px 80px rgba(0,0,0,.6)}}.h img{{width:348px;border-radius:42px;display:block}}</style>
<div class=l><div class=n><img src="{b(W+'icon-512.png','png')}">Trainingstagebuch</div><h1>{a}<br><b>{c}</b></h1><p>{s}</p><span class=k>{k1}</span></div><div class=h><img src="{b('/home/claude/work/s30/'+d+'/001.jpg','jpeg')}"></div>''');g.wait_for_timeout(500);g.screenshot(path=W+o)
    br.close()
