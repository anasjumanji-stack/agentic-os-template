---
name: motion-studio
description: Turn Claude into a motion studio with 7 free GitHub tools - Video ShotCraft (Remotion promo shots), librosa (cut on the beat), pixelfx (244 pixel-art effects), Manim (3Blue1Brown explainers), React Three Rapier (3D physics), Blender MCP (3D scenes and renders) and Lemo-Opuscar (99 film styles). Use for product promos, beat-synced reels, explainer animations, 3D product turntables, physics logo drops, pixel VFX or a short film in a named style.
---

# Motion Studio (استوديو الموشن)

Seven free projects, one router. Pick the tool from the table, run `scripts/setup.sh <tool>`, then follow that tool's
section in `references/<tool>.md`. Every script here was run and checked before it was saved; the notes on what broke
and how it was fixed are in each reference.

## 1. Pick the tool

| The request | Tool | Output |
|---|---|---|
| Product / SaaS / store promo with real page shots, 2.5D camera, SFX | **Video ShotCraft** (`references/shotcraft.md`) | Remotion MP4 |
| Cut clips or photos on the beat of a song, beat times for any video | **librosa** (`scripts/beat_cuts.py`, `references/librosa.md`) | MP4 or beats JSON |
| Fire, coins, magic, explosions, UI pops as pixel art; game sprite sheets | **pixelfx** (`references/pixelfx.md`, `scripts/pixelfx_overlay.py`) | MP4 / GIF / sprite sheet + JSON |
| Explainer: steps, charts, equations, "how it works" in 3B1B style, Arabic OK | **Manim** (`scripts/manim_explainer.py`, `references/manim.md`) | MP4 16:9 or 9:16 |
| Logo / words / products falling and colliding with real 3D physics | **React Three Rapier** (`assets/r3f-rapier`, `scripts/r3f_record.py`, `references/r3f-rapier.md`) | frame-exact MP4 or a live web page |
| 3D product on a podium, turntable, custom 3D scene | **Blender** (`scripts/blender_turntable.py`, `references/blender.md`; Blender MCP on the user's PC) | MP4 / PNG |
| A short film in a named look (ukiyo-e, risograph, blueprint, 16-bit RPG, newsreel...) | **Lemo-Opuscar** (`references/opuscar.md`) | finished film with music and voice |

Combine them: beats from librosa drive cut points in ShotCraft, Manim or Remotion; pixelfx MP4s overlay a product
video; a Blender turntable or Rapier drop becomes one shot inside a librosa-cut reel. If the user's request fits the
already-installed `video-making`, `hyperframes` or `remotion-*` skills better (talking head, captions, editing their
footage), use those and borrow only the piece needed from here (usually `beat_cuts.py`).

## 2. Ask once, then build

Before building, settle in one round of questions only what changes the result: aspect (9:16 Reels/TikTok, 1:1,
16:9), length, brand colour and name, music file (beat cuts need one), language of on-screen text. Use sensible
defaults for the rest (9:16, 15 s, 30 fps, brand colour #1F6FEB) and say which defaults were used.

## 3. Get the tool ready

```sh
sh scripts/setup.sh <tool...>      # shotcraft pixelfx opuscar librosa manim blender r3f ffmpeg7 | all
```
Clones go to `$MOTION_HOME` (default `~/motion-studio-libs`); the last lines print `KEY=path`. It installs Pango/Cairo
and Noto Arabic fonts for Manim, a static ffmpeg 7 for Lemo-Opuscar (from the `imageio-ffmpeg` wheel, because GitHub
release downloads can be blocked), Playwright for the Rapier recorder.

On the user's own PC (Claude Code or Claude Desktop on Windows/macOS), the install commands are in
`references/install-local.md`; on Windows `install/install-windows.ps1` runs them all (plugins, Blender MCP,
Python packages) and copies this skill into `~/.claude/skills`.

## 4. Quick recipes (tested)

**Beat-synced reel from clips/photos**
```sh
python3 scripts/beat_cuts.py cut song.mp3 --clips a.mp4 b.jpg c.mp4 --every 2 --duration 15 \
    --size 1080x1920 --fit contain --out reel.mp4
python3 scripts/beat_cuts.py analyze song.mp3 --every 2 --fps 30 --out beats.json   # frames for Remotion/HyperFrames
```
`--mode kick` (default) locks to the kick/bass; `beat` = librosa's full-spectrum grid (can land on hi-hats between
beats); `onset` = every hit for frantic edits. `--fit contain` keeps product photos whole over a blurred backdrop.

**Manim explainer** (no LaTeX needed; Arabic shapes and reads right-to-left)
```sh
BRIEF=brief.json manim -ql scripts/manim_explainer.py Explainer             # 480p check
BRIEF=brief.json VERTICAL=1 manim -qh scripts/manim_explainer.py Explainer  # 1080x1920 final
```
`brief.json`: `title, subtitle, points[], chart{title,labels[],values[]}, outro, accent, font, rtl`.

**3D physics brand drop**
```sh
cp -r assets/r3f-rapier ./brand-drop && cd brand-drop && npm install && npm run build
python3 <skill>/scripts/r3f_record.py --dist dist --size 1080x1920 --seconds 6 \
    --params "text=Your Brand اسم العلامة&color=#1F6FEB&count=80&seed=7" --audio sfx.mp3 --out drop.mp4
```

**Blender product turntable**
```sh
blender -b -P scripts/blender_turntable.py -- --text "Brand" --model product.glb --color "#1F6FEB" \
    --res 1080x1920 --frames 120 --preview true --out prev.mp4        # Workbench, seconds per frame
blender -b -P scripts/blender_turntable.py -- ... --still 60 --samples 32 --out look.mp4   # one Cycles frame
```
Full Cycles animations are slow on a 2-core cloud box (~20 s per 540x960 frame): render finals on the user's GPU
through Blender MCP (`references/blender.md`).

**pixelfx effect on a video, on the beat**
```sh
cd $PIXELFX && node tools/list.mjs coin && node tools/render.mjs pickups/coin-spin --sheet --opts '{"seed":3}'
python3 <skill>/scripts/pixelfx_overlay.py reel.mp4 $PIXELFX/records/pickups/coin-spin/coin-spin.png \
    --at 0.72 --at 2.6 --x 0.5 --y 0.3 --scale 8 --out reel_fx.mp4
```

**ShotCraft / Lemo-Opuscar**: these are full skills of their own. Read their guide in the clone and follow it
(`$SHOTCRAFT/SKILL.md`, `$OPUSCAR/AGENTS.md`), with the fixes in their reference file. Installed as the
`motion-studio` plugin, the upstream `pixelfx` and `lemo-opuscar` skills come with it; ShotCraft is fetched by `setup.sh`.

## 5. Check before handing over

- Look at the result: pull 3-4 frames into one contact sheet
  (`ffmpeg -i out.mp4 -vf "select='not(mod(n\,45))',scale=270:-1,tile=4x1" -frames:v 1 sheet.png`) and view it.
- `ffprobe` the file: size, fps, duration and that audio exists when music was given.
- Arabic text: check it is joined and right-to-left in the frames, not boxes or reversed letters.
- Deliver the MP4 with a one-line note of the tool, aspect and length.

## Licences

ShotCraft Apache-2.0 (its bundled SFX keep their own licences, see its `assets/`), pixelfx MIT, Lemo-Opuscar: code
MIT (`scripts/opuscar_setup.sh` is vendored from it, see `scripts/LICENSE-opuscar_setup.txt`) and docs CC BY-NC 4.0
(films made with it belong to their maker), librosa ISC, Manim MIT, react-three-rapier MIT, Blender MCP MIT,
Blender GPL. Music used in videos must be the user's or licensed for the use.
