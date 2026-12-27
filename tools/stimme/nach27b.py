"""Einzelne Sätze mit mehreren Fassungen und Anläufen nachsprechen, beste behalten"""
src=open('satz27b.py').read();i=src.index("B={}");exec(src[:i])
Z='../s27b/';B=json.load(open(Z+'dauer.json'))
W={('thorsten',1):["Montag? Donnerstag? Oder schon wieder Plätzchentag?","Ist heute Montag? Donnerstag? Oder schon wieder Plätzchentag?"],
 ('thorsten',5):["Kniebeugen mit sechzig Kilo. Heute eine Wiederholung mehr.","Beim letzten Mal waren es sechzig Kilo. Heute eine Wiederholung mehr."],
 ('super5',5):["Beim letzten Mal waren es sechzig Kilo. Heute eine Wiederholung mehr."],
 ('super5',4):["Vor neun Tagen. Autsch!","Das ist neun Tage her. Oh je."],('thorsten',4):["Vor neun Tagen. Autsch!","Das ist neun Tage her. Oh je."],
 ('super5',1):["Montag? Donnerstag? Oder schon wieder Plätzchentag?"]}
zahl=lambda h:h.replace('60','sechzig').replace(' 9 ',' neun ')
for (n,i),TT in W.items():
    for v,t in enumerate(TT):
        b=None
        for k in range(12):
            if n=='thorsten': a=P[k%4].generate(t,sid=0,speed=[1.0,.95,1.03][k//4]);x,sr=np.array(a.samples,np.float32),a.sample_rate
            else: x,sr=sup(s,t,5,[1.05,1.1,1.0,1.12][k%4],[10,14,12][k//4])
            q=np.where(np.abs(x)>.006*np.abs(x).max())[0];x=x[max(0,q[0]-int(.02*sr)):q[-1]+int(.13*sr)];h=zahl(hoer(x,sr));r=difflib.SequenceMatcher(None,N(t),N(h)).ratio();d=lang(r16(x,sr))[0];w=r*.7+d*.3
            if b is None or w>b[0]: b=(w,r,d,x,sr,h)
        w,r,d,x,sr,h=b;sf.write(f'{Z}n_{n}_{i}_{v}.wav',x,sr);print(n,i,v,round(r,2),round(float(d),2),round(len(x)/sr,2),h)
