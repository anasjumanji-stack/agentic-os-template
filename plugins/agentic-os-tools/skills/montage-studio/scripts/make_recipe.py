#!/usr/bin/env python3
"""Turn a style fingerprint + the owner's OWN footage into an editable edit recipe.

Usage:
    python make_recipe.py --style _reference/fp/fingerprint.json   (or a library style name)
                          --main talk1.mp4 [talk2.mp4 ...]
                          [--broll shot1.mp4 product.jpg ...] [--music track.mp3]
                          [--captions auto|none|words.srt|script.txt] [--lang ar]
                          [--hook-text "..."] [--mode auto|talk|montage] [--duration 20]
                          [--size 1080x1920] [--fps 30] --out project/recipe.json

Writes recipe.json (what render.py does) and recipe_review.md (Arabic summary for
the owner to approve). Nothing from the reference video is used: only the
numbers in the fingerprint and the notes written after looking at it.

talk mode    the main clips have speech: silences are cut out (jump cuts), the
             reference's shot rhythm decides where the zoom changes (punch-ins),
             b-roll replaces the picture while the voice keeps going, captions
             follow the words.
montage mode no speech: shots follow the reference's shot lengths, snapped to the
             music's beats when the reference cuts on the beat.
"""
import argparse
import os
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio_common as sc  # noqa: E402
from fingerprint import DEFAULT_LIBRARY  # noqa: E402

EXPORT_SIZES = {"9:16": (1080, 1920), "4:5": (1080, 1350), "1:1": (1080, 1080),
                "16:9": (1920, 1080), "4:3": (1440, 1080)}
PUNCT = re.compile(r"[.!?؟،,:;…]$")


def load_style(ref, library):
    path = ref if os.path.isfile(ref) else os.path.join(library, f"{ref}.json")
    if not os.path.isfile(path):
        sys.exit(f"error: style not found: {ref} (looked in {library})")
    fp = sc.load_json(path)
    if fp.get("schema") != sc.SCHEMA_FINGERPRINT:
        sys.exit(f"error: {path} is not a montage-studio fingerprint")
    return fp, path


def q(t, fps):
    """Round a duration to whole frames."""
    return round(round(t * fps) / fps, 4)


def rel(path, base):
    try:
        return os.path.relpath(os.path.abspath(path), base)
    except ValueError:  # other drive on Windows
        return os.path.abspath(path)


# ------------------------------------------------------------- timeline building

def talk_pieces(mains, fp, fps):
    pace = fp["pacing"]["label"]
    min_sil = {"fast": 0.25, "medium": 0.4, "slow": 0.7}[pace]
    pieces, raw_total, t = [], 0.0, 0.0
    for m in mains:
        info = m["info"]
        dur = info["duration_s"]
        raw_total += dur
        if not info["has_audio"]:
            segs = [(0.0, dur)]
        else:
            mv = sc.mean_volume(m["path"])
            noise = sc.clamp((mv if mv is not None else -30) - 12, -50, -26)
            segs = sc.speech_segments(m["path"], dur, noise, min_sil) or [(0.0, dur)]
        for s, e in segs:
            d = q(e - s, fps)
            if d < 3 / fps:
                continue
            pieces.append({"vsrc": m["path"], "vin": round(s, 3), "asrc": m["path"],
                           "ain": round(s, 3), "dur": d, "start": round(t, 4)})
            t += d
    return pieces, round(t, 3), round(raw_total, 2)


def shot_targets(fp):
    lens = [sc.clamp(x, 0.35, 6.0) for x in fp["pacing"]["shot_lengths_s"]] or [2.0]
    first = fp["hook"]["first_cut_s"] or lens[0]
    return [sc.clamp(first, 0.35, 6.0)] + (lens[1:] or lens)


