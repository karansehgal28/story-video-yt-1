"""Contact sheet of previews with labels: sheet.py out.jpg cols id..."""
import sys; A=sys.argv; sys.path[:0]=["/home/claude/jet/comp"]
import look, cv2, numpy as np
o,c,ids=A[1],int(A[2]),A[3:]; EV=dict(s=.5,v=.10,c=.10,t=.15); I=[]
sys.argv=A[:1]; sys.path.insert(0,"/home/claude/jet/train"); import plan
for i in ids:
    s=plan.S[i]; ev=dict(shop=.5,cabin=.12,cut=.10,tea=.25).get(s.set,.12); e=look.load(f"pv/p{i}.exr"); D=look.agx(look.bloom(e["rgb"],1.6,0.08),ev); D=(np.clip(D,0,1)[...,::-1]*255).astype(np.uint8); D=cv2.resize(D,(300,533)).copy(); cv2.putText(D,i,(8,30),0,.9,(0,0,0),5); cv2.putText(D,i,(8,30),0,.9,(255,255,255),2); I.append(D)
while len(I)%c: I.append(np.zeros_like(I[0]))
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]),[cv2.IMWRITE_JPEG_QUALITY,88])
