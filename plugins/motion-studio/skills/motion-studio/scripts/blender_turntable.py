"""Product turntable in Blender: podium, product, 3D brand text, studio lights, 360° camera orbit.

Headless (cloud or any machine with Blender):
  blender -b -P blender_turntable.py -- --text "Your Brand" --model product.glb \
      --color "#1F6FEB" --frames 120 --res 1080x1920 --engine CYCLES --samples 32 --out turntable.mp4

Through Blender MCP (Blender open on the user's computer): send this file's text to the
execute_blender_code tool with ARGS filled in at the top instead of command-line flags; it
builds the scene, and render only if asked (rendering inside the live session blocks Blender).

--model accepts .glb/.gltf/.obj/.fbx/.stl; without it a bevelled box stands in for the product.
--engine: CYCLES (best, CPU ok), BLENDER_EEVEE (needs a GPU / display), BLENDER_WORKBENCH (fast preview).
--preview true: Workbench, seconds per frame, to check framing. --still N: render only frame N to PNG.
Speed: on a 2-core cloud box Cycles 540x960 takes ~20 s/frame, so render finals on a GPU machine
(the user's PC through Blender MCP) and use the cloud for previews and stills.
"""
import math
import os
import sys

import bpy

ARGS = {}  # MCP mode: fill e.g. {"text": "Your Brand", "color": "#1F6FEB", "render": False}


def parse():
    a = {"text": "", "model": "", "color": "#1F6FEB", "bg": "#0E1116", "frames": 120, "fps": 30,
         "res": "1920x1080", "engine": "CYCLES", "samples": 32, "out": "//turntable.mp4", "render": True,
         "still": 0, "preview": False}
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for i in range(0, len(argv) - 1, 2):
        k, v = argv[i].lstrip("-"), argv[i + 1]
        if k in a and isinstance(a[k], bool):
            a[k] = v.lower() not in ("false", "0", "no")
        else:
            a[k] = type(a[k])(v) if k in a else v
    a.update(ARGS)
    return a


def hex_rgba(h, alpha=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, alpha)


