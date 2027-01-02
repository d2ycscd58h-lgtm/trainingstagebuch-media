import numpy as np,soundfile as sf,difflib,re
from kand import st,sup,hoer,r16
from akzent import lang
s=st();N=lambda q:re.sub(r'[^a-zäöüß ]','',q.lower());t='Du kennst ein Gerät nicht? Mach ein Foto, und die App erklärt es dir.';R=[]
for v in (1.05,1.0,.97):
    for n in (12,16):
        x,sr=sup(s,t,5,v,n);q=np.where(np.abs(x)>.006*np.abs(x).max())[0];x=x[max(0,q[0]-int(.02*sr)):q[-1]+int(.13*sr)];h=hoer(x,sr);r=difflib.SequenceMatcher(None,N(t),N(h)).ratio();d=lang(r16(x,sr))[0]
        H=int(.02*sr);e=np.sqrt([np.mean(x[j:j+H]**2) for j in range(0,len(x)-H,H)]);e/=e.max();g=[round(j*.02,2) for j in range(1,len(e)) if e[j]>.05 and e[max(0,j-4):j].max()<.05]
        R.append((r*.7+d*.3,x,sr));print(round(r,2),round(float(d),2),round(len(x)/sr,2),h,g,flush=True)
b=max(R,key=lambda z:z[0]);sf.write('../j2/v_4.wav',b[1],b[2])
