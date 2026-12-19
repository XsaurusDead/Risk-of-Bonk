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
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_texcoords=False)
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


# ---------------------------------------------------------------------------------------------
# props
# ---------------------------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------------------------
# v2: polished cartoon models
# ---------------------------------------------------------------------------------------------

# Cartoon style: smooth subdivided shapes, soft rounded edges, big glossy eyes, bright clean materials.


def blob(loc, scale, m, rot=None, level=1, seg=18, rings=10):
    """A smooth subdivided ellipsoid."""
    return sphere(loc, scale, m, seg=seg, rings=rings, rot=rot, subsurf=level)


def rbox(loc, half, m, r=0.04, rot=None, seg=4):
    """A box with soft rounded edges."""
    bpy.ops.mesh.primitive_cube_add(size=2, location=loc)
    obj = bpy.context.active_object
    obj.scale = half
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if rot is not None:
        obj.rotation_euler = [math.radians(v) for v in rot]
    b = obj.modifiers.new("Bevel", "BEVEL")
    b.width = r
    b.segments = seg
    b.limit_method = "NONE"
    obj.data.materials.append(m)
    smooth(obj)
    return obj


def ring(loc, major, minor, m, rot=None, seg=48):
    return torus(loc, major, minor, m, rot=rot, seg=seg, mseg=12)


