# Why Some Bridges Dive Under Ships (sinking bridge short)

A 56-second vertical short: flat 2D cartoon characters in a detailed 3D world, a Greek harbour town with a canal, a tall sailing ship and two
bridges. Everything is made by code, there are no AI pictures. The story is a cartoon, the sinking bridges are real: there are two at the Corinth
Canal in Greece. The ship, the town and the people are made up.

It uses the studio from `../jet-engine-teeth/` (unpacked in `/home/claude/jet`) and the films from `../bullet-train-nose/`
(`/home/claude/jet/train`), `../supercar-fan/` (`/home/claude/jet/car`), `../submarine-wheels/` (`/home/claude/jet/sub`) and
`../rocket-waffles/` (`/home/claude/jet/rkt`). Copy this folder to `/home/claude/jet/bridge`. Folders that are not in git (`plates/`, `layers/`,
`frames/`, `tex/`, `pv/`, the voice recordings) are filled when the steps below run.

## Making the film

1. **Voice** (`voice/`): `fit.py <take.mp3>` trims the pauses (the take is never sped up) and writes `vo_n.wav`, `vo_b.wav`, `words.json` and
   `lines.json`. Every cut sits on the start of a word, so a new recording only moves the cuts. Line 11 starts with a laugh that is not in the
   script; it belongs to the boss's track.
2. **Plan** (`plan.py`): script, the 43 pictures, their cameras and sets. `python plan.py` prints the list with times. `motion8.py` says where
   the ship, both bridges and the car are in each picture.
3. **Small previews**: `platesb.py .45 plates_s shot ...` and `layers8.py .45 24 layers_s shot ...`, then
   `still8.py <width> <out.jpg> <cols> shot:u ...` with `SMALL=1` shows pictures with acting (`BARE=1`: without).
4. **Plates** (`platesb.py .85 plates shot ...`): full-size colour + depth of everything that stands still, about 40 seconds each on 4 cores.
5. **Things that move** (`layers8.py .85 40 layers shot ...`): see-through layers; `film8` moves their pixels in 3D for the frames in between.
6. **Water** (`water.py`): clear water is not in the plates. It is worked out per pixel from the depth: bent light, colour by depth, moving light
   nets on the ground, mirror image, rings, foam where something goes under. So a bridge can sink in front of the same plate.
7. **Frames** (`w8.sh <workers>`): workers render every picture whose plates and layers are finished and start again by themselves when the code
   changes. Finished frames are kept: `tools/redo.py shot ...` throws the frames of a picture away so they are made again.
8. **Sound** (`audio/`): `score8.py` (a taverna dance: bouzouki, guitar, accordion, clarinet, hand drum, claps, a tuba for the boss), `sfx8.py`
   (270 effects), `mix8.py` (voice on top, -14 LUFS), `listen8.py master.wav` (speech recognition) proves that every word can be heard.
9. **Video**: `finish8.py frames <out.mp4>` puts the captions on (`captions8.py`) and encodes. `voice/srt8.py <out.srt>` makes the subtitles.

## Files

- `dims.py`: sizes of canal, town, bridges and ship, shared by 3D and 2D code
- `gtown.py`: the town, the canal, the gate and the light, the sliced earth, the doorway; `bridges.py`: both bridges; `tallship.py`: the
  ship; `carb.py`: the boss's car; `setsb.py` picks and renders a set
- `cast9.py`: townspeople, waiter, office men, tall man, basketball player, snorkel, telescope, tape measure, cups
- `act8.py` (pictures 01 to 19b and 37), `act8b.py` (20 to 36): the acting, one function per picture
- `kit8.py`: spray, splashes, foam, lines; `film8.py` puts plates, layers, water, cast, shadows, focus and colour together; `make8.py`: cuts, frames
- `tools/`: `progress.py` (what is still missing), `redo.py`, `cover.py`, `glitch.py` (jumps, black or frozen frames), `look.py` (one sheet of
  finished frames), `capsheet.py`

## Things learned

- Mirror light on the water sparkles like sand when every pixel gets its own wave. The mirror image is kept apart and softened a little.
- Light bent by the finest waves tears edges under water apart. Only the long waves bend it.
- A cut through the ground is black inside unless its material glows a little.
- The window of a car has two sides: paint the driver on the one that faces the camera.
