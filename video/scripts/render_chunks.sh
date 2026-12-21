#!/bin/bash
# Final 2K render (1440x2560) of any short in chunks; finished chunks are skipped, so a crash or a fix only costs
# the chunks that are missing (delete a chunk to re-render it).
# Usage (from video/):  ./scripts/render_chunks.sh <Composition> <outname> <totalFrames> [chunks=5]
#   e.g. ./scripts/render_chunks.sh PigWarShort pigwar 1982      ONLY=450-873 renders one chunk.
#   GL=angle on a machine with a GPU (default swangle = software GL, ~5-6 s/frame on 4 CPU cores); CONC=3 workers.
cd "$(dirname "$0")/.."
COMP=${1:?Composition}; NAME=${2:?outname}; TOTAL=${3:?totalFrames}; N=${4:-5}
export TEMP=${REMOTION_TMP:-/tmp/remotion-tmp} TMP=${REMOTION_TMP:-/tmp/remotion-tmp}; mkdir -p "$TEMP"
D=out/$NAME/chunks; mkdir -p "$D"
for ((i = 0; i < N; i++)); do
  a=$(( TOTAL * i / N )); b=$(( TOTAL * (i + 1) / N - 1 )); r="$a-$b"
  [ -n "${ONLY:-}" ] && [ "$ONLY" != "$r" ] && continue
  [ -s "$D/c_$r.mp4" ] && continue
  S=$(date +%s)
  # --scale must be the exact fraction (1.3333 gives a non-integer height and Remotion refuses it);
  # --timeout 300 s: a chunk that starts inside a crossfade builds two worlds on its first frame
  npx remotion render src/index.ts "$COMP" "$D/c_$r.mp4" --frames=$r --codec h264 --crf 16 --scale=1.3333333333333333 \
    --gl=${GL:-swangle} --concurrency=${CONC:-3} --timeout=300000 2>&1 | grep -E "Error|error" -A3 | head -8
  echo "chunk $r $(( $(date +%s) - S ))s" >> "$D/progress.txt"
done
echo ALLDONE >> "$D/progress.txt"
