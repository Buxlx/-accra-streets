"""Experimental TIDEMARK human pipeline using the official MPFB 2 extension.
This stays isolated from shipped player GLBs until rig, animation and runtime checks pass.
Run inside Blender 4.5+: blender -b --python-exit-code 1 --python Tools/blender/generate_mpfb_tidemark.py
"""
import array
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
# The official CC0 Shirts 01 pack includes toigo_fisherman_sweater,
# which gives the character a distinct coastal-workwear knit outer layer.
shirts_pack = os.environ.get("MPFB_SHIRTS_PACK")
if not shirts_pack or not os.path.isfile(shirts_pack):
    raise RuntimeError("MPFB_SHIRTS_PACK must point to the downloaded CC0 Shirts 01 pack")
shirts_ok, shirts_error, shirts_fixed, shirts_details = AssetService.install_asset_pack_zip(
    shirts_pack, LocationService.get_user_data(), "BLOCK"
)
if not shirts_ok:
    raise RuntimeError("MPFB CC0 Shirts 01 pack installation failed: " + str(shirts_error))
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
    "gender": 0.12, "age": 0.5, "muscle": 0.54,  # age 0.5 is a ~25 year old; 0.1875 is a child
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
    ("low-poly.mhclo", "eyes", "Eyes", "Eyes"),
    ("eyebrow001.mhclo", "eyebrows", "Eyebrows", "Eyebrows"),
    ("eyelashes01.mhclo", "eyelashes", "Eyelashes", "Eyelashes"),
    ("teeth_base.mhclo", "teeth", "Teeth", "Teeth"),
    ("tongue01.mhclo", "tongue", "Tongue", "Tongue"),
    ("afro01.mhclo", "hair", "Hair", "Hair"),
    ("male_worksuit01.mhclo", "clothes", "Clothes", "WorkSuit"),
    ("toigo_fisherman_sweater.mhclo", "clothes", "Clothes", "FishermanKnit"),
]
added_assets = {}
for filename, subdir, asset_type, asset_key in asset_specs:
    asset_path = require_asset(filename, subdir)
    added_assets[asset_key] = HumanService.add_mhclo_asset(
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

garment = added_assets["WorkSuit"]
if garment is None or garment.type != "MESH":
    raise RuntimeError("The MPFB worksuit asset did not create a garment mesh")
if len(garment.data.materials) == 0:
    garment.data.materials.append(cloth)
else:
    for slot_index in range(len(garment.data.materials)):
        garment.data.materials[slot_index] = cloth
for polygon in garment.data.polygons:
    polygon.material_index = 0

knit = added_assets["FishermanKnit"]
if knit is None or knit.type != "MESH":
    raise RuntimeError("The CC0 fisherman sweater did not create a garment mesh")
knit.name = "TIDEMARK_FishermanKnit_OuterLayer"
knit_material = pbr("TIDEMARK_FishermanKnit_StormCharcoal", (0.038, 0.062, 0.065), 0.94, 0.0, 120, 0.24)
if len(knit.data.materials) == 0:
    knit.data.materials.append(knit_material)
else:
    for slot_index in range(len(knit.data.materials)):
        knit.data.materials[slot_index] = knit_material
for polygon in knit.data.polygons:
    polygon.material_index = 0

hair = added_assets["Hair"]
if hair is None or hair.type != "MESH":
    raise RuntimeError("The MPFB afro hair asset did not create a mesh")
# The CC0 afro is made of flat cards; only the texture's alpha cuts them into
# strands. Keep that image before swapping the material, or they render solid.
hair_cutout_image = next(
    (node.image for material in hair.data.materials if material and material.use_nodes
     for node in material.node_tree.nodes
     if node.type == "TEX_IMAGE" and node.image and node.outputs["Alpha"].is_linked),
    None,
)
if hair_cutout_image is None:
    raise RuntimeError("The MPFB afro hair material has no alpha cut-out texture")
if len(hair.data.materials) == 0:
    hair.data.materials.append(hair_material)
else:
    for slot_index in range(len(hair.data.materials)):
        hair.data.materials[slot_index] = hair_material
for polygon in hair.data.polygons:
    polygon.material_index = 0

# TIDEMARK repair harness: a narrow, body-conforming strap from shoulder to waist.
coords = [human.matrix_world @ vertex.co for vertex in human.data.vertices]
lo = Vector((min(v.x for v in coords), min(v.y for v in coords), min(v.z for v in coords)))
hi = Vector((max(v.x for v in coords), max(v.y for v in coords), max(v.z for v in coords)))
width = hi.x - lo.x
height = hi.z - lo.z
depth = hi.y - lo.y
if width <= 0 or height <= 0 or depth <= 0:
    raise RuntimeError("MPFB base mesh has invalid dimensions")

def front_surface_y(x, z):
    # The preview camera looks from -Y. Sample body vertices close to the
    # harness point; keep the accessory just clear of the textile surface.
    candidates = [
        v.y for v in coords
        if abs(v.x - x) <= width * 0.055 and abs(v.z - z) <= height * 0.026
    ]
    if not candidates:
        candidates = [v.y for v in coords if abs(v.z - z) <= height * 0.028]
    if not candidates:
        return lo.y + depth * 0.18
    return min(candidates) - 0.008

# Start on the shoulder and stop at the waist; avoid the head and upper thigh.
centerline_xz = [
    (lo.x + width * 0.355, lo.z + height * 0.755),
    (lo.x + width * 0.435, lo.z + height * 0.695),
    (lo.x + width * 0.525, lo.z + height * 0.625),
    (lo.x + width * 0.615, lo.z + height * 0.565),
    (lo.x + width * 0.685, lo.z + height * 0.515),
]
centerline = [(x, z, front_surface_y(x, z)) for x, z in centerline_xz]
half_widths = [width * 0.017, width * 0.018, width * 0.019, width * 0.018, width * 0.016]
webbing = pbr("TIDEMARK_RustRed_Repair_Webbing", (0.24, 0.060, 0.034), 0.88, 0.0, 88, 0.18)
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
sling_mesh.materials.append(webbing)
sling_mesh.update()
sling = bpy.data.objects.new("TIDEMARK_Asymmetric_RepairHarness", sling_mesh)
bpy.context.collection.objects.link(sling)
sling_solid = sling.modifiers.new("Reclaimed textile thickness", "SOLIDIFY")
sling_solid.thickness = 0.009
sling_bevel = sling.modifiers.new("Worn webbing edges", "BEVEL")
sling_bevel.width = 0.0035
sling_bevel.segments = 2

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
    # Accessories are authored in world-space body coordinates. Preserve that
    # placement when parenting, otherwise Blender interprets their vertices as
    # rig-local and the harness can explode into a large diagonal panel.
    world_matrix = obj.matrix_world.copy()
    obj.parent = rig
    obj.matrix_parent_inverse = rig.matrix_world.inverted()
    obj.matrix_world = world_matrix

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

# Pale salt-thread seams track both edges of the narrow webbing.
stitch_curve = bpy.data.curves.new("TIDEMARK_SaltStitch_Curve", "CURVE")
stitch_curve.dimensions = "3D"
stitch_curve.bevel_depth = 0.0011
stitch_curve.bevel_resolution = 3
salt_thread = pbr("TIDEMARK_SaltStitch_Thread", (0.68, 0.62, 0.49), 0.86, 0.0, 120, 0.05)
for edge_sign in (-0.70, 0.70):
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
            cy - 0.004,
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

# Reclaimed sea-glass clasp sits directly on the chest strap.
midpoint = centerline[2]
bpy.ops.mesh.primitive_uv_sphere_add(
    segments=24,
    ring_count=12,
    radius=max(0.012, width * 0.013),
    location=(midpoint[0], midpoint[2] - 0.014, midpoint[1])
)
clasp = bpy.context.object
clasp.name = "TIDEMARK_Reclaimed_SeaGlass_Fastener"
clasp.scale = (1.15, 0.48, 0.82)
clasp.data.materials.append(sea_glass)
for polygon in clasp.data.polygons:
    polygon.use_smooth = True
bind_accessory(clasp, fallback_bone=spine02)

# A compact pouch sits on the waist at the harness endpoint, not out in space.
hip_x, hip_z, _hip_y = centerline[-1]
pouch_x = hip_x - width * 0.020
pouch_z = hip_z - height * 0.010
pouch_y = front_surface_y(pouch_x, pouch_z) + depth * 0.040
bpy.ops.mesh.primitive_cube_add(size=1, location=(pouch_x, pouch_y, pouch_z))
pouch = bpy.context.object
pouch.name = "TIDEMARK_Repaired_Salvage_Pouch"
pouch.dimensions = (width * 0.070, depth * 0.090, height * 0.050)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
pouch.data.materials.append(cloth)
pouch_bevel = pouch.modifiers.new("Rounded battered pouch seams", "BEVEL")
pouch_bevel.width = 0.014
pouch_bevel.segments = 3
bind_accessory(pouch, fallback_bone=pelvis)

# Small oxidised-copper tab on the front plane of the pouch.
buckle_y = pouch.location.y - pouch.dimensions.y * 0.5 - 0.003
bpy.ops.mesh.primitive_cube_add(size=1, location=(pouch_x, buckle_y, pouch_z))
buckle = bpy.context.object
buckle.name = "TIDEMARK_Oxidised_Copper_Buckle"
buckle.dimensions = (width * 0.038, 0.006, height * 0.027)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
buckle.data.materials.append(rust)
buckle_bevel = buckle.modifiers.new("Soft copper hardware edges", "BEVEL")
buckle_bevel.width = 0.002
buckle_bevel.segments = 2
bind_accessory(buckle, fallback_bone=pelvis)

# Paired coastal-repair boots: shaped toe boxes and protective outsoles,
# fitted to the actual foot bones rather than oversized spherical slippers.
boot_upper = pbr("TIDEMARK_StormCharcoal_Boot_Leather", (0.032, 0.043, 0.047), 0.82, 0.02, 110, 0.12)
boot_sole = pbr("TIDEMARK_Rubber_SaltSole", (0.008, 0.012, 0.013), 0.94, 0.0, 58, 0.16)
boots = []
for side in ("l", "r"):
    foot_bone = rig.data.bones.get("foot_" + side)
    if foot_bone is None:
        raise RuntimeError("Missing MPFB foot bone for boot: " + side)
    head = rig.matrix_world @ foot_bone.head_local
    tail = rig.matrix_world @ foot_bone.tail_local
    foot_axis = tail - head
    foot_length = max(0.14, foot_axis.length * 1.18)
    orientation = Vector((0.0, 1.0, 0.0)).rotation_difference(foot_axis.normalized())
    boot_center = head.lerp(tail, 0.56)
    boot_center.z = lo.z + height * 0.035

    bpy.ops.mesh.primitive_cube_add(size=1, location=boot_center)
    upper = bpy.context.object
    upper.name = "TIDEMARK_CoastalRepair_Boot_" + side.upper()
    upper.rotation_mode = "QUATERNION"
    upper.rotation_quaternion = orientation
    upper.dimensions = (width * 0.088, foot_length * 1.28, height * 0.060)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    upper.data.materials.append(boot_upper)
    upper_bevel = upper.modifiers.new("Moulded leather toe and ankle", "BEVEL")
    upper_bevel.width = min(width * 0.018, height * 0.018)
    upper_bevel.segments = 4
    upper.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    bind_accessory(upper, fallback_bone="foot_" + side)
    boots.append(upper)

    sole_center = boot_center.copy()
    sole_center.z = lo.z + height * 0.004
    bpy.ops.mesh.primitive_cube_add(size=1, location=sole_center)
    sole = bpy.context.object
    sole.name = "TIDEMARK_SaltSole_" + side.upper()
    sole.rotation_mode = "QUATERNION"
    sole.rotation_quaternion = orientation
    sole.dimensions = (width * 0.096, foot_length * 1.34, height * 0.014)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    sole.data.materials.append(boot_sole)
    sole_bevel = sole.modifiers.new("Continuous rubber outsole edge", "BEVEL")
    sole_bevel.width = min(width * 0.012, height * 0.006)
    sole_bevel.segments = 3
    sole.modifiers.new("Weighted sole normals", "WEIGHTED_NORMAL")
    bind_accessory(sole, fallback_bone="foot_" + side)
    boots.append(sole)

    # Three small copper lace eyelets run along the ankle-facing side.
    lateral = 1.0 if side == "l" else -1.0
    for eyelet_index in range(3):
        eyelet_pos = boot_center + Vector((
            lateral * width * 0.040,
            -foot_length * 0.22 + eyelet_index * foot_length * 0.13,
            height * 0.022
        ))
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=12, ring_count=8, radius=max(0.003, width * 0.0045),
            location=eyelet_pos
        )
        eyelet = bpy.context.object
        eyelet.name = "TIDEMARK_Boot_CopperEyelet_" + side.upper() + "_" + str(eyelet_index + 1)
        eyelet.scale = (1.0, 0.65, 0.65)
        eyelet.data.materials.append(rust)
        for polygon in eyelet.data.polygons:
            polygon.use_smooth = True
        bind_accessory(eyelet, fallback_bone="foot_" + side)
        boots.append(eyelet)

