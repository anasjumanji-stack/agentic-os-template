"""Shared helpers for the montage-studio scripts.

Python standard library + ffmpeg/ffprobe only, so it runs on a plain Windows,
macOS or Linux Python 3.8+ with no pip installs.
"""
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from array import array

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
SCHEMA_FINGERPRINT = "montage-studio/fingerprint@1"
SCHEMA_RECIPE = "montage-studio/recipe@1"


# ---------------------------------------------------------------- processes

def run(cmd, cwd=None):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", cwd=cwd)
    return p.returncode, p.stdout, p.stderr


def run_bytes(cmd):
    p = subprocess.run(cmd, capture_output=True)
    return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace")


def need(*tools):
    for t in tools:
        if shutil.which(t) is None:
            sys.exit(f"error: {t} not found on PATH. Windows: winget install --id Gyan.FFmpeg -e, "
                     "then open a new terminal.")


def is_image(path):
    return os.path.splitext(path)[1].lower() in IMAGE_EXT


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save_json(obj, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2)


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


# ---------------------------------------------------------------- probing

def parse_rate(rate):
    try:
        num, den = str(rate or "0/1").split("/")
        return round(float(num) / float(den), 3) if float(den) else 0.0
    except ValueError:
        return 0.0


def probe(path):
    """Size, fps, duration and streams of a video, image or audio file."""
    code, out, err = run(["ffprobe", "-v", "error", "-print_format", "json",
                          "-show_format", "-show_streams", path])
    if code != 0:
        sys.exit(f"error: ffprobe could not read {path}: {err.strip()[:300]}")
    data = json.loads(out)
    streams = data.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"
              and not (s.get("disposition") or {}).get("attached_pic")), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    dur = float(data.get("format", {}).get("duration") or (v or {}).get("duration")
                or (a or {}).get("duration") or 0)
    info = {"path": path, "has_video": v is not None, "has_audio": a is not None,
            "is_image": is_image(path), "duration_s": 0.0 if is_image(path) else round(dur, 3)}
    if v is not None:
        w, h = int(v.get("width", 0)), int(v.get("height", 0))
        rot = 0
        for sd in v.get("side_data_list", []) or []:
            if "rotation" in sd:
                rot = abs(int(float(sd["rotation"]))) % 360
        if str((v.get("tags") or {}).get("rotate", "0")).strip() in ("90", "270", "-90"):
            rot = 90
        if rot in (90, 270):  # ffmpeg auto-rotates when decoding
            w, h = h, w
        info.update(width=w, height=h,
                    fps=parse_rate(v.get("avg_frame_rate") or v.get("r_frame_rate")))
    return info


def aspect_label(w, h):
    if not w or not h:
        return "unknown"
    r = w / h
    common = {"9:16": 9 / 16, "4:5": 4 / 5, "1:1": 1.0, "4:3": 4 / 3, "16:9": 16 / 9}
    name, val = min(common.items(), key=lambda kv: abs(kv[1] - r))
    return name if abs(val - r) < 0.04 else f"{w}:{h}"


# ---------------------------------------------------------------- audio

