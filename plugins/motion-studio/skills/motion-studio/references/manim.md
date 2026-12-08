# Manim Community (ManimCommunity/manim, MIT)

3Blue1Brown-style explainer animation in Python. `scripts/manim_explainer.py` is a ready scene driven by a JSON brief.

## Get it
`sh scripts/setup.sh manim` (Pango/Cairo dev libs, `pip install manim`, Noto Arabic fonts).

## Brief
```json
{"title": "كيف تعمل الخطة؟", "subtitle": "ثلاث خطوات", "points": ["اختر المنتج", "صوّر الفيديو", "انشر"],
 "chart": {"title": "المبيعات", "labels": ["1","2","3","4"], "values": [3,5,4,8]},
 "outro": "جرّبها اليوم", "accent": "#F5A623", "font": "Noto Sans Arabic", "rtl": true}
```
English: set `"rtl": false` and a Latin font. Optional `"equation": "E = mc^2"` needs LaTeX (`texlive`), the rest does not.

## Render
`BRIEF=brief.json manim -ql manim_explainer.py Explainer` (480p15 check) → `-qh` (1080p60) for the final.
`VERTICAL=1` gives 1080x1920 with type scaled up 1.3x. Output: `media/videos/manim_explainer/<q>/Explainer.mp4`
(`--media_dir` to choose). Scene flow: title → numbered points revealed one by one → bars grow, top bar circled → outro.

## What testing showed
- `BarChart` and `Axes` numbers use LaTeX; without TeX installed Manim fails with `dvisvgm` not found. The template
  draws bars from `Rectangle` + `Text`, so no TeX is needed.
- Arabic through `Text` (Pango) joins and reads right-to-left correctly with Noto Sans Arabic.
- In 9:16, blocks are centred (`move_to(DOWN*0.4)`), otherwise they crowd the top half.

## Going further
Write new `Scene` classes for custom math (`Axes`, `NumberPlane`, `ValueTracker` + `always_redraw`, `Transform`).
Cut the scene to music: get `beats.json` from `beat_cuts.py analyze` and use the segment lengths as `run_time` / `wait`.
