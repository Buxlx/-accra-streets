"""Import the exported Unreal interchange FBX in a clean Blender process.
Checks that animations, skeleton, weighted meshes and embedded textures survive
an actual FBX round-trip rather than only checking names in the binary file.
"""
import bpy
import addon_utils
import os
import sys
import json

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not args:
    raise RuntimeError("Pass the FBX file path after --")
fbx_path = os.path.abspath(args[0])
rig_metadata_path = os.path.join(os.path.dirname(fbx_path), "TIDEMARK_MPFb_Rig.json")
if not os.path.isfile(rig_metadata_path):
    raise RuntimeError("Source rig metadata missing: " + rig_metadata_path)
with open(rig_metadata_path, "r", encoding="utf-8") as metadata_file:
    rig_metadata = json.load(metadata_file)
expected_deform_bones = set(rig_metadata.get("deform_bones", []))
if rig_metadata.get("total_bones", 0) < 50 or len(expected_deform_bones) < 30:
    raise RuntimeError("Source MPFB rig metadata is incomplete: " + repr(rig_metadata))
if not os.path.isfile(fbx_path):
    raise RuntimeError("FBX file does not exist: " + fbx_path)

bpy.ops.wm.read_factory_settings(use_empty=True)
try:
    if not hasattr(bpy.ops.import_scene, "fbx"):
        addon_utils.enable("io_scene_fbx", default_set=False)
    if not hasattr(bpy.ops.import_scene, "fbx"):
        raise RuntimeError("Blender FBX importer is unavailable")
except Exception as exc:
    raise RuntimeError("Could not enable Blender's FBX importer") from exc

bpy.ops.import_scene.fbx(
    filepath=fbx_path,
    use_anim=True,
    use_custom_props=True,
    # Preserve real terminal deform bones (head, distal fingers, feet).
    # Ignoring leaf bones here would falsely report a broken source skeleton.
    ignore_leaf_bones=False,
    automatic_bone_orientation=False,
    force_connect_children=False
)

armatures = [obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE"]
if not armatures:
    raise RuntimeError("FBX round-trip imported no armature")
rig = max(armatures, key=lambda obj: len(obj.data.bones))
bone_count = len(rig.data.bones)
imported_bones = {bone.name for bone in rig.data.bones}
missing_deform_bones = sorted(expected_deform_bones - imported_bones)
if missing_deform_bones:
    raise RuntimeError(
        "FBX round-trip lost source deform bones: " + repr(missing_deform_bones)
    )
if bone_count < len(expected_deform_bones):
    raise RuntimeError(
        "FBX round-trip contains fewer bones than the source deform set: "
        + str(bone_count) + " < " + str(len(expected_deform_bones))
    )

mesh_objects = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
weighted_meshes = []
for obj in mesh_objects:
    has_armature = any(
        modifier.type == "ARMATURE" and modifier.object is not None
        for modifier in obj.modifiers
    )
    if has_armature and obj.vertex_groups:
        weighted_meshes.append(obj)
if len(weighted_meshes) < 18:
    raise RuntimeError("FBX round-trip did not preserve enough weighted meshes: " + str(len(weighted_meshes)))

required_clips = (
    "TIDEMARK_Idle",
    "TIDEMARK_Walk",
    "TIDEMARK_Run",
    "TIDEMARK_JumpStart",
    "TIDEMARK_JumpAir",
    "TIDEMARK_JumpLand",
)
action_names = [action.name for action in bpy.data.actions]
missing_clips = [name for name in required_clips if not any(name in found for found in action_names)]
if missing_clips:
    raise RuntimeError("FBX round-trip animation takes are missing: " + repr(missing_clips))

images = list(bpy.data.images)
image_names = [image.name for image in images]
print("FBX_ROUNDTRIP_IMAGE_DIAGNOSTICS", [
    {"name": image.name, "filepath": image.filepath, "source": image.source,
     "packed": image.packed_file is not None, "size": list(image.size)}
    for image in images
])
print("FBX_ROUNDTRIP_MATERIAL_DIAGNOSTICS", [
    {"name": material.name, "images": [
        {"image": node.image.name, "filepath": node.image.filepath}
        for node in material.node_tree.nodes
        if node.type == "TEX_IMAGE" and node.image
    ]}
    for material in bpy.data.materials if material.use_nodes and "TIDEMARK_" in material.name
])
required_embedded_maps = (
    "TIDEMARK_RustRed_Repair_Webbing_BaseColour",
    "TIDEMARK_Oxidised_Copper_Stitch_BaseColour",
    "TIDEMARK_StormCharcoal_Boot_Leather_BaseColour",
    "TIDEMARK_SaltWorn_Indigo_BaseColour",
    "TIDEMARK_SeaGlass_Clasp_BaseColour",
    "TIDEMARK_Rubber_SaltSole_BaseColour",
    "TIDEMARK_FishermanKnit_StormCharcoal_BaseColour",
    "TIDEMARK_Charcoal_Hair_BaseColour",
    "TIDEMARK_SaltStitch_Thread_BaseColour",
)
fbm_directory = os.path.splitext(fbx_path)[0] + ".fbm"
companion_map_files = [
    os.path.join(fbm_directory, name + ".png")
    for name in required_embedded_maps
]
missing_companion_files = [path for path in companion_map_files if not os.path.isfile(path)]
if missing_companion_files:
    raise RuntimeError(
        "FBX companion media folder is incomplete: " + repr(missing_companion_files)
    )
missing_maps = [name for name in required_embedded_maps if not any(name in found for found in image_names)]
if missing_maps:
    raise RuntimeError("FBX round-trip embedded texture maps are missing: " + repr(missing_maps))

available_images = [
    image for image in images
    if image.packed_file is not None
    or (
        image.filepath
        and os.path.isfile(bpy.path.abspath(image.filepath))
    )
]
if len(available_images) < 8:
    raise RuntimeError(
        "FBX round-trip could not resolve enough embedded/companion texture images: "
        + str(len(available_images)) + " available of " + str(len(images))
    )

linked_materials = []
for material in bpy.data.materials:
    if not material.use_nodes or "TIDEMARK_" not in material.name:
        continue
    nodes = material.node_tree.nodes
    principled = next((node for node in nodes if node.type == "BSDF_PRINCIPLED"), None)
    if not principled:
        continue
    color_input = principled.inputs.get("Base Color")
    connected = color_input and any(link.from_node.type == "TEX_IMAGE" for link in color_input.links)
    if connected:
        linked_materials.append(material.name)

required_textured_materials = (
    "TIDEMARK_FishermanKnit_StormCharcoal",
    "TIDEMARK_RustRed_Repair_Webbing",
    "TIDEMARK_StormCharcoal_Boot_Leather",
)
missing_textured_materials = [
    name for name in required_textured_materials
    if not any(name in linked for linked in linked_materials)
]
if missing_textured_materials:
    raise RuntimeError("FBX round-trip materials lost their linked base-colour images: " + repr(missing_textured_materials))

print("PASS FBX round-trip", {
    "file_mb": round(os.path.getsize(fbx_path) / 1048576, 2),
    "source_rig_total_bones": rig_metadata.get("total_bones"),
    "source_deform_bones": len(expected_deform_bones),
    "imported_rig_bones": bone_count,
    "missing_deform_bones": missing_deform_bones,
    "mesh_objects": len(mesh_objects),
    "weighted_mesh_objects": len(weighted_meshes),
    "animation_actions": action_names,
    "image_count": len(images),
    "available_embedded_or_companion_image_count": len(available_images),
    "embedded_tidemark_maps": required_embedded_maps,
    "textured_tidemark_materials": linked_materials,
})
