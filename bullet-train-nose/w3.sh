#!/bin/bash
# w3.sh <workers> [shots, comma separated] : (re)start the frame workers with the current code; finished frames are kept
cd /home/claude/jet; O=${OUT:-/home/claude/jet/train/frames}
[ -f /tmp/w3.pids ] && kill $(cat /tmp/w3.pids) 2>/dev/null; sleep 0.5; rm -f $O/*.lock $O/*.part.png /tmp/w3.pids
for i in $(seq 1 $1); do
  if [ $1 -gt 1 ]; then export SEG=$((i - 1))/$1; fi
  KEEP=2 TH=1 nohup nice -n 15 venv/bin/python train/worker3.py $O $2 > /tmp/w3_$i.log 2>&1 &
  echo $! >> /tmp/w3.pids
done
