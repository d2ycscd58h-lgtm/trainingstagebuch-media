import numpy as np,soundfile as sf,json,re,difflib,sys
from kand import piper,st,sup,hoer,r16
from akzent import lang
T=['Dieses Lächeln verfolgt mich seit gestern.', 'Ich wollte nur, dass die Figur in meiner App menschlicher aussieht.', 'Versuch eins: glotzt mich einfach nur an.', 'Versuch zwei: lächelt jetzt. Viel schlimmer.', 'Versuch drei: ist auf einmal hübscher als ich.', 'Also habe ich das Gesicht einfach gelöscht.', 'Denn wichtig ist nur, welche Muskeln du trainierst. Und welche nicht.', 'Eins, zwei, drei oder ganz ohne? Schreib es in die Kommentare.']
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
        w,r,d,x,sr,h=best;sf.write(f'../s27/v_{name}_{i}.wav',x,sr);B[name].append(round(len(x)/sr,3));print(name,i,'Text',round(r,2),'deutsch',round(float(d),2),round(len(x)/sr,2),'s',h)
json.dump(B,open('../s27/dauer.json','w'));print({k:round(sum(v),1) for k,v in B.items()})
