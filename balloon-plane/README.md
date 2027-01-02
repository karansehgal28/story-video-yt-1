# Why Some Planes Have Balloons on Their Wings (balloon plane short)

A 58-second vertical short: flat 2D cartoon characters in a detailed 3D world, a snowed-in mountain town, a wooden hangar, two propeller planes and
an ice cloud. Everything is made by code, there are no AI pictures. The story is a cartoon, the balloons are real: many medium-sized planes have
rubber strips on the front edge of the wings that puff up and break the ice off.

It uses the studio from `../jet-engine-teeth/` (unpacked in `/home/claude/jet`) and the films from `../bullet-train-nose/`
(`/home/claude/jet/train`), `../supercar-fan/` (`/home/claude/jet/car`), `../submarine-wheels/` (`/home/claude/jet/sub`) and
`../rocket-waffles/` (`/home/claude/jet/rkt`). Copy this folder to `/home/claude/jet/wing`. Folders that are not in git (`plates/`, `layers/`,
`spr/`, `frames/`, `tex/`, `pv/`, the voice recordings) are filled when the steps below run.

## Making the film

1. **Voice** (`voice/`): `fit.py <take.mp3>` trims the pauses (the take is never sped up) and writes `vo_n.wav`, `vo_b.wav`, `words.json` and
   `lines.json`. Every cut sits on the start of a word, so a new recording only moves the cuts.
2. **Plan** (`plan.py`): script, the 43 pictures, their cameras and sets. `fly=` moves the lens along with the planes. `motionw.py` says where both
   planes are, how much ice they carry and how full the balloons are.
3. **Small previews**: `platesw.py .25 plates_s shot ...` and `layersw.py .34 10 layers_s shot ...`, then
   `stillw.py <width> <out.jpg> <cols> shot:u ...` shows pictures with acting.
4. **Plates** (`platesw.py .85 plates shot ...`): full-size colour + depth of everything that stands still, about 75 seconds each on 4 cores. The
   pictures inside the cloud are blurred anyway, so `.28` is enough for them.
5. **Planes** (`layersw.py .8 20 layers shot ...`): see-through layers, up to 8 moments a picture while ice grows; `filmw` moves their pixels in 3D
   for the frames in between.
6. **Small things** (`spritesw.py big chunk0 chunk1 chunk2 fridge sack para block0 block1`): ice, fridge, parachutes, each from many sides.
7. **Frames** (`ww.sh <workers>`): workers render every picture whose plates and layers are finished and start again by themselves when the code
   changes. Finished frames are kept: `tools/redo.py shot ...` throws the frames of a picture away so they are made again.
8. **Sound** (`audio/`): `score9.py` (a snow polka: accordion, tuba, clarinet, mandolin, sleigh bells, cowbell), `sfx9.py` (268 effects), `mix9.py`
   (voice on top, -14 LUFS), `listen9.py master.wav` (speech recognition) proves that every word can be heard.
9. **Video**: `finish9.py frames <out.mp4>` puts the captions on (`captions9.py`) and encodes. `voice/srt9.py <out.srt>` makes the subtitles.

## Files

- `dims.py`: sizes of the plane, points on the wing, the balloons; `planew.py`: both planes with ice, cracks and balloons
- `landw.py`: snow, mountains, firs, chalets, church, lamps, clouds; `setsw.py`: hangar and airfield, town, sky, cockpits; `texw.py`: signs
- `castw.py`: townspeople in woolly hats, the mayor and his hat, blanket, icicles, mugs, iced coffee, frozen bird, sprites
- `actw.py` (pictures 01 to 22 and 42), `actw2.py` (23 to 41): the acting, one function per picture
- `filmw.py` puts plates, planes, cast, shadows, focus and colour together; `makew.py`: cuts, frames
- `tools/`: `progress.py` (what is still missing), `redo.py`, `cover.py`, `glitch.py` (jumps, black or frozen frames), `look.py`, `capsheet.py`

## Things learned

- When the lens flies along with a plane, take the flight out of the motion blur, or the plane smears as if it stood still.
- Inside a cloud a plate needs no depth: one far distance keeps its soft shapes from tearing.
- A pilot behind glass is too small to read. Let him lean out of the big side window, cut off at the sill.
- Noise that is laid over the sky by angle has to be truly endless (`filmw._tex`): with a loose wrap the big cloud got a straight cut from top to bottom
  and one from side to side. Look at the background of every picture at double size before the long render.
- Balls make poor snow. One height field with noise, dropped where it meets the floor, looks like a real pile.
- Warm lamps turn turquoise into dark green; `teal()` turns it back before the haze goes on.
