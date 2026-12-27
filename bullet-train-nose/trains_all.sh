#!/bin/sh
# every moving train of the film, sharp where it is seen slowly and smaller where it only streaks by
cd /home/claude/jet/train; P=/home/claude/jet/venv/bin/python
$P trains.py 0.8 16 09 12 11
$P trains.py 0.9 16 10
$P trains.py 0.8 16 25 26 27
$P trains.py 0.8 16 33 34 36 37
$P trains.py 0.8 16 35 39
$P trains.py 0.5 14 40 21 23a 30 31 32 29 28
echo TRAINSDONE
