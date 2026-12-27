"""Two takes of the same text side by side: words heard, word times, pace, pauses, pitch movement."""
import sys, json, difflib; sys.path.insert(0,"/home/claude/jet/voice"); sys.path.insert(0,"/home/claude/jet/train")
import numpy as np, take
from plan import LINES
S=[(i,w) for i,(_,t) in enumerate(LINES) for w in t.split()]
def pitch(x,sr=16000):
    n=int(.04*sr); h=int(.01*sr); out=[]
    for a in range(0,len(x)-2*n,h):
        s=x[a:a+2*n]; e=float(np.sqrt((s*s).mean()))
        if e<0.02: out.append(0); continue
        s=s-s.mean(); f=np.fft.rfft(s,4*n); r=np.fft.irfft(f*np.conj(f))[:n*2]; r/=r[0]+1e-9
        lo,hi=int(sr/500),int(sr/70); k=lo+int(np.argmax(r[lo:hi])); out.append(sr/k if r[k]>.45 else 0)
    return np.array(out)
R={}
for nm in ("takeA","takeB"):
    x=take.decode(nm+".mp3",16000); H=take.hear(x); sm=difflib.SequenceMatcher(a=[take.norm(w) for _,w in S],b=[take.norm(h[0]) for h in H],autojunk=False)
    st=[None]*len(S); print("=====",nm,"%.2f s"%(len(x)/16000),"words heard",len(H),"of",len(S))
    for tag,a0,a1,b0,b1 in sm.get_opcodes():
        if tag=="equal":
            for k in range(a1-a0): st[a0+k]=H[b0+k][1]
        else: print("  script:"," ".join(w for _,w in S[a0:a1]) or "-","| heard:"," ".join(h[0] for h in H[b0:b1]) or "-","at %.2f"%H[min(b0,len(H)-1)][1])
    ok=[k for k,q in enumerate(st) if q is not None]; st=np.maximum(0,np.interp(range(len(S)+1),ok+[len(S)],[st[k] for k in ok]+[len(x)/16000]))
    p=pitch(x); Q=take.quiet(x,16000); e=take.level(x,16000,40)
    print("  pauses over .25:"," ".join("%.2f(%.2f)"%(a,b-a) for a,b in Q if b-a>.25))
    k=0; L=[]
    for i,(w,t) in enumerate(LINES):
        n=len(t.split()); a,b=st[k],st[k+n]; q=p[int(a*100):int(b*100)]; q=q[q>0]; k+=n
        lv=20*np.log10(np.percentile(e[int(a*16000):max(int(b*16000),int(a*16000)+10)],90)+1e-9)
        L.append((i,w,a,b-a,np.median(q) if len(q) else 0,np.percentile(q,10) if len(q) else 0,np.percentile(q,90) if len(q) else 0,lv))
    R[nm]=dict(st=st.tolist(),L=L)
print("\nline who | A start len  pitch(10-50-90) dB | B ...")
for a,b in zip(R["takeA"]["L"],R["takeB"]["L"]):
    f=lambda q:"%6.2f %5.2f  %3.0f-%3.0f-%3.0f %5.1f"%(q[2],q[3],q[5],q[4],q[6],q[7])
    print("%2d %s | %s | %s | %s"%(a[0],a[1],f(a),f(b),LINES[a[0]][1][:52]))
json.dump(R,open("cmp.json","w"),default=float)
