"""Product camera moves on top of blender_turntable.py's scene: push-in, crane, dolly arc, hero reveal, whip loop.

Run after blender_turntable.py has built the scene (it names the camera "Cam", the turning pivot "Turn" and the
focus empty "Focus"). Every move is keyframed every few frames from one easing curve, so the motion is exactly
what the numbers below say; the brand text behind the podium stays readable (camera arcs stay within +-35 deg).

Headless (two scripts, one Blender call; turntable builds, this one moves and renders):
  blender -b -P blender_turntable.py -P blender_camera_moves.py -- --text "Brand" --model product.glb \
      --res 1080x1920 --frames 120 --render false --move crane --preview true --out crane_prev.mp4

Through Blender MCP: run blender_turntable.py with ARGS {"render": False, ...}, then this file's text with
ARGS {"move": "push_in"} at the top; check with `look` (camera view), render when it looks right.

Moves (--move):
  turntable    product turns 360 deg, camera still (what blender_turntable.py already does)
  push_in      slow push toward the product, product turns 40 deg (reveal a detail)
  crane        camera rises from low to above eye level, looking at the product, product turns 60 deg
  dolly_arc    camera moves in while arcing -35 -> +35 deg around the product, product still
  hero_reveal  starts low and close looking up, pulls back to eye level, product turns 90 deg
  whip_loop    product turns 360 deg with a speed ramp: slow, a fast whip (motion blur), slow; loops
--render-move false builds the move without rendering. --still N renders one frame to PNG.
"""
import math
import os
import sys

ARGS = {}  # MCP mode: e.g. {"move": "crane", "render-move": False}

MOVES = ("turntable", "push_in", "crane", "dolly_arc", "hero_reveal", "whip_loop")


def ease(u):
    """smooth in and out (smootherstep)."""
    u = min(max(u, 0.0), 1.0)
    return u * u * u * (u * (u * 6 - 15) + 10)


def whip(u):
    """0..1 -> 0..1 turn: slow first 40 %, a whip through the middle 15 %, slow out; continuous, loops."""
    a, b = 0.40, 0.55
    if u <= a:
        return 0.25 * u / a
    if u <= b:
        return 0.25 + 0.5 * ease((u - a) / (b - a))
    return 0.75 + 0.25 * (u - b) / (1 - b)


def camera_path(move, frames, tall, step=4):
    """Keyframes for a move: list of (frame, (x, y, z), spin_degrees). Pure Python, no bpy.

    The camera looks at the focus point (a Track To constraint); spin is the product pivot's Z rotation.
    """
    d = 7.5 if tall else 6.2  # blender_turntable.py's camera distance
    keys = []
    fr = list(range(1, frames + 1, step))
    if fr[-1] != frames:
        fr.append(frames)
    for f in fr:
        u = (f - 1) / max(frames - 1, 1)
        e = ease(u)
        if move == "turntable":
            pos, spin = (0, -d, 1.6), 360 * (f - 1) / frames
        elif move == "push_in":
            r = d * (1 - 0.45 * e)
            pos, spin = (0, -r, 1.6 - 0.35 * e), 40 * e
        elif move == "crane":
            pos, spin = (0, -d * (1 - 0.1 * e), 0.45 + 3.0 * e), 60 * e
        elif move == "dolly_arc":
            ang = math.radians(-35 + 70 * e)
            r = d * (1 - 0.3 * e)
            pos, spin = (r * math.sin(ang), -r * math.cos(ang), 1.4 + 0.3 * e), 0
        elif move == "hero_reveal":
            r = d * (0.5 + 0.5 * e)
            pos, spin = (0, -r, 0.35 + 1.25 * e), 90 * e
        elif move == "whip_loop":
            pos, spin = (0, -d, 1.6), 360 * whip((f - 1) / frames)
        else:
            raise SystemExit(f"unknown move {move}: {', '.join(MOVES)}")
        keys.append((f, tuple(round(v, 4) for v in pos), round(spin, 3)))
    return keys


def parse():
    a = {"move": "push_in", "frames": 120, "res": "1920x1080", "out": "//move.mp4", "render-move": True,
         "still": 0, "step": 4}
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for i in range(0, len(argv) - 1, 2):
        k, v = argv[i].lstrip("-"), argv[i + 1]
        if k in a and isinstance(a[k], bool):
            a[k] = v.lower() not in ("false", "0", "no")
        elif k in a:
            a[k] = type(a[k])(v)
    a.update(ARGS)
    return a


def action_fcurves(obj):
    """Read keyframes on Blender 5+ and older Blender releases."""
    animation = obj.animation_data
    if not animation or not animation.action:
        return ()
    action = animation.action
    legacy_curves = getattr(action, "fcurves", None)
    if legacy_curves is not None:
        return legacy_curves
    from bpy_extras.anim_utils import action_get_channelbag_for_slot
    slot = animation.action_slot
    channelbag = action_get_channelbag_for_slot(action, slot) if slot else None
    return channelbag.fcurves if channelbag else ()


def apply(a):
    import bpy
    sc = bpy.context.scene
    cam, pivot, focus = (bpy.data.objects.get(n) for n in ("Cam", "Turn", "Focus"))
    if not (cam and pivot and focus):
        raise SystemExit("run blender_turntable.py first: Cam, Turn and Focus objects are missing")
    w, h = (int(v) for v in a["res"].lower().split("x"))
    frames = int(a["frames"])
    keys = camera_path(a["move"], frames, h > w, int(a["step"]))

    for ob in (cam, pivot):  # replace the turntable's keys
        ob.animation_data_clear()
    for c in [c for c in cam.constraints if c.type == "TRACK_TO"]:
        cam.constraints.remove(c)
    tr = cam.constraints.new("TRACK_TO")
    tr.target, tr.track_axis, tr.up_axis = focus, "TRACK_NEGATIVE_Z", "UP_Y"

    for f, pos, spin in keys:
        cam.location = pos
        cam.keyframe_insert("location", frame=f)
        pivot.rotation_euler = (0, 0, math.radians(spin))
        pivot.keyframe_insert("rotation_euler", frame=f)
    if a["move"] in ("turntable", "whip_loop"):  # close the loop: frame frames+1 == frame 1
        pivot.rotation_euler = (0, 0, math.radians(360))
        pivot.keyframe_insert("rotation_euler", frame=frames + 1)
    for ob in (cam, pivot):
        for fc in action_fcurves(ob):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"  # the easing is already in the keys
    sc.frame_start, sc.frame_end = 1, frames
    if a["move"] == "whip_loop":
        sc.render.use_motion_blur = True
        if hasattr(sc.render, "motion_blur_shutter"):
            sc.render.motion_blur_shutter = 0.6
    return sc


if __name__ == "__main__":
    a = parse()
    sc = apply(a)
    import bpy
    out = a["out"]
    if a["render-move"] and int(a["still"]) > 0:
        sc.frame_set(int(a["still"]))
        sc.render.image_settings.file_format = "PNG"
        sc.render.filepath = os.path.splitext(out)[0] + f"_f{int(a['still'])}.png"
        bpy.ops.render.render(write_still=True)
        print("RENDERED", bpy.path.abspath(sc.render.filepath))
    elif a["render-move"]:
        sc.render.filepath = out
        bpy.ops.render.render(animation=True)
        print("RENDERED", bpy.path.abspath(out))
    else:
        print("MOVE READY", a["move"])
