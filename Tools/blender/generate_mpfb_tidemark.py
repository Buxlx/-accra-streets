"""Experimental TIDEMARK human pipeline using the official MPFB 2 extension.
This stays isolated from shipped player GLBs until rig, animation and runtime checks pass.
Run inside Blender 4.5+: blender -b --python-exit-code 1 --python Tools/blender/generate_mpfb_tidemark.py
"""
import bpy
import os
import sys
import importlib
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "Exports", "Experimental", "TIDEMARK-MPFB")
os.makedirs(OUT, exist_ok=True)

# MPFB is a Blender extension, not a legacy top-level "mpfb" package. Enable and
# import it by its extension module name so bpy.utils.extension_path_user works.
MPFB_MODULE = os.environ.get("MPFB_MODULE", "bl_ext.user_default.mpfb")
import addon_utils
try:
    _default, _enabled = addon_utils.check(MPFB_MODULE)
    if not _enabled:
        addon_utils.enable(MPFB_MODULE, default_set=True, persistent=True)
    mpfb = importlib.import_module(MPFB_MODULE)
except Exception as exc:
    raise RuntimeError("Could not enable the installed MPFB extension: " + MPFB_MODULE) from exc

def dynamic_import(package_suffix, symbol):
    for module_name in tuple(sys.modules):
        if module_name.endswith(package_suffix):
            module = importlib.import_module(module_name)
            if hasattr(module, symbol):
                return getattr(module, symbol)
    raise RuntimeError("MPFB API unavailable: " + package_suffix + "." + symbol)

HumanService = dynamic_import("mpfb.services.humanservice", "HumanService")
HumanObjectProperties = dynamic_import("mpfb.entities.objectproperties", "HumanObjectProperties")
TargetService = dynamic_import("mpfb.services.targetservice", "TargetService")
AssetService = dynamic_import("mpfb.services.assetservice", "AssetService")
LocationService = dynamic_import("mpfb.services.locationservice", "LocationService")

# Install the official CC0 system pack into MPFB's private user-data root.
asset_pack = os.environ.get("MPFB_ASSET_PACK")
if not asset_pack or not os.path.isfile(asset_pack):
    raise RuntimeError("MPFB_ASSET_PACK must point to the downloaded MakeHuman system asset pack")
ok, error, was_fixed, details = AssetService.install_asset_pack_zip(
    asset_pack, LocationService.get_user_data(), "BLOCK"
)
if not ok:
    raise RuntimeError("MPFB system asset pack installation failed: " + str(error))
AssetService.update_all_asset_lists()

def require_asset(filename, subdir):
    path = AssetService.find_asset_absolute_path(filename, asset_subdir=subdir)
    if path is None:
        raise RuntimeError("Required MPFB asset is missing: " + subdir + "/" + filename)
    return path

# Build one deliberate Accra coastal-repair worker archetype as a quality gate.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
human = HumanService.create_human()
human.name = "TIDEMARK_CoastalRepair_Human"
for key, value in {
    "african": 0.98, "asian": 0.01, "caucasian": 0.01,
    "gender": 0.12, "age": 0.24, "muscle": 0.54,
    "weight": 0.44, "height": 0.56, "proportions": 0.60,
}.items():
    HumanObjectProperties.set_value(key, value, entity_reference=human)
TargetService.reapply_macro_details(human)
bpy.context.view_layer.update()

skin_path = require_asset("young_african_male.mhmat", "skins")
HumanService.set_character_skin(skin_path, human, skin_type="GAMEENGINE")
rig = HumanService.add_builtin_rig(human, "game_engine")
if rig is None or rig.type != "ARMATURE":
    raise RuntimeError("MPFB did not create the game_engine armature")
rig.name = "TIDEMARK_CoastalRepair_GameRig"

