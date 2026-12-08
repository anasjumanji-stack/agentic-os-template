#!/usr/bin/env python3
"""photo-to-reel: turn product photos into a short video for Reels, TikTok and Shorts.

Runs locally and free. Needs Python 3.9+, Pillow, numpy and ffmpeg (on PATH, or the
imageio-ffmpeg package). Optional: rembg (background removal), arabic-reshaper and
python-bidi (Arabic text where Pillow has no raqm), librosa (cuts on the beat).

  python photo_to_reel.py bottle.jpg -o reel.mp4 --style desert --hook "Turn any photo to a video"
  python photo_to_reel.py a.jpg b.jpg c.jpg -o ad.mp4 --cta "Shop now" --price "19.99$" --music beat.mp3
  python photo_to_reel.py --plan plan.json -o ad.mp4 --preview sheet.png
"""
import argparse, json, math, re, shutil, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps, features

FONT = Path(__file__).resolve().parent.parent / "assets" / "fonts" / "Cairo.ttf"
RAQM = features.check("raqm")
ARABIC = re.compile("[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿]")
SIZES = {"reel": (1080, 1920), "square": (1080, 1080), "portrait": (1080, 1350), "landscape": (1920, 1080)}
MARGIN = 0.14  # world is bigger than the frame by this much on each side, room for camera moves

# top/hor: sky gradient; far/near: floor gradient; glow: light behind the product
STYLES = {
    "studio":  dict(top="#f6f6f8", hor="#e4e4ea", far="#d8d8de", near="#bfc0c8", glow="#ffffff", reflect=True),
    "desert":  dict(top="#f9d2ac", hor="#f4a261", far="#e9894a", near="#bf5f2a", glow="#fff3cf", dunes=True),
    "sunset":  dict(top="#2b1055", hor="#e06c8f", far="#7a2d59", near="#2c1030", glow="#ffb38a", reflect=True),
    "night":   dict(top="#04060d", hor="#1b2448", far="#141a30", near="#07090f", glow="#6a95ff", reflect=True),
    "neon":    dict(top="#0d0221", hor="#5a189a", far="#24104f", near="#0b0322", glow="#ff2a6d", reflect=True, grid="#05d9e8"),
    "mint":    dict(top="#effff8", hor="#bff3df", far="#a4e5cb", near="#79caa9", glow="#ffffff"),
    "blush":   dict(top="#fff3f6", hor="#ffd3de", far="#f6b5c5", near="#e597ab", glow="#ffffff", reflect=True),
    "asphalt": dict(top="#15181d", hor="#3c424c", far="#2a2f37", near="#101215", glow="#ffcf70", reflect=True),
}
TEMPLATES = ["reveal", "sweep", "orbit", "float", "closeup", "push-in", "drop", "pulse"]


def warn(msg):
    print(f"[photo-to-reel] {msg}", file=sys.stderr)


# ---------- easing ----------
def clamp(t): return min(max(t, 0.0), 1.0)
def seg(t, a, b): return clamp((t - a) / (b - a))
def ease_io(t): return 0.5 - 0.5 * math.cos(math.pi * clamp(t))
def ease_out(t): return 1 - (1 - clamp(t)) ** 3
def ease_back(t, s=1.7):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1
def bounce(t):
    t, n, d = clamp(t), 7.5625, 2.75
    if t < 1 / d: return n * t * t
    if t < 2 / d: t -= 1.5 / d; return n * t * t + .75
    if t < 2.5 / d: t -= 2.25 / d; return n * t * t + .9375
    t -= 2.625 / d; return n * t * t + .984375


