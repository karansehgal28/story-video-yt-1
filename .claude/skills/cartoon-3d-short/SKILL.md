---
name: cartoon-3d-short
description: Make a ~55-70 s vertical (9:16) cartoon story short, flat 2D cartoon characters in a colourful painted 3D toon world, narrated, with synthesized SFX and an original score, rendered with three.js inside Remotion. Proven on "The War Over One Pig" (this repo) and "The Bridge That Fell for a Song". Use for any new short "like the pig war video", a history/science story short with cartoon characters in 3D, or "use the cartoon short skill".
---

# Cartoon 3D story short (three.js + Remotion)

This skill lives in the Pig-War-Video-YT repo, which is also the toolkit: the Remotion project, the scene code of two
finished shorts, the sound engine and every helper script. Every new short starts by copying one of the finished shorts.

Based on the MIT "claude-animated-shorts" skill by Mr omi (`LICENSE`), changed for this project: the Pig War short as
the main example, a repo layout for many shorts, a cloud/Linux render path (software GL, chunked 2K render), external
narration fitting, captions, and the join/mux/QA scripts.

## What is where
| Path (repo root) | What |
|---|---|
| `video/` | Remotion 4 + three.js project. `src/Root.tsx` registers one composition per short (1080x1920, 30 fps) |
| `video/src/videos/pigwar/` | **Main example**: "The War Over One Pig" (17 shots, island, ships, map, 1982 f) |
| `video/src/videos/bridge/` | The original template: "The Bridge That Fell for a Song" (town, river, crowd march) |
| `video/public/bridge/kenney/` | Kenney Nature + Fantasy Town kit GLBs (CC0) used by both |
| `video/scripts/new_short.sh` | Scaffold a new short (scene copy + composition + `shorts/<slug>/`) |
| `video/scripts/bridge-stills.mjs` | Render look-check stills of any composition (`COMP=...`) |
| `video/scripts/render_chunks.sh` | Final 2K render in resumable chunks |
| `video/scripts/finish.sh` | Join chunks, mux the mix, optionally burn captions |
| `video/scripts/short_qa.py` | Frame-by-frame QA of the final file (black/white/frozen/pop frames, loudness, contact sheets) |
| `video/scripts/sbs_sheet.py`, `bridge_merge.py` | Side-by-side sheets; sandbox merge for the look-match loop |
| `production/` | Pig War production: `SCRIPT.md`, `NOTES.md`, `voice*/`, `audio/` (sound engine), captions |
| `production/tools/` | `make_voice.py` (Piper TTS), `fit_narration.py` (fit an external voice), `make_captions.py` |
| `shorts/<slug>/` | Each new short's production folder (made by `new_short.sh`) |
| `.claude/skills/cartoon-3d-short/references/` | Style bible + seven measured look reports (numbers, not adjectives) |
| `.claude/skills/cartoon-3d-short/templates/` | Both approved scripts as format examples; sandbox entry example |

Setup once per machine: `cd video && npm ci`. Needs Node 22, Python 3 with numpy, scipy, Pillow, plus ffmpeg/ffprobe.
For Piper narration: `pip install piper-tts` and the "en-us-ryan-high" model (GitHub release rhasspy/piper v0.0.2).
No GPU (cloud container): every Remotion call uses software GL, `REMOTION_GL=swangle` for stills and `--gl=swangle`
for renders (render_chunks.sh defaults to it). With a GPU use `angle`.

## Rules (the user's standing rules for these shorts)
- Story, characters, jokes and voice are always our own. Every joke is a researched real fact, with its source in SCRIPT.md.
- The reference channel in `references/` is private study material: never copy its scripts, characters or shots, never
  name it in a voice-over or description, never upload its frames.
- English, one steady narrator, the video ends on the last word.
- No words drawn in the picture (maps, flags and signs carry no text). Captions, when wanted, are a separate ASS/SRT layer.
- Standard mix: music +3 dB and SFX -6 dB against the template balance, voice unchanged; -15 LUFS, true peak ≤ -1.2 dBTP.
- Final export 2K vertical 1440x2560 H.264 CRF 16 + AAC 256k 48 kHz.
- The user approves the script before any production work. After that, just do it: voice, picture, sound, render, QA.
- Commit after each finished stage (script, voice, picture, sound, captions, notes). Never commit mp4s or big WAVs
  (`.gitignore` covers `*.mp4`, `video/out/`, mixes, stems, uploaded narrations). Deliver the final mp4 as a file.

## Pipeline

