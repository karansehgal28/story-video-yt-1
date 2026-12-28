#!/bin/bash
# w4.sh <workers> [shots, comma separated] : (re)start the frame workers with the current code; finished frames are kept
cd /home/claude/jet; O=${OUT:-/home/claude/jet/car/frames}
[ -f /tmp/w4.pids ] && kill $(cat /tmp/w4.pids) 2>/dev/null; sleep 0.5; rm -f $O/*.lock $O/*.part.png /tmp/w4.pids
for i in $(seq 1 $1); do
  if [ $1 -gt 1 ]; then export SEG=$((i - 1))/$1; fi
  KEEP=2 TH=1 nohup nice -n 15 venv/bin/python car/worker4.py $O $2 > /tmp/w4_$i.log 2>&1 &
  echo $! >> /tmp/w4.pids
done