def taper_tube(points, r0, r1, m, res=8):
    """A tube along points whose radius goes from r0 to r1 (limbs, tentacles, hoses)."""
    curve = bpy.data.curves.new("tube", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = 1.0
    curve.bevel_resolution = 4
    curve.resolution_u = res
    curve.use_fill_caps = True
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    n = len(points)
    for k, (bp, p) in enumerate(zip(spline.bezier_points, points)):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        bp.radius = r0 + (r1 - r0) * (k / max(1, n - 1))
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


def cartoon_eye(loc, size, look=(0, -1, 0), white=False):
    """A big glossy cartoon eye: dark oval with two white highlights (optional white of the eye)."""
    x, y, z = loc
    if white:
        blob((x, y + 0.01, z), (size * 1.25, size * 0.55, size * 1.45), mat("EyeWhite", (0.97, 0.97, 0.98), rough=0.15), level=1)
        y -= size * 0.42
    blob((x, y, z), (size * 0.78, size * 0.4, size), mat("EyeDark", (0.03, 0.03, 0.05), rough=0.05), level=1)
    spark = mat("EyeSpark", (1, 1, 1), emit=(1, 1, 1), strength=1.5)
    blob((x + size * 0.28, y - size * 0.33, z + size * 0.42), (size * 0.26,) * 3, spark, level=1)
    blob((x - size * 0.22, y - size * 0.33, z - size * 0.35), (size * 0.12,) * 3, spark, level=1)


def smile(center, width, depth, m, r=0.012):
    x, y, z = center
    taper_tube([(x - width, y + 0.01, z + depth * 0.3), (x, y - 0.012, z - depth), (x + width, y + 0.01, z + depth * 0.3)], r, r, m)


def astronaut():
    reset()
    suit = mat("Suit", (0.95, 0.95, 0.97), rough=0.55)
    suit2 = mat("SuitShade", (0.78, 0.8, 0.86), rough=0.6)
    accent = mat("Accent", ACCENT, rough=0.4)
    glow = mat("AccentGlow", ACCENT, emit=ACCENT, strength=6)
    dark = mat("Rubber", (0.12, 0.13, 0.16), rough=0.7)
    skin = mat("Skin", (1.0, 0.78, 0.62), rough=0.5)
    cheek = mat("Cheek", (1.0, 0.5, 0.5), rough=0.6)
    hair = mat("Hair", (0.42, 0.22, 0.1), rough=0.6)
    glass = mat("Glass", (0.7, 0.85, 1.0), rough=0.03, alpha=0.22)
    metal = mat("Metal", (0.75, 0.77, 0.82), metal=0.9, rough=0.25)
    red = mat("ButtonRed", (1, 0.15, 0.12), emit=(1, 0.15, 0.1), strength=2.5)
    green = mat("ButtonGreen", (0.2, 1, 0.35), emit=(0.2, 1, 0.3), strength=2.5)
    # boots and legs
    for s in (-1, 1):
        blob((0.12 * s, -0.04, 0.075), (0.11, 0.16, 0.08), dark)
        blob((0.12 * s, -0.02, 0.12), (0.1, 0.13, 0.07), suit2)
        taper_tube([(0.12 * s, 0, 0.14), (0.125 * s, 0.01, 0.3), (0.12 * s, 0, 0.44)], 0.085, 0.095, suit)
        for z in (0.22, 0.3):
            ring((0.122 * s, 0.003, z), 0.088, 0.016, suit2)
    # body
    blob((0, 0, 0.62), (0.27, 0.22, 0.27), suit)
    ring((0, 0, 0.47), 0.215, 0.035, accent, rot=(0, 0, 0))
    blob((0, 0, 0.44), (0.2, 0.17, 0.08), suit2)
    rbox((0, -0.2, 0.66), (0.1, 0.035, 0.07), suit2, r=0.02)
    for k, m in enumerate((red, green, glow)):
        blob((-0.05 + k * 0.05, -0.236, 0.67), (0.018, 0.012, 0.018), m, level=1)
    rbox((0, -0.236, 0.625), (0.06, 0.005, 0.012), mat("Screen", (0.2, 0.8, 1.0), emit=(0.2, 0.8, 1.0), strength=2))
    # backpack with tanks and hoses
    rbox((0, 0.24, 0.66), (0.17, 0.08, 0.2), suit2, r=0.05)
    for s in (-1, 1):
        cyl((0.085 * s, 0.33, 0.66), 0.055, 0.34, metal, verts=32)
        blob((0.085 * s, 0.33, 0.84), (0.055, 0.055, 0.03), metal, level=1)
        taper_tube([(0.085 * s, 0.3, 0.83), (0.15 * s, 0.2, 0.92), (0.14 * s, 0.05, 0.93)], 0.018, 0.018, accent)
    rbox((0, 0.325, 0.66), (0.17, 0.012, 0.025), accent, r=0.01)
    # arms
    for s in (-1, 1):
        taper_tube([(0.24 * s, 0, 0.75), (0.33 * s, -0.02, 0.63), (0.36 * s, -0.06, 0.5)], 0.08, 0.072, suit)
        ring((0.33 * s, -0.025, 0.62), 0.078, 0.015, suit2, rot=(0, 55 * s, 0))
        ring((0.355 * s, -0.055, 0.5), 0.07, 0.02, accent, rot=(0, 20 * s, 0))
        blob((0.365 * s, -0.07, 0.43), (0.075, 0.065, 0.08), dark)
        blob((0.33 * s, -0.11, 0.45), (0.025, 0.025, 0.035), dark, level=1)
    # neck ring and helmet with a face inside
    ring((0, 0, 0.88), 0.17, 0.04, metal)
    ring((0, 0, 0.9), 0.16, 0.022, accent)
    blob((0, -0.01, 1.11), (0.2, 0.19, 0.2), skin)
    blob((0, 0.05, 1.25), (0.2, 0.18, 0.1), hair)
    blob((0.05, -0.1, 1.255), (0.09, 0.07, 0.05), hair, rot=(0, 0, 20))
    for s in (-1, 1):
        blob((0.155 * s, 0.07, 1.16), (0.06, 0.08, 0.09), hair)
        cartoon_eye((0.072 * s, -0.17, 1.13), 0.05)
        blob((0.12 * s, -0.16, 1.05), (0.035, 0.012, 0.022), cheek, level=1)
    smile((0, -0.19, 1.04), 0.045, 0.02, mat("Mouth", (0.45, 0.1, 0.12), rough=0.5), r=0.008)
    blob((0, 0, 1.12), (0.31, 0.31, 0.31), glass, level=1, seg=32, rings=16)
    ring((0, 0, 0.97), 0.235, 0.035, suit2)
    # antenna
    taper_tube([(0.17, 0.12, 1.33), (0.2, 0.14, 1.46), (0.22, 0.13, 1.56)], 0.012, 0.008, dark)
    blob((0.22, 0.13, 1.585), (0.032,) * 3, glow, level=1)
    export("astronaut")


def alien():
    reset()
    skin = mat("Skin", (0.36, 0.86, 0.3), rough=0.45)
    shade = mat("SkinDark", (0.2, 0.62, 0.22), rough=0.5)
    belly = mat("Belly", (0.72, 0.97, 0.52), rough=0.5)
    accent = mat("Accent", ACCENT, rough=0.4)
    glow = mat("AccentGlow", ACCENT, emit=ACCENT, strength=6)
    mouth = mat("Mouth", (0.35, 0.05, 0.1), rough=0.5)
    tongue = mat("Tongue", (1.0, 0.45, 0.55), rough=0.5)
    # feet
    for s in (-1, 1):
        blob((0.13 * s, -0.05, 0.06), (0.1, 0.14, 0.06), skin)
        for t in (-1, 0, 1):
            blob((0.13 * s + t * 0.045, -0.17, 0.05), (0.025, 0.03, 0.025), shade, level=1)
    # body
    blob((0, 0, 0.36), (0.3, 0.27, 0.32), skin)
    blob((0, -0.1, 0.33), (0.22, 0.18, 0.24), belly)
    ring((0, 0, 0.56), 0.21, 0.04, accent)
    blob((0, -0.16, 0.58), (0.05, 0.03, 0.05), glow, level=1)
    # arms with three fingers
    for s in (-1, 1):
        taper_tube([(0.24 * s, 0, 0.47), (0.35 * s, -0.04, 0.38), (0.38 * s, -0.1, 0.28)], 0.05, 0.04, skin)
        blob((0.385 * s, -0.11, 0.255), (0.055, 0.05, 0.05), skin)
        for f in (-1, 0, 1):
            taper_tube([(0.39 * s + f * 0.025, -0.13, 0.24), (0.4 * s + f * 0.03, -0.15, 0.2)], 0.016, 0.012, skin)
    # big head
    blob((0, 0, 0.88), (0.38, 0.34, 0.31), skin, seg=32, rings=16)
    for x, z, sx in ((-0.22, 1.02, 0.06), (0.24, 0.96, 0.05), (0.05, 1.12, 0.045), (-0.1, 0.76, 0.04)):
        blob((x, -0.2, z), (sx, 0.03, sx * 0.8), shade, level=1)
    for x, z, s in ((-0.15, 0.9, 0.075), (0.0, 0.97, 0.09), (0.15, 0.9, 0.075)):
        cartoon_eye((x, -0.28, z), s, white=True)
        blob((x, -0.25, z + s * 1.25), (s * 1.3, s * 0.6, s * 0.45), shade, level=1)  # eyelid
    blob((0, -0.3, 0.74), (0.085, 0.03, 0.045), mouth, level=1)
    blob((0, -0.32, 0.725), (0.045, 0.02, 0.022), tongue, level=1)
    # antennae
    for s in (-1, 1):
        taper_tube([(0.14 * s, 0.02, 1.12), (0.22 * s, 0.03, 1.28), (0.26 * s, -0.03, 1.4)], 0.022, 0.013, skin)
        blob((0.26 * s, -0.03, 1.44), (0.055,) * 3, glow, level=1)
    export("alien")


def robot():
    reset()
    paint = mat("Paint", (0.86, 0.88, 0.92), metal=0.35, rough=0.3)
    metal = mat("Metal", (0.55, 0.58, 0.64), metal=0.85, rough=0.3)
    dark = mat("Dark", (0.06, 0.065, 0.08), metal=0.3, rough=0.45)
    accent = mat("Accent", ACCENT, metal=0.2, rough=0.35)
    glow = mat("AccentGlow", ACCENT, emit=ACCENT, strength=5)
    eye = mat("EyeGlow", (0.35, 0.95, 1.0), emit=(0.35, 0.95, 1.0), strength=7)
    glass = mat("Screen", (0.02, 0.05, 0.08), metal=0.2, rough=0.08)
    # wheel
    ring((0, 0, 0.17), 0.13, 0.05, dark, rot=(0, 90, 0), seg=48)
    cyl((0, 0, 0.17), 0.1, 0.12, metal, rot=(0, 90, 0), verts=40)
    blob((0, 0, 0.17), (0.07, 0.035, 0.035), accent, rot=(0, 90, 0), level=1)
    rbox((0, 0, 0.33), (0.1, 0.13, 0.08), metal, r=0.03)
    # body
    rbox((0, 0, 0.62), (0.25, 0.21, 0.23), paint, r=0.08)
    rbox((0, 0, 0.62), (0.255, 0.215, 0.045), accent, r=0.03)
    rbox((0, -0.215, 0.66), (0.13, 0.01, 0.09), glass, r=0.02)
    for k in range(3):
        rbox((-0.07 + k * 0.07, -0.226, 0.66), (0.02, 0.004, 0.035 + 0.02 * ((k + 1) % 3)), glow, r=0.004)
    blob((0, -0.2, 0.5), (0.05, 0.02, 0.05), dark, level=1)
    # arms
    for s in (-1, 1):
        blob((0.28 * s, 0, 0.74), (0.065,) * 3, metal)
        taper_tube([(0.3 * s, 0, 0.72), (0.34 * s, -0.03, 0.6), (0.35 * s, -0.06, 0.5)], 0.04, 0.035, paint)
        blob((0.35 * s, -0.065, 0.48), (0.05,) * 3, metal)
        for f in (-1, 1):
            taper_tube([(0.35 * s + f * 0.02, -0.08, 0.46), (0.36 * s + f * 0.035, -0.11, 0.4)], 0.016, 0.01, dark)
    # head
    cyl((0, 0, 0.9), 0.07, 0.1, metal, verts=24)
    rbox((0, 0, 1.08), (0.23, 0.2, 0.16), paint, r=0.08)
    rbox((0, -0.19, 1.08), (0.18, 0.02, 0.1), glass, r=0.04)
    for s in (-1, 1):
        blob((0.075 * s, -0.215, 1.1), (0.04, 0.012, 0.05), eye, level=1)
        cyl((0.24 * s, 0, 1.08), 0.07, 0.04, accent, rot=(0, 90, 0), verts=32)
        blob((0.265 * s, 0, 1.08), (0.02, 0.04, 0.04), glow, level=1)
    smile((0, -0.215, 1.03), 0.05, 0.012, eye, r=0.007)
    taper_tube([(0, 0, 1.23), (0.02, 0.01, 1.34), (0.0, 0.03, 1.44)], 0.012, 0.009, dark)
    blob((0, 0.03, 1.47), (0.04,) * 3, mat("RedGlow", (1, 0.22, 0.15), emit=(1, 0.22, 0.15), strength=7), level=1)
    export("robot")


def jelly():
    reset()
    glass = mat("Glass", (0.78, 0.86, 1.0), rough=0.05, alpha=0.45)
    accent = mat("Accent", ACCENT, rough=0.3)
    core = mat("AccentGlow", ACCENT, emit=ACCENT, strength=3.5)
    face = mat("Face", (1.0, 0.95, 0.9), emit=(1.0, 0.9, 0.8), strength=0.6)
    mouth = mat("Mouth", (0.4, 0.08, 0.15), rough=0.4)
    # bell with a wavy frill
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=(0, 0, 0))
    bell = bpy.context.active_object
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in bell.data.vertices:
        v.select = v.co.z < -0.25
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.delete(type="VERT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in bell.data.vertices:
        a = math.atan2(v.co.y, v.co.x)
        if v.co.z < 0.1:
            v.co.z += 0.06 * math.sin(a * 10) * (0.1 - v.co.z) * 3
    bell.location = (0, 0, 0.92)
    bell.scale = (0.42, 0.42, 0.38)
    finish(bell, glass, subsurf=1)
    sol = bell.modifiers.new("Solid", "SOLIDIFY")
    sol.thickness = 0.04
    # inner body with a face
    blob((0, 0, 0.95), (0.25, 0.24, 0.22), face)
    blob((0, 0, 1.05), (0.2, 0.2, 0.12), core)
    for s in (-1, 1):
        cartoon_eye((0.08 * s, -0.215, 0.97), 0.04)
        blob((0.13 * s, -0.2, 0.92), (0.03, 0.01, 0.018), mat("Cheek", (1, 0.5, 0.6), rough=0.6), level=1)
    blob((0, -0.23, 0.9), (0.03, 0.012, 0.02), mouth, level=1)
    ring((0, 0, 0.82), 0.4, 0.04, accent)
    # tentacles
    for t in range(9):
        a = 2 * math.pi * t / 9
        pts = []
        for k in range(6):
            z = 0.8 - k * 0.12
            r = 0.27 - k * 0.012
            wob = 0.06 * math.sin(k * 1.3 + t * 0.9)
            pts.append((math.cos(a) * r + wob * -math.sin(a), math.sin(a) * r + wob * math.cos(a), z))
        taper_tube(pts, 0.035, 0.012, core if t % 3 == 0 else accent)
    export("jelly")


def tile():
    """A board space: rounded metal rim with a coloured top (material "Top" is recoloured per space type)."""
    reset()
    rim = mat("Rim", (0.82, 0.84, 0.9), metal=0.8, rough=0.28)
    top = mat("Top", (0.2, 0.45, 1.0), rough=0.35)
    base = mat("Base", (0.12, 0.13, 0.17), metal=0.6, rough=0.4)
    cyl((0, 0, 0.06), 0.82, 0.12, base, verts=64, bevel=0.02)
    ring((0, 0, 0.135), 0.8, 0.05, rim, seg=96)
    cyl((0, 0, 0.13), 0.78, 0.06, top, verts=96, bevel=0.015)
    export("tile")


def tower():
    """The moon base observatory: about 10 m tall (the spiral path winds around it)."""
    reset()
    wall = mat("Wall", (0.88, 0.89, 0.92), rough=0.45)
    trim = mat("Trim", (0.3, 0.33, 0.4), metal=0.7, rough=0.3)
    window = mat("Window", (0.45, 0.85, 1.0), emit=(0.45, 0.85, 1.0), strength=3)
    dome_m = mat("Dome", (0.92, 0.93, 0.96), metal=0.5, rough=0.2)
    cyl((0, 0, 0.4), 4.0, 0.8, trim, verts=64, bevel=0.06)
    cyl((0, 0, 5.0), 2.8, 9.6, wall, verts=64, bevel=0.05)
    for z in (2.4, 5.0, 7.6):
        ring((0, 0, z), 2.82, 0.12, trim, seg=96)
        for k in range(10):
            a = 2 * math.pi * k / 10 + z
            rbox((math.cos(a) * 2.8, math.sin(a) * 2.8, z + 1.0), (0.05, 0.35, 0.5), window, r=0.03, rot=(0, 0, math.degrees(a)))
    cyl((0, 0, 10.0), 3.2, 0.4, trim, verts=64, bevel=0.05)
    blob((0, 0, 10.2), (3.0, 3.0, 2.4), dome_m, seg=48, rings=24)
    rbox((0, -1.6, 11.6), (0.5, 1.6, 0.3), mat("Slit", (0.05, 0.05, 0.08), rough=0.3), r=0.1, rot=(-35, 0, 0))
    cyl((0, -2.2, 12.6), 0.35, 2.6, trim, verts=32, rot=(-55, 0, 0), bevel=0.04)
    blob((0, 0, 12.7), (0.25,) * 3, mat("Beacon", (1, 0.3, 0.2), emit=(1, 0.3, 0.2), strength=8), level=1)
    export("tower")


def gate():
    """A toll gate arch: 3.2 m wide (the barrier glows; material "Barrier" is animated in the game)."""
    reset()
    metal = mat("Frame", (0.25, 0.27, 0.33), metal=0.85, rough=0.3)
    gold = mat("Gold", (1.0, 0.75, 0.2), metal=1.0, rough=0.22)
    light = mat("Barrier", (1.0, 0.75, 0.2), emit=(1.0, 0.7, 0.15), strength=4)
    for s in (-1, 1):
        rbox((1.6 * s, 0, 1.3), (0.18, 0.18, 1.3), metal, r=0.06)
        blob((1.6 * s, 0, 2.7), (0.22,) * 3, light, level=1)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.6, minor_radius=0.14, major_segments=64, minor_segments=16, location=(0, 0, 0))
    arch = bpy.context.active_object
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in arch.data.vertices:
        v.select = v.co.y < -0.02
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.delete(type="VERT")
    bpy.ops.object.mode_set(mode="OBJECT")
    arch.rotation_euler = (math.pi / 2, 0, 0)
    arch.location = (0, 0, 2.6)
    finish(arch, metal)
    cyl((0, 0, 4.45), 0.42, 0.12, gold, rot=(90, 0, 0), verts=48, bevel=0.02)
    cyl((0, -0.07, 4.45), 0.3, 0.04, light, rot=(90, 0, 0), verts=48)
    for z in (0.75, 1.25):
        rbox((0, 0, z), (1.42, 0.04, 0.06), light, r=0.03)
    export("gate")


