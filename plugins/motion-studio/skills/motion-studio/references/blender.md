# Blender + Blender MCP (ahujasid/blender-mcp, now published as `mcp-for-blender`, MIT)

Blender MCP lets Claude drive a running Blender on the user's computer. Its tools: `execute_blender_code` (Python in
the live Blender), `look` (viewport / camera / multi-angle sheet / animation strip, solid or rendered),
`get_scene_info`, `search_assets` + `import_asset` (Poly Haven HDRIs and textures, Sketchfab, Poly Pizza),
`generate_3d` (Tripo, Hunyuan3D, Hyper3D Rodin, Meshy; needs keys or their premium plan), `generate_image`,
`generate_video`, `get_addon_status`. Claude writes the Blender Python; the MCP runs it and shows the result.

## On the user's computer (finals, GPU speed)
See `install-local.md`. In short: install Blender 3.0+, then `uvx mcp-for-blender setup` (installs uv if needed,
adds a `blender` entry to Claude Desktop / Claude Code configs, installs and enables the addon). Restart Claude,
open Blender (N panel → MCP for Blender → Start MCP Server if it is not running).
With MCP connected: send the text of `scripts/blender_turntable.py` to `execute_blender_code` with `ARGS` filled at the
top (`{"text": "...", "color": "#...", "model": "C:/path/product.glb", "render": false}`), check it with `look`
(camera view, rendered), adjust, then render from Blender (Render → Render Animation) or set `render: True` for short clips.

## Headless (cloud or any machine with the blender binary)
```sh
sh scripts/setup.sh blender
blender -b -P scripts/blender_turntable.py -- --text "Your Brand" --model product.glb --color "#1F6FEB" \
    --res 1080x1920 --frames 120 --preview true --out preview.mp4     # Workbench: fast framing check
blender -b -P scripts/blender_turntable.py -- ... --still 60 --samples 32 --out look.mp4  # one Cycles frame
blender -b -P scripts/blender_turntable.py -- ... --samples 48 --out final.mp4            # full Cycles
```
Scene: dark studio floor, podium with an emissive brand-colour rim, the product (or a bevelled stand-in box),
3D brand text sized to fit the frame, key/fill/rim area lights, fixed camera with depth of field; the product turns
360° once, linear, so the clip loops.

## What testing showed (Ubuntu Blender 4.0, 2 CPU cores)
- The distro build has no OpenImageDenoise: `Error: Build without OpenImageDenoiser`. The script now denoises only
  when `bpy.app.build_options.openimagedenoise` is true, otherwise raises samples to 48 and clamps indirect light.
- Orbiting the camera showed the brand text edge-on and from behind; the script turns the product instead.
- Long brand names overflowed a 9:16 frame; the text is scaled to fit (4.2 units wide on 16:9, 2.6 on 9:16).
- Speed: Workbench preview 24 frames 540x960 in ~14 s; Cycles one frame 540x960 ~20 s, so a full 4 s Cycles clip
  is several minutes in the cloud. EEVEE needs a GPU/display (EGL errors headless).