def motion(name, t, dur, bpm=120):
    """Camera and product moves for one template at scene progress t in [0, 1]."""
    m = dict(zoom=1.0, panx=0.0, pany=0.0, ps=1.0, pdy=0.0, rot=0.0, alpha=1.0, sweep=None, flash=0.0, shake=0.0)
    e = ease_io(t)
    if name == "push-in":
        m.update(zoom=1 + 0.10 * e, ps=1 + 0.05 * e, pany=-0.012 * e)
    elif name == "orbit":
        m.update(panx=-0.045 + 0.09 * e, zoom=1.05, ps=1.02)
    elif name == "float":
        ph = 2 * math.pi * t * dur / 2.4
        m.update(pdy=-0.024 * (0.5 - 0.5 * math.cos(ph)), rot=2.0 * math.sin(ph / 2), zoom=1 + 0.05 * e)
    elif name == "reveal":
        r = seg(t, 0, 0.4)
        m.update(ps=0.55 + 0.45 * ease_back(r), rot=-10 * (1 - ease_out(r)), alpha=0.4 + 0.6 * ease_out(r * 4),
                 flash=0.18 * (1 - seg(t, 0, 0.06)), zoom=1 + 0.06 * ease_io(seg(t, 0.3, 1)))
    elif name == "sweep":
        s = seg(t, 0.12, 0.8)
        m.update(zoom=1 + 0.07 * e, sweep=-0.3 + 1.6 * ease_io(s) if 0 < s < 1 else None)
    elif name == "drop":
        r, hit = seg(t, 0, 0.42), 0.42 / 2.75
        m.update(pdy=-0.75 * (1 - bounce(r)), zoom=1.02 + 0.05 * ease_io(seg(t, 0.42, 1)),
                 shake=14 * (1 - seg(t, hit, hit + 0.15)) if t > hit else 0.0)
    elif name == "closeup":
        s = seg(t, 0.2, 0.85)
        m.update(zoom=1.32 + 0.1 * e, pany=-0.075, panx=0.02 - 0.04 * e,
                 sweep=-0.3 + 1.6 * ease_io(s) if 0 < s < 1 else None)
    elif name == "pulse":
        ph = (t * dur * bpm / 60) % 1
        m.update(ps=1 + 0.05 * (1 - ease_out(ph * 3)), zoom=1 + 0.05 * e)
    return m


# ---------- images ----------
def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def make_background(style, W, H, horizon):
    """Procedural scene, in world size (frame plus MARGIN on each side)."""
    s = STYLES[style]
    BW, BH = round(W * (1 + 2 * MARGIN)), round(H * (1 + 2 * MARGIN))
    fx = (np.arange(BW) - MARGIN * W) / W            # frame-fraction coordinates
    fy = (np.arange(BH) - MARGIN * H) / H
    X, Y = np.meshgrid(fx, fy)
    hz = np.full_like(X, horizon)
    if s.get("dunes"):
        hz += 0.018 * np.sin(2 * np.pi * (X * 1.1 + 0.2)) + 0.009 * np.sin(2 * np.pi * (X * 2.7 + 0.6))
    ts = clamp_arr((Y - (horizon - 0.75)) / 0.75)
    tf = clamp_arr((Y - hz) / (1.25 - horizon))
    sky = rgb(s["top"]) * (1 - ts[..., None]) + rgb(s["hor"]) * ts[..., None]
    floor = rgb(s["far"]) * (1 - tf[..., None]) + rgb(s["near"]) * tf[..., None]
    if s.get("dunes"):
        band = np.sin((Y - hz) * 38 + X * 5) * np.exp(-tf * 2.5)
        floor *= (1 + 0.06 * band)[..., None]
    if s.get("grid"):
        depth = 1 / np.maximum(Y - horizon, 0.004)
        lines = (np.abs(((X - 0.5) * depth * 0.9 + 0.5) % 1 - 0.5) < 0.03) | (np.abs((depth * 0.35) % 1 - 0.5) < 0.04)
        floor = np.where(lines[..., None], floor * 0.4 + rgb(s["grid"]) * 0.6 * np.exp(-tf * 1.5)[..., None], floor)
    img = np.where((Y < hz)[..., None], sky, floor)
    d2 = ((X - 0.5) / 0.55) ** 2 + ((Y - (horizon - 0.16)) / 0.33) ** 2
    img += (rgb(s["glow"]) - img) * (0.55 * np.exp(-d2))[..., None]
    vig = 1 - 0.32 * (((X - 0.5) / 0.75) ** 2 + ((Y - 0.5) / 0.75) ** 2)
    img = img * np.clip(vig, 0.4, 1)[..., None] + np.random.default_rng(7).normal(0, 1.6, img.shape)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def clamp_arr(a): return np.clip(a, 0, 1)