# Build real packed, UV-addressable base-colour textures for the TIDEMARK
# materials. Procedural Noise/Bump nodes alone do not survive glTF/FBX export.
import math
import random

def ensure_tidemark_uvs(obj):
    if obj.type != "MESH" or obj.data.uv_layers:
        return
    uv = obj.data.uv_layers.new(name="UVMap")
    vertices = obj.data.vertices
    if not vertices:
        return
    min_x = min(v.co.x for v in vertices)
    max_x = max(v.co.x for v in vertices)
    min_y = min(v.co.y for v in vertices)
    max_y = max(v.co.y for v in vertices)
    min_z = min(v.co.z for v in vertices)
    max_z = max(v.co.z for v in vertices)
    dx = max(1e-6, max_x - min_x)
    dy = max(1e-6, max_y - min_y)
    dz = max(1e-6, max_z - min_z)
    use_xz = dz >= dy
    for loop in obj.data.loops:
        vertex = vertices[loop.vertex_index].co
        u = (vertex.x - min_x) / dx
        v = (vertex.z - min_z) / dz if use_xz else (vertex.y - min_y) / dy
        uv.data[loop.index].uv = (u, v)

def add_tidemark_albedo(material, family, resolution=256):
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    if bsdf is None:
        raise RuntimeError("TIDEMARK material lacks Principled BSDF: " + material.name)

    base_rgba = tuple(bsdf.inputs["Base Color"].default_value)
    base = base_rgba[:3]
    seed = sum(ord(char) for char in material.name) * 7919
    rng = random.Random(seed)
    pixels = [0.0] * (resolution * resolution * 4)

    for y in range(resolution):
        for x in range(resolution):
            # Repeating material grain: warp/weft for textiles, worn pores for
            # leather, fine oxidised flecks for copper, clear mineral variation
            # for sea-glass, and dense micrograin for rubber.
            wx = 0.5 + 0.5 * math.sin((x % 8) * math.pi * 0.5)
            wy = 0.5 + 0.5 * math.sin((y % 8) * math.pi * 0.5)
            if family in ("cloth", "webbing", "thread"):
                value = 0.84 + 0.09 * wx + 0.07 * wy
                if x % 16 == 0 or y % 16 == 0:
                    value *= 0.95
                if rng.random() < (0.008 if family == "webbing" else 0.004):
                    value *= 0.72
            elif family in ("leather", "rubber"):
                value = 0.90 + 0.055 * wx + 0.035 * wy
                if family == "leather" and rng.random() < 0.002:
                    value *= 0.70
            elif family == "metal":
                value = 0.91 + 0.045 * wx + 0.035 * wy
                if rng.random() < 0.012:
                    value *= 0.78
            elif family == "glass":
                value = 0.94 + 0.025 * wx + 0.025 * wy
            else:
                value = 0.96 + 0.02 * wx + 0.02 * wy
            value *= 0.985 + rng.random() * 0.03
            index = (y * resolution + x) * 4
            pixels[index] = min(1.0, base[0] * value)
            pixels[index + 1] = min(1.0, base[1] * value)
            pixels[index + 2] = min(1.0, base[2] * value)
            pixels[index + 3] = 1.0

    image = bpy.data.images.new(
        name=material.name + "_BaseColour",
        width=resolution,
        height=resolution,
        alpha=False,
        float_buffer=False
    )
    image.pixels.foreach_set(pixels)
    image.pack()

    texture_node = nodes.new("ShaderNodeTexImage")
    texture_node.name = material.name + "_PackedAlbedo"
    texture_node.label = "TIDEMARK packed " + family + " albedo"
    texture_node.image = image
    texture_node.interpolation = "Linear"
    texture_node.extension = "REPEAT"
    links.new(texture_node.outputs["Color"], bsdf.inputs["Base Color"])
    nodes.active = texture_node
    return image