### 1. Topic and facts
One surprising true story with a physical, visual cause and effect, plus an everyday analogy that explains the twist.
Research it on the web (2+ independent sources for each fact) and write the facts with sources at the top of
`shorts/<slug>/SCRIPT.md`. Good fits: absurd wars and diplomatic incidents, engineering failures, odd laws, science
accidents. Check that the story has 3-4 escalating beats and a clean ironic ending.

### 2. Script (55-70 s at ~3.5-3.7 words/s, so ~200-250 words; one sentence per line under `## Script`)
Beat formula (both finished shorts follow it; see `templates/SCRIPT_pigwar.md`, `templates/SCRIPT_bridge.md`,
`references/STYLE_BIBLE.md`):
- **Hook:** the absurd fact as one line, no setup ("Britain and America nearly went to war because one farmer shot one pig.").
- **Setting:** year, place, who, in present tense.
- **Escalation:** 3-6 beats, each bigger (ten dollars → a hundred → 64 soldiers → warships → 461 soldiers and cannons).
- **Turn:** the moment it breaks or someone refuses.
- **Deadpan double line:** "Luckily, ... / Unluckily, ...".
- **"You see,"** → the real mechanism, through an everyday analogy (two hedges and a pig; a kid on a swing).
- **Consequence**, then the **callback twist** as the last line ("The only casualty of the entire war was the pig.").
- Never narrate what the viewer already sees. Contractions, plain spoken English, ~13 words per sentence.
Show the script to the user and wait for approval. Revisions bump the version in the title line.

### 3. Scaffold
```bash
cd video && ./scripts/new_short.sh <slug> <Name> [pigwar|bridge]
```
Copies the scene code to `src/videos/<slug>/` (main file `<Name>.tsx`, composition `<Name>Short`), registers it in
`src/Root.tsx`, and makes `shorts/<slug>/` with SCRIPT/NOTES stubs, `voice/` and `audio/` (sound modules +
`short_audio.py` driver). Pick the source closer to the new story: `pigwar` for open landscapes, armies, ships, maps;
`bridge` for a town, a river, a marching crowd.

### 4. Voice → `shorts/<slug>/voice/voice.wav` (48 kHz) + `words.json` (`[{"w","s","e"}]`, one entry per script word)
Everything in the picture and the sound is timed to `words.json`, so lock it before step 5.
- **Offline (Piper):** `python3 production/tools/make_voice.py shorts/<slug> <model.onnx> 0.9` (length_scale 0.9 ≈
  3.5 words/s). Sentence starts are exact; words inside a sentence are within ~0.1 s.
- **External narration (ElevenLabs etc.):** first build the picture on a Piper reference voice, then fit the recording:
  `python3 production/tools/fit_narration.py new.wav ref/voice.wav ref/words.json SCRIPT.md <outdir> <total_s>`.
  It DTW-aligns every word, places each sentence on its picture cue and speeds up only what does not fit.
  Stretch is `atempo` (WSOLA) by default: rubberband smeared the voice. `FIT_T=1.0` keeps natural speed and speeds up
  only the sentences that overflow; `FIT_TAIL` sets the silence after the last word. Read `fit.md`: tempos above
  ~1.15 sound rushed, so ask for a faster recording rather than squeezing harder. The punchline should not be the
  fastest line (the last line may start up to 0.3 s early).
- Keep uploaded narrations out of git (add their WAVs to `.gitignore`); commit `words.json` and `fit.md`.

### 5. Shot plan (`story.ts`)
- `TOTAL` = voice length in frames (+ ~0.3 s tail). `SHOTS` (id, a/b frames, light day/golden, story time), `XFADE`
  for place/time changes, `FLASH_AT` a white flash after the hook, `CAMS` per-shot keys
  `{f, dur?, cut?, s: f => {pos, look, fov, roll}}`, `KICKS` impact shakes, `dofAt` lens blur per beat, `FOREGROUND` props.
- Every visual reaction lands 0-3 frames before its word. Build a `beat(word)` lookup from words.json, never hand-type seconds.
- About 15-20 shots for 65 s. Every sentence is illustrated literally; props carry the joke.
- Cameras looking +z have screen-right = -x. Dolly pushes toward far look points move the lens metres: use a zoom (fov) for
  shots that look at far targets.

### 6. World (`lights.ts`, `shade.ts`, `build.ts`, `paint.ts`, `world.ts`, plus a story-specific layout module like `island.ts`)
- Kenney kit props recoloured by material name (nature-kit materials are teal), painted Canvas2D textures with seams
  painted in, sight-line culling of anything between a camera and its subject.