def plan_cuts(total, targets, boundaries, beats=None, snap=False):
    cuts, cursor, k = [], 0.0, 0
    while True:
        L = targets[k % len(targets)]
        k += 1
        want = cursor + L
        if want >= total - 0.3:
            break
        if snap and beats:
            near = [b for b in beats if cursor + 0.3 < b < total - 0.3 and abs(b - want) <= 0.3]
            if near:
                want = min(near, key=lambda b: abs(b - want))
        cand = [b for b in boundaries if cursor + 0.6 * L <= b <= cursor + 1.4 * L]
        cut = min(cand, key=lambda b: abs(b - want)) if (cand and not snap) else want
        if cut - cursor < 0.3:
            cut = cursor + L
        cuts.append(round(cut, 3))
        cursor = cut
    return cuts


def split_at(pieces, cuts, fps):
    """Split pieces so every cut falls on a piece boundary; tag shot numbers."""
    out = []
    cut_set = sorted(cuts)
    for p in pieces:
        segs = [p]
        for c in cut_set:
            last = segs[-1]
            a, b = last["start"], last["start"] + last["dur"]
            if a + 1.5 / fps < c < b - 1.5 / fps:
                d1 = q(c - a, fps)
                first = dict(last, dur=d1)
                second = dict(last, start=round(a + d1, 4), dur=q(last["dur"] - d1, fps),
                              vin=round(last["vin"] + d1, 3), ain=round(last["ain"] + d1, 3))
                segs[-1] = first
                segs.append(second)
        out.extend(segs)
    for p in out:
        p["shot"] = 1 + sum(1 for c in cut_set if c <= p["start"] + 1e-3)
    return out


def zoom_plan(fp, n_shots, mode):
    e = fp["edit"]
    P = e.get("typical_punch_scale") or 1.15
    P = sc.clamp(P if P > 1 else 1 / P, 1.08, 1.3)
    punch = mode == "talk" and (e["punch_in_ratio"] >= 0.15 or fp["pacing"]["label"] != "slow")
    push = e["push_in_shot_ratio"] >= 0.25
    rate = sc.clamp(e.get("typical_push_per_s") or 0.04, 0.015, 0.08)
    plan = {}
    for s in range(1, n_shots + 1):
        if punch:
            z = 1.0 if s % 2 == 1 else P
            if s % 4 == 0:
                z = min(1.38, 1 + (P - 1) * 1.7)
        else:
            z = 1.0
        plan[s] = {"z": round(z, 3), "push": push, "rate": rate}
    return plan, {"punch": punch, "punch_scale": round(P, 3), "push": push, "push_rate": rate}


# ------------------------------------------------------------- captions

def words_from_srt(path):
    tm = re.compile(r"(\d+):(\d{2}):(\d{2})[.,](\d{3})")

    def secs(m):
        h, mi, s, ms = (int(m.group(i)) for i in (1, 2, 3, 4))
        return h * 3600 + mi * 60 + s + ms / 1000
    words = []
    text = open(path, encoding="utf-8-sig", errors="replace").read().replace("\r", "")
    for block in re.split(r"\n\s*\n", text):
        lines = [l for l in block.split("\n") if l.strip()]
        for i, line in enumerate(lines):
            if "-->" in line:
                a, b = line.split("-->", 1)
                ma, mb = tm.search(a), tm.search(b)
                if not (ma and mb):
                    break
                ws = " ".join(re.sub(r"<[^>]+>", "", l) for l in lines[i + 1:]).split()
                t0, t1 = secs(ma), secs(mb)
                total = sum(len(w) + 1 for w in ws) or 1
                cur = t0
                for w in ws:
                    d = (t1 - t0) * (len(w) + 1) / total
                    words.append({"w": w, "s": round(cur, 3), "e": round(cur + d, 3)})
                    cur += d
                break
    return words


def words_from_whisper(path, lang):
    try:
        from faster_whisper import WhisperModel  # optional
    except ImportError:
        return None
    cache = os.path.splitext(path)[0] + ".words.json"
    if os.path.isfile(cache):
        return sc.load_json(cache)
    try:
        model = WhisperModel(os.environ.get("MONTAGE_WHISPER_MODEL", "base"), device="cpu",
                             compute_type="int8")
        segs, _ = model.transcribe(path, language=lang, word_timestamps=True, vad_filter=True)
        words = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)}
                 for seg in segs for w in (seg.words or []) if w.word.strip()]
    except Exception as exc:  # model download blocked, out of memory...
        print(f"note     faster-whisper failed ({str(exc)[:120]}); no auto captions")
        return None
    sc.save_json(words, cache)
    return words


