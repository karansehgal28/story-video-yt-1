#!/bin/bash
# Copies the finished film to the project folder and re-reads it. deliver.sh <film.mp4> <subs.srt>
set -e
D="/mnt/project-files/backwards-nose-ship"; T="Why Some Ships Have Their Nose On Backwards"
mkdir -p "$D/samples"; cp "$1" "$D/$T.mp4"; cp "$2" "$D/$T.srt"
sleep 12; cmp "$1" "$D/$T.mp4" && cmp "$2" "$D/$T.srt" && ls -la "$D/"
