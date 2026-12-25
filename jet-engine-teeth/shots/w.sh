#!/bin/bash
# w.sh <number of workers> : restart the frame workers with the current code
cd /home/claude/jet
pkill -f shots/worker.py; sleep 0.5
rm -f ${OUT:-frames}/*.lock ${OUT:-frames}/*.part.png
for i in $(seq 1 $1); do
  if [ $1 -gt 1 ]; then export SEG=$((i - 1))/$1 KEEP=2; fi
  TH=1 nohup nice -n 19 venv/bin/python shots/worker.py /home/claude/jet/${OUT:-frames} > /tmp/w$i.log 2>&1 &
done
