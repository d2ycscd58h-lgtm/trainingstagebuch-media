import json
L=json.load(open('/home/claude/work/j2/dauer.json'))
s1=.1+L[0]+.2
n=[s1+L[1]+.25,L[2]+.38,L[3]+.5,2.3,L[4]+.08-2.3+1.5,L[5]+.45,L[6]+.35,2.2]
ST=[0]
for x in n: ST.append(round(ST[-1]+x,3))
START=[.1,s1,ST[1]+.08,ST[2]+.08,ST[3]+.08,ST[5]+.1,ST[6]+.1]
M=dict(s1=s1,w=1.72,r=[.15,.72,1.36],kr=.55,tp=1.55,se=.5,an=1.15,ko=1.8)
if __name__=='__main__': print(ST,START)
