import unreal
import os

# UE 5.8 first-run bootstrap.
# Create and save the map BEFORE optional FBX imports, so a missing or
# incompatible avatar file cannot prevent the native greybox from opening.

MAP_DIR = "/Game/Accra/Maps"
MAP_PATH = MAP_DIR + "/L_AccraCoastalPreview"

unreal.EditorAssetLibrary.make_directory("/Game/Accra")
unreal.EditorAssetLibrary.make_directory(MAP_DIR)

if unreal.EditorAssetLibrary.does_asset_exist(MAP_PATH):
    if not unreal.EditorLevelLibrary.load_level(MAP_PATH):
        raise RuntimeError("Could not open existing map " + MAP_PATH)
    for actor in unreal.EditorLevelLibrary.get_all_level_actors():
        if not actor.is_a(unreal.WorldSettings):
            unreal.EditorLevelLibrary.destroy_actor(actor)
else:
    if not unreal.EditorLevelLibrary.new_level(MAP_PATH):
        raise RuntimeError("Could not create " + MAP_PATH)

player_start = unreal.EditorLevelLibrary.spawn_actor_from_class(
    unreal.PlayerStart,
    unreal.Vector(0.0, -520.0, 190.0),
    unreal.Rotator(0.0, 0.0, 0.0)
)
if not player_start:
    raise RuntimeError("Failed to place PlayerStart")

player_start.set_actor_label("Accra Streets - Player Spawn")
unreal.EditorLevelLibrary.save_current_level()
unreal.log("[Accra Streets] Native map saved: " + MAP_PATH)

# Import player presets after the map is safely saved. The C++ character has
# a procedural fallback body, so an FBX import problem is a warning, not a
# reason to leave the user with no playable level.
CHARACTER_DIR = "/Game/Accra/Characters"
unreal.EditorAssetLibrary.make_directory(CHARACTER_DIR)
source_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "Content", "Characters"))
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
shared_skeleton = None
existing_streetwear = unreal.load_asset(CHARACTER_DIR + "/Accra_Player_Streetwear_High")
if existing_streetwear:
    try:
        shared_skeleton = existing_streetwear.get_editor_property("skeleton")
    except Exception as exc:
        unreal.log_warning("[Accra Streets] Could not reuse Streetwear skeleton: " + str(exc))

for filename in (
    "Accra_Player_Streetwear_High.fbx",
    "Accra_Player_Campus_High.fbx",
    "Accra_Player_Workshop_High.fbx",
    "Accra_Player_Football_High.fbx",
):
    asset_name = os.path.splitext(filename)[0]
    asset_path = CHARACTER_DIR + "/" + asset_name
    if unreal.EditorAssetLibrary.does_asset_exist(asset_path):
        unreal.log("[Accra Streets] Avatar already imported: " + asset_path)
        continue

    source_path = os.path.join(source_dir, filename)
    if not os.path.isfile(source_path):
        unreal.log_warning("[Accra Streets] Optional avatar source missing: " + source_path)
        continue

    try:
        task = unreal.AssetImportTask()
        task.filename = source_path
        task.destination_path = CHARACTER_DIR
        task.destination_name = asset_name
        task.automated = True
        task.replace_existing = False
        task.save = True

        options = unreal.FbxImportUI()
        options.import_mesh = True
        options.import_as_skeletal = True
        if shared_skeleton:
            options.skeleton = shared_skeleton
        options.import_animations = False
        options.import_materials = True
        options.import_textures = True
        options.create_physics_asset = False
        task.options = options
        asset_tools.import_asset_tasks([task])

        imported_mesh = unreal.load_asset(asset_path)
        if not imported_mesh:
            unreal.log_warning("[Accra Streets] Avatar import did not produce an asset: " + asset_path)
            continue
        if not shared_skeleton:
            try:
                shared_skeleton = imported_mesh.get_editor_property("skeleton")
            except Exception:
                pass
        unreal.log("[Accra Streets] Imported avatar: " + asset_path)
    except Exception as exc:
        unreal.log_warning("[Accra Streets] Avatar import failed; procedural player remains available (" + filename + "): " + str(exc))

unreal.EditorLevelLibrary.save_current_level()
unreal.log("[Accra Streets] SETUP COMPLETE. Open /Game/Accra/Maps/L_AccraCoastalPreview and press Play.")
