# earshot (Leonxlnx/earshot, MIT): sound effects made in code, placed on the cut

earshot gives an agent ears and a sound forge. It makes sounds from words (`earshot make`, a catalogue of 922
designs learned from public-domain recordings or written as code), renders film effects from a bank of 252 by id
(`earshot sfx`, `earshot kit`), builds missing sounds from recorded parts (`earshot build`) and, with the optional
`listen` extra, hears a file and says what is in it. Everything it makes is the user's to use. No audio file ships:
every sound is computed when asked for, on the CPU.

## Install (base only on a weak PC)
The base install makes sounds and needs no model (numpy, scipy, soundfile, soxr, numba; ~350 MB). The `listen`
extra adds torch and two models (~1.1 GB download, ~2.2 GB on disk, 20-40 s to load): skip it on a 4 GB RAM machine.

```sh
pip install "earshot[mcp] @ git+https://github.com/Leonxlnx/earshot"   # Windows: py -m pip install ...
earshot make "a soft success sound" -o success.wav                   # first call compiles once, then fast
```
The PyPI name `earshot` is another project: always install from GitHub. In Claude Code, after the pip install:
`/plugin marketplace add Leonxlnx/earshot` then `/plugin install earshot@earshot` (two skills, the MCP server, the
commands `/earshot:make` and `/earshot:make-set`). Linux/WSL: `sh scripts/setup.sh earshot` (its own venv).

## The three jobs it does here

| Job | Command |
|---|---|
| Effects on a finished video's cuts (whoosh, riser + hit on the reveal, land + bell on the logo) | `python3 scripts/sfx_on_cuts.py video.mp4 --out video_sfx.mp4` |
| One sound for a moment, an app or a Remotion/HyperFrames scene | `earshot make "a soft low thump when the card lands" -o thump.wav` |
| A whole family in one call (UI, game, arcade, film) | `earshot make --set film -o sounds --format wav` |
| A film's kit with measured sync points, for code-made films | `earshot kit init --preset launch -o kit.json && earshot kit render kit.json --out kit` |
| A sound the catalogue lacks | `earshot build "a car door, then keys, then the engine" -o car.wav --part "..." --part "..."` |

## sfx_on_cuts.py (this skill's placer)
Finds the cuts (from the picture with ffmpeg's scene score, from `beat_cuts.py analyze` JSON, or a list), plans a
few gestures, renders each take from earshot's bank, puts its sync point on the cut, sets its level over the music
in the second before it, dips the music 8 dB for 0.4 s before a hit and brings it back on the hit, masters to
-14 LUFS / -1 dBTP and muxes. Numbers are earshot's `launch` preset (medians of professional music-led films):

| role | sound | sync | offset to cut | over the music |
|---|---|---|---|---|
| whoosh.short | whoosh_fast/crisp | peak | +37 ms | +9 dB |
| riser (into the reveal) | riser/dark | peak | -23 ms | +8 dB |
| hit (the reveal) | cut_hit/punch | onset | 0 | +7.5 dB, music steps down before |
| land (the logo) | pro_pop_in/round | onset | +30 ms | +8 dB |
| bell (the logo) | mallet/glock G5 | onset | -20 ms | +7.5 dB |
| swell / whoosh.long / pop / tick / click | reverse_swell/dark, whoosh_big/thump, ui_pop/soft, pro_hover_tick/ping, fit/click/floss_lid | | | |

```sh
python3 scripts/sfx_on_cuts.py reel.mp4 --plan-only                         # see the plan first
python3 scripts/sfx_on_cuts.py reel.mp4 --cuts beats.json --logo 13.5 --out reel_sfx.mp4
python3 scripts/sfx_on_cuts.py reel.mp4 --cues cues.json --out reel_sfx.mp4  # full control: [{"t":2,"role":"pop"}]
earshot kit init --preset calm -o kit.json                                   # softer palette, no riser
python3 scripts/sfx_on_cuts.py reel.mp4 --kit kit.json --out reel_sfx.mp4
```
`--max-fx 5` (gestures), `--min-gap 0.8`, `--fx-gain` (taste, dB), `--step-down 0` (no dip), `--earshot none`.
The plan is saved as `<out>.sfx.json` (time, role, sound, sync point, level): read it back to the user in one line.

## Rules that make it sound professional (from earshot's skill)
- Most moments get no sound. A music-led film gets two to five effects; one gesture at a time.
- A riser or a swell about once a film, where the music would build anyway. No reverse whoosh into a hit.
- A store page: three to six UI sounds for what the user did on purpose (add to cart, paid, error), none for
  scrolling, hovering or loading.
- A real-footage scene: one ambience bed for the place, then the real sound of what the picture shows.
- Read earshot's first line: anything but `clean` is not usable (re-render with another `--seed`); `earshot makes
  no X` means the file is a stand-in, never pass it off as the thing.
- English requests (German is read too). Name the thing or the job first, then feelings: "a wooden drawer closing,
  softer".

## What testing showed (cloud workspace, Dec 2026)
- `sfx_on_cuts.py` was run on a 14 s 9:16 test reel with a music bed: picture cuts found at 2.8/5.6/8.4/11.2 s,
  whoosh peaks landed +37 ms after each cut, riser peak and hit onset on the reveal, music dip before the hit,
  master -14.4 LUFS / -0.9 dBTP, video stream copied. Also run with beats JSON, a cue list, a silent video and a
  broken earshot path (falls back and says so). Runtime ~2 s.
- Installing earshot itself was not allowed in that workspace, so the takes there were the script's fallback
  sounds; the earshot calls (`earshot sfx render ID -o f.wav [--seed N] [--pitch G5]`) follow its CLI source
  (`earshot/forge/sfx.py`). First real run happens on a desktop install: check one take with `earshot sfx check`.
- `setup.sh earshot` (venv + pip from GitHub) was not run there for the same reason.