_SESSION, _CACHE = {}, {}


def load_product(path, cutout=True, enhance=True, model="u2net"):
    """Return (RGBA product trimmed to its outline, whether it was cut out)."""
    key = (str(path), cutout, enhance, model)
    if key not in _CACHE:
        _CACHE[key] = _load_product(path, cutout, enhance, model)
    im, cut = _CACHE[key]
    return im.copy(), cut


def _load_product(path, cutout, enhance, model):
    im = ImageOps.exif_transpose(Image.open(path))
    has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
    im = im.convert("RGBA")
    if has_alpha and im.getchannel("A").getextrema()[0] < 250:
        cutout = True                                   # already a cutout
    elif cutout:
        try:
            from rembg import new_session, remove
            if model not in _SESSION:
                _SESSION[model] = new_session(model)
            im = remove(im, session=_SESSION[model], post_process_mask=True)
        except ImportError:
            warn("rembg is not installed, so the photo is used whole (pip install rembg[cpu] to cut it out)")
            cutout = False
    if enhance:
        r, g, b, a = im.split()
        base = ImageOps.autocontrast(Image.merge("RGB", (r, g, b)), cutoff=0.5, mask=a.point(lambda v: 255 if v > 128 else 0))
        base = ImageEnhance.Color(base).enhance(1.08).filter(ImageFilter.UnsharpMask(2, 60, 2))
        im = Image.merge("RGBA", (*base.split(), a))
    box = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    return (im.crop(box) if box else im), cutout


def accent_of(product, fallback="#ff5a1f"):
    a = np.asarray(product).reshape(-1, 4)
    px = a[a[:, 3] > 200][:, :3].astype(float)
    if len(px) < 100:
        return fallback
    mx, mn = px.max(1), px.min(1)
    sel = px[((mx - mn) / (mx + 1) > 0.4) & (mx > 80)]
    if len(sel) < len(px) * 0.04:
        return fallback
    c = np.median(sel, 0)
    return "#%02x%02x%02x" % tuple(int(v) for v in c)


# ---------- text ----------
def font(size, weight=800):
    try:
        f = ImageFont.truetype(str(FONT), size, layout_engine=ImageFont.Layout.RAQM if RAQM else ImageFont.Layout.BASIC)
        try:
            f.set_variation_by_axes([weight, 0])
        except Exception:
            pass
        return f
    except OSError:
        for p in ("DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf"):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
        return ImageFont.load_default(size)


def shaped(line):
    """Text and direction to draw one line, Arabic included."""
    if not ARABIC.search(line):
        return line, None
    if RAQM:
        return line, "rtl"
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(line)), None
    except ImportError:
        warn("Arabic needs Pillow with raqm, or: pip install arabic-reshaper python-bidi")
        return line, None


def text_layer(text, max_w, size, fg="#111111", bg="#ffffff", weight=800, pad=None, radius=None):
    f, d = font(size, weight), ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    def width(s):
        s, direction = shaped(s)
        b = d.textbbox((0, 0), s, font=f, direction=direction)
        return b[2] - b[0]
    lines, cur = [], ""
    for word in text.split():
        test = (cur + " " + word).strip()
        if cur and width(test) > max_w:
            lines.append(cur); cur = word
        else:
            cur = test
    lines.append(cur)
    pad = pad if pad is not None else int(size * 0.45)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.08)
    w = max(width(l) for l in lines) + 2 * pad
    h = lh * len(lines) + int(pad * 1.2)
    layer = Image.new("RGBA", (w, h))
    dr = ImageDraw.Draw(layer)
    if bg:
        dr.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius or int(size * 0.35), fill=bg)
    for i, l in enumerate(lines):
        s, direction = shaped(l)
        dr.text(((w - width(l)) / 2, pad * 0.6 + i * lh - size * 0.08), s, font=f, fill=fg, direction=direction)
    return layer


