"""Legt die Sätze an ihre Szenen und mischt sie unter das stumme Video"""
import json,subprocess,numpy as np,soundfile as sf
from math import gcd
from scipy.signal import resample_poly
O='/home/claude/work/s26/';T='/home/claude/work/tts/';st=json.load(open(O+'start.json'))
for stimme,name in(('super5','Stimme A'),('thorsten','Stimme B')):
    y=np.zeros(int(23*48000),np.float32)
    for i,s in enumerate(st):
        x,sr=sf.read(f'{T}v_{stimme}_{i}.wav',dtype='float32');k=gcd(sr,48000);x=resample_poly(x,48000//k,sr//k);x*=.12/np.sqrt((x[np.abs(x)>.01]**2).mean());f=240;x[:f]*=np.linspace(0,1,f);x[-960:]*=np.linspace(1,0,960);a=int(s*48000);y[a:a+len(x)]+=x
    sf.write(O+'t.wav',y,48000);out=f'/home/claude/work/2026-12-26-muskelkarte {name}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-i',O+'stumm.mp4','-i',O+'t.wav','-map','0:v','-map','1:a','-c:v','copy','-af','highpass=f=75,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-15:TP=-1.5:LRA=7','-ar','48000','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],check=True);print(out)
