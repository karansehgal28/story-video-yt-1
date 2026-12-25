# The Jet Engine That Grew Teeth

A 64-second vertical short (1080x1920, 30 fps): flat 2D cartoon characters in a fully 3D, lit world.
Everything is drawn, modelled, animated, composed and mixed by the code in this folder.
No AI-generated pictures or video.

## How a frame is made
1. `world/` builds the 3D sets in Blender (bpy 5.3, Cycles on the CPU): factory, test room, notice-board corridor, assembly
   hall with a crane and airliner, map office, runway, control tower, cockpit. `world/maketex.py`, `signs.py` and `signs2.py`
   paint every texture, sign and dial.
2. `shots/defs.py` holds the 40 framings: which set, when, and the camera path.
3. `shots/render_keys.py <set>` renders a few still "key plates" (colour + depth) along each camera path.
   `shots/holes.py` measures where the camera would see round a corner that no plate covers;
   `shots/extras.json` + `shots/render_extra.py` add plates there.
4. `comp/warp.py` moves between plates using their depth, so about 150 stills become a moving camera.
5. `art/` draws the cast: `cast.py` is the approved line-up, `rig.py` gives it arms, legs, faces and props.
6. `shots/act.py` is the acting and the effects for every framing. `shots/film.py` puts cards, light, shadows, haze, focus,
   blasts and grading together. `shots/vfx.py` and `shots/vol.py` are sparks, dust, swirls, blasts and shaking glass.
7. `shots/worker.py <frames dir>` renders finished frames (run four side by side, `TH=1`), with the scene changes from `shots/make.py`.
8. `shots/finish.py <frames dir> <out.mp4>` adds the word-timed captions (`shots/captions.py`) and the sound, and encodes.

## Sound
* `voice/` stand-in narration, `voice/lines.json` holds the word timings that drive the pictures and the captions.
* `audio/score.py` plucked-string score, `audio/fx.py` + `sfx_gen.py` about 190 effects, `audio/mix.py` the final mix
  (-14 LUFS, true peak under -1 dBTP).

## Checking it
* `shots/capsheet.py out.jpg 12.3,14.0 0.5 400` draws moments straight from the scene code, captions included.
* `shots/sheet.py frames out.jpg 0 1916 8 12 150 1` is a contact sheet of finished frames; `shots/jumps.py frames` looks for sudden jumps.
* `shots/ok.txt` lists the shots the workers may render; `shots/left.py` says what is still missing.

## Changing it
* New narration (one audio file of the whole script; it is never sped up or slowed down):
  1. `voice/venv/bin/python voice/take.py <file> <settings.json>` finds every word, trims long pauses, gives the voice its sound (`voice/tone.py`), writes
     `voice/lines.json` and the voice tracks, and builds `voice/timemap.json`. Karan's ElevenLabs take (Alex, Eleven v4) and its settings: `voice/karan/alex_v4_take1.*`.
  2. `audio/score.py`, `audio/fx.py` and `audio/mix.py` rebuild the soundtrack; pictures, captions, music and effects all follow the time map (`shots/timemap.py`).
  3. Render all frames into a new folder (`OUT=frames_k1 bash shots/w.sh 4`, about 35 minutes), then `shots/finish.py frames_k1 out/video.mp4 0 2045 18`
     (about 100 MB; without the last three numbers it is sharper but about 180 MB). Check the sound with `audio/listen.py audio/master.wav`.
     `python3 voice/srt.py out/video.srt` writes the subtitles file with timing for YouTube.
  Shots and sounds stay written in the seconds of the first narration (`voice/lines_v7.json`). Delete `voice/timemap.json` and copy `lines_v7.json` over `lines.json` to go back.
* One shot: edit it in `shots/act.py`, delete its frames, run `shots/worker.py` again, then `shots/finish.py`.
* Paths are written as `/home/claude/jet/`; unpack there or change the prefix.
