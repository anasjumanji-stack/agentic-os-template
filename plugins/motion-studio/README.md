# motion-studio

Claude as a 3D and motion studio, from 9 free GitHub projects. One router skill picks the tool for the job, installs it on
demand and runs tested scripts; the upstream pixelfx and Lemo-Opuscar skills come bundled.

| Tool | For | In this plugin |
|---|---|---|
| Video ShotCraft | product / store promo films in Remotion: 100+ shot cards, a finished template, SFX | fetched by `setup.sh`, fixes in `references/shotcraft.md` |
| librosa | cut clips and photos on the beat; beat JSON for any editor | `scripts/beat_cuts.py` (kick-locked, `--fit contain`) |
| earshot | sound effects made in code: whoosh, riser + hit, land + bell placed on a video's cuts over the music; any sound from words; UI/game/film sets | `scripts/sfx_on_cuts.py` (earshot's `launch` placement numbers) + `references/earshot.md` |
| pixelfx | 244 pixel-art effects, sprite sheets, effects on top of a video | bundled `pixelfx` skill + `scripts/pixelfx_overlay.py` |
| Manim | 3Blue1Brown-style explainers, Arabic right-to-left, 16:9 or 9:16, no LaTeX needed | `scripts/manim_explainer.py` + JSON brief |
| React Three Rapier | words and objects falling and colliding in 3D, recorded frame-exact | `assets/r3f-rapier` + `scripts/r3f_record.py` |
| Blender MCP | 3D scenes, product turntables; Claude drives Blender on your PC | `scripts/blender_turntable.py` + `scripts/blender_camera_moves.py` (push-in, crane, dolly arc, hero reveal, whip loop) |
| Blender Skills | 94 Blender skills with a director (lighting, materials, camera, physics, 40+ styles), run through Blender MCP | installed as its own plugin; map of the useful ones in `references/blender.md` |
| Lemo-Opuscar | short films in 99 named styles (ukiyo-e, risograph, blueprint, glass product, 16-bit RPG...) | bundled `lemo-opuscar` skill; ffmpeg 7 fix in `setup.sh` |

## Install
In a repo that lists this marketplace, `.claude/settings.json` enables it as `motion-studio@agentic-os-template`.
Elsewhere:
```sh
claude plugin marketplace add anasjumanji-stack/agentic-os-template
claude plugin install motion-studio@agentic-os-template
```
Then get the tools a job needs: `sh skills/motion-studio/scripts/setup.sh <tool...>` (Linux/WSL/cloud; tools:
shotcraft pixelfx opuscar librosa manim blender blenderskills earshot r3f ffmpeg7) or
`skills/motion-studio/install/install-windows.ps1` on Windows. Blender MCP is set up by its own installer
(`uvx mcp-for-blender setup`), which also installs the Blender addon; nothing here starts a server by itself.

## Tested
Every script was run in a 2-core Linux workspace before release: beat cuts (12 s 1080x1920 reel in ~12 s; kick mode
within ~20 ms of the kick where the default tracker drifted onto hi-hats), Manim explainer in both aspects with
Arabic, Rapier brand drop (150 frames in ~25 s), Blender turntable (Workbench preview; Cycles stills), pixel effects
on beat times, ShotCraft template still, Lemo-Opuscar setup with core packages, and `setup.sh` for all seven from
scratch. The Windows installer has not been run on Windows yet.

v1.1 (Dec 2026, from a reel listing Lemo-Opuscar, Blender Skills and earshot): `sfx_on_cuts.py` run on a 14 s 9:16
reel with music (whoosh peaks +37 ms after each picture cut, riser + hit on the reveal with the music stepping down,
-14.4 LUFS / -0.9 dBTP, ~2 s), with beats JSON, a cue list, a silent video and a missing earshot command. The
workspace refused to install earshot, so those runs used the script's fallback sounds; the earshot calls follow its
CLI source. The camera-move maths was checked for all six moves without Blender (no Blender in that workspace).
`setup.sh blenderskills` cloned the 94 skills; `setup.sh earshot` was not run there. First real runs: on the PC.

Licences: `LICENSE` (own code, MIT) and `THIRD_PARTY.md`.
