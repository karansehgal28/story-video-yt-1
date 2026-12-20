#!/bin/bash
# Final 2K render of PigWarShort in chunks (re-render a single chunk after a fix, then concat).
cd "$(dirname "$0")/.."
export TEMP=${REMOTION_TMP:-/tmp/remotion-tmp} TMP=${REMOTION_TMP:-/tmp/remotion-tmp}
mkdir -p out/pigwar/chunks
for r in "0-449" "450-873" "874-1233" "1234-1570" "1571-1981"; do
  [ -n "$ONLY" ] && [ "$ONLY" != "$r" ] && continue
  [ -s out/pigwar/chunks/c_$r.mp4 ] && continue  # already rendered (delete a chunk to re-render it)
  S=$(date +%s)
  npx remotion render src/index.ts PigWarShort out/pigwar/chunks/c_$r.mp4 --frames=$r --codec h264 --crf 16 --scale=1.3333333333333333 --gl=swangle --concurrency=3 --timeout=300000 2>&1 | grep -vE "memory|Memory|docker|Detected|lower amount" | grep -E "Error|error" -A3 | head -8
  echo "chunk $r $(( $(date +%s) - S ))s" >> out/pigwar/chunks/progress.txt
done
echo ALLDONE >> out/pigwar/chunks/progress.txt
