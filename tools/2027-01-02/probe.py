from film import *
from PIL import Image
Z=[float(x) for x in sys.argv[1].split(',')]
def f(g):
    I=[]
    for t in Z:
        g.evaluate('t=>setze(t)',t);g.screenshot(path='/tmp/x.jpg',type='jpeg',quality=90);I.append(Image.open('/tmp/x.jpg').copy().resize((432,768)))
    k=6;s=Image.new('RGB',(k*440,-(-len(I)//k)*776),'white')
    for i,x in enumerate(I): s.paste(x,(i%k*440,i//k*776))
    s.save('/tmp/p.png')
seite(f,8931)
