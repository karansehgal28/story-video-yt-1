#!/bin/bash
# Start a new cartoon 3D short from an existing one (default: the Pig War short).
# Usage (from video/):  ./scripts/new_short.sh <slug> <Name> [from=pigwar]
#   slug: lower-case folder name, e.g. "molasses"     Name: PascalCase, e.g. "Molasses" -> composition "MolassesShort"
# Creates:
#   video/src/videos/<slug>/      copy of the source short's scene code, main file renamed <Name>.tsx
#   video/src/Root.tsx            new <Name>Short composition registered
#   shorts/<slug>/                SCRIPT.md + NOTES.md stubs, voice/, audio/ (sound modules + driver copied)
set -euo pipefail
cd "$(dirname "$0")/.."
SLUG=${1:?slug}; NAME=${2:?Name}; FROM=${3:-pigwar}
case "$FROM" in pigwar) FN=PigWar;; bridge) FN=Bridge;; *) FN=$(ls src/videos/$FROM/*.tsx | head -1 | xargs basename | sed 's/\.tsx$//');; esac
FU=$(echo "$FN" | tr a-z A-Z); NU=$(echo "$NAME" | tr a-z A-Z)
[ -e "src/videos/$SLUG" ] && { echo "src/videos/$SLUG already exists"; exit 1; }
cp -r "src/videos/$FROM" "src/videos/$SLUG"
mv "src/videos/$SLUG/$FN.tsx" "src/videos/$SLUG/$NAME.tsx"
sed -i "s/${FN}Short/${NAME}Short/g; s/${FU}_FRAMES/${NU}_FRAMES/g" "src/videos/$SLUG/$NAME.tsx"
# register the composition (import after the last import, <Composition> before the closing fragment)
LAST=$(grep -n '^import .*videos/' src/Root.tsx | tail -1 | cut -d: -f1)
sed -i "${LAST}a import { ${NAME}Short, ${NU}_FRAMES } from \"./videos/${SLUG}/${NAME}\";" src/Root.tsx
sed -i "0,/^  <>$/s//  <>\n    <Composition id=\"${NAME}Short\" component={${NAME}Short} durationInFrames={${NU}_FRAMES} fps={30} width={1080} height={1920} \/>/" src/Root.tsx
# production folder
P=../shorts/$SLUG; mkdir -p "$P/voice" "$P/audio"
cp ../production/audio/{dsp,instruments,music,sfx,sfx_gen,mix}.py "$P/audio/"
cp ../production/audio/timeline.py "$P/audio/timeline.py"
cp ../production/audio/pw_audio.py "$P/audio/short_audio.py"
[ -f "$P/SCRIPT.md" ] || cat > "$P/SCRIPT.md" <<MD
# "<Title>" — original script v1 ($(date +%F))
Format: cartoon 3D short, ~3.5-3.7 words/s, one steady narrator, 55-70 s.

## Facts (with sources)
- <fact> (<source>)

## Script
<one sentence per line>
MD
[ -f "$P/NOTES.md" ] || printf "# %s — production notes\n\n- Composition: %sShort in video/src/videos/%s/ (copied from %s)\n" "$NAME" "$NAME" "$SLUG" "$FROM" > "$P/NOTES.md"
echo "Created src/videos/$SLUG ($NAME.tsx, composition ${NAME}Short) and shorts/$SLUG/"
echo "Next: write shorts/$SLUG/SCRIPT.md, get it approved, then make the voice."
