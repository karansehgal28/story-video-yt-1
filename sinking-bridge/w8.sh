#!/bin/bash
# w8.sh <workers> [shots, comma separated] : (re)start the frame workers with the current code; finished frames are kept
cd /home/claude/jet; O=${OUT:-/home/claude/jet/bridge/frames}
[ -f /tmp/w8.pids ] && kill $(cat /tmp/w8.pids) 2>/dev/null; sleep 0.5; rm -f $O/*.lock $O/*.part.png /tmp/w8.pids
for i in $(seq 1 $1); do
  if [ $1 -gt 1 ]; then export SEG=$((i - 1))/$1; fi
  KEEP=2 TH=1 nohup nice -n 15 venv/bin/python bridge/worker8.py $O $2 > /tmp/w8_$i.log 2>&1 &
  echo $! >> /tmp/w8.pids
done
