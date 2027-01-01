"""Erklärvideo für die Einstellungen der App. Aufruf: film.py de|en [Zeiten für Probebilder]"""
import sys,json,subprocess,os,glob,numpy as np,soundfile as sf
from math import gcd
from concurrent.futures import ProcessPoolExecutor
from scipy.signal import resample_poly
from PIL import Image,ImageDraw,ImageFont
L=sys.argv[1];en=L=='en';O=f'b_{L}/';W,H=720,1280;AW,AH=632,1011;AX,AY=44,246;S=AW/390;FPS=30
J=json.load(open(L+'.json'));M=json.load(open(O+'m.json'));BL=(57,135,229);BG=(18,18,17)
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',s);FC=F(35);FP=F(19)
# je Abschnitt: (Bild, Anteil an der Dauer)
P=[[('home',1)],[('kachel',.3),('ex',.7)],[('saetze',1)],[('pause0',.25),('pause1',.25),('pause2',.25),('pause3',.25)],[('nr',.32),('art',.68)],[('lr0',.5),('lr1',.5)],[('info',.3),('3d',.7)],[('wt0',.3),('wt1',.7)],[('rout',1)],[('kal0',.25),('kal1',.4),('kal2',.35)],[('verl0',.36),('verl1',.28),('verl2',.36)],[('mm',1)],[('abz',.45),('fr',.55)],[('food',1)],[('set',1)],[('home',1)]]
PRO={7,11,12,13}
T=[t.replace('drei D','3D').replace('three D','3D') for t in J['t']]
seg=[];t=.2
for i,d in enumerate(J['d']):
    n=round(d+(.5 if i<15 else 1.3),3);a=0 if i==0 else t;z=[];u=a;e=t+n
    for s,g in P[i]: z.append((s,u,u+(e-a)*g));u=z[-1][2]
    # Sätze der Beschriftung nach Länge verteilen
    K=[k.strip()+c for k,c in __import__('re').findall(r'([^.?!]+)([.?!])',T[i])];q=[];
    for k in K:
        if q and len(q[-1])<16: q[-1]+=' '+k
        else: q.append(k)
    g=sum(map(len,q));v=a;cs=[]
    for k in q: w=v+(e-a)*len(k)/g;cs.append((k,v,w));v=w
    seg.append(dict(i=i,a=a,e=e,s=t+.02,z=z,c=cs));t=e
DAUER=t;IM={}
def bild(n,u,q):
    if n=='3d':
        k=sorted(glob.glob(f'd3_{L}/*.jpg'));f=k[min(len(k)-1,int(u*30))]
    elif 'seq' in M[n]: N=M[n]['seq'];f=f'{O}{n}_{min(N-1,int(min(1,q*1.12)*(N-1))):03d}.jpg'
    else: f=f'{O}{n}.png'
    if f not in IM:
        if len(IM)>40: IM.clear()
        IM[f]=Image.open(f).convert('RGB').resize((800,1280),Image.LANCZOS)
    return IM[f]
ea=lambda x:1-(1-max(0,min(1,x)))**3
def app(s,t):
    k=max(j for j,z in enumerate(s['z']) if t>=z[1] or j==0);n,a,e=s['z'][k];im=bild(n,t-a,(t-a)/(e-a));m=M.get(n,{});hl=m.get('hl')
    # Gleiches Motiv mit mehreren Bildern (Pause): Zoom läuft durch
    g=[z for z in s['z'] if z[0][:5]==n[:5]] if n.startswith('pause') else [s['z'][k]];a0,e0=g[0][1],g[-1][2]
    z=1+(.13 if hl[2]<300 else .02)*ea((t-a0)/1.1) if hl else 1+.03*(t-a0)/(e0-a0);cx,cy=((hl[0]+hl[2]/2)/390,(hl[1]+hl[3]/2)/624) if hl else (.5,.5)
    w,h=800/z,1280/z;x=(800-w)*min(1,max(0,cx));y=(1280-h)*min(1,max(0,cy));o=im.resize((AW,AH),Image.BICUBIC,box=(x,y,x+w,y+h))
    f=lambda X,Y:((X*800/390-x)*AW/w,(Y*1280/624-y)*AH/h)
    if hl:
        p=ea((t-a0-.15)/.35)
        if p>0:
            x0,y0=f(hl[0]-5,hl[1]-5);x1,y1=f(hl[0]+hl[2]+5,hl[1]+hl[3]+5);b=(max(4,x0),max(4,y0),min(AW-4,x1),min(AH-4,y1));r=min(26,(y1-y0)/2)
            d=Image.new('L',(AW,AH),int(95*p));ImageDraw.Draw(d).rounded_rectangle(b,r,fill=0);o.paste((0,0,0),(0,0),d)
            ov=Image.new('RGBA',(AW,AH));ImageDraw.Draw(ov).rounded_rectangle(b,r,outline=(255,159,10,int(255*p)),width=5);o.paste(ov,(0,0),ov)
    if m.get('tap'):
        q=(t-(e-.62))/.62
        if 0<=q<=1:
            c=m['tap'];X,Y=f(c[0]+c[2]/2,c[1]+c[3]/2);ov=Image.new('RGBA',(AW,AH));d=ImageDraw.Draw(ov);r=34-12*ea(q/.5) if q<.5 else 22+44*ea((q-.5)/.5);al=int(210*min(1,q/.2)) if q<.5 else int(210*(1-ea((q-.5)/.5)))
            d.ellipse((X-r,Y-r,X+r,Y+r),fill=(255,255,255,al));o.paste(ov,(0,0),ov)
    # weicher Wechsel zum nächsten Zustand
    if k and t-a<.16 and not n.startswith('pause'): o=Image.blend(app(s,a-.001),o,(t-a)/.16)
    return o