def mat(name, color, metallic=0.0, rough=0.4, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if emission:
        key = "Emission Color" if "Emission Color" in b.inputs else "Emission"
        b.inputs[key].default_value = color
        b.inputs["Emission Strength"].default_value = emission
    return m


def area_light(name, loc, power, size, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.size, d.color = power, size, color
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    look_at(o, (0, 0, 0.6))
    return o


def look_at(obj, target):
    from mathutils import Vector
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def import_model(path):
    ext = os.path.splitext(path)[1].lower()
    before = set(bpy.data.objects)
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".obj":
        (bpy.ops.wm.obj_import if hasattr(bpy.ops.wm, "obj_import") else bpy.ops.import_scene.obj)(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".stl":
        (bpy.ops.wm.stl_import if hasattr(bpy.ops.wm, "stl_import") else bpy.ops.import_mesh.stl)(filepath=path)
    else:
        raise SystemExit(f"unsupported model type: {ext}")
    objs = [o for o in bpy.data.objects if o not in before]
    # group under an empty, fit to ~1.2 units tall, sit on the podium
    root = bpy.data.objects.new("Product", None)
    bpy.context.collection.objects.link(root)
    for o in objs:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    from mathutils import Vector
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    s = 1.2 / max((hi - lo).z, (hi - lo).x * 0.8, (hi - lo).y * 0.8, 1e-6)
    root.scale = (s, s, s)
    root.location = (-(lo.x + hi.x) / 2 * s, -(lo.y + hi.y) / 2 * s, 0.25 - lo.z * s)
    return root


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


def build(a):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    accent = hex_rgba(a["color"])

    # world: soft gradient-free studio colour
    w = bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = hex_rgba(a["bg"])
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6

    # floor + podium
    bpy.ops.mesh.primitive_plane_add(size=40)
    floor = bpy.context.object
    floor.data.materials.append(mat("Floor", hex_rgba(a["bg"]), rough=0.25))
    bpy.ops.mesh.primitive_cylinder_add(radius=1.1, depth=0.25, vertices=96, location=(0, 0, 0.125))
    pod = bpy.context.object
    pod.data.materials.append(mat("Podium", hex_rgba("#20242C"), metallic=0.2, rough=0.35))
    bpy.ops.mesh.primitive_torus_add(major_radius=1.1, minor_radius=0.012, location=(0, 0, 0.25))
    bpy.context.object.data.materials.append(mat("Rim", accent, emission=6.0))

    # product
    if a["model"]:
        prod = import_model(a["model"])
    else:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.85))
        prod = bpy.context.object
        prod.scale = (0.7, 0.45, 1.2)
        bev = prod.modifiers.new("Bevel", "BEVEL")
        bev.width, bev.segments = 0.06, 6
        prod.data.materials.append(mat("Product", accent, metallic=0.6, rough=0.22))
        bpy.ops.object.shade_smooth()

    # 3D brand text behind the podium
    if a["text"]:
        bpy.ops.object.text_add(location=(0, 2.2, 1.9))
        t = bpy.context.object
        t.data.body = a["text"]
        t.data.align_x, t.data.align_y = "CENTER", "CENTER"
        t.data.extrude, t.data.bevel_depth, t.data.size = 0.06, 0.01, 0.9
        t.rotation_euler = (math.radians(90), 0, 0)
        t.data.materials.append(mat("Text", hex_rgba("#FFFFFF"), rough=0.3, emission=0.4))
        bpy.context.view_layer.update()
        wpx, hpx = (int(v) for v in a["res"].lower().split("x"))
        max_w = 4.2 if wpx >= hpx else 2.6          # world units visible at the text's depth
        if t.dimensions.x > max_w:
            f = max_w / t.dimensions.x
            t.scale = (f, f, f)

    # three-point light
    area_light("Key", (3.5, -3.5, 4.5), 900, 3)
    area_light("Fill", (-4, -2, 2.5), 250, 4, (0.85, 0.9, 1))
    area_light("Rim", (0, 4, 4), 700, 2, tuple(accent[:3]))

    # turntable: the product (and a rim light accent) turns one full loop; camera and text stay put
    pivot = bpy.data.objects.new("Turn", None)
    sc.collection.objects.link(pivot)
    prod.parent = pivot
    cam_d = bpy.data.cameras.new("Cam")
    cam_d.lens = 50
    cam_d.dof.use_dof, cam_d.dof.aperture_fstop = True, 2.8
    cam = bpy.data.objects.new("Cam", cam_d)
    sc.collection.objects.link(cam)
    tall = a["res"].split("x")[1] > a["res"].split("x")[0] if "x" in a["res"] else False
    cam.location = (0, -7.5 if tall else -6.2, 1.6)
    look_at(cam, (0, 0, 0.9 if not a["text"] else 1.2))
    focus = bpy.data.objects.new("Focus", None)
    sc.collection.objects.link(focus)
    focus.location = (0, 0, 0.85)
    cam_d.dof.focus_object = focus
    sc.camera = cam

    n = int(a["frames"])
    sc.frame_start, sc.frame_end = 1, n
    sc.render.fps = int(a["fps"])
    pivot.rotation_euler = (0, 0, 0)
    pivot.keyframe_insert("rotation_euler", frame=1)
    pivot.rotation_euler = (0, 0, math.radians(360))
    pivot.keyframe_insert("rotation_euler", frame=n + 1)
    for fc in action_fcurves(pivot):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    return sc


def setup_render(sc, a):
    wpx, hpx = (int(v) for v in a["res"].lower().split("x"))
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = wpx, hpx, 100
    eng = "BLENDER_WORKBENCH" if a["preview"] else a["engine"].upper()
    if eng == "BLENDER_EEVEE" and "BLENDER_EEVEE_NEXT" in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}:
        eng = "BLENDER_EEVEE_NEXT"
    r.engine = eng
    if eng == "CYCLES":
        sc.cycles.device = "CPU"
        sc.cycles.samples = int(a["samples"])
        # some Linux distro builds ship without OpenImageDenoise: denoise only when it exists
        has_oidn = getattr(bpy.app.build_options, "openimagedenoise", False)
        sc.cycles.use_denoising = bool(has_oidn)
        if has_oidn:
            sc.cycles.denoiser = "OPENIMAGEDENOISE"
        else:
            sc.cycles.samples = max(int(a["samples"]), 48)
            sc.cycles.filter_width = 2.0
            sc.cycles.sample_clamp_indirect = 3.0  # fewer fireflies without a denoiser
    sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    sc.view_settings.look = "None"
    out = a["out"]
    if out.lower().endswith(".mp4"):
        r.image_settings.file_format = "FFMPEG"
        r.ffmpeg.format, r.ffmpeg.codec = "MPEG4", "H264"
        r.ffmpeg.constant_rate_factor = "HIGH"
    else:
        r.image_settings.file_format = "PNG"
    r.filepath = out


if __name__ == "__main__":
    a = parse()
    sc = build(a)
    setup_render(sc, a)
    if a["render"] and int(a["still"]) > 0:
        sc.frame_set(int(a["still"]))
        sc.render.image_settings.file_format = "PNG"
        sc.render.filepath = os.path.splitext(a["out"])[0] + f"_f{int(a['still'])}.png"
        bpy.ops.render.render(write_still=True)
        print("RENDERED", bpy.path.abspath(sc.render.filepath))
    elif a["render"]:
        bpy.ops.render.render(animation=True)
        print("RENDERED", bpy.path.abspath(a["out"]))
    else:
        print("SCENE READY")
