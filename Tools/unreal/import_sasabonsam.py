"""Import Accra_Sasabonsam.fbx as a UE5.8 skeletal mesh and its animation takes.
Run from Unreal Editor > Tools > Execute Python Script.
"""
import os, unreal
source=os.path.join(unreal.Paths.project_dir(),"Content","Creatures","Accra_Sasabonsam.fbx")
if not os.path.isfile(source): raise RuntimeError("Missing FBX: "+source)
folder="/Game/Accra/Creatures"
task=unreal.AssetImportTask()
task.filename=source; task.destination_path=folder; task.destination_name="SK_Sasabonsam"
task.automated=True; task.replace_existing=True; task.save=True
opts=unreal.FbxImportUI()
opts.import_mesh=True; opts.import_as_skeletal=True; opts.import_animations=True
opts.import_materials=True; opts.import_textures=True
opts.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH
opts.original_import_type=unreal.FBXImportType.FBXIT_SKELETAL_MESH
opts.automated_import_should_detect_type=False; opts.create_physics_asset=True
opts.skeletal_mesh_import_data.convert_scene=True
opts.skeletal_mesh_import_data.convert_scene_unit=True
task.options=opts
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
asset_path=folder+"/SK_Sasabonsam"
mesh=unreal.EditorAssetLibrary.load_asset(asset_path)
if not mesh: raise RuntimeError("Skeletal mesh not found after import: "+asset_path)
unreal.EditorAssetLibrary.save_asset(asset_path)
unreal.log("PASS: imported "+asset_path)
unreal.log("Review bounds, skeleton, Physics Asset, materials and animation takes before packaging.")
