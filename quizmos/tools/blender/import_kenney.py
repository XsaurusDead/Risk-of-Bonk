"""Converts models from Kenney's Space Kit 1.0 (CC0, OBJ + MTL) to GLB for the game.

    1. download space-kit-1.0.zip (https://opengameart.org/content/space-kit) and unzip it somewhere
    2. python import_kenney.py /path/to/unzipped [--preview]

Writes quizmos/assets/models/kenney/space/<name>.glb (origin at the bottom centre, Kenney's colours as materials;
"light" and "glass" materials get a glow so they read well in space).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "models", "kenney", "space"))
PREVIEWS = os.path.join(HERE, "previews")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
SRC = os.path.join(ARGS[0], "Models") if ARGS else "."
PREVIEW = "--preview" in ARGS
MODELS = [
    "spaceCraft1", "spaceCraft2", "spaceCraft3", "spaceCraft4", "spaceCraft5", "spaceCraft6",
    "crater", "craterLarge", "rocksTallOre", "rocksOre", "satelliteDishLarge", "turret",
]


def convert(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path = os.path.join(SRC, name + ".obj")
    if not os.path.isfile(path):
        print("  missing", name)
        return
    bpy.ops.wm.obj_import(filepath=path)
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    # bottom centre to the origin
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    shift = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    for o in objs:
        o.location -= shift
        for p in o.data.polygons:
            p.use_smooth = False
        for m in o.data.materials:
            if not m or not m.use_nodes:
                continue
            bsdf = m.node_tree.nodes.get("Principled BSDF")
            if not bsdf:
                continue
            base = bsdf.inputs["Base Color"].default_value
            bsdf.inputs["Roughness"].default_value = 0.55
            if m.name.startswith("light"):
                bsdf.inputs["Emission Color"].default_value = (1.0, 0.85, 0.5, 1)
                bsdf.inputs["Emission Strength"].default_value = 4.0
            elif m.name.startswith("glass"):
                bsdf.inputs["Emission Color"].default_value = (0.3, 0.8, 1.0, 1)
                bsdf.inputs["Emission Strength"].default_value = 1.5
            elif m.name.startswith("metal"):
                bsdf.inputs["Metallic"].default_value = 0.4
            bsdf.inputs["Base Color"].default_value = base
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, name + ".glb")
    for o in bpy.context.scene.objects:
        o.select_set(o.type == "MESH")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True, export_yup=True)
    print(f"  wrote {name}.glb ({os.path.getsize(out) // 1024} KB, {hi.x - lo.x:.2f} x {hi.y - lo.y:.2f} x {hi.z - lo.z:.2f})")
    if PREVIEW:
        sys.path.insert(0, HERE)
        import build_assets

        build_assets.PREVIEWS = PREVIEWS
        build_assets.preview("kenney_" + name, 300)


if __name__ == "__main__":
    for n in MODELS:
        convert(n)