def switch_post():
    """A switch signal: a post with a big arrow sign on top (the arrow turns in the game)."""
    reset()
    metal = mat("Post", (0.3, 0.32, 0.38), metal=0.8, rough=0.3)
    sign = mat("Arrow", (0.3, 0.9, 1.0), emit=(0.3, 0.9, 1.0), strength=4)
    rbox((0, 0, 0.1), (0.35, 0.35, 0.1), metal, r=0.05)
    cyl((0, 0, 1.4), 0.07, 2.6, metal, verts=24)
    shape = [(-0.55, -0.12), (0.15, -0.12), (0.15, -0.32), (0.6, 0.0), (0.15, 0.32), (0.15, 0.12), (-0.55, 0.12)]
    mesh = bpy.data.meshes.new("arrow")
    verts = [(x, y, 2.75) for x, y in shape]
    mesh.from_pydata(verts, [], [list(range(len(verts)))])
    arrow = bpy.data.objects.new("Arrow", mesh)
    bpy.context.collection.objects.link(arrow)
    arrow.data.materials.append(sign)
    sol = arrow.modifiers.new("Solid", "SOLIDIFY")
    sol.thickness = 0.12
    bev = arrow.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.03
    bev.segments = 3
    export("switch")


def lift():
    """The gravity lift frame: 4 glowing rails, 14 m tall (stretched in the game)."""
    reset()
    metal = mat("Frame", (0.22, 0.24, 0.3), metal=0.85, rough=0.3)
    rail = mat("Rail", (0.75, 0.4, 1.0), emit=(0.75, 0.4, 1.0), strength=4)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        cyl((math.cos(a) * 1.3, math.sin(a) * 1.3, 7), 0.07, 14, rail, verts=16)
    for z in range(1, 14, 3):
        ring((0, 0, z), 1.84, 0.08, metal, seg=64)
    export("lift")


