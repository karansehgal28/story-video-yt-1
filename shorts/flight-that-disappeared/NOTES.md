# The Flight That Disappeared: production notes

A fictional two-part story short (Part 1 ends on "Thirty-one people boarded Flight 412. Thirty-two walk off.",
Part 2 opens on the same line). Made with the `cartoon-3d-short` skill (`.claude/skills/cartoon-3d-short/`).

## Layout
- `shorts/flight-that-disappeared/SCRIPT.md`: the approved two-part script (v2).
- `shorts/flight-part1/`, `shorts/flight-part2/`:
  - `SCRIPT.md` (voice text, "Flight Four-Twelve" spelled out for the TTS), `SCRIPT_captions.md` (caption spelling, "412").
  - `voice/words.json` word timings (Piper `en-us-ryan-high`, length_scale 0.9); the WAVs are not committed.
  - `audio/cues.md` sound cue sheet + levels; `audio/mix.wav` is not committed.
  - `captions.ass` Inter SemiBold captions, burned in by `finish.sh`.
- Scene: `video/src/videos/flight/` (both parts share one world; `setPart(1|2)` switches shots, cameras and staging).
  Compositions `Flight1Short` (1956 frames) and `Flight2Short` (2018 frames), 30 fps, 1080x1920 design, rendered at 1440x2560.
- Sound: `production/audio/flight_audio.py <1|2>` (score + SFX + mix, -15 LUFS, true peak -1.2 dBTP).

## Rebuild
```
python3 production/tools/make_voice.py ...            # narration (see the skill), then words.json
python3 production/audio/flight_audio.py 1             # and 2
python3 production/tools/make_captions.py shorts/flight-part1/SCRIPT_captions.md shorts/flight-part1/voice/words.json \
        shorts/flight-part1/captions.ass shorts/flight-part1/voice/voice.wav
cd video && ./scripts/render_chunks.sh Flight1Short flight-part1 1956 20
./scripts/finish.sh flight-part1 ../shorts/flight-part1/audio/mix.wav ../shorts/flight-part1/captions.ass
```
In a cloud container `video/remotion.config.ts` uses the pre-installed headless shell (Remotion can't download its own).
Software GL renders the 2K picture at about 4 s a frame on 4 cores.

## Look decisions
- Night / fog / lamp light presets added for this story; fog thickens across Part 1 and clears for the starry beach in Part 2.
- Captain Ruth Calloway wears shoulder-length hair under her cap so she reads as a woman at a glance.
- The stranger in the doorway is a flat black silhouette with a fedora (the cliffhanger), revealed as the fisherman in Part 2.

## v2 (2026-12-21, after review)
- Detail pass: new plane model (plane.ts), cockpit and cabin interiors (interiors.ts), airport/beach/tower-room
  detail (env.ts), search boats (boats.ts), globe with coastlines and a meridian ring; textures in detail.ts.
- No narration: `python3 production/audio/flight_audio.py <1|2> --no-voice` -> audio/mix_novoice.wav (music + SFX,
  SFX +4 dB, no ducking, -15 LUFS). Captions unchanged (timing still from voice/words.json).
- Render: 50-frame chunks at 1440x2560, then
  `./scripts/finish.sh flight-partN ../shorts/flight-partN/audio/mix_novoice.wav ../shorts/flight-partN/captions.ass`.
  About 3.5 s/frame (P1 ~1 h 55 min, P2 ~1 h 55 min). QA: -15.0 / -15.1 LUFS, TP -1.2, no black frames.
