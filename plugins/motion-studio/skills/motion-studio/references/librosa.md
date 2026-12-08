# librosa: cut on the beat (librosa/librosa, ISC)

`scripts/beat_cuts.py` wraps librosa + ffmpeg.

| Command | Does |
|---|---|
| `analyze song.mp3 --every 2 --fps 30 --out beats.json` | tempo, beat times, beat strength, and `segments` with `from_frame` / `duration_frames` for any editor |
| `cut song.mp3 --clips a.mp4 b.jpg ... --size 1080x1920 --out reel.mp4` | finished beat-synced MP4 with the music and a 0.5 s fade-out |

Options: `--every N` (1 = every beat, 2-4 calmer), `--strong` (only beats above median strength), `--mode kick|beat|onset`,
`--start S --duration D` (which part of the song), `--fit cover|contain`, `--fps`, `--crf`.

## What testing showed
- On a synthetic 128 BPM track (kicks on the beat, hats between), librosa's default full-spectrum tracker locked
  onto the hats, 0.25 s off the kick. `--mode kick` (percussive part, mel bands below 200 Hz) landed within
  ~20 ms of every kick (< 1 frame at 30 fps), so it is the default. Use `--mode beat` for music without a clear kick.
- Repeated video clips continue from where they stopped, so a clip used twice shows new footage.
- Still images get a slow push-in (zoompan) so they don't look frozen.
- `--fit contain` keeps a product photo whole over a blurred, darkened copy of itself; `cover` crops to fill.

## Using the beats elsewhere
- Remotion / HyperFrames: `<Sequence from={seg.from_frame} durationInFrames={seg.duration_frames}>`.
- Manim: `self.wait(seg.end - seg.start)` between animations.
- pixelfx hits on beats: pass `--at <beat time>` per hit to `scripts/pixelfx_overlay.py`.
