import sys, numpy as np
from kokoro_onnx import Kokoro
D="/home/claude/jet/voice/"
k=Kokoro(D+"models/kokoro-v1.0.onnx",D+"models/voices-v1.0.bin")
def f0(a,sr):
    n=int(.04*sr); h=int(.01*sr); out=[]
    for i in range(0,len(a)-n,h):
        w=a[i:i+n]*np.hanning(n)
        if np.sqrt((w**2).mean())<0.02: continue
        r=np.correlate(w,w,'full')[n-1:]; lo,hi=int(sr/400),int(sr/70)
        j=lo+np.argmax(r[lo:hi])
        if r[j]>0.35*r[0]: out.append(sr/j)
    return np.array(out)
T=["He cut zigzag teeth into a brand-new jet engine.","And next to him, the smooth engine roars so hard every window shakes!"]
for v in sys.argv[1:]:
    res=[]
    for t in T:
        a,sr=k.create(t,voice=v,speed=1.05,lang="en-us"); f=f0(a,sr); st=12*np.log2(f/np.median(f)); res.append((round(len(a)/sr,2),round(float(np.median(f))),round(float(st.std()),2),round(float(np.percentile(st,95)-np.percentile(st,5)),1)))
    print(v,res,flush=True)
