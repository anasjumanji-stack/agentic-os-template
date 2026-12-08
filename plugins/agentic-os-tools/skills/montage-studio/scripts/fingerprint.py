#!/usr/bin/env python3
"""Style fingerprint of a reference video (picture AND sound).

Usage:
    python fingerprint.py REF.mp4 --out _reference/fp [--name my-style]
                          [--threshold 0.3] [--subs ref.srt] [--max-frames 12]
                          [--no-motion] [--save-style NAME] [--library DIR]

Writes to --out:
    fingerprint.json   numbers only: format, pacing, hook, cut types (jump / punch-in /
                       scene change), camera moves, flashes, colour grade, palette,
                       loudness, tempo, cuts on the beat, dead air, caption pace
    contact_sheet.jpg  one frame per shot      } for LOOKING only, delete with the
    hook_strip.jpg     first 3 s, every 0.5 s  } reference when the job is done
    frames/NNN.jpg

Nothing of the reference's footage, sound or words is stored in fingerprint.json,
so it can be kept in a style library (--save-style) and reused on any later video.
Standard library + ffmpeg only.
"""
import argparse
import datetime
import math
import os
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio_common as sc  # noqa: E402

DEFAULT_LIBRARY = os.environ.get("MONTAGE_STYLES") or os.path.join(
    os.path.expanduser("~"), ".montage-studio", "styles")

LOOK_NOTES_TEMPLATE = {
    "filled": False,
    "captions": {
        "present": None,          # true / false
        "position_y": None,       # 0 = top, 1 = bottom, e.g. 0.62
        "size": None,             # caption height as share of frame height, e.g. 0.045
        "words_per_cue": None,    # 1-2 word pops, 3-5 short lines ...
        "font_weight": None,      # "bold" / "regular"
        "color": None,            # "#ffffff"
        "highlight_color": None,  # active-word colour, e.g. "#ffd400"
        "box": None,              # true if text sits on a solid box
        "animation": None,        # "pop" / "none" / "typewriter"
        "case": None,             # "upper" / "as-is"
    },
    "framing": None,        # e.g. "chest-up talking head, centred, eye line at top third"
    "text_overlays": None,  # e.g. "big 2-line hook title on top 0-2 s"
    "broll": None,          # e.g. "screen recordings and hands, ~1 in 3 shots"
    "hook": None,           # what happens in the first 2 s, in general words
    "other": None,
}


def classify_shots(path, info, cuts, bounds, rows, motion=True, max_items=40):
    """Cut types and in-shot camera moves from small grayscale frames."""
    w = 64
    h = max(36, int(round(w * info["height"] / max(1, info["width"]))))
    fps = info.get("fps") or 30
    res = {"cut_types": [], "shot_moves": []}
    if not motion:
        return res
    idx = list(range(len(cuts)))
    if len(idx) > max_items:
        idx = [idx[int(i * len(idx) / max_items)] for i in range(max_items)]
    for i in idx:
        c = cuts[i]
        a = sc.gray_frame(path, c - 1.5 / fps, w, h)
        b = sc.gray_frame(path, c + 1.5 / fps, w, h)
        if not (a and b):
            continue
        s, e1, eb = sc.zoom_between(a[:w * h], b[:w * h], w, h)
        same = eb <= 12.0
        if same and abs(math.log(s)) >= math.log(1.05):
            kind = "punch_in" if s > 1 else "punch_out"
        elif same:
            kind = "jump"
        else:
            kind = "scene"
        res["cut_types"].append({"t": c, "type": kind, "scale": s})
    shots = list(zip(bounds, bounds[1:]))
    sidx = list(range(len(shots)))
    if len(sidx) > max_items:
        sidx = [sidx[int(i * len(sidx) / max_items)] for i in range(max_items)]
    for i in sidx:
        s0, s1 = shots[i]
        d = s1 - s0
        if d < 0.5:
            continue
        a = sc.gray_frame(path, s0 + max(0.08, 0.15 * d), w, h)
        b = sc.gray_frame(path, s1 - max(0.08, 0.15 * d), w, h)
        if not (a and b):
            continue
        s, e1, eb = sc.zoom_between(a[:w * h], b[:w * h], w, h,
                                    scales=(1.03, 1.06, 1.1, 1.15, 1.2))
        if abs(math.log(s)) >= math.log(1.025) and eb < 0.8 * e1:
            move = "push_in" if s > 1 else "pull_out"
        elif e1 > 18:
            move = "moving"
        else:
            move = "static"
        res["shot_moves"].append({"shot": i + 1, "dur": round(d, 2), "move": move,
                                  "zoom_per_s": round((s - 1) / d, 3) if move in ("push_in", "pull_out") else 0})
    return res


