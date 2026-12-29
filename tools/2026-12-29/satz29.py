import numpy as np,soundfile as sf,json,re,difflib
from kand import st,sup,hoer,r16
from akzent import lang
T=['Du spürst beim Bankdrücken nur die Schultern?','Dann stehen deine Ellbogen vielleicht zu weit außen.','Schulterblätter zusammen. Ellbogen auf fünfundvierzig Grad.','Und jetzt arbeitet deine Brust.','In der App siehst du das von allen Seiten.','Bei über hundert Übungen. Sogar beim Laufband.','Schick das jemandem, der immer nur die Schultern spürt.']
N=lambda s:re.sub(r'[^a-zäöüß ]','',s.lower().replace('45°','fünfundvierzig grad').replace('45','fünfundvierzig').replace('100','hundert'))
s=st();L=[]
for i,t in enumerate(T):
    b=None
    for k in range(7):
        x,sr=sup(s,t,5,[1.05,1.1,1.0,1.08][k%4],[12,16][k//4]);q=np.where(np.abs(x)>.006*np.abs(x).max())[0];x=x[max(0,q[0]-int(.02*sr)):q[-1]+int(.13*sr)]
        h=hoer(x,sr);r=difflib.SequenceMatcher(None,N(t),N(h)).ratio();d=lang(r16(x,sr))[0];w=r*.7+d*.3
        if b is None or w>b[0]: b=(w,r,d,x,sr,h)
    w,r,d,x,sr,h=b;sf.write(f'../s29/v_{i}.wav',x,sr);L.append(round(len(x)/sr,3));print(i,round(r,2),round(float(d),2),L[-1],h,flush=True)
json.dump(L,open('../s29/dauer.json','w'));print(sum(L))