def station():
    reset()
    hull = mat("Hull", (0.9, 0.91, 0.94), metal=0.55, rough=0.28)
    trim = mat("Trim", (0.25, 0.28, 0.35), metal=0.7, rough=0.3)
    window = mat("Window", (0.35, 0.95, 1.0), emit=(0.35, 0.95, 1.0), strength=5)
    panel = mat("Solar", (0.08, 0.16, 0.45), metal=0.8, rough=0.15)
    blob((0, 0, 0), (0.4, 0.4, 0.55), hull)
    ring((0, 0, 0), 0.41, 0.05, trim)
    ring((0, 0, 0), 1.15, 0.13, hull, seg=96)
    ring((0, 0, 0), 1.15, 0.135, mat("RingStripe", (0.95, 0.5, 0.15), rough=0.4), seg=96, rot=(0, 0, 0))
    for k in range(16):
        a = 2 * math.pi * k / 16
        blob((math.cos(a) * 1.15, math.sin(a) * 1.15, 0.11), (0.05, 0.05, 0.03), window, level=1)
    for k in range(4):
        a = 2 * math.pi * k / 4 + math.pi / 4
        taper_tube([(math.cos(a) * 0.38, math.sin(a) * 0.38, 0), (math.cos(a) * 1.05, math.sin(a) * 1.05, 0)], 0.045, 0.045, trim)
    for s in (-1, 1):
        cyl((0, 0, 0.75 * s), 0.035, 0.5, trim, verts=16)
        rbox((0, 0, 1.12 * s), (0.75, 0.02, 0.26), panel, r=0.015)
        for k in range(-2, 3):
            rbox((k * 0.3, 0, 1.12 * s), (0.008, 0.025, 0.26), trim, r=0.004)
    for k in range(8):
        a = 2 * math.pi * k / 8
        blob((math.cos(a) * 0.39, math.sin(a) * 0.39, 0.18), (0.04, 0.04, 0.04), window, level=1)
    blob((0, 0, 0.62), (0.08,) * 3, mat("Beacon", (1, 0.3, 0.2), emit=(1, 0.3, 0.2), strength=8), level=1)
    export("station")