def pcm(path, rate=8000, af=None, start=None, dur=None):
    """Mono signed 16-bit samples of a file's audio as an array('h')."""
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error"]
    if start is not None:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-i", path]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-vn", "-ac", "1", "-ar", str(rate)]
    if af:
        cmd += ["-af", af]
    cmd += ["-f", "s16le", "-"]
    _, out, _ = run_bytes(cmd)
    a = array("h")
    a.frombytes(out[: len(out) // 2 * 2])
    if sys.byteorder == "big":
        a.byteswap()
    return a


def frame_energy(samples, hop):
    n = len(samples) // hop
    return [sum(x * x for x in samples[i * hop:(i + 1) * hop]) / hop for i in range(n)]


def onset_envelope(path, rate=8000, hop=80):
    """Onset strength at rate/hop frames per second (100 fps by default).

    Sums the rise in log energy of a low band (kick, bass) and a high band
    (snare, hats, consonants), then removes the slow trend.
    """
    bands = [pcm(path, rate, "lowpass=f=180"), pcm(path, rate, "highpass=f=1800")]
    env = None
    for s in bands:
        e = frame_energy(s, hop)
        le = [math.log10(1e-3 + x) for x in e]
        d = [0.0] + [max(0.0, le[i] - le[i - 1]) for i in range(1, len(le))]
        env = d if env is None else [a + b for a, b in zip(env, d)]
    if not env:
        return [], rate / hop
    w = 25  # 0.25 s moving mean
    out, acc = [], 0.0
    pref = [0.0]
    for x in env:
        acc += x
        pref.append(acc)
    for i, x in enumerate(env):
        a, b = max(0, i - w), min(len(env), i + w + 1)
        out.append(max(0.0, x - (pref[b] - pref[a]) / (b - a)))
    peak = max(out) or 1.0
    return [x / peak for x in out], rate / hop


def beat_track(env, fps, bpm_lo=70, bpm_hi=180):
    """Tempo (BPM), beat times (s) and a 0-1 confidence from an onset envelope."""
    n = len(env)
    if n < fps * 4:
        return None, [], 0.0
    mean = sum(env) / n
    x = [v - mean for v in env]
    lag_lo, lag_hi = int(fps * 60 / bpm_hi), int(math.ceil(fps * 60 / bpm_lo))
    ac = {}
    for lag in range(lag_lo, lag_hi + 1):
        ac[lag] = sum(x[i] * x[i - lag] for i in range(lag, n)) / (n - lag)
    weighted = {lag: v * math.exp(-0.5 * (math.log2((fps * 60 / lag) / 120.0) / 0.9) ** 2)
                for lag, v in ac.items()}
    best = max(weighted, key=weighted.get)
    vals = list(ac.values())
    spread = (max(vals) - statistics.mean(vals)) or 1e-9
    # parabolic refinement of the peak lag
    lag = float(best)
    if lag_lo < best < lag_hi:
        y0, y1, y2 = ac[best - 1], ac[best], ac[best + 1]
        den = y0 - 2 * y1 + y2
        if den:
            lag = best + 0.5 * (y0 - y2) / den
    period = lag
    bpm = 60 * fps / period
    # phase: comb that collects the most onset energy
    best_phase, best_score = 0, -1.0
    for ph in range(int(period) + 1):
        k, score = 0, 0.0
        while ph + k * period < n:
            score += env[min(n - 1, int(round(ph + k * period)))]
            k += 1
        if score > best_score:
            best_phase, best_score = ph, score
    beats, t = [], float(best_phase)
    while t < n:
        i = min(n - 1, int(round(t)))
        lo, hi = max(0, i - 3), min(n, i + 4)
        j = max(range(lo, hi), key=lambda q: env[q])
        beats.append(round(j / fps, 3))
        t += period
    on_beat = statistics.mean(env[int(b * fps)] for b in beats if int(b * fps) < n) if beats else 0
    clarity = on_beat / (mean or 1e-9)
    conf = clamp((ac[best] / spread) * 0.5 + (clarity - 1.0) * 0.25, 0.0, 1.0)
    return round(bpm, 1), beats, round(conf, 2)


def loudness(path):
    """Integrated loudness (LUFS), loudness range and true peak of a file."""
    _, _, err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn",
                     "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"])
    tail = err[err.rfind("Summary:"):] if "Summary:" in err else err

    def grab(pat):
        m = re.search(pat, tail)
        return float(m.group(1)) if m else None
    return {"lufs_i": grab(r"I:\s*(-?[0-9.]+) LUFS"), "lra": grab(r"LRA:\s*(-?[0-9.]+) LU"),
            "true_peak_db": grab(r"Peak:\s*(-?[0-9.]+) dBFS")}


def mean_volume(path, start=None, dur=None):
    cmd = ["ffmpeg", "-hide_banner", "-nostats"]
    if start is not None:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-i", path]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-vn", "-af", "volumedetect", "-f", "null", "-"]
    _, _, err = run(cmd)
    m = re.search(r"mean_volume:\s*(-?[0-9.]+) dB", err)
    return float(m.group(1)) if m else None


