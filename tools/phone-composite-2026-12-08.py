# Setzt einen App-Screenshot perspektivisch auf das Handydisplay im Foto p_phone.jpg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
SRC='/home/claude/trainingstagebuch-media/incoming/p_phone.jpg'
SHOT='/home/claude/work/s8/t0.png'
OUT='/home/claude/trainingstagebuch-media/incoming/p_phone_app.jpg'
im=Image.open(SRC).convert('RGB'); W,H=im.size
# Displayecken oben (gemessen) und Kantenrichtungen links/rechts (leichte Perspektive)
TL=np.array([124,908.]); TR=np.array([524,447.])
dL=np.array([0.77,0.638]); dL/=np.linalg.norm(dL); dR=np.array([0.799,0.602]); dR/=np.linalg.norm(dR)
hlen=1290; BL=TL+dL*hlen; BR=TR+dR*hlen; down=(dL+dR)/np.linalg.norm(dL+dR)
# Bildschirm-Inhalt: Statusleiste + Screenshot
cw,ch=1080,int(1080*2.167); scr=Image.new('RGB',(cw,ch),(17,17,19)); d=ImageDraw.Draw(scr)
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
try: f=ImageFont.truetype('/home/claude/trainingstagebuch-media/tools/fonts/Inter-SemiBold.ttf',46)
except Exception: f=ImageFont.truetype(F,42)
d.text((110,62),'18:05',font=f,fill=(240,240,240))
d.rounded_rectangle((900,70,980,108),radius=10,outline=(230,230,230),width=4); d.rectangle((906,76,960,102),fill=(230,230,230))
shot=Image.open(SHOT).convert('RGB'); scr.paste(shot,(0,150))
scr=ImageEnhance.Brightness(scr).enhance(0.93)
# Perspektive: Ausgabe-Koordinaten -> Eingabe (Screenshot)
def coeffs(dst, src):
    A=[];B=[]
    for (x,y),(u,v) in zip(dst,src):
        A.append([x,y,1,0,0,0,-u*x,-u*y]); B.append(u)
        A.append([0,0,0,x,y,1,-v*x,-v*y]); B.append(v)
    return np.linalg.solve(np.array(A,float),np.array(B,float)).tolist()
dst=[tuple(TL),tuple(TR),tuple(BR),tuple(BL)]; src=[(0,0),(cw,0),(cw,ch),(0,ch)]
warp=scr.transform((W,H),Image.PERSPECTIVE,coeffs(dst,src),Image.BICUBIC)
# Maske: Display-Viereck mit runden Ecken, ohne Hantelscheibe, ohne Dynamic Island
S=4; m=Image.new('L',(W*S//S,H),0)
poly=Image.new('L',(cw,ch),0); ImageDraw.Draw(poly).rounded_rectangle((0,0,cw-1,ch-1),radius=150,fill=255)
m=poly.transform((W,H),Image.PERSPECTIVE,coeffs(dst,src),Image.BILINEAR)
# Hantelscheibe als Kreis durch drei Randpunkte
P=np.array([[530,1282],[1120,1012],[1598,957]],float)
a=2*(P[1]-P[0]); b=2*(P[2]-P[0]); c1=P[1]@P[1]-P[0]@P[0]; c2=P[2]@P[2]-P[0]@P[0]
cx,cy=np.linalg.solve(np.array([a,b]),np.array([c1,c2])); r=np.linalg.norm(P[0]-[cx,cy])
pm=Image.new('L',(W,H),255); ImageDraw.Draw(pm).ellipse((cx-r+6,cy-r+6,cx+r-6,cy+r-6),fill=0)
m=Image.composite(m,Image.new('L',(W,H),0),pm)
# Dynamic Island aus dem Original behalten
isl=Image.new('L',(cw,ch),0); ImageDraw.Draw(isl).rounded_rectangle((cw/2-190,28,cw/2+190,128),radius=50,fill=255)
isl=isl.transform((W,H),Image.PERSPECTIVE,coeffs(dst,src),Image.BILINEAR)
m=Image.composite(Image.new('L',(W,H),0),m,isl).filter(ImageFilter.GaussianBlur(1.2))
# Reste des alten Bildschirms (grelles Grün) am Rand der Hantelscheibe abdunkeln
a=np.array(im).astype(int); lime=(a[...,1]>150)&(a[...,1]-a[...,2]>90)&(a[...,0]<235)
qm=np.array(poly.transform((W,H),Image.PERSPECTIVE,coeffs(dst,src),Image.BILINEAR).filter(ImageFilter.MaxFilter(15)))>0
sel=lime&qm; sel=np.array(Image.fromarray((sel*255).astype('uint8')).filter(ImageFilter.MaxFilter(7)))>0
a[sel]=[22,22,24]; im=Image.fromarray(a.astype('uint8'))
out=Image.composite(warp,im,m)
# leichte Spiegelung wie im Original
gl=Image.new('RGB',(W,H),(255,255,255)); gm=Image.new('L',(W,H),0); ImageDraw.Draw(gm).polygon([tuple(TL),tuple(TR),tuple(TR+down*300),tuple(TL+down*300)],fill=18)
gm=Image.composite(gm,Image.new('L',(W,H),0),m); out=Image.composite(gl,out,gm.filter(ImageFilter.GaussianBlur(40)))
# Markenzeichen auf der Hantelscheibe weichzeichnen (® und Schriftzug unten)
for box in [(420,1780,1120,2400)]:
    reg=out.crop(box).filter(ImageFilter.GaussianBlur(28)); mm=Image.new('L',reg.size,0); ImageDraw.Draw(mm).rounded_rectangle((0,0,reg.width-1,reg.height-1),radius=80,fill=255); out.paste(reg,box[:2],mm.filter(ImageFilter.GaussianBlur(20)))
out.save(OUT,quality=93)
print('ok', BL.round(), BR.round(), round(cx),round(cy),round(r))