def rocket():
    reset()
    white = mat("White", (0.95, 0.95, 0.97), rough=0.3, metal=0.1)
    red = mat("Red", (0.95, 0.18, 0.12), rough=0.35)
    window = mat("Window", (0.35, 0.8, 1.0), emit=(0.35, 0.8, 1.0), strength=3)
    dark = mat("Dark", (0.12, 0.12, 0.15), metal=0.7, rough=0.35)
    # smooth body profile
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(0, 0, 2.3))
    body = bpy.context.active_object
    for v in body.data.vertices:
        z = v.co.z
        w = 1.0 - 0.15 * max(0, -z) if z < 0 else 1.0 - 0.55 * z * z
        v.co.x *= 0.62 * w
        v.co.y *= 0.62 * w
        v.co.z *= 2.0
    finish(body, white, subsurf=1)
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.42, radius2=0.0, depth=1.0, location=(0, 0, 4.55))
    finish(bpy.context.active_object, red, subsurf=1)
    ring((0, 0, 3.45), 0.47, 0.05, red)
    ring((0, 0, 1.0), 0.53, 0.05, red)
    for z, r in ((2.9, 0.16), (2.4, 0.12)):
        blob((0, -0.58, z), (r, 0.05, r), window, level=1)
        ring((0, -0.58, z), r, 0.03, dark, rot=(90, 0, 0))
    cyl((0, 0, 0.45), 0.4, 0.4, dark, verts=48)
    cone((0, 0, 0.12), 0.28, 0.45, 0.3, dark, verts=48)
    for k in range(3):
        a = 2 * math.pi * k / 3
        mesh = bpy.data.meshes.new("fin")
        verts = [(0.45, -0.04, 0.3), (1.0, -0.04, -0.05), (1.0, -0.04, 0.45), (0.5, -0.04, 1.4), (0.45, 0.04, 0.3), (1.0, 0.04, -0.05), (1.0, 0.04, 0.45), (0.5, 0.04, 1.4)]
        faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        mesh.from_pydata(verts, [], faces)
        fin = bpy.data.objects.new("fin", mesh)
        bpy.context.collection.objects.link(fin)
        fin.rotation_euler = (0, 0, a)
        fin.data.materials.append(red)
        bev = fin.modifiers.new("Bevel", "BEVEL")
        bev.width = 0.03
        bev.segments = 3
    export("rocket")


