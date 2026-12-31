import numpy as np,soundfile as sf,json,re,difflib
from kand import st,sup,hoer,r16
from akzent import lang
T=['Die letzte Wiederholung in diesem Jahr.','Fünf!','Vier!','Drei!','Zwei!','Eins!','Guten Rutsch ins neue Jahr!','Und im neuen Jahr siehst du genau, welcher Muskel arbeitet.','Bei über hundert Übungen, direkt in der App.','Schick das deinem Trainingspartner. Auf ein starkes neues Jahr!']
Z={'5':'fünf','4':'vier','3':'drei','2':'zwei','1':'eins','100':'hundert'}
N=lambda s:re.sub(r'[^a-zäöüß ]','',re.sub(r'\d+',lambda m:Z.get(m[0],m[0]),s.lower()))
s=st();L=[]
for i,t in enumerate(T):
    b=None
    for k in range(6):
        x,sr=sup(s,t,5,[1.05,1.1,1.0][k%3],[12,16][k//3]);q=np.where(np.abs(x)>.006*np.abs(x).max())[0];x=x[max(0,q[0]-int(.02*sr)):q[-1]+int(.13*sr)]
        h=hoer(x,sr);r=difflib.SequenceMatcher(None,N(t),N(h)).ratio();d=lang(r16(x,sr))[0] if len(t)>9 else 1;w=r*.7+d*.3
        if b is None or w>b[0]+.001: b=(w,r,d,x,sr,h)
        if r==1 and d>.97 and k>=2: break
    w,r,d,x,sr,h=b;sf.write(f'../s31/v_{i}.wav',x,sr);L.append(round(len(x)/sr,3));print(i,round(r,2),round(float(d),2),L[-1],h,flush=True)
json.dump(L,open('../s31/dauer.json','w'));print(sum(L))
