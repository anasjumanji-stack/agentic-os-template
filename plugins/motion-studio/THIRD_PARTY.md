# Third-party parts

| Part | Where | Source | Licence | Bundled? |
|---|---|---|---|---|
| pixelfx skill | `skills/pixelfx/SKILL.md` | github.com/patch-gg/pixelfx (commit 5294518) | MIT, (c) 2026 Patch; notices in `skills/pixelfx/NOTICE.md` | yes, unchanged |
| Lemo-Opuscar skill | `skills/lemo-opuscar/` | github.com/lemomo-ai/lemo-opuscar (commit 439b98a) | `SKILL.md` CC BY-NC 4.0, `scripts/setup.sh` MIT, (c) 2026 Lemomo (LemoLab); see `skills/lemo-opuscar/NOTICE.md` | yes, unchanged |
| Lemo-Opuscar setup script | `skills/motion-studio/scripts/opuscar_setup.sh` | same, `plugin/skills/lemo-opuscar/scripts/setup.sh` | MIT, (c) 2026 Lemomo (LemoLab) | yes, one comment line added |
| Video ShotCraft | cloned by `setup.sh shotcraft` | github.com/Vincentwei1021/video-shotcraft | Apache-2.0 (its SFX assets keep their own terms) | no, fetched on demand |
| pixelfx library | cloned by `setup.sh pixelfx` | github.com/patch-gg/pixelfx | MIT | no, fetched on demand |
| Lemo-Opuscar library | cloned by `setup.sh opuscar` | github.com/lemomo-ai/lemo-opuscar | code MIT, docs CC BY-NC 4.0, films CC BY 4.0 | no, fetched on demand |
| librosa | pip | github.com/librosa/librosa | ISC | no |
| Manim Community | pip | github.com/ManimCommunity/manim | MIT | no |
| React Three Fiber / Drei / Rapier | npm, in `assets/r3f-rapier` | github.com/pmndrs | MIT | no |
| Blender MCP (`mcp-for-blender`) | uvx | github.com/ahujasid/blender-mcp | MIT | no |
| earshot | pip from GitHub, or its own plugin | github.com/Leonxlnx/earshot | MIT, (c) 2026 Leon Lin; sounds it makes are the user's | no, fetched on demand; `sfx_on_cuts.py` copies its `launch` preset numbers (sound ids, offsets, levels) |
| Blender Skills | its own plugin, or cloned by `setup.sh blenderskills` | github.com/arjun988/blender-skills | MIT, (c) 2026 blender-skills contributors | no, fetched on demand |
| Blender | system install | blender.org | GPL | no |

Credit lines asked for by Lemo-Opuscar: "Lemo-Opuscar by Lemomo (LemoLab)", https://github.com/lemomo-ai/lemo-opuscar,
CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/) for the docs.
