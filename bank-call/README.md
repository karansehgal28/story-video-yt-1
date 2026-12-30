# Why This Bank Didn't Know It Was Robbed (telephone robbery short)

A 73-second vertical short: a completely new flat 2D cast in a detailed 3D world of 1978 (telephone booth, secret wire room, diamond dealer,
airport, lawyer, FBI, court). Everything is made by code, there are no AI pictures. The story follows a real case of 1978; the film names neither
the man nor the bank, and the jokes, the codes and the faces are invented.

It uses the studio from `../jet-engine-teeth/` on branch `claude/project-thread-n5bpia` (unpacked in `/home/claude/jet`) and helpers of the films
`bullet-train-nose` (`/home/claude/jet/train`), `supercar-fan` (`car`), `submarine-wheels` (`sub`) and `rocket-waffles` (`rkt`) from the same branch.
Copy this folder to `/home/claude/jet/bnk`. Folders that are not in git (`plates/`, `frames/`, `tex/`, the voice recording) are filled by the steps.

A fresh cloud machine also needs: `pip install OpenEXR numba opencolorio scikit-image global-land-mask`, `apt-get install libegl1 libgl1 fontconfig`,
and `comp/look.py` must point at Blender's own colour file (`.../bpy/5.3/datafiles/colormanagement/config.ocio`).

## Making the film

1. **Voice** (`voice/`): the take is trimmed at its pauses (never sped up). `fit7.py`, `hand.py`, `hand2.py` find the word times from the known script
   without speech recognition; results in `words.json`, `lines.json`. Every cut sits on the start of a word.
2. **Plan** (`plan.py`): script, the 55 pictures, cameras, sets. `python3 plan.py` prints the list with times.
3. **Textures** (once): `signs7.py`.
4. **Small previews**: `plates7.py .33 plates_s shot ...`, then `still7.py <width> <out.jpg> <cols> shot:u ...`; `SMALL=1 tools/strip.py out.jpg 0 10`
   shows four moments of every picture, cuts included.
5. **Plates** (`plates7.py .9 plates shot ...`): full-size colour + depth, 45 to 90 seconds each on 4 cores (glass booth: longest).
6. **Frames** (`w7.sh 3`): workers render every picture whose plates are finished and restart themselves when its code changes. `tools/redo.py shot ...`.
7. **Sound** (`audio/`): `score7.py` (heist funk of 1978: wah guitar, clavinet, electric piano, congas, synth lead), `sfx7.py` (404 effects),
   `mix7.py` (voice on top, -14 LUFS).
8. **Video**: `finish7.py frames <out.mp4>` puts the captions on (`captions7.py`) and encodes. `voice/srt7.py <out.srt>` makes the subtitles.

## Files

- `crew.py`: the new cast, one drawing engine for everybody (`fig(a, P(who, ...))`): hero, bev, chip, dot, hank, law, fedA, fedB, judge
- `bits7.py`: placing people and things (`man`, `art`, `near`), props, flying money, diamonds, cords, searchlights, banners
- `act7.py` (pictures 01 to 23), `act7b.py` (24 to 48): the acting, one function per picture
- `props7.py` (telephones, booth, money, diamonds, tyre), `street7.py`, `wire7.py` (secret room), `more7.py` (all other places), `sets7.py` renders them
- `film7.py`: plates, cast, light, focus, colour; `make7.py`: cuts and frames; `tools/`: progress, redo, glitch, look, strip, sample

## Things learned

- Hundreds of small glass diamonds look like coal in a dark room. A quarter of made-up facet colours (`props7.diamond_mat`) makes them read as diamonds.
- Behind window glass the depth picture is noisy, so cartoons get speckles there: `film7.clear_glass` closes the holes.
- Rim light on a card that is cut by the edge of the picture must repeat the edge (`BORDER_REPLICATE`), or a grey stripe appears.
- A character behind a table needs legs too when the camera can see under his jacket; the table hides them by depth.
- Glide of a synth voice: use a one-pole filter, a long convolution takes 30 seconds per note.
- The union of circles in skia loses a circle in 2 to 3 of 100 frames, so the hair flickered: `crew.cloud` looks for every circle and tries again.
- `CAP=1 still7.py ...` puts the words on test pictures. Check every joke that must be read (badge, code on the palm) against them.
- Three frame workers can run out of memory when other things run; `w7.sh 1` carries on where they stopped.
