import unreal
import os

# Run from Unreal Editor: Tools > Execute Python Script.
# This creates a real .umap asset in the project. The native GameMode spawns
# AAccraStreetsPreviewWorld at runtime; this script places the PlayerStart.


# Import the real high-detail player meshes staged in Content/Characters.
# Import is idempotent: existing assets are reused, missing assets are imported.
CHARACTER_DIR = "/Game/Accra/Characters"
unreal.EditorAssetLibrary.make_directory(CHARACTER_DIR)
source_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "Content", "Characters"))
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
shared_skeleton = None
existing_streetwear = unreal.load_asset(CHARACTER_DIR + "/Accra_Player_Streetwear_High")
if existing_streetwear:
    shared_skeleton = existing_streetwear.get_editor_property("skeleton")
for filename in (
    "Accra_Player_Streetwear_High.fbx",
    "Accra_Player_Campus_High.fbx",
    "Accra_Player_Workshop_High.fbx",
    "Accra_Player_Football_High.fbx",
):
    asset_name = os.path.splitext(filename)[0]
    asset_path = CHARACTER_DIR + "/" + asset_name
    if unreal.EditorAssetLibrary.does_asset_exist(asset_path):
        continue
    source_path = os.path.join(source_dir, filename)
    if not os.path.isfile(source_path):
        raise RuntimeError("Missing staged player FBX: " + source_path)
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
    if not unreal.EditorAssetLibrary.does_asset_exist(asset_path):
        raise RuntimeError("Unreal failed to import skeletal mesh: " + asset_path)
    imported_mesh = unreal.load_asset(asset_path)
    if imported_mesh and not shared_skeleton:
        shared_skeleton = imported_mesh.get_editor_property("skeleton")
    unreal.log("Imported native avatar mesh: " + asset_path)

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

unreal.log("Accra Streets native preview map created: " + MAP_PATH)
unreal.log("Imported high-detail player presets and generated the coastal street map. Press Play.")