def map_to_output(words, src, pieces):
    out = []
    mine = [p for p in pieces if p.get("asrc") == src]
    for w in words:
        hit = next((p for p in mine if p["ain"] - 0.05 <= w["s"] < p["ain"] + p["dur"]), None)
        if hit is None:  # spoken inside a removed pause: attach to the next piece
            hit = next((p for p in mine if p["ain"] > w["s"]), None)
            if hit is None:
                continue
            s = hit["start"]
        else:
            s = hit["start"] + max(0.0, w["s"] - hit["ain"])
        e = s + max(0.12, min(w["e"] - w["s"], 1.2))
        out.append({"w": w["w"], "s": round(s, 3), "e": round(e, 3)})
    out.sort(key=lambda x: x["s"])
    for a, b in zip(out, out[1:]):
        a["e"] = round(min(a["e"], b["s"]), 3) if b["s"] > a["s"] else a["e"]
    return out


def words_from_script(path, pieces):
    text = open(path, encoding="utf-8-sig", errors="replace").read()
    ws = text.split()
    speech = [p for p in pieces if p.get("asrc")]
    total = sum(p["dur"] for p in speech) or 1
    if not ws:
        return []
    out, i = [], 0
    for p in speech:
        n = max(1, round(len(ws) * p["dur"] / total)) if p is not speech[-1] else len(ws) - i
        chunk = ws[i:i + n]
        i += len(chunk)
        for j, w in enumerate(chunk):
            s = p["start"] + p["dur"] * j / len(chunk)
            out.append({"w": w, "s": round(s, 3), "e": round(s + p["dur"] / len(chunk), 3)})
    return out


def make_cues(words, per_cue, max_s=2.2):
    cues, cur = [], []
    for w in words:
        if cur and (len(cur) >= per_cue or w["e"] - cur[0]["s"] > max_s):
            cues.append(cur)
            cur = []
        cur.append(w)
        if PUNCT.search(w["w"]):
            cues.append(cur)
            cur = []
    if cur:
        cues.append(cur)
    out = []
    for i, c in enumerate(cues):
        end = c[-1]["e"]
        if i + 1 < len(cues):
            end = min(max(end, c[0]["s"] + 0.3), cues[i + 1][0]["s"])
        out.append({"start": c[0]["s"], "end": round(end, 3),
                    "words": [{"w": w["w"], "s": w["s"], "e": w["e"]} for w in c]})
    return out


def caption_style(fp, mode):
    notes = (fp.get("look_notes") or {}).get("captions") or {}
    pace = fp["pacing"]["label"]
    wpc = notes.get("words_per_cue") or (round(fp["captions"]["avg_words_per_cue"])
                                         if fp.get("captions") else {"fast": 3, "medium": 4, "slow": 6}[pace])
    return {
        "font": os.environ.get("MONTAGE_FONT", "Arial"),
        "font_file": None,
        "bold": (notes.get("font_weight") or "bold") == "bold",
        "size": notes.get("size") or 0.046,
        "position_y": notes.get("position_y") or (0.66 if mode == "talk" else 0.5),
        "color": notes.get("color") or "#ffffff",
        "highlight_color": notes.get("highlight_color") or sc.accent_color(fp["look"].get("palette")),
        "outline": 0.0045,
        "box": bool(notes.get("box")),
        "box_color": "#000000",
        "animation": notes.get("animation") or "pop",
        "word_highlight": True,
        "case": notes.get("case") or "as-is",
        "words_per_cue": int(sc.clamp(int(wpc), 1, 8)),
    }


# ------------------------------------------------------------- grade