tidemark_texture_materials = [
    (cloth, "cloth"),
    (knit_material, "cloth"),
    (webbing, "webbing"),
    (rust, "metal"),
    (sea_glass, "glass"),
    (salt_thread, "thread"),
    (boot_upper, "leather"),
    (boot_sole, "rubber"),
]
for material, family in tidemark_texture_materials:
    add_tidemark_albedo(material, family)

# Image.copy() keeps only the file reference, so copy the pixels themselves.
hair_width, hair_height = hair_cutout_image.size
if not hair_width or not hair_height:
    raise RuntimeError("The afro cut-out texture could not be loaded")
hair_pixels = array.array("f", [0.0]) * (hair_width * hair_height * 4)
hair_cutout_image.pixels.foreach_get(hair_pixels)
hair_albedo = bpy.data.images.new(
    name=hair_material.name + "_BaseColour", width=hair_width, height=hair_height, alpha=True
)
hair_albedo.pixels.foreach_set(hair_pixels)
hair_albedo.pack()
hair_texture = hair_material.node_tree.nodes.new("ShaderNodeTexImage")
hair_texture.image = hair_albedo
hair_bsdf = hair_material.node_tree.nodes.get("Principled BSDF")
hair_material.node_tree.links.new(hair_texture.outputs["Color"], hair_bsdf.inputs["Base Color"])
hair_material.node_tree.links.new(hair_texture.outputs["Alpha"], hair_bsdf.inputs["Alpha"])

