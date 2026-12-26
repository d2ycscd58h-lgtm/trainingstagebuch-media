"""Muskelfigur aus jedem Winkel (Grad: 0 vorne, 180 hinten). dreh.bild(winkel, F, g) -> RGBA in 1080x1920"""
import render as R
R.S=1.36
R.W=int(700*R.S);R.H=int(1745*R.S)
import numpy as np,cv2,ctypes
from render import lib,M,P,GI
from teile import G
S,W,H=R.S,R.W,R.H
import karte;karte.S=S
from karte import licht,fuell,gb,NAMES,IDS,TR_MID
from koerper import form,haut,normalen,haar,sm
from probe import farbe,CA
num=lambda *q:[i for i,t in enumerate(NAMES) if t in q]
def netze(g):
    T=[]
    for k,(gr,i,v,n,f) in enumerate(M):
        o=v
        if gr=='_haut':
            v=haut(v,i).copy();x,y,z=v.T;ax=np.abs(x);lim=np.interp(z,[676,790,840,885],[-92,-94,-118,-150])-60*np.clip(ax/46,0,1)**4;m=(ax<46)&(z>676)&(z<885);v[m,1]=np.maximum(y,lim)[m]
        if gr=='abs': v=v.copy();v[:,0]-=np.sign(v[:,0])*np.minimum(4,np.abs(v[:,0]));v[:,1]-=3
        if gr=='lowback':
            v=v.copy();b=np.interp(v[:,2],[870,900,960,1030,1100,1150],[20,46,52,42,24,0]);v[(np.abs(v[:,0])<b)&(v[:,2]>872),1]+=12
        o=v;v=form(g,v);nn=normalen(v,f);nn*=np.sign((normalen(M[k][2],f)*n).sum())
        T.append((k+1,gr,v.astype(np.float32),nn,f,o.astype(np.float32)))
    return T
C={}
def ras(T,w):
    c,s=np.cos(np.radians(w)),np.sin(np.radians(w));Z=np.full((H,W),-1e9,np.float32);I=np.zeros((H,W),np.int32);N=np.zeros((H,W,3),np.float32);Z2,I2,O=Z.copy(),I.copy(),N.copy()
    for k,gr,v,n,f,o in T:
        x,y=v[:,0],v[:,1]+75;X=x*c+y*s;Y=-x*s+y*c
        q=np.ascontiguousarray(np.stack([(X+350)*S,(1705-v[:,2])*S,-Y],1).astype(np.float32));m=np.ascontiguousarray(np.stack([n[:,0]*c+n[:,1]*s,-n[:,2],-(-n[:,0]*s+n[:,1]*c)],1).astype(np.float32));f=np.ascontiguousarray(f);o=np.ascontiguousarray(o)
        lib.ras(P(q),P(m),P(f),ctypes.c_long(len(f)),k,W,H,P(Z),P(I),P(N));lib.ras(P(q),P(o),P(f),ctypes.c_long(len(f)),k,W,H,P(Z2),P(I2),P(O))
    return Z,I,N,O
