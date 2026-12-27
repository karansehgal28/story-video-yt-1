cd /home/claude/jet/train; P=/home/claude/jet/venv/bin/python
while pgrep -f "plates.py 0.9 01 02" > /dev/null; do sleep 2; done
$P plates.py 0.9 14a > /tmp/q0.log 2>&1
$P plates.py 0.9 33 34 36 37 > /tmp/q1.log 2>&1
$P plates.py 0.9 23b 24@0.8 > /tmp/q2.log 2>&1
$P plates.py 0.9 28@0.8 > /tmp/q3.log 2>&1
for s in 25 27 10 09 43 45 38 40 42 44@0.7 26 30 31 32 29@0.8 19 20 21 22a 22b 23a 35 39 41 11 12 46; do $P plates.py 0.9 $s >> /tmp/q4.log 2>&1; done
echo QUEUEDONE >> /tmp/q4.log
