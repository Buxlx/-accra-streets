import unreal
import os
import sys
import importlib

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
else:
    if not unreal.EditorLevelLibrary.new_level(MAP_PATH):
        raise RuntimeError("Could not create " + MAP_PATH)

# Never wipe a user's level. Reuse the existing generated spawn if present.
player_start = next(
    (
        actor for actor in unreal.EditorLevelLibrary.get_all_level_actors()
        if actor.is_a(unreal.PlayerStart)
        and actor.get_actor_label() == "Accra Streets - Player Spawn"
    ),
    None
)
if not player_start:
    player_start = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.PlayerStart,
        unreal.Vector(0.0, -520.0, 190.0),
        unreal.Rotator(0.0, 0.0, 0.0)
    )
    if not player_start:
        raise RuntimeError("Failed to place PlayerStart")
    player_start.set_actor_label("Accra Streets - Player Spawn")

# NPCs use AI MoveTo, which requires a navigation mesh. Keep one reusable bounds
# volume over the whole preview district; the world geometry is spawned at runtime.
nav_bounds = next(
    (
        actor for actor in unreal.EditorLevelLibrary.get_all_level_actors()
        if actor.is_a(unreal.NavMeshBoundsVolume)
        and actor.get_actor_label() == "Accra Streets - NPC Navigation Bounds"
    ),
    None
)
if not nav_bounds:
    nav_bounds = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.NavMeshBoundsVolume,
        unreal.Vector(0.0, 0.0, 300.0),
        unreal.Rotator(0.0, 0.0, 0.0)
    )
    if not nav_bounds:
        raise RuntimeError("Failed to place NPC NavMeshBoundsVolume")
    nav_bounds.set_actor_label("Accra Streets - NPC Navigation Bounds")
nav_bounds.set_actor_scale3d(unreal.Vector(60.0, 40.0, 10.0))

unreal.EditorLevelLibrary.save_current_level()
unreal.log("[Accra Streets] Native map saved: " + MAP_PATH)

# Import player presets after the map is safely saved. The C++ character has
# a procedural fallback body, so an FBX import problem is a warning, not a
# reason to leave the user with no playable level.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CHARACTER_DIR = "/Game/Accra/Characters"
unreal.EditorAssetLibrary.make_directory(CHARACTER_DIR)
source_dir = os.path.join(ROOT, "Content", "Characters")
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

# Import the shared in-place humanoid locomotion takes onto the Streetwear skeleton.
ANIMATION_DIR = "/Game/Accra/Animations/Locomotion"
unreal.EditorAssetLibrary.make_directory(ANIMATION_DIR)
animation_source = os.path.join(source_dir, "Accra_Player_Streetwear_High.fbx")
if shared_skeleton and os.path.isfile(animation_source):
    try:
        def list_locomotion_assets():
            found = {}
            for object_path in unreal.EditorAssetLibrary.list_assets(ANIMATION_DIR, recursive=True, include_folder=False):
                asset = unreal.load_asset(object_path)
                if not asset or asset.get_class().get_name() not in ("AnimSequence", "AnimSequenceBase"):
                    continue
                asset_name = asset.get_name().lower()
                for clip in ("idle", "walk", "run"):
                    if clip in asset_name and clip not in found:
                        found[clip] = asset.get_path_name()
            return found

        clips = list_locomotion_assets()
        if not all(key in clips for key in ("idle", "walk", "run")):
            animation_task = unreal.AssetImportTask()
            animation_task.filename = animation_source
            animation_task.destination_path = ANIMATION_DIR
            animation_task.destination_name = "Accra_Human_Locomotion"
            animation_task.automated = True
            animation_task.replace_existing = False
            animation_task.save = True

            animation_options = unreal.FbxImportUI()
            animation_options.import_mesh = False
            animation_options.import_as_skeletal = True
            animation_options.import_animations = True
            animation_options.skeleton = shared_skeleton
            animation_options.import_materials = False
            animation_options.import_textures = False
            animation_task.options = animation_options
            asset_tools.import_asset_tasks([animation_task])
            clips = list_locomotion_assets()

        if all(key in clips for key in ("idle", "walk", "run")):
            config_path = os.path.join(ROOT, "Config", "DefaultGame.ini")
            section = "AccraStreets.Locomotion"
            existing_config = ""
            if os.path.isfile(config_path):
                with open(config_path, "r", encoding="utf-8") as config_file:
                    existing_config = config_file.read()

            kept_lines = []
            skipping_section = False
            for line in existing_config.splitlines():
                stripped = line.strip()
                if stripped.startswith("[") and stripped.endswith("]"):
                    skipping_section = stripped == "[" + section + "]"
                if not skipping_section:
                    kept_lines.append(line)

            kept_lines.extend([
                "",
                "[" + section + "]",
                "IdleSequence=" + clips["idle"],
                "WalkSequence=" + clips["walk"],
                "RunSequence=" + clips["run"],
            ])
            with open(config_path, "w", encoding="utf-8") as config_file:
                config_file.write("\n".join(kept_lines).rstrip() + "\n")
            unreal.log("[Accra Streets] Imported and registered idle, walk and run animation sequences.")
        else:
            unreal.log_warning("[Accra Streets] FBX import did not expose all named locomotion takes: " + str(sorted(clips.keys())))
    except Exception as exc:
        unreal.log_warning("[Accra Streets] Locomotion import failed; existing procedural fallback remains active: " + str(exc))
