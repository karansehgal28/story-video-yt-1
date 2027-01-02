#!/bin/bash
# Copies the finished film to the project folder and re-reads it. deliver.sh <film.mp4> <subs.srt>
# The storage adds a small box to the mp4, so the picture and sound streams are compared, not the files.
set -e
D="/mnt/project-files/balloon-plane"; T="Why Some Planes Have Balloons on Their Wings"
mkdir -p "$D/samples"; cp "$1" "$D/$T.mp4"; cp "$2" "$D/$T.srt"
sleep 12; cmp "$2" "$D/$T.srt"; h() { ffmpeg -v error -i "$1" -map 0 -c copy -f streamhash -hash md5 -; }
[ "$(h "$1")" = "$(h "$D/$T.mp4")" ] && echo "landed" && ls -la "$D/"
