import json,numpy as np,soundfile as sf
L=json.load(open('/home/claude/work/s29/dauer.json'))
def luecke(i):   # längste Pause im Satz: Beginn des zweiten Teils
    x,sr=sf.read(f'/home/claude/work/s29/v_{i}.wav');n=int(.01*sr);e=np.array([np.sqrt((x[j:j+n]**2).mean()) for j in range(0,len(x)-n,n)]);s=e<.06*e.max();b=(0,0);a=None
    for j,q in enumerate(s):
        if q and a is None:a=j
        if not q and a is not None:
            if .15*len(s)<a and j-a>b[0]: b=(j-a,j)
            a=None
    return b[1]*.01,b[0]*.01
GAP=[.22,.3,.55,1.0,.55,.55,.45];VOR=.08
d=[{'n':l+g} for l,g in zip(L,GAP)];d[0]['n']+=VOR;d.append({'n':1.7});b2,_=luecke(2);b5,_=luecke(5)
d[2]['b']=b2+.02
t=b5+.02;d[5]['z']=[0]+[round(t*k/3,3) for k in(1,2)]+[t]
st=[0]
for x in d: st.append(round(st[-1]+x['n'],3))
START=[st[i]+(VOR if i==0 else .05) for i in range(7)];PLAN={'d':d,'st':st}
if __name__=='__main__': print(st,b2,b5,d[5],'App-Bilder',round((d[4]['n'])*30)+8)
