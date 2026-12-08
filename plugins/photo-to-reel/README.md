# photo-to-reel

**Turn one product photo into a Reel, TikTok or Short. Free, offline, no account, no watermark.**

<p align="center">
  <img src="examples/demo.gif" width="300" alt="A red bottle photo turned into an 8-second vertical product video">
</p>

You give it a photo. It cuts the product out, puts it on a scene with a real shadow, films it with camera moves (reveal, close-up with a light sweep, 3D-feeling orbit), adds a hook, a price tag and a call to action, and writes a ready-to-post 1080x1920 MP4. Arabic and English text both work.

It is also an **Agent Skill**: Claude, Codex, Gemini CLI, Cursor and other agents can read `SKILL.md` and act as your video director, writing the hook, picking the scene and checking the result before they hand it to you.

```bash
pip install pillow numpy imageio-ffmpeg "rembg[cpu]"
python skills/photo-to-reel/scripts/photo_to_reel.py product.jpg -o reel.mp4 \
  --style desert --hook "Turn any photo to a video" --cta "Shop now" --price "$24"
```

## Why

AI product-video apps are great, and they charge per video. Most shop owners need the same thing every day: a clean, moving product shot with a hook and a price. That part does not need a GPU or a subscription. photo-to-reel does it on your laptop in about 10 seconds per video, as many times as you like, and you can read every line of the code.

| | photo-to-reel | Typical AI video app |
|---|---|---|
| Price | free (MIT) | subscription or credits |
| Runs | on your machine, offline after setup | in the cloud |
| Your photos | never leave your computer | uploaded |
| Arabic / right-to-left text | yes | varies |
| Batch a whole catalogue | yes, a loop or a plan file | usually one by one |
| Generative AI motion (cloth, liquid, people) | no: camera moves and compositing; plug in any image-to-video model if you need it | yes |

## What it does

- **Cutout and clean-up**: background removal (rembg), auto contrast, colour and sharpening.
- **Staged scenes**: 8 built-in looks (`studio`, `asphalt`, `night`, `neon`, `desert`, `sunset`, `blush`, `mint`) with glow, floor reflection and contact shadow, or your own scene image.
- **8 camera shots**: `reveal`, `closeup`, `sweep`, `orbit`, `float`, `push-in`, `drop`, `pulse`. One photo is cut into three shots automatically.
- **Text that sells**: hook at the top, price sticker, call to action and a small line under it, in the safe area that the app buttons do not cover. Arabic is shaped and right-to-left.
- **Several photos**: one shot per photo with punch-in cuts; cuts snap to the beat of your music when `librosa` is installed.
- **Every format**: `reel` 9:16, `portrait` 4:5, `square` 1:1, `landscape` 16:9.
- **Extras**: staged product still for listings (`--still`), cover image (`--cover`), contact sheet for checking (`--preview`), caption and hashtags file.

<p align="center"><img src="examples/styles.jpg" width="760" alt="The same product on the studio, neon, asphalt and blush scenes"></p>

## Install as a skill

The skill lives in the open [agentic-os-template](https://github.com/anasjumanji-stack/agentic-os-template) repository under `plugins/photo-to-reel`.

**Claude Code**

```text
/plugin marketplace add anasjumanji-stack/agentic-os-template
/plugin install photo-to-reel@agentic-os-template
```

or copy `skills/photo-to-reel` into `~/.claude/skills/`.

**Codex, Gemini CLI, Cursor, Claude Code and 40+ other agents**

```bash
npx skills add https://github.com/anasjumanji-stack/agentic-os-template/tree/main/plugins/photo-to-reel/skills/photo-to-reel
```

**Claude apps (claude.ai, desktop)**: download [`dist/photo-to-reel.skill`](dist/photo-to-reel.skill) and add it as a skill in Settings.

Then just ask: *"Make a reel from this photo, hook in Arabic, price 19.99$."*

## Use it from the command line

```bash
S=skills/photo-to-reel/scripts/photo_to_reel.py
python $S a.jpg b.jpg c.jpg -o ad.mp4 --style asphalt --hook "رتّب سيارتك بدقيقة" --cta "اطلب الآن" --music beat.mp3
python $S photo.jpg -o card.mp4 --no-cutout --template push-in        # any photo, kept whole
python $S --plan examples/plan.json -o ad.mp4 --preview sheet.png      # several shots, text per shot
```

All options: `python $S --help`. The plan format, scene guide and shot guide are in [`SKILL.md`](skills/photo-to-reel/SKILL.md).

## Requirements

Python 3.9+, Pillow, numpy and ffmpeg (or the `imageio-ffmpeg` package, which brings its own). Optional: `rembg[cpu]` for cutouts (downloads a 170 MB model once), `arabic-reshaper` and `python-bidi` for Arabic where Pillow lacks raqm (common on Windows), `librosa` for cuts on the beat.

## Contributing

New scenes and shots are small functions in one file: `STYLES` and `motion()` in `photo_to_reel.py`. Pull requests with a before/after GIF are welcome.

## License

MIT. The bundled Cairo font is under the SIL Open Font License. The demo bottle is drawn by code in this repository. This is an independent project, not affiliated with any app or company, and contains no code, models or assets from other products.
