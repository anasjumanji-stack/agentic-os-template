#!/usr/bin/env python3
"""Render a montage-studio recipe.json to an MP4 with ffmpeg.

Usage:
    python render.py project/recipe.json [--draft] [--out final.mp4] [--keep-work]

--draft renders at half size with fast settings (check timing and look on a weak PC).
Each piece is encoded on its own (low memory), joined, then the sound (voice,
ducked music, loudness) and the captions are added in one last pass.
Standard library + ffmpeg (with libass for captions) only.
"""
import argparse
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio_common as sc  # noqa: E402


def even(x):
    return max(2, int(round(x / 2)) * 2)


def ass_color(hex_rgb, alpha="00"):
    h = hex_rgb.lstrip("#")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H{alpha}{b}{g}{r}".upper()


def ass_time(t):
    t = max(0.0, t)
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def ass_escape(text):
    return text.replace("\\", "\\\\").replace("{", "(").replace("}", ")").replace("\n", " ")


def write_ass(path, cap, W, H, total):
    st = cap["style"]
    size = even(st["size"] * H)
    outline = max(1, round(st["outline"] * H))
    border_style = 3 if st.get("box") else 1
    back = ass_color(st.get("box_color", "#000000"), "40") if st.get("box") else "&H64000000"
    margin = round(W * 0.08)
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}",
        "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
        "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Cap,{st['font']},{size},{ass_color(st['color'])},&H000000FF,&H00000000,{back},"
        f"{-1 if st['bold'] else 0},0,0,0,100,100,0,0,{border_style},{outline},0,5,{margin},{margin},0,1",
        f"Style: Hook,{st['font']},{even(size * 1.35)},{ass_color('#ffffff')},&H000000FF,&H00000000,"
        f"&H64000000,-1,0,0,0,100,100,0,0,1,{outline + 1},0,8,{margin},{margin},{round(H * 0.12)},1",
        "", "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    x, y = W // 2, round(st["position_y"] * H)
    hi = ass_color(st["highlight_color"])
    base = ass_color(st["color"])
    for cue in cap["cues"]:
        words = cue["words"]
        texts = [ass_escape(w["w"]) for w in words]
        spans = []
        if st.get("word_highlight") and len(words) > 1:
            for j, w in enumerate(words):
                s = cue["start"] if j == 0 else w["s"]
                e = words[j + 1]["s"] if j + 1 < len(words) else cue["end"]
                if e - s >= 0.02:
                    spans.append((s, e, j))
        if not spans:
            spans = [(cue["start"], cue["end"], None)]
        for k, (s, e, j) in enumerate(spans):
            body = " ".join(f"{{\\1c{hi}}}{t}{{\\1c{base}}}" if i == j else t for i, t in enumerate(texts))
            anim = ""
            if k == 0 and st.get("animation") == "pop":
                anim = "\\fscx72\\fscy72\\t(0,90,\\fscx108\\fscy108)\\t(90,150,\\fscx100\\fscy100)"
            lines.append(f"Dialogue: 0,{ass_time(s)},{ass_time(e)},Cap,,0,0,0,,{{\\an5\\pos({x},{y}){anim}}}{body}")
    if cap.get("hook_text"):
        lines.append(f"Dialogue: 1,{ass_time(0)},{ass_time(min(2.4, total))},Hook,,0,0,0,,"
                     f"{{\\fad(80,200)}}{ass_escape(cap['hook_text'])}")
    with open(path, "w", encoding="utf-8-sig") as fh:
        fh.write("\n".join(lines) + "\n")