# ---------- compositing ----------
def paste(frame, layer, x, y):
    """Alpha-composite layer with its top-left at (x, y), clipped to the frame."""
    x, y = int(round(x)), int(round(y))
    l, t = max(0, -x), max(0, -y)
    r, b = min(layer.width, frame.width - x), min(layer.height, frame.height - y)
    if r > l and b > t:
        frame.alpha_composite(layer, (x + l, y + t), (l, t, r, b))


def light_sweep(img, pos):
    a = np.asarray(img).astype(np.float32)
    h, w = a.shape[:2]
    u = (np.arange(w)[None, :] + np.arange(h)[:, None] * 0.45) / (w + h * 0.45)
    band = np.exp(-((u - pos) / 0.07) ** 2) * 0.6 * (a[..., 3] / 255)
    a[..., :3] += (255 - a[..., :3]) * band[..., None]
    return Image.fromarray(a.astype(np.uint8))


class Scene:
    def __init__(self, spec, W, H, defaults):
        self.W, self.H = W, H
        self.template = spec.get("template", "auto")
        self.duration = float(spec.get("duration", 3))
        self.text = spec.get("text")
        style = spec.get("style", defaults["style"])
        product, self.cut = load_product(spec["photo"], spec.get("cutout", defaults["cutout"]), defaults["enhance"])
        self.accent = spec.get("color") or defaults.get("color") or accent_of(product)
        portrait = H > W
        horizon = 0.62 if portrait else 0.68
        BW, BH = round(W * (1 + 2 * MARGIN)), round(H * (1 + 2 * MARGIN))
        if spec.get("bg"):
            self.bg = cover(ImageOps.exif_transpose(Image.open(spec["bg"])).convert("RGB"), BW, BH)
            self.reflect = False
        elif not self.cut:
            blur = cover(product.convert("RGB"), BW, BH).filter(ImageFilter.GaussianBlur(BW / 25))
            self.bg = Image.blend(ImageEnhance.Brightness(blur).enhance(0.75), make_background(style, W, H, horizon), 0.25)
            self.reflect = False
        else:
            self.bg = make_background(style, W, H, horizon)
            self.reflect = STYLES[style].get("reflect", False)
        if self.cut:   # product stands on the floor
            box_w, box_h = W * (0.74 if portrait else 0.46), H * (0.42 if portrait else 0.52)
            self.anchor = (W / 2, H * (horizon + 0.06))
        else:          # whole photo floats as a card
            box_w, box_h = W * (0.82 if portrait else 0.55), H * (0.5 if portrait else 0.72)
            self.anchor = (W / 2, H * 0.52 + min(box_h, product.height * box_w / product.width) / 2)
            product = self.card(product)
        k = min(box_w / product.width, box_h / product.height)
        self.product = product.resize((max(1, round(product.width * k)), max(1, round(product.height * k))), Image.LANCZOS)
        self.shadow = self.make_shadow()

    def card(self, im):
        r = max(12, im.width // 28)
        mask = Image.new("L", im.size)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
        im.putalpha(mask)
        return im

    def make_shadow(self):
        p = self.product
        if not self.cut:
            pad = p.width // 6
            sh = Image.new("RGBA", (p.width + 2 * pad, p.height + 2 * pad))
            ImageDraw.Draw(sh).rounded_rectangle((pad, pad + pad // 3, pad + p.width, pad + p.height + pad // 3), pad // 3, fill=(0, 0, 0, 120))
            return sh.filter(ImageFilter.GaussianBlur(pad / 2.5))
        w, h = int(p.width * 1.25), max(8, int(p.width * 0.16))
        sh = Image.new("RGBA", (w, h * 3))
        ImageDraw.Draw(sh).ellipse((w * 0.1, h, w * 0.9, h * 2), fill=(0, 0, 0, 150))
        return sh.filter(ImageFilter.GaussianBlur(h * 0.45))

    def frame(self, m, t_abs):
        W, H = self.W, self.H
        if self.template == "closeup":   # aim at the product's upper part and keep it inside the frame
            p = self.product
            m["zoom"] = min(m["zoom"], (0.96 * W / p.width) ** (1 / 1.5), (0.9 * H / p.height) ** (1 / 1.5))
            focus = self.anchor[1] - p.height * (0.68 if p.height > p.width else 0.5)
            m["pany"] = (focus - H / 2) / (1.3 * H)
        BW, BH = self.bg.size
        sx = m["shake"] * math.sin(t_abs * 90)
        sy = m["shake"] * math.cos(t_abs * 70)
        z = m["zoom"]
        cx, cy = BW / 2 + m["panx"] * W + sx, BH / 2 + m["pany"] * H + sy
        cw, ch = W / z, H / z
        x0 = min(max(cx - cw / 2, 0), BW - cw)
        y0 = min(max(cy - ch / 2, 0), BH - ch)
        frame = self.bg.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGBA")

        zp = z ** 1.5                                   # the product is nearer: it grows and moves more
        ax, ay = self.anchor
        camx, camy = W / 2 + 1.35 * m["panx"] * W + sx, H / 2 + 1.3 * m["pany"] * H + sy
        floor_y = H / 2 + (ay - camy) * zp
        px = W / 2 + (ax - camx) * zp
        py = H / 2 + (ay + m["pdy"] * H - camy) * zp
        s = m["ps"] * zp
        pw, ph = max(1, round(self.product.width * s)), max(1, round(self.product.height * s))
        prod = self.product.resize((pw, ph), Image.BICUBIC)
        if m["sweep"] is not None:
            prod = light_sweep(prod, m["sweep"])
        if m["alpha"] < 1:
            prod.putalpha(prod.getchannel("A").point(lambda v: int(v * m["alpha"])))
        lift = clamp((floor_y - py) / max(ph, 1))

        if self.cut:
            k = s * (1 - 0.5 * lift)
            sh = self.shadow.resize((max(1, round(self.shadow.width * k)), max(1, round(self.shadow.height * k))), Image.BICUBIC)
            fade = m["alpha"] * (1 - 0.8 * lift)
            if fade < 1:
                sh.putalpha(sh.getchannel("A").point(lambda v: int(v * fade)))
            paste(frame, sh, px - sh.width / 2, floor_y - sh.height / 2)
            if self.reflect:
                ref = ImageOps.flip(prod)
                g = np.linspace(0.28 * (1 - 3 * lift), 0, ref.height).clip(0)[:, None]
                ra = np.asarray(ref.getchannel("A")) * g
                ref.putalpha(Image.fromarray(ra.astype(np.uint8)))
                paste(frame, ref, px - pw / 2, floor_y + (floor_y - py))
        else:
            k = s
            sh = self.shadow.resize((max(1, round(self.shadow.width * k)), max(1, round(self.shadow.height * k))), Image.BICUBIC)
            paste(frame, sh, px - sh.width / 2, py - ph / 2 - sh.height / 2 + ph * 0.04)

        if abs(m["rot"]) > 0.05:
            prod = prod.rotate(m["rot"], Image.BICUBIC, expand=True)
        paste(frame, prod, px - prod.width / 2, py - ph / 2 - prod.height / 2)
        if m["flash"] > 0:
            frame = Image.blend(frame, Image.new("RGBA", frame.size, "white"), m["flash"])
        return frame

    def still(self):
        return self.frame(motion("still", 0, 1), 0).convert("RGB")


# ---------- timeline ----------
def snap_to_beats(durations, music):
    try:
        import librosa
    except ImportError:
        return durations
    y, sr = librosa.load(music, duration=sum(durations) + 5)
    _, beats = librosa.beat.beat_track(y=y, sr=sr)
    times = librosa.frames_to_time(beats, sr=sr)
    if len(times) < 4:
        return durations
    cuts, out, prev = np.cumsum(durations)[:-1], [], 0.0
    for c in cuts:
        b = float(times[np.argmin(np.abs(times - c))])
        b = b if b - prev > 0.8 else c
        out.append(b - prev); prev = b
    out.append(sum(durations) - prev)
    return out


def ffmpeg_bin():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        sys.exit("ffmpeg not found: install it, or pip install imageio-ffmpeg")


def render(plan, out, preview=None, still=None, cover_path=None):
    W, H = SIZES.get(plan.get("size", "reel"), None) or tuple(int(v) for v in plan["size"].lower().split("x"))
    fps = int(plan.get("fps", 30))
    defaults = dict(style=plan.get("style", "studio"), cutout=plan.get("cutout", True),
                    enhance=plan.get("enhance", True), color=plan.get("color"))
    scenes = [Scene(s, W, H, defaults) for s in plan["scenes"]]
    for i, sc in enumerate(scenes):
        if sc.template == "auto":
            sc.template = TEMPLATES[i % len(TEMPLATES)]
    durs = [sc.duration for sc in scenes]
    music = plan.get("music")
    if music:
        durs = snap_to_beats(durs, music)
    if still:
        scenes[0].still().save(still, quality=95)

    # text overlays: (layer, centre x, centre y, scene index, start s, end s)
    accent = scenes[-1].accent
    overlays = []
    for i, sc in enumerate(scenes):
        txt = sc.text or (plan.get("hook") if i == 0 else None)
        if txt:
            overlays.append((text_layer(txt, W * 0.84, int(min(W, H) * 0.058)), W / 2, H * (0.14 if H > W else 0.12), i, 0.0, durs[i]))
    last, dl = len(scenes) - 1, durs[-1]
    t0 = dl * (0.45 if len(scenes) == 1 else 0.3)
    if plan.get("cta"):
        cta = text_layer(plan["cta"], W * (0.26 if W > H else 0.8), int(min(W, H) * 0.066), fg="#ffffff", bg=accent, weight=900)
        cx, cy = (W * 0.85, H * 0.68) if W > H else (W / 2, H * (0.8 if H > W else 0.86))
        overlays.append((cta, cx, cy, last, t0 + 0.2, dl))
        if plan.get("sub"):
            sub = text_layer(plan["sub"], W * 0.8, int(min(W, H) * 0.038), fg="#ffffff", bg="#00000099", weight=600)
            overlays.append((sub, cx, cy + cta.height / 2 + sub.height * 0.75, last, t0 + 0.45, dl))
    if plan.get("price"):
        tag = text_layer(plan["price"], W * 0.4, int(min(W, H) * 0.06), fg="#111111", bg="#ffffff", weight=900).rotate(8, Image.BICUBIC, expand=True)
        overlays.append((tag, W * (0.85 if W > H else 0.78), H * (0.3 if H > W else 0.28), last, t0, dl))

    cmd = [ffmpeg_bin(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    total = sum(durs)
    if music:
        cmd += ["-i", str(music), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k",
                "-af", f"afade=t=out:st={max(0, total - 1):.2f}:d=1", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    nframes = [max(2, round(d * fps)) for d in durs]
    grab = set(np.linspace(0, sum(nframes) - 1, 6).astype(int)) if preview else set()
    shots, prev_last, g, xf = [], None, 0, max(1, fps // 5)
    for si, (sc, n) in enumerate(zip(scenes, nframes)):
        for f in range(n):
            t, ts = f / (n - 1), f / fps
            m = motion(sc.template, t, durs[si], plan.get("bpm", 120))
            if si:  # punch-in on each cut
                m["zoom"] *= 1 + 0.05 * (1 - ease_out(ts / 0.3))
            frame = sc.frame(m, g / fps)
            for layer, x, y, oi, a, b in overlays:
                if oi == si and a <= ts <= b:
                    k = 1.0 if a == 0 else ease_back(min(1, (ts - a) / 0.3))   # the hook is there from frame one
                    lay = layer if k >= 0.999 else layer.resize((max(1, int(layer.width * (0.8 + 0.2 * k))), max(1, int(layer.height * (0.8 + 0.2 * k)))), Image.BICUBIC)
                    if k < 0.999:
                        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * clamp(k))))
                    paste(frame, lay, x - lay.width / 2, y - lay.height / 2)
            frame = frame.convert("RGB")
            if si and f < xf and prev_last is not None:
                frame = Image.blend(prev_last, frame, (f + 1) / (xf + 1))
            ff.stdin.write(frame.tobytes())
            if g in grab:
                shots.append(frame.copy())
            if cover_path and si == 0 and abs(ts - min(1.2, durs[0] * 0.6)) < 0.5 / fps:
                frame.save(cover_path, quality=92)
            g += 1
        prev_last = frame
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg failed")
    if preview and shots:
        tw = 300
        th = round(tw * H / W)
        sheet = Image.new("RGB", (tw * 3 + 40, th * 2 + 30), "white")
        for i, s in enumerate(shots):
            sheet.paste(s.resize((tw, th), Image.LANCZOS), (10 + (i % 3) * (tw + 10), 10 + (i // 3) * (th + 10)))
        sheet.save(preview)
    if plan.get("caption") or plan.get("hashtags"):
        Path(out).with_suffix(".txt").write_text(
            (plan.get("caption", "") + "\n\n" + " ".join(plan.get("hashtags", []))).strip() + "\n", encoding="utf-8")
    print(f"done: {out}  ({total:.1f}s, {W}x{H}, {len(scenes)} scene(s): {', '.join(s.template for s in scenes)})")


def main():
    ap = argparse.ArgumentParser(description="Turn product photos into a short vertical video.")
    ap.add_argument("photos", nargs="*", help="one or more product photos (jpg/png/webp)")
    ap.add_argument("-o", "--out", default="reel.mp4")
    ap.add_argument("--plan", help="JSON plan (scenes, texts, music); see SKILL.md")
    ap.add_argument("--style", default="studio", choices=sorted(STYLES))
    ap.add_argument("--template", default="auto", choices=["auto"] + TEMPLATES)
    ap.add_argument("--bg", help="your own scene image instead of a style")
    ap.add_argument("--hook", help="text at the top of the first scene")
    ap.add_argument("--cta", help="call to action at the end, e.g. 'Shop now'")
    ap.add_argument("--sub", help="small line under the CTA, e.g. your shop address")
    ap.add_argument("--price")
    ap.add_argument("--color", help="accent colour for the CTA, e.g. '#ff5a1f' (default: taken from the product)")
    ap.add_argument("--music", help="audio file; cuts snap to its beats when librosa is installed")
    ap.add_argument("--duration", type=float, help="total seconds (default 8 for one photo, 2.5 per photo otherwise)")
    ap.add_argument("--size", default="reel", help="reel, square, portrait, landscape or WxH")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--no-cutout", action="store_true", help="keep the whole photo (any photo, not only products)")
    ap.add_argument("--no-enhance", action="store_true")
    ap.add_argument("--preview", help="save a 6-frame contact sheet PNG for checking")
    ap.add_argument("--still", help="save the staged product photo (product on the scene, no text)")
    ap.add_argument("--cover", help="save a cover frame JPG")
    a = ap.parse_args()

    if a.plan:
        base = Path(a.plan).resolve().parent
        plan = json.loads(Path(a.plan).read_text(encoding="utf-8"))
        for s in plan["scenes"]:
            for key in ("photo", "bg"):
                if s.get(key):
                    s[key] = str((base / s[key]).resolve())
        if plan.get("music"):
            plan["music"] = str((base / plan["music"]).resolve())
    elif a.photos:
        n = len(a.photos)
        each = (a.duration or (8.0 if n == 1 else 2.5 * n)) / n
        extra = {"bg": a.bg} if a.bg else {}
        if n == 1 and a.template == "auto":   # one photo: cut it into three shots like a real reel
            d = a.duration or 8.0
            plan = {"scenes": [{"photo": a.photos[0], "template": tp, "duration": d * k, **extra}
                               for tp, k in (("reveal", 0.32), ("closeup", 0.32), ("orbit", 0.36))]}
        else:
            plan = {"scenes": [{"photo": p, "template": a.template, "duration": each, **extra} for p in a.photos]}
    else:
        ap.error("give photos or --plan")
    for key in ("style", "hook", "cta", "sub", "price", "color", "music", "size", "fps"):
        v = getattr(a, key)
        if v is not None and (key not in plan or ap.get_default(key) != v):
            plan[key] = v
    if a.no_cutout:
        plan["cutout"] = False
    if a.no_enhance:
        plan["enhance"] = False
    render(plan, a.out, a.preview, a.still, a.cover)


if __name__ == "__main__":
    main()
