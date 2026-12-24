#!/bin/bash
# renders the remaining sets one after another once the factory is finished
cd /home/claude/jet
while pgrep -f "render_keys.py hall" > /dev/null; do sleep 3; done
venv/bin/python shots/render_keys.py hall > /tmp/keys_hall2.log 2>&1
for s in cell corridor office crane assembly airliner runway tower desk cockpit lever; do
  venv/bin/python shots/render_keys.py $s > /tmp/keys_$s.log 2>&1
done
echo ALLDONE > /tmp/keys_all.log
