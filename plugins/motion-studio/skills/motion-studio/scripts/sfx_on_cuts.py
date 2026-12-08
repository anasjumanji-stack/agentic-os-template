"""Put sound effects on a video's cuts, the way a launch film does it: few, on time, over the music.

Sounds come from earshot (github.com/Leonxlnx/earshot): its film bank renders by id with no model and no
network. Placement follows earshot's `launch` kit preset, measured on professional music-led films: where each
role sits against the cut (offset_ms), its sync point (onset or peak), how far over the music it rides (bed_db),
and a short step-down of the music before a hit. Without earshot the script still runs on simple built-in
sounds (marked "fallback" in the plan): fine for checking timing, not for delivery.

  python3 sfx_on_cuts.py reel.mp4 --out reel_sfx.mp4                      # cuts found in the picture
  python3 sfx_on_cuts.py reel.mp4 --cuts beats.json --out reel_sfx.mp4    # cuts from beat_cuts.py analyze
  python3 sfx_on_cuts.py reel.mp4 --cuts 1.2,3.4,6.0 --reveal 6.0 --logo 13.5 --out reel_sfx.mp4
  python3 sfx_on_cuts.py reel.mp4 --cues cues.json --out reel_sfx.mp4     # [{"t": 2.0, "role": "hit"}, ...]
  python3 sfx_on_cuts.py reel.mp4 --plan-only                              # print the plan, render nothing

Roles: whoosh.short, whoosh.long, riser, hit, drop, land, pop, bell, swell, tick, click (any role of an earshot
kit file given with --kit). Auto plan: a riser into the reveal plus a hit on it, a land and a bell on the logo,
whooshes on the strongest other cuts; at most --max-fx gestures (default 5: earshot's advice is two to five
effects in a film that music leads). The plan is written next to the output as <out>.sfx.json.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np

SR = 48000

# earshot 0.4 `launch` preset (earshot/forge/kits/launch.json): sound, sync point, offset to the cut,
# level over the music bed, level without a bed (loudest role 0 dB)
LAUNCH = {
    "whoosh.short": {"sound": "whoosh_fast/crisp", "align": "peak", "offset_ms": 37, "bed_db": 9.0, "level_db": -5.5},
    "whoosh.long": {"sound": "whoosh_big/thump", "align": "peak", "offset_ms": 3, "bed_db": 8.5, "level_db": -6.5},
    "riser": {"sound": "riser/dark", "align": "peak", "offset_ms": -23, "bed_db": 8.0, "level_db": -3.5},
    "hit": {"sound": "cut_hit/punch", "align": "onset", "offset_ms": 0, "bed_db": 7.5, "level_db": -9.0},
    "drop": {"sound": "cut_hit/kick", "align": "onset", "offset_ms": 0, "bed_db": 7.0, "level_db": -8.5},
    "land": {"sound": "pro_pop_in/round", "align": "onset", "offset_ms": 30, "bed_db": 8.0, "level_db": -5.5},
    "pop": {"sound": "ui_pop/soft", "align": "onset", "offset_ms": 4, "bed_db": 8.5, "level_db": -8.0},
    "bell": {"sound": "mallet/glock", "align": "onset", "offset_ms": -20, "bed_db": 7.5, "level_db": -8.5,
             "pitch": "G5"},
    "swell": {"sound": "reverse_swell/dark", "align": "peak", "offset_ms": 42, "bed_db": 9.5, "level_db": -5.5},
    "tick": {"sound": "pro_hover_tick/ping", "align": "onset", "offset_ms": 0, "bed_db": 3.0, "level_db": 0.0},
    "click": {"sound": "fit/click/floss_lid", "align": "onset", "offset_ms": -11, "bed_db": 6.5, "level_db": 0.0},
}
STEP_DOWN = {"hit", "drop", "whoosh.long", "swell"}  # the music steps down before these and comes back on them


# ---------------------------------------------------------------- media helpers
def run(cmd, **kw):
    p = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if p.returncode:
        sys.exit(f"command failed: {' '.join(cmd[:3])} ...\n{p.stderr[-1500:]}")
    return p


def probe(path):
    p = run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type",
             "-of", "json", path])
    info = json.loads(p.stdout)
    kinds = [s.get("codec_type") for s in info.get("streams", [])]
    return float(info["format"]["duration"]), "audio" in kinds, "video" in kinds


def decode(path):
    """Any audio (or a video's audio) -> float64 stereo at 48 kHz, shape (n, 2)."""
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode:
        sys.exit(f"could not decode {path}: {p.stderr.decode()[-500:]}")
    return np.frombuffer(p.stdout, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def scene_cuts(video, threshold):
    """Picture cuts as (time, score) from ffmpeg's scene score."""
    p = subprocess.run(["ffmpeg", "-v", "info", "-i", video, "-an", "-vf",
                        f"select='gt(scene,{threshold})',metadata=print", "-f", "null", "-"],
                       capture_output=True, text=True)
    cuts, t = [], None
    for line in p.stderr.splitlines():
        m = re.search(r"pts_time:([0-9.]+)", line)
        if m:
            t = float(m.group(1))
        m = re.search(r"lavfi\.scene_score=([0-9.]+)", line)
        if m and t is not None:
            cuts.append((t, float(m.group(1))))
            t = None
    return cuts


def db(x):
    return 20 * np.log10(max(x, 1e-9))


def rms_db(seg):
    return db(float(np.sqrt(np.mean(seg ** 2)))) if len(seg) else -120.0


def loudest_50ms_db(y):
    w = int(0.05 * SR)
    mono = y.mean(axis=1) if y.ndim == 2 else y
    if len(mono) <= w:
        return rms_db(mono)
    c = np.cumsum(np.concatenate([[0.0], mono ** 2]))
    return db(float(np.sqrt(np.max(c[w:] - c[:-w]) / w)))


def sync_points(y):
    """onset: first 1 ms envelope point within 30 dB of the loudest; peak: loudest 5 ms (earshot's definitions)."""
    mono = np.abs(y).max(axis=1)
    hop = SR // 1000
    env = np.array([mono[i:i + hop].max() for i in range(0, len(mono), hop)]) if len(mono) else np.zeros(1)
    top = env.max() or 1e-9
    onset = int(np.argmax(env >= top * 10 ** (-30 / 20))) / 1000
    w = 5
    sm = np.convolve(env ** 2, np.ones(w), "valid")
    peak = (int(np.argmax(sm)) + w / 2) / 1000
    return onset, peak


# ---------------------------------------------------------------- sounds
def find_earshot(arg):
    if arg == "none":
        return None
    if arg:
        return arg.split()
    if shutil.which("earshot"):
        return ["earshot"]
    for py in (sys.executable, shutil.which("python3"), shutil.which("python"), shutil.which("py")):
        if py and subprocess.run([py, "-c", "import earshot"], capture_output=True).returncode == 0:
            return [py, "-m", "earshot"]
    return None


def earshot_take(cmd, sound, seed, pitch, tmp):
    out = os.path.join(tmp, f"{sound.replace('/', '_')}_{seed}_{pitch or ''}.wav")
    if not os.path.exists(out):
        c = cmd + ["sfx", "render", sound, "-o", out]
        if seed is not None:  # None = the sound's own seed: the delivered final
            c += ["--seed", str(seed)]
        if pitch:
            c += ["--pitch", str(pitch)]
        try:
            p = subprocess.run(c, capture_output=True, text=True)
        except OSError as e:
            raise RuntimeError(str(e))
        if p.returncode:
            raise RuntimeError(p.stderr.strip().splitlines()[-1] if p.stderr.strip() else "earshot failed")
    return decode(out)


def note_hz(pitch):
    if pitch is None:
        return 784.0
    try:
        return float(pitch)
    except ValueError:
        m = re.match(r"([A-Ga-g])([#b]?)(-?\d)", str(pitch))
        n = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[m.group(1).upper()]
        n += {"#": 1, "b": -1, "": 0}[m.group(2)]
        return 440.0 * 2 ** ((n - 9) / 12 + int(m.group(3)) - 4)


def fallback_take(role, seed, pitch):
    """Plain DSP stand-ins so timing can be checked without earshot. Not for delivery."""
    rng = np.random.default_rng(seed or 0)
    t = lambda d: np.arange(int(d * SR)) / SR

    def band_noise(n, lo, hi):
        spec = np.fft.rfft(rng.standard_normal(n))
        f = np.fft.rfftfreq(n, 1 / SR)
        spec[(f < lo) | (f > hi)] = 0
        x = np.fft.irfft(spec, n)
        return x / (np.abs(x).max() or 1)

    def fade(x, ms=8):
        k = min(len(x) // 2, int(ms * SR / 1000))
        if k:
            x[:k] *= np.linspace(0, 1, k)
            x[-k:] *= np.linspace(1, 0, k)
        return x

    if role.startswith("whoosh") or role == "swell":
        d, apex = (0.9, 0.55) if role != "whoosh.short" else (0.55, 0.3)
        tt = t(d)
        env = np.where(tt < apex, (tt / apex) ** 2.5, np.exp(-(tt - apex) / 0.09))
        x = band_noise(len(tt), 400, 7000) * env
        pan = np.clip(tt / d, 0, 1)
        y = np.stack([x * (1 - 0.5 * pan), x * (0.5 + 0.5 * pan)], 1)
    elif role == "riser":
        tt = t(1.1)
        env = (tt / tt[-1]) ** 3
        tone = np.sin(2 * np.pi * np.cumsum(200 * 6 ** (tt / tt[-1])) / SR)
        x = (0.6 * band_noise(len(tt), 800, 9000) + 0.4 * tone) * env
        y = np.stack([x, x], 1)
    elif role in ("hit", "drop"):
        tt = t(0.35)
        f = 45 + 160 * np.exp(-tt / 0.04)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.09)
        x[: int(0.004 * SR)] += band_noise(int(0.004 * SR), 1500, 8000) * 0.5
        y = np.stack([x, x], 1)
    elif role == "land":
        tt = t(0.25)
        x = np.sin(2 * np.pi * 124 * tt) * np.exp(-tt / 0.06) * np.minimum(tt / 0.004, 1)
        y = np.stack([x, x], 1)
    elif role == "bell":
        tt = t(1.4)
        f0 = note_hz(pitch)
        x = sum(a * np.sin(2 * np.pi * f0 * r * tt) * np.exp(-tt / dcy)
                for a, r, dcy in ((1, 1, 0.6), (0.4, 2.76, 0.25), (0.2, 5.4, 0.1)))
        y = np.stack([x, x], 1)
    else:  # pop, tick, click and anything else: a short blip
        tt = t(0.12)
        x = np.sin(2 * np.pi * np.cumsum(900 - 500 * tt / tt[-1]) / SR) * np.exp(-tt / 0.03)
        y = np.stack([x, x], 1)
    y = np.stack([fade(y[:, 0].copy()), fade(y[:, 1].copy())], 1)
    return y / (np.abs(y).max() or 1) * 10 ** (-1 / 20)


# ---------------------------------------------------------------- planning
def load_cuts(spec, video, threshold, duration):
    if spec in (None, "auto"):
        return scene_cuts(video, threshold), "picture"
    if os.path.exists(spec):
        with open(spec, encoding="utf-8") as f:
            d = json.load(f)
        if "segments" in d:  # beat_cuts.py analyze
            ts = [s["start"] for s in d["segments"] if s["start"] > 0.05]
            strength = dict(zip(d.get("beats_seconds", []), d.get("beat_strength", [])))
            return [(t, strength.get(t, 0.5)) for t in ts], "beats.json"
        if isinstance(d, list):
            return [(float(x), 0.5) for x in d], "json"
        sys.exit(f"{spec}: expected beat_cuts.py output or a JSON list of seconds")
    return [(float(x), 0.5) for x in spec.split(",") if x.strip()], "list"


def plan(cuts, duration, reveal, logo, max_fx, min_gap):
    cuts = sorted((t, s) for t, s in cuts if 0.25 < t < duration - 0.1)
    cues, used = [], []

    def free(t):
        return all(abs(t - u) >= min_gap for u in used)

    if reveal is None and len(cuts) >= 3:  # the strongest cut in the middle of the film
        mid = [c for c in cuts if 0.3 * duration <= c[0] <= 0.8 * duration] or cuts
        reveal = max(mid, key=lambda c: c[1])[0]
    if logo == "auto":
        tail = [c for c in cuts if c[0] >= 0.65 * duration and (reveal is None or abs(c[0] - reveal) >= min_gap)]
        logo = tail[-1][0] if tail else None
    elif logo == "none":
        logo = None
    if reveal is not None and max_fx >= 1:
        cues += [{"t": reveal, "role": "riser", "why": "builds into the reveal"},
                 {"t": reveal, "role": "hit", "why": "the reveal"}]
        used.append(reveal)
    if logo is not None and len(used) < max_fx and free(logo):
        cues += [{"t": logo, "role": "land", "why": "the logo lands"},
                 {"t": logo, "role": "bell", "why": "the logo resolves"}]
        used.append(logo)
    for t, s in sorted(cuts, key=lambda c: -c[1]):
        if len(used) >= max_fx:
            break
        if free(t) and (logo is None or t < logo):
            cues.append({"t": t, "role": "whoosh.short", "why": f"cut (score {s:.2f})"})
            used.append(t)
    return sorted(cues, key=lambda c: (c["t"], c["role"] != "riser"))


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out", help="output video (default: <video>_sfx.mp4)")
    ap.add_argument("--cuts", default="auto", help="auto (from the picture), beats.json, cuts.json or 1.2,3.4,...")
    ap.add_argument("--cues", help='JSON list of {"t": seconds, "role": ..., "sound": id?, "pitch": ...?}')
    ap.add_argument("--reveal", type=float, help="the hero moment (default: strongest cut mid-film)")
    ap.add_argument("--logo", default="auto", help="seconds, auto (last cut in the last third) or none")
    ap.add_argument("--max-fx", type=int, default=5, help="most gestures in the film (default 5)")
    ap.add_argument("--min-gap", type=float, default=0.8, help="seconds between gestures (default 0.8)")
    ap.add_argument("--scene", type=float, default=0.3, help="scene-score threshold for --cuts auto")
    ap.add_argument("--kit", help="earshot kit.json: its roles replace the launch preset's sounds and numbers")
    ap.add_argument("--earshot", help='command, e.g. "earshot" or "python -m earshot"; "none" = fallback sounds')
    ap.add_argument("--lufs", type=float, default=-14.0, help="master loudness (default -14 LUFS)")
    ap.add_argument("--fx-gain", type=float, default=0.0, help="dB added to every effect (taste)")
    ap.add_argument("--step-down", type=float, default=8.0, help="dB the music dips before a hit (0 = off)")
    ap.add_argument("--plan-only", action="store_true")
    a = ap.parse_args()

    for exe in ("ffmpeg", "ffprobe"):
        if not shutil.which(exe):
            sys.exit(f"{exe} not found on PATH")
    duration, has_audio, has_video = probe(a.video)
    roles = {k: dict(v) for k, v in LAUNCH.items()}
    if a.kit:
        with open(a.kit, encoding="utf-8") as f:
            for r, v in json.load(f).get("roles", {}).items():
                if v:
                    roles[r] = {**roles.get(r, {"align": "onset", "offset_ms": 0, "bed_db": 6, "level_db": -6}), **v}
                    if v.get("pitches"):
                        roles[r]["pitch"] = v["pitches"][0]
                else:
                    roles.pop(r, None)

    if a.cues:
        with open(a.cues, encoding="utf-8") as f:
            cues = json.load(f)
        source = "cues"
    else:
        cuts, source = load_cuts(a.cuts, a.video, a.scene, duration)
        cues = plan(cuts, duration, a.reveal, a.logo if a.logo in ("auto", "none") else float(a.logo),
                    a.max_fx, a.min_gap)
    cues = [c for c in cues if c["role"] in roles or c.get("sound")]

    es = find_earshot(a.earshot)
    out = a.out or os.path.splitext(a.video)[0] + "_sfx.mp4"
    print(f"{len(cues)} sounds from {source} cuts, {'earshot' if es else 'fallback sounds (install earshot)'}, "
          f"{'over the music' if has_audio else 'no music in the video'}")
    if not cues:
        sys.exit("nothing to place: no cuts found (try --scene 0.2, --cuts or --cues)")

    tmp = tempfile.mkdtemp(prefix="sfx_")
    bed = decode(a.video) if has_audio else np.zeros((int(duration * SR), 2))
    n = max(len(bed), int(duration * SR))
    bed = np.pad(bed, ((0, n - len(bed)), (0, 0)))
    gain = np.ones(n)
    fx = np.zeros((n, 2))
    seeds = {}
    for c in cues:
        r = dict(roles.get(c["role"], {"align": "onset", "offset_ms": 0, "bed_db": 6, "level_db": -6}))
        r.update({k: c[k] for k in ("sound", "pitch", "align", "offset_ms", "bed_db", "level_db") if k in c})
        k = seeds.get(r.get("sound", c["role"]), 0)
        seeds[r.get("sound", c["role"])] = k + 1
        seed = None if k == 0 else 1000 + k  # first use: the sound's own take; repeats: new takes
        kind = "fallback"
        y = None
        if es and r.get("sound"):
            try:
                y, kind = earshot_take(es, r["sound"], seed, r.get("pitch"), tmp), "earshot"
            except RuntimeError as e:
                print(f"! earshot {r['sound']}: {e}; using the fallback sound")
        if y is None:
            y = fallback_take(c["role"], seed, r.get("pitch"))
        onset, peak = sync_points(y)
        anchor = peak if r["align"] == "peak" else onset
        start = c["t"] + r["offset_ms"] / 1000 - anchor
        if has_audio:
            i0 = int(max(0.0, c["t"] - 1.0) * SR)
            bed_level = rms_db(bed[i0:int(c["t"] * SR)])
            target = (bed_level + r["bed_db"]) if bed_level > -60 else (-14 + r["level_db"])
        else:
            target = -12 + r["level_db"]
        g = 10 ** ((target + a.fx_gain - loudest_50ms_db(y)) / 20)
        s = int(round(start * SR))
        a0, b0 = max(0, s), min(n, s + len(y))
        if b0 > a0:
            fx[a0:b0] += y[a0 - s:b0 - s] * g
        if has_audio and a.step_down > 0 and c["role"] in STEP_DOWN:
            k0, k1 = int(max(0, c["t"] - 0.4) * SR), int(c["t"] * SR)
            dip = 10 ** (-a.step_down / 20)
            ramp = min(int(0.1 * SR), k1 - k0)
            gain[k0:k1] = np.minimum(gain[k0:k1], dip)
            if ramp > 0:
                gain[k0:k0 + ramp] = np.minimum(gain[k0:k0 + ramp], np.linspace(1, dip, ramp))
            back = min(int(0.03 * SR), n - k1)
            gain[k1:k1 + back] = np.minimum(gain[k1:k1 + back], np.linspace(dip, 1, back))
        c.update({"start_s": round(start, 3), "sound": r.get("sound", c["role"]), "source": kind,
                  "align": r["align"], "sync_s": round(start + anchor, 3), "level_db": round(target, 1)})
        print(f"  {c['t']:6.2f}s  {c['role']:<12} {c['sound']:<22} {kind:<8} {r['align']} at "
              f"{start + anchor:6.3f}s  {c.get('why', '')}")

    with open(out + ".sfx.json", "w", encoding="utf-8") as f:
        json.dump({"video": os.path.basename(a.video), "duration_s": round(duration, 3), "cues": cues}, f, indent=2)
    if a.plan_only:
        print(f"plan: {out}.sfx.json")
        return

    mix = bed * gain[:, None] + fx
    raw = os.path.join(tmp, "mix.f32")
    mix.astype(np.float32).tofile(raw)
    master = os.path.join(tmp, "master.wav")
    run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw,
         "-af", f"loudnorm=I={a.lufs}:TP=-1.0:LRA=11", "-ar", str(SR), master])
    if has_video:
        run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-i", master, "-map", "0:v:0", "-map", "1:a:0",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out])
    else:
        run(["ffmpeg", "-v", "error", "-y", "-i", master, out])
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"wrote {out} and {out}.sfx.json")


if __name__ == "__main__":
    main()
