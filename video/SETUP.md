# Cartoon 3D short: project setup

- Skill: `.claude/skills/cartoon-3d-short/` in this repo (adapted from the MIT claude-animated-shorts skill).
- Remotion 4 project with three.js. The bridge template is copied to `src/videos/bridge/` and registered as `BridgeShort` in `src/Root.tsx`.
- Helper scripts are in `scripts/`. `bridge-stills.mjs` was adapted for Linux: set `CHROME_PATH` to use a specific browser, and `REMOTION_GL=swangle` for software GL when there is no GPU.
- Python: numpy, scipy, Pillow. Also ffmpeg/ffprobe.
- Kenney CC0 models: all 26 used by the bridge template are in `public/bridge/kenney/` (Nature Kit + Fantasy Town Kit; the Fantasy Town GLBs share `Textures/colormap.png`). Licence files are alongside. More models from the kits can be added the same way.

Test still:
  REMOTION_TMP=/home/user/remotion-tmp REMOTION_GL=swangle node scripts/bridge-stills.mjs out/bridge/x_ 100 0.5
Final render:
  npm run render:bridge
