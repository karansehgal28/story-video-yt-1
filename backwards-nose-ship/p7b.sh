#!/bin/bash
cd /home/claude/jet/ship
nice -n 10 ../venv/bin/python plates7.py .85 plates 30 31 31b 23b 04b 05 06 28 28b 28s > /tmp/pb.log 2>&1
nice -n 10 ../venv/bin/python layers7.py .9 12 layers 04 21 22 25 25b 23 22b 17 17b 20 24 27 32 33 14 01 34 12 > /tmp/pd.log 2>&1
