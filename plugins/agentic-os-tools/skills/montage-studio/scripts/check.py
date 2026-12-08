#!/usr/bin/env python3
"""Check a rendered video: how close is it to the style, and is it truly original?

Usage:
    python check.py final.mp4 --style fingerprint.json|NAME [--reference ref.mp4]
                    [--recipe recipe.json] [--report check.json]

Style match: the same measurements as fingerprint.py, run on the new video and
compared with the reference's numbers -> a score out of 100 with the gaps.
Originality guard (needs --reference): perceptual hashes of both videos every
0.5 s; any near-identical frame is listed and the check FAILS, because no frame of
the reference may appear in the new video. The sound envelopes are compared too,
to catch a reused soundtrack.
Exit code 0 = pass, 2 = originality problem.
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio_common as sc  # noqa: E402
from fingerprint import DEFAULT_LIBRARY, analyze  # noqa: E402
from make_recipe import load_style  # noqa: E402


def ratio_score(a, b, tol=2.0):
    if not a or not b:
        return None
    return max(0.0, 1 - abs(math.log(a / b)) / math.log(tol))


def diff_score(a, b, tol):
    if a is None or b is None:
        return None
    return max(0.0, 1 - abs(a - b) / tol)


def music_beat_ratio(out, recipe, recipe_path):
    """Share of the new video's cuts that land on the beats of the music it uses.

    Measured on the music file itself: in the final mix the voice hides the beat.
    """
    m = (recipe or {}).get("music")
    if not m:
        return None
    base = os.path.dirname(os.path.abspath(recipe_path))
    src = m["src"] if os.path.isabs(m["src"]) else os.path.join(base, m["src"])
    if not os.path.isfile(src):
        return None
    env, efps = sc.onset_envelope(src)
    _, beats, conf = sc.beat_track(env, efps)
    beats = [b - m.get("in", 0) for b in beats if b >= m.get("in", 0)]
    cuts = out["details"]["cuts"]
    if conf < 0.2 or not beats or not cuts:
        return None
    return round(sum(1 for c in cuts if min(abs(c - b) for b in beats) <= 0.08) / len(cuts), 2)


def style_score(ref, out, beat_ratio=None):
    rows = []

    def add(name, w, s, rv, ov):
        rows.append({"metric": name, "weight": w, "score": None if s is None else round(s, 2),
                     "reference": rv, "yours": ov})
    rp, op = ref["pacing"], out["pacing"]
    add("avg shot length (s)", 18, ratio_score(op["avg_shot_s"], rp["avg_shot_s"]), rp["avg_shot_s"], op["avg_shot_s"])
    add("cuts per 10 s", 12, ratio_score(op["cuts_per_10s"] or 0.01, rp["cuts_per_10s"] or 0.01), rp["cuts_per_10s"], op["cuts_per_10s"])
    add("first cut / hook (s)", 10, diff_score(out["hook"]["first_cut_s"] or out["format"]["duration_s"],
                                               ref["hook"]["first_cut_s"] or ref["format"]["duration_s"], 1.5),
        ref["hook"]["first_cut_s"], out["hook"]["first_cut_s"])
    rl, ol = ref["look"], out["look"]
    add("brightness", 8, diff_score(ol.get("brightness"), rl.get("brightness"), 0.25), rl.get("brightness"), ol.get("brightness"))
    add("contrast", 5, diff_score(ol.get("contrast"), rl.get("contrast"), 0.3), rl.get("contrast"), ol.get("contrast"))
    add("saturation", 7, diff_score(ol.get("saturation"), rl.get("saturation"), 0.4), rl.get("saturation"), ol.get("saturation"))
    add("warmth", 5, diff_score(ol.get("warmth"), rl.get("warmth"), 0.15), rl.get("warmth"), ol.get("warmth"))
    re_, oe = ref["edit"], out["edit"]
    energy_ref = re_["punch_in_ratio"] + re_["scene_change_ratio"]
    energy_out = oe["punch_in_ratio"] + oe["scene_change_ratio"]
    add("zoom/scene changes at cuts", 8, diff_score(energy_out, energy_ref, 1.0), round(energy_ref, 2), round(energy_out, 2))
    add("push-in shots", 4, diff_score(oe["push_in_shot_ratio"], re_["push_in_shot_ratio"], 0.6),
        re_["push_in_shot_ratio"], oe["push_in_shot_ratio"])
    ra, oa = ref.get("audio") or {}, out.get("audio") or {}
    # the recipe aims for the reference's loudness kept inside the platforms' range
    target = sc.clamp(ra["lufs_i"], -16.0, -9.0) if ra.get("lufs_i") is not None else None
    add("loudness (LUFS)", 8, diff_score(oa.get("lufs_i"), target, 6.0), target, oa.get("lufs_i"))
    if (ra.get("cuts_on_beat_ratio") or 0) >= 0.5:
        mine = beat_ratio if beat_ratio is not None else (oa.get("cuts_on_beat_ratio") or 0)
        add("cuts on the beat", 7, diff_score(mine, ra["cuts_on_beat_ratio"], 0.8),
            ra["cuts_on_beat_ratio"], mine)
    rf, of = ref["format"], out["format"]
    add("aspect", 8, 1.0 if rf["aspect"] == of["aspect"] else 0.0, rf["aspect"], of["aspect"])
    scored = [r for r in rows if r["score"] is not None]
    wsum = sum(r["weight"] for r in scored) or 1
    total = round(100 * sum(r["weight"] * r["score"] for r in scored) / wsum)
    return total, rows


def envelope(path, fps=20):
    s = sc.pcm(path, 8000)
    hop = 8000 // fps
    e = [math.sqrt(x) for x in sc.frame_energy(s, hop)]
    if not e:
        return []
    m = sum(e) / len(e)
    sd = math.sqrt(sum((x - m) ** 2 for x in e) / len(e)) or 1
    return [(x - m) / sd for x in e]


def max_xcorr(a, b, win=100, step=50):
    """Highest correlation between any 5 s window of a and any window of b."""
    best = 0.0
    for i in range(0, max(1, len(a) - win), step):
        wa = a[i:i + win]
        if len(wa) < win:
            break
        for j in range(0, max(1, len(b) - win), 5):
            wb = b[j:j + win]
            if len(wb) < win:
                break
            c = sum(x * y for x, y in zip(wa, wb)) / win
            best = max(best, c)
    return round(best, 2)


def originality(out_path, ref_path):
    ho = sc.dhash_series(out_path)
    hr = [h for h in sc.dhash_series(ref_path) if not h[2]]
    hits = []
    for e in ho:
        if e[2]:
            continue
        m = next((r for r in sorted(hr, key=lambda r: sc.hamming(e[1], r[1])) if sc.same_frame(e, r)), None)
        if m:
            hits.append({"yours_s": e[0], "reference_s": m[0], "distance": sc.hamming(e[1], m[1])})
    res = {"frames_checked": len(ho), "matching_frames": hits}
    if sc.probe(out_path)["has_audio"] and sc.probe(ref_path)["has_audio"]:
        res["audio_similarity"] = max_xcorr(envelope(out_path), envelope(ref_path))
    res["pass"] = not hits and res.get("audio_similarity", 0) < 0.85
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--style", required=True)
    ap.add_argument("--library", default=DEFAULT_LIBRARY)
    ap.add_argument("--reference", help="the reference video, for the originality guard")
    ap.add_argument("--recipe", help="recipe.json, to confirm size and length")
    ap.add_argument("--report", help="write the full result as JSON here")
    args = ap.parse_args()
    ref, _ = load_style(args.style, args.library)
    out = analyze(args.video, None, ref["pacing"].get("scene_threshold", 0.3), motion=True, sheet=False)
    rc = sc.load_json(args.recipe) if args.recipe else None
    score, rows = style_score(ref, out, music_beat_ratio(out, rc, args.recipe) if rc else None)
    print(f"style match {score}/100   (75+ = clearly the same style)")
    for r in rows:
        s = "  -" if r["score"] is None else f"{r['score']:.2f}"
        print(f"  {s}  {r['metric']:<28} ref {r['reference']!s:<8} yours {r['yours']}")
    report = {"video": os.path.basename(args.video), "style": ref["name"], "score": score, "metrics": rows}
    if rc:
        o, f = rc["output"], out["format"]
        ok = (f["width"], f["height"]) in ((o["width"], o["height"]), (o["width"] // 2 // 2 * 2, o["height"] // 2 // 2 * 2))
        dur_ok = abs(f["duration_s"] - rc["stats"]["total_s"]) < 0.25
        print(f"format      {f['width']}x{f['height']} {f['duration_s']}s  "
              f"{'ok' if ok and dur_ok else 'CHECK: differs from recipe'}")
        report["format_ok"] = ok and dur_ok
    code = 0
    if args.reference:
        og = originality(args.video, args.reference)
        report["originality"] = og
        if og["pass"]:
            print(f"originality PASS  no reference frames among {og['frames_checked']} checked"
                  + (f", sound similarity {og['audio_similarity']}" if "audio_similarity" in og else ""))
        else:
            code = 2
            print("originality FAIL")
            for h in og["matching_frames"][:10]:
                print(f"  your {h['yours_s']}s looks like reference {h['reference_s']}s (distance {h['distance']})")
            if og.get("audio_similarity", 0) >= 0.85:
                print(f"  sound follows the reference's soundtrack (similarity {og['audio_similarity']})")
    else:
        print("originality skipped (pass --reference ref.mp4 before deleting the reference)")
    if args.report:
        sc.save_json(report, args.report)
    sys.exit(code)


if __name__ == "__main__":
    main()