else:
    unreal.log_warning("[Accra Streets] Shared avatar skeleton or Streetwear FBX missing; procedural fallback remains active.")

# Prefer the free CC0 KinemIQ motion library when the full UE IK-retarget pass
# succeeds. The previous Ara3D sequences remain registered as a safe fallback.
if shared_skeleton:
    try:
        unreal.log("[Accra Streets] Testing KinemIQ CC0 animations against the Streetwear skeleton.")
        script_dir = os.path.dirname(os.path.abspath(__file__))
        if script_dir not in sys.path:
            sys.path.insert(0, script_dir)
        import import_kinemiq_animations
        importlib.reload(import_kinemiq_animations)
        import_kinemiq_animations.import_and_retarget(ROOT, shared_skeleton)
    except Exception as exc:
        unreal.log_warning("[Accra Streets] KinemIQ pilot skipped; keeping the previous locomotion set: " + str(exc))

# Import and place the six-style residential architecture kit when the generated FBX is present.
ARCH_DIR = "/Game/Accra/Architecture"
unreal.EditorAssetLibrary.make_directory(ARCH_DIR)
architecture_source = os.path.join(ROOT, "Content", "Architecture", "Accra_Residential_Architecture.fbx")
architecture_path = ARCH_DIR + "/Accra_Residential_Architecture"
if os.path.isfile(architecture_source):
    architecture_mesh = unreal.load_asset(architecture_path)
    if not architecture_mesh:
        try:
            task = unreal.AssetImportTask()
            task.filename = architecture_source
            task.destination_path = ARCH_DIR
            task.destination_name = "Accra_Residential_Architecture"
            task.automated = True
            task.replace_existing = False
            task.save = True
            options = unreal.FbxImportUI()
            options.import_mesh = True
            options.import_as_skeletal = False
            options.import_animations = False
            options.import_materials = True
            options.import_textures = True
            try:
                options.set_editor_property("import_collision", True)
            except Exception:
                pass
            try:
                static_data = options.get_editor_property("static_mesh_import_data")
                static_data.set_editor_property("combine_meshes", True)
                static_data.set_editor_property("generate_lightmap_u_vs", True)
            except Exception as exc:
                unreal.log_warning("[Accra Streets] Static mesh import defaults retained: " + str(exc))
            task.options = options
            asset_tools.import_asset_tasks([task])
            architecture_mesh = unreal.load_asset(architecture_path)
        except Exception as exc:
            unreal.log_warning("[Accra Streets] Residential architecture FBX import failed: " + str(exc))
    if architecture_mesh:
        try:
            nanite_settings = architecture_mesh.get_editor_property("nanite_settings")
            nanite_settings.set_editor_property("enabled", True)
            architecture_mesh.set_editor_property("nanite_settings", nanite_settings)
            unreal.EditorAssetLibrary.save_asset(architecture_path)
            unreal.log("[Accra Streets] Enabled Nanite on the residential architecture static mesh.")
        except Exception as exc:
            unreal.log_warning("[Accra Streets] Nanite import setting unavailable on this mesh/version; retain standard static-mesh rendering: " + str(exc))
        already_placed = any(
            actor.get_actor_label() == "Accra Streets - Six Residential Architecture Styles"
            for actor in unreal.EditorLevelLibrary.get_all_level_actors()
        )
        if not already_placed:
            actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
                unreal.StaticMeshActor,
                unreal.Vector(7000.0, 2500.0, 0.0),
                unreal.Rotator(0.0, 0.0, 0.0)
            )
            if actor:
                component = actor.get_component_by_class(unreal.StaticMeshComponent)
                if component:
                    component.set_static_mesh(architecture_mesh)
                    component.set_collision_profile_name("BlockAll")
                    component.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
                    component.set_cast_shadow(True)
                actor.set_actor_label("Accra Streets - Six Residential Architecture Styles")
                unreal.log("[Accra Streets] Placed the six-style residential architecture kit in the native preview.")
    else:
        unreal.log_warning("[Accra Streets] Residential architecture asset is not yet imported.")
else:
    unreal.log_warning("[Accra Streets] Residential architecture FBX not present yet; rerun setup after the asset-generation workflow publishes it.")

unreal.EditorLevelLibrary.save_current_level()
unreal.log("[Accra Streets] SETUP COMPLETE. Open /Game/Accra/Maps/L_AccraCoastalPreview and press Play.")
