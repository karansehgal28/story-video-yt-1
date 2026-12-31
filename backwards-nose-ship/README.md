# Why Some Ships Have Their Nose On Backwards (ship short)

A 56-second vertical short: flat 2D cartoon characters in a detailed 3D world, a shipyard, an oil rig, a harbour and a storm at sea.
Everything is made by code, there are no AI pictures. The story is a cartoon, the backwards nose is real: more than 100 ships have been ordered
with one. The ships and companies in the story are made up and carry no real logo.

It uses the studio from `../jet-engine-teeth/` (unpacked in `/home/claude/jet`) and the films from `../bullet-train-nose/`
(`/home/claude/jet/train`), `../supercar-fan/` (`/home/claude/jet/car`), `../submarine-wheels/` (`/home/claude/jet/sub`) and
`../rocket-waffles/` (`/home/claude/jet/rkt`). Copy this folder to `/home/claude/jet/ship`. Folders that are not in git (`plates/`, `layers/`,
`frames/`, `frames3d/`, `tex/`, `pv/`, the voice recordings) are filled when the steps below run.

## Making the film

1. **Voice** (`voice/`): the take is trimmed at its pauses (never sped up) into `vo_n.wav`, `vo_b.wav`, `words.json` and `lines.json`. Every cut
   sits on the start of a word, so a new recording only moves the cuts.
2. **Plan** (`plan.py`): script, the 44 pictures, their cameras and sets. `python plan.py` prints the list with times. `motion7.py` says where
   the ships and the rig are in each picture and how they ride the waves.
3. **Sea** (`ocean.c`, once): `gcc -Ofast -march=native -fopenmp -shared -fPIC ocean.c -o libsea.so -lm`. `ocean.py` makes the waves
   (storm, giant, grey, clear), their foam and light, for every frame.
4. **Textures** (once): `signs7.py`.
5. **Small previews**: `plates7.py .33 plates_s shot ...` and `layers7.py .4 6 layers_s shot ...`, then
   `still7.py <width> <out.jpg> <cols> shot:u ...` shows pictures with acting (`BARE=1`: without). Small layers go stale when a camera or a ship's
   path changes: throw them away and make them again, or the ship seems to float next to its own windows.
6. **Plates** (`plates7.py .9 plates shot ...`): full-size colour + depth of the standing sets, 1 to 4 minutes each on 4 cores. `34h` is the
   roof with the hole, `28s` the door when it is shut. `tools/cover.py` shows if a camera move looks past the edge of its plate.
7. **Ships and rig** (`layers7.py .9 12 layers shot ...`): see-through layers, 1 to 6 pictures per shot. `film7` moves their pixels in 3D for the
   frames in between and puts them into the sea, the water line is worked out per pixel.
8. **Scissors through wrapping paper** (`wrap7.py .82 10 frames3d/26 27`): picture 26, every frame rendered in 3D.
9. **Frames** (`w7.sh <workers>`): workers render every picture whose plates and layers are finished and start again by themselves when the code
   changes. Finished frames are kept: `tools/redo.py shot ...` throws the frames of a picture away so they are made again.
10. **Sound** (`audio/`): `score7.py` (a sea shanty in six-eight: concertina, tin whistle, banjo, frame drum, boots, a tuba for the boss),
    `sfx7.py` (283 effects), `mix7.py` (voice on top, -14 LUFS), `listen7.py master.wav` (speech recognition) proves that every word can be heard.
11. **Video**: `finish7.py frames <out.mp4>` puts the captions on (`captions7.py`) and encodes. `voice/srt7.py <out.srt>` makes the subtitles.

## Files

- `sdim.py`, `ydim.py`, `pdim.py`, `hdim.py`: sizes of ships, yard, port and hall, shared by 3D and 2D code
- `ships.py`: both ships and their cargo; `oil.py`: the rig and its deck; `yard.py`, `port.py`, `rooms7.py` (bridge, toilet, hall, pool); `sets7.py`
  picks and renders them
- `cast8.py`: toilet rolls, scissors, frying pan, egg, newspaper, turned-out pockets, rig workers, sailors, captain, the man in the pool
- `act7.py` (pictures 01 to 13), `act7b.py` (14 to 34): the acting, one function per picture
- `kit7.py`: spray, wakes, belly-flop water, foam blown off the waves, paper ribbons, flying rolls
- `film7.py`: puts plates, layers, sea, cast, shadows, focus and colour together; `make7.py`: cuts and frames
- `tools/`: `progress.py` (what is still missing), `redo.py`, `cover.py`, `glitch.py` (jumps, black or frozen frames), `look.py` (one sheet of
  finished frames), `capsheet.py`; `samples.py` + `page/gen.py`: samples page

## Things learned

- Water that a hull throws up must start at the height of the water that is really there (`OC.height`), most of it at the nose. Started at sea level
  zero it seems to hang on the side of the ship.
- Look at every moving picture at five to seven moments. A still of the middle hid a window that slid off its ship and spray in the wrong place.
- A push-in with one plate from the middle of the move shows smeared edges at its start. `plan.PUSH(a)` starts the same move a little later.
- Someone who sits needs his legs or something on his lap in the picture, or he floats.
- The round window only tells the story when the rig is seen in it, so the boss stands at the edge of that picture.
- Props from an earlier film stay switched on (the boss kept his blue teeth from the pen): check faces in the first stills.
