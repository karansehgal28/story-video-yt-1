#!/bin/bash
# Join the rendered chunks and mux the sound mix: out/<outname>/final.mp4 (H.264 copy + AAC 256k 48 kHz, faststart).
# Usage (from video/):  ./scripts/finish.sh <outname> <mix.wav> [captions.ass]
#   With captions.ass the captions are burned in (re-encodes the picture at CRF 16); without, the picture is copied.
set -euo pipefail
cd "$(dirname "$0")/.."
NAME=${1:?outname}; MIX=$(realpath "${2:?mix.wav}"); ASS=${3:-}
D=out/$NAME
ls "$D"/chunks/c_*.mp4 | sort -t_ -k2 -n | sed "s|^$D/chunks/|file '|; s|$|'|" > "$D/chunks/list.txt"
ffmpeg -y -loglevel error -f concat -safe 0 -i "$D/chunks/list.txt" -map 0:v:0 -c copy "$D/picture.mp4"
if [ -n "$ASS" ]; then
  ffmpeg -y -loglevel error -i "$D/picture.mp4" -i "$MIX" -map 0:v:0 -map 1:a:0 -vf "ass=$(realpath "$ASS")" \
    -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$D/final.mp4"
else
  ffmpeg -y -loglevel error -i "$D/picture.mp4" -i "$MIX" -map 0:v:0 -map 1:a:0 -c:v copy \
    -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$D/final.mp4"
fi
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height -of compact "$D/final.mp4"
echo "Now: python3 scripts/short_qa.py $D/final.mp4 $D/qa [shots.json]"
