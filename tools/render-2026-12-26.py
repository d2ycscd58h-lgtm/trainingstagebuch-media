"""Reel Muskelkarte 26.12.2026: 3D-Figur dreht sich um, dazu deutsche Stimme.  render-2026-12-26.py [stills]
Die Figur kommt aus _seo/muskelkarte (Training-Pro) plus dreh.py, die Stimmen aus tts/satz.py"""
import subprocess,sys,json,os,math
import numpy as np,cv2
sys.path.insert(0,'/home/claude/work/mk');os.chdir('/home/claude/work/mk')
from PIL import Image,ImageDraw,ImageFont,ImageFilter
src=open('/home/claude/trainingstagebuch-media/tools/render-2026-12-25.py').read()
A=src.index('class Ebene');B=src.index('def nachweis(')
W,H,FPS=1080,1920,30;F='/usr/share/fonts/truetype/google-fonts/Poppins-';ORANGE,GREEN,BLUE=(255,122,40),(46,160,95),(57,135,229)
font=lambda w,s:ImageFont.truetype(F+w+'.ttf',s);ease=lambda t:1-(1-max(0,min(1,t)))**3;weich=lambda t:(lambda t:t*t*(3-2*t))(max(0,min(1,t)))
exec(src[A:B])
MED='/home/claude/trainingstagebuch-media/incoming/';O='/home/claude/work/s26/'
TTS='/home/claude/work/tts/';D=json.load(open(TTS+'dauer.json'));L=[max(a,b) for a,b in zip(D['thorsten'],D['super5'])]
GAP=[.22,.1,.3,.25,.25,.3,.25,.35];VOR=.12
DUR=[l+g for l,g in zip(L,GAP)];DUR[0]+=VOR;DUR.append(1.9)
ST=[sum(DUR[:i]) for i in range(len(DUR)+1)];N=round(ST[-1]*FPS);START=[ST[i]+(VOR if i==0 else .06) for i in range(8)]
VORN={'chest':10,'fdelt':9,'sdelt':8,'biceps':10,'triceps':6,'abs':9,'forearms':5}
VOLL=dict(VORN,lats=10,midback=9,rdelt=8,traps=8,lowback=6,glutes=10,abductors=7,hams=9,calves=9,quads=10,adductors=7,obliques=7)
FAK=.84;import dreh
SK=FAK/1.36;FB,FH=round(dreh.W*SK),round(dreh.H*SK);FX,FY=(W-FB)//2,372
def klein(r): return cv2.resize(r,(FB,FH),interpolation=cv2.INTER_AREA)
def figur(w,F): return klein(dreh.male(dreh.teile(w%360),F))
C=O+'fig/';os.makedirs(C,exist_ok=True)
def lade(w,name,F):
    p=f'{C}{name}_{w:06.1f}.npy'
    if not os.path.exists(p): np.save(p,np.clip(figur(w,F),0,255).astype(np.uint8))
    return np.load(p)
# Hintergrund: dunkler Raum mit Lichtkegel und Bodenschein
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);r=np.sqrt(((xx-540)/620)**2+((yy-900)/980)**2);g=np.clip(1-r,0,1)**1.3;bo=np.exp(-(((xx-540)/330)**2+((yy-1795)/42)**2))
def raum(c,b): return np.clip(np.array([12,14,20.])+g[...,None]*np.array(c)+bo[...,None]*np.array(b),0,255).astype(np.uint8)
BG={'blau':raum([26,48,86],[40,70,110]),'grau':raum([46,44,48],[60,60,66]),'gruen':raum([18,70,52],[36,110,78])}
def setz(b,f,zoom=1.,dy=0,alpha=1.):
    if zoom!=1.: M=np.float32([[zoom,0,FX+FB/2*(1-zoom)],[0,zoom,FY+FH*.45*(1-zoom)+dy]])
    else: M=np.float32([[1,0,FX],[0,1,FY+dy]])
    q=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LINEAR);a=cv2.merge([q[...,3]]*3)
    if alpha<1: a=cv2.convertScaleAbs(a,alpha=alpha);q3=cv2.convertScaleAbs(q[...,:3],alpha=alpha)
    else: q3=q[...,:3].copy()
    return cv2.add(cv2.multiply(b,cv2.bitwise_not(a),scale=1/255),q3)
def misch(a,b,t): return a if t<=0 else b if t>=1 else cv2.addWeighted(a,1-t,b,t,0)
def rein(b,e,t,ab=0,weg=None):
    v=ease((t-ab)/.26);v=v if weg is None else v*(1-ease((t-weg)/.18));e.auf(b,v,(1-v)*26 if weg is None or t<weg else 0)
T=lambda k,c,x,s=None,y=118,gr=70:[e for e in titel(k,c,x,s,y,gr) if e]
def pille(x,y,txt,ziel):
    f=font('Bold',46);im=neu();d=ImageDraw.Draw(im);w=d.textlength(txt,font=f)+60;x=x if x>540 else x-w;an=(x if x>540 else x+w,y+44)
    d.line((*an,*ziel),fill=(255,255,255,230),width=5);d.ellipse((ziel[0]-11,ziel[1]-11,ziel[0]+11,ziel[1]+11),fill=(255,255,255,255));d.rounded_rectangle((x,y,x+w,y+88),26,fill=ORANGE+(255,));d.text((x+30,y+11),txt,font=f,fill='white');return Ebene(im)
