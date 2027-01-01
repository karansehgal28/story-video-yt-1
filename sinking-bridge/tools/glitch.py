"""Looks for single-frame jumps, black or frozen frames: glitch.py <frames dir> [shot ...]"""
import sys, os, numpy as np, cv2
sys.path.insert(0,"/home/claude/jet/bridge"); import plan, make8 as make4
from concurrent.futures import ThreadPoolExecutor
d=sys.argv[1]; only=set(sys.argv[2:]); cv2.setNumThreads(1); N=make4.N
def rd(i):
    p=f"{d}/{i:05d}.png"
    if not os.path.exists(p): return None
    im=cv2.imread(p); return None if im is None else cv2.resize(im,(135,240),interpolation=cv2.INTER_AREA).astype(np.float32)
idx=[i for i in range(N) if not only or plan.at(i/30).id in only]
with ThreadPoolExecutor(3) as ex: F=dict(zip(idx,ex.map(rd,idx)))
bad=[]
for s in plan.ORDER:
    if only and s.id not in only: continue
    I=[i for i in idx if plan.at(i/30).id==s.id and F[i] is not None and make4.seam(i) is None]
    if len(I)<5: continue
    dd=[np.abs(F[b]-F[a]).mean() if b==a+1 else np.nan for a,b in zip(I,I[1:])]; d2=[np.abs(F[c]-F[a]).mean() if c==a+2 else np.nan for a,c in zip(I,I[2:])]
    m=np.nanmedian(dd); out=[]
    for k in range(1,len(dd)):
        # one odd frame: far from both neighbours, while the neighbours are close to each other
        if min(dd[k-1],dd[k])>2.2*max(.6,d2[k-1]) : out.append(("odd",I[k],round(float(dd[k-1]),1),round(float(d2[k-1]),1)))
        if dd[k]>4*max(m,1.0) and dd[k-1]<2*max(m,1.0): out.append(("jump",I[k+1],round(float(dd[k]),1),round(float(m),1)))
    for k,x in enumerate(dd):
        if x<.05: out.append(("frozen",I[k+1],round(float(x),3)))
    for i in I:
        if F[i].mean()<25: out.append(("dark",i,round(float(F[i].mean()),1)))
    print(s.id,len(I),"median change %.2f max %.2f"%(m,np.nanmax(dd)),out[:8],flush=True)
