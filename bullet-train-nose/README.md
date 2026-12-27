# Why Some Trains Have Giant Noses (bullet train short)

A 66-second vertical short: flat 2D cartoon characters in a detailed 3D world. Everything is made by code, there are no AI pictures.
It uses the studio from `../jet-engine-teeth/` (unpacked in `/home/claude/jet`); copy this folder to `/home/claude/jet/train`.
Folders that are not in git (`plates/`, `layers/`, `frames/`, `tex/`, `pv/`) are filled when the steps below run.

## Making the film

1. **Voice** (`voice/`): `fit.py` finds the words of the script in the recording, trims the pauses (the voice is never sped up) and writes
   `words.json`, `lines.json` and the clean voice files. Every cut sits on the start of a word, so a new recording only moves the cuts.
2. **Plan** (`plan.py`): script, the 51 pictures, their cameras and sets. `python plan.py` prints the list with times.
   `moves.py` says where the moving trains are in each picture.
3. **Small previews**: `pvv.py` renders a small test plate per picture into `pv/` (some act on the depth of these: keep them).
   `still3.py <width> <out.jpg> <cols> shot:u ...` shows pictures with acting; `one3.py <dir> shot:u ...` one full-size frame.
4. **Plates** (`plates.py <scale> shot ...`, all of them: `plates_all.sh`): full-size colour + depth at the start and end of every camera
   move. Workshop about 1 minute each, valley 2 to 3 minutes each on 4 cores.
5. **Moving trains** (`trains.py`, all of them: `trains_all.sh`): see-through layers, one picture every 2 to 8 frames.
   `film3.train_now` moves their pixels in 3D for the frames in between.
6. **Frames** (`w3.sh <workers>`): workers render every picture whose plates and trains are finished (about 4 seconds each) and start
   again by themselves when a picture's code changes. Delete the frames of a picture to have it redone.
7. **Sound** (`audio/`): `score3.py` (music), `sfx3.py` (effects), `mix3.py` (voice on top, -14 LUFS), `listen3.py master.wav` proves that every
   word can be heard. Everything takes its times from `plan.py`.
8. **Video**: `finish3.py frames <out.mp4>` puts the captions on (`captions3.py`) and encodes. `voice/srt3.py <out.srt>` makes the subtitles.

## Files

- `land.py`, `flora.py`, `set_valley.py`: valley with rice terraces, village, tunnel and station (plants are instanced leaf cards)
- `shop.py`, `cabin.py`, `cutaway.py`, `pond.py`: workshop, inside the train and farmhouse window, cut-open mountain, pond (not used)
- `train3d.py`, `round3d.py`, `plane12.py`: long-nosed train, round-nosed train, airliner
- `signs3.py`: every sign, with English under the Japanese
- `cast3.py`, `cast4.py`: extra characters (bird, cat, mole, grandma, newspaper readers)
- `act3.py`, `act3b.py`: the acting, one function per picture; `fx3.py`: air, fire, banner, leaves, blast
- `film3.py`: puts plates, trains, cast, shadows, air, focus and colour together; `make3.py`: cuts and frames
- `frame.py`, `prev.sh`, `full.sh`: the first four sample frames

## Things learned

- Angles for `box`, `cyl`, `quad` and `Bag.put` are in degrees.
- Distance mist: outlines against the open sky use the depth of the nearest neighbour, all other outlines their own depth.
- Trains need only a few renders per picture: colour + depth moved in 3D can't be told from a real render 2 to 8 frames away.
- Place characters by the pixel where they should stand (`gp`, `stand`), farther away when the camera moves in, so they stay in the picture.
- The two ends of the sky panorama must match (`set_valley.sky` blends them), or every view away from the tunnel has a hard edge in its clouds.
- Between two cars the moved pixels leave a slit nobody rendered; `film3.gangway` shuts it with dark instead of showing the trees behind.
- The boss frowns by default: give him `browA=0.0` whenever he is happy. A hand behind the ear is `hr=(1.55, 0.40), rr=-118`.
- The first pull on the wrench already starts in the last picture (`act3.s47`), so the replay has no jump.
- Flowers close to the lens show their facets: focus farther away with a stronger blur (`f.focus = 22; f.dofk = 1.3`, picture 39).
- White paint takes on the colour of the ground next to it: `act3b.white` brings it back, `fill` lifts the shade, `vivid` gives a passing train its colours.
- Check who is where before drawing a crowd: nobody can ride the train and stand at the other end of the tunnel in the same second.
- A test frame needs every plate of its picture, otherwise the uncovered edge is black.