def moon_island():
    """The moon board's island (real size, about 34 m radius) with the crater of js/boards.js moonGround()."""
    reset()
    rng = random.Random(11)

    def ground(x, z):
        r = math.hypot(x - 2, z - 2)
        h = 0.0
        if r < 14:
            h -= 5.4 * math.cos((r / 14) * math.pi / 2) ** 2
        h += 0.7 * math.exp(-(((r - 14.6) / 1.7) ** 2))
        e = math.hypot(x, z)
        if e > 30:
            h -= (e - 30) ** 2 * 0.25
        return h

    small = [((rng.uniform(-30, 30), rng.uniform(-30, 30)), rng.uniform(0.8, 2.6)) for _ in range(70)]
    rings_, segs = 120, 260
    R = 34.0
    verts, faces = [(0.0, 0.0, 0.0)], []
    for r in range(1, rings_ + 1):
        rad = R * (r / rings_) ** 0.9
        for k in range(segs):
            a = 2 * math.pi * k / segs
            verts.append((math.cos(a) * rad, math.sin(a) * rad, 0.0))
    for k in range(segs):
        faces.append((0, 1 + k, 1 + (k + 1) % segs))
    for r in range(1, rings_):
        b0, b1 = 1 + (r - 1) * segs, 1 + r * segs
        for k in range(segs):
            k2 = (k + 1) % segs
            faces.append((b0 + k, b1 + k, b1 + k2, b0 + k2))
    mesh = bpy.data.meshes.new("moon")
    mesh.from_pydata(verts, [], faces)
    top = bpy.data.objects.new("moon_top", mesh)
    bpy.context.collection.objects.link(top)
    shade = []
    for v in mesh.vertices:
        # Blender (x, y) -> three (x, -y)
        x, z = v.co.x, -v.co.y
        h = ground(x, z)
        h += noise.noise(Vector((x * 0.15, z * 0.15, 1.7))) * 0.35 + noise.noise(Vector((x * 0.6, z * 0.6, 4.2))) * 0.08
        dark = 0.0
        for (cx, cz), cr in small:
            d = math.hypot(x - cx, z - cz) / cr
            if d < 1.0:
                h -= 0.35 * cr * (1 - d * d)
                dark += 0.12 * (1 - d)
            elif d < 1.4:
                h += 0.12 * cr * (1 - (d - 1) / 0.4)
        v.co.z = h
        shade.append(dark)
    color = mesh.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    for i, v in enumerate(mesh.vertices):
        n = noise.noise(Vector((v.co.x * 0.3, v.co.y * 0.3, 0.3)))
        g = 0.5 + n * 0.08 + v.co.z * 0.025 - shade[i]
        g = max(0.22, min(0.66, g))
        color.data[i].color = (g * 0.98, g * 0.97, g * 1.02, 1)
    mtop = mat("MoonTop", (1, 1, 1), rough=0.92)
    vc = mtop.node_tree.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Color"
    mtop.node_tree.links.new(vc.outputs["Color"], mtop.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    top.data.materials.append(mtop)
    smooth(top)
    # underside: a rocky cone
    bpy.ops.mesh.primitive_cone_add(vertices=128, radius1=R, radius2=3.0, depth=26, location=(0, 0, -13.4))
    under = bpy.context.active_object
    under.rotation_euler = (math.pi, 0, 0)
    sub = under.modifiers.new("s", "SUBSURF")
    sub.levels = 2
    bpy.ops.object.modifier_apply(modifier="s")
    for v in under.data.vertices:
        n = noise.noise(v.co * 0.12) * 2.8 + noise.noise(v.co * 0.4) * 0.8
        d = Vector((v.co.x, v.co.y, 0))
        if d.length > 0.1:
            v.co += d.normalized() * n
    under.data.materials.append(mat("MoonRock", (0.17, 0.165, 0.175), rough=1.0))
    smooth(under)
    export("moon_island")


def rocks():
    reset()
    rng = random.Random(4)
    for k in range(6):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1, location=(k * 3.0, 0, 0))
        r = bpy.context.active_object
        off = Vector((rng.random() * 100, rng.random() * 100, rng.random() * 100))
        sx, sy, sz = 1 + rng.random() * 0.4, 0.8 + rng.random() * 0.4, 0.6 + rng.random() * 0.3
        mesh = r.data
        color = mesh.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
        for i, v in enumerate(mesh.vertices):
            p = v.co.copy()
            n = noise.noise(p * 1.3 + off) * 0.26 + noise.noise(p * 3.2 + off) * 0.08 + noise.noise(p * 8 + off) * 0.025
            v.co = p * (1 + n)
            v.co.x *= sx
            v.co.y *= sy
            v.co.z *= sz
            g = 0.32 + n * 0.5 + noise.noise(p * 5 + off) * 0.05
            color.data[i].color = (g * 1.05, g * 0.95, g * 0.88, 1)
        m = mat("Rock", (1, 1, 1), rough=0.9)
        if not any(nd.type == "VERTEX_COLOR" for nd in m.node_tree.nodes):
            vc = m.node_tree.nodes.new("ShaderNodeVertexColor")
            vc.layer_name = "Color"
            m.node_tree.links.new(vc.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
        r.data.materials.append(m)
        smooth(r)
        r.name = f"rock{k}"
    export("rocks")



def ship():
    """A small cartoon space ship (about 3 m long, nose along -Y = +z in three.js). Material "Paint" is tinted per ship."""
    reset()
    paint = mat("Paint", (0.95, 0.35, 0.25), metal=0.3, rough=0.3)
    white = mat("Hull", (0.93, 0.94, 0.97), metal=0.4, rough=0.25)
    dark = mat("Trim", (0.18, 0.2, 0.26), metal=0.8, rough=0.3)
    glass = mat("Glass", (0.45, 0.8, 1.0), rough=0.03, alpha=0.5)
    glow = mat("EngineGlow", (0.4, 0.85, 1.0), emit=(0.4, 0.85, 1.0), strength=8)
    # fuselage: a stretched, rounded body tapering to the nose
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1, location=(0, 0, 0))
    body = bpy.context.active_object
    for v in body.data.vertices:
        y = v.co.y
        k = 1.0 - 0.45 * max(0.0, -y) ** 1.6  # thinner towards the nose (-y)
        v.co.x *= 0.52 * k
        v.co.z *= 0.46 * k
        v.co.y *= 1.5
    finish(body, white, subsurf=1)
    # paint stripe and nose cone
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=(0, -1.25, 0.0))
    nose = bpy.context.active_object
    nose.scale = (0.2, 0.32, 0.17)
    finish(nose, paint, subsurf=1)
    ring((0, 0.55, 0), 0.47, 0.05, paint, rot=(90, 0, 0))
    # cockpit canopy
    blob((0, -0.45, 0.3), (0.27, 0.5, 0.2), glass)
    blob((0, -0.45, 0.25), (0.2, 0.36, 0.12), dark)
    # swept wings with rounded edges and wingtip lights
    for s_ in (-1, 1):
        mesh = bpy.data.meshes.new("wing")
        verts = [(0.25 * s_, -0.2, -0.04), (1.25 * s_, 0.55, -0.1), (1.3 * s_, 0.95, -0.1), (0.3 * s_, 0.9, -0.04),
                 (0.25 * s_, -0.2, 0.04), (1.25 * s_, 0.55, -0.04), (1.3 * s_, 0.95, -0.04), (0.3 * s_, 0.9, 0.04)]
        faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        if s_ < 0:
            faces = [tuple(reversed(f)) for f in faces]
        mesh.from_pydata(verts, [], faces)
        wing = bpy.data.objects.new("wing", mesh)
        bpy.context.collection.objects.link(wing)
        wing.data.materials.append(paint)
        bev = wing.modifiers.new("Bevel", "BEVEL")
        bev.width = 0.035
        bev.segments = 3
        smooth(wing)
        blob((1.29 * s_, 0.75, -0.07), (0.06, 0.2, 0.06), mat("WingLight", (1, 0.3, 0.25) if s_ < 0 else (0.3, 1, 0.4), emit=(1, 0.3, 0.25) if s_ < 0 else (0.3, 1, 0.4), strength=6), level=1)
        # engine pods
        cyl((0.32 * s_, 1.15, -0.02), 0.16, 0.7, white, rot=(90, 0, 0), verts=32, bevel=0.03)
        ring((0.32 * s_, 1.5, -0.02), 0.15, 0.035, dark, rot=(90, 0, 0))
        cyl((0.32 * s_, 1.52, -0.02), 0.12, 0.04, glow, rot=(90, 0, 0), verts=32)
    # tail fin
    mesh = bpy.data.meshes.new("fin")
    verts = [(-0.03, 0.5, 0.2), (-0.03, 1.35, 0.25), (-0.03, 1.4, 0.75), (-0.03, 1.1, 0.75), (0.03, 0.5, 0.2), (0.03, 1.35, 0.25), (0.03, 1.4, 0.75), (0.03, 1.1, 0.75)]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    mesh.from_pydata(verts, [], faces)
    fin = bpy.data.objects.new("fin", mesh)
    bpy.context.collection.objects.link(fin)
    fin.data.materials.append(paint)
    bev = fin.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.03
    bev.segments = 3
    smooth(fin)
    export("ship")