def teile(w,g='m'):
    if g not in C:
        a=netze(g);C[g]=([t for t in a if t[1]=='_haut'],[t for t in a if t[1]!='_haut' and IDS[t[0]] not in('FMA13892','FMA13893','FMA13405','FMA13406')],[(1,'h',v,n,f,v) for v,n,f in haar(g)])
    sk,mu,ha=C[g];Zs,Is,Ns,Os=ras(sk,w);Z,I,N,O=ras([t for t in mu if t[1] not in('abs','lowback')],w);Zh,Ih,Nh,Oh=ras(ha,w);v=abs((w+180)%360-180)<90
    zz=O[...,2];xx=O[...,0];
    for q,u,b in(('abs',('obliques','lats','lowback','midback'),45),('lowback',('lats',),30)):
        Zq,Iq,Nq,Oq=ras([t for t in mu if t[1]==q],w);t=(Iq>0)&(np.isin(I,num(*u))|(I==0))&(Zq>Z-b)
        t&=(Oq[...,2]>815) if q=='abs' else (Oq[...,2]>872)&(np.abs(Oq[...,0])<np.interp(Oq[...,2],[870,900,960,1030,1100,1150],[20,46,52,42,24,0]))
        kk=abs((w+180)%360-180)
        if q=='abs' and kk>115 or q=='lowback' and kk<65: t&=False
        Z[t]=Zq[t];I[t]=Iq[t];N[t]=Nq[t];O[t]=Oq[t]
    sch=((np.abs(Os[...,0])<52)&(Os[...,2]>676)&(Os[...,2]<892)&(Os[...,1]<-60)).astype(np.float32)
    if sch.any():
        g0=np.maximum(gb(sch,1.),1e-3);wg=gb((Is>0).astype(np.float32),9*S)[...,None]+1e-3;ng=gb(np.where(Is[...,None]>0,Ns,0),9*S)/wg;sw=np.clip(gb(sch,3*S),0,1)[...,None];Ns=Ns*(1-sw)+ng*sw;Zs=np.where(sch>0,fuell(Zs,Is>0,9*S),Zs)
    ax=np.abs(xx);zz=O[...,2];xx=O[...,0];ax=np.abs(xx);oben=np.isin(I,num('abs','lowback'))
    fern=('lats','lowback','midback','rdelt') if v else ('chest','fdelt','_schien','_hals')
    d=Zs-Z;I[(d>34)&np.isin(I,num(*fern))&~oben]=0;I[(d>66)&~oben]=0
    k=abs((w+180)%360-180)
    if k<50: I[np.isin(I,num('glutes'))]=0
    if k<50 or k>130:
        for _ in range(2): m=I>0;I[((fuell(Z,m,9*S)-Z>13)|(fuell(Z,m,22*S)-Z>30))&~oben&(ax<165)&(zz>500)]=0
    n,lab,st,_=cv2.connectedComponentsWithStats((I>0).astype(np.uint8));kl=st[:,4]<300;kl[0]=False;I[kl[lab]]=0
    arm=np.isin(I,num('forearms'));hg=np.interp(ax,[190,300],[835,880]);A=np.where(arm,np.clip((zz-hg+4)/42,0,1),np.clip((zz-113)/45,0,1))
    A*=np.clip((np.interp(O[...,1],[-110,-60,-10],[1416,1445,1484])-zz)/26,0,1);I[(Is==0)|(A<=0)]=0
    hm=(Ih>0)&(Zh>=Zs-1);vor=-Oh[...,1];hl=np.interp(vor,[-60,-20,40,75,110,140],[1476,1490,1538,1552,1578,1588])+9*np.exp(-((np.abs(Oh[...,0])-40)/13)**2)*(vor>60);h_=np.where(Oh[...,2]>1625,1,np.clip((Oh[...,2]-hl)/9,0,1))*hm
    ko=(zz*0+(1705-np.arange(H)/S)[:,None]>1425)[...,None];Ns=np.where(ko,gb(Ns,1.3*S),Ns)
    ls,ss=licht(Zs,Is,Ns,0,.8)
    if sch.any(): q=np.clip(gb(sch,3*S),0,1);ls=ls*(1-q)+np.maximum(ls,.6)*q
    n,lab,st,_=cv2.connectedComponentsWithStats((~((Is>0)|hm)).astype(np.uint8));kl=st[:,4]<2500;kl[0]=False;loch=kl[lab];ls=np.where(loch,.5,ls);Is=np.where(loch,1,Is)
    lm,sp=licht(Z,I,N);lh,sh=licht(np.where(hm,Zh,-1e9),hm.astype(np.int32),Nh,0,.7)
    grund=np.array([116,113,110.])*ls[...,None]+255*ss[...,None]*.25;hk=gb(h_.astype(np.float32),.8)[...,None];haarb=np.array([66,60,56.])*(.25+lh[...,None])+255*sh[...,None]*.35
    return dict(I=I,grund=grund,lm=lm,sm=sp,k=(gb((I>0).astype(np.float32),.7)*A.astype(np.float32))[...,None],hk=hk,haar=haarb,fig=gb(((Is>0)|hm).astype(np.float32),.6)[...,None])
def male(a,F):
    c=np.zeros((len(NAMES),3))
    for i,g in enumerate(NAMES):
        if i==0: continue
        if IDS[i] in TR_MID: g='midback'
        c[i]=farbe(F[g],CA) if F.get(g) else (np.array([142,138,134.])*(1.22 if g in('_sehne','_knie') else 1))
    mu=c[a['I']]*(.12+1.02*a['lm'][...,None])+255*a['sm'][...,None]*.7;k=a['k'];im=a['grund']*(1-k)+np.where(a['I'][...,None]>0,mu,a['grund'])*k
    im=im*(1-a['hk'])+a['haar']*a['hk'];return np.dstack([np.clip(im,0,255)*a['fig'],a['fig']*255]).astype(np.float32)   # vormultipliziert
def gruppe(a):
    n=['']+[('midback' if IDS[i] in TR_MID else NAMES[i]) for i in range(1,len(NAMES))];return np.array(n)[a['I']]
if __name__=='__main__':
    import time;t=time.time();F={'chest':10,'fdelt':9,'biceps':10,'abs':8,'sdelt':8,'triceps':5}
    o=[]
    for w in(0,45,90,135,180,250): r=male(teile(w),F);o.append(cv2.resize(r[...,:3][...,::-1]+27*(1-r[...,3:]/255),None,fx=.32,fy=.32,interpolation=cv2.INTER_AREA));print(w,round(time.time()-t,1))
    cv2.imwrite('dreh.png',np.clip(np.hstack(o),0,255).astype(np.uint8))
