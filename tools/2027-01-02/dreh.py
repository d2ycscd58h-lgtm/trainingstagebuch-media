from film import *
a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
def f(g):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','18','-preset','veryfast','-threads','1',out+'.t.mp4'],stdin=subprocess.PIPE)
    for i in range(a,b):
        g.evaluate('t=>setze(t)',i/30);p.stdin.write(g.screenshot(type='jpeg',quality=92))
    p.stdin.close();assert p.wait()==0;os.rename(out+'.t.mp4',out);print('fertig',out)
seite(f,8940+a%50)