def gacha():
    """The Glücksautomat: a chunky one-armed bandit, about 1.5 m tall. Materials "Lights" and "Screen" glow; the game
    blinks "Lights" and spins the three "Reel" cylinders."""
    reset()
    body = mat("Body", (0.05, 0.55, 0.42), metal=0.25, rough=0.28)
    body2 = mat("BodyDark", (0.03, 0.3, 0.25), metal=0.3, rough=0.35)
    chrome = mat("Chrome", (0.85, 0.87, 0.9), metal=1.0, rough=0.18)
    glass = mat("Glass", (0.7, 0.9, 1.0), rough=0.03, alpha=0.3)
    gold = mat("Gold", (1.0, 0.78, 0.25), metal=1.0, rough=0.25)
    red = mat("Lever", (0.95, 0.12, 0.1), rough=0.3)
    lights = mat("Lights", (1.0, 0.85, 0.3), emit=(1.0, 0.8, 0.25), strength=6)
    screen = mat("Screen", (0.3, 1.0, 0.8), emit=(0.3, 1.0, 0.8), strength=3)
    reel = mat("Reel", (0.96, 0.96, 0.98), rough=0.4)
    dark = mat("Slot", (0.04, 0.04, 0.06), rough=0.5)
    # pedestal and body
    rbox((0, 0, 0.08), (0.42, 0.36, 0.08), chrome, r=0.03)
    rbox((0, 0, 0.42), (0.36, 0.3, 0.28), body2, r=0.05)
    rbox((0, 0, 1.0), (0.42, 0.34, 0.34), body, r=0.07)
    rbox((0, -0.12, 1.42), (0.44, 0.26, 0.09), body, r=0.05, rot=(-20, 0, 0))
    # window with the three reels
    rbox((0, -0.3, 1.02), (0.3, 0.06, 0.18), dark, r=0.02)
    for k in range(3):
        cyl((-0.18 + k * 0.18, -0.27, 1.02), 0.16, 0.14, reel, rot=(0, 90, 0), verts=32)
        for z in (-0.11, 0.11):
            ring((-0.18 + k * 0.18, -0.27, 1.02), 0.165, 0.01, dark, rot=(0, 90, 0), seg=32)
    rbox((0, -0.355, 1.02), (0.31, 0.01, 0.19), glass, r=0.01)
    rbox((0, -0.37, 1.02), (0.33, 0.012, 0.2), chrome, r=0.012)
    rbox((0, -0.37, 1.02), (0.29, 0.02, 0.16), glass, r=0.01)
    # payline marker
    rbox((0, -0.375, 1.02), (0.3, 0.004, 0.006), red, r=0.002)
    # screen above the window and the coin slot below
    rbox((0, -0.36, 1.26), (0.26, 0.012, 0.05), screen, r=0.01)
    rbox((0, -0.36, 0.78), (0.06, 0.012, 0.012), dark, r=0.004)
    rbox((0, -0.36, 0.6), (0.2, 0.012, 0.05), dark, r=0.01)
    rbox((0, -0.37, 0.6), (0.22, 0.012, 0.012), gold, r=0.004)
    # crown of lights
    bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.05, major_segments=48, minor_segments=12, location=(0, -0.04, 1.56))
    crown = bpy.context.active_object
    crown.rotation_euler = (math.radians(70), 0, 0)
    finish(crown, chrome)
    for k in range(9):
        a = math.pi * (0.1 + 0.8 * k / 8)
        x, y = math.cos(a) * 0.3, -0.04 - math.sin(a) * 0.3 * math.cos(math.radians(70))
        z = 1.56 + math.sin(a) * 0.3 * math.sin(math.radians(70))
        blob((x, y - 0.03, z), (0.045,) * 3, lights, level=1)
    blob((0, -0.1, 1.9), (0.1, 0.1, 0.12), lights)
    cyl((0, -0.1, 1.76), 0.03, 0.14, chrome, verts=16)
    # lever on the right
    cyl((0.46, 0.0, 1.05), 0.05, 0.12, chrome, rot=(0, 90, 0), verts=24)
    cyl((0.52, 0.0, 1.3), 0.022, 0.5, chrome, rot=(8, 0, 0), verts=16)
    blob((0.52, -0.035, 1.56), (0.07,) * 3, red)
    # side lights
    for s_ in (-1, 1):
        for z in (0.7, 0.95, 1.2):
            blob((0.43 * s_, -0.12, z), (0.02, 0.04, 0.04), lights, level=1)
    export("gacha")


