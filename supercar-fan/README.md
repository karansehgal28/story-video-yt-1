# Why Some Supercars Have Giant Fans (supercar short)

A 70-second vertical short: flat 2D cartoon characters in a detailed 3D world, a small Italian town by the sea. Everything is made by code,
there are no AI pictures. The story is a cartoon, the car with the giant fan is real (Gordon Murray T.50).

It uses the studio from `../jet-engine-teeth/` (unpacked in `/home/claude/jet`) and the train film from `../bullet-train-nose/` (in
`/home/claude/jet/train`: characters, plants, sound tools). Copy this folder to `/home/claude/jet/car`.
Folders that are not in git (`plates/`, `layers/`, `frames/`, `tex/`, `pv/`, the voice recordings) are filled when the steps below run.

## Making the film

1. **Voice** (`voice/`): `cmp.py` compares two takes word by word, `fit.py` trims the pauses of the chosen one (the voice is never sped up) and
   writes `words.json`, `lines.json` and the clean voice files. Every cut sits on the start of a word, so a new recording only moves the cuts.
2. **Plan** (`plan.py`): script, the 53 pictures, their cameras and sets. `python plan.py` prints the list with times.
   `motion.py` says where the moving cars are in each picture.
3. **Textures** (once): `signs4.py` (all signs, English under the Italian), `portrait.py` (the mayor's portrait), `bladetex.py` (the fan blades).
4. **Small previews**: `small4.py 0.33 shot ...` renders small test plates into `plates_s/` (`OUTL=layers_s cars4.py ... shot@3` does the same for
   the cars). `SMALL=1 still4.py <width> <out.jpg> <cols> shot:u ...` shows pictures with acting, `one4.py <dir> shot:u ...` one full-size frame,
   `trycam.py <shot> out "x,y,z;tx,ty,tz;lens" ...` the same set through other lenses.
5. **Plates** (`plates4.py 0.9 shot ...`): full-size colour + depth at the start and end of every camera move, more for the driving pictures.
   About 1 minute each on 4 cores.
6. **Moving cars** (`cars4.py 1.0 10 shot ...`): see-through layers, one picture every 2 to 8 frames, 10 to 20 seconds each.
   `film4.car_pic` moves their pixels in 3D for the frames in between.
7. **Frames** (`w4.sh <workers>`): workers render every picture whose plates and cars are finished (about 4 seconds each) and start again by
   themselves when a picture's code changes. Delete the frames of a picture to have it redone.
8. **Sound** (`audio/`): `score4.py` (tarantella: mandolin, accordion, tambourine, tuba), `sfx4.py` (effects), `mix4.py` (voice on top, -14 LUFS),
   `listen4.py master.wav` proves that every word can be heard. Everything takes its times from `plan.py`.
9. **Video**: `finish4.py frames <out.mp4>` puts the captions on (`captions4.py`) and encodes. `voice/srt4.py <out.srt>` makes the subtitles.

## Files

- `fandim.py`: where the fan sits and how big it is. The one place to change its size; then run `bladetex.py` and render everything with the white car again.
- `body.py`, `car3d.py`: the shapes of the two cars (white with the fan, red with the wing), wheels, lights, seats, the fan and its ring
- `shop4.py`, `town.py` + `set_town.py`, `cliff.py`, `room.py`: workshop, harbour town, cliff road with the first corner, the mayor's living room
- `cutcar.py`, `undercar.py`: the car sliced open, the road seen from under the car
- `sets4.py`: picks the set of a picture and renders it
- `cast5.py`: new characters and props (mayor, poodle, barber, screws, wind hand, gull with hair)
- `act4.py` (pictures 01 to 26), `act4b.py` (27 to 50): the acting, one function per picture; `fx4.py`: air, leaves, signs, smoke
- `film4.py`: puts plates, cars, fan, cast, shadows, air, focus and colour together; `make4.py`: cuts and frames

- `tools/`: `progress.py` (what is still missing), `redo.py shot ...` (make a picture's frames again), `glitch.py frames [shot ...]` (jumps, black or
  frozen frames), `wire.py` (line drawing of a camera), `capsheet.py` (finished frames with the words on them)

## Changing the finished film

The big files are in the project folder, `supercar-fan/source/`: `car_source.tgz` (code, sound, voice, textures, previews; unpack in
`/home/claude/jet`), `plates/pictures_*.tar` and then `plates/fender_patches.tar` (all plates and car layers; unpack in `/home/claude/jet/car`).
New acting or words then need only new frames (3 to 4 seconds each per worker, three workers on 16 GB) and 3 minutes for the video file.

## Things learned

- Karan found the first fan too big: keep it at about a third of the car's width, slim blades, a clean ring set into a rounded tail.
- The depth of a car window is a mix of the pane and what is behind it, which speckles the people inside: `film4.through_glass` closes it.
- `town._B` caches Blender objects: clear it whenever `reset()` is called. Always import `plan` before any set.
- After a camera change delete the plates of that picture, small and big; `*.npz` next to a plate is only a cache of its outlines.
- A see-through layer needs a car's own frame for its camera, then a few pictures carry a whole drive.
- To seat a character in an open car give him bent legs (`act4b.seated`), otherwise he stands through the floor.
- A cut-open car reads best from the corner where the point of the joke is (here the fan), not from the nose.
- Driving pictures: the plates lie metres apart, so the road right in front of the lens is in none of them. `Keys.frame(..., ground=)` (in the
  studio's `comp/warp.py`) takes that asphalt from the two neighbouring plates; `film4.speedblur` widens near depth first, so trees rushing past
  blur softly instead of glittering.
- Cars must fill the picture: from above or behind they get tiny quickly. line drawings of a camera (`tools/wire.py`, car boxes only) are
  enough to find the angle before anything is rendered.
- The hidden wall that gives the white car something dark to mirror (`cars4.py`) has to follow the road; where it crossed the bend the car went black.
- People behind glass have to be placed picture by picture, and a prop that carries a joke (the poodle's single salad leaf) must be in full view while
  its word is spoken: check a frame at the time of that word.
- A body that sinks over standing wheels pushes the tyres through the fenders. `cars4.tuck` lets the tyres exist only inside the wheel arches.
  `PATCH=w cars4.py ...` (`r` for the red car) renders just the fenders again; `film4.patched` lays them over the first pictures.
- Whoever drives past the lens would come back upside down at the edge: `film4.frame` drops everybody behind the lens.
- The red car's wheel arch broke through its fender as a thin black crack: `film4.unslit` closes it with the paint around it, only seen from the front.
- In a close-up through the windscreen hide the legs (`act4b.lap`). The moment the boss realises needs his whole face above the windscreen frame,
  so he jumps up from his seat.
- Marks and light trails on the road are only drawn for points in front of the lens, and never over a car (colour and alpha both masked).
- Frame workers hand freed memory back after every frame (`malloc_trim`); without it one worker grew from 1.5 to 6.6 GB and was stopped by the system.
  Four workers can still run out of 16 GB in the driving pictures (up to 4.6 GB each); three are safe.
