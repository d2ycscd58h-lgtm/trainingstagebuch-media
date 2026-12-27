import numpy as np,soundfile as sf,json,re,difflib,sys
from kand import piper,st,sup,hoer,r16
from akzent import lang
T=['Zwischen den Jahren weiß keiner, welcher Tag heute ist.', 'Montag? Donnerstag? Oder schon wieder Plätzchentag?', 'Und wann war eigentlich der letzte Beintag?', 'Dein Trainingstagebuch weiß es.', 'Das ist schon neun Tage her. Autsch!', 'Sechzig Kilo bei den Kniebeugen. Heute eine Wiederholung mehr.', 'Schick das jemandem, der auch nicht weiß, welcher Tag ist.']
N=lambda s:re.sub(r'[^a-zäöüß ]','',s.lower()).split()
s=st();P=[piper('vits-piper-de_DE-thorsten-high',noise_scale=a,noise_scale_w=b,length_scale=c) for a,b,c in((.55,.7,1.06),(.667,.8,1.02),(.4,.6,1.08),(.6,.9,1.1))]
B={}
for name,gen in(('thorsten',lambda t,k:(lambda a:(np.array(a.samples,np.float32),a.sample_rate))(P[k].generate(t,sid=0,speed=1.0))),('super5',lambda t,k:sup(s,t,5,[1.05,1.1,1.0,1.12][k],[10,14,12,16][k]))):
    B[name]=[]
    for i,t in enumerate(T):
        best=None
        for k in range(4):
            x,sr=gen(t,k);q=np.where(np.abs(x)>.006*np.abs(x).max())[0];x=x[max(0,q[0]-int(.02*sr)):q[-1]+int(.13*sr)]
            h=hoer(x,sr);r=difflib.SequenceMatcher(None,N(t),N(h)).ratio();d=lang(r16(x,sr))[0];w=r*.6+d*.4
            if best is None or w>best[0]: best=(w,r,d,x,sr,h)
        w,r,d,x,sr,h=best;sf.write(f'../s27b/v_{name}_{i}.wav',x,sr);B[name].append(round(len(x)/sr,3));print(name,i,'Text',round(r,2),'deutsch',round(float(d),2),round(len(x)/sr,2),'s',h)
json.dump(B,open('../s27b/dauer.json','w'));print({k:round(sum(v),1) for k,v in B.items()})