# MPFB's own CC0 system assets supply real facial, hair and garment geometry.
asset_specs = [
    ("low-poly.mhclo", "eyes", "Eyes"),
    ("eyebrow001.mhclo", "eyebrows", "Eyebrows"),
    ("eyelashes01.mhclo", "eyelashes", "Eyelashes"),
    ("teeth_base.mhclo", "teeth", "Teeth"),
    ("tongue01.mhclo", "tongue", "Tongue"),
    ("afro01.mhclo", "hair", "Hair"),
    ("male_worksuit01.mhclo", "clothes", "Clothes"),
]
added_assets = {}
for filename, subdir, asset_type in asset_specs:
    asset_path = require_asset(filename, subdir)
    added_assets[asset_type] = HumanService.add_mhclo_asset(
        asset_path, human, asset_type=asset_type, material_type="GAMEENGINE"
    )

def pbr(name, color, roughness, metallic=0.0, noise_scale=95, bump_strength=0.12):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 3.2
    noise.inputs["Roughness"].default_value = 0.72
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.018
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

cloth = pbr("TIDEMARK_SaltWorn_Indigo", (0.026, 0.075, 0.086), 0.88, 0.0, 72, 0.19)
rust = pbr("TIDEMARK_Oxidised_Copper_Stitch", (0.36, 0.105, 0.055), 0.76, 0.24, 54, 0.13)
sea_glass = pbr("TIDEMARK_SeaGlass_Clasp", (0.12, 0.37, 0.31), 0.24, 0.16, 42, 0.055)
hair_material = pbr("TIDEMARK_Charcoal_Hair", (0.012, 0.009, 0.008), 0.74, 0.0, 105, 0.07)

garment = added_assets["Clothes"]
if garment is None or garment.type != "MESH":
    raise RuntimeError("The MPFB worksuit asset did not create a garment mesh")
if len(garment.data.materials) == 0:
    garment.data.materials.append(cloth)
else:
    for slot_index in range(len(garment.data.materials)):
        garment.data.materials[slot_index] = cloth
for polygon in garment.data.polygons:
    polygon.material_index = 0

hair = added_assets["Hair"]
if hair is None or hair.type != "MESH":
    raise RuntimeError("The MPFB afro hair asset did not create a mesh")
if len(hair.data.materials) == 0:
    hair.data.materials.append(hair_material)
else:
    for slot_index in range(len(hair.data.materials)):
        hair.data.materials[slot_index] = hair_material
for polygon in hair.data.polygons:
    polygon.material_index = 0

# TIDEMARK repair harness: a narrow, body-conforming salvage strap rather than a flat decal.
coords = [human.matrix_world @ vertex.co for vertex in human.data.vertices]
lo = Vector((min(v.x for v in coords), min(v.y for v in coords), min(v.z for v in coords)))
hi = Vector((max(v.x for v in coords), max(v.y for v in coords), max(v.z for v in coords)))
width = hi.x - lo.x
height = hi.z - lo.z
depth = hi.y - lo.y
if width <= 0 or height <= 0 or depth <= 0:
    raise RuntimeError("MPFB base mesh has invalid dimensions")

def front_surface_y(x, z):
    # The preview camera looks from -Y. Sample the actual body surface near each
    # harness point so the strap hugs the torso instead of floating in front.
    candidates = [
        v.y for v in coords
        if abs(v.x - x) <= width * 0.075 and abs(v.z - z) <= height * 0.032
    ]
    if not candidates:
        candidates = [v.y for v in coords if abs(v.z - z) <= height * 0.035]
    if not candidates:
        return lo.y + depth * 0.18
    return min(candidates) - 0.012

# Diagonal from one shoulder, across the sternum, to the opposite hip.
centerline_xz = [
    (lo.x + width * 0.285, lo.z + height * 0.845),
    (lo.x + width * 0.405, lo.z + height * 0.735),
    (lo.x + width * 0.535, lo.z + height * 0.615),
    (lo.x + width * 0.665, lo.z + height * 0.485),
    (lo.x + width * 0.715, lo.z + height * 0.405),
]
centerline = [(x, z, front_surface_y(x, z)) for x, z in centerline_xz]
half_widths = [width * 0.034, width * 0.039, width * 0.041, width * 0.039, width * 0.032]
sling_verts = []
for index, (cx, cz, cy) in enumerate(centerline):
    previous = centerline[max(0, index - 1)]
    following = centerline[min(len(centerline) - 1, index + 1)]
    tx, tz = following[0] - previous[0], following[1] - previous[1]
    tangent_length = max(0.0001, (tx * tx + tz * tz) ** 0.5)
    px, pz = -tz / tangent_length, tx / tangent_length
    half = half_widths[index]
    sling_verts.extend([
        (cx + px * half, cy, cz + pz * half),
        (cx - px * half, cy, cz - pz * half),
    ])
