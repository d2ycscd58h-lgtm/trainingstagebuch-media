import sys;from film import *;from plan import PLAN
T=[float(x) for x in sys.argv[2].split(',')]
def f(g):
    g.evaluate("p=>plan(p)",PLAN);o=[cv2.resize(bild(g.evaluate("t=>bildT(t)",t)),(360,640),interpolation=cv2.INTER_AREA) for t in T];n=7;o+=[o[0]*0]*(-len(o)%n);cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+n]) for i in range(0,len(o),n)]))
seite(f,8891)
