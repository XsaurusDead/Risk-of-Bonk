"""Quizmos editor setup - runs automatically every time the Unreal Editor starts this project.

On the first start it creates everything that cannot live in Git as text:
  * /Game/Quizmos/Materials/M_QZ_Lit, M_QZ_Glow, M_QZ_Glass  (the C++ code tints them per object)
  * /Game/Quizmos/Audio/*   imported from RawAssets/Audio/*.wav (made by Tools/make_sounds.py)
  * /Game/Quizmos/Maps/Galaxy  an empty level; the game builds board, lights and sky in C++

Afterwards it only checks that the assets exist and does nothing else.
To redo a step, delete the asset in the Content Browser and restart the editor.
"""
import os

import unreal

ROOT = "/Game/Quizmos"
MAT_DIR = ROOT + "/Materials"
AUDIO_DIR = ROOT + "/Audio"
MAP_PATH = ROOT + "/Maps/Galaxy"

_handle = None


def _log(msg):
    unreal.log("[Quizmos] " + msg)


def _project_dir():
    return unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())


def _on_disk(asset_path, ext=".uasset"):
    """Checks the file on disk, so a still-scanning asset registry can never trick us into overwriting."""
    rel = asset_path[len("/Game/"):]
    return os.path.isfile(os.path.join(_project_dir(), "Content", *rel.split("/")) + ext)


# ---------------------------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------------------------

def _vector(mat, name, default, x, y):
    e = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, x, y)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", unreal.LinearColor(*default))
    return e


def _scalar(mat, name, default, x, y):
    e = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, x, y)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", default)
    return e


def _multiply(mat, a, b, x, y):
    e = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionMultiply, x, y)
    unreal.MaterialEditingLibrary.connect_material_expressions(a, "", e, "A")
    unreal.MaterialEditingLibrary.connect_material_expressions(b, "", e, "B")
    return e


def _make_material(name, kind):
    path = MAT_DIR + "/" + name
    if _on_disk(path):
        return
    mel = unreal.MaterialEditingLibrary
    mp = unreal.MaterialProperty
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    if mat is None:
        unreal.log_error("[Quizmos] could not create " + path)
        return
    mat.set_editor_property("used_with_instanced_static_meshes", True)

    if kind == "lit":
        mel.connect_material_property(_vector(mat, "Color", (0.8, 0.8, 0.8, 1.0), -500, -250), "", mp.MP_BASE_COLOR)
        mel.connect_material_property(_scalar(mat, "Metallic", 0.0, -500, -50), "", mp.MP_METALLIC)
        mel.connect_material_property(_scalar(mat, "Roughness", 0.6, -500, 50), "", mp.MP_ROUGHNESS)
        mel.connect_material_property(_vector(mat, "Emissive", (0.0, 0.0, 0.0, 1.0), -500, 200), "", mp.MP_EMISSIVE_COLOR)
    elif kind == "glow":
        mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
        color = _vector(mat, "Color", (1.0, 1.0, 1.0, 1.0), -600, -100)
        intensity = _scalar(mat, "Intensity", 4.0, -600, 100)
        mel.connect_material_property(_multiply(mat, color, intensity, -300, 0), "", mp.MP_EMISSIVE_COLOR)
    elif kind == "glass":
        mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        mat.set_editor_property("two_sided", True)
        try:
            mat.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE)
        except Exception:  # property name differs between engine versions - the default works too
            pass
        color = _vector(mat, "Color", (0.5, 0.8, 1.0, 1.0), -600, -200)
        mel.connect_material_property(color, "", mp.MP_BASE_COLOR)
        glow = _scalar(mat, "Glow", 0.6, -600, 0)
        mel.connect_material_property(_multiply(mat, color, glow, -300, 0), "", mp.MP_EMISSIVE_COLOR)
        mel.connect_material_property(_scalar(mat, "Opacity", 0.35, -600, 150), "", mp.MP_OPACITY)
        mel.connect_material_property(_scalar(mat, "Roughness", 0.1, -600, 250), "", mp.MP_ROUGHNESS)

    mel.recompile_material(mat)
    unreal.EditorAssetLibrary.save_asset(path)
    _log("created material " + path)


# ---------------------------------------------------------------------------------------------
# Audio
# ---------------------------------------------------------------------------------------------

def _import_audio():
    src = os.path.join(_project_dir(), "RawAssets", "Audio")
    if not os.path.isdir(src):
        _log("no RawAssets/Audio folder - run Tools/make_sounds.py to create the sounds")
        return
    tasks = []
    for file_name in sorted(os.listdir(src)):
        if not file_name.lower().endswith(".wav"):
            continue
        name = os.path.splitext(file_name)[0]
        if _on_disk(AUDIO_DIR + "/" + name):
            continue
        task = unreal.AssetImportTask()
        task.set_editor_property("filename", os.path.join(src, file_name))
        task.set_editor_property("destination_path", AUDIO_DIR)
        task.set_editor_property("destination_name", name)
        task.set_editor_property("automated", True)
        task.set_editor_property("replace_existing", True)
        task.set_editor_property("save", True)
        tasks.append(task)
    if tasks:
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
        _log("imported %d sounds" % len(tasks))

    music = AUDIO_DIR + "/MUS_Space"
    if unreal.EditorAssetLibrary.does_asset_exist(music):
        wave = unreal.EditorAssetLibrary.load_asset(music)
        if wave is not None and not wave.get_editor_property("looping"):
            wave.set_editor_property("looping", True)
            unreal.EditorAssetLibrary.save_asset(music)
            _log("music set to loop")


# ---------------------------------------------------------------------------------------------
# Map
# ---------------------------------------------------------------------------------------------

def _ensure_map():
    if _on_disk(MAP_PATH, ".umap"):
        return
    level_editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if level_editor.new_level(MAP_PATH):
        level_editor.save_current_level()
        _log("created the map " + MAP_PATH + " - press Play to start Quizmos")
    else:
        unreal.log_error("[Quizmos] could not create " + MAP_PATH)


def setup():
    for name, kind in (("M_QZ_Lit", "lit"), ("M_QZ_Glow", "glow"), ("M_QZ_Glass", "glass")):
        try:
            _make_material(name, kind)
        except Exception as exc:
            unreal.log_error("[Quizmos] material %s failed: %s" % (name, exc))
    try:
        _import_audio()
    except Exception as exc:
        unreal.log_error("[Quizmos] audio import failed: %s" % exc)
    try:
        _ensure_map()
    except Exception as exc:
        unreal.log_error("[Quizmos] map setup failed: %s" % exc)


def _tick(delta_seconds):
    global _handle
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    if registry.is_loading_assets():
        return  # wait until the asset registry has scanned the project
    unreal.unregister_slate_post_tick_callback(_handle)
    _handle = None
    setup()


_handle = unreal.register_slate_post_tick_callback(_tick)