sling_faces = [
    (2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)
    for i in range(len(centerline) - 1)
]
sling_mesh = bpy.data.meshes.new("TIDEMARK_WovenRepairSling_Mesh")
sling_mesh.from_pydata(sling_verts, [], sling_faces)
sling_mesh.materials.append(rust)
sling_mesh.update()
sling = bpy.data.objects.new("TIDEMARK_Asymmetric_RepairSling", sling_mesh)
bpy.context.collection.objects.link(sling)
sling_solid = sling.modifiers.new("Reclaimed textile thickness", "SOLIDIFY")
sling_solid.thickness = 0.008
sling_bevel = sling.modifiers.new("Worn but finished harness edges", "BEVEL")
sling_bevel.width = 0.003
sling_bevel.segments = 3

bone_name = next(
    (bone.name for bone in rig.data.bones if "spine_02" in bone.name.lower()),
    next((bone.name for bone in rig.data.bones if "spine" in bone.name.lower()), rig.data.bones[0].name)
)
def bind_accessory(obj, weights_by_row=None, fallback_bone=None):
    groups = {}
    if weights_by_row:
        for group_name in {name for row in weights_by_row for name in row}:
            if group_name in rig.data.bones:
                groups[group_name] = obj.vertex_groups.new(name=group_name)
    if weights_by_row and groups:
        for row_index, row in enumerate(weights_by_row):
            vertex_ids = list(range(row_index * 2, row_index * 2 + 2))
            for group_name, weight in row.items():
                if group_name in groups and weight > 0:
                    groups[group_name].add(vertex_ids, weight, "REPLACE")
    else:
        group = obj.vertex_groups.new(name=fallback_bone or bone_name)
        group.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    modifier = obj.modifiers.new("Follow TIDEMARK game rig", "ARMATURE")
    modifier.object = rig
    obj.parent = rig

spine03 = next((b.name for b in rig.data.bones if b.name.lower() == "spine_03"), bone_name)
spine02 = next((b.name for b in rig.data.bones if b.name.lower() == "spine_02"), bone_name)
spine01 = next((b.name for b in rig.data.bones if b.name.lower() == "spine_01"), bone_name)
pelvis = next((b.name for b in rig.data.bones if b.name.lower() == "pelvis"), bone_name)
bind_accessory(sling, [
    {spine03: 1.0},
    {spine03: 0.72, spine02: 0.28},
    {spine02: 0.78, spine01: 0.22},
    {spine01: 0.68, pelvis: 0.32},
    {spine01: 0.36, pelvis: 0.64},
], bone_name)

# Two pale salt-thread seams follow both edges of the strap.
stitch_curve = bpy.data.curves.new("TIDEMARK_SaltStitch_Curve", "CURVE")
stitch_curve.dimensions = "3D"
stitch_curve.bevel_depth = 0.0015
stitch_curve.bevel_resolution = 3
salt_thread = pbr("TIDEMARK_SaltStitch_Thread", (0.68, 0.62, 0.49), 0.86, 0.0, 120, 0.05)
for edge_sign in (-0.72, 0.72):
    spline = stitch_curve.splines.new("POLY")
    spline.points.add(len(centerline) - 1)
    for i, (cx, cz, cy) in enumerate(centerline):
        previous = centerline[max(0, i - 1)]
        following = centerline[min(len(centerline) - 1, i + 1)]
        tx, tz = following[0] - previous[0], following[1] - previous[1]
        tangent_length = max(0.0001, (tx * tx + tz * tz) ** 0.5)
        px, pz = -tz / tangent_length, tx / tangent_length
        spline.points[i].co = (
            cx + px * half_widths[i] * edge_sign,
            cy - 0.006,
            cz + pz * half_widths[i] * edge_sign,
            1
        )