def piece_cmd(p, src, W, H, fps, grade, enc, dest):
    d = p["dur"]
    n = max(1, round(d * fps))
    z0, z1 = p["video"]["zoom"]
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    if sc.is_image(src):
        cmd += ["-loop", "1", "-framerate", str(fps), "-t", f"{d + 0.5:.3f}", "-i", src]
    else:
        cmd += ["-ss", f"{p['video']['in']:.3f}", "-i", src]
    vf = [f"fps={fps}"]
    if abs(z1 - z0) < 0.004:
        vf.append(f"scale={even(W * z0)}:{even(H * z0)}:force_original_aspect_ratio=increase,crop={W}:{H}")
    else:
        zt = f"({z0}+({z1 - z0:.4f})*t/{d:.3f})"
        vf.append(f"scale=w='trunc({W}*{zt}/2)*2':h='trunc({H}*{zt}/2)*2':eval=frame:"
                  f"force_original_aspect_ratio=increase,crop={W}:{H}")
    if grade:
        vf.append(f"eq=brightness={grade['brightness']}:contrast={grade['contrast']}:saturation={grade['saturation']}")
        w = grade.get("warmth") or 0
        if abs(w) >= 0.01:
            vf.append(f"colorbalance=rm={w:.3f}:bm={-w:.3f}:rh={w / 2:.3f}:bh={-w / 2:.3f}")
    if p.get("flash_in"):
        vf.append(f"fade=t=in:st=0:d={min(0.12, d / 3):.3f}:color=white")
    vf.append("tpad=stop_mode=clone:stop_duration=3,setsar=1,format=yuv420p")
    cmd += ["-an", "-vf", ",".join(vf), "-frames:v", str(n), "-r", str(fps),
            "-c:v", "libx264", "-preset", enc["preset"], "-crf", str(enc["crf"]),
            "-pix_fmt", "yuv420p", "-g", str(int(fps * 2)), "-video_track_timescale", "90000", dest]
    return cmd, n


