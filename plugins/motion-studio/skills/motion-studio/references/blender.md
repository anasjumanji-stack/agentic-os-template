# Blender: Blender MCP + Blender Skills + product camera moves

Three layers, use them together:

| Layer | What it is | For |
|---|---|---|
| **Blender MCP** (ahujasid/blender-mcp, published as `mcp-for-blender`, MIT) | Claude drives a running Blender on the user's PC | running any Blender Python, looking at the result |
| **Blender Skills** (arjun988/blender-skills, MIT, 94 skills) | how a senior technical artist works in Blender, per discipline and style | modelling, materials, lighting, rendering, camera, physics, VFX, 40+ art styles |
| **This skill's scripts** | tested product-shot scenes and camera moves | turntables and camera moves for a store product, headless or through MCP |

## Blender MCP
Tools: `execute_blender_code` (Python in the live Blender), `look` (viewport / camera / multi-angle sheet /
animation strip, solid or rendered), `get_scene_info`, `search_assets` + `import_asset` (Poly Haven HDRIs and
textures, Sketchfab, Poly Pizza), `generate_3d` (Tripo, Hunyuan3D, Hyper3D Rodin, Meshy; needs keys or their premium
plan), `generate_image`, `generate_video`, `get_addon_status`.
Install (see `install-local.md`): Blender 3.0+, then `uvx mcp-for-blender setup` (adds a `blender` entry to Claude
Desktop / Claude Code, installs and enables the addon). Restart Claude, open Blender (N panel → MCP for Blender →
Start MCP Server if it is not running).

## Blender Skills (94 skills, one director)
`blender-director` reads the request, writes a short production brief and calls the specialists in order, all
through Blender MCP. Install in Claude Code:
```sh
claude plugin marketplace add arjun988/blender-skills
claude plugin install blender-skills@blender-skills
```
(or `sh scripts/setup.sh blenderskills` clones it; copy `.claude/skills/*` into a project's `.claude/skills/`).
The ones that matter for store and ad work:

| Need | Skills |
|---|---|
| a product that looks expensive | `lookdev`, `materials`, `lighting`, `rendering`, `realistic-style` |
| camera language (lens, framing, moves) | `camera-cinematography`, `animation` |
| things falling, cloth, liquids, particles | `physics-sim`, `cloth-sim`, `vfx-fx`, `geometry-nodes` |
| a whole set around the product | `scene-assembly`, `set-dressing`, `archviz`, `environment-artist` |
| a stylised look | `lowpoly-style`, `stylized-style`, `isometric-style`, `cartoon-style`, `minimalist-style` ... |
| match a reference photo | `blender-director` → its reference-image-match loop (camera first, screenshot compare) |
| make or clean a model | `prop-artist`, `vehicle-artist`, `hard-surface`, `retopology`, `uv-workflow`, `asset-optimization` |

They are game-art focused: for a store reel, take their lighting, material and camera rules and render with this
skill's scenes; skip polycount budgets and engine exports unless the user wants a game asset.

## Product shots (this skill's scripts)
`scripts/blender_turntable.py` builds the studio: dark floor, podium with an emissive brand-colour rim, the product
(or a bevelled stand-in), 3D brand text sized to the frame, key/fill/rim area lights, camera with depth of field.
`scripts/blender_camera_moves.py` then replaces the motion with one of six moves:

| `--move` | Shot | Good for |
|---|---|---|
| `turntable` | product turns 360°, camera still, loops | catalogue clip, story loop |
| `push_in` | slow push to 55 % distance, product turns 40° | "look at this detail" |
| `crane` | camera rises low → high, product turns 60° | reveal, unboxing feel |
| `dolly_arc` | camera moves in while arcing -35° → +35°, product still | hero shot with parallax |
| `hero_reveal` | low and close looking up → pulls back to eye level, product turns 90° | the opening shot |
| `whip_loop` | slow turn, a fast whip with motion blur, slow out; loops | energetic reels, cut on the whip |

Arcs stay within ±35° so the brand text behind the podium stays readable. Keys are written every 4 frames from one
smootherstep curve with linear interpolation, so the motion is exactly the curve.

Headless (any machine with the blender binary):
```sh
sh scripts/setup.sh blender
blender -b -P scripts/blender_turntable.py -- --text "Your Brand" --model product.glb --color "#1F6FEB" \
    --res 1080x1920 --frames 120 --preview true --out preview.mp4      # Workbench: framing check, seconds/frame
blender -b -P scripts/blender_turntable.py -P scripts/blender_camera_moves.py -- --text "Your Brand" \
    --model product.glb --res 1080x1920 --frames 120 --render false --move crane --preview true --out crane.mp4
blender -b -P scripts/blender_turntable.py -P scripts/blender_camera_moves.py -- ... --move push_in \
    --render false --still 60 --samples 32 --out look.png               # one Cycles frame
```
Through Blender MCP: send `blender_turntable.py` with `ARGS = {"text": "...", "model": "C:/path/product.glb",
"res": "1080x1920", "render": False}`, then `blender_camera_moves.py` with `ARGS = {"move": "dolly_arc",
"frames": 120, "res": "1080x1920", "render-move": False}`; check with `look` (camera view, animation strip),
adjust, then render from Blender (Render → Render Animation).

Chain it: render two or three moves of the same product, cut them on the beat with `beat_cuts.py`, then put
effects on the cuts with `sfx_on_cuts.py` (a whoosh on each whip, a hit on the hero reveal).

## What testing showed
- Ubuntu Blender 4.0, 2 CPU cores: the distro build has no OpenImageDenoise (`Build without OpenImageDenoiser`); the
  turntable script denoises only when `bpy.app.build_options.openimagedenoise` is true, otherwise raises samples to
  48 and clamps indirect light. Orbiting the camera all the way round showed the text from behind, so the turntable
  turns the product. Long names overflowed 9:16; the text is scaled to fit. Workbench preview 24 frames 540x960
  ~14 s; one Cycles frame ~20 s; EEVEE needs a GPU/display.
- `blender_camera_moves.py` (Dec 2026): the move maths was checked without Blender for all six moves in 16:9 and
  9:16 (camera 3.1-7.5 units from the product, 0.35-3.45 high, arcs -35..+35°, whip monotonic and closing the
  loop). Blender was not available in that workspace, so the first render of a move is on a desktop install: start
  with `--preview true` and look at it before a Cycles render.
- On a 4 GB RAM PC: keep previews in Workbench, render finals at 1080x1920 with 32-48 samples, one
  render at a time, Blender closed when not in use.
