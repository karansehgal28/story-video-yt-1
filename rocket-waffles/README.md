# Why SpaceX Rockets Have Giant Metal Waffles (rocket short)

A 76-second vertical short: flat 2D cartoon characters in a detailed 3D world, a rocket hangar on the Florida coast, a landing ship and a diner.
Everything is made by code, there are no AI pictures. The story is a cartoon, the metal waffles are real: grid fins steer a falling rocket back
to its ship. The company in the story has no name and there is no real logo on the rocket.

It uses the studio from `../jet-engine-teeth/` (unpacked in `/home/claude/jet`) and the films from `../bullet-train-nose/`
(`/home/claude/jet/train`), `../supercar-fan/` (`/home/claude/jet/car`) and `../submarine-wheels/` (`/home/claude/jet/sub`). Copy this folder to
`/home/claude/jet/rkt`. Folders that are not in git (`plates/`, `layers/`, `frames/`, `tex/`, `pv/`, the voice recordings) are filled when the
steps below run.

## Making the film

1. **Voice** (`voice/`): the take is trimmed at its pauses (never sped up) into `vo_n.wav`, `vo_b.wav`, `words.json` and `lines.json`. Every cut
   sits on the start of a word, so a new recording only moves the cuts.
2. **Plan** (`plan.py`): script, the 55 pictures, their cameras and sets. `python plan.py` prints the list with times and flags every picture
   over 2 seconds. `motion6.py` says where the rockets, the waffles and the red car are in each picture.
3. **Textures** (once): `signs6.py`.
4. **Small previews**: `plates6.py .33 plates_s shot ...` and `layers6.py .33 6 layers_s shot ...`, then
   `still6.py <width> <out.jpg> <cols> shot:u ...` shows pictures with acting (`BARE=1`: without).
5. **Plates** (`plates6.py .9 plates shot ...`): full-size colour + depth for every camera move, 1 to 4 minutes each on 4 cores. Picture 50
   changes over to the plates of `50h` (roof with the hole) when the boss breaks through, so render both.
6. **Moving things** (`layers6.py .9 12 layers shot ...`): see-through layers of the rockets, waffles and the car, 2 to 9 pictures per shot.
   `film6` moves their pixels in 3D for the frames in between.
7. **Frames** (`w6.sh <workers>`): workers render every picture whose plates and layers are finished (2 to 3 seconds each) and start again by
   themselves when a picture's code changes. `tools/redo.py shot ...` throws the frames of a picture away so they are made again.
8. **Sound** (`audio/`): `score6.py` (surf tune: twangy guitar with spring reverb, combo organ, steel guitar for what sinks, theremin for space),
   `sfx6.py` (439 effects), `mix6.py` (voice on top, -14 LUFS), `listen6.py master.wav` (speech recognition) proves that every word can be heard.
9. **Video**: `finish6.py frames <out.mp4>` puts the captions on (`captions6.py`) and encodes. `voice/srt6.py <out.srt>` makes the subtitles.

## Files

- `rdim.py`, `cdim.py`, `odim.py`, `hdim.py`: sizes of rocket, coast, other sets and hangar, shared by 3D and 2D code
- `rocket.py`: his rocket (four waffles, folding), the smooth ones, legs; `car7.py`: the red roadster of the hand-out-of-the-window picture
- `hangar.py`, `coast.py`, `other.py` (ship, control room, air, edge of space, sea bed, TV), `flo.py` (Florida plants, houses, sky); `sets6.py`
  picks and renders them
- `cast7.py`: pen and ink, waffles, plate, bill, calculator, toy rocket, syrup man, waitress, newsreader, fisherman; `kit6.py`: rocket flame,
  smoke, vapor trails, gusts of wind, pictures wrapped round the hull
- `act6.py` (pictures 01 to 19), `act6b.py` (20 to 50): the acting, one function per picture
- `film6.py`: puts plates, layers, cast, shadows, sea, focus and colour together; `make6.py`: cuts and frames
- `tools/`: `progress.py` (what is still missing), `redo.py`, `glitch.py` (jumps, black or frozen frames), `look.py` (one sheet of finished frames),
  `pics.py` + `page/gen.py` (samples page), `capsheet.py`

## Things learned

- The normal rocket has to lose twice in the story (the sea, the diner), so its smoothness must be seen: chrome-bright hull, the bird slides off.
- "Like your hand out a car window" needs a real car at real speed. The background gets motion blur, the driver stays sharp (`f.mbg`).
- A camera that drives along a street goes through tree trunks if nobody checks: test five moments of every long move.
- Bright metal waffles look like lamps in front of a white sky: press down only the wide bright areas, not the small glints (`s42`).
- Pictures lying on a table seen from above need a finer grid (`kit6.panel`, 9 x 9 points), or they fold.
- A rocket that turns round must turn round its own middle (`motion6.flip26`), not round its nose.
- The same goes for text on a sign seen at an angle (menu board, syrup label): with only two triangles the letters bend and the last one can vanish.
- A sticker on the hull that lies over a seam needs more `slack` in the depth test, or the thicker section covers half of it.
- Somebody who turns round needs the same clothes from behind (`cast7.behind(long=True)`).
- Smoke and dust look best with a light shadow colour; dark shadows make them look like stone.
- Four frame workers ran out of memory on pictures 36, 37 and 50 (16 GB machine). Use three.