# Give FBX's Video nodes a real companion-media path as well as packed image
# data. Blender otherwise writes only the .fbm directory in FileName for
# generated/packed images, leaving Unreal and clean FBX re-import without maps.
source_texture_directory = os.path.join(OUT, "SourceTextures")
os.makedirs(source_texture_directory, exist_ok=True)
exportable_tidemark_images = [
    image for image in bpy.data.images
    if image.name.startswith("TIDEMARK_") and image.name.endswith("_BaseColour")
]
if len(exportable_tidemark_images) < 8:
    raise RuntimeError(
        "Expected at least eight generated TIDEMARK albedo maps, found "
        + str(len(exportable_tidemark_images))
    )
for image in exportable_tidemark_images:
    image.filepath_raw = os.path.abspath(os.path.join(source_texture_directory, image.name + ".png"))
    image.file_format = "PNG"
    image.save()
    if not os.path.isfile(image.filepath_raw) or os.path.getsize(image.filepath_raw) < 256:
        raise RuntimeError("TIDEMARK source albedo was not saved: " + image.filepath_raw)
    image.pack()

for mesh_object in bpy.context.scene.objects:
    ensure_tidemark_uvs(mesh_object)

# Validate the actual hierarchy before any export is accepted.
bpy.context.view_layer.update()
if not any(modifier.type == "ARMATURE" and modifier.object == rig for modifier in human.modifiers):
    raise RuntimeError("The MPFB human mesh is not attached to the game rig")