def transitions(rows, cuts):
    flashes, dips = 0, 0
    for c in cuts:
        near = [r["y"] for r in rows if abs(r["t"] - c) <= 0.2 and "y" in r]
        around = [r["y"] for r in rows if 0.2 < abs(r["t"] - c) <= 1.0 and "y" in r]
        if not near or not around:
            continue
        base = statistics.median(around)
        if max(near) > 170 and max(near) - base > 50:
            flashes += 1
        elif min(near) < 22 and base - min(near) > 40:
            dips += 1
    black_runs, run = 0, 0
    for r in rows:
        if r.get("y", 255) < 20:
            run += 1
        else:
            black_runs += 1 if run >= 2 else 0
            run = 0
    n = max(1, len(cuts))
    return {"flash_ratio": round(flashes / n, 2), "dip_to_black_ratio": round(dips / n, 2),
            "black_segments": black_runs, "hard_cut_ratio": round(1 - (flashes + dips) / n, 2)}


def caption_stats(subs_path):
    """Pacing of the reference's own captions. Counts words; stores no text."""
    tm = re.compile(r"(\d+):(\d{2}):(\d{2})[.,](\d{3})|(\d{2}):(\d{2})[.,](\d{3})")

    def secs(m):
        if m.group(1) is not None:
            hh, mi, s, ms = (int(m.group(i)) for i in (1, 2, 3, 4))
        else:
            hh, mi, s, ms = 0, int(m.group(5)), int(m.group(6)), int(m.group(7))
        return hh * 3600 + mi * 60 + s + ms / 1000
    text = open(subs_path, encoding="utf-8", errors="replace").read().replace("\r", "")
    cues = []
    for block in re.split(r"\n\s*\n", text):
        lines = [l for l in block.split("\n") if l.strip()]
        for i, line in enumerate(lines):
            if "-->" in line:
                a, b = line.split("-->", 1)
                ma, mb = tm.search(a), tm.search(b)
                if ma and mb:
                    words = " ".join(re.sub(r"<[^>]+>", "", l) for l in lines[i + 1:]).split()
                    d = secs(mb) - secs(ma)
                    if d > 0 and words:
                        cues.append((d, len(words)))
                break
    if not cues:
        return None
    tw, tt = sum(w for _, w in cues), sum(d for d, _ in cues)
    return {"cues": len(cues), "words_per_second": round(tw / tt, 2),
            "avg_words_per_cue": round(tw / len(cues), 1), "avg_cue_s": round(tt / len(cues), 2)}


def audio_profile(path, cuts, duration):
    loud = sc.loudness(path)
    quiet = sc.silences(path, -40, 0.3, af_pre="anull")
    dead = sum(((e if e is not None else duration) - s) for s, e in quiet)
    env, efps = sc.onset_envelope(path)
    bpm, beats, conf = sc.beat_track(env, efps)
    on_beat = on_grid = None
    if beats and cuts:
        halves = beats + [round((a + b) / 2, 3) for a, b in zip(beats, beats[1:])]
        on_beat = sum(1 for c in cuts if min(abs(c - b) for b in beats) <= 0.08) / len(cuts)
        on_grid = sum(1 for c in cuts if min(abs(c - b) for b in halves) <= 0.07) / len(cuts)
    dead_ratio = dead / duration if duration else 0
    return {
        **loud,
        "dead_air_ratio": round(dead_ratio, 3),
        "bpm": bpm if conf >= 0.2 else None,
        "beat_confidence": conf,
        "music_likely": bool(conf >= 0.35 and dead_ratio < 0.1),
        "cuts_on_beat_ratio": round(on_beat, 2) if on_beat is not None else None,
        "cuts_on_half_beat_grid_ratio": round(on_grid, 2) if on_grid is not None else None,
    }


def tile(frames_dir, n, dest, cols):
    if n == 0:
        return False
    rows = math.ceil(n / cols)
    sc.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-start_number", "1",
            "-i", os.path.join(frames_dir, "%03d.jpg"), "-frames:v", "1",
            "-vf", f"tile={cols}x{rows}:padding=6:margin=6:color=gray", "-q:v", "3", dest])
    return os.path.exists(dest)


