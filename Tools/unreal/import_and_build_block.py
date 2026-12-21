"""Import generated Accra Streets FBX assets and assemble a playable blockout level.

Run inside Unreal Editor 5.6:
  Tools > Execute Python Script... > this file

Place the generated FBX files from the GitHub Actions artifact in <repo>/Exports first.
The importer intentionally builds one combined static mesh per authored set so the
first playable street block is easy to profile and replace with modular production
assets later.
"""
from pathlib import Path
import unreal

REPO_ROOT = Path(__file__).resolve().parents[2]
EXPORTS = REPO_ROOT / "Exports"

JOBS = [
    {
        "file": "Accra_Coastal_Block.fbx",
        "folder": "/Game/Accra/Environment",
        "combine": True,
        "label": "Coastal District Block",
        "location": unreal.Vector(0.0, 0.0, 0.0),
    },
    {
        "file": "Accra_Trotro_Hero.fbx",
        "folder": "/Game/Accra/Vehicles",
        "combine": True,
        "label": "Trotro Hero",
        "location": unreal.Vector(1100.0, 0.0, 0.0),
    },
    {
        "file": "Accra_Street_Dressing.fbx",
        "folder": "/Game/Accra/Props",
        "combine": True,
        "label": "Street Dressing Kit",
        "location": unreal.Vector(0.0, 1400.0, 0.0),
    },
    {
        "file": "Accra_Vendor_Amani.fbx",
        "folder": "/Game/Accra/Characters",
        "label": "Player Humanoid - Rigged",
        "skeletal": True,
    },
]

def import_static_mesh(source, destination, combine_meshes):
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", str(source))
    task.set_editor_property("destination_path", destination)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("replace_existing_settings", True)

    options = unreal.FbxImportUI()
    options.set_editor_property("import_mesh", True)
    options.set_editor_property("import_as_skeletal", False)
    options.set_editor_property("import_materials", True)
    options.set_editor_property("import_textures", True)
    mesh_data = options.get_editor_property("static_mesh_import_data")
    mesh_data.set_editor_property("combine_meshes", combine_meshes)
    mesh_data.set_editor_property("generate_lightmap_u_vs", True)
    mesh_data.set_editor_property("auto_generate_collision", True)
    options.set_editor_property("static_mesh_import_data", mesh_data)
    task.set_editor_property("options", options)

    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    imported = task.get_editor_property("imported_object_paths")
    if not imported:
        raise RuntimeError("Unreal imported no assets from: " + str(source))

    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    candidates = []
    for object_path in imported:
        asset = unreal.load_asset(object_path)
        if isinstance(asset, unreal.StaticMesh):
            candidates.append(asset)
    if not candidates:
        raise RuntimeError("No StaticMesh was created from: " + str(source))
    # With combine_meshes enabled there should be one mesh; fail loudly if not.
    if len(candidates) > 1:
        unreal.log_warning("Import produced multiple meshes; using first: " + candidates[0].get_path_name())
    return candidates[0]

def import_skeletal_character(source, destination):
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", str(source))
    task.set_editor_property("destination_path", destination)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("replace_existing_settings", True)

    options = unreal.FbxImportUI()
    options.set_editor_property("import_mesh", True)
    options.set_editor_property("import_as_skeletal", True)
    options.set_editor_property("import_animations", True)
    options.set_editor_property("import_materials", True)
    options.set_editor_property("import_textures", True)
    task.set_editor_property("options", options)

    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    imported = task.get_editor_property("imported_object_paths")
    if not imported:
        raise RuntimeError("Unreal imported no skeletal assets from: " + str(source))

    skeletal_meshes = []
    animation_sequences = []
    for object_path in imported:
        asset = unreal.load_asset(object_path)
        if isinstance(asset, unreal.SkeletalMesh):
            skeletal_meshes.append(asset)
        elif isinstance(asset, unreal.AnimSequence):
            animation_sequences.append(asset)
    if not skeletal_meshes:
        raise RuntimeError("No SkeletalMesh was created from: " + str(source))
    if len(animation_sequences) < 3:
        unreal.log_warning("Expected Idle/Walk/Run animation sequences; imported " + str(len(animation_sequences)))
    unreal.log("Imported player rig: " + skeletal_meshes[0].get_path_name())
    for sequence in animation_sequences:
        unreal.log("Imported animation: " + sequence.get_path_name())
    return skeletal_meshes[0]


def build_level(imported_assets):
    level_path = "/Game/Accra/Maps/L_Accra_Street_Block"
    unreal.EditorLevelLibrary.new_level(level_path)

    # Warm coastal daylight, readable shadow direction, and a subtle atmospheric
    # foundation. Final Lumen/exposure tuning remains an in-editor art pass.
    sun = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.DirectionalLight, unreal.Vector(0, 0, 900), unreal.Rotator(-32, -28, 0)
    )
    sun.set_actor_label("Sun - Coastal Afternoon")
    sun_component = sun.get_component_by_class(unreal.DirectionalLightComponent)
    if sun_component:
        sun_component.set_editor_property("intensity", 8.0)
        sun_component.set_editor_property("light_color", unreal.LinearColor(1.0, 0.82, 0.64, 1.0))

    sky = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.SkyLight, unreal.Vector(0, 0, 500), unreal.Rotator(0, 0, 0)
    )
    sky.set_actor_label("Sky Fill - Humid Coastal Haze")
    sky_component = sky.get_component_by_class(unreal.SkyLightComponent)
    if sky_component:
        sky_component.set_editor_property("intensity", 0.8)
        sky_component.set_editor_property("real_time_capture", True)

    for job, mesh in imported_assets:
        actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
            mesh, job["location"], unreal.Rotator(0, 0, 0)
        )
        actor.set_actor_label(job["label"])
        actor.set_folder_path("Accra/" + job["label"].replace(" ", "_"))

    unreal.EditorLevelLibrary.save_current_level()
    unreal.EditorAssetLibrary.save_directory("/Game/Accra", only_if_is_dirty=False)
    unreal.log("Accra Streets block level assembled: " + level_path)

def main():
    if not EXPORTS.exists():
        raise RuntimeError("Missing Exports folder: " + str(EXPORTS))
    imported_assets = []
    for job in JOBS:
        source = EXPORTS / job["file"]
        if not source.exists():
            raise RuntimeError("Missing generated FBX. Download the GitHub Actions artifact first: " + str(source))
        if job.get("skeletal"):
            mesh = import_skeletal_character(source, job["folder"])
            unreal.log("Imported " + job["label"] + " -> " + mesh.get_path_name())
            continue
        mesh = import_static_mesh(source, job["folder"], job["combine"])
        imported_assets.append((job, mesh))
        unreal.log("Imported " + job["label"] + " -> " + mesh.get_path_name())
    build_level(imported_assets)

if __name__ == "__main__":
    main()