if len(rig.data.bones) < 50:
    raise RuntimeError("The MPFB game rig is unexpectedly small for the required humanoid export")
for required in [garment, knit, hair, sling, stitch, clasp, pouch, buckle, *boots]:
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

# In-place skeletal clips: subtle breathing plus alternating locomotion cycles.
# The player controller owns world translation; these clips only pose the rig.
rig.animation_data_create()
for existing_track in list(rig.animation_data.nla_tracks):
    rig.animation_data.nla_tracks.remove(existing_track)

def build_pose_action(name, keyed_frames):
    # Existing actions stay muted while the new action is keyed, preventing
    # previous NLA poses from contaminating the next take's source transforms.
    for existing_track in rig.animation_data.nla_tracks:
        existing_track.mute = True
    action = bpy.data.actions.new(name=name)
    rig.animation_data.action = action
    for frame, pose_values in keyed_frames:
        scene.frame_set(frame)
        for bone_name, rotation in pose_values.items():
            location_channel = bone_name.startswith("__loc_")
            target_name = bone_name[6:] if location_channel else bone_name
            pose_bone = rig.pose.bones.get(target_name)
            if pose_bone is None:
                optional = {
                    "hand_l", "hand_r", "spine_01", "clavicle_l", "clavicle_r",
                    "neck_01", "toe_l", "toe_r"
                }
                if target_name in optional or location_channel:
                    continue
                raise RuntimeError("Required game-rig bone missing for animation: " + target_name)
            if location_channel:
                pose_bone.location = rotation
                pose_bone.keyframe_insert(data_path="location", frame=frame, group=target_name)
            else:
                pose_bone.rotation_mode = "XYZ"
                pose_bone.rotation_euler = rotation
                pose_bone.keyframe_insert(data_path="rotation_euler", frame=frame, group=target_name)
    rig.animation_data.action = None
    track = rig.animation_data.nla_tracks.new()
    track.name = name
    track.mute = True
    strip = track.strips.new(name, int(action.frame_range[0]), action)
    strip.blend_type = "REPLACE"
    strip.extrapolation = "NOTHING"
    return action

def human_locomotion_pose(phase, running=False):
    """Full-body gait keyed to contact, loading, mid-stance, toe-off and swing.

    The hips lead the legs, the ribcage counter-rotates, and the head remains
    comparatively stable. The pelvis translates subtly over the support foot;
    it is not a leg-only pendulum cycle.
    """
    import math
    stride = 0.58 if running else 0.34
    knee_peak = 0.82 if running else 0.62
    arm_swing = 0.48 if running else 0.29
    knee_l = 0.07 + knee_peak * max(0.0, -math.sin(phase))
    knee_r = 0.07 + knee_peak * max(0.0, -math.sin(phase + math.pi))
    ankle_l = 0.08 * max(0.0, math.cos(phase)) - 0.19 * max(0.0, math.sin(phase - math.pi * 0.5))
    ankle_r = 0.08 * max(0.0, math.cos(phase + math.pi)) - 0.19 * max(0.0, math.sin(phase + math.pi - math.pi * 0.5))
    toe_l = 0.13 * max(0.0, math.sin(phase - math.pi * 0.5))
    toe_r = 0.13 * max(0.0, math.sin(phase + math.pi - math.pi * 0.5))
    pelvis_yaw = math.cos(phase) * (0.085 if running else 0.065)
    pelvis_roll = math.sin(phase * 2.0) * (0.028 if running else 0.022)
    pelvis_pitch = (0.035 if running else 0.018) + math.cos(phase * 2.0) * 0.012
    torso_counter = -pelvis_yaw * 0.48
    head_counter = -pelvis_yaw * 0.24
    bob = (0.018 if running else 0.012) * math.cos(phase * 2.0)
    lateral = math.sin(phase) * (0.018 if running else 0.014)
    elbow_l = 0.18 + max(0.0, math.sin(phase + 0.35)) * (0.30 if running else 0.18)
    elbow_r = 0.18 + max(0.0, math.sin(phase + math.pi + 0.35)) * (0.30 if running else 0.18)
    return {
        "thigh_l": (stride * math.cos(phase), 0.0, 0.0),
        "thigh_r": (stride * math.cos(phase + math.pi), 0.0, 0.0),
        "calf_l": (knee_l, 0.0, 0.0),
        "calf_r": (knee_r, 0.0, 0.0),
        "foot_l": (ankle_l, 0.0, 0.0),
        "foot_r": (ankle_r, 0.0, 0.0),
        "toe_l": (toe_l, 0.0, 0.0),
        "toe_r": (toe_r, 0.0, 0.0),
        "upperarm_l": (-arm_swing * math.cos(phase), 0.0, -0.035),
        "upperarm_r": (-arm_swing * math.cos(phase + math.pi), 0.0, 0.035),
        "lowerarm_l": (-elbow_l, 0.0, -0.015),
        "lowerarm_r": (-elbow_r, 0.0, 0.015),
        "hand_l": (0.0, math.sin(phase + 0.55) * 0.025, -0.012),
        "hand_r": (0.0, math.sin(phase + math.pi + 0.55) * 0.025, 0.012),
        "pelvis": (pelvis_pitch, pelvis_yaw, pelvis_roll),
        "spine_01": (0.0, -pelvis_yaw * 0.22, -pelvis_roll * 0.20),
        "spine_02": (0.012 * math.sin(phase * 2.0), torso_counter, -pelvis_roll * 0.28),
        "spine_03": (0.008 * math.sin(phase * 2.0 + 0.3), torso_counter * 0.42, 0.0),
        "neck_01": (0.0, head_counter * 0.42, 0.0),
        "head": (-0.008 * math.sin(phase * 2.0), head_counter, 0.0),
        "__loc_pelvis": (lateral, bob, 0.0),
    }

