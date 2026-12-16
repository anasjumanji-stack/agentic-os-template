---
name: motion-studio
description: Turn Claude into a 3D and motion studio with 9 free GitHub tools - Video ShotCraft (Remotion promo shots), librosa (cut on the beat), earshot (sound effects made in code, placed on the cuts), pixelfx (244 pixel-art effects), Manim (3Blue1Brown explainers), React Three Rapier (3D physics), Blender MCP + Blender Skills (94 Blender skills, product camera moves) and Lemo-Opuscar (99 film styles). Use for product promos, beat-synced reels, whooshes and hits on a video's cuts, explainer animations, 3D product shots (turntable, push-in, crane, whip), physics logo drops, pixel VFX or a short film in a named style.
---

# Motion Studio (استوديو الموشن)

Nine free projects, one router. Pick the tool from the table, run `scripts/setup.sh <tool>`, then follow that tool's
section in `references/<tool>.md`. Every script here was run before it was saved; each reference says what was
tested, where, and what broke and how it was fixed.

## 1. Pick the tool

| The request | Tool | Output |
|---|---|---|
| Product / SaaS / store promo with real page shots, 2.5D camera, SFX | **Video ShotCraft** (`references/shotcraft.md`) | Remotion MP4 |
| Cut clips or photos on the beat of a song, beat times for any video | **librosa** (`scripts/beat_cuts.py`, `references/librosa.md`) | MP4 or beats JSON |
| Sound effects on a video's cuts (whoosh, riser + hit on the reveal, land + bell on the logo); any sound from words; UI / game / film sound sets | **earshot** (`scripts/sfx_on_cuts.py`, `references/earshot.md`) | MP4 with mixed SFX, WAV/OGG files |
| Fire, coins, magic, explosions, UI pops as pixel art; game sprite sheets | **pixelfx** (`references/pixelfx.md`, `scripts/pixelfx_overlay.py`) | MP4 / GIF / sprite sheet + JSON |
| Explainer: steps, charts, equations, "how it works" in 3B1B style, Arabic OK | **Manim** (`scripts/manim_explainer.py`, `references/manim.md`) | MP4 16:9 or 9:16 |
| Logo / words / products falling and colliding with real 3D physics | **React Three Rapier** (`assets/r3f-rapier`, `scripts/r3f_record.py`, `references/r3f-rapier.md`) | frame-exact MP4 or a live web page |
| 3D product on a podium: turntable, push-in, crane, dolly arc, hero reveal, whip loop | **Blender** (`scripts/blender_turntable.py` + `scripts/blender_camera_moves.py`, `references/blender.md`) | MP4 / PNG |
| Any other Blender job: model, materials, lighting, physics, a styled scene, match a reference photo | **Blender Skills** via Blender MCP (`blender-director` → specialists; `references/blender.md`) | the scene in Blender, renders |
| A short film in a named look (ukiyo-e, risograph, blueprint, glass product, 16-bit RPG, newsreel... 99 styles) | **Lemo-Opuscar** (`references/opuscar.md`) | finished film with music and voice |

If the request fits another installed skill better, use it and borrow only the piece needed from here (usually
`beat_cuts.py` or `sfx_on_cuts.py`): product photos to a reel → `photo-to-reel`; the user's own footage edited in a
reel's style → `montage-studio`; talking head, captions → `video-making`, `hyperframes`, `remotion-*`. Their MP4s
take `sfx_on_cuts.py` as a last step (it keeps their music and adds the effects over it).

## 2. Combine them (the full studio)

The tools are built to chain. The strongest product reel uses four:
1. **Shots**: two or three Blender moves of the same product (`hero_reveal`, `whip_loop`, `push_in`), a Rapier logo
   drop, or a Manim feature card.
2. **Edit**: `beat_cuts.py cut` on the user's track, or `beat_cuts.py analyze` → `beats.json` for Remotion/HyperFrames.
3. **Sound**: `sfx_on_cuts.py --cuts beats.json` puts a whoosh on the cuts, a riser + hit on the reveal and a land +
   bell on the logo, over the music, at measured offsets.
4. **Polish**: pixelfx sparks on the hit, or the whole film in an Opuscar style instead of the plain look.
Also: an Opuscar film can take earshot sounds for anything its style's sound palette asks for and the library lacks.

## 3. Ask once, then build