def grab(path, t, dest, width=320):
    sc.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{max(0, t):.3f}",
            "-i", path, "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "4", dest])
    return os.path.exists(dest)


def analyze(path, out=None, threshold=0.3, max_frames=12, motion=True, subs=None,
            sheet=True, name=None):
    sc.need("ffmpeg", "ffprobe")
    info = sc.probe(path)
    if not info["has_video"]:
        sys.exit("error: no video stream in the file")
    dur = info["duration_s"]
    rows = sc.frame_series(path)
    cuts = [c for c in sc.cuts_from_series(rows, threshold) if c < dur - 0.1]
    bounds = [0.0] + cuts + [dur]
    shots = [round(b - a, 3) for a, b in zip(bounds, bounds[1:]) if b - a > 0]
    avg = statistics.mean(shots) if shots else dur
    srt = sorted(shots) or [dur]

    def pct(p):
        return round(srt[min(len(srt) - 1, int(p * len(srt)))], 2)
    win = 3.0
    curve = [sum(1 for c in cuts if k * win <= c < (k + 1) * win)
             for k in range(int(math.ceil(dur / win)))]

    kinds = classify_shots(path, info, cuts, bounds, rows, motion)
    ct = kinds["cut_types"]
    nct = max(1, len(ct))
    moves = kinds["shot_moves"]
    nmv = max(1, len(moves))
    punch_scales = [c["scale"] for c in ct if c["type"] == "punch_in"]
    push = [m["zoom_per_s"] for m in moves if m["move"] == "push_in"]

    fp = {
        "schema": sc.SCHEMA_FINGERPRINT,
        "name": name or os.path.splitext(os.path.basename(path))[0],
        "source_file": os.path.basename(path),
        "analyzed": datetime.date.today().isoformat(),
        "format": {**{k: info[k] for k in ("width", "height", "fps", "duration_s", "has_audio")},
                   "aspect": sc.aspect_label(info["width"], info["height"])},
        "pacing": {
            "shots": len(shots), "cuts_per_10s": round(len(cuts) / dur * 10, 2) if dur else 0,
            "avg_shot_s": round(avg, 2), "median_shot_s": round(statistics.median(shots), 2) if shots else dur,
            "p20_shot_s": pct(0.2), "p80_shot_s": pct(0.8),
            "label": "fast" if avg < 1.5 else "medium" if avg < 3.5 else "slow",
            "shot_lengths_s": [round(s, 2) for s in shots],
            "cuts_per_3s_curve": curve, "scene_threshold": threshold,
        },
        "hook": {
            "first_cut_s": cuts[0] if cuts else None,
            "cuts_first_3s": sum(1 for c in cuts if c < 3),
        },
        "edit": {
            "jump_cut_ratio": round(sum(1 for c in ct if c["type"] == "jump") / nct, 2),
            "punch_in_ratio": round(sum(1 for c in ct if c["type"] in ("punch_in", "punch_out")) / nct, 2),
            "scene_change_ratio": round(sum(1 for c in ct if c["type"] == "scene") / nct, 2),
            "typical_punch_scale": round(statistics.median(punch_scales), 3) if punch_scales else None,
            "push_in_shot_ratio": round(len(push) / nmv, 2),
            "pull_out_shot_ratio": round(sum(1 for m in moves if m["move"] == "pull_out") / nmv, 2),
            "moving_shot_ratio": round(sum(1 for m in moves if m["move"] == "moving") / nmv, 2),
            "typical_push_per_s": round(statistics.median(push), 3) if push else None,
            "motion_analyzed": motion,
            **transitions(rows, cuts),
        },
        "look": sc.look_from_series(rows),
        "audio": audio_profile(path, cuts, dur) if info["has_audio"] else None,
        "captions": caption_stats(subs) if subs and os.path.isfile(subs) else None,
        "look_notes": dict(LOOK_NOTES_TEMPLATE, captions=dict(LOOK_NOTES_TEMPLATE["captions"])),
        "details": {"cuts": cuts, "cut_types": ct, "shot_moves": moves},
    }

    if out:
        out = os.path.abspath(out)
        fdir = os.path.join(out, "frames")
        os.makedirs(fdir, exist_ok=True)
        for f in os.listdir(fdir):
            if f.endswith(".jpg"):
                os.remove(os.path.join(fdir, f))
        frames = []
        if sheet:
            mids = [(a + b) / 2 for a, b in zip(bounds, bounds[1:]) if b - a > 0]
            if len(mids) > max_frames:
                mids = [mids[int(i * len(mids) / max_frames)] for i in range(max_frames)]
            for i, t in enumerate(mids, 1):
                d = os.path.join(fdir, f"{i:03d}.jpg")
                if grab(path, t, d):
                    frames.append(d)
            tile(fdir, len(frames), os.path.join(out, "contact_sheet.jpg"), cols=4)
            hdir = os.path.join(out, "hook")
            os.makedirs(hdir, exist_ok=True)
            hn = 0
            for i, t in enumerate([0.05, 0.5, 1.0, 1.5, 2.0, 2.5], 1):
                if t < dur and grab(path, t, os.path.join(hdir, f"{i:03d}.jpg"), 240):
                    hn += 1
            tile(hdir, hn, os.path.join(out, "hook_strip.jpg"), cols=max(1, hn))
        fp["look"]["palette"] = sc.palette_from_frames(frames) if frames else []
        sc.save_json(fp, os.path.join(out, "fingerprint.json"))
    return fp


