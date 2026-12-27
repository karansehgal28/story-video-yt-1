#!/bin/bash
# prev.sh W H spp thr shot...   small previews side by side in /tmp/four.jpg
cd /home/claude/jet/train; W=$1; H=$2; S=$3; T=$4; shift 4; P=/home/claude/jet/venv/bin/python
for s in "$@"; do $P set_valley.py $s $W $H $S out/${s}_t.exr $T 2>&1 | grep "BUILD\|RENDER\|Error\|File \|line"; $P pv.py out/${s}_t.exr /tmp/${s}_t.jpg 0.0 1 >/dev/null; done
$P -c "
import cv2,numpy as np,sys
cv2.imwrite('/tmp/four.jpg',np.hstack([cv2.imread('/tmp/%s_t.jpg'%s) for s in sys.argv[1:]]))" "$@"
