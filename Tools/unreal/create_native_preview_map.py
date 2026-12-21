import unreal

# Run from Unreal Editor: Tools > Execute Python Script.
# This creates a real .umap asset in the project. The native GameMode spawns
# AAccraStreetsPreviewWorld at runtime; this script places the PlayerStart.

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
unreal.log("Press Play. The C++ GameMode builds the coastal street block at runtime.")
