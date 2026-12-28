# Why Some Submarines Have Wheels (submarine short)

A 73-second vertical short: flat 2D cartoon characters in a detailed 3D world, a small Norwegian harbor and the sea bed in front of it.
Everything is made by code, there are no AI pictures. The story is a cartoon, submarines with wheels are real: the NR-1 drove over the sea bed
on truck tires for almost 40 years.

It uses the studio from `../jet-engine-teeth/` (unpacked in `/home/claude/jet`), the train film from `../bullet-train-nose/`
(`/home/claude/jet/train`: characters, plants, sound tools) and the car film from `../supercar-fan/` (`/home/claude/jet/car`: cast cards, cuts,
focus, sheets). Copy this folder to `/home/claude/jet/sub`. Folders that are not in git (`plates/`, `layers/`, `frames/`, `tex/`, `pv/`, the
voice recordings) are filled when the steps below run.

## Making the film

1. **Voice** (`voice/`): `cmp.py` compares two takes word by word, `fit.py` trims the pauses of the chosen one (the voice is never sped up) and
   writes `words.json`, `lines.json` and the clean voice files. Every cut sits on the start of a word, so a new recording only moves the cuts.
2. **Plan** (`plan.py`): script, the 56 pictures, their cameras and sets. `python plan.py` prints the list with times and flags every picture
   over 2 seconds. `motion5.py` says where the submarines, the truck and the anchor are in each picture.
3. **Textures** (once): `signs5.py` (all signs, English under the Norwegian), `wheeltex.py` (the truck wheels).
4. **Small previews**: `plates5.py .33 plates_s shot ...` and `layers5.py .33 6 layers_s shot ...` make small test plates and layers.
   `SMALL=1 still5.py <width> <out.jpg> <cols> shot:u ...` shows pictures with acting. `SMALL=1 make5.py 0 2180 <dir> .25 6 jpg` makes the whole
   film small with its cuts (2 minutes), `anim.py <dir> <out>` puts it on contact sheets. This is where most mistakes show up.
5. **Plates** (`plates5.py 1 plates shot ...`): full-size colour + depth for every camera move. 20 to 60 seconds each on 4 cores.
6. **Moving things** (`layers5.py 1 14 layers shot ...`): see-through layers of the submarines, truck wheels and boats, 2 to 9 pictures per shot.
   `film5` moves their pixels in 3D for the frames in between.
7. **Frames** (`w5.sh <workers>`): workers render every picture whose plates and layers are finished (3 to 6 seconds each) and start again by
   themselves when a picture's code changes. `tools/redo.py shot ...` throws the frames of a picture away so they are made again.
8. **Sound** (`audio/`): `score5.py` (harbor tune: hardanger fiddle, accordion, plucked bass, tuba, bells under water), `sfx5.py` (385 effects),
   `mix5.py` (voice on top, -14 LUFS), `listen5.py master.wav` (run in `voice/`) proves that every word can be heard.
9. **Video**: `finish5.py frames <out.mp4>` puts the captions on (`captions5.py`) and encodes. `voice/srt5.py <out.srt>` makes the subtitles.

## Files

- `craft_dim.py`, `craft.py`: the yellow submarine on truck wheels, the smooth black one, the boss's pickup, the motor boat
- `shop5.py`, `harbor.py`, `deep.py`: boat workshop, harbor (day and night), sea bed + open sea + bathroom; `sets5.py` picks and renders them
- `cast6.py`: whistle, phone, parking ticket, soap, whale, sailors, policeman, islanders; `kit5.py`: cable with light inside, sparks, bubbles, mud,
  foam, splash, northern lights, the crew behind the glass
- `act5.py` (pictures 01 to 26), `act5b.py` (09 to 12 and 27 to 50): the acting, one function per picture
- `film5.py`: puts plates, layers, cast, shadows, water, focus and colour together; `make5.py`: cuts and frames
- `noise5.py`: soft noise without Blender; `tools/`: `progress.py`, `redo.py`, `glitch.py`, `capsheet.py`

## Things learned

- Karan wants the plot first: a mission (the island's only internet cable), something to lose (his job) and a win. About six dry jokes. Realistic
  prizes and places, nothing geopolitical. Side by side with an earlier script he sees at once what each line is for.
- No whisper in this one: Karan took it out ("it doesnt fit here"). The silence of "No alarm. No call for help." comes from the music.
- Under water a yellow submarine turns green. `act5b.deep_look` makes the water clearer and puts a warm glow around it.
- A cable drawn as two halves shows a round end where they meet: draw the unbroken cable as one line (`act5b.whole`).
- Sparks read as electricity when they jump between the two ends (`kit5.zap(ends=)`), not as a star of straight lines.
- Check the first frame of every camera move: in picture 36 the lens started inside a rock.
- Small things that carry a joke (whistle, anchor, wrench) had to be drawn about 1.7 times too big to be seen on a phone.
- A windscreen inside a body with no hole in it is not there: the boss's truck got glass, a dark frame and a divider in front of the cab.
- A cartoon that stands on water or behind a bench gives itself away at the feet: put the feet out of the picture, or a small `zf` so the bench cuts
  them along its own edge.
- Under water nothing had a shadow, so the truck wheels seemed to float and their job was not clear. `film5.touch` puts dark contact, hull shade
  and tire tracks on the mud, `act5b.clods` throws lumps of mud from the tires.
- A flat round window on a curved hull must sit on the hull's surface and turn with it (`craft.big(yaw=, deep=)`), or half of it is hidden.
- After changing a model, render the plates *and* layers that show it again: `ls -t` on the plates against the model file finds forgotten ones.
