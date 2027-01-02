import sys, cv2, numpy as np, os
sys.path[:0]=['/home/claude/jet/wing','/home/claude/jet/comp','/home/claude/jet/shots']
import plan, look, fast
I=[]
for s in plan.ORDER:
    p=f'plates_s/{s.id}/00.exr'
    if not os.path.exists(p): continue
    e=look.load(p); D=np.clip(fast.agx(np.ascontiguousarray(e['rgb'].astype(np.float32)),.25),0,1); im=(D[...,::-1]*255).astype(np.uint8).copy(); im=cv2.resize(im,(234,416),interpolation=cv2.INTER_AREA); cv2.putText(im,s.id,(4,22),0,.7,(0,0,0),4); cv2.putText(im,s.id,(4,22),0,.7,(255,255,255),2); I.append(im)
n=15
while len(I)%n: I.append(np.zeros_like(I[0]))
cv2.imwrite('pv/plates.jpg',np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
