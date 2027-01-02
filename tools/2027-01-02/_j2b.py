import numpy as np,soundfile as sf,json,difflib,re
from kand import st,sup,hoer,r16
from akzent import lang
s=st();N=lambda q:re.sub(r'[^a-zäöüß ]','',q.lower());R=[]
for t in ['Dein Handy ist gesperrt, und dein Training läuft trotzdem weiter!','Das Handy ist gesperrt. Dein Training läuft trotzdem weiter!']:
    for v in (1.05,1.1,1.0):
        x,sr=sup(s,t,5,v,14);q=np.where(np.abs(x)>.006*np.abs(x).max())[0];x=x[max(0,q[0]-int(.02*sr)):q[-1]+int(.13*sr)];h=hoer(x,sr);r=difflib.SequenceMatcher(None,N(t),N(h)).ratio();d=lang(r16(x,sr))[0];R.append((r*.7+d*.3,x,sr,h));print(round(r,2),round(float(d),2),round(len(x)/sr,2),h,flush=True)
b=max(R,key=lambda z:z[0]);sf.write('../j2/v_0.wav',b[1],b[2]);L=json.load(open('../j2/dauer.json'));L[0]=round(len(b[1])/b[2],3);json.dump(L,open('../j2/dauer.json','w'));print(L,b[3])
