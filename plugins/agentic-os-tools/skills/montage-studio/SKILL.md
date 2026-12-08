---
name: montage-studio
description: Reel montage studio - copy the EDITING STYLE of any reel onto the owner's own videos (their face and voice stay as they are). Reads a reference reel's picture and sound into a style fingerprint (cut rhythm, hook, jump cuts and punch-in zooms, push-ins, flashes, colour grade, loudness, tempo, cuts on the beat, caption look), writes an edit recipe the owner approves, renders it with FFmpeg (silence cut, zooms, b-roll, grade, ducked music, word-by-word Arabic or English captions), then scores the style match and proves no reference frame was reused. Keeps a style library to reuse a style on every new video. Use when the user shares a reel and wants their own video edited like it, says edit my video in this style, montage, مونتاج, نفس ستايل المونتاج, عدّل فيديوي زي هاد الريل, استوديو, حدّث الاستوديو, or asks to reuse a saved style.
---

# Montage studio (استوديو المونتاج)

The reference reel teaches **how it is edited**. The owner's video supplies **everything seen
and heard**. Not one frame, sound or word of the reference goes into the result, and
`check.py` proves it.

```
reference reel ─► fingerprint.py ─► fingerprint.json + contact sheet ─► you fill look_notes
owner's clips  ─► make_recipe.py ─► recipe.json + recipe_review.md ─► owner approves
               ─► render.py (draft, then final) ─► check.py (style score + originality) ─► final.mp4
```

| Transfers (numbers and notes) | Never transfers |
|---|---|
| Shot lengths, cut rhythm, hook timing | Their footage, frames, faces, logos |
| Jump cuts, punch-in zoom size, slow push-ins, flashes | Their music, voice, sound effects |
| Colour grade (brightness, contrast, saturation, warmth) | Their words, script, captions text |
| Loudness, tempo, cutting on the beat | Signature graphics of their brand |
| Caption position, size, colours, words per line, pop | |

## Scripts

All in `scripts/` of this skill's folder (the base directory shown when the skill loads). Python
3.8+ standard library + `ffmpeg`/`ffprobe` only. Use `python` on Windows, `python3` elsewhere.
Run them by full path from the video project folder.

| Script | Does |
|---|---|
| `fingerprint.py REF --out _reference/fp` | Measures the reference; writes `fingerprint.json`, `contact_sheet.jpg`, `hook_strip.jpg` |
| `styles.py list / save FP NAME / show NAME / delete NAME` | The style library (`~/.montage-studio/styles`, or `$MONTAGE_STYLES`) |
| `make_recipe.py --style FP\|NAME --main ... --out recipe.json` | Plans the edit on the owner's clips; writes `recipe.json` + Arabic `recipe_review.md` |
| `render.py recipe.json [--draft]` | Renders (`--draft` = half size, fast) |
| `check.py final.mp4 --style ... --reference REF --recipe recipe.json` | Style score /100 + originality guard (exit 2 = reference frames or soundtrack found) |

Missing tools on Windows (give the owner the command, then stop that step):
`winget install --id Gyan.FFmpeg -e` · `winget install --id Python.Python.3.12 -e` ·
optional `winget install --id yt-dlp.yt-dlp -e` (links) and `pip install faster-whisper`
(automatic captions with word timings; `base` model, about 1 GB RAM).

## Workflow

### 0. «حدّث الاستوديو» (update)
Claude Code with the agentic-os-template marketplace: tell the owner to run
`/plugin marketplace update agentic-os-template` then restart Claude Code. As a claude.ai skill: the owner
saves the new `.skill` file over the old one. Saved styles are kept either way.

### 1. Brief
Collect: the reference (link, file, or a saved style name: run `styles.py list`); the owner's main
clips (talking to camera, product in use) in order; optional b-roll clips/photos; optional music the
owner may use (own, licensed or generated with `media-use`); caption language; an optional hook
title; the platform. Inside agentic-os, take product facts only from the owner's files in
`data/projects/` and never invent prices or claims.
Ask one short question only for what is missing; otherwise decide and say what you assumed.

### 2. Get the reference (study only)
Work in the project folder; the reference lives in `_reference/`.
```bash
yt-dlp -f "bv*[height<=720]+ba/b[height<=720]" --merge-output-format mp4 -o "_reference/ref.%(ext)s" "URL"
```
Public videos only: never pass cookies or log in. Instagram and TikTok often refuse: ask the owner
to send the reel file (screen recording is fine) and use that.