def grade_for(fp, sample_path):
    ref = fp["look"]
    if not ref or not sample_path:
        return None, None
    info = sc.probe(sample_path)
    every = 1 if info.get("is_image") else max(1, int((info.get("fps") or 30) / 2))
    own = sc.look_from_series(sc.frame_series(sample_path, 96, limit_s=40, every_n=every))
    if not own:
        return None, None
    g = {
        "brightness": round(sc.clamp((ref["brightness"] - own["brightness"]) * 0.7, -0.12, 0.12), 3),
        "contrast": round(sc.clamp(ref["contrast"] / own["contrast"], 0.85, 1.3), 3) if own["contrast"] > 0.05 else 1.0,
        "saturation": round(sc.clamp(ref["saturation"] / own["saturation"], 0.7, 1.5), 3) if own["saturation"] > 0.02 else 1.0,
        "warmth": round(sc.clamp((ref["warmth"] - own["warmth"]) * 0.8, -0.15, 0.15), 3),
    }
    neutral = (abs(g["brightness"]) < 0.01 and abs(g["contrast"] - 1) < 0.02
               and abs(g["saturation"] - 1) < 0.03 and abs(g["warmth"]) < 0.01)
    return (None if neutral else g), own


# ------------------------------------------------------------- review text (Arabic)

