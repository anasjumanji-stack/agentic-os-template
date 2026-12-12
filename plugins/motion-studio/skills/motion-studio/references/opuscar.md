# Lemo-Opuscar (lemomo-ai/lemo-opuscar; code MIT, docs CC BY-NC 4.0, your films are yours)

A library of 99 film styles, each with a `STYLE.md` and a demo film made entirely in code, plus the guides and tools
for an agent to direct, draw, score, voice and mix a short film. No video model involved.
Gallery: https://lemomo-ai.github.io/lemo-opuscar/ (all styles: `/opuscar98/#styles`, also as `styles.json`).
Styles marked ✦ also need an image generator the user provides.

## The 99 styles by family (folder names)

| Family | Styles |
|---|---|
| Edit & Documentary (8) | caption-news newsreel countdown city-symphony visual-investigation kino-montage telestrator news-package |
| Painting & Illustration (5) | crayon-book watercolor impasto urban-sketch colored-pencil |
| Sketch & Board (7) | one-line whiteboard chalkboard sketchnote stick-explainer ipad-sketch marker-paper |
| Traditional Crafts (7) | ink-wash shadow-puppet ukiyoe papercut-red paper-lantern stained-glass gilded-illumination |
| Print & Printmaking (8) | risograph halftone-dossier woodcut engraving silkscreen-poster printed-long-take pop-art vintage-collage |
| Graphic & Type (8) | swiss-motion spy-titles art-deco pictogram-motion bauhaus-shapes flat-space-explainer text-flash-cuts silhouette-rhythm |
| Line Diagrams (8) | blueprint iso-infographic teardown hardcore-info precise-mechanism instruction-manual pen-plotter assembly-line-diagram |
| Cartoons (6) | rubber-hose cel-anime-80s scifi-toon midcentury-toon comic-history manga-panels |
| Games (4) | pixel-rpg hd-2d microgame game-show |
| Film & Tape (5) | ascii-crt silent-film backrooms scratch-film double-exposure |
| Screens & Interfaces (6) | dark-keynote living-screencast hologram-hud desktop-flythrough spreadsheet one-bit-dither |
| Light & Lines (5) | circuit-board firefly-pointillism flow-field oscilloscope-math neon-tubes |
| 3D & Miniature (8) | brick-toy paper-popup tilt-shift lowpoly-island glass-product memphis-diorama isometric-picture-book crayon-world |
| Instruments & Evidence (8) | satellite-briefing briefing-board lidar-survey microscope archive-lighttable security-xray dark-documentary thermal-camera |
| Data & Maps (6) | dataviz white-model data-physical transit-map map-explainer pip-simulation |

Quick picks for a product or a store: `glass-product` and `dark-keynote` (premium launch), `teardown` and
`precise-mechanism` (how it works, what is inside), `text-flash-cuts` and `swiss-motion` (fast typographic ads),
`iso-infographic` (features at a glance), `pixel-rpg` or `microgame` (playful), `newsreel` or `caption-news`
(a story told as news), `ukiyoe`, `risograph`, `pop-art` (a look people stop for). Always show the user the gallery
link and let them choose; list styles in their language when they have not chosen.

## Get it
`sh scripts/setup.sh opuscar` → sparse clone (guides, `core/` tools, every STYLE.md) + core packages
(Node packages, headless browser, Python venv). Add `voice` (Kokoro TTS) or `music` tiers only when the film needs
them: `PATH=~/.local/motion-bin:$PATH LEMO_OPUSCAR_HOME=$OPUSCAR sh scripts/opuscar_setup.sh deps voice music`.
In Claude Code the bundled `lemo-opuscar` skill (or `claude plugin install lemo-opuscar@lemolab`) does the same.

## Use it
1. Read `$OPUSCAR/AGENTS.md` and follow it: Start → find the style (`styles/README.md`) → one round of questions →
   `TREATMENT.md` with three structures → production → delivery (`DIRECTOR.md` §11).
2. Skill-mode rules (from the upstream skill): the film's project folder is `<name>/` where the user started, run
   tools from `$OPUSCAR` with the project's absolute path (`cd "$OPUSCAR" && node core/render/still.mjs "<project>" 1.5 3`),
   never build inside `styles/`, fetch a style's demo source only after the treatment: `sh scripts/opuscar_setup.sh demo <slug>`.
3. The styles are tuned for Claude Opus-class models; keep every invariant in `STYLE.md`, including its sound palette.

## Sound for an Opuscar film
Opuscar's `DIRECTOR.md` asks for three layers (ambience, foley tied to actions, music) and its `core/audio/sfx.py`
places them. When a sound the style asks for is missing, make it with earshot (`references/earshot.md`) in the
style's material: `earshot make "a paper page turning, soft" -o page.wav` for a paper style, `earshot make
"8-bit coin pickup"` for `pixel-rpg`, a learned recording for anything realistic. Keep the style's rule over
earshot's defaults. For a finished render, `sfx_on_cuts.py --cues` can add the few effects the edit needs.

## What testing showed
- Its check wants ffmpeg 7+; Ubuntu ships 6.1 and GitHub release downloads were blocked. `setup.sh ffmpeg7` links the
  static ffmpeg 7.0.2 from the `imageio-ffmpeg` wheel into `~/.local/motion-bin`; with that first on PATH the check
  passes and `deps` reports `core ✓`.
- Dec 2026: the library at commit 439b98a holds 99 style folders (plus `_template`); the family table above is read
  from its `styles/README.md`.