fy=lambda z:FY+(1705-z)*FAK
fx=lambda x:540+x*FAK
def baue():
    global s0
    v0,v1=lade(0,'grau',{}),lade(0,'vorn',VORN);h0,h1=lade(180,'vorn',VORN),lade(180,'voll',VOLL)
    t0=T('POV',ORANGE,'Von vorne: top trainiert.');t1=T(None,ORANGE,'Dreh dich mal um …',y=170);t2=T(None,ORANGE,'Von hinten: alles grau.',y=170);t3=T(None,ORANGE,'Im Spiegel sieht\nman ja nur vorne.',y=120)
    P_=[pille(815,fy(1190),'Rücken',(fx(75),fy(1150))),pille(265,fy(850),'Po',(fx(-70),fy(815))),pille(815,fy(560),'Beine',(fx(85),fy(560)))]
    # Gruppen nacheinander einfärben: Reihenfolge von oben nach unten über die Höhe
    zeile=((np.arange(FH)/FAK)[:,None]*np.ones((1,FB))).astype(np.float32)
    def welle(a,b,p,w=260):   # p 0..1, läuft von oben nach unten
        m=np.clip((p*(1500+w)-(zeile-150))/w,0,1);m=(m*255).astype(np.uint8);m=cv2.merge([m]*4);return cv2.add(cv2.multiply(a,cv2.bitwise_not(m),scale=1/255),cv2.multiply(b,m,scale=1/255))
    def s0(t,T_): b=setz(BG['blau'],welle(v0,v1,.36+.75*weich(t/.9)),1+.035*t/DUR[0]); [e.auf(b) for e in t0]; return b
    n1=round(DUR[1]*FPS);wk=lambda i:round(180*weich((i+.5)/(n1-6))*2)/2
    def s1(t,T_):
        i=min(n1-1,int(t*FPS+1e-6));w=wk(i);b=setz(misch(BG['blau'],BG['grau'],t/DUR[1]),lade(w,'vorn',VORN),1.035);[rein(b,e,t) for e in t1];return b
    def s2(t,T_):
        b=setz(BG['grau'],h0,1.035+.02*t/DUR[2]);[rein(b,e,t) for e in t2];[rein(b,e,t,a) for e,a in zip(P_,(.05,.5,.85))];return b
    # Spiegel: Rahmen mit der Vorderansicht, davor klein die Figur von hinten
    sp=setz(raum([60,78,104],[70,90,120]),v1[:, ::-1].copy(),1.0,-40);rah=neu();d=ImageDraw.Draw(rah);R_=(150,360,930,1720);m=Image.new('L',(W,H),0);ImageDraw.Draw(m).rounded_rectangle(R_,46,fill=255);sm_=cv2.merge([np.asarray(m)]*3);d.rounded_rectangle((R_[0]-10,R_[1]-10,R_[2]+10,R_[3]+10),54,outline=(196,204,216,255),width=14);rah=Ebene(rah)
    wand=raum([34,30,34],[40,36,40]);xs=xx+yy*.35
    def s3(t,T_):
        q=sp.copy();gl=np.exp(-((xs-(-200+2300*t/DUR[3]))/70)**2)*70;q=cv2.add(q,cv2.merge([gl.astype(np.uint8)]*3));b=cv2.add(cv2.multiply(wand,cv2.bitwise_not(sm_),scale=1/255),cv2.multiply(q,sm_,scale=1/255));rah.auf(b);[rein(b,e,t) for e in t3];return b
    K,TI=[np.asarray(Image.open(O+f).convert('RGB').resize((W,H),Image.LANCZOS)) for f in('karte.png','tipp.png')];Q=json.load(open(O+'pos.json'))
    ring=neu();x,y,w,h=Q['low'];ImageDraw.Draw(ring).rounded_rectangle((x-52,y-22,x+w+52,min(y+h+14,1742)),26,outline=ORANGE+(255,),width=9);ring=Ebene(ring);l4=schild(y-96,'Das fehlt dir diese Woche',ORANGE,50)
    def s4(t,T_):
        z=1+.05*ease(t/DUR[4]);b=cv2.warpAffine(K,np.float32([[z,0,540*(1-z)],[0,z,1500*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
        if t>.9: rein(b,l4,t,.9);rein(b,ring,t,.9)
        return b
    l5=schild(1716,'Passende Übungen für den Rücken',GREEN,48);tx_,ty_=Q['tipp']
    def s5(t,T_):
        b=misch(K,TI,(t-.75)/.2).copy()
        if .3<=t<=.95: p=(t-.3)/.65;l=b.copy();cv2.circle(l,(tx_,ty_),int(30+70*p),(255,255,255),-1,cv2.LINE_AA);b=cv2.addWeighted(l,.6*(1-p),b,1-.6*(1-p),0)
        if t>1.1: rein(b,l5,t,1.1)
        return b
    wo=[T(f'Woche {n}',GREEN,x,y=118) for n,x in((1,'Rücken dazu'),(4,'Beine dazu'),(8,'Alles im grünen Bereich'))];bsp=neu();d=ImageDraw.Draw(bsp);f=font('Medium',28);tt='Beispiel';d.text(((W-d.textlength(tt,font=f))/2,1842),tt,font=f,fill=(255,255,255,190));bsp=Ebene(bsp)
    def s6(t,T_):
        p=weich(t/(DUR[6]*.86));b=setz(misch(BG['grau'],BG['gruen'],p),welle(h0,h1,p*1.02),1.0+.03*p);k=min(2,int(t/DUR[6]*3));[e.auf(b) for e in wo[k]];bsp.auf(b);return b
    n7=round(DUR[7]*FPS);t7=T(None,ORANGE,'Schick das jemandem,\nder nie Beine trainiert','mit lieben Grüßen',y=100,gr=64)
    def s7(t,T_):
        i=min(n7-1,int(t*FPS+1e-6));w=180+round(180*weich((i+.5)/n7))   # ganze Grade
        b=setz(BG['gruen'],lade(w%360,'voll',VOLL),1.03);[rein(b,e,t) for e in t7];return b
    ic=Image.open(MED+'icon.png').convert('RGBA').resize((230,230),Image.LANCZOS);m=Image.new('L',(920,920),0);ImageDraw.Draw(m).rounded_rectangle((0,0,919,919),208,fill=255);ic.putalpha(m.resize((230,230),Image.LANCZOS));i1=neu();i1.alpha_composite(ic,((W-230)//2,560));i1=Ebene(i1)
    e2=neu();d=ImageDraw.Draw(e2);y=zeilen(d,850,'Trainingstagebuch',font('Bold',88),(255,255,255,255));y=zeilen(d,y+22,'meintrainingstagebuch.com',font('Bold',50),(150,198,255,255));zeilen(d,y+14,'Kostenlos starten · kein Abo\nMuskelkarte 7 Tage gratis testen',font('Medium',42),(225,230,238,255));e2=Ebene(e2);hf=lade(0,'voll',VOLL)
    qu=neu();d=ImageDraw.Draw(qu);f=font('Medium',21);tt='Körpermodell: BodyParts3D © DBCLS, CC BY 4.0, bearbeitet';d.text(((W-d.textlength(tt,font=f))/2,H-56),tt,font=f,fill=(255,255,255,170));qu=Ebene(qu)
    def s8(t,T_):
        b=cv2.convertScaleAbs(setz(BG['gruen'],hf,1.06),alpha=.26);e=ease(t/.35);i1.auf(b,e,(1-e)*24);e=ease((t-.12)/.35);e2.auf(b,e,(1-e)*30);qu.auf(b);return b
    return [s0,s1,s2,s3,s4,s5,s6,s7,s8],[wk(i) for i in range(n1)],[(180+round(180*weich((i+.5)/n7)))%360 for i in range(n7)]
XF={3:.16,4:.16,5:0,6:.16,8:.2}
def frame(SZ,n):
    t=n/FPS;i=max(k for k in range(len(DUR)) if ST[k]<=t+1e-6);u=t-ST[i];b=SZ[i](u,t);x=XF.get(i+1,0)
    if x and u>DUR[i]-x: b=misch(b,SZ[i+1](0,t),(u-(DUR[i]-x))/x)
    return b
if __name__=='__main__':
    if len(sys.argv)>2 and sys.argv[1]=='vor':   # Drehbilder auf zwei Prozesse verteilt vorrechnen
        k=int(sys.argv[2]);n1=round(DUR[1]*FPS);n7=round(DUR[7]*FPS)
        J=sorted({('vorn',round(180*weich((i+.5)/(n1-6))*2)/2) for i in range(n1)})+sorted({('voll',float((180+round(180*weich((i+.5)/n7)))%360)) for i in range(n7)})+[('grau',0.),('vorn',0.),('voll',180.),('voll',0.),('vorn',180.)]
        for n,w in J[k::2]: lade(w,n,{'vorn':VORN,'voll':VOLL,'grau':{}}[n])
        sys.exit()
    SZ,_,_=baue();print([round(x,2) for x in ST],N)
    if len(sys.argv)>1:
        o=Image.new('RGB',(9*276,2*494))
        for j,T_ in enumerate((0,1.6,ST[1]+.5,ST[1]+.8,ST[2]+1.2,ST[3]+1.2,ST[4]+1.7,ST[5]+.55,ST[5]+2,ST[6]+.4,ST[6]+1.2,ST[6]+1.9,ST[7]+.7,ST[7]+1.3,ST[7]+2.1,ST[8]+.9)): o.paste(Image.fromarray(frame(SZ,round(T_*FPS))).resize((274,488)),(j%9*276,j//9*494))
        o.save('/tmp/shots/st26.png');sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',O+'stumm.mp4'],stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(np.ascontiguousarray(frame(SZ,n)).tobytes())
    p.stdin.close();print('fertig',N/FPS,p.wait());json.dump(START,open(O+'start.json','w'))
