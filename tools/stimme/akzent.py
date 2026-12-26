import onnxruntime as ort,numpy as np,soundfile as sf,glob
from kand import r16
W='/home/claude/work/tts/sherpa-onnx-whisper-small/small-'
o=ort.SessionOptions();o.intra_op_num_threads=2;E=ort.InferenceSession(W+'encoder.int8.onnx',o);D=ort.InferenceSession(W+'decoder.int8.onnx',o)
def mel(y):
    n=400;h=160;y=np.pad(y,(0,480000-len(y)))[:480000];y=np.pad(y,200,mode='reflect');w=np.hanning(n+1)[:-1]
    S=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(y,n)[::h]*w,axis=1))**2;S=S[:3000].T
    f=np.linspace(0,8000,201);m2h=lambda m:np.where(m<15,m*200/3,1000*np.exp(np.log(6.4)/27*(m-15)));h2m=lambda f:np.where(f<1000,f*3/200,15+np.log(np.maximum(f,1)/1000)/np.log(6.4)*27)
    p=m2h(np.linspace(0,h2m(8000.),82));F=np.zeros((80,201))
    for i in range(80): F[i]=np.maximum(0,np.minimum((f-p[i])/(p[i+1]-p[i]),(p[i+2]-f)/(p[i+2]-p[i+1])))*2/(p[i+2]-p[i])
    L=np.log10(np.maximum(F@S,1e-10));L=np.maximum(L,L.max()-8);return ((L+4)/4).astype(np.float32)[None]
def lang(y):
    k,v=E.run(None,{E.get_inputs()[0].name:mel(y)});I=D.get_inputs();s=[i for i in I if 'self' in i.name][0].shape
    sh=[x if isinstance(x,int) else {0:12,1:1,2:448,3:768}[j] for j,x in enumerate(s)];z=np.zeros(sh,np.float32);z=np.zeros((12,1,448,768),np.float32)
    f=dict(zip([i.name for i in I],[np.array([[50258]],np.int64),z,z,k,v,np.array([0],np.int64)]));l=D.run(None,f)[0][0,-1][50259:50358].astype(np.float64);p=np.exp(l-l.max());p/=p.sum();return p[2],p[0]
if __name__=='__main__':
    for f in sorted(glob.glob('k_*.wav')):
        x,sr=sf.read(f,dtype='float32');y=r16(x,sr);d=int(1.6*16000);R=[lang(y[i:i+d]) for i in range(0,len(y)-d+1,d)]+[lang(y)]
        print(f,'deutsch je Stück',[round(a,2) for a,b in R],'Mittel',round(np.mean([a for a,_ in R]),3),'englisch',round(np.mean([b for _,b in R]),3))
