# pixelfx (patch-gg/pixelfx, MIT)

244 pixel-art effects in 21 categories (fire, explosions, water, ice, lightning, sci-fi, melee, impacts, projectiles,
spawn and death, arcane, holy, shadow, status, nature, weather, UI, pickups, transitions, critters), each one small
dependency-free JS file. Gallery: https://patch-gg.github.io/pixelfx/  Method: draft → render → look → refine.

## Get it
`sh scripts/setup.sh pixelfx` → `PIXELFX=<path>`. Only Node 18+ is needed (ffmpeg for GIF/MP4).

## Commands (run inside $PIXELFX)
| | |
|---|---|
| `node tools/list.mjs coin` | search ids, names, tags |
| `node tools/render.mjs fire/torch` | contact sheet `records/fire/torch/contact.png`: look at it |
| `... --mp4 --scale 6` / `--gif` | motion preview |
| `... --sheet` | transparent PNG sprite sheet + Aseprite-style JSON (Godot, Unity, Phaser, video overlay) |
| `... --opts '{"palette":["#102","#215","#43a","#8cf","#fff"]}'` | recolour; also `seed`, `flip`, `angle`, `light`, effect knobs |
| `node tools/new.mjs magic/my-burst` | start a new effect; then render, look, refine |
| `node tools/check.mjs <id>` | catches drawing outside the canvas, one-shots that don't end empty |
| `node tools/act.mjs <id>` | effect acted out by a character (wind-up, freeze on contact, recovery) |

## Into a video
`python3 scripts/pixelfx_overlay.py video.mp4 $PIXELFX/records/<cat>/<name>/<name>.png --at 1.2 --at 3.6 --x 0.5 --y 0.35 --scale 8 --out out.mp4`
Whole-number `--scale` keeps pixels crisp (nearest neighbour). Tested: a coin-spin hit at two beat times on a
1080x1920 reel, transparent background, audio kept.

Brand recolour for a store: take the brand ramp dark→bright, e.g. blue `["#06122b","#0b2a66","#1F6FEB","#79b8ff","#ffffff"]`.

The upstream repo also ships its own Claude skill (`skills/pixelfx/SKILL.md`) with the full authoring method
(`docs/AUTHORING.md`); read it before making a new effect from scratch.