Before building, settle in one round of questions only what changes the result: aspect (9:16 Reels/TikTok, 1:1,
16:9), length, brand colour and name, music file (beat cuts need one), language of on-screen text, and for a styled
film the style (show the Opuscar gallery). Use sensible defaults for the rest (9:16, 15 s, 30 fps, brand colour
#1F6FEB, launch SFX preset) and say which defaults were used.

## 4. Get the tool ready

```sh
sh scripts/setup.sh <tool...>   # shotcraft pixelfx opuscar librosa manim blender blenderskills earshot r3f ffmpeg7 | all
```
Clones go to `$MOTION_HOME` (default `~/motion-studio-libs`); the last lines print `KEY=path`. It installs Pango/Cairo
and Noto Arabic fonts for Manim, a static ffmpeg 7 for Lemo-Opuscar (from the `imageio-ffmpeg` wheel, because GitHub
release downloads can be blocked), Playwright for the Rapier recorder, earshot in its own venv.

On the user's own PC (Claude Code or Claude Desktop on Windows/macOS), the install commands are in
`references/install-local.md`; on Windows `install/install-windows.ps1` runs them all (plugins, Blender MCP,
Blender Skills, earshot, Python packages) and copies this skill into `~/.claude/skills`.
A 4 GB RAM PC: earshot base install only (no `listen` extra), Blender previews in Workbench, one render at a time.

## 5. Quick recipes

**Beat-synced reel from clips/photos**
```sh
python3 scripts/beat_cuts.py cut song.mp3 --clips a.mp4 b.jpg c.mp4 --every 2 --duration 15 \
    --size 1080x1920 --fit contain --out reel.mp4
python3 scripts/beat_cuts.py analyze song.mp3 --every 2 --fps 30 --out beats.json   # frames for Remotion/HyperFrames
```
`--mode kick` (default) locks to the kick/bass; `beat` = librosa's full-spectrum grid (can land on hi-hats between
beats); `onset` = every hit for frantic edits. `--fit contain` keeps product photos whole over a blurred backdrop.

**Sound effects on the cuts** (earshot's bank and its `launch` placement numbers)
```sh
python3 scripts/sfx_on_cuts.py reel.mp4 --plan-only                          # the plan, nothing rendered
python3 scripts/sfx_on_cuts.py reel.mp4 --cuts beats.json --reveal 6.0 --logo 13.5 --out reel_sfx.mp4
python3 scripts/sfx_on_cuts.py reel.mp4 --cues cues.json --out reel_sfx.mp4  # [{"t": 2.0, "role": "pop"}, ...]
earshot make "a wooden drawer closing, softer" -o drawer.wav                  # one sound from words
```
Default: at most 5 gestures, 0.8 s apart; the music dips 8 dB before the hit; master -14 LUFS. Without earshot it
runs on plain fallback sounds and says so: good for timing, not for delivery.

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

**Blender product shot and camera move**
```sh
blender -b -P scripts/blender_turntable.py -- --text "Brand" --model product.glb --color "#1F6FEB" \
    --res 1080x1920 --frames 120 --preview true --out prev.mp4        # turntable, Workbench, seconds per frame
blender -b -P scripts/blender_turntable.py -P scripts/blender_camera_moves.py -- --text "Brand" \
    --model product.glb --res 1080x1920 --frames 120 --render false --move whip_loop --preview true --out whip.mp4
```
Moves: `turntable push_in crane dolly_arc hero_reveal whip_loop`. Through Blender MCP send each script's text with
`ARGS` at the top (`references/blender.md`). Cycles finals are slow on a CPU (~20 s per 540x960 frame on 2 cores).

**pixelfx effect on a video, on the beat**
```sh
cd $PIXELFX && node tools/list.mjs coin && node tools/render.mjs pickups/coin-spin --sheet --opts '{"seed":3}'
python3 <skill>/scripts/pixelfx_overlay.py reel.mp4 $PIXELFX/records/pickups/coin-spin/coin-spin.png \
    --at 0.72 --at 2.6 --x 0.5 --y 0.3 --scale 8 --out reel_fx.mp4
```

**ShotCraft / Lemo-Opuscar / Blender Skills / earshot**: full skills of their own. Read their guide and follow it
(`$SHOTCRAFT/SKILL.md`, `$OPUSCAR/AGENTS.md`, `blender-director`, earshot's `skills/earshot/SKILL.md`), with the
notes in their reference file. Installed as the `motion-studio` plugin, the upstream `pixelfx` and `lemo-opuscar`
skills come with it; the others are fetched by `setup.sh` or installed as their own Claude Code plugins.

## 6. Check before handing over

- Look at the result: pull 3-4 frames into one contact sheet
  (`ffmpeg -i out.mp4 -vf "select='not(mod(n\,45))',scale=270:-1,tile=4x1" -frames:v 1 sheet.png`) and view it.
- Sound: draw a spectrogram (`ffmpeg -i out.mp4 -lavfi showspectrumpic=s=1400x260:legend=0 spec.png`) and check each
  effect sits on its cut; read `<out>.sfx.json`; `ebur128` loudness about -14 LUFS, true peak under -1 dBTP.
- `ffprobe` the file: size, fps, duration and that audio exists when music was given.
- Arabic text: check it is joined and right-to-left in the frames, not boxes or reversed letters.
- Deliver the MP4 with a one-line note of the tools, aspect and length.

## Licences

ShotCraft Apache-2.0 (its bundled SFX keep their own licences, see its `assets/`), earshot MIT (sounds it makes are
the user's), pixelfx MIT, Lemo-Opuscar: code MIT (`scripts/opuscar_setup.sh` is vendored from it, see
`scripts/LICENSE-opuscar_setup.txt`) and docs CC BY-NC 4.0 (films made with it belong to their maker), librosa ISC,
Manim MIT, react-three-rapier MIT, Blender MCP MIT, Blender Skills MIT, Blender GPL. Music used in videos must be the
user's or licensed for the use.
