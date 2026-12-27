#!/bin/sh
# every moving train of the film: a picture every few frames, closer together where the train is near or fast; film3 fills in the rest
cd /home/claude/jet/train; P=/home/claude/jet/venv/bin/python
$P trains.py 0.8 16 09:0:1:41:2 12:4 11:5
$P trains.py 0.9 16 10:3
$P trains.py 0.8 16 25:4 26:3 27:3
$P trains.py 0.8 16 34:8 33:8 36:0:3:12:5 37:5
$P trains.py 0.8 16 35:0:3:25:2 39:3
$P trains.py 0.5 14 40:2 30:2 31:3 32:2 29:2 21:2 23a:2 28:3
echo TRAINSDONE
