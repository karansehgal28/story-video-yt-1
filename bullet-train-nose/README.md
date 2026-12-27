# The train with the long nose (sample frames)

Sample frames for the bullet train short ("Why Some Trains Have Giant Noses"). Uses the studio from `../jet-engine-teeth/` (unpacked in `/home/claude/jet`);
copy this folder to `/home/claude/jet/train`. All pictures are made by code; `tex/` and `out/` are filled on the first run.

1. `land.py` holds the shape of the valley (`height(x, y)`): tunnel at the origin, track along y, rice terraces, farmhouse yards.
2. `flora.py` grows the plants from small leaf cards: cedars, leafy trees, bamboo, hydrangeas, ferns, grass, ivy, wildflowers.
   `scatter()` puts thousands of copies of one plant into the scene without using more memory.
3. `train3d.py` builds the train with the 15 m nose and paints it in the kingfisher's colours. `build(tip, heading, cars)`.
4. `set_valley.py <shot> <w> <h> <samples> <out.exr> [noise limit]` builds the valley and renders one plate (colour + depth).
   Shots (camera, train position, what is left out) are in `SHOTS`: `wide`, `nose`, `exit`, `ear`.
   1080 1920 40 0.05 takes 2 to 3 minutes on 4 cores, 486 864 12 0.2 about 25 seconds.
5. `cast3.py` draws the kingfisher (sitting and flying), the sleeping cat and the villagers' ear muffs.
6. `frame.py <shot> <plate.exr> 1080 1920 <out.jpg>` adds mist, distance haze, sun shafts, the flat 2D cast and the colour grade (about 8 seconds).

`prev.sh` renders small previews side by side, `full.sh` the full-size plates.

Angles for `box`, `cyl`, `quad` and `Bag.put` are in degrees. Mist: outlines against the open sky use the depth of the nearest
neighbour, all other outlines their own depth, softened by a pixel. Without that, treetops get a dark, jagged outline. In the close
views thin gaps between the tunnel stones count as near, or the mist draws white lines there.