stitch = bpy.data.objects.new("TIDEMARK_SaltStitch_Seams", stitch_curve)
bpy.context.collection.objects.link(stitch)
stitch_curve.materials.append(salt_thread)
bpy.ops.object.select_all(action="DESELECT")
stitch.select_set(True)
bpy.context.view_layer.objects.active = stitch
bpy.ops.object.convert(target="MESH")
stitch = bpy.context.object
stitch.name = "TIDEMARK_SaltStitch_Seams"
bind_accessory(stitch, fallback_bone=spine02)

# Reclaimed sea-glass fastener, flattened like a real hardware tab.
midpoint = centerline[2]
bpy.ops.mesh.primitive_uv_sphere_add(
    segments=24, ring_count=12, radius=max(0.012, width * 0.013),
    location=(midpoint[0], midpoint[2] - 0.012, midpoint[1])
)
clasp = bpy.context.object
clasp.name = "TIDEMARK_Reclaimed_SeaGlass_Fastener"
clasp.scale = (1.15, 0.48, 0.82)
clasp.data.materials.append(sea_glass)
for polygon in clasp.data.polygons:
    polygon.use_smooth = True
bind_accessory(clasp, fallback_bone=spine02)

# A small repaired utility pouch shifts the silhouette at the hip.
hip_x, hip_z, hip_y = centerline[-1]
bpy.ops.mesh.primitive_cube_add(size=1, location=(
    hip_x + width * 0.105,
    front_surface_y(hip_x + width * 0.105, hip_z - height * 0.035) - 0.032,
    hip_z - height * 0.035
))
pouch = bpy.context.object
pouch.name = "TIDEMARK_Repaired_Salvage_Pouch"
pouch.dimensions = (width * 0.17, depth * 0.20, height * 0.105)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
pouch.data.materials.append(cloth)
pouch_bevel = pouch.modifiers.new("Rounded battered pouch seams", "BEVEL")
pouch_bevel.width = 0.012
pouch_bevel.segments = 3
bind_accessory(pouch, fallback_bone=pelvis)

# The copper buckle is deliberately small; the strap carries the silhouette.
bpy.ops.mesh.primitive_cube_add(
    size=1,
    location=(
        pouch.location.x,
        pouch.location.y - pouch.dimensions.y * 0.5 - 0.008,
        pouch.location.z
    )
)
buckle = bpy.context.object
buckle.name = "TIDEMARK_Oxidised_Copper_Buckle"
buckle.dimensions = (width * 0.055, 0.012, height * 0.034)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
buckle.data.materials.append(rust)
buckle_bevel = buckle.modifiers.new("Soft copper hardware edges", "BEVEL")
buckle_bevel.width = 0.004
buckle_bevel.segments = 2
bind_accessory(buckle, fallback_bone=pelvis)

# Validate the actual hierarchy before any export is accepted.
bpy.context.view_layer.update()
if not any(modifier.type == "ARMATURE" and modifier.object == rig for modifier in human.modifiers):
    raise RuntimeError("The MPFB human mesh is not attached to the game rig")
if len(rig.data.bones) < 50:
    raise RuntimeError("The MPFB game rig is unexpectedly small for the required humanoid export")
for required in [garment, hair, sling, stitch, clasp, pouch, buckle]:
    if required.parent != rig and not any(
        modifier.type == "ARMATURE" and modifier.object == rig for modifier in required.modifiers
    ):
        raise RuntimeError("Character component is not attached to the game rig: " + required.name)

# Capture exportable character objects before adding the render-only stage.
character_objects = [
    obj for obj in bpy.context.scene.objects
    if obj.type in {"MESH", "ARMATURE", "CURVE"}
]
character_objects = list(dict.fromkeys(character_objects))

