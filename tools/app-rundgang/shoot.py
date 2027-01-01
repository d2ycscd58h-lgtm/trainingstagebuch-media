import sys,re,datetime,subprocess,time,os,json
from playwright.sync_api import sync_playwright
L=sys.argv[1];D=datetime.datetime(2027,1,22,17,5);OUT=f'/home/claude/work/tour/b_{L}/';os.makedirs(OUT,exist_ok=True);en=L=='en'
src=open('/home/claude/trainingstagebuch-media/tools/shoot-app.py').read()
init=eval('f"""'+re.search(r'init = f"""(.*?)"""',src,re.S).group(1)+'"""',{'now':int(D.timestamp()*1000)}).replace("lang:'de'",f"lang:'{L}',tips:0,bw:80,wt:null,gym:'g1'")
SEED="""(()=>{const E=[[['benchbb',80,10],['inclinedb',30,10],['lateral',12,12],['ropepush',25,12]],[['latpull',65,10],['cablerow',60,10],['facepull',20,15],['ezcurl',30,10]],[['squat',95,8],['legpress',180,12],['legcurl',45,12]]];let n=0;const A=[];for(let o=-700;o<=0;o++)A.push(o);
const tage=A.filter(o=>{const d=new Date(shiftKey(todayKey(),o)+'T12:00').getDay();return[1,3,5].includes(d)&&o<0});
tage.forEach((o,i)=>{const k=shiftKey(todayKey(),o),r=tage.length-1-i,t=E[[1,2,0][((i%3)+3)%3]];const f=Math.max(.6,1-r*.004);S.days[k]={date:k,entries:t.map(([id,w,c])=>{const x=exById(id),g=Math.round(w*f/2.5)*2.5;return{exId:id,name:x.name,icon:x.icon,sets:[{w:g,r:c},{w:g,r:c-1},{w:g,r:c-2}]}}),start:new Date(k+'T17:05').getTime(),end:new Date(k+'T18:10').getTime(),finished:1}});
S.routines=[{id:'r1',name:'@Brust-Tag',exIds:['benchbb','inclinedb','lateral','ropepush']},{id:'r2',name:'@Ruecken-Tag',exIds:['latpull','cablerow','facepull']},{id:'r3',name:'@Bein-Tag',exIds:['squat','legpress','legcurl']}];S.gyms=[{id:'g1',name:'Gym Mitte',eq:'mix'}];
Store.saveCache();const s={};computeBadges().filter(b=>b.at).forEach(b=>s[b.id]=1);lsSet('tt_badges',s);render()})()"""
SEED=SEED.replace('@Brust-Tag','Chest day' if en else 'Brust-Tag').replace('@Ruecken-Tag','Back day' if en else 'Rücken-Tag').replace('@Bein-Tag','Leg day' if en else 'Bein-Tag')
s=subprocess.Popen(['python3','-m','http.server','8%d'%(931+en)],cwd='/home/claude/training-pro',stdout=-3,stderr=-3);time.sleep(.6);M={}
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--lang='+('en-GB' if en else 'de-DE')],env={**os.environ,'LANGUAGE':'en_GB' if en else 'de','LANG':'en_GB.UTF-8' if en else 'de_DE.UTF-8'});c=b.new_context(viewport={'width':390,'height':624},device_scale_factor=2.05,locale='en-GB' if en else 'de-DE',timezone_id='Europe/Berlin',color_scheme='dark',service_workers='block',has_touch=True,is_mobile=True)
    c.add_init_script(init);c.route('http*://**',lambda r:r.abort() if 'localhost' not in r.request.url else r.continue_());g=c.new_page();g.clock.install(time=D);g.on('pageerror',lambda e:print('JS',str(e)[:300]))
    g.goto('http://localhost:8%d/app.html'%(931+en));g.wait_for_timeout(2500);g.evaluate(SEED);g.evaluate("document.querySelectorAll('#splash,.lic-ov,.modal-bg').forEach(e=>e.remove())")
    J=g.evaluate;R="e=>{const r=e.getBoundingClientRect();return[r.x,r.y,r.width,r.height]}"
    def rc(q):
        if not q: return None
        l=g.locator(q).first
        return l.evaluate(R) if l.count() else print('FEHLT',q)
    def shot(n,hl=None,tap=None,w=500):
        if w: g.wait_for_timeout(w)
        J("document.querySelectorAll('.toast').forEach(e=>e.remove())")
        g.screenshot(path=f'{OUT}{n}.png');M[n]={'hl':rc(hl),'tap':rc(tap)}
    def ck(q): g.locator(q).first.evaluate('e=>e.click()')
    def seq(n,N,js):
        for i in range(N): J(js,i/(N-1));g.screenshot(path=f'{OUT}{n}_{i:03d}.jpg',type='jpeg',quality=94)
        M[n]={'seq':N}
    E="u=>u*u*(3-2*u)"
    shot('home',tap='.tile[data-id=benchbb]') if J("(()=>{const t=document.querySelector('.tile[data-id=benchbb]');return t&&t.getBoundingClientRect().bottom<560})()") else None
    if 'home' not in M: shot('home')
    J("document.querySelector('.tile[data-id=benchbb]').scrollIntoView({block:'center'})");shot('kachel',tap='.tile[data-id=benchbb]')
    ck('.tile[data-id=benchbb]');J('scrollTo(0,0)');shot('ex',hl='.target')
    J("document.querySelector('.target').scrollIntoView({block:'start'});scrollBy(0,-12)");shot('saetze',hl='#set-rows',tap='.okset')
    ck('.okset');g.clock.run_for(600);shot('pause0',hl='#rest')
    for i in range(1,4): g.clock.run_for(1000);shot(f'pause{i}',hl='#rest',w=150)
    ZU="[...document.querySelectorAll('#rest button')].pop()?.click()";J(ZU);g.clock.run_for(600);shot('nr',hl='.setno',tap='.setno');ck('.setno');shot('art',w=700)
    J("document.querySelectorAll('.modal-bg').forEach(e=>e.remove());S.ex=null;render()");ck('.tile[data-id=inclinedb]');J("document.querySelector('#set-rows').scrollIntoView({block:'start'});scrollBy(0,-60)");shot('lr0',hl='#set-rows tr:nth-child(2)')
    print(J("document.querySelector('#set-rows').innerText.slice(0,120)"))
    I=g.locator('#set-rows input').first;I.evaluate("e=>{e.focus();e.value='32,5';e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));e.blur()}");g.wait_for_timeout(200);J(ZU);g.clock.run_for(600);shot('lr1',hl='#set-rows tr:nth-child(2)')
    J("S.ex='benchbb';render();scrollTo(0,0)");shot('info',hl='.info-btn',tap='.info-btn')
    J("S.ex=null;S.days[todayKey()]&&delete S.days[todayKey()];render();scrollTo(0,0)");shot('wt0',hl='.wtcard',tap='.wtcard');ck('.wtcard');shot('wt1',w=900)
    J("document.querySelectorAll('.modal-bg').forEach(e=>e.remove())");J("document.querySelector('.rcards').scrollIntoView({block:'center'})");shot('rout',hl='.rcards')
    J('scrollTo(0,0)');shot('kal0',hl='[data-act=cal-open]',tap='[data-act=cal-open]');ck('[data-act=cal-open]');shot('kal1',tap='[data-k="2027-01-25"]');ck('[data-k="2027-01-25"]');shot('kal2',w=900)
    J("document.querySelectorAll('.modal-bg').forEach(e=>e.remove());S.cal=null;S.tab='history';S.hist={'2027-01':false};render();scrollTo(0,0)");shot('verl0',tap='.hist-j',hl='.hist-j');ck('.hist-j');shot('verl1')
    ck('.hist-j');J("document.querySelector('[data-act=backup-file]').scrollIntoView({block:'center'})");shot('verl2',hl='[data-act=backup-file]')
    J("S.tab='progress';render();scrollTo(0,0)");J("document.querySelector('.mm-card,.mmcard')?.scrollIntoView()");shot('mm',w=1500)
    J('badgesAll()');g.wait_for_timeout(900);seq('abz',45,"u=>{const e=document.querySelector('.bdg-scroll');e.scrollTop=420*u*u*(3-2*u)}")
    J("document.querySelectorAll('.modal-bg').forEach(e=>e.remove());S.tab='today';render();scrollTo(0,0)");shot('fr',hl='[data-tab=friends]')
    J("S.tab='food';render();scrollTo(0,0);Promise.all([...document.images].map(i=>{i.loading='eager';return i.decode().catch(()=>0)}))");g.wait_for_timeout(1500);seq('food',70,"u=>scrollTo(0,520*u*u*(3-2*u))")
    J("S.settings=true;render();scrollTo(0,0)");shot('set0',hl='.tourcard');J("document.querySelector('.goal-pick').scrollIntoView();scrollBy(0,-60)");y=J('scrollY');e=J("document.querySelector('#gyms').getBoundingClientRect().top+scrollY-330")
    J(f'window.__a={y};window.__b={e}');seq('set',90,"u=>{u=u*u*(3-2*u);scrollTo(0,__a+(__b-__a)*u)}")
    json.dump(M,open(OUT+'m.json','w'));b.close()
finally:s.kill()