def avatar(name, build, look_z, dist):
    """A head-and-shoulders portrait with transparent background for the HUD (assets/ui/avatar_*.png)."""
    global PREVIEW
    keep, PREVIEW = PREVIEW, False
    real_export = globals()["export"]
    globals()["export"] = lambda n: None
    build()
    globals()["export"] = real_export
    PREVIEW = keep
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("cam")
    cam_data.lens = 70
    cam = bpy.data.objects.new("cam", cam_data)
    scene.collection.objects.link(cam)
    target = Vector((0, 0, look_z))
    cam.location = target + Vector((0.35, -1.0, 0.18)).normalized() * dist
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    for loc, energy in (((2, -3, 3), 260), ((-3, -1, 1.5), 90), ((0, 3, 2.5), 180)):
        ld = bpy.data.lights.new("l", "POINT")
        ld.energy = energy
        lo = bpy.data.objects.new("l", ld)
        lo.location = target + Vector(loc)
        scene.collection.objects.link(lo)
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.25, 0.27, 0.35, 1)
    scene.world = world
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = False
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = 256
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    out = os.path.join(ASSETS, "ui", f"avatar_{name}.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print(f"  wrote ui/avatar_{name}.png")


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
    "tile": tile,
    "tower": tower,
    "gate": gate,
    "switch": switch_post,
    "lift": lift,
    "ship": ship,
    "gacha": gacha,
    "avatar_astronaut": lambda: avatar("astronaut", astronaut, 0.98, 1.55),
    "avatar_alien": lambda: avatar("alien", alien, 0.85, 1.6),
    "avatar_robot": lambda: avatar("robot", robot, 0.95, 1.4),
    "avatar_jelly": lambda: avatar("jelly", jelly, 0.82, 1.65),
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
