# Video ShotCraft (Vincentwei1021/video-shotcraft, Apache-2.0)

A Claude Code / Codex skill for cinematic product videos in Remotion: 100+ shot recipe cards with demo code,
a finished 36 s template (Ink Press, 1920x1080@30), reusable components, Freesound SFX sourcing, beat sync.
Gallery of every shot: https://vincentwei1021.github.io/video-shotcraft/

## Get it
`sh scripts/setup.sh shotcraft` → `SHOTCRAFT=<path>` (clone + `npm install` in `template/`).

## Use it
1. Read `$SHOTCRAFT/SKILL.md` fully and follow it. It is written in Chinese; reply to the user in their language.
2. It has three modes; ask the user which unless they already said:
   - **Template** (Ink Press): swap screenshots, copy and brand into the 10-shot template → `template/TEMPLATE.md`.
   - **Free creation**: the agent decides look, shot mapping, storyboard and sound and goes to the final cut → `references/pipeline.md`.
   - **Co-creation**: user approves brief, direction, shot mapping, storyboard → `references/guided-free-creation.md`.
   Naming Ink Press or naming shot cards counts as choosing.
3. Point the user to the gallery to pick shot cards by name.
4. For a store (Shopify): capture real pages (product, collection, cart) as the "product UI" footage.

## Fixes found when testing in a 2-core cloud box
- `Error: Maximum for --concurrency is 2`: the template's `remotion.config.ts` sets 4. Pass `--concurrency=1`
  (or the core count) on every `remotion still` / `remotion render`.
- Point Remotion at the installed browser instead of downloading one: `--browser-executable=/usr/bin/google-chrome`.
- Tested: `npx remotion still src/index.ts AiflPromo out/qa/f150.png --frame=150 --concurrency=1 --browser-executable=/usr/bin/google-chrome` renders the template frame correctly.
- Full 1085-frame render on 2 cores is slow (minutes per second of video); check stills per shot first, render the
  whole film once at the end.

## Beat sync
ShotCraft's sound-design guide fits a beat grid with librosa. Use `scripts/beat_cuts.py analyze song.mp3 --fps 30
--every 2 --out beats.json` and place shot boundaries on `segments[].from_frame`.
