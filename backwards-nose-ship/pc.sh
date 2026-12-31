#!/bin/bash
cd /home/claude/jet/ship; while kill -0 13399 2>/dev/null; do sleep 5; done
nice -n 10 ../venv/bin/python wrap7.py .82 10 frames3d/26 27 > /tmp/pw.log 2>&1