- Sky shader, fog = horizon colour, sun frozen per shot and camera-relative; day and golden presets (values below).
- Story props are built from primitives in the layout module (Pig War: island, redoubt, cannons, ships, camps, easel map
  with painted states).

### 7. Characters (`toon.ts`, `cast.ts`, `cardshade.ts`)
- `toon.ts`: Canvas2D `Pen` API, 600x1000 design canvas, soles at y = 975, bean heads, stick limbs, plum outline, faces,
  hats, poses, animals and fx cards. Add new hats/poses/creatures here (Pig War added kepi, bicorne, pickelhaube, straw
  hat; aim, point, cross, cheer, toast, offer, demand, dig, fist; the pig in five moods; bang, firework, steam).
- `cast.ts`: per-shot staging, camera-facing billboards on the `NOINK` layer, crowds, blinks, walk cycles.
- `cardshade.ts`: cards lit by the scene light, no emissive.

### 8. Post (`<Name>.tsx` + `ink.ts` + `lensblur.ts` + `grade.ts`)
Composer: ink → lens pre → lens main → bloom → NEUTRAL tone map → grade, MSAA 4. Every pixel parameter scales with
output height / 1920. Film grain stays off.

### 9. Look checks (stills)
```bash
cd video && COMP=<Name>Short REMOTION_GL=swangle REMOTION_TMP=/tmp/remotion-tmp node scripts/bridge-stills.mjs out/<slug>/x_ 100,400,800 0.5
```
~40 s bundle, then ~6 s per still. Look at a still from every shot (mid-shot and near each cut) before the full render;
check the readability traps below. `npx tsc --noEmit` must be clean. For a style pass against the reference, use the
look-match loop below.

### 10. Sound (`shorts/<slug>/audio/`)
- `timeline.py`: mirror story.ts (TOTAL, SHOTS, FLASH, GOLDEN) and name the beat words the sound hits.
- `short_audio.py` (copied from `pw_audio.py`): rewrite `score()` (original march-band score per section: hook,
  story, escalation, turn, explanation, ending; built from `instruments.py`/`music.py`) and `sfx()` (event table of
  synthesized effects from `sfx_gen.py`, each on its picture frame). The mix/duck/loudness code at the end stays.
- Run `python3 short_audio.py` → `mix.wav` (48 kHz, exact picture length), stems, `cues.md`. `--no-voice` makes a
  music + SFX bed. `PW_VOICE`/`PW_WORDS`/`PW_TAG`/`PW_TOTAL` mix another narration without touching the code.
- Lock picture timing first; any later timing change means re-running the sound.

### 11. Captions (when the user wants them)
`python3 production/tools/make_captions.py SCRIPT.md words.json captions.ass [voice.wav]` → Inter SemiBold phrase
captions (1-3 words, ≤ 24 characters, white with a thin dark outline, lower third) in the script's own spelling, plus an
SRT beside it. Upload the SRT to YouTube, or burn the ASS in step 12. Passing the voice snaps captions to voice onsets.

### 12. Final render, join, QA
```bash
cd video && ./scripts/render_chunks.sh <Name>Short <slug> <TOTAL>      # 5 resumable chunks at 1440x2560
./scripts/finish.sh <slug> ../shorts/<slug>/audio/mix.wav [captions.ass]
python3 scripts/short_qa.py out/<slug>/final.mp4 out/<slug>/qa [shots.json]
```
- Software GL renders ~5-6 s per frame on 4 cores (about 3 h for 66 s). Start it in the background and keep working;
  check `out/<slug>/chunks/progress.txt`. `ONLY=<a-b>` re-renders one chunk after a fix (delete the old chunk first).
- QA must show the right specs and length, ~-15 LUFS, no black/white/frozen frames, no silences. Planned flashes,
  crossfades and impact kicks show up as "pops": list them in `shots.json` (`flash`, `xfade`, `planned`) or confirm
  each by eye on the contact sheets. Fix, re-render the affected chunk, re-run QA.

### 13. Deliver
Copy `final.mp4` to the project files folder and attach it; write `shorts/<slug>/NOTES.md` (voice, picture, sound,
render settings, QA numbers, gotchas met); commit; offer a YouTube title, description (facts + sources) and tags.

## Final look values (in both scene folders; start from them, change the story, not the look)
- **Light presets** (`lights.ts`): day: sun az 75 / el 48, lit [1.58,1.5,1.33], shade [.30,.29,.36], lift [.05,.06,.11]
  (cool tint only in shade), sky #3e7fd2 → horizon #b8d0ec, fog = horizon 25→300 m, uSat 1.08. Golden: az 6 / el 7
  backlit, key toward #FFB36B ×1.5, violet-blue shade (never brown), sky #ffc47c → #8a6f8a, peach fog past 50 m.