# Neutral product-style render so the prototype can be inspected without opening Blender.
bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, lo.z - 0.025))
floor = bpy.context.object
floor.name = "TIDEMARK_RenderOnly_Floor"
floor_mat = pbr("TIDEMARK_RenderOnly_StormCharcoal", (0.035, 0.045, 0.049), 0.94, 0.0, 38, 0.04)
floor.data.materials.append(floor_mat)

def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

camera_data = bpy.data.cameras.new("TIDEMARK_Preview_Camera")
camera = bpy.data.objects.new("TIDEMARK_Preview_Camera", camera_data)
bpy.context.collection.objects.link(camera)
camera.location = (lo.x + width * 0.24, lo.y - max(4.2, height * 2.6), lo.z + height * 0.54)
aim(camera, (lo.x + width * 0.50, (lo.y + hi.y) * 0.5, lo.z + height * 0.49))
camera_data.type = "ORTHO"
camera_data.ortho_scale = height * 1.17
bpy.context.scene.camera = camera

def area_light(name, location, energy, size, color, target):
    light_data = bpy.data.lights.new(name, "AREA")
    light_data.energy = energy
    light_data.shape = "DISK"
    light_data.size = size
    light_data.color = color
    light = bpy.data.objects.new(name, light_data)
    bpy.context.collection.objects.link(light)
    light.location = location
    aim(light, target)
    return light

target = (lo.x + width * 0.5, (lo.y + hi.y) * 0.5, lo.z + height * 0.56)
area_light("TIDEMARK_Key_Softbox", (lo.x - 2.6, lo.y - 3.6, lo.z + height * 1.35), 850, 4.0, (0.74, 0.84, 0.82), target)
area_light("TIDEMARK_Rust_Rim", (hi.x + 2.2, hi.y + 1.8, lo.z + height * 0.92), 1050, 3.0, (0.74, 0.31, 0.18), target)
area_light("TIDEMARK_Fill", (hi.x + 2.8, lo.y - 2.0, lo.z + height * 0.48), 420, 3.5, (0.43, 0.68, 0.65), target)

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 768
scene.render.resolution_y = 1024
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.world.color = (0.018, 0.025, 0.029)
scene.view_settings.view_transform = "AgX"
preview_path = os.path.join(OUT, "TIDEMARK_MPFb_Prototype_preview.png")
scene.render.filepath = preview_path
bpy.ops.render.render(write_still=True)

blend_path = os.path.join(OUT, "TIDEMARK_MPFb_Prototype.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

bpy.ops.object.select_all(action="DESELECT")
for obj in character_objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = human
glb_path = os.path.join(OUT, "TIDEMARK_MPFb_Prototype.glb")
bpy.ops.export_scene.gltf(
    filepath=glb_path,
    export_format="GLB",
    use_selection=True,
    export_animations=False,
    export_skins=True,
    export_materials="EXPORT",
    export_cameras=False,
    export_lights=False
)

# Export a matching skeletal-mesh interchange file for the Unreal Engine path.
import addon_utils
try:
    if not hasattr(bpy.ops.export_scene, "fbx"):
        addon_utils.enable("io_scene_fbx", default_set=True, persistent=True)
    if not hasattr(bpy.ops.export_scene, "fbx"):
        raise RuntimeError("Blender's official FBX exporter is unavailable")
except Exception as exc:
    raise RuntimeError("Could not enable Blender's official FBX exporter") from exc
fbx_path = os.path.join(OUT, "TIDEMARK_MPFb_Prototype.fbx")
bpy.ops.export_scene.fbx(
    filepath=fbx_path,
    use_selection=True,
    object_types={"ARMATURE", "MESH"},
    use_mesh_modifiers=True,
    add_leaf_bones=False,
    bake_anim=False,
    axis_forward="-Z",
    axis_up="Y",
    path_mode="COPY"
)
print("TIDEMARK_MPFB_RESULT", {
    "blend": blend_path,
    "glb": glb_path,
    "fbx": fbx_path,
    "preview": preview_path,
    "bones": len(rig.data.bones),
    "vertices": len(human.data.vertices),
    "character_objects": len(character_objects),
    "asset_count": len(added_assets),
    "bounds": [list(lo), list(hi)],
})
