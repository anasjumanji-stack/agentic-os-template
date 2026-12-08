# Install on the user's own computer (Windows first; macOS/Linux the same unless noted)

Needs: Node 18+, Python 3.10+, git, ffmpeg on PATH (Windows: `winget install Gyan.FFmpeg`).
The repo copy also has `install/install-windows.ps1`, which runs every step below and skips what is installed.

## Claude Code skills and plugins
```powershell
npx skills add Vincentwei1021/video-shotcraft                      # Video ShotCraft
claude plugin marketplace add patch-gg/pixelfx
claude plugin install pixelfx@pixelfx                              # pixelfx
claude plugin marketplace add lemomo-ai/lemo-opuscar
claude plugin install lemo-opuscar@lemolab                         # Lemo-Opuscar
claude plugin marketplace add arjun988/blender-skills
claude plugin install blender-skills@blender-skills                # Blender Skills (needs Blender MCP)
claude plugin marketplace add Leonxlnx/earshot
claude plugin install earshot@earshot                              # earshot (after the pip install below)
```
Inside a Claude Code session the same is `/plugin marketplace add ...` then `/plugin install ...`.
This skill itself: copy the `motion-studio` folder into `%USERPROFILE%\.claude\skills\` (`~/.claude/skills/`).

## Blender MCP (Claude Desktop and Claude Code)
```powershell
winget install --id BlenderFoundation.Blender -e
winget install --id=astral-sh.uv -e          # open a NEW terminal afterwards
uvx mcp-for-blender setup                    # picks your MCP clients, installs + enables the Blender addon
```
Then fully quit Claude (Windows: from the system tray) and reopen, open Blender; N panel → MCP for Blender →
Start MCP Server if it isn't running. Manual alternative: `claude mcp add blender uvx mcp-for-blender` and
`uvx mcp-for-blender install-addon`.
If Claude Desktop says `spawn uvx ENOENT`, use the full path from `where uvx` as the command, or
`"command": "cmd", "args": ["/c", "uvx", "mcp-for-blender"]`. If Smart App Control blocks the launcher:
`py -m pip install mcp-for-blender`, `py -m blender_mcp install-addon`, command `py -m blender_mcp`.

## Python and web tools
```powershell
py -m pip install librosa soundfile manim playwright imageio-ffmpeg
py -m playwright install chromium
py -m pip install "earshot[mcp] @ git+https://github.com/Leonxlnx/earshot"   # NOT `pip install earshot` (other project)
```
earshot: the base install makes sounds with no model. The `listen` extra (torch + ~2 GB of models) lets it hear
files; skip it on a 4 GB RAM PC. If `earshot` is not on PATH, `py -m earshot ...` works the same and
`sfx_on_cuts.py` finds it either way. MCP without the plugin: `claude mcp add earshot --scope user -e
EARSHOT_THREADS=2 -- py -m earshot mcp`.
Manim on Windows normally installs from prebuilt wheels; if `manimpango` fails to build, follow the Windows steps at docs.manim.community. Arabic text: install "Noto Sans Arabic" from Google
Fonts. LaTeX (MiKTeX) only if you want equations.
React Three Rapier needs nothing global: `npm install` inside the copied `assets/r3f-rapier` template.

## Check
```powershell
claude plugin list
claude mcp list            # blender: connected (with Blender open)
py -c "import librosa, manim; print('ok')"
py -m earshot doctor        # version, bank 252 sounds
```
