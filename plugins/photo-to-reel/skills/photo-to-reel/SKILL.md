---
name: photo-to-reel
description: Turn product photos into short vertical videos for Reels, TikTok and Shorts - cutout, staged scene, camera moves, light sweep, hook text in Arabic or English, price, call to action and music - free and offline. Use when the user wants a product video or video ad from photos, asks to animate a photo, make a reel/TikTok/Short for a product, or needs a staged product photo on a new background.
---

# Photo to Reel

One script, `scripts/photo_to_reel.py`, turns one or more photos into an MP4 that looks like a product reel: the product is cut out, placed on a scene with a shadow, and filmed with camera moves, with a hook at the top, a price tag and a call to action at the end. It runs on the user's machine with no account and no per-video cost.

## Setup (once per machine)

```bash
pip install pillow numpy imageio-ffmpeg "rembg[cpu]"
# optional: Arabic on Windows/macOS Pillow builds without raqm, and cuts on the beat
pip install arabic-reshaper python-bidi librosa
```

The first cutout downloads the background-removal model (about 170 MB). Without `rembg` the whole photo is used as a floating card, which also suits photos that are not products.

## How to work (the director)

1. **Brief.** Get what is already known before asking: the product, who buys it, the one benefit to show, price, call to action, language of the buyers, platform. Defaults: 9:16 reel, about 8 seconds, the buyers' language.
2. **Photos.** Sharp, product fully in frame, plain background if possible. One photo is cut into three shots automatically (reveal, close-up with light sweep, orbit). Two to five photos give one shot each. Lifestyle photos (product in use, busy background, several objects) need `--no-cutout` or `"cutout": false`: the cutout keeps the most obvious object, which may not be the product.
3. **Style.** Pick the scene from the table below, or pass your own scene image with `--bg`.
4. **Words.** Hook of at most 7 words that states the benefit or a curiosity ("Your car, finally tidy"), call to action of 2-3 words ("Shop now", "اطلب الآن"), price as the shop shows it. Never claim a feature the product does not have.
5. **First frame sells.** Start with `reveal`, `push-in` or `closeup` so the product is on screen from frame one; keep `drop` for later shots.
6. **Render with a preview** (`--preview sheet.png`) and look at the sheet before handing anything over: product not cut off, text readable and inside the safe area, no grey halo around the cutout, the price matches the shop.
7. **Deliver** the MP4, a cover (`--cover`), and a caption with hashtags (the plan's `caption` and `hashtags` are written next to the video as `.txt`). Do not post anywhere without the user's explicit yes.

## Commands

```bash
S=scripts/photo_to_reel.py   # path inside this skill
python $S bottle.jpg -o reel.mp4 --style desert --hook "Turn any photo to a video" --cta "Shop now" --price "\$24" --preview sheet.png
python $S a.jpg b.jpg c.jpg -o ad.mp4 --style asphalt --hook "رتّب سيارتك بدقيقة" --cta "اطلب الآن" --sub "shop.example.com" --music beat.mp3
python $S photo.jpg -o card.mp4 --no-cutout --template push-in      # any photo, kept whole
python $S product.png -o x.mp4 --still staged.jpg                   # also save a staged product photo
python $S --plan plan.json -o ad.mp4 --preview sheet.png --cover cover.jpg
```

Other options: `--size reel|square|portrait|landscape|WxH`, `--duration`, `--template`, `--color "#ff5a1f"` (call-to-action colour; by default taken from the product), `--fps`, `--no-enhance`.

## Plan file (several shots, text per shot)

```json
{
  "size": "reel", "style": "asphalt", "music": "beat.mp3",
  "hook": "Your car, finally tidy",
  "cta": "Shop now", "sub": "shop.example.com", "price": "$19.99",
  "scenes": [
    {"photo": "organizer.jpg", "template": "reveal", "duration": 2.4},
    {"photo": "organizer.jpg", "template": "closeup", "duration": 2.4, "text": "Fits every seat"},
    {"photo": "in-car.jpg", "template": "push-in", "duration": 2.6, "cutout": false, "text": "Set up in 1 minute"}
  ],
  "caption": "Three pieces, zero mess.",
  "hashtags": ["#caraccessories", "#carorganizer"]
}
```

Paths are relative to the plan file. A scene may also set `style`, `bg`, `color` or `cutout`.

## Scenes

| Style | Suits |
|---|---|
| `studio` | anything; clean catalogue look with a glossy floor |
| `asphalt`, `night` | car accessories, tools, tech, men's products |
| `neon` | gadgets, gaming, phone accessories |
| `desert`, `sunset` | drinks, outdoor, travel, summer |
| `blush`, `mint` | beauty, skincare, baby, home, food |

## Shots (templates)

| Template | What the camera does |
|---|---|
| `reveal` | product pops in with a flash and settles |
| `closeup` | tight shot on the top of the product with a light sweep |
| `sweep` | slow push-in while a shine passes over the product |
| `orbit` | sideways camera move with parallax, feels 3D |
| `float` | product hovers and sways, shadow breathes |
| `push-in` | slow zoom towards the product |
| `drop` | product falls in, bounces, camera shakes |
| `pulse` | product punches on every beat (set `bpm` in the plan) |

## Going further when other tools are connected

- **Cleaner cutout:** remove the background with any connected image tool, save a PNG with transparency and pass it in; transparency is detected and kept.
- **AI scene:** generate an empty scene (no product, free surface in the lower third, the video's aspect ratio) with any image model and pass it with `--bg`.
- **Generative motion:** save `--still staged.jpg` and give it to an image-to-video model as the first frame, with a prompt that keeps the product unchanged; use this tool's reel for the text, price and call to action.
- **Music:** use only audio the user has the right to use. On Instagram and TikTok, adding a trending sound in the app usually reaches more people than a baked-in track.

## Troubleshooting

- Arabic letters disconnected or reversed: `pip install arabic-reshaper python-bidi`.
- `ffmpeg not found`: `pip install imageio-ffmpeg`.
- Grey halo around the product: use a cleaner PNG cutout, or `--style` with a background close to the photo's original.
- Product too small: crop the photo closer to the product before rendering.