def silences(path, noise_db, min_dur, af_pre="highpass=f=100,lowpass=f=4000"):
    """[(start, end)] of quiet stretches in a file's audio."""
    af = f"{af_pre},silencedetect=noise={noise_db:.1f}dB:d={min_dur:.2f}"
    _, _, err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn",
                     "-af", af, "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"silence_start:\s*(-?[0-9.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*(-?[0-9.]+)", err)]
    out = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else None
        out.append((max(0.0, s), e))
    return out


def speech_segments(path, duration, noise_db, min_silence, pad=0.08):
    """Stretches with sound, after cutting silences longer than min_silence."""
    quiet = silences(path, noise_db, min_silence)
    keep, cur = [], 0.0
    for s, e in quiet:
        if s > cur:
            keep.append((cur, s))
        cur = e if e is not None else duration
    if cur < duration:
        keep.append((cur, duration))
    padded = []
    for s, e in keep:
        s, e = max(0.0, s - pad), min(duration, e + pad)
        if e - s < 0.12:
            continue
        if padded and s - padded[-1][1] < 0.12:
            padded[-1] = (padded[-1][0], e)
        else:
            padded.append((s, e))
    return [(round(s, 3), round(e, 3)) for s, e in padded]


# ---------------------------------------------------------------- video frames

def frame_series(path, width=128, limit_s=None, every_n=1, workdir=None):
    """Per-frame scene score and signal stats in ONE ffmpeg pass.

    Returns a list of dicts: t, scene, y (mean luma), ylow, yhigh, sat, u, v.
    limit_s analyses only the first seconds; every_n keeps every n-th frame
    (colour stats only - scene scores then mean nothing).
    """
    tmp = workdir or tempfile.mkdtemp(prefix="ms_")
    pick = f"select='not(mod(n\\,{every_n}))'," if every_n > 1 else ""
    vf = (f"{pick}scale={width}:-2,select='gte(scene\\,0)',signalstats,"
          "metadata=mode=print:file=series.txt")
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", os.path.abspath(path)]
    if limit_s:
        cmd += ["-t", f"{limit_s:.2f}"]
    code, _, err = run(cmd + ["-an", "-vf", vf, "-f", "null", "-"], cwd=tmp)
    fn = os.path.join(tmp, "series.txt")
    if code != 0 or not os.path.exists(fn):
        sys.exit(f"error: frame analysis failed: {err.strip()[-300:]}")
    rows, cur = [], None
    keymap = {"scene_score": "scene", "YAVG": "y", "YLOW": "ylow", "YHIGH": "yhigh",
              "SATAVG": "sat", "UAVG": "u", "VAVG": "v"}
    with open(fn, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("frame:"):
                m = re.search(r"pts_time:([0-9.eE+-]+)", line)
                cur = {"t": float(m.group(1)) if m else 0.0}
                rows.append(cur)
            elif "=" in line and cur is not None:
                k, val = line.strip().split("=", 1)
                k = k.split(".")[-1]
                if k in keymap:
                    try:
                        cur[keymap[k]] = float(val)
                    except ValueError:
                        pass
    if workdir is None:
        shutil.rmtree(tmp, ignore_errors=True)
    return rows


def cuts_from_series(rows, threshold, min_gap=0.15):
    """Cut times: a big picture change (scene cut) OR a sharp spike well above the
    surrounding frames (jump cuts and punch-ins, where most of the picture stays)."""
    scores = [r.get("scene", 0.0) for r in rows]
    cuts = []
    for i, r in enumerate(rows):
        s = scores[i]
        if r["t"] < 0.15:
            continue
        if s <= threshold:
            near = scores[max(0, i - 8):i] + scores[i + 2:i + 10]
            base = statistics.median(near) if near else 1.0
            if not (s >= 0.07 and s >= 4 * base + 0.03):
                continue
        # local maximum only
        if i + 1 < len(rows) and rows[i + 1].get("scene", 0) > s:
            continue
        if cuts and r["t"] - cuts[-1] < min_gap:
            continue
        cuts.append(round(r["t"], 3))
    return cuts


def gray_frame(path, t, w=64, h=114):
    """Small grayscale frame as a bytes object of w*h, or None."""
    _, out, _ = run_bytes(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{max(0, t):.3f}",
                           "-i", path, "-frames:v", "1", "-vf",
                           f"scale={w}:{h}:flags=area,format=gray", "-f", "rawvideo", "-"])
    return out if len(out) >= w * h else None


def _sample(img, w, h, x, y):
    x = clamp(x, 0, w - 1.001)
    y = clamp(y, 0, h - 1.001)
    x0, y0 = int(x), int(y)
    fx, fy = x - x0, y - y0
    i = y0 * w + x0
    a, b = img[i], img[i + 1]
    c, d = img[i + w], img[i + w + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def _centered(img, w, h, s):
    """img zoomed in by factor s around its centre (s >= 1), same size."""
    cx, cy = (w - 1) / 2, (h - 1) / 2
    return [_sample(img, w, h, cx + (x - cx) / s, cy + (y - cy) / s)
            for y in range(h) for x in range(w)]


def _diff(a, b, w, h):
    """Mean abs difference over the inner 80%, after removing mean brightness."""
    x0, x1, y0, y1 = int(w * .1), int(w * .9), int(h * .1), int(h * .9)
    ia = [a[y * w + x] for y in range(y0, y1) for x in range(x0, x1)]
    ib = [b[y * w + x] for y in range(y0, y1) for x in range(x0, x1)]
    ma, mb = sum(ia) / len(ia), sum(ib) / len(ib)
    return sum(abs((p - ma) - (q - mb)) for p, q in zip(ia, ib)) / len(ia)


def zoom_between(a, b, w, h, scales=(1.06, 1.1, 1.15, 1.2, 1.28, 1.36)):
    """How frame b relates to frame a: (scale, err_at_1, err_best).

    scale > 1: b is a zoomed-in view of a; < 1: zoomed out; 1.0: same framing.
    """
    a, b = list(a), list(b)
    e1 = _diff(a, b, w, h)
    best_s, best_e = 1.0, e1
    for s in scales:
        e_in = _diff(_centered(a, w, h, s), b, w, h)
        if e_in < best_e:
            best_s, best_e = s, e_in
        e_out = _diff(a, _centered(b, w, h, s), w, h)
        if e_out < best_e:
            best_s, best_e = 1 / s, e_out
    return round(best_s, 3), round(e1, 2), round(best_e, 2)


def dhash_series(path, fps=2.0):
    """[(t, hash256, flat, colours)] for a video, one ffmpeg pass.

    hash256 is a 16x16 difference hash of the picture's structure; colours is a
    4x4 grid of mean RGB. Reused footage matches on BOTH, two different videos
    that merely share a layout (bars, a centred face) rarely do.
    """
    W, H = 17, 16
    size = W * H * 3
    _, out, _ = run_bytes(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", path, "-an",
                           "-vf", f"fps={fps},scale={W}:{H}:flags=area,format=rgb24",
                           "-f", "rawvideo", "-"])
    res = []
    for k in range(len(out) // size):
        px = out[k * size:(k + 1) * size]
        gray = [0.299 * px[i] + 0.587 * px[i + 1] + 0.114 * px[i + 2] for i in range(0, size, 3)]
        bits = 0
        for y in range(H):
            for x in range(W - 1):
                bits = (bits << 1) | (1 if gray[y * W + x] > gray[y * W + x + 1] else 0)
        cols = []
        for by in range(4):
            for bx in range(4):
                acc = [0, 0, 0]
                for y in range(by * 4, by * 4 + 4):
                    for x in range(bx * 4, bx * 4 + 4):
                        i = (y * W + x) * 3
                        acc[0] += px[i]
                        acc[1] += px[i + 1]
                        acc[2] += px[i + 2]
                cols += [a / 16 for a in acc]
        flat = (max(gray) - min(gray)) < 24
        res.append((round(k / fps, 2), bits, flat, cols))
    return res


def hamming(a, b):
    return bin(a ^ b).count("1")


def same_frame(a, b, max_bits=26, max_color=18.0):
    """True when two dhash_series entries look like the same footage."""
    if hamming(a[1], b[1]) > max_bits:
        return False
    return sum(abs(x - y) for x, y in zip(a[3], b[3])) / len(a[3]) <= max_color


# ---------------------------------------------------------------- colour

def look_from_series(rows):
    if not rows:
        return {}
    def avg(key):
        vals = [r[key] for r in rows if key in r]
        return statistics.mean(vals) if vals else 0.0
    y, ylow, yhigh = avg("y"), avg("ylow"), avg("yhigh")
    u, v = avg("u"), avg("v")
    return {
        "brightness": round(y / 255, 3),
        "contrast": round((yhigh - ylow) / 255, 3),
        "saturation": round(avg("sat") / 128, 3),
        "warmth": round(((v - 128) - (u - 128)) / 128, 3),  # >0 warm/orange, <0 cool/teal
    }


def palette_from_frames(paths, k=6):
    from collections import Counter
    counts = Counter()
    for img in paths:
        _, raw, _ = run_bytes(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", img,
                               "-vf", "scale=16:16", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
        for i in range(0, len(raw) - 2, 3):
            r, g, b = raw[i], raw[i + 1], raw[i + 2]
            counts[(r >> 5, g >> 5, b >> 5)] += 1
    total = sum(counts.values()) or 1
    top = []
    for (r, g, b), n in counts.most_common(k):
        rgb = [min(255, (c << 5) + 16) for c in (r, g, b)]
        top.append({"hex": "#%02x%02x%02x" % tuple(rgb), "share": round(n / total, 3)})
    return top


def accent_color(palette, default="#ffd400"):
    """Most saturated, not-too-dark palette colour (for caption highlights)."""
    best, score = default, 0.0
    for p in palette or []:
        h = p["hex"].lstrip("#")
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        mx, mn = max(r, g, b), min(r, g, b)
        sat = (mx - mn) / mx if mx else 0
        s = sat * mx
        if mx > 0.45 and sat > 0.45 and s > score:
            best, score = p["hex"], s
    return best


def fmt_time(t):
    t = max(0.0, t)
    m, s = divmod(t, 60)
    return f"{int(m)}:{s:05.2f}"