def locomotion_keyframes(running=False):
    import math
    frame_count = 16
    cycle_frames = 32 if not running else 24
    return [
        (1 + round(i * cycle_frames / frame_count),
         human_locomotion_pose(2.0 * math.pi * i / frame_count, running))
        for i in range(frame_count + 1)
    ]

# Relaxed, alert standing rather than a rigid symmetrical bind pose.
# The support leg stays long while the free leg softens; the pelvis and ribcage
# counter-shift slightly to keep the head balanced over the feet. Arms hang with
# a small elbow bend and unequal shoulder relaxation. The slow cycle is breathing
# and balance correction, not a looping dance or exaggerated sway.
def relaxed_idle_pose(shift=0.0, breath=0.0):
    return {
        "pelvis": (0.004 + breath * 0.15, shift * 0.018, -shift * 0.025),
        "spine_01": (0.0, -shift * 0.006, shift * 0.010),
        "__loc_pelvis": (shift * 0.012, breath * 0.35, 0.0),
        "thigh_l": (0.018 + shift * 0.035, 0.0, 0.012),
        "thigh_r": (-0.012 - shift * 0.018, 0.0, -0.008),
        "calf_l": (0.018 + max(0.0, shift) * 0.025, 0.0, 0.0),
        "calf_r": (0.006, 0.0, 0.0),
        "foot_l": (-0.008, 0.0, 0.0),
        "foot_r": (0.0, 0.0, 0.0),
        "upperarm_l": (0.035, 0.0, -0.075),
        "upperarm_r": (0.018, 0.0, 0.095),
        "lowerarm_l": (-0.12, 0.0, -0.018),
        "lowerarm_r": (-0.085, 0.0, 0.012),
        # Gentle, alternating wrist relaxation; hands remain loose, not limp.
        "hand_l": (0.012 + breath * 0.35, 0.0, -0.018 - shift * 0.012),
        "hand_r": (0.008 - breath * 0.25, 0.0, 0.016 + shift * 0.010),
        "spine_02": (breath * 0.55, 0.0, -shift * 0.025),
        "spine_03": (breath, 0.0, shift * 0.018),
        "neck_01": (-breath * 0.18, 0.0, -shift * 0.012),
        "head": (-breath * 0.12, 0.0, shift * 0.01),
    }

build_pose_action("TIDEMARK_Idle", [
    (1, relaxed_idle_pose(-0.55, 0.000)),
    (13, relaxed_idle_pose(-0.18, 0.010)),
    (25, relaxed_idle_pose(0.42, 0.018)),
    (37, relaxed_idle_pose(0.12, 0.010)),
    (49, relaxed_idle_pose(-0.55, 0.000)),
])

build_pose_action("TIDEMARK_Walk", locomotion_keyframes(running=False))
build_pose_action("TIDEMARK_Run", locomotion_keyframes(running=True))

build_pose_action("TIDEMARK_JumpStart", [
    (1, {
        "pelvis": (0.015, 0.0, 0.0), "__loc_pelvis": (0.0, 0.0, 0.0),
        "thigh_l": (0.05, 0.0, 0.0), "thigh_r": (0.02, 0.0, 0.0),
        "calf_l": (0.04, 0.0, 0.0), "calf_r": (0.02, 0.0, 0.0),
        "upperarm_l": (0.12, 0.0, -0.06), "upperarm_r": (0.08, 0.0, 0.07),
        "lowerarm_l": (-0.22, 0.0, 0.0), "lowerarm_r": (-0.18, 0.0, 0.0),
        "spine_02": (-0.015, 0.0, 0.0), "head": (0.0, 0.0, 0.0)
    }),
    (5, {
        "pelvis": (-0.16, 0.0, 0.0), "__loc_pelvis": (0.0, -0.035, 0.0),
        "thigh_l": (-0.42, 0.0, 0.0), "thigh_r": (-0.38, 0.0, 0.0),
        "calf_l": (0.62, 0.0, 0.0), "calf_r": (0.55, 0.0, 0.0),
        "foot_l": (-0.12, 0.0, 0.0), "foot_r": (-0.10, 0.0, 0.0),
        "upperarm_l": (0.30, 0.0, -0.12), "upperarm_r": (0.24, 0.0, 0.12),
        "lowerarm_l": (-0.30, 0.0, 0.0), "lowerarm_r": (-0.25, 0.0, 0.0),
        "spine_01": (-0.04, 0.0, 0.0), "spine_02": (-0.08, 0.0, 0.0),
        "spine_03": (-0.03, 0.0, 0.0), "head": (0.04, 0.0, 0.0)
    }),
    (9, {
        "pelvis": (0.11, 0.0, 0.0), "__loc_pelvis": (0.0, 0.045, 0.0),
        "thigh_l": (0.16, 0.0, 0.0), "thigh_r": (0.10, 0.0, 0.0),
        "calf_l": (0.10, 0.0, 0.0), "calf_r": (0.18, 0.0, 0.0),
        "foot_l": (-0.08, 0.0, 0.0), "foot_r": (-0.10, 0.0, 0.0),
        "upperarm_l": (-0.72, 0.0, -0.16), "upperarm_r": (-0.64, 0.0, 0.14),
        "lowerarm_l": (-0.34, 0.0, 0.0), "lowerarm_r": (-0.28, 0.0, 0.0),
        "spine_01": (0.025, 0.0, 0.0), "spine_02": (0.10, 0.0, 0.0),
        "spine_03": (0.04, 0.0, 0.0), "head": (-0.045, 0.0, 0.0)
    })
])

