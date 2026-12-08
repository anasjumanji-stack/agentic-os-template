#!/usr/bin/env python3
"""Put a pixelfx effect on top of a video: sprite sheet (transparent PNG + JSON) -> crisp
nearest-neighbour upscale -> overlaid at a time and place, as many times as you like.

  node tools/render.mjs pickups/coin-spin --sheet          # in the pixelfx clone
  python3 pixelfx_overlay.py reel.mp4 records/pickups/coin-spin/coin-spin.png \
      --at 1.2 --at 3.6 --x 0.5 --y 0.35 --scale 8 --out reel_fx.mp4

--at may repeat (e.g. every beat time from beat_cuts.py analyze); --x/--y are the effect's
centre as fractions of the frame; --loops repeats a looping effect at each hit.
"""
import argparse
import json
import os
import shutil
import subprocess
import tempfile

from PIL import Image


def frames_from_sheet(png, js):
    sheet = Image.open(png).convert("RGBA")
    meta = json.load(open(js))
    fr = meta["frames"]
    fr = fr if isinstance(fr, list) else list(fr.values())
    out = []
    for f in fr:
        r = f["frame"]
        out.append((sheet.crop((r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"])), f.get("duration", 33)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("sheet", help="sprite sheet PNG from render.mjs --sheet (its .json sits next to it)")
    ap.add_argument("--json", help="sheet JSON if not next to the PNG")
    ap.add_argument("--at", type=float, action="append", required=True, help="start time in seconds; repeatable")
    ap.add_argument("--x", type=float, default=0.5)
    ap.add_argument("--y", type=float, default=0.5)
    ap.add_argument("--scale", type=int, default=6, help="whole-number pixel scale keeps the pixels crisp")
    ap.add_argument("--loops", type=int, default=1)
    ap.add_argument("--out", default="fx.mp4")
    a = ap.parse_args()

    js = a.json or os.path.splitext(a.sheet)[0] + ".json"
    frames = frames_from_sheet(a.sheet, js) * max(1, a.loops)
    fps = round(1000 / max(1, frames[0][1]))
    tmp = tempfile.mkdtemp(prefix="pxfx_")
    for i, (im, _) in enumerate(frames):
        im.resize((im.width * a.scale, im.height * a.scale), Image.NEAREST).save(os.path.join(tmp, f"f{i:04d}.png"))
    fw, fh = frames[0][0].width * a.scale, frames[0][0].height * a.scale
    dur = len(frames) / fps

    ff = shutil.which("ffmpeg") or "ffmpeg"
    cmd = [ff, "-y", "-loglevel", "error", "-i", a.video]
    chain, last = [], "[0:v]"
    for k, t in enumerate(a.at):
        cmd += ["-itsoffset", f"{t:.3f}", "-framerate", str(fps), "-i", os.path.join(tmp, "f%04d.png")]
        tag = f"[v{k}]"
        chain.append(f"{last}[{k + 1}:v]overlay=x=W*{a.x}-{fw}/2:y=H*{a.y}-{fh}/2:"
                     f"enable='between(t,{t:.3f},{t + dur:.3f})':eof_action=pass{tag}")
        last = tag
    cmd += ["-filter_complex", ";".join(chain), "-map", last, "-map", "0:a?", "-c:a", "copy",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", a.out]
    subprocess.run(cmd, check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"wrote {a.out}: {len(a.at)} hit(s), {len(frames)} frames at {fps} fps, {fw}x{fh} px")


if __name__ == "__main__":
    main()
