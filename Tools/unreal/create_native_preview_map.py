import unreal

# Run from Unreal Editor: Tools > Execute Python Script.
# This creates a real .umap asset in the project. The native GameMode spawns
# AAccraStreetsPreviewWorld at runtime; this script places the PlayerStart.

MAP_DIR = "/Game/Accra/Maps"
MAP_PATH = MAP_DIR + "/L_AccraCoastalPreview"

unreal.EditorAssetLibrary.make_directory("/Game/Accra")
unreal.EditorAssetLibrary.make_directory(MAP_DIR)

if unreal.EditorAssetLibrary.does_asset_exist(MAP_PATH):
    unreal.log_warning("Accra coastal preview map already exists; replacing its level contents.")
    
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

# Persist this map as both the editor startup and standalone game map.
config = unreal.ConfigParser()
config.read("Config/DefaultEngine.ini")
section = "/Script/EngineSettings.GameMapsSettings"
config.set(section, "EditorStartupMap", MAP_PATH)
config.set(section, "GameDefaultMap", MAP_PATH)
config.write("Config/DefaultEngine.ini")

unreal.log("ACCra Streets native preview map created: " + MAP_PATH)
unreal.log("Press Play. The C++ GameMode builds the coastal street block at runtime.")
