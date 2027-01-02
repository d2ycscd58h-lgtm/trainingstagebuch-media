import subprocess,numpy as np,soundfile as sf
from math import gcd
from scipy.signal import resample_poly
from plan import ST,START
y=np.zeros(int(ST[-1]*48000),np.float32)
for i,s in enumerate(START):
    x,sr=sf.read(f'v_{i}.wav',dtype='float32');k=gcd(sr,48000);x=resample_poly(x,48000//k,sr//k);x*=.12/np.sqrt((x[np.abs(x)>.01]**2).mean());x[:240]*=np.linspace(0,1,240);x[-960:]*=np.linspace(1,0,960);a=int(s*48000);y[a:a+len(x)]+=x
sf.write('t.wav',y,48000);open('l.txt','w').write("file 'a.mp4'\nfile 'b.mp4'\nfile 'c.mp4'\nfile 'd.mp4'\n")
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i','l.txt','-c','copy','stumm.mp4'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','stumm.mp4','-i','t.wav','-map','0:v','-map','1:a','-c:v','copy','-af','highpass=f=75,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-15:TP=-1.5:LRA=7','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart','/home/claude/work/2027-01-02-bald-als-app.mp4'],check=True)
