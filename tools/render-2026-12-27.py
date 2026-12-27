"""Reel 27.12.2026: Die Figur bekommt ein Gesicht (und verliert es wieder).  render-2026-12-27.py [stills]
Köpfe: _seo/muskelkarte/kopf (Training-Pro), Stimmen: tts/satz27.py"""
import subprocess,sys,json,os,math
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
src=open('/home/claude/trainingstagebuch-media/tools/render-2026-12-25.py').read()
A=src.index('class Ebene');B=src.index('def nachweis(')
W,H,FPS=1080,1920,30;F='/usr/share/fonts/truetype/google-fonts/Poppins-';ORANGE,GREEN,BLUE,ROT=(255,122,40),(46,160,95),(57,135,229),(226,62,62)
font=lambda w,s:ImageFont.truetype(F+w+'.ttf',s);ease=lambda t:1-(1-max(0,min(1,t)))**3;weich=lambda t:(lambda t:t*t*(3-2*t))(max(0,min(1,t)))
exec(src[A:B])
MED='/home/claude/trainingstagebuch-media/incoming/';O='/home/claude/work/s27/';D=json.load(open(O+'dauer.json'));L=[max(a,b) for a,b in zip(D['thorsten'],D['super5'])]
GAP=[.25,.2,.25,.3,.3,.45,.2,.35];VOR=.12
DUR=[l+g for l,g in zip(L,GAP)];DUR[0]+=VOR;DUR.append(1.7);ST=[sum(DUR[:i]) for i in range(len(DUR)+1)];N=round(ST[-1]*FPS);START=[ST[i]+(VOR if i==0 else .06) for i in range(8)]
BGF=np.array([27,27,25],np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def licht_(c):   # weicher Farbschein, wird auf Kopf und Grund gelegt
    r=np.sqrt(((xx-540)/760)**2+((yy-900)/900)**2);return (np.clip(1-r,0,1)[...,None]*np.array(c,np.float32)).astype(np.uint8)
RAND=np.clip(1.22-np.sqrt(((xx-540)/900)**2+((yy-930)/1150)**2)*.75,0,1);RAND=cv2.merge([(RAND*255).astype(np.uint8)]*3)
UNTEN=np.clip((1920-yy)/330,.12,1);UNTEN=cv2.merge([(UNTEN*255).astype(np.uint8)]*3)
Z0=1.34
kopf={n:cv2.cvtColor(cv2.imread(f'{O}k/{n}.png'),cv2.COLOR_BGR2RGB) for n in('1m','1f','2m','2f','3m','3f','4m')}
def bild(n,zoom,schein,dx=0,dy=0,kipp=0.,fy=470):   # fy: Bildzeile im Kopfbild, um die gezoomt wird
    z=Z0*zoom;M=cv2.getRotationMatrix2D((480,fy),kipp,z);M[0,2]+=540-480+dx;M[1,2]+=(330+fy*Z0)-fy+dy
    b=cv2.warpAffine(kopf[n],M,(W,H),flags=cv2.INTER_CUBIC,borderValue=(27,27,25));b=cv2.add(b,schein);return cv2.multiply(cv2.multiply(b,RAND,scale=1/255),UNTEN,scale=1/255)
KALT,WARM,ROTL,GRUEN=licht_([4,12,26]),licht_([26,16,4]),licht_([34,4,4]),licht_([2,24,14])
T=lambda k,c,x,s=None,y=118,gr=70:[e for e in titel(k,c,x,s,y,gr) if e]
def rein(b,e,t,ab=0): v=ease((t-ab)/.24);e.auf(b,v,(1-v)*26)
misch=lambda a,b,t:a if t<=0 else b if t>=1 else cv2.addWeighted(a,1-t,b,t,0)
def baue():
    t0=T(None,ORANGE,'Dieses Lächeln verfolgt\nmich seit gestern.',y=130,gr=74)
    def s0(t,_):
        p=t/DUR[0];b=bild('2m',1.02+.30*p,ROTL,dy=-10-40*p,kipp=1.5*p);[e.auf(b) for e in t0];return b
    # ganz am Anfang: die einfache Figur
    al=Image.open('/home/claude/work/Muskelkarte Vorher Nachher.png').convert('RGB').crop((215,105,625,1105));r=1330/al.height;al=np.asarray(al.resize((round(al.width*r),1330),Image.LANCZOS));g1=np.full((H,W,3),(27,27,25),np.uint8);x=(W-al.shape[1])//2;g1[440:1770,x:x+al.shape[1]]=al
    t1=T(None,ORANGE,'Ich wollte nur, dass er\nmenschlicher aussieht.',y=130,gr=72);pf=schild(1800,'So sah er vorher aus',BLUE,46)
    def s1(t,_):
        z=1+.05*t/DUR[1];b=cv2.warpAffine(g1,np.float32([[z,0,540*(1-z)],[0,z,1000*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE);b=cv2.add(b,KALT);[rein(b,e,t) for e in t1];rein(b,pf,t,.35);return b
    def versuch(nr,txt,farbe): return T(f'Versuch {nr}',farbe,txt,y=112,gr=66)
    t2,t3,t4=versuch(1,'Glotzt mich an.',BLUE),versuch(2,'Lächelt. Viel schlimmer.',ROT),versuch(3,'Hübscher als ich.',GREEN)
    def paar(a,b_,te,sch,dur,z1=.10):
        def f(t,_):
            h=dur*.56;n,u=(a,t) if t<h else (b_,t-h);p=u/h;s=.94 if n[1]=='f' else .96;b=bild(n,s+z1*p,sch,dy=70);[rein(b,e,t) for e in te];return b
        return f
    s2=paar('1m','1f',t2,KALT,DUR[2],.16);s3=paar('2f','2m',t3,ROTL,DUR[3],.18);s4=paar('3m','3f',t4,WARM,DUR[4])
    t5=T(None,ORANGE,'Also habe ich das Gesicht\neinfach gelöscht.',y=130,gr=70)
    def s5(t,_):
        a,c=bild('3m',.96,WARM,dy=70),bild('4m',.96,KALT,dy=70);p=weich((t-.35)/1.25);yk=int(430+1010*p)
        b=c.copy();b[yk:]=a[yk:]
        if 0<p<1:
            g=np.exp(-((np.arange(H)-yk)/16.)**2);g2=np.exp(-((np.arange(H)-yk)/60.)**2)*.35;q=((g+g2).clip(0,1)[:,None,None]*np.array([150,215,255.])*np.exp(-((np.arange(W)-540)/430.)**4)[None,:,None]).astype(np.uint8);b=cv2.add(b,q)
        [rein(b,e,t) for e in t5];return b
    K=np.asarray(Image.open(O+'karte.png').convert('RGB').resize((W,H),Image.LANCZOS));Q=json.load(open(O+'pos.json'));l1=schild(1392,'Das hast du trainiert',GREEN,54);l2=schild(1392,'Und das nicht',ORANGE,54);x,y,w,h=Q['low'];ring=neu();ImageDraw.Draw(ring).rounded_rectangle((40,1466,1040,1738),26,outline=ORANGE+(255,),width=9);ring=Ebene(ring)
    def s6(t,_):
        z=1+.03*ease(t/1.6);b=cv2.warpAffine(K,np.float32([[z,0,540*(1-z)],[0,z,1600*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
        if .7<t<=2.45: rein(b,l1,t,.7)
        if t>2.45: rein(b,l2,t,2.45);rein(b,ring,t,2.45)
        return b
    # Auswahl
    G=np.full((H,W,3),(16,17,20),np.uint8);nam=[];P=[(40,430),(550,430),(40,1100),(550,1100)]
    for (x,y),n,s,c in zip(P,('1m','2m','3m','4m'),('1','2','3','Ohne'),(BLUE,ROT,GREEN,ORANGE)):
        k=kopf[n][70:930,150:810];k=cv2.resize(k,(490,638),interpolation=cv2.INTER_AREA);m=Image.new('L',(490,638),0);ImageDraw.Draw(m).rounded_rectangle((0,0,489,637),40,fill=255);m=cv2.merge([np.asarray(m)]*3);z=G[y:y+638,x:x+490];z[:]=cv2.add(cv2.multiply(z,cv2.bitwise_not(m),scale=1/255),cv2.multiply(k,m,scale=1/255))
        e=neu();d=ImageDraw.Draw(e);f=font('Bold',62);b_=d.textlength(s,font=f)+56;d.rounded_rectangle((x+20,y+20,x+20+max(b_,92),y+112),30,fill=c+(255,));d.text((x+20+max(b_,92)/2,y+66),s,font=f,fill='white',anchor='mm');nam.append(Ebene(e))
    t7=T(None,ORANGE,'Welchen nimmst du?','Schreib 1, 2, 3 oder „ohne“',y=120,gr=78)
    def s7(t,_):
        b=G.copy();[rein(b,e,t) for e in t7];[rein(b,e,t,.15+.38*i) for i,e in enumerate(nam)];return b
    ic=Image.open(MED+'icon.png').convert('RGBA').resize((230,230),Image.LANCZOS);m=Image.new('L',(920,920),0);ImageDraw.Draw(m).rounded_rectangle((0,0,919,919),208,fill=255);ic.putalpha(m.resize((230,230),Image.LANCZOS));i1=neu();i1.alpha_composite(ic,((W-230)//2,600));i1=Ebene(i1)
    e2=neu();d=ImageDraw.Draw(e2);y=zeilen(d,890,'Trainingstagebuch',font('Bold',88),(255,255,255,255));y=zeilen(d,y+22,'meintrainingstagebuch.com',font('Bold',50),(150,198,255,255));zeilen(d,y+14,'Kostenlos starten · kein Abo\nMuskelkarte 7 Tage gratis testen',font('Medium',42),(225,230,238,255));e2=Ebene(e2)
    qu=neu();d=ImageDraw.Draw(qu);f=font('Medium',21)
    for i,tt in enumerate(('Körpermodell: BodyParts3D © DBCLS, CC BY 4.0, bearbeitet','Köpfe: ICT-FaceKit © USC ICT (MIT), MakeHuman (CC0)')): d.text((W/2,H-78+i*30),tt,font=f,fill=(255,255,255,170),anchor='mm')
    qu=Ebene(qu)
    def s8(t,_):
        b=cv2.convertScaleAbs(bild('4m',1.0+.03*t,KALT,dy=70),alpha=.32);e=ease(t/.3);i1.auf(b,e,(1-e)*24);e=ease((t-.1)/.3);e2.auf(b,e,(1-e)*30);qu.auf(b);return b
    return [s0,s1,s2,s3,s4,s5,s6,s7,s8]
XF={6:.18,8:.2}
def frame(SZ,n):
    t=n/FPS;i=max(k for k in range(len(DUR)) if ST[k]<=t+1e-6);u=t-ST[i];b=SZ[i](u,t);x=XF.get(i+1,0)
    if x and u>DUR[i]-x: b=misch(b,SZ[i+1](0,t),(u-(DUR[i]-x))/x)
    return b
if __name__=='__main__':
    SZ=baue();print([round(x,2) for x in ST],N)
    if len(sys.argv)>1:
        o=Image.new('RGB',(8*276,2*494))
        for j,T_ in enumerate((0,1.9,ST[1]+1.5,ST[2]+.8,ST[2]+2.2,ST[3]+.8,ST[3]+2.2,ST[4]+.8,ST[4]+2.2,ST[5]+.9,ST[5]+2.1,ST[6]+1.4,ST[6]+3.4,ST[7]+.6,ST[7]+2.2,ST[8]+1.)): o.paste(Image.fromarray(frame(SZ,round(T_*FPS))).resize((274,488),Image.LANCZOS),(j%8*276,j//8*494))
        o.save('/tmp/shots/st27.png');sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',O+'stumm.mp4'],stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(np.ascontiguousarray(frame(SZ,n)).tobytes())
    p.stdin.close();print('fertig',N/FPS,p.wait());json.dump(START,open(O+'start.json','w'))