MS=Image.new('L',(AW*2,AH*2),0);ImageDraw.Draw(MS).rounded_rectangle((0,0,AW*2-1,AH*2-1),72,fill=255);MS=MS.resize((AW,AH),Image.LANCZOS)
def umbruch(d,x,w):
    o=[''];
    for k in x.split():
        if d.textlength((o[-1]+' '+k).strip(),font=FC)>w: o.append(k)
        else: o[-1]=(o[-1]+' '+k).strip()
    if len(o)==2:   # zwei ausgeglichene Zeilen
        K=x.split();o=min(([' '.join(K[:j]),' '.join(K[j:])] for j in range(1,len(K))),key=lambda v:max(d.textlength(q,font=FC) for q in v))
    if len(o)==3:
        K=x.split();N=len(K);o=min(([' '.join(K[:i]),' '.join(K[i:j]),' '.join(K[j:])] for i in range(1,N-1) for j in range(i+1,N)),key=lambda v:max(d.textlength(q,font=FC) for q in v))
    return o
def frame(t):
    k=max(j for j,s in enumerate(seg) if t>=s['a']);s=seg[k];o=app(s,t)
    if k and t-s['a']<.3:
        p=ea((t-s['a'])/.3);v=app(seg[k-1],s['a']-.001);c=Image.new('RGB',(AW,AH),BG);f=int(AW*p);c.paste(v,(-f,0));c.paste(o,(AW-f,0));o=c
    im=Image.new('RGB',(W,H),(10,11,14));im.paste(o,(AX,AY),MS);d=ImageDraw.Draw(im);d.rounded_rectangle((AX-2,AY-2,AX+AW+1,AY+AH+1),38,outline=(62,66,76),width=3)
    for j in range(len(seg)):   # Fortschritt
        b=(W-88-15*6)/16;x=44+j*(b+6);d.rounded_rectangle((x,30,x+b,36),3,fill=(52,55,64));q=(t-seg[j]['a'])/(seg[j]['e']-seg[j]['a'])
        if q>0: d.rounded_rectangle((x,30,x+max(6,b*min(1,q)),36),3,fill=(255,255,255))
    x,a,e=next((c for c in s['c'] if c[1]<=t<c[2]),s['c'][-1]);z=umbruch(d,x,W-96);assert len(z)<=3,x
    p=ea((t-a)/.2);y=138-len(z)*24+(1-p)*10
    for q in z: d.text((W/2,y),q,font=FC,fill=tuple(int(10+245*p) for _ in '123'),anchor='mt');y+=48
    if s['i'] in PRO: d.rounded_rectangle((W/2-38,AY-17,W/2+38,AY+17),17,fill=BL);d.text((W/2,AY),'Pro',font=FP,fill='white',anchor='mm')
    return im
def teil(a):
    i,f0,f1=a;o=f'teil_{L}_{i}.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','25','-preset','medium','-threads','1','-g','60','t_'+o],stdin=subprocess.PIPE)
    for f in range(f0,f1): p.stdin.write(frame(f/FPS).tobytes())
    p.stdin.close();assert p.wait()==0;os.rename('t_'+o,o);return o
if __name__=='__main__':
    if len(sys.argv)>2:
        ts=[float(x) for x in sys.argv[2:]] if sys.argv[2]!='alle' else [z[2]-.35 for s in seg for z in s['z'] if z[0] not in('pause0','pause1','pause3')]
        n=8;sh=Image.new('RGB',(n*300,-(-len(ts)//n)*534))
        for k,x in enumerate(ts): sh.paste(frame(x).resize((297,528),Image.LANCZOS),(k%n*300,k//n*534))
        sh.save(f'probe_{L}.png');print('Dauer',DAUER,len(ts));sys.exit()
    N=int(DAUER*FPS);h=N//2
    with ProcessPoolExecutor(2) as ex: Q=list(ex.map(teil,[(0,0,h),(1,h,N)]))
    open(f'l_{L}.txt','w').write(''.join(f"file '{q}'\n" for q in Q))
    y=np.zeros(int(DAUER*48000),np.float32)
    for s in seg:
        x,sr=sf.read(f"{L}_{s['i']}.wav",dtype='float32');g=gcd(sr,48000);x=resample_poly(x,48000//g,sr//g);x*=.12/np.sqrt((x[np.abs(x)>.01]**2).mean());x[:240]*=np.linspace(0,1,240);x[-960:]*=np.linspace(1,0,960);a=int(s['s']*48000);x=x[:len(y)-a];y[a:a+len(x)]+=x
    sf.write(f't_{L}.wav',y,48000)
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i',f'l_{L}.txt','-i',f't_{L}.wav','-map','0:v','-map','1:a','-c:v','copy','-af','highpass=f=75,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-15:TP=-1.5:LRA=7','-ar','48000','-c:a','aac','-b:a','96k','-ac','1','-movflags','+faststart',f'rundgang_{L}.mp4'],check=True);print('fertig',DAUER)