build_pose_action("TIDEMARK_JumpAir", [
    (1, {
        "pelvis": (0.06, 0.0, 0.0), "__loc_pelvis": (0.0, 0.018, 0.0),
        "thigh_l": (0.20, 0.0, 0.0), "thigh_r": (0.30, 0.0, 0.0),
        "calf_l": (0.48, 0.0, 0.0), "calf_r": (0.34, 0.0, 0.0),
        "foot_l": (-0.10, 0.0, 0.0), "foot_r": (-0.06, 0.0, 0.0),
        "upperarm_l": (-0.58, 0.0, -0.14), "upperarm_r": (-0.50, 0.0, 0.12),
        "lowerarm_l": (-0.24, 0.0, 0.0), "lowerarm_r": (-0.18, 0.0, 0.0),
        "spine_02": (0.06, 0.0, 0.0), "spine_03": (0.025, 0.0, 0.0),
        "head": (-0.025, 0.0, 0.0)
    }),
    (8, {
        "pelvis": (0.045, 0.0, 0.0), "__loc_pelvis": (0.0, 0.025, 0.0),
        "thigh_l": (0.16, 0.0, 0.0), "thigh_r": (0.27, 0.0, 0.0),
        "calf_l": (0.42, 0.0, 0.0), "calf_r": (0.30, 0.0, 0.0),
        "foot_l": (-0.08, 0.0, 0.0), "foot_r": (-0.05, 0.0, 0.0),
        "upperarm_l": (-0.52, 0.0, -0.12), "upperarm_r": (-0.46, 0.0, 0.10),
        "lowerarm_l": (-0.22, 0.0, 0.0), "lowerarm_r": (-0.18, 0.0, 0.0),
        "spine_02": (0.045, 0.0, 0.0), "spine_03": (0.02, 0.0, 0.0),
        "head": (-0.02, 0.0, 0.0)
    }),
    (16, {
        "pelvis": (0.06, 0.0, 0.0), "__loc_pelvis": (0.0, 0.018, 0.0),
        "thigh_l": (0.20, 0.0, 0.0), "thigh_r": (0.30, 0.0, 0.0),
        "calf_l": (0.48, 0.0, 0.0), "calf_r": (0.34, 0.0, 0.0),
        "foot_l": (-0.10, 0.0, 0.0), "foot_r": (-0.06, 0.0, 0.0),
        "upperarm_l": (-0.58, 0.0, -0.14), "upperarm_r": (-0.50, 0.0, 0.12),
        "lowerarm_l": (-0.24, 0.0, 0.0), "lowerarm_r": (-0.18, 0.0, 0.0),
        "spine_02": (0.06, 0.0, 0.0), "spine_03": (0.025, 0.0, 0.0),
        "head": (-0.025, 0.0, 0.0)
    })
])

