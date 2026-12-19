"""Builds the Quizmos 3D models and textures with Blender (runs headless with the `bpy` module or `blender -b -P`).

    python build_assets.py [--only name,name] [--preview]

Writes into quizmos/assets/:
  models/astronaut.glb alien.glb robot.glb jelly.glb      the four player figures (material "Accent" = player colour)
  models/station.glb rocket.glb dome.glb satellite.glb     props
  models/rocks.glb crate.glb moon_island.glb               rocks (6 variants), item crate, the moon board's island
  sky/nebula_blue.jpg sky/nebula_warm.jpg                  equirectangular space backgrounds (Cycles renders)
  sky/planet_*.jpg                                         seamless planet surface textures (1024 x 512)
With --preview it also renders a PNG of every model to tools/blender/previews/ (not shipped).
Everything here is generated, so it is free to use (CC0).
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.normpath(os.path.join(HERE, "..", "..", "assets"))
MODELS = os.path.join(ASSETS, "models")
SKY = os.path.join(ASSETS, "sky")
PREVIEWS = os.path.join(HERE, "previews")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
ONLY = None
for a in ARGS:
    if a.startswith("--only"):
        ONLY = set(ARGS[ARGS.index(a) + 1].split(",")) if a == "--only" else set(a.split("=", 1)[1].split(","))
PREVIEW = "--preview" in ARGS


# ---------------------------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------------------------

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, color, metal=0.0, rough=0.5, emit=None, strength=0.0, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1.0)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    if emit is not None:
        p.inputs["Emission Color"].default_value = (*emit, 1.0)
        p.inputs["Emission Strength"].default_value = strength
    if alpha < 1.0:
        p.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            m.blend_method = "BLEND"
    return m


def smooth(obj, on=True):
    for poly in obj.data.polygons:
        poly.use_smooth = on


def finish(obj, m, scale=None, rot=None, smooth_on=True, bevel=0.0, subsurf=0, name=None):
    if scale is not None:
        obj.scale = scale
    if rot is not None:
        obj.rotation_euler = [math.radians(r) for r in rot]
    if m is not None:
        obj.data.materials.append(m)
    if bevel > 0:
        b = obj.modifiers.new("Bevel", "BEVEL")
        b.width = bevel
        b.segments = 3
        b.limit_method = "ANGLE"
    if subsurf:
        s = obj.modifiers.new("Subsurf", "SUBSURF")
        s.levels = subsurf
        s.render_levels = subsurf
    smooth(obj, smooth_on)
    if name:
        obj.name = name
    return obj


def sphere(loc, scale, m, seg=32, rings=16, rot=None, **kw):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=loc)
    return finish(bpy.context.active_object, m, scale, rot, **kw)


def cube(loc, scale, m, rot=None, bevel=0.0, **kw):
    bpy.ops.mesh.primitive_cube_add(size=2, location=loc)
    return finish(bpy.context.active_object, m, scale, rot, smooth_on=bevel > 0, bevel=bevel, **kw)


def cyl(loc, r, depth, m, verts=32, rot=None, scale=None, **kw):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc)
    obj = bpy.context.active_object
    kw.setdefault("smooth_on", True)
    return finish(obj, m, scale, rot, **kw)


def cone(loc, r1, r2, depth, m, verts=32, rot=None, **kw):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc)
    return finish(bpy.context.active_object, m, None, rot, **kw)


def torus(loc, major, minor, m, rot=None, seg=48, mseg=16, **kw):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=seg, minor_segments=mseg, location=loc)
    return finish(bpy.context.active_object, m, None, rot, **kw)


def tube(points, radius, m, res=6):
    """A smooth tube along points (for tentacles, antennas, cables)."""
    curve = bpy.data.curves.new("tube", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    curve.resolution_u = res
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for bp, p in zip(spline.bezier_points, points):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    obj = bpy.data.objects.new("tube", curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(m)
    bpy.context.view_layer.objects.active = obj
    for o in bpy.context.selected_objects:
        o.select_set(False)
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.active_object
    smooth(obj)
    return obj


def export(name):
    os.makedirs(MODELS, exist_ok=True)
    path = os.path.join(MODELS, name + ".glb")
    for o in bpy.context.scene.objects:
        o.select_set(o.type in {"MESH", "EMPTY"})
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True)
    print(f"  wrote {os.path.relpath(path, ASSETS)} ({os.path.getsize(path) // 1024} KB)")
    if PREVIEW:
        preview(name)


def preview(name, size=420):
    """Studio render of the current scene for checking the model by eye."""
    os.makedirs(PREVIEWS, exist_ok=True)
    scene = bpy.context.scene
    objs = [o for o in scene.objects if o.type == "MESH"]
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    center = (lo + hi) / 2
    radius = max((hi - lo).length / 2, 0.3)
    cam_data = bpy.data.cameras.new("cam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("cam", cam_data)
    scene.collection.objects.link(cam)
    direction = Vector((0.55, -1.0, 0.45)).normalized()
    cam.location = center + direction * radius * 3.1
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    for loc, energy in (((4, -5, 6), 900), ((-5, -2, 3), 300), ((0, 6, 4), 500)):
        ld = bpy.data.lights.new("l", "POINT")
        ld.energy = energy * radius
        lo_ = bpy.data.objects.new("l", ld)
        lo_.location = center + Vector(loc) * radius
        scene.collection.objects.link(lo_)
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.025, 0.05, 1)
    scene.world = world
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.filepath = os.path.join(PREVIEWS, name + ".png")
    scene.view_settings.view_transform = "Standard"
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------------------------------------
# characters (about 1.5 m tall, feet at z=0, looking along -Y = forward in three.js after export)
# ---------------------------------------------------------------------------------------------

ACCENT = (1.0, 0.42, 0.08)


def astronaut():
    reset()
    suit = mat("Suit", (0.92, 0.93, 0.96), rough=0.55)
    accent = mat("Accent", ACCENT, rough=0.4)
    dark = mat("Dark", (0.08, 0.085, 0.1), rough=0.6)
    visor = mat("Visor", (1.0, 0.66, 0.16), metal=0.85, rough=0.12, emit=(1.0, 0.55, 0.1), strength=0.35)
    glow_g = mat("LightGreen", (0.2, 1, 0.3), emit=(0.2, 1, 0.3), strength=4)
    glow_r = mat("LightRed", (1, 0.2, 0.2), emit=(1, 0.2, 0.2), strength=4)
    for s in (-1, 1):
        cyl((0.13 * s, 0, 0.27), 0.1, 0.32, suit)  # leg
        sphere((0.13 * s, -0.04, 0.07), (0.13, 0.18, 0.09), dark)  # boot
        cyl((0.13 * s, 0, 0.42), 0.11, 0.05, accent)  # knee band
        tube([(0.27 * s, 0, 0.88), (0.36 * s, -0.02, 0.72), (0.38 * s, -0.06, 0.56)], 0.07, suit)  # arm
        sphere((0.38 * s, -0.07, 0.52), (0.085, 0.085, 0.085), accent)  # glove
    sphere((0, 0, 0.7), (0.3, 0.24, 0.34), suit, subsurf=1)  # torso
    cyl((0, 0, 0.5), 0.26, 0.07, accent, scale=(1, 0.82, 1))  # belt
    cube((0, -0.22, 0.74), (0.13, 0.03, 0.09), accent, bevel=0.015)  # chest panel
    sphere((-0.05, -0.255, 0.76), (0.022,) * 3, glow_g)
    sphere((0.05, -0.255, 0.76), (0.022,) * 3, glow_r)
    cube((0, 0.27, 0.74), (0.2, 0.12, 0.24), suit, bevel=0.04)  # backpack
    cube((0, 0.395, 0.74), (0.16, 0.012, 0.03), accent, bevel=0.005)
    sphere((0, 0, 1.16), (0.33, 0.33, 0.33), suit, seg=48, rings=24)  # helmet
    cyl((0, 0, 0.9), 0.2, 0.06, accent)  # collar
    sphere((0, -0.13, 1.17), (0.25, 0.22, 0.2), visor, seg=48, rings=24)  # visor
    tube([(0.17, 0.08, 1.42), (0.2, 0.1, 1.55), (0.22, 0.1, 1.62)], 0.012, dark)  # antenna
    sphere((0.22, 0.1, 1.64), (0.035,) * 3, mat("AccentGlow", ACCENT, emit=ACCENT, strength=6))
    export("astronaut")


def alien():
    reset()
    skin = mat("Skin", (0.3, 0.82, 0.26), rough=0.45)
    belly = mat("Belly", (0.62, 0.95, 0.48), rough=0.5)
    accent = mat("Accent", ACCENT, rough=0.4)
    white = mat("EyeWhite", (0.97, 0.97, 0.97), rough=0.2)
    black = mat("Pupil", (0.01, 0.01, 0.01), rough=0.1)
    glow = mat("AccentGlow", ACCENT, emit=ACCENT, strength=6)
    sphere((0, 0, 0.42), (0.34, 0.3, 0.38), skin, subsurf=1)  # body
    sphere((0, -0.12, 0.4), (0.24, 0.2, 0.26), belly)
    torus((0, 0, 0.6), 0.29, 0.035, accent, rot=(0, 0, 0))  # belt / collar
    for s in (-1, 1):
        sphere((0.15 * s, -0.07, 0.07), (0.14, 0.18, 0.08), skin)  # feet
        tube([(0.3 * s, 0, 0.55), (0.42 * s, -0.04, 0.45), (0.45 * s, -0.1, 0.33)], 0.055, skin)  # arms
        sphere((0.45 * s, -0.11, 0.31), (0.07,) * 3, skin)
    sphere((0, 0, 1.0), (0.42, 0.38, 0.34), skin, seg=48, rings=24, subsurf=1)  # head
    for x, z, r in ((-0.17, 1.03, 0.09), (0.0, 1.1, 0.11), (0.17, 1.03, 0.09)):
        sphere((x, -0.31, z), (r, r * 0.8, r), white)
        sphere((x, -0.38, z), (r * 0.45, r * 0.3, r * 0.45), black)
        sphere((x + r * 0.2, -0.405, z + r * 0.25), (r * 0.12,) * 3, white)
    tube([(-0.12, -0.33, 0.87), (0, -0.37, 0.84), (0.12, -0.33, 0.87)], 0.012, black)  # smile
    for s in (-1, 1):
        tube([(0.15 * s, 0, 1.28), (0.24 * s, 0.02, 1.45), (0.27 * s, -0.02, 1.58)], 0.018, skin)
        sphere((0.27 * s, -0.02, 1.62), (0.06,) * 3, glow)
    export("alien")


def robot():
    reset()
    metal = mat("Metal", (0.5, 0.53, 0.6), metal=0.75, rough=0.35)
    dark = mat("Dark", (0.05, 0.05, 0.06), metal=0.4, rough=0.5)
    accent = mat("Accent", ACCENT, metal=0.3, rough=0.35)
    glow = mat("AccentGlow", ACCENT, emit=ACCENT, strength=5)
    eye = mat("EyeGlow", (0.3, 0.95, 1.0), emit=(0.3, 0.95, 1.0), strength=8)
    cyl((0, 0, 0.18), 0.18, 0.16, dark, rot=(0, 90, 0), verts=40)  # wheel
    cyl((0, 0, 0.18), 0.1, 0.18, metal, rot=(0, 90, 0))  # hub
    cube((0, 0, 0.36), (0.12, 0.14, 0.08), metal, bevel=0.02)
    cube((0, 0, 0.66), (0.28, 0.25, 0.26), metal, bevel=0.06)  # body
    cube((0, 0, 0.66), (0.29, 0.26, 0.05), accent, bevel=0.02)
    cube((0, -0.255, 0.7), (0.17, 0.012, 0.11), glow, bevel=0.01)  # chest screen
    for s in (-1, 1):
        cube((0.33 * s, 0, 0.68), (0.05, 0.06, 0.18), metal, bevel=0.02)
        sphere((0.33 * s, 0, 0.46), (0.08,) * 3, accent)
        cube((0.33 * s, -0.04, 0.38), (0.025, 0.05, 0.05), dark, bevel=0.01)
    cyl((0, 0, 0.97), 0.07, 0.12, dark)  # neck
    cube((0, 0, 1.17), (0.25, 0.23, 0.18), metal, bevel=0.06)  # head
    cube((0, -0.225, 1.18), (0.19, 0.012, 0.09), dark, bevel=0.01)  # face screen
    for s in (-1, 1):
        sphere((0.08 * s, -0.24, 1.19), (0.045, 0.02, 0.045), eye)
        cyl((0.27 * s, 0, 1.18), 0.05, 0.05, accent, rot=(0, 90, 0))  # ears
    tube([(0, 0, 1.35), (0.02, 0, 1.48), (0.0, 0.03, 1.58)], 0.012, dark)
    sphere((0, 0.03, 1.6), (0.045,) * 3, mat("RedGlow", (1, 0.2, 0.15), emit=(1, 0.2, 0.15), strength=8))
    export("robot")


def jelly():
    reset()
    glass = mat("Glass", (0.75, 0.85, 1.0), rough=0.1, alpha=0.5)
    accent = mat("Accent", ACCENT, rough=0.3)
    core = mat("AccentGlow", ACCENT, emit=ACCENT, strength=5)
    black = mat("Pupil", (0.01, 0.01, 0.02), rough=0.1)
    white = mat("Spark", (1, 1, 1), emit=(1, 1, 1), strength=6)
    # dome: half-ish sphere
    dome = sphere((0, 0, 1.0), (0.42, 0.42, 0.36), glass, seg=48, rings=24)
    sphere((0, 0, 0.98), (0.2, 0.2, 0.18), core)
    torus((0, 0, 0.78), 0.4, 0.05, accent, seg=48)
    for s in (-1, 1):
        sphere((0.13 * s, -0.37, 1.03), (0.045, 0.03, 0.055), black)
        sphere((0.14 * s, -0.39, 1.05), (0.012,) * 3, white)
    for t in range(8):
        a = 2 * math.pi * t / 8
        r = 0.26
        pts = []
        for k in range(5):
            z = 0.76 - k * 0.13
            wob = 0.05 * math.sin(k * 1.4 + t)
            pts.append((math.cos(a) * (r - k * 0.015) + wob * math.sin(a), math.sin(a) * (r - k * 0.015) - wob * math.cos(a), z))
        tube(pts, 0.03 - 0.0, accent if t % 2 else core)
    export("jelly")


# ---------------------------------------------------------------------------------------------
# props
# ---------------------------------------------------------------------------------------------

def station():
    reset()
    hull = mat("Hull", (0.86, 0.88, 0.92), metal=0.6, rough=0.3)
    dark = mat("Dark", (0.06, 0.07, 0.09), metal=0.5, rough=0.4)
    window = mat("Window", (0.3, 0.95, 1.0), emit=(0.3, 0.95, 1.0), strength=6)
    panel = mat("Solar", (0.06, 0.12, 0.35), metal=0.7, rough=0.2)
    cyl((0, 0, 0), 0.35, 0.9, hull, verts=24)
    sphere((0, 0, 0.45), (0.35, 0.35, 0.2), hull)
    sphere((0, 0, -0.45), (0.35, 0.35, 0.2), hull)
    torus((0, 0, 0), 1.1, 0.12, hull, seg=64, mseg=16)
    for k in range(12):
        a = 2 * math.pi * k / 12
        cube((math.cos(a) * 1.1, math.sin(a) * 1.1, 0), (0.06, 0.06, 0.13), window, rot=(0, 0, math.degrees(a)), bevel=0.01)
    for k in range(4):
        a = 2 * math.pi * k / 4 + math.pi / 4
        cyl((math.cos(a) * 0.72, math.sin(a) * 0.72, 0), 0.04, 0.75, dark, rot=(0, 90, math.degrees(a)))
    for s in (-1, 1):
        cyl((0, 0, 0.75 * s), 0.03, 0.6, dark)
        cube((0, 0, 1.15 * s), (0.7, 0.02, 0.25), panel, bevel=0.01)
        cube((0, 0, 1.15 * s), (0.71, 0.025, 0.012), hull)
    for k in range(6):
        a = 2 * math.pi * k / 6
        cube((math.cos(a) * 0.35, math.sin(a) * 0.35, 0.1), (0.03, 0.03, 0.06), window, rot=(0, 0, math.degrees(a)))
    export("station")


def rocket():
    reset()
    white = mat("White", (0.93, 0.93, 0.95), rough=0.35, metal=0.1)
    red = mat("Red", (0.95, 0.18, 0.12), rough=0.4)
    window = mat("Window", (0.3, 0.8, 1.0), emit=(0.3, 0.8, 1.0), strength=3)
    dark = mat("Dark", (0.1, 0.1, 0.12), metal=0.6, rough=0.4)
    cyl((0, 0, 2.0), 0.55, 2.6, white, verts=40)
    cone((0, 0, 4.0), 0.55, 0.0, 1.4, red, verts=40)
    cyl((0, 0, 0.6), 0.45, 0.4, dark, verts=40)
    cone((0, 0, 0.25), 0.3, 0.45, 0.35, dark, verts=40)
    torus((0, 0, 3.3), 0.55, 0.04, red)
    torus((0, 0, 0.85), 0.55, 0.04, red)
    sphere((0, -0.52, 2.6), (0.2, 0.06, 0.2), window)
    torus((0, -0.53, 2.6), 0.2, 0.03, dark, rot=(90, 0, 0))
    for k in range(3):
        a = 2 * math.pi * k / 3
        obj = cube((math.cos(a) * 0.7, math.sin(a) * 0.7, 0.9), (0.35, 0.04, 0.6), red, rot=(0, 0, math.degrees(a)), bevel=0.02)
    export("rocket")


def dome():
    reset()
    glass = mat("Glass", (0.55, 0.85, 1.0), rough=0.05, alpha=0.35)
    hull = mat("Hull", (0.85, 0.86, 0.9), metal=0.5, rough=0.35)
    light = mat("Light", (1.0, 0.85, 0.5), emit=(1.0, 0.85, 0.5), strength=5)
    plant = mat("Plant", (0.15, 0.7, 0.25), rough=0.6)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(0, 0, 0))
    d = bpy.context.active_object
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in d.data.vertices:
        v.select = v.co.z < -0.01
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.delete(type="VERT")
    bpy.ops.object.mode_set(mode="OBJECT")
    finish(d, glass)
    torus((0, 0, 0), 1.0, 0.06, hull, seg=64)
    for k in range(8):
        a = math.pi * k / 8
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.018, major_segments=64, minor_segments=8, location=(0, 0, 0))
        rib = bpy.context.active_object
        rib.rotation_euler = (math.pi / 2, 0, a)
        finish(rib, hull)
    cyl((0, 0, 0.04), 0.98, 0.08, hull, verts=64)
    for k in range(5):
        a = 2 * math.pi * k / 5
        cone((math.cos(a) * 0.5, math.sin(a) * 0.5, 0.3), 0.12, 0.0, 0.45, plant, verts=12)
        sphere((math.cos(a) * 0.5, math.sin(a) * 0.5, 0.1), (0.1,) * 3, plant)
    sphere((0, 0, 0.55), (0.12,) * 3, light)
    cyl((0, 0, 0.3), 0.02, 0.5, hull)
    export("dome")


def satellite():
    reset()
    hull = mat("Hull", (0.88, 0.89, 0.92), metal=0.5, rough=0.3)
    dark = mat("Dark", (0.08, 0.08, 0.1), metal=0.5, rough=0.4)
    red = mat("RedGlow", (1, 0.2, 0.15), emit=(1, 0.2, 0.15), strength=8)
    cyl((0, 0, 0.6), 0.08, 1.2, dark, verts=16)
    cube((0, 0, 0.05), (0.35, 0.35, 0.05), dark, bevel=0.02)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(0, 0, 0))
    dish = bpy.context.active_object
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in dish.data.vertices:
        v.select = v.co.z > -0.45
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.delete(type="VERT")
    bpy.ops.object.mode_set(mode="OBJECT")
    finish(dish, hull, scale=(0.9, 0.9, 0.9), rot=(145, 0, 0))
    dish.location = (0, 0.25, 1.65)
    sol = dish.modifiers.new("Solid", "SOLIDIFY")
    sol.thickness = 0.03
    cyl((0, -0.05, 1.3), 0.012, 0.9, dark, rot=(-60, 0, 0))
    sphere((0, -0.3, 1.5), (0.05,) * 3, red)
    export("satellite")


def rocks():
    reset()
    rng = random.Random(4)
    cols = [(0.36, 0.31, 0.27), (0.3, 0.28, 0.27), (0.42, 0.36, 0.3)]
    for k in range(6):
        m = mat(f"Rock{k % 3}", cols[k % 3], rough=0.95)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=(k * 3.0, 0, 0))
        r = bpy.context.active_object
        off = Vector((rng.random() * 100, rng.random() * 100, rng.random() * 100))
        sx, sy, sz = 1 + rng.random() * 0.4, 0.8 + rng.random() * 0.4, 0.6 + rng.random() * 0.3
        for v in r.data.vertices:
            p = v.co.copy()
            n = noise.noise(p * 1.4 + off) * 0.28 + noise.noise(p * 3.5 + off) * 0.09
            # a few dents (craters)
            v.co = p * (1 + n)
            v.co.x *= sx
            v.co.y *= sy
            v.co.z *= sz
        r.data.materials.append(m)
        smooth(r)
        r.name = f"rock{k}"
    export("rocks")


def crate():
    reset()
    body = mat("Crate", (1.0, 0.55, 0.08), metal=0.3, rough=0.45)
    edge = mat("Edge", (0.15, 0.15, 0.18), metal=0.7, rough=0.35)
    glow = mat("Glow", (1, 0.8, 0.4), emit=(1, 0.75, 0.3), strength=1.6)
    cube((0, 0, 0), (0.42, 0.42, 0.42), body, bevel=0.04)
    for ax in range(3):
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                loc = [0, 0, 0]
                sc = [0.45, 0.45, 0.45]
                i1, i2 = [i for i in range(3) if i != ax]
                loc[i1] = 0.42 * s1
                loc[i2] = 0.42 * s2
                sc[i1] = sc[i2] = 0.05
                cube(tuple(loc), tuple(sc), edge, bevel=0.01)
    for ax in range(3):
        for s in (-1, 1):
            loc = [0, 0, 0]
            loc[ax] = 0.43 * s
            sc = [0.22, 0.22, 0.22]
            sc[ax] = 0.012
            cube(tuple(loc), tuple(sc), glow)
    export("crate")


def moon_island():
    """A floating disc of moon rock with craters; radius 1 (scaled to the board in the game)."""
    reset()
    rng = random.Random(11)
    craters = [(Vector((rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9), 0)), rng.uniform(0.04, 0.16)) for _ in range(38)]
    rings, segs = 70, 220
    verts, faces = [(0.0, 0.0, 0.0)], []
    for r in range(1, rings + 1):
        rad = r / rings
        for k in range(segs):
            a = 2 * math.pi * k / segs
            verts.append((math.cos(a) * rad, math.sin(a) * rad, 0.0))
    for k in range(segs):
        faces.append((0, 1 + k, 1 + (k + 1) % segs))
    for r in range(1, rings):
        b0 = 1 + (r - 1) * segs
        b1 = 1 + r * segs
        for k in range(segs):
            k2 = (k + 1) % segs
            faces.append((b0 + k, b1 + k, b1 + k2, b0 + k2))
    mesh = bpy.data.meshes.new("moon")
    mesh.from_pydata(verts, [], faces)
    top = bpy.data.objects.new("moon_top", mesh)
    bpy.context.collection.objects.link(top)
    for v in mesh.vertices:
        p = v.co
        r = math.hypot(p.x, p.y)
        h = noise.noise(Vector((p.x * 3, p.y * 3, 1.7))) * 0.012 + noise.noise(Vector((p.x * 11, p.y * 11, 4.2))) * 0.004
        for c, cr in craters:
            d = (Vector((p.x, p.y, 0)) - c).length / cr
            if d < 1.0:
                h -= 0.022 * cr * 10 * (1 - d * d) * 0.35
            elif d < 1.35:
                h += 0.01 * cr * 10 * (1 - (d - 1) / 0.35) * 0.35
        if r > 0.9:
            h -= (r - 0.9) ** 2 * 1.6
        v.co.z = h
    color = mesh.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    for i, v in enumerate(mesh.vertices):
        g = 0.42 + v.co.z * 6 + noise.noise(Vector((v.co.x * 20, v.co.y * 20, 0.3))) * 0.05
        g = max(0.18, min(0.6, g))
        color.data[i].color = (g * 0.96, g * 0.96, g, 1)
    mtop = mat("MoonTop", (1, 1, 1), rough=0.95)
    vc = mtop.node_tree.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Color"
    mtop.node_tree.links.new(vc.outputs["Color"], mtop.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    top.data.materials.append(mtop)
    smooth(top)
    # underside: rocky cone
    bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=1.0, radius2=0.12, depth=0.9, location=(0, 0, -0.47))
    under = bpy.context.active_object
    under.rotation_euler = (math.pi, 0, 0)
    sub = under.modifiers.new("s", "SUBSURF")
    sub.levels = 2
    bpy.ops.object.modifier_apply(modifier="s")
    for v in under.data.vertices:
        n = noise.noise(v.co * 4) * 0.08 + noise.noise(v.co * 11) * 0.03
        v.co += v.co.normalized() * n
    under.data.materials.append(mat("MoonRock", (0.2, 0.19, 0.2), rough=1.0))
    smooth(under)
    export("moon_island")


# ---------------------------------------------------------------------------------------------
# textures (Cycles)
# ---------------------------------------------------------------------------------------------

def _node(nt, kind, loc=(0, 0), **inputs):
    n = nt.nodes.new(kind)
    n.location = loc
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n


def _ramp(nt, stops):
    r = nt.nodes.new("ShaderNodeValToRGB")
    els = r.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], (*stops[0][1], 1)
    els[1].position, els[1].color = stops[-1][0], (*stops[-1][1], 1)
    for pos, col in stops[1:-1]:
        e = els.new(pos)
        e.color = (*col, 1)
    return r


def nebula(name, palette, seed):
    """Equirectangular starfield + nebula as seen from the board."""
    reset()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = False
    scene.render.resolution_x, scene.render.resolution_y = 3072, 1536
    scene.view_settings.view_transform = "Standard"
    cam_data = bpy.data.cameras.new("pano")
    cam_data.type = "PANO"
    try:
        cam_data.panorama_type = "EQUIRECTANGULAR"
    except Exception:
        cam_data.cycles.panorama_type = "EQUIRECTANGULAR"
    cam = bpy.data.objects.new("pano", cam_data)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    scene.collection.objects.link(cam)
    scene.camera = cam
    world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    nt = world.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = _node(nt, "ShaderNodeOutputWorld", (1400, 0))
    bg = _node(nt, "ShaderNodeBackground", (1200, 0))
    coord = _node(nt, "ShaderNodeTexCoord", (-1200, 0))
    mapping = _node(nt, "ShaderNodeMapping", (-1000, 0))
    mapping.inputs["Location"].default_value = (seed * 3.1, seed * 1.7, seed * 2.3)
    nt.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
    coord_vec = coord.outputs["Object"] if False else coord.outputs["Generated"]
    # use the view direction (world normal of the background = direction)
    geo = _node(nt, "ShaderNodeNewGeometry", (-1200, -300))
    nt.links.new(geo.outputs["Incoming"], mapping.inputs["Vector"])
    # nebula clouds
    n1 = _node(nt, "ShaderNodeTexNoise", (-800, 200), Scale=1.6, Detail=10.0, Roughness=0.62, Distortion=0.6)
    n2 = _node(nt, "ShaderNodeTexNoise", (-800, -100), Scale=3.5, Detail=8.0, Roughness=0.55, Distortion=1.4)
    nmask = _node(nt, "ShaderNodeTexNoise", (-800, -400), Scale=0.9, Detail=3.0, Roughness=0.5)
    for n in (n1, n2, nmask):
        nt.links.new(mapping.outputs["Vector"], n.inputs["Vector"])
    ramp1 = _ramp(nt, palette)
    ramp1.location = (-500, 200)
    nt.links.new(n1.outputs["Fac"], ramp1.inputs["Fac"])
    mask = _ramp(nt, [(0.47, (0, 0, 0)), (0.72, (1, 1, 1))])
    mask.location = (-500, -400)
    nt.links.new(nmask.outputs["Fac"], mask.inputs["Fac"])
    detail = _ramp(nt, [(0.35, (0.2, 0.2, 0.2)), (0.7, (1.3, 1.3, 1.3))])
    detail.location = (-500, -100)
    nt.links.new(n2.outputs["Fac"], detail.inputs["Fac"])
    mul1 = _node(nt, "ShaderNodeMix", (-200, 100))
    mul1.data_type = "RGBA"
    mul1.blend_type = "MULTIPLY"
    mul1.inputs["Factor"].default_value = 1.0
    nt.links.new(ramp1.outputs["Color"], mul1.inputs[6])
    nt.links.new(detail.outputs["Color"], mul1.inputs[7])
    mul2 = _node(nt, "ShaderNodeMix", (0, 100))
    mul2.data_type = "RGBA"
    mul2.blend_type = "MULTIPLY"
    mul2.inputs["Factor"].default_value = 1.0
    nt.links.new(mul1.outputs[2], mul2.inputs[6])
    nt.links.new(mask.outputs["Color"], mul2.inputs[7])
    # stars: tiny voronoi cells
    stars_total = None
    for i, (scale, size, bright) in enumerate(((700.0, 0.09, 3.0), (260.0, 0.07, 8.0), (90.0, 0.045, 20.0))):
        vor = _node(nt, "ShaderNodeTexVoronoi", (-800, -700 - i * 250))
        vor.inputs["Scale"].default_value = scale
        nt.links.new(geo.outputs["Incoming"], vor.inputs["Vector"])
        st = _ramp(nt, [(0.0, (bright, bright, bright)), (size, (0, 0, 0))])
        st.location = (-500, -700 - i * 250)
        nt.links.new(vor.outputs["Distance"], st.inputs["Fac"])
        tint = _node(nt, "ShaderNodeMix", (-250, -700 - i * 250))
        tint.data_type = "RGBA"
        tint.blend_type = "MULTIPLY"
        tint.inputs["Factor"].default_value = 0.35
        nt.links.new(st.outputs["Color"], tint.inputs[6])
        nt.links.new(vor.outputs["Color"], tint.inputs[7])
        if stars_total is None:
            stars_total = tint.outputs[2]
        else:
            add = _node(nt, "ShaderNodeMix", (0, -700 - i * 250))
            add.data_type = "RGBA"
            add.blend_type = "ADD"
            add.inputs["Factor"].default_value = 1.0
            nt.links.new(stars_total, add.inputs[6])
            nt.links.new(tint.outputs[2], add.inputs[7])
            stars_total = add.outputs[2]
    final = _node(nt, "ShaderNodeMix", (400, 0))
    final.data_type = "RGBA"
    final.blend_type = "ADD"
    final.inputs["Factor"].default_value = 1.0
    nt.links.new(mul2.outputs[2], final.inputs[6])
    nt.links.new(stars_total, final.inputs[7])
    nt.links.new(final.outputs[2], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = world
    os.makedirs(SKY, exist_ok=True)
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 82
    scene.render.filepath = os.path.join(SKY, name + ".jpg")
    bpy.ops.render.render(write_still=True)
    print(f"  wrote sky/{name}.jpg")


def planet_texture(name, kind, seed):
    """A seamless equirectangular planet surface (2048 x 1024), rendered from an emission plane."""
    reset()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 4
    scene.cycles.use_denoising = False
    scene.render.resolution_x, scene.render.resolution_y = 1024, 512
    scene.view_settings.view_transform = "Standard"
    bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0))
    plane = bpy.context.active_object
    plane.scale = (1, 0.5, 1)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = _node(nt, "ShaderNodeOutputMaterial", (1200, 0))
    em = _node(nt, "ShaderNodeEmission", (1000, 0))
    tc = _node(nt, "ShaderNodeTexCoord", (-1400, 0))
    sep = _node(nt, "ShaderNodeSeparateXYZ", (-1200, 0))
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    # u -> angle around the planet, v -> latitude: map to a point on a sphere so the texture wraps without seams
    tau = _node(nt, "ShaderNodeMath", (-1000, 100))
    tau.operation = "MULTIPLY"
    tau.inputs[1].default_value = 2 * math.pi
    nt.links.new(sep.outputs["X"], tau.inputs[0])
    lat = _node(nt, "ShaderNodeMath", (-1000, -100))
    lat.operation = "MULTIPLY_ADD"
    lat.inputs[1].default_value = math.pi
    lat.inputs[2].default_value = -math.pi / 2
    nt.links.new(sep.outputs["Y"], lat.inputs[0])
    cos_lat = _node(nt, "ShaderNodeMath", (-800, -100))
    cos_lat.operation = "COSINE"
    nt.links.new(lat.outputs[0], cos_lat.inputs[0])
    sin_lat = _node(nt, "ShaderNodeMath", (-800, -250))
    sin_lat.operation = "SINE"
    nt.links.new(lat.outputs[0], sin_lat.inputs[0])
    cu = _node(nt, "ShaderNodeMath", (-800, 150))
    cu.operation = "COSINE"
    nt.links.new(tau.outputs[0], cu.inputs[0])
    su = _node(nt, "ShaderNodeMath", (-800, 300))
    su.operation = "SINE"
    nt.links.new(tau.outputs[0], su.inputs[0])
    x = _node(nt, "ShaderNodeMath", (-600, 200))
    x.operation = "MULTIPLY"
    nt.links.new(cu.outputs[0], x.inputs[0])
    nt.links.new(cos_lat.outputs[0], x.inputs[1])
    y = _node(nt, "ShaderNodeMath", (-600, 50))
    y.operation = "MULTIPLY"
    nt.links.new(su.outputs[0], y.inputs[0])
    nt.links.new(cos_lat.outputs[0], y.inputs[1])
    comb = _node(nt, "ShaderNodeCombineXYZ", (-400, 100))
    nt.links.new(x.outputs[0], comb.inputs[0])
    nt.links.new(y.outputs[0], comb.inputs[1])
    nt.links.new(sin_lat.outputs[0], comb.inputs[2])
    mapping = _node(nt, "ShaderNodeMapping", (-250, 100))
    mapping.inputs["Location"].default_value = (seed, seed * 2, seed * 3)
    nt.links.new(comb.outputs[0], mapping.inputs["Vector"])
    vec = mapping.outputs["Vector"]

    if kind == "gas":
        # bands: stretch noise along latitude
        stretch = _node(nt, "ShaderNodeMapping", (-100, 100))
        stretch.inputs["Scale"].default_value = (1.0, 1.0, 9.0)
        nt.links.new(vec, stretch.inputs["Vector"])
        n = _node(nt, "ShaderNodeTexNoise", (100, 100), Scale=1.2, Detail=6.0, Distortion=2.5)
        nt.links.new(stretch.outputs["Vector"], n.inputs["Vector"])
        r = _ramp(nt, [(0.3, (0.55, 0.28, 0.12)), (0.45, (0.92, 0.72, 0.48)), (0.55, (0.78, 0.45, 0.22)), (0.7, (0.98, 0.9, 0.75))])
        r.location = (350, 100)
        nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
        color = r.outputs["Color"]
    elif kind == "earth":
        n = _node(nt, "ShaderNodeTexNoise", (100, 100), Scale=2.2, Detail=10.0, Roughness=0.6)
        nt.links.new(vec, n.inputs["Vector"])
        r = _ramp(nt, [(0.48, (0.02, 0.12, 0.42)), (0.5, (0.05, 0.25, 0.6)), (0.52, (0.82, 0.76, 0.5)), (0.56, (0.15, 0.5, 0.15)), (0.66, (0.1, 0.35, 0.12)), (0.72, (0.5, 0.42, 0.3))])
        r.location = (350, 100)
        nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
        # polar caps
        cap = _ramp(nt, [(0.94, (0, 0, 0)), (0.965, (1, 1, 1))])
        cap.location = (350, -200)
        absz = _node(nt, "ShaderNodeMath", (150, -200))
        absz.operation = "ABSOLUTE"
        nt.links.new(sin_lat.outputs[0], absz.inputs[0])
        nt.links.new(absz.outputs[0], cap.inputs["Fac"])
        mix = _node(nt, "ShaderNodeMix", (650, 0))
        mix.data_type = "RGBA"
        nt.links.new(cap.outputs["Color"], mix.inputs["Factor"])
        nt.links.new(r.outputs["Color"], mix.inputs[6])
        mix.inputs[7].default_value = (0.95, 0.97, 1.0, 1)
        color = mix.outputs[2]
    elif kind == "ice":
        n = _node(nt, "ShaderNodeTexNoise", (100, 100), Scale=3.0, Detail=12.0, Roughness=0.7, Distortion=0.8)
        nt.links.new(vec, n.inputs["Vector"])
        r = _ramp(nt, [(0.35, (0.25, 0.12, 0.5)), (0.5, (0.55, 0.45, 0.9)), (0.62, (0.85, 0.85, 1.0)), (0.75, (0.45, 0.3, 0.75))])
        r.location = (350, 100)
        nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
        color = r.outputs["Color"]
    else:  # rocky red
        n = _node(nt, "ShaderNodeTexNoise", (100, 100), Scale=4.0, Detail=12.0, Roughness=0.65)
        nt.links.new(vec, n.inputs["Vector"])
        vor = _node(nt, "ShaderNodeTexVoronoi", (100, -200))
        vor.inputs["Scale"].default_value = 7.0
        nt.links.new(vec, vor.inputs["Vector"])
        r = _ramp(nt, [(0.35, (0.3, 0.08, 0.04)), (0.55, (0.7, 0.28, 0.12)), (0.7, (0.9, 0.55, 0.3))])
        r.location = (350, 100)
        nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
        crat = _ramp(nt, [(0.0, (0.5, 0.5, 0.5)), (0.12, (1, 1, 1))])
        crat.location = (350, -200)
        nt.links.new(vor.outputs["Distance"], crat.inputs["Fac"])
        mix = _node(nt, "ShaderNodeMix", (650, 0))
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(r.outputs["Color"], mix.inputs[6])
        nt.links.new(crat.outputs["Color"], mix.inputs[7])
        color = mix.outputs[2]
    nt.links.new(color, em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    plane.data.materials.append(m)
    cam_data = bpy.data.cameras.new("ortho")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 2.0
    cam = bpy.data.objects.new("ortho", cam_data)
    cam.location = (0, 0, 2)
    scene.collection.objects.link(cam)
    scene.camera = cam
    world = bpy.data.worlds.new("black")
    scene.world = world
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 82
    scene.render.filepath = os.path.join(SKY, name + ".jpg")
    bpy.ops.render.render(write_still=True)
    print(f"  wrote sky/{name}.jpg")


JOBS = {
    "astronaut": astronaut,
    "alien": alien,
    "robot": robot,
    "jelly": jelly,
    "station": station,
    "rocket": rocket,
    "dome": dome,
    "satellite": satellite,
    "rocks": rocks,
    "crate": crate,
    "moon_island": moon_island,
    "nebula_blue": lambda: nebula("nebula_blue", [(0.3, (0.0, 0.0, 0.0)), (0.5, (0.05, 0.08, 0.3)), (0.62, (0.35, 0.12, 0.55)), (0.75, (0.9, 0.4, 0.75))], 1),
    "nebula_warm": lambda: nebula("nebula_warm", [(0.3, (0.0, 0.0, 0.0)), (0.5, (0.25, 0.05, 0.08)), (0.62, (0.8, 0.3, 0.1)), (0.78, (1.0, 0.8, 0.45))], 2),
    "planet_earth": lambda: planet_texture("planet_earth", "earth", 1.3),
    "planet_gas": lambda: planet_texture("planet_gas", "gas", 2.1),
    "planet_ice": lambda: planet_texture("planet_ice", "ice", 3.7),
    "planet_rock": lambda: planet_texture("planet_rock", "rock", 5.2),
}

if __name__ == "__main__":
    for job, fn in JOBS.items():
        if ONLY and job not in ONLY:
            continue
        print("building", job)
        fn()
