# recipe.json fields (edit by hand, then re-render)

Paths are relative to the recipe's folder. Times are seconds. Keep piece `dur` values as whole
frames (`frames / fps`); `start` is recomputed by nobody, so after deleting or reordering pieces,
set each `start` to the sum of the `dur` values before it (captions use the output timeline).

```json
{
  "mode": "talk | montage",
  "output": {"width": 1080, "height": 1920, "fps": 30, "file": "final.mp4"},
  "grade": {"brightness": 0.03, "contrast": 1.08, "saturation": 1.15, "warmth": 0.04},
  "pieces": [
    {"shot": 1, "start": 0.0, "dur": 1.2,
     "video": {"src": "../raw/talk.mp4", "in": 3.4, "zoom": [1.0, 1.0], "kind": "main"},
     "audio": {"src": "../raw/talk.mp4", "in": 3.4},
     "flash_in": false}
  ],
  "music": {"src": "../music.mp3", "in": 0.0, "gain_db": -17, "duck": true},
  "captions": {"enabled": true, "hook_text": "...", "style": {...}, "cues": [...]},
  "audio": {"target_lufs": -14, "voice": true}
}
```

| Want | Change |
|---|---|
| Less zoom | lower `video.zoom` values (1.0 = full frame; 1.24 = 24% punch-in) |
| Slow push-in on a shot | `zoom: [1.0, 1.06]` (start, end of that piece) |
| Swap a shot for b-roll | set `video.src` to the clip, `video.in` to where it starts, `kind: "broll"`; keep `audio` so the voice continues |
| No white flash | `flash_in: false` |
| Warmer / cooler | `grade.warmth` +0.05 / -0.05 (range about -0.15..0.15) |
| Brighter | `grade.brightness` +0.03 (range -0.12..0.12) |
| No colour change | `"grade": null` |
| Music louder/quieter | `music.gain_db` (talk mode about -20..-12) |
| Caption look | `captions.style`: `position_y` (0 top..1 bottom), `size` (share of height), `color`, `highlight_color`, `box`, `animation` (`pop`/`none`), `word_highlight`, `font` (installed font name, e.g. `Arial`, `Tahoma`, `Cairo`), `font_file` (path to a .ttf to use) |
| Fix a caption word | edit `captions.cues[i].words[j].w` |
| Louder overall | `audio.target_lufs` (-16 quiet .. -9 loud; reels usually -14..-10) |

After editing, re-run `render.py`; `recipe_review.md` is not regenerated (re-run `make_recipe.py`
for a fresh plan).
