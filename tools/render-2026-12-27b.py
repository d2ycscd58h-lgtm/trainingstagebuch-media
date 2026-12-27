"""Reel 27.12.2026: Zwischen den Jahren weiß keiner, welcher Tag ist. Ohne Fotos, ohne Gesichter.  render-2026-12-27b.py [stills]"""
import subprocess,sys,json,os,math,random
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
src=open('/home/claude/trainingstagebuch-media/tools/render-2026-12-25.py').read()
W,H,FPS=1080,1920,30;F='/usr/share/fonts/truetype/google-fonts/Poppins-';ORANGE,GREEN,BLUE,ROT=(255,122,40),(46,160,95),(57,135,229),(214,48,49)
font=lambda w,s:ImageFont.truetype(F+w+'.ttf',s);ease=lambda t:1-(1-max(0,min(1,t)))**3;weich=lambda t:(lambda t:t*t*(3-2*t))(max(0,min(1,t)))
exec(src[src.index('class Ebene'):src.index('def nachweis(')])
MED='/home/claude/trainingstagebuch-media/incoming/';O='/home/claude/work/s27b/';D=json.load(open(O+'dauer.json'));L=[max(a,b) for a,b in zip(D['thorsten'],D['super5'])]
GAP=[.2,.3,.35,.25,.45,.35,.35];VOR=.1;DUR=[l+g for l,g in zip(L,GAP)];DUR[0]+=VOR;DUR.append(1.8);ST=[sum(DUR[:i]) for i in range(len(DUR)+1)];N=round(ST[-1]*FPS);START=[ST[i]+(VOR if i==0 else .06) for i in range(7)]
# Hintergrund: Winterabend mit weichem Licht, Schnee
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);v=yy/H;BG=np.dstack([18+26*v,26+22*v,52+8*v])
for x,y,r,c in ((170,300,380,(60,34,6)),(930,520,420,(48,28,8)),(520,1750,620,(40,26,14))): BG+=np.exp(-(((xx-x)**2+(yy-y)**2)/r**2))[...,None]*np.array(c)
BG=np.clip(BG+np.random.default_rng(1).normal(0,1.1,(H,W,1)),0,255).astype(np.uint8)
R=random.Random(4);FL=[(R.random()*W,R.random()*(H+60),60+190*z,2+7*z*z,R.random()*6.3,10+26*z,.3+.6*z) for z in [R.random() for _ in range(90)]]
def schnee(b,T,st=1.):
    m=np.zeros((H,W),np.uint8)
    for x,y,vv,r,ph,amp,a in FL: cv2.circle(m,(int((x+amp*math.sin(T*.8+ph))*16),int(((y+vv*T)%(H+60)-30)*16)),int(r*16),int(230*a*st),-1,cv2.LINE_AA,4)
    m=cv2.GaussianBlur(m,(0,0),1.6);cv2.add(b,cv2.merge([m]*3),dst=b)