def summary(fp):
    f, p, e, l, a = fp["format"], fp["pacing"], fp["edit"], fp["look"], fp["audio"]
    lines = [
        f"format   {f['aspect']} {f['width']}x{f['height']} {f['fps']}fps {f['duration_s']}s",
        f"pacing   {p['shots']} shots, avg {p['avg_shot_s']}s ({p['label']}), {p['cuts_per_10s']} cuts/10s, "
        f"first cut {fp['hook']['first_cut_s']}s, {fp['hook']['cuts_first_3s']} cuts in first 3s",
        f"edit     jump {e['jump_cut_ratio']}, punch-in {e['punch_in_ratio']} "
        f"(x{e['typical_punch_scale']}), scene {e['scene_change_ratio']}, push-in shots {e['push_in_shot_ratio']}, "
        f"flash {e['flash_ratio']}",
        f"look     bright {l.get('brightness')} contrast {l.get('contrast')} sat {l.get('saturation')} "
        f"warmth {l.get('warmth')}  " + " ".join(c["hex"] for c in l.get("palette", [])),
    ]
    if a:
        lines.append(f"audio    {a['lufs_i']} LUFS, bpm {a['bpm']} (conf {a['beat_confidence']}), "
                     f"cuts on beat {a['cuts_on_beat_ratio']}, dead air {a['dead_air_ratio']}, "
                     f"music {'likely' if a['music_likely'] else 'unlikely'}")
    if fp.get("captions"):
        c = fp["captions"]
        lines.append(f"captions {c['words_per_second']} words/s, {c['avg_words_per_cue']} words per cue")
    return "\n".join(lines)


def save_style(fp, name, library):
    os.makedirs(library, exist_ok=True)
    keep = dict(fp, name=name)
    dest = os.path.join(library, f"{name}.json")
    sc.save_json(keep, dest)
    return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", help="label for this style")
    ap.add_argument("--subs", help="the reference's .srt/.vtt, for caption pace (words counted, not kept)")
    ap.add_argument("--threshold", type=float, default=0.3,
                    help="scene-change sensitivity: 0.2 finds more cuts, 0.45 fewer")
    ap.add_argument("--max-frames", type=int, default=12)
    ap.add_argument("--no-motion", action="store_true", help="skip cut-type and zoom analysis (faster)")
    ap.add_argument("--save-style", metavar="NAME", help="also save the fingerprint in the style library")
    ap.add_argument("--library", default=DEFAULT_LIBRARY, help=f"style library folder (default {DEFAULT_LIBRARY})")
    args = ap.parse_args()
    if not os.path.isfile(args.video):
        sys.exit(f"error: file not found: {args.video}")
    fp = analyze(args.video, args.out, args.threshold, args.max_frames, not args.no_motion,
                 args.subs, True, args.name or args.save_style)
    print(summary(fp))
    print(f"wrote    {os.path.join(os.path.abspath(args.out), 'fingerprint.json')} + contact_sheet.jpg + hook_strip.jpg")
    if args.save_style:
        print(f"saved    style '{args.save_style}' -> {save_style(fp, args.save_style, args.library)}")
    if fp["pacing"]["shots"] <= 1 and fp["format"]["duration_s"] > 6:
        print("note     no cuts found: if the video is clearly cut, rerun with --threshold 0.2")


if __name__ == "__main__":
    main()
