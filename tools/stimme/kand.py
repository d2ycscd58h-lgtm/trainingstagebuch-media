import sherpa_onnx as so,soundfile as sf,numpy as np,onnxruntime as ort,inspect,difflib,re
from math import gcd
from scipy.signal import resample_poly
D='/home/claude/work/tts/';M=D+'vits-piper-de_DE-thorsten-high/';U=D+'sherpa-onnx-supertonic-3-tts-int8-2026-05-11/'
def piper(m,**k):
    n=[f for f in __import__('os').listdir(D+m) if f.endswith('.onnx')][0]
    return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=so.OfflineTtsVitsModelConfig(model=D+m+'/'+n,tokens=D+m+'/tokens.txt',data_dir=D+m+'/espeak-ng-data',**k),num_threads=2)))
def st():
    return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=so.OfflineTtsSupertonicModelConfig(duration_predictor=U+'duration_predictor.int8.onnx',text_encoder=U+'text_encoder.int8.onnx',vector_estimator=U+'vector_estimator.int8.onnx',vocoder=U+'vocoder.int8.onnx',tts_json=U+'tts.json',unicode_indexer=U+'unicode_indexer.bin',voice_style=U+'voice.bin'),num_threads=2)))
def sup(t,text,sid,speed=1.05,steps=12):
    g=so.GenerationConfig();g.sid=sid;g.speed=speed;g.num_steps=steps;g.extra={'lang':'de'};a=t.generate(text,g);return np.array(a.samples,np.float32),a.sample_rate
def r16(x,sr): k=gcd(sr,16000);return resample_poly(x,16000//k,sr//k).astype(np.float32)
W=D+'sherpa-onnx-whisper-small/small-'
asr=so.OfflineRecognizer.from_whisper(encoder=W+'encoder.int8.onnx',decoder=W+'decoder.int8.onnx',tokens=W+'tokens.txt',language='de',num_threads=2)
def hoer(x,sr): s=asr.create_stream();s.accept_waveform(16000,r16(x,sr));asr.decode_stream(s);return s.result.text.strip()
if __name__=='__main__':
    T='Von vorne sieht dein Training richtig gut aus. Und jetzt dreh dich mal um. Rücken, Po, Beine: alles grau. Schick das jemandem, der nie Beine trainiert.'
    N=lambda s:re.sub(r'[^a-zäöüß ]','',s.lower())
    s=st();K=[]
    p=piper('vits-piper-de_DE-thorsten-high',noise_scale=.6,noise_scale_w=.75,length_scale=.98);a=p.generate(T,sid=0,speed=1.0);K.append(('thorsten',np.array(a.samples,np.float32),a.sample_rate))
    print('Sprecher',s.num_speakers,s.sample_rate)
    for i in range(s.num_speakers): K.append((f'super{i}',*sup(s,T,i)))
    for n,x,sr in K:
        sf.write(f'{D}k_{n}.wav',x,sr);h=hoer(x,sr);y=r16(x,sr)
        # Tonhöhe grob per Autokorrelation
        F=[]
        for j in range(0,len(y)-800,320):
            w=y[j:j+800]
            if np.sqrt((w**2).mean())<.02: continue
            c=np.correlate(w,w,'full')[799:];lo,hi=16000//400,16000//65;q=lo+c[lo:hi].argmax()
            if c[q]>.45*c[0]: F.append(16000/q)
        F=np.array(F);print(n,sr,round(len(x)/sr,2),'s  Ton',round(np.median(F)),'Hz ±',round(12*np.std(np.log2(F)),1),'HT  Treffer',round(difflib.SequenceMatcher(None,N(T).split(),N(h).split()).ratio(),2),h[:170])
