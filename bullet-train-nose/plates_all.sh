#!/bin/sh
cd /home/claude/jet/train; P=/home/claude/jet/venv/bin/python
for s in 25 27 10 09 43 44@0.7 45@0.8 38 42 40@0.8 26 30@0.8 31 32 29@0.8 19 20 21@0.8 22a 22b 23a@0.8 35@0.8 39@0.8 41 46@0.8 12@0.75 11@0.65; do $P plates.py 0.9 $s >> /tmp/q4.log 2>&1; done
echo QUEUEDONE >> /tmp/q4.log
