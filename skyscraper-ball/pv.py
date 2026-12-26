import sys
sys.path.insert(0,"/home/claude/jet/comp")
import look, cv2, numpy as np
e=look.load(sys.argv[1]); ev=float(sys.argv[3]) if len(sys.argv)>3 else 0.4
L=look.bloom(e["rgb"],1.6,0.08)
D=look.agx(L,ev)
k=int(sys.argv[4]) if len(sys.argv)>4 else 2
D=cv2.resize(D,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
cv2.imwrite(sys.argv[2],(np.clip(D,0,1)[...,::-1]*255).astype(np.uint8))
print(D.shape, "depth", e["z"].min(), np.median(e["z"]))
