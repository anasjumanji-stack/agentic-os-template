# Lemo-Opuscar (lemomo-ai/lemo-opuscar; code MIT, docs CC BY-NC 4.0, your films are yours)

A library of ~100 film styles (the "OPUSCAR 98" set), each with a `STYLE.md` and a demo film made entirely in code,
plus the guides and tools for an agent to direct, draw, score, voice and mix a short film. No video model involved.
Gallery: https://lemomo-ai.github.io/lemo-opuscar/  Categories: Edit & Documentary, Painting & Illustration,
Sketch & Board, Traditional Crafts, Print & Printmaking, Graphic & Type, Line Diagrams, Cartoons, Games, and more.
Styles marked ✦ also need an image generator the user provides.

## Get it
`sh scripts/setup.sh opuscar` → sparse clone (guides, `core/` tools, every STYLE.md) + core packages
(Node packages, headless browser, Python venv). Add `voice` (Kokoro TTS) or `music` tiers only when the film needs
them: `PATH=~/.local/motion-bin:$PATH LEMO_OPUSCAR_HOME=$OPUSCAR sh scripts/opuscar_setup.sh deps voice music`.

## Use it
1. Read `$OPUSCAR/AGENTS.md` and follow it: Start → find the style (`styles/README.md`, list every style in the
   user's language when they haven't chosen) → one round of questions → `TREATMENT.md` with three structures →
   production → delivery (`DIRECTOR.md` §11).
2. Skill-mode rules (from the upstream skill): the film's project folder is `<name>/` where the user started, run
   tools from `$OPUSCAR` with the project's absolute path (`cd "$OPUSCAR" && node core/render/still.mjs "<project>" 1.5 3`),
   never build inside `styles/`, fetch a style's demo source only after the treatment: `sh scripts/opuscar_setup.sh demo <slug>`.
3. The styles are tuned for Claude Opus-class models; keep every invariant in `STYLE.md`.

## What testing showed
- Its check wants ffmpeg 7+; Ubuntu ships 6.1 and GitHub release downloads were blocked. `setup.sh ffmpeg7` links the
  static ffmpeg 7.0.2 from the `imageio-ffmpeg` wheel into `~/.local/motion-bin`; with that first on PATH the check
  passes and `deps` reports `core ✓`.
