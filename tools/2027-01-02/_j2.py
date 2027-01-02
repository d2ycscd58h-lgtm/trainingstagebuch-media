import numpy as np,soundfile as sf,json,re,difflib
from kand import st,sup,hoer,r16
from akzent import lang
T=['Handy gesperrt. Und dein Training läuft trotzdem weiter!', 'Pause, Übung und nächster Satz stehen direkt auf dem Sperrbildschirm.', 'Auf dem Startbildschirm siehst du, was heute dran ist.', 'Deine Sätze trägst du einfach auf der Uhr ein.', 'Du kennst ein Gerät nicht? Mach ein Foto, und der K I Trainer erklärt es dir.', 'Das alles kommt bald als App!', 'Welche Funktion fehlt dir noch? Schreib sie in die Kommentare.']
Z={'5':'fünf','4':'vier','3':'drei','2':'zwei','1':'eins','100':'hundert'}
N=lambda s:(lambda q:re.sub(r'[^a-zäöüß ]','',re.sub(r'\d+',lambda m:Z.get(m[0],m[0]),q.lower())))(re.sub(r'\bKI\b[ -]?','k i ',s))
s=st();L=[]
for i,t in enumerate(T):
    b=None
    for k in range(6):
        x,sr=sup(s,t,5,[1.05,1.1,1.0][k%3],[12,16][k//3]);q=np.where(np.abs(x)>.006*np.abs(x).max())[0];x=x[max(0,q[0]-int(.02*sr)):q[-1]+int(.13*sr)]
        h=hoer(x,sr);r=difflib.SequenceMatcher(None,N(t),N(h)).ratio();d=lang(r16(x,sr))[0] if len(t)>9 else 1;w=r*.7+d*.3
        if b is None or w>b[0]+.001: b=(w,r,d,x,sr,h)
        if r==1 and d>.97 and k>=2: break
    w,r,d,x,sr,h=b;sf.write(f'../j2/v_{i}.wav',x,sr);L.append(round(len(x)/sr,3));print(i,round(r,2),round(float(d),2),L[-1],h,flush=True)
json.dump(L,open('../j2/dauer.json','w'));print(sum(L))
