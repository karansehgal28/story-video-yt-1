#!/bin/bash
cd /home/claude/jet
for s in "$@"; do venv/bin/python shots/hk.py $s > /tmp/hk_$s.log 2>&1; done