BW,BH=760,900;BX,BY=(W-BW)//2,560
def stern(d,cx,cy,r,f,w=0): d.polygon([(cx+(r if k%2==0 else r*.56)*math.sin(k*math.pi/5+w),cy-(r if k%2==0 else r*.56)*math.cos(k*math.pi/5+w)) for k in range(10)],fill=f)
def blatt(gross,name,art=None,kopf=ROT):
    im=Image.new('RGBA',(BW,BH),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((0,0,BW-1,BH-1),34,fill=(250,247,240,255));d.rounded_rectangle((0,0,BW-1,190),34,fill=kopf+(255,));d.rectangle((0,120,BW-1,190),fill=kopf+(255,));d.text((BW/2,96),'DEZEMBER',font=font('Bold',84),fill='white',anchor='mm')
    if art=='keks':
        for x,y,r,w in ((210,420,118,.2),(390,520,140,-.15),(570,400,112,.35)):
            stern(d,x+5,y+9,r,(214,190,160,255),w);stern(d,x,y,r,(214,150,84,255),w);stern(d,x,y,r*.84,(247,236,218,255),w)
            for k,c in enumerate(((214,48,49),(46,160,95),(57,135,229),(255,178,40),(214,48,49),(46,160,95))): a=k*1.05+w;q=r*(.18+.2*(k%2));d.ellipse((x+q*math.sin(a)-8,y+q*math.cos(a)-8,x+q*math.sin(a)+8,y+q*math.cos(a)+8),fill=c)
    elif art=='hantel':
        y=455;d.rounded_rectangle((95,y-9,665,y+9),9,fill=(70,76,86));[d.rounded_rectangle((x,y-h,x+34,y+h),12,fill=c) for x,h,c in ((150,128,(35,39,47)),(194,96,BLUE),(576,128,(35,39,47)),(532,96,BLUE))]
    else: d.text((BW/2,435),gross,font=font('Bold',330),fill=(32,35,42),anchor='mm')
    z=118
    while d.textlength(name,font=font('Bold',z))>BW-90: z-=2
    d.text((BW/2,735),name,font=font('Bold',z),fill=kopf+(255,),anchor='mm');[d.ellipse((x-13,20,x+13,46),fill=(20,24,36,255)) for x in (190,570)]
    return np.asarray(im)
SCH=Image.new('L',(W,H),0);ImageDraw.Draw(SCH).rounded_rectangle((BX+6,BY+26,BX+BW-6,BY+BH+34),40,fill=150);SCH=cv2.merge([255-np.asarray(SCH.filter(ImageFilter.GaussianBlur(34)))]*3)
STAPEL=Image.new('RGBA',(W,H),(0,0,0,0));_d=ImageDraw.Draw(STAPEL);[_d.rounded_rectangle((BX+4,BY+k,BX+BW-5,BY+BH+k),34,fill=(236-9*(k//6),232-9*(k//6),222-9*(k//6),255)) for k in (18,12,6)];STAPEL=Ebene(STAPEL)
def leg(b,a,p=0.,seite=1):   # Blatt a, p>0: reißt ab und fällt
    w=22*p**1.5*seite;M=cv2.getRotationMatrix2D((BW*(.12 if seite>0 else .88),0),-w,1);M[0,2]+=BX+seite*260*p**2;M[1,2]+=BY+1500*p**2.2
    im=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR) if p else None
    if p==0:
        z=b[BY:BY+BH,BX:BX+BW];A=cv2.merge([a[...,3]]*3);z[:]=cv2.add(cv2.multiply(z,cv2.bitwise_not(A),scale=1/255),cv2.multiply(a[...,:3],A,scale=1/255));return
    A=cv2.merge([im[...,3]]*3);b[:]=cv2.add(cv2.multiply(b,cv2.bitwise_not(A),scale=1/255),cv2.multiply(im[...,:3],A,scale=1/255))
def kalender(T,folge,t):   # folge: [(Zeit, Blatt)], ab der Zeit liegt das Blatt oben
    b=cv2.multiply(BG,SCH,scale=1/255);schnee(b,T,.7);STAPEL.auf(b);i=max(k for k,(z,_) in enumerate(folge) if z<=t);leg(b,folge[i][1])
    if i and (p:=(t-folge[i][0])/.42)<1: leg(b,folge[i-1][1],max(p,.02),1 if i%2 else -1)
    return b
def rein(b,e,t,ab=0): q=ease((t-ab)/.24);e.auf(b,q,(1-q)*26)
T_=lambda x,s=None,y=150,gr=72:[e for e in titel(None,ORANGE,x,s,y,gr) if e]
misch=lambda a,b,t:a if t<=0 else b if t>=1 else cv2.addWeighted(a,1-t,b,t,0)
def baue():
    q={n:blatt('??',n) for n in('MONTAG?','SAMSTAG?','DIENSTAG?','SONNTAG?','MITTWOCH?','DONNERSTAG?')};keks=blatt('','PLÄTZCHENTAG!','keks',(178,84,30));bein=blatt('','BEINTAG?','hantel',BLUE)
    t0=T_('Zwischen den Jahren weiß\nkeiner, welcher Tag ist.')
    f0=[(-1,q['MITTWOCH?']),(.12,q['SAMSTAG?']),(.8,q['DIENSTAG?']),(1.45,q['SONNTAG?']),(2.1,q['MITTWOCH?']),(2.7,q['DONNERSTAG?'])]
    def s0(t,T): b=kalender(T,f0,t);[e.auf(b) for e in t0];return b
    d=DUR[1];f1=[(-1,q['DONNERSTAG?']),(.02,q['MONTAG?']),(.24*d,q['SAMSTAG?']),(.60*d,keks)];t1=T_('Montag? Samstag?\nPlätzchentag?')
    def s1(t,T): b=kalender(T,f1,t);[rein(b,e,t) for e in t1];return b
    f2=[(-1,keks),(.12,bein)];t2=T_('Und wann war der\nletzte Beintag?',gr=80)
    def s2(t,T): b=kalender(T,f2,t);[rein(b,e,t) for e in t2];return b
    V=[np.asarray(Image.open(O+n+'.png').convert('RGB').resize((W,H),Image.LANCZOS)) for n in('verlauf','squat')];K=json.load(open(O+'pos.json'))
    def ring(r,c=ORANGE): x,y,w,h=r;im=neu();ImageDraw.Draw(im).rounded_rectangle((x-14,y-14,x+w+14,y+h+14),34,outline=c+(255,),width=10);return Ebene(im)
    x,y,w,h=K['bein'];x,y,w,h=x-32,y-30,w+64,h+60;r1=ring((x,y,w,h));t3=schild(610,'Hier steht’s',BLUE,56);t4=schild(y-78,'Letzter Beintag: vor 9 Tagen',ORANGE,56);au=schild(y+h+84,'Oh je.',ROT,72)
    dim=np.full((H,W,3),95,np.uint8);dim[y-14:y+h+14,x-14:x+w+14]=255;dim=cv2.GaussianBlur(dim,(0,0),6)
    def s3(t,T):
        k=ease(t/.45);b=cv2.warpAffine(V[0],np.float32([[1,0,0],[0,1,(1-k)*500]]),(W,H),borderValue=(17,17,16));p=weich((t-.75)/.4)
        if p>0: b=misch(b,cv2.multiply(b,dim,scale=1/255),p);r1.auf(b,p)
        return b
    v0=cv2.multiply(V[0],dim,scale=1/255);r1.auf(v0)
    def s4(t,T):
        z=1+.05*ease(t/1.2);cy=y+h/2;b=v0.copy();rein(b,t4,t,.1);a_=DUR[4]-1.05
        if t>a_: rein(b,au,t,a_)
        return cv2.warpAffine(b,np.float32([[z,0,540*(1-z)],[0,z,cy*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    x2,y2,w2,h2=K['ziel'];r2=ring((x2,y2,w2,h2),GREEN);l5=schild(y2+h2+100,'Heute: 1 Wiederholung mehr',GREEN,58)
    def s5(t,T):
        z=1+.05*ease(t/1.5);b=V[1].copy()
        if t>.5: rein(b,r2,t,.5)
        if t>1.7: rein(b,l5,t,1.7)
        return cv2.warpAffine(b,np.float32([[z,0,540*(1-z)],[0,z,y2*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    wd=blatt('??','WEISS NIEMAND');f6=[(-1,q['SAMSTAG?']),(.25,q['DIENSTAG?']),(.8,wd)];t6=T_('Schick das jemandem, der auch\nnicht weiß, welcher Tag ist.',gr=56)
    def s6(t,T): b=kalender(T,f6,t);[rein(b,e,t) for e in t6];return b
    ic=Image.open(MED+'icon.png').convert('RGBA').resize((230,230),Image.LANCZOS);m=Image.new('L',(920,920),0);ImageDraw.Draw(m).rounded_rectangle((0,0,919,919),208,fill=255);ic.putalpha(m.resize((230,230),Image.LANCZOS));i1=neu();i1.alpha_composite(ic,((W-230)//2,600));i1=Ebene(i1)
    e2=neu();d=ImageDraw.Draw(e2);yk=zeilen(d,890,'Trainingstagebuch',font('Bold',88),(255,255,255,255));yk=zeilen(d,yk+22,'meintrainingstagebuch.com',font('Bold',50),(150,198,255,255));zeilen(d,yk+14,'Kostenlos starten · kein Abo',font('Medium',44),(225,230,238,255));e2=Ebene(e2)
    def s7(t,T): b=BG.copy();schnee(b,T,.8);e=ease(t/.3);i1.auf(b,e,(1-e)*24);e=ease((t-.1)/.3);e2.auf(b,e,(1-e)*30);return b
    return [s0,s1,s2,s3,s4,s5,s6,s7]
XF={3:.14,5:.16,6:.16,7:.2}
def frame(SZ,n):
    t=n/FPS;i=max(k for k in range(len(DUR)) if ST[k]<=t+1e-6);u=t-ST[i];b=SZ[i](u,t);x=XF.get(i+1,0)
    if x and u>DUR[i]-x: b=misch(b,SZ[i+1](0,t),(u-(DUR[i]-x))/x)
    return b
if __name__=='__main__':
    SZ=baue();print([round(x,2) for x in ST],N)
    if len(sys.argv)>1:
        o=Image.new('RGB',(8*276,2*494))
        for j,T0 in enumerate((0,.3,1.9,ST[1]+.3,ST[1]+1.2,ST[2]-.35,ST[2]+.35,ST[2]+1.6,ST[3]+.3,ST[4]-.25,ST[4]+1.,ST[5]-.25,ST[5]+1.,ST[6]-.35,ST[7]-.8,ST[7]+1.)): o.paste(Image.fromarray(frame(SZ,round(T0*FPS))).resize((274,488),Image.LANCZOS),(j%8*276,j//8*494))
        o.save('/tmp/shots/st27.png');sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',O+'stumm.mp4'],stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(np.ascontiguousarray(frame(SZ,n)).tobytes())
    p.stdin.close();print('fertig',N/FPS,p.wait());json.dump(START,open(O+'start.json','w'))