build_pose_action("TIDEMARK_JumpLand", [
    (1, {
        "pelvis": (0.10, 0.0, 0.0), "__loc_pelvis": (0.0, 0.025, 0.0),
        "thigh_l": (0.12, 0.0, 0.0), "thigh_r": (0.26, 0.0, 0.0),
        "calf_l": (0.28, 0.0, 0.0), "calf_r": (0.42, 0.0, 0.0),
        "upperarm_l": (-0.38, 0.0, -0.10), "upperarm_r": (-0.28, 0.0, 0.08),
        "lowerarm_l": (-0.24, 0.0, 0.0), "lowerarm_r": (-0.18, 0.0, 0.0),
        "spine_02": (0.06, 0.0, 0.0), "head": (-0.025, 0.0, 0.0)
    }),
    (4, {
        "pelvis": (-0.18, 0.0, 0.0), "__loc_pelvis": (0.0, -0.045, 0.0),
        "thigh_l": (-0.38, 0.0, 0.0), "thigh_r": (-0.48, 0.0, 0.0),
        "calf_l": (0.55, 0.0, 0.0), "calf_r": (0.68, 0.0, 0.0),
        "upperarm_l": (0.24, 0.0, -0.12), "upperarm_r": (0.32, 0.0, 0.12),
        "spine_01": (-0.035, 0.0, 0.0), "spine_02": (-0.12, 0.0, 0.0),
        "spine_03": (-0.05, 0.0, 0.0), "head": (0.055, 0.0, 0.0)
    }),
    (10, {
        "pelvis": (-0.025, 0.0, 0.0), "__loc_pelvis": (0.0, -0.012, 0.0),
        "thigh_l": (-0.08, 0.0, 0.0), "thigh_r": (-0.12, 0.0, 0.0),
        "calf_l": (0.16, 0.0, 0.0), "calf_r": (0.20, 0.0, 0.0),
        "upperarm_l": (-0.10, 0.0, -0.04), "upperarm_r": (-0.08, 0.0, 0.04),
        "spine_02": (-0.025, 0.0, 0.0), "head": (0.0, 0.0, 0.0)
    }),
    (16, {
        "pelvis": (0.0, 0.0, 0.0), "__loc_pelvis": (0.0, 0.0, 0.0),
        "thigh_l": (0.018, 0.0, 0.0), "thigh_r": (-0.012, 0.0, 0.0),
        "calf_l": (0.018, 0.0, 0.0), "calf_r": (0.008, 0.0, 0.0),
        "upperarm_l": (0.035, 0.0, -0.075), "upperarm_r": (0.018, 0.0, 0.095),
        "spine_02": (0.0, 0.0, 0.0), "spine_03": (0.0, 0.0, 0.0),
        "head": (0.0, 0.0, 0.0)
    })
])

# All takes are now complete. Re-enable NLA tracks for export as separate clips.
for track in rig.animation_data.nla_tracks:
    track.mute = False
rig.animation_data.action = None

scene.frame_set(1)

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
    export_animations=True,
    export_animation_mode="ACTIONS",
    export_nla_strips=True,
    export_skins=True,
    export_materials="EXPORT",
    export_cameras=False,
    export_lights=False
)
# Drop MakeHuman's helper geometry and make the skin solid (see the script).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clean_tidemark_glb import clean
clean(glb_path, glb_path)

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
# Record the authoritative source skeleton contract. MPFB's 53-bone rig
# includes non-deforming controls; Unreal skeletal meshes need every deform
# bone, not necessarily every hidden/control helper.
import json
rig_metadata_path = os.path.join(OUT, "TIDEMARK_MPFb_Rig.json")
with open(rig_metadata_path, "w", encoding="utf-8") as metadata_file:
    json.dump({
        "armature": rig.name,
        "total_bones": len(rig.data.bones),
        "deform_bones": [
            bone.name for bone in rig.data.bones if bone.use_deform
        ],
        "all_bones": [
            {"name": bone.name, "use_deform": bool(bone.use_deform),
             "parent": bone.parent.name if bone.parent else None}
            for bone in rig.data.bones
        ],
    }, metadata_file, indent=2)
bpy.ops.export_scene.fbx(
    filepath=fbx_path,
    use_selection=True,
    object_types={"ARMATURE", "MESH"},
    use_mesh_modifiers=True,
    use_armature_deform_only=False,
    add_leaf_bones=False,
    bake_anim=True,
    bake_anim_use_all_bones=True,
    bake_anim_use_nla_strips=True,
    bake_anim_use_all_actions=True,
    bake_anim_force_startend_keying=True,
    bake_anim_simplify_factor=0.0,
    axis_forward="-Z",
    axis_up="Y",
    path_mode="COPY",
    embed_textures=True
)
# Keep the standard FBX companion-media directory populated even if the
# exporter embeds the same bytes into Video.Content. Unreal can resolve either
# the embedded payload or these deterministic relative texture paths.
import shutil
fbm_directory = os.path.join(OUT, "TIDEMARK_MPFb_Prototype.fbm")
os.makedirs(fbm_directory, exist_ok=True)
for image in exportable_tidemark_images:
    source_image_path = os.path.abspath(os.path.join(source_texture_directory, image.name + ".png"))
    destination = os.path.join(fbm_directory, image.name + ".png")
    shutil.copy2(source_image_path, destination)
    if not os.path.isfile(destination) or os.path.getsize(destination) < 256:
        raise RuntimeError("FBX companion texture was not written: " + destination)
print("TIDEMARK_FBX_COMPANION_TEXTURES", {
    "directory": fbm_directory,
    "count": len(exportable_tidemark_images),
    "files": [image.name + ".png" for image in exportable_tidemark_images],
})
print("TIDEMARK_MPFB_RESULT", {
    "blend": blend_path,
    "glb": glb_path,
    "fbx": fbx_path,
    "rig_metadata": rig_metadata_path,
    "preview": preview_path,
    "bones": len(rig.data.bones),
    "vertices": len(human.data.vertices),
    "character_objects": len(character_objects),
    "asset_count": len(added_assets),
    "bounds": [list(lo), list(hi)],
})
