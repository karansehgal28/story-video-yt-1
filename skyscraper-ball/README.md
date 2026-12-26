# The skyscraper ball (episode 2, test picture only)

Script: "The Giant Ball Nobody Is Allowed to Stop". Uses the studio from `../jet-engine-teeth/` (unpacked in `/home/claude/jet`);
copy this folder to `/home/claude/jet/ball`.

1. `tex_ball.py` paints the floor, city windows, storm sky, warning sign and party banner into `ball/tex/`.
2. `set_ball.py <w> <h> <samples> <out.exr> [noise limit]` builds the room at the top of the tower and renders one plate (colour + depth)
   from the camera in `cam.json`. 1080 1920 72 0.035 takes about 6 minutes on 4 cores, 540 960 32 0.07 about 40 seconds.
3. `cast2.py` adds the bolt cutters and the boss's party hat to the characters of episode 1.
4. `still.py <plate.exr> 1080 1920 <out.jpg>` puts the cast, rain, lightning, light beams and glints into the plate (about 5 seconds).

`build(lean=...)` tips the city outside while the room stays level; the camera roll in `cam.json` adds the rest of the tilt.
The disco spots come from a lamp inside the ball that the ball does not block (light linking).