def review_md(r, fp, extra):
    o, st = r["output"], r["stats"]
    g = r.get("grade")
    cap = r["captions"]
    lines = [
        f"# وصفة المونتاج - {fp['name']}",
        "",
        "راجع الوصفة. إذا تمام قول «ابدأ» وبطلّع الفيديو. أي تعديل (قص أسرع، زووم أقل، لون الكابشن...) قولّي وبعدّلها.",
        "",
        "| البند | المرجع | فيديوك |",
        "|---|---|---|",
        f"| المقاس | {fp['format']['aspect']} | {o['width']}x{o['height']} @ {o['fps']}fps |",
        f"| المدة | {fp['format']['duration_s']} ث | {st['total_s']} ث (الخام {st['raw_s']} ث) |",
        f"| عدد اللقطات | {fp['pacing']['shots']} | {st['shots']} |",
        f"| متوسط اللقطة | {fp['pacing']['avg_shot_s']} ث ({fp['pacing']['label']}) | {st['avg_shot_s']} ث |",
        f"| أول قطع (الهوك) | {fp['hook']['first_cut_s']} ث | {st['first_cut_s']} ث |",
    ]
    if r["mode"] == "talk":
        lines.append(f"| السكوت اللي انشال | - | {st['silence_removed_s']} ث |")
    z = extra["zoom"]
    lines += [
        f"| زووم القطع (punch-in) | {fp['edit']['punch_in_ratio']} من القطعات | "
        + (f"تبديل 1.0 ↔ {z['punch_scale']} كل لقطة" if z["punch"] else "بدون") + " |",
        f"| زووم بطيء داخل اللقطة | {fp['edit']['push_in_shot_ratio']} من اللقطات | "
        + (f"نعم ({z['push_rate']}/ث)" if z["push"] else "لا") + " |",
        f"| فلاش أبيض | {fp['edit']['flash_ratio']} | {st['flashes']} مرة |",
        f"| لقطات B-roll | تغيير مشهد {fp['edit']['scene_change_ratio']} | {st['broll_shots']} لقطة |",
    ]
    if g:
        lines.append(f"| الألوان | سطوع {fp['look']['brightness']} تشبع {fp['look']['saturation']} دفء {fp['look']['warmth']} | "
                     f"سطوع {g['brightness']:+} تباين x{g['contrast']} تشبع x{g['saturation']} دفء {g['warmth']:+} |")
    else:
        lines.append("| الألوان | - | قريبة من المرجع، بدون تعديل |")
    a = fp.get("audio") or {}
    mus = r.get("music")
    lines += [
        f"| الموسيقى | {'إيقاع ' + str(a.get('bpm')) + ' BPM' if a.get('music_likely') else 'بدون/غير واضحة'} | "
        + (os.path.basename(mus['src']) + (' (تنخفض تحت صوتك)' if mus.get('duck') else '') if mus else "بدون") + " |",
        f"| القص على الإيقاع | {a.get('cuts_on_beat_ratio')} | {'نعم' if st.get('beat_snapped') else 'لا'} |",
        f"| مستوى الصوت | {a.get('lufs_i')} LUFS | {r['audio']['target_lufs']} LUFS |",
        "| الكابشن | - | " + (f"{len(cap['cues'])} سطر، {cap['style']['words_per_cue']} كلمات/سطر، "
                                f"لون التمييز {cap['style']['highlight_color']}" if cap["enabled"] else "بدون") + " |",
        "",
        "**ما انتقل من المرجع:** الإيقاع، طول اللقطات، نوع الزووم والقطع، الألوان، مستوى الصوت، شكل الكابشن.",
        "**ما ما انتقل:** ولا لقطة ولا صوت ولا كلام من الريل الأصلي. وجهك وصوتك زي ما هم.",
    ]
    if extra.get("notes"):
        lines += ["", "## ملاحظات"] + [f"- {n}" for n in extra["notes"]]
    lines += ["", "## اللقطات", "", "| # | من | إلى | المصدر | زووم |", "|---|---|---|---|---|"]
    shots = {}
    for p in r["pieces"]:
        shots.setdefault(p["shot"], []).append(p)
    for s, ps in shots.items():
        a0 = ps[0]["start"]
        b0 = ps[-1]["start"] + ps[-1]["dur"]
        src = os.path.basename(ps[0]["video"]["src"])
        zz = [ps[0]["video"]["zoom"][0], ps[-1]["video"]["zoom"][1]]
        lines.append(f"| {s} | {sc.fmt_time(a0)} | {sc.fmt_time(b0)} | {src}{' (B-roll)' if ps[0]['video']['kind'] == 'broll' else ''} | "
                     f"{zz[0]}{'→' + str(zz[1]) if zz[1] != zz[0] else ''} |")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--style", required=True, help="fingerprint.json or a style name in the library")
    ap.add_argument("--library", default=DEFAULT_LIBRARY)
    ap.add_argument("--main", nargs="+", required=True, help="owner's main clips, in order")
    ap.add_argument("--broll", nargs="*", default=[], help="owner's cutaway clips or photos")
    ap.add_argument("--music", help="music the owner may use (own, licensed or generated)")
    ap.add_argument("--music-start", type=float, default=0.0)
    ap.add_argument("--captions", default="auto", help="auto | none | FILE.srt | FILE.txt (script)")
    ap.add_argument("--lang", default="ar", help="speech language for auto captions (ar, en...)")
    ap.add_argument("--hook-text", help="big title on screen for the first ~2 s")
    ap.add_argument("--mode", default="auto", choices=["auto", "talk", "montage"])
    ap.add_argument("--duration", type=float, help="montage mode length (default: the reference's)")
    ap.add_argument("--size", help="WxH, e.g. 1080x1920 (default from the reference's aspect)")
    ap.add_argument("--fps", type=float)
    ap.add_argument("--out", required=True, help="path of recipe.json")
    args = ap.parse_args()

    sc.need("ffmpeg", "ffprobe")
    fp, fp_path = load_style(args.style, args.library)
    base = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(base, exist_ok=True)
    notes = []

    if args.size:
        W, H = (int(x) for x in args.size.lower().split("x"))
    else:
        W, H = EXPORT_SIZES.get(fp["format"]["aspect"], (fp["format"]["width"], fp["format"]["height"]))
    W, H = W // 2 * 2, H // 2 * 2
    fps = args.fps or (30 if not fp["format"]["fps"] or fp["format"]["fps"] > 31 else round(fp["format"]["fps"]))

    mains = []
    for pth in args.main:
        if not os.path.isfile(pth):
            sys.exit(f"error: file not found: {pth}")
        mains.append({"path": os.path.abspath(pth), "info": sc.probe(pth)})
    brolls = []
    for pth in args.broll:
        if not os.path.isfile(pth):
            sys.exit(f"error: file not found: {pth}")
        brolls.append({"path": os.path.abspath(pth), "info": sc.probe(pth)})

    mode = args.mode
    if mode == "auto":
        talky = [m for m in mains if m["info"]["has_audio"] and not m["info"]["is_image"]
                 and (sc.mean_volume(m["path"]) or -99) > -42]
        mode = "talk" if talky else "montage"

    music_beats = []
    if args.music:
        if not os.path.isfile(args.music):
            sys.exit(f"error: file not found: {args.music}")
        env, efps = sc.onset_envelope(args.music)
        _, beats, conf = sc.beat_track(env, efps)
        music_beats = [round(b - args.music_start, 3) for b in beats if b >= args.music_start] if conf >= 0.2 else []
    a = fp.get("audio") or {}
    snap = bool(music_beats) and ((a.get("cuts_on_beat_ratio") or 0) >= 0.5
                                  or (a.get("cuts_on_half_beat_grid_ratio") or 0) >= 0.6
                                  or mode == "montage")

    targets = shot_targets(fp)
    if mode == "talk":
        pieces, total, raw_total = talk_pieces(mains, fp, fps)
        bounds = [p["start"] for p in pieces[1:]]
        cuts = plan_cuts(total, targets, bounds, music_beats, snap and (a.get("cuts_on_beat_ratio") or 0) >= 0.5)
        pieces = split_at(pieces, cuts, fps)
    else:
        total = args.duration or fp["format"]["duration_s"]
        raw_total = sum(m["info"]["duration_s"] for m in mains + brolls)
        cuts = plan_cuts(total, targets, [], music_beats, snap)
        edges = [0.0] + cuts + [total]
        pool = mains + brolls
        cursor = {m["path"]: (m["info"]["duration_s"] * 0.1 if not m["info"]["is_image"] else 0.0) for m in pool}
        pieces = []
        for i, (s, e) in enumerate(zip(edges, edges[1:])):
            src = pool[i % len(pool)]
            d = q(e - s, fps)
            vin = cursor[src["path"]]
            if not src["info"]["is_image"]:
                if vin + d > src["info"]["duration_s"]:
                    vin = 0.0
                cursor[src["path"]] = vin + d + 0.3
            pieces.append({"vsrc": src["path"], "vin": round(vin, 3), "asrc": None, "ain": 0.0,
                           "dur": d, "start": round(s, 4), "shot": i + 1,
                           "kind": "broll" if src in brolls else "main"})
        if len(pool) < len(edges) - 1:
            notes.append(f"عندك {len(pool)} لقطة بس للوصفة {len(edges) - 1} لقطة: رح تتكرر لقطات. ضيف لقطات أكثر لنتيجة أحلى.")
    # re-time starts after quantising
    t = 0.0
    for p in pieces:
        p["start"] = round(t, 4)
        t += p["dur"]
    total = round(t, 3)
    n_shots = max(p["shot"] for p in pieces) if pieces else 0
    zplan, zinfo = zoom_plan(fp, n_shots, mode)

    # b-roll cutaways (talk mode): the voice keeps going under them
    broll_shots = set()
    if mode == "talk" and brolls and n_shots >= 3:
        r = fp["edit"]["scene_change_ratio"]
        want = max(1, round(r * len(cuts) / 2)) if r > 0.05 else max(1, n_shots // 5)
        cand = list(range(2, n_shots))  # keep hook (1) and last shot (CTA) on the speaker
        if cand:
            step = len(cand) / min(want, len(cand))
            broll_shots = {cand[int(i * step)] for i in range(min(want, len(cand)))}
    elif mode == "talk" and not brolls and fp["edit"]["scene_change_ratio"] >= 0.4:
        notes.append("المرجع فيه تغيير مشاهد كثير (B-roll). صوّر لقطات للمنتج/الإيدين وضيفها بـ --broll لتقرب أكثر من الستايل.")
    # punch-in levels alternate over the SPEAKER's shots only, so two speaker shots in a
    # row never share a zoom (b-roll in between resets nothing)
    talk_idx = 0
    for s in range(1, n_shots + 1):
        if s in broll_shots:
            continue
        talk_idx += 1
        if zinfo["punch"]:
            P = zinfo["punch_scale"]
            z = 1.0 if talk_idx % 2 == 1 else P
            if talk_idx % 4 == 0:
                z = round(min(1.38, 1 + (P - 1) * 1.7), 3)
            zplan[s]["z"] = z
    bcur = {b["path"]: 0.0 for b in brolls}
    bi = 0
    flash_ratio = fp["edit"]["flash_ratio"]
    flash_every = round(1 / flash_ratio) if flash_ratio >= 0.15 else 0
    out_pieces, flashes, prev_shot, prev_broll = [], 0, None, False
    for p in pieces:
        s = p["shot"]
        zp = zplan[s]
        is_b = s in broll_shots
        if is_b:
            if s != prev_shot:
                src = brolls[bi % len(brolls)]
                bi += 1
            b_info = src["info"]
            vin = bcur[src["path"]]
            if not b_info["is_image"] and vin + p["dur"] > b_info["duration_s"]:
                vin = 0.0
            bcur[src["path"]] = vin + p["dur"]
            video = {"src": src["path"], "in": round(vin, 3), "kind": "broll"}
            z0 = 1.0
            push = b_info["is_image"] or zp["push"]
        else:
            video = {"src": p["vsrc"], "in": p["vin"], "kind": p.get("kind", "main")}
            z0 = zp["z"] if mode == "talk" else 1.0
            push = zp["push"] or sc.is_image(p["vsrc"])
        # in-shot push: zoom keeps growing across all pieces of the same shot
        shot_start = next(q2["start"] for q2 in pieces if q2["shot"] == s)
        off = p["start"] - shot_start
        rate = zp["rate"] if push else 0.0
        video["zoom"] = [round(z0 + rate * off, 3), round(z0 + rate * (off + p["dur"]), 3)]
        new_shot = s != prev_shot
        flash = False
        if new_shot and s > 1 and flash_every:
            if brolls and mode == "talk":
                flash = is_b != prev_broll
            else:
                flash = s % flash_every == 0
        flashes += 1 if flash else 0
        out_pieces.append({"shot": s, "start": p["start"], "dur": p["dur"], "video": video,
                           "audio": {"src": p["asrc"], "in": p["ain"]} if p.get("asrc") else None,
                           "flash_in": flash})
        if new_shot:
            prev_broll = is_b
        prev_shot = s

    # grade
    sample = mains[0]["path"] if mains else None
    grade, own_look = grade_for(fp, sample)

    # captions
    cap_style = caption_style(fp, mode)
    words, cap_source = [], None
    spec = args.captions
    speech_srcs = [m["path"] for m in mains if mode == "talk"]
    if spec != "none" and mode == "talk":
        if spec.lower().endswith(".srt") and os.path.isfile(spec):
            words = map_to_output(words_from_srt(spec), speech_srcs[0], out_pieces_as_src(out_pieces))
            cap_source = os.path.basename(spec)
        elif spec.lower().endswith(".txt") and os.path.isfile(spec):
            words = words_from_script(spec, out_pieces_as_src(out_pieces))
            cap_source = os.path.basename(spec) + " (توقيت تقريبي)"
            notes.append("الكابشن من نص مكتوب: التوقيت تقريبي. للتوقيت الدقيق ثبّت faster-whisper أو أعطني ملف .srt.")
        elif spec == "auto":
            for src in speech_srcs:
                side = os.path.splitext(src)[0] + ".srt"
                if os.path.isfile(side):
                    ws = words_from_srt(side)
                    cap_source = "srt"
                else:
                    ws = words_from_whisper(src, args.lang)
                    cap_source = cap_source or ("whisper" if ws is not None else None)
                if ws:
                    words += map_to_output(ws, src, out_pieces_as_src(out_pieces))
            if not words:
                notes.append("ما في كابشن: ما لقيت ملف .srt جنب الفيديو وfaster-whisper مش مثبت. "
                             "أعطني النص (script.txt) أو ثبّت: pip install faster-whisper")
        else:
            sys.exit(f"error: --captions {spec}: give auto, none, an existing .srt or .txt")
    if cap_style["case"] == "upper":
        for w in words:
            w["w"] = w["w"].upper()
    cues = make_cues(words, cap_style["words_per_cue"]) if words else []

    music = None
    if args.music:
        music = {"src": os.path.abspath(args.music), "in": args.music_start,
                 "gain_db": -17.0 if mode == "talk" else 0.0, "duck": mode == "talk"}
    lufs = a.get("lufs_i")
    target = round(sc.clamp(lufs, -16.0, -9.0), 1) if lufs is not None else -14.0

    shots_len = {}
    for p in out_pieces:
        shots_len[p["shot"]] = shots_len.get(p["shot"], 0) + p["dur"]
    recipe = {
        "schema": sc.SCHEMA_RECIPE,
        "style": {"name": fp["name"], "fingerprint": rel(fp_path, base)},
        "mode": mode,
        "output": {"width": W, "height": H, "fps": fps, "file": "final.mp4"},
        "grade": grade,
        "pieces": [dict(p, video=dict(p["video"], src=rel(p["video"]["src"], base)),
                        audio=(dict(p["audio"], src=rel(p["audio"]["src"], base)) if p["audio"] else None))
                   for p in out_pieces],
        "music": dict(music, src=rel(music["src"], base)) if music else None,
        "captions": {"enabled": bool(cues), "source": cap_source, "style": cap_style, "cues": cues,
                     "hook_text": args.hook_text},
        "audio": {"target_lufs": target, "voice": mode == "talk"},
        "stats": {
            "total_s": total, "raw_s": raw_total, "shots": n_shots,
            "avg_shot_s": round(statistics.mean(shots_len.values()), 2) if shots_len else 0,
            "first_cut_s": round(shots_len.get(1, total), 2),
            "silence_removed_s": round(max(0.0, raw_total - total), 2) if mode == "talk" else 0,
            "broll_shots": len(broll_shots), "flashes": flashes, "beat_snapped": snap,
            "own_look": own_look,
        },
        "notes": notes,
    }
    if total > fp["format"]["duration_s"] * 1.6 and mode == "talk":
        notes.append(f"فيديوك {total} ث والمرجع {fp['format']['duration_s']} ث. الريلز الأقصر بتنحضر أكثر: فكّر تختصر الكلام.")
    sc.save_json(recipe, args.out)
    review = os.path.join(base, "recipe_review.md")
    with open(review, "w", encoding="utf-8") as fh:
        fh.write(review_md(recipe, fp, {"zoom": zinfo, "notes": notes}))
    st = recipe["stats"]
    print(f"mode     {mode}  {W}x{H}@{fps}  {total}s (raw {raw_total}s)")
    print(f"shots    {n_shots}, avg {st['avg_shot_s']}s (ref {fp['pacing']['avg_shot_s']}s), first cut {st['first_cut_s']}s")
    print(f"zoom     punch={'x' + str(zinfo['punch_scale']) if zinfo['punch'] else 'no'} push={'yes' if zinfo['push'] else 'no'}"
          f"  broll shots {len(broll_shots)}  flashes {flashes}  beat-snap {snap}")
    print(f"grade    {grade}")
    print(f"captions {len(cues)} cues ({cap_source})")
    print(f"wrote    {os.path.abspath(args.out)} and {review}")
    for n in notes:
        print("note     " + n)


def out_pieces_as_src(pieces):
    """Pieces in the shape map_to_output / words_from_script expect."""
    return [{"asrc": p["audio"]["src"] if p["audio"] else None, "ain": p["audio"]["in"] if p["audio"] else 0,
             "start": p["start"], "dur": p["dur"]} for p in pieces]


if __name__ == "__main__":
    main()
