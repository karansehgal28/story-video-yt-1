#!/bin/bash
# pv2.sh out.jpg ev file.exr...   tone-mapped previews side by side
cd /home/claude/jet/train; o=$1; ev=$2; shift 2
/home/claude/jet/venv/bin/python - "$o" "$ev" "$@" <<'P'
import sys; sys.path.insert(0,"/home/claude/jet/comp")
import look, cv2, numpy as np
o,ev,F=sys.argv[1],float(sys.argv[2]),sys.argv[3:]; I=[]
for f in F:
    e=look.load(f); D=look.agx(look.bloom(e["rgb"],1.6,0.08),ev); I.append((np.clip(D,0,1)[...,::-1]*255).astype(np.uint8))
h=max(i.shape[0] for i in I); I=[cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h)) for i in I]; cv2.imwrite(o,np.hstack(I),[cv2.IMWRITE_JPEG_QUALITY,90])
P
