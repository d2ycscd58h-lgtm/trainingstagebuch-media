import sys;from film import *;from plan import PLAN,START
import json,os
a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
def f(g):
    g.evaluate("p=>plan(p)",PLAN);p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','18','-preset','veryfast','-threads','1',out+'.t.mp4'],stdin=subprocess.PIPE)
    for i in range(a,b):
        p.stdin.write(base64.b64decode(g.evaluate("t=>bildT(t)",i/30).split(',')[1]))
        if i%50==0: print(i,flush=True)
    p.stdin.close();assert p.wait()==0;os.rename(out+'.t.mp4',out);print('fertig',flush=True)
seite(f,8900+a%89)
