import json
L=json.load(open('/home/claude/work/j1v/dauer.json'))
d=[{'n':L[0]+.4},{'n':L[1]+.45,'b':L[1]-.62},{'n':L[2]+.5},{'n':L[3]+.5,'z':[1.15,2.3]},{'n':max(3.0,L[4]+1.1)},{'n':L[5]+.4},{'n':L[6]+.45},{'n':2.0}]
st=[0]
for x in d: st.append(round(st[-1]+x['n'],3))
START=[st[i]+(.1 if i==0 else .08) for i in range(7)];PLAN={'d':d,'st':st}
if __name__=='__main__': print(st,d)