def audio_graph(recipe, resolve, total, work):
    pieces = recipe["pieces"]
    srcs = []
    for p in pieces:
        if p.get("audio") and resolve(p["audio"]["src"]) not in srcs:
            srcs.append(resolve(p["audio"]["src"]))
    music = recipe.get("music")
    if not srcs and not music:
        return None
    inputs, fc = [], []
    for s in srcs:
        inputs += ["-i", s]
    uses = {s: [] for s in srcs}
    for k, p in enumerate(pieces):
        if p.get("audio"):
            uses[resolve(p["audio"]["src"])].append(k)
    fmt = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"
    labels = {}
    for i, s in enumerate(srcs):
        ks = uses[s]
        outs = "".join(f"[s{i}_{j}]" for j in range(len(ks)))
        fc.append(f"[{i}:a]{fmt},asplit={len(ks)}{outs}" if len(ks) > 1 else f"[{i}:a]{fmt}{outs}")
        for j, k in enumerate(ks):
            labels[k] = f"s{i}_{j}"
    voice = bool(srcs)  # any piece that carries the owner's own sound
    if voice:
        parts = []
        for k, p in enumerate(pieces):
            d = p["dur"]
            if k in labels:
                fc.append(f"[{labels[k]}]atrim=start={p['audio']['in']:.4f}:duration={d:.4f},asetpts=PTS-STARTPTS,"
                          f"apad=whole_dur={d:.4f},afade=t=in:d=0.01,afade=t=out:st={max(0, d - 0.012):.4f}:d=0.012[p{k}]")
            else:
                fc.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={d:.4f},"
                          f"aformat=sample_fmts=fltp:channel_layouts=stereo[p{k}]")
            parts.append(f"[p{k}]")
        fc.append(f"{''.join(parts)}concat=n={len(parts)}:v=0:a=1[voice]")
        if recipe["audio"].get("voice"):
            fc.append("[voice]highpass=f=70,acompressor=threshold=0.125:ratio=3:attack=10:release=150:makeup=1.5[vp]")
        else:
            fc.append("[voice]anull[vp]")
    if music:
        mi = len(srcs)
        inputs += ["-stream_loop", "-1", "-i", resolve(music["src"])]
        fc.append(f"[{mi}:a]atrim=start={music.get('in', 0):.3f}:duration={total:.3f},asetpts=PTS-STARTPTS,{fmt},"
                  f"volume={music.get('gain_db', 0)}dB,afade=t=in:d=0.3,afade=t=out:st={max(0, total - 0.9):.3f}:d=0.9[mus]")
        if voice and music.get("duck"):
            fc.append("[vp]asplit=2[vm][vk]")
            fc.append("[mus][vk]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=350[duck]")
            fc.append("[vm][duck]amix=inputs=2:duration=first:normalize=0[mix]")
        elif voice:
            fc.append("[vp][mus]amix=inputs=2:duration=first:normalize=0[mix]")
        else:
            fc.append("[mus]anull[mix]")
    else:
        fc.append("[vp]anull[mix]")
    fc.append(f"[mix]loudnorm=I={recipe['audio']['target_lufs']}:TP=-1.0:LRA=11,aresample=48000,"
              f"atrim=duration={total:.4f}[aout]")
    graph = ";".join(fc)
    with open(os.path.join(work, "audio_graph.txt"), "w", encoding="utf-8") as fh:
        fh.write(graph.replace(";", ";\n"))  # for debugging only
    return inputs, graph


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("recipe")
    ap.add_argument("--draft", action="store_true", help="half size, fast encode")
    ap.add_argument("--out", help="output file (default: recipe's output.file next to recipe.json)")
    ap.add_argument("--keep-work", action="store_true", help="keep the _studio_work folder")
    args = ap.parse_args()
    sc.need("ffmpeg", "ffprobe")
    recipe = sc.load_json(args.recipe)
    if recipe.get("schema") != sc.SCHEMA_RECIPE:
        sys.exit("error: not a montage-studio recipe")
    base = os.path.dirname(os.path.abspath(args.recipe))

    def resolve(pth):
        return pth if os.path.isabs(pth) else os.path.normpath(os.path.join(base, pth))
    o = recipe["output"]
    W, H, fps = o["width"], o["height"], o["fps"]
    if args.draft:
        W, H = even(W / 2), even(H / 2)
    enc = {"preset": "ultrafast", "crf": 26} if args.draft else {"preset": "veryfast", "crf": 18}
    out = os.path.abspath(args.out or os.path.join(base, ("draft_" if args.draft else "") + o.get("file", "final.mp4")))
    work = os.path.join(base, "_studio_work")
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)

    pieces = recipe["pieces"]
    for pth in {resolve(p["video"]["src"]) for p in pieces}:
        if not os.path.isfile(pth):
            sys.exit(f"error: source not found: {pth}")
    listing, frames = [], 0
    for k, p in enumerate(pieces):
        name = f"piece_{k:04d}.mp4"
        cmd, n = piece_cmd(p, resolve(p["video"]["src"]), W, H, fps, recipe.get("grade"), enc,
                           os.path.join(work, name))
        code, _, err = sc.run(cmd)
        if code != 0:
            sys.exit(f"error: piece {k + 1} failed: {err.strip()[-400:]}")
        frames += n
        listing.append(f"file '{name}'")
        print(f"\rpieces   {k + 1}/{len(pieces)}", end="", flush=True)
    print()
    total = round(frames / fps, 4)
    with open(os.path.join(work, "list.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(listing) + "\n")
    code, _, err = sc.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                           "-i", "list.txt", "-c", "copy", "video.mp4"], cwd=work)
    if code != 0:
        sys.exit(f"error: joining pieces failed: {err.strip()[-400:]}")

    has_audio = False
    graph = audio_graph(recipe, resolve, total, work)
    if graph:
        inputs, fgraph = graph
        code, _, err = sc.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs,
                               "-filter_complex", fgraph, "-map", "[aout]",
                               "-c:a", "aac", "-b:a", "192k", os.path.join(work, "audio.m4a")])
        if code != 0:
            sys.exit(f"error: audio mix failed: {err.strip()[-600:]}")
        has_audio = True

    cap = recipe.get("captions") or {}
    burn = bool(cap.get("enabled") or cap.get("hook_text"))
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", "video.mp4"]
    if has_audio:
        cmd += ["-i", "audio.m4a", "-map", "0:v", "-map", "1:a", "-c:a", "copy"]
    if burn:
        write_ass(os.path.join(work, "captions.ass"), cap, W, H, total)
        vf = "ass=captions.ass"
        ff = cap["style"].get("font_file")
        if ff and os.path.isfile(resolve(ff)):
            os.makedirs(os.path.join(work, "fonts"), exist_ok=True)
            shutil.copy(resolve(ff), os.path.join(work, "fonts"))
            vf += ":fontsdir=fonts"
        cmd += ["-vf", vf, "-c:v", "libx264", "-preset", enc["preset"] if args.draft else "medium",
                "-crf", "26" if args.draft else "20", "-pix_fmt", "yuv420p"]
    else:
        cmd += ["-c:v", "copy"]
    cmd += ["-t", f"{total:.3f}", "-movflags", "+faststart", out]
    code, _, err = sc.run(cmd, cwd=work)
    if code != 0:
        sys.exit(f"error: final pass failed: {err.strip()[-600:]}")
    if not args.keep_work:
        shutil.rmtree(work, ignore_errors=True)
    info = sc.probe(out)
    print(f"wrote    {out}  {info['width']}x{info['height']} {info['fps']}fps {info['duration_s']}s "
          f"audio={'yes' if info['has_audio'] else 'no'} captions={'yes' if burn else 'no'}")


if __name__ == "__main__":
    main()
