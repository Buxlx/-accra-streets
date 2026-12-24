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

# Layered asymmetric woven repair sling: a shaped, thickened strip rather than a flat decal.
coords = [human.matrix_world @ vertex.co for vertex in human.data.vertices]
lo = Vector((min(v.x for v in coords), min(v.y for v in coords), min(v.z for v in coords)))
hi = Vector((max(v.x for v in coords), max(v.y for v in coords), max(v.z for v in coords)))
width = hi.x - lo.x
height = hi.z - lo.z
depth = hi.y - lo.y
if width <= 0 or height <= 0 or depth <= 0:
    raise RuntimeError("MPFB base mesh has invalid dimensions")
front = lo.y + depth * 0.18
centerline = [
    (lo.x + width * 0.27, lo.z + height * 0.84, front - 0.045),
    (lo.x + width * 0.43, lo.z + height * 0.70, front - 0.055),
    (lo.x + width * 0.57, lo.z + height * 0.58, front - 0.057),
    (lo.x + width * 0.72, lo.z + height * 0.43, front - 0.045),
]
half_widths = [width * 0.065, width * 0.085, width * 0.090, width * 0.075]
sling_verts = []
for index, (cx, cz, cy) in enumerate(centerline):
    sling_verts.extend([
        (cx - half_widths[index], cy, cz + height * 0.006),
        (cx + half_widths[index], cy, cz - height * 0.006),
    ])
sling_faces = [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6)]
sling_mesh = bpy.data.meshes.new("TIDEMARK_WovenRepairSling_Mesh")
sling_mesh.from_pydata(sling_verts, [], sling_faces)
sling_mesh.materials.append(cloth)
sling_mesh.update()
sling = bpy.data.objects.new("TIDEMARK_Asymmetric_RepairSling", sling_mesh)
bpy.context.collection.objects.link(sling)
sling_solid = sling.modifiers.new("Layered woven thickness", "SOLIDIFY")
sling_solid.thickness = 0.018
sling_bevel = sling.modifiers.new("Soft tailored edges", "BEVEL")
sling_bevel.width = 0.007
sling_bevel.segments = 3
bone_name = next(
    (bone.name for bone in rig.data.bones if "spine" in bone.name.lower() or "chest" in bone.name.lower()),
    None
)
if bone_name is None:
    bone_name = next(
        (bone.name for bone in rig.data.bones if "pelvis" in bone.name.lower()),
        rig.data.bones[0].name
    )
sling_group = sling.vertex_groups.new(name=bone_name)
sling_group.add(list(range(len(sling_mesh.vertices))), 1.0, "REPLACE")
sling_armature = sling.modifiers.new("Follow TIDEMARK game rig", "ARMATURE")
sling_armature.object = rig
sling.parent = rig

# Salt-stitch seam and a reclaimed sea-glass fastener make the TIDEMARK identity legible.
stitch_curve = bpy.data.curves.new("TIDEMARK_SaltStitch_Curve", "CURVE")
stitch_curve.dimensions = "3D"
stitch_curve.bevel_depth = 0.0027
stitch_curve.bevel_resolution = 3
stitch_spline = stitch_curve.splines.new("POLY")
stitch_spline.points.add(len(centerline) - 1)
for i, (cx, cz, cy) in enumerate(centerline):
    stitch_spline.points[i].co = (cx, cy - 0.004, cz, 1)
stitch = bpy.data.objects.new("TIDEMARK_SaltStitch_Seam", stitch_curve)
bpy.context.collection.objects.link(stitch)
stitch_curve.materials.append(rust)

# Blender curves cannot own vertex groups. Convert the beveled seam into a
# real mesh first, then assign deform weights and the armature modifier.
bpy.ops.object.select_all(action="DESELECT")
stitch.select_set(True)
bpy.context.view_layer.objects.active = stitch
bpy.ops.object.convert(target="MESH")
stitch = bpy.context.object
stitch.name = "TIDEMARK_SaltStitch_Seam"
stitch_group = stitch.vertex_groups.new(name=bone_name)
stitch_group.add(list(range(len(stitch.data.vertices))), 1.0, "REPLACE")
stitch_armature = stitch.modifiers.new("Follow TIDEMARK game rig", "ARMATURE")
stitch_armature.object = rig
stitch.parent = rig

bpy.ops.mesh.primitive_uv_sphere_add(
    segments=20, ring_count=12, radius=max(0.016, width * 0.024),
    location=(centerline[1][0], centerline[1][2] - 0.020, centerline[1][1])
)
clasp = bpy.context.object
clasp.name = "TIDEMARK_Reclaimed_SeaGlass_Fastener"
clasp.data.materials.append(sea_glass)
for polygon in clasp.data.polygons:
    polygon.use_smooth = True
clasp_group = clasp.vertex_groups.new(name=bone_name)
clasp_group.add(list(range(len(clasp.data.vertices))), 1.0, "REPLACE")
clasp_armature = clasp.modifiers.new("Follow TIDEMARK game rig", "ARMATURE")
clasp_armature.object = rig
clasp.parent = rig

# Validate the actual hierarchy before any export is accepted.
bpy.context.view_layer.update()
if not any(modifier.type == "ARMATURE" and modifier.object == rig for modifier in human.modifiers):
    raise RuntimeError("The MPFB human mesh is not attached to the game rig")
if len(rig.data.bones) < 20:
    raise RuntimeError("The MPFB game rig is unexpectedly small")
for required in [garment, hair, sling, stitch, clasp]:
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
print("TIDEMARK_MPFB_RESULT", {
    "blend": blend_path,
    "glb": glb_path,
    "preview": preview_path,
    "bones": len(rig.data.bones),
    "vertices": len(human.data.vertices),
    "character_objects": len(character_objects),
    "asset_count": len(added_assets),
    "bounds": [list(lo), list(hi)],
})