- **Albedos**: muted brick / cream / ochre / terracotta; warm grey stone; ochre wood with near-black seams; iron dark.
  Never lemon, never lavender lit faces.
- **Ink** (`ink.ts`): #030303, 5.1 px near (6 m) → 3.3 px far (90 m) at 1080x1920, creases from 35°, no ink on cards.
- **Lens** (`dofAt`): blur cInf at 1080 px: close-ups 12-16, medium 10-12, wides and aerials 0. Focus on the front row's eyes.
- **Post**: bloom thr 1.0, int .5, 6 levels, radius .6; NEUTRAL tone map; grain off.
- **Characters**: bean heads h/w .94, plum ink #241726, ~3.5 head-heights, no blush, blinks every 0.5-2.3 s, walk bob 5 %,
  lean 1-7°, contact shadow under the feet; golden rim inner only.
- **Camera**: hard cuts on big jumps, smootherstep glides 18-40 f, every hold creeps 0.15-0.35 %/f (0.6 on punch words),
  no static hold ≥ 4 f, flip kicks decaying over 7 f, 4-4.6° rolls, foreground props in ~1/3 of shots.
Measured targets for all of these are in `references/reports/*.md`.

## Look-match loop (for "make it look more like X")
1. Measure the reference first: one report per topic (motion, depth, textures, characters, lighting, outlines, grade)
   with numbers. The existing reports in `references/reports/` are the bar.
2. Sandboxes with one owner per file group: copy the scene folder to `src/videos/<slug>_{cam,world,mat,char,post}` with
   entries `src/sandboxes/<n>/index.tsx` (`templates/sandbox_index_example.tsx`); render with
   `BRIDGE_ENTRY=src/sandboxes/<n>/index.tsx`. Owners: cam = story.ts; world = world/lights/shade/grade;
   mat = paint/build; char = toon/cast/cardshade; post = ink/<Name>.tsx/lensblur.
3. Merge owned files back (`scripts/bridge_merge.py`), `tsc`, re-sync every sandbox from main.
4. Verify with side-by-side sheets (`scripts/sbs_sheet.py out.jpg --ours a b --ref r1 r2`), score each area out of 10,
   and keep a numbered fix list with frame numbers. Only use subagents for this when the user asks for them.
Reference frames are not stored in this repo; if a comparison needs them, fetch `references/frames/` from
github.com/mromidev/claude-animated-shorts into `video/out/ref/` (git-ignored) and never commit or publish them.

## Gotchas
- `--scale 1.3333` fails in Remotion 4.0.550 (non-integer height): use `--scale=1.3333333333333333`.
- Chunks that start inside a crossfade build two worlds on their first frame: keep `--timeout=300000`.
- Every Remotion bundle copies `public/` into the temp folder and never deletes it: always set `REMOTION_TMP` (stills)
  / `TEMP` + `TMP` (renders; render_chunks.sh does it) and clear `remotion-webpack-bundle-*` when nothing renders.
- Remotion writes a silent audio track: mux with `-map 0:v:0 -map 1:a:0` (finish.sh does).
- R3F clamps dpr to ≥ 1, so 0.5 stills still render a 1080x1920 buffer; pixel post parameters must scale with height.
- Ink in the same effect pass as the DOF gets overwritten: ink is its own pass before the blur.
- Scratch `.ts` files inside `out/` break `tsc`: name them `.txt`.
- Film grain quadruples the file size and turns to mush on YouTube: keep it off.
- Piper gives no alignments; word times are phoneme-weighted inside each measured sentence span.

## Readability traps (check every new prop and shot)
- A swing drawn as one rope behind the kid reads as a hanging: two ropes to a wide plank, kid between them.
- Props closer than ~2 m to a lens become cut-off blobs at the frame edge; re-check props whenever a camera moves.
- A foreground bush cut by the frame edge reads as a "green ball": recognisable or gone.
- Flags must be period-correct and never read as another country's (red + yellow star = Vietnam). No text on them.
- Painted signs and maps lit by a side sun go grey-blue: give their faces an unlit material.
- Golden rim light as an offset outer copy frames every hat: inner rim only.
- Railings at chest height cut through characters: raise the lens so rails cross legs.
- Flat holds read as freezes in QA (frozen span ≥ 12 f): every hold needs a creeping push-in.
