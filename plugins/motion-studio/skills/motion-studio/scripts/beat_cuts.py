#!/usr/bin/env python3
"""Beat-synced cutting with librosa + ffmpeg.

analyze: find tempo, beats and cut points in a music file, write JSON
         (seconds and frames) that Remotion / HyperFrames / Manim can use.
cut:     cut a list of clips (videos or images) on those cut points and
         mux the music, giving a finished beat-synced MP4.

Examples
  python3 beat_cuts.py analyze song.mp3 --every 2 --fps 30 --out beats.json
  python3 beat_cuts.py cut song.mp3 --clips a.mp4 b.mp4 c.jpg --every 2 \
      --size 1080x1920 --fps 30 --duration 15 --out reel.mp4
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def analyze(path, every=1, start=0.0, duration=None, fps=30, strong=False, mode="kick"):
    import librosa

    y, sr = librosa.load(path, sr=22050, mono=True, offset=start, duration=duration)
    total = len(y) / sr
    if mode == "kick":
        # onsets from the low end only (kick drum / bass), so cuts land on the
        # downbeat you feel, not on hi-hats between beats
        y_perc = librosa.effects.percussive(y)
        onset_env = librosa.onset.onset_strength(y=y_perc, sr=sr, fmax=200, n_mels=32)
    else:
        onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    if mode == "onset":
        # every hit, not a steady grid: for fast, energetic edits
        beat_frames = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr, backtrack=False)
        tempo, _ = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr)
    else:
        tempo, beat_frames = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr)
    tempo = float(np.atleast_1d(tempo)[0])
    beats = librosa.frames_to_time(beat_frames, sr=sr)
    strength = onset_env[np.clip(beat_frames, 0, len(onset_env) - 1)] if len(beat_frames) else np.array([])

    if strong and len(beats) >= 4:
        # keep beats whose onset strength is above the median: the hits you feel
        keep = strength >= np.median(strength)
        cand = beats[keep]
    else:
        cand = beats
    cuts = [float(t) for t in cand[::max(1, every)]]
    # always start at 0 and end at the end of the analysed audio
    if not cuts or cuts[0] > 0.05:
        cuts = [0.0] + cuts
    cuts = [c for c in cuts if c < total - 0.15] + [total]

    to_f = lambda t: int(round(t * fps))
    segments = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        fa, fb = to_f(a), to_f(b)
        if fb > fa:
            segments.append({"start": round(a, 3), "end": round(b, 3),
                             "from_frame": fa, "duration_frames": fb - fa})
    return {
        "file": os.path.basename(path),
        "offset_seconds": start,
        "duration_seconds": round(total, 3),
        "tempo_bpm": round(tempo, 2),
        "mode": mode,
        "fps": fps,
        "beats_seconds": [round(float(b), 3) for b in beats],
        "beat_strength": [round(float(s), 3) for s in strength],
        "cut_every_n_beats": every,
        "segments": segments,
    }


def _ffmpeg():
    exe = shutil.which("ffmpeg")
    if not exe:
        sys.exit("ffmpeg not found: install it first")
    return exe


def _fit_filter(w, h, fit):
    """cover: fill the frame and crop. contain: whole picture over a blurred copy of itself."""
    if fit == "contain":
        return (f"split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=30:3,eq=brightness=-0.08[bg];"
                f"[b]scale={w}:{h}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
    return f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"


def cut(audio, clips, every, size, fps, start, duration, out, strong, crf, mode="kick", fit="cover"):
    info = analyze(audio, every, start, duration, fps, strong, mode)
    w, h = (int(v) for v in size.lower().split("x"))
    ff = _ffmpeg()
    tmp = tempfile.mkdtemp(prefix="beatcut_")
    parts = []
    clip_pos = {}  # where we are inside each video clip, so repeats show new footage
    for i, seg in enumerate(info["segments"]):
        src = clips[i % len(clips)]
        n = seg["duration_frames"]
        part = os.path.join(tmp, f"p{i:04d}.mp4")
        vf = f"{_fit_filter(w, h, fit)},setsar=1,fps={fps},format=yuv420p"
        ext = os.path.splitext(src)[1].lower()
        if ext in IMAGE_EXT:
            # slow push-in on stills so they feel alive
            z = f"zoompan=z='min(zoom+0.0015,1.15)':d={n}:s={w}x{h}:fps={fps}"
            cmd = [ff, "-y", "-loglevel", "error", "-loop", "1", "-i", src,
                   "-vf", f"{_fit_filter(w * 2, h * 2, fit)},{z},setsar=1,format=yuv420p",
                   "-frames:v", str(n), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), part]
        else:
            ss = clip_pos.get(src, 0.0)
            cmd = [ff, "-y", "-loglevel", "error", "-ss", f"{ss:.3f}", "-stream_loop", "-1", "-i", src,
                   "-vf", vf, "-frames:v", str(n), "-an",
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), part]
            clip_pos[src] = ss + n / fps
        subprocess.run(cmd, check=True)
        parts.append(part)

    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    total_frames = sum(s["duration_frames"] for s in info["segments"])
    total = total_frames / fps
    subprocess.run([ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-ss", f"{start:.3f}", "-t", f"{total:.3f}", "-i", audio,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-af", "afade=t=out:st=%.3f:d=0.5" % max(0, total - 0.5),
                    "-shortest", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    info["output"] = out
    info["frames"] = total_frames
    return info


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("analyze", "cut"):
        s = sub.add_parser(name)
        s.add_argument("audio")
        s.add_argument("--every", type=int, default=1, help="cut every N beats (2 or 4 for calmer edits)")
        s.add_argument("--strong", action="store_true", help="only cut on the stronger beats")
        s.add_argument("--start", type=float, default=0.0, help="start offset in the song, seconds")
        s.add_argument("--duration", type=float, default=None, help="seconds of music to use")
        s.add_argument("--fps", type=int, default=30)
        s.add_argument("--out", default=None)
        s.add_argument("--mode", choices=["kick", "beat", "onset"], default="kick",
                       help="kick: lock to kick/bass (default); beat: full-spectrum beat grid; onset: every hit")
    sub.choices["cut"].add_argument("--clips", nargs="+", required=True, help="videos and/or images, used in order and cycled")
    sub.choices["cut"].add_argument("--size", default="1080x1920", help="WxH, 1080x1920 for Reels/TikTok, 1920x1080 for YouTube")
    sub.choices["cut"].add_argument("--crf", type=int, default=20)
    sub.choices["cut"].add_argument("--fit", choices=["cover", "contain"], default="cover",
                                    help="cover: fill and crop; contain: keep the whole picture over a blurred background (product photos)")
    a = p.parse_args()

    if a.cmd == "analyze":
        info = analyze(a.audio, a.every, a.start, a.duration, a.fps, a.strong, a.mode)
        text = json.dumps(info, indent=2)
        if a.out:
            open(a.out, "w").write(text)
        print(f"tempo {info['tempo_bpm']} BPM, {len(info['beats_seconds'])} beats, {len(info['segments'])} segments"
              + (f" -> {a.out}" if a.out else ""))
        if not a.out:
            print(text)
    else:
        out = a.out or "beat_cut.mp4"
        info = cut(a.audio, a.clips, a.every, a.size, a.fps, a.start, a.duration, out, a.strong, a.crf, a.mode, a.fit)
        print(f"tempo {info['tempo_bpm']} BPM, {len(info['segments'])} cuts, {info['frames']} frames -> {out}")


if __name__ == "__main__":
    main()
