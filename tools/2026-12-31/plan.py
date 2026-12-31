import json,numpy as np,soundfile as sf
W='/home/claude/work/s31/';L=json.load(open(W+'dauer.json'));K=.86
def luecke(i):
    x,sr=sf.read(f'{W}v_{i}.wav');n=int(.01*sr);e=np.array([np.sqrt((x[j:j+n]**2).mean()) for j in range(0,len(x)-n,n)]);s=e<.06*e.max();b=(0,0);a=None
    for j,q in enumerate(s):
        if q and a is None:a=j
        if not q and a is not None:
            if .15*len(s)<a and j-a>b[0]: b=(j-a,j)
            a=None
    return b[1]*.01,b[0]*.01
d=[{'n':L[0]+.36},{'n':5*K,'k':K},{'n':max(3.1,L[6]+1.5)},{'n':L[7]+.4},{'n':L[8]+.45},{'n':L[9]+.45,'b':luecke(9)[0]+.02},{'n':1.9}]
z=d[4]['n']/4;d[4]['z']=[round(z*i,3) for i in range(4)]
st=[0]
for x in d: st.append(round(st[-1]+x['n'],3))
START=[.08]+[round(st[1]+K*i+.03,3) for i in range(5)]+[st[2]+.3,st[3]+.08,st[4]+.05,st[5]+.08];PLAN={'d':d,'st':st}
if __name__=='__main__': print(st,START,d,'App-Bilder',round(d[3]['n']*30)+8)
