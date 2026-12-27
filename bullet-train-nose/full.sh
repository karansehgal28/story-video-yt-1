#!/bin/bash
# full.sh shot...   full-size plates (1080 x 1920)
cd /home/claude/jet/train
for s in "$@"; do /home/claude/jet/venv/bin/python set_valley.py $s 1080 1920 40 out/${s}.exr 0.05 2>&1 | grep "BUILD\|RENDER\|Error\|File "; done
