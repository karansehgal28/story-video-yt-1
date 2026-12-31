#!/bin/bash
# p7.sh : all the full-size plates and layers, in two lines side by side
cd /home/claude/jet/ship
( for i in 1 2; do nice -n 10 ../venv/bin/python plates7.py .9 plates 01 02 03 03b 08 09 10 34 34h; done > /tmp/pa.log 2>&1; nice -n 10 ../venv/bin/python plates7.py .9 plates 07 11 11b 13 12 > /tmp/pc.log 2>&1 ) &
( nice -n 10 ../venv/bin/python plates7.py .9 plates 15 16 18 19 19b 04b 05 06 28 28b 29 30 31 31b 23b > /tmp/pb.log 2>&1; nice -n 10 ../venv/bin/python layers7.py .9 12 layers 04 21 22 25 25b 23 22b 17 17b 20 24 27 32 33 14 01 34 12 > /tmp/pd.log 2>&1 ) &
wait