### 3. Fingerprint, then LOOK
```bash
python <skill>/scripts/fingerprint.py _reference/ref.mp4 --out _reference/fp --name <short-label>
```
Read the printed summary, then open `_reference/fp/contact_sheet.jpg` and `hook_strip.jpg`. The
numbers give rhythm, zoom and sound; the pictures give the look. Fill `look_notes` in
`fingerprint.json` (set `"filled": true`): caption position_y (0 top, 1 bottom), size (share of
frame height, ~0.04-0.06), words_per_cue, colours, box, animation (`pop`/`none`), case; plus framing,
text overlays, b-roll habits and the hook in general words. Describe; never copy their text.
If a clearly cut video shows few cuts, rerun with `--threshold 0.2`; flashes counted as cuts: `0.45`.
Then save it: `python <skill>/scripts/styles.py save _reference/fp/fingerprint.json <name>`.

### 4. Recipe and the owner's review
```bash
python <skill>/scripts/make_recipe.py --style <name> --main talk.mp4 [talk2.mp4] \
  --broll hands.mp4 product.jpg --music track.mp3 --captions auto --lang ar \
  --hook-text "<owner's own hook line>" --out edit/recipe.json
```
- **talk** mode (speech found): pauses are cut, the reference's shot rhythm sets where the zoom
  changes (alternating punch-ins, never the same zoom twice in a row), b-roll covers the picture
  while the voice continues, music is ducked under the voice.
- **montage** mode (no speech, `--mode montage --duration 15`): shots follow the reference's
  lengths, snapped to the music's beats.
- Captions: `auto` = a `.srt` next to each clip, else faster-whisper; `words.srt`; `script.txt`
  (owner's text, approximate timing); `none`.

Show the owner `recipe_review.md` (Arabic table: reference vs their video, every shot) and wait
for «ابدأ» or changes. If they already said to go ahead, or are away, render the draft anyway and
hand both over. Change requests: edit `recipe.json` (fields in `references/recipe.md`) or rerun
`make_recipe.py` with other options.

### 5. Render
```bash
python <skill>/scripts/render.py edit/recipe.json --draft    # quick look
python <skill>/scripts/render.py edit/recipe.json            # final, 1080x1920
```
Look at 3-4 frames of the draft (`ffmpeg -ss 2 -i draft_final.mp4 -frames:v 1 f.png`): caption
legibility, zoom not cutting off heads, colour. One render at a time on a weak PC.

### 6. Check, clean up, hand over
```bash
python <skill>/scripts/check.py edit/final.mp4 --style <name> --reference _reference/ref.mp4 --recipe edit/recipe.json
```
- Score 75+ = clearly the same style. Lower: the table shows the gap. Levers: shorter shots
  (`--main` with fewer pauses, or edit piece lengths), more b-roll, `grade` values, music with a
  clear beat, `look_notes` caption fields.
- Originality FAIL (exit 2) means reference frames or its soundtrack got in: find and remove them.
  Never hand over a failing video.
- Then delete `_reference/` (video, frames, sheets). The saved style keeps everything needed.
- Hand over `final.mp4` and `recipe_review.md`. It is a draft: the owner publishes. Inside
  agentic-os, log one line in `data/daily-logs/<date>.md`.

## Reusing a style (the big win)

Once a style is saved, every new video is one command: `make_recipe.py --style <name> --main
new.mp4 ...`, render, check. For a batch (PowerShell):
```powershell
Get-ChildItem raw\*.mp4 | ForEach-Object { python <skill>\scripts\make_recipe.py --style <name> --main $_.FullName --out "edit\$($_.BaseName)\recipe.json" }
```
Review each `recipe_review.md`, then render them one by one.

**Where styles live.** Default `~/.montage-studio/styles`. Inside agentic-os point the library at
the repo so styles are backed up with it: `$env:MONTAGE_STYLES="data\montage-styles"` (PowerShell)
or `export MONTAGE_STYLES=data/montage-styles`. In a cloud chat the home folder does not last:
save the style JSON into the attached agentic-os repo's `data/montage-styles/` (or send the file to
the owner), and pass its path to `--style` next time.

## Limits (say them plainly)

- It copies **editing** style: rhythm, zooms, cuts, grade, captions, sound levels. Effects that need
  compositing (3D titles, masks, green screen, AI scenes, animated stickers) are not reproduced:
  build those with `reference-style-video` (HyperFrames) or `motion-studio`.
- Beat and zoom detection are measurements from small frames and an onset envelope: check the
  summary against what you see on the contact sheet and correct `look_notes` when they disagree.
- Owner's music only. Trending sounds are added by the owner inside the app when posting.
