#!/bin/bash
# after the main queue: plates that were changed later, then the extra ones for round corners
cd /home/claude/jet
while [ ! -f /tmp/keys_all.log ]; do sleep 3; done
for s in $(cat shots/again.txt 2>/dev/null); do venv/bin/python shots/render_keys.py $s > /tmp/keys2_$s.log 2>&1; done
venv/bin/python shots/render_extra.py > /tmp/keys_extra.log 2>&1
echo ALLDONE > /tmp/keys_all2.log
