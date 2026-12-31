#!/bin/bash
# after the ship layers: the two plates of the hall, then the harbour from the other end
cd /home/claude/jet/ship; while kill -0 15673 2>/dev/null; do sleep 3; done
nice -n 10 ../venv/bin/python plates7.py .85 plates 29 > /tmp/pe.log 2>&1
nice -n 10 ../venv/bin/python plates7.py .85 plates 12 >> /tmp/pe.log 2>&1
