"""Build three distinct rigged near-field NPC variants with authored idle/walk/run clips.

Run after generate_vendor_character.py:
  blender --background --python-exit-code 1 --python Tools/blender/generate_npc_variants.py

The variants reuse the project's own rigged source mesh, then create separate
materials, proportions and silhouette accessories. No paid generation is used.
"""
import bpy, os
from mathutils import Matrix

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "Exports")
SOURCE = os.path.join(OUT, "Accra_Vendor_Amani.glb")
if not os.path.isfile(SOURCE):
    raise SystemExit("Missing rigged base model: " + SOURCE)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=SOURCE)

rigs = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
if len(rigs) != 1 or len(meshes) < 1:
    raise SystemExit(f"Expected one imported armature and skinned mesh; got {len(rigs)} rigs, {len(meshes)} meshes")
base_rig, base_mesh = rigs[0], meshes[0]
base_rig.name = "SK_NPC_Market_Courier_Rig"
base_mesh.name = "SK_NPC_Market_Courier_Body"

def recolour(mesh, palette):
    for slot in mesh.material_slots:
        source = slot.material
        if not source:
            continue
        mat = source.copy()
        slot.material = mat
        name = source.name.lower()
        if not mat.use_nodes:
            mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if not bsdf:
            continue
        if "skin" in name:
            bsdf.inputs["Roughness"].default_value = .52
            bsdf.inputs["Subsurface Weight"].default_value = .07
        elif any(word in name for word in ("cloth", "jacket", "shirt")):
            bsdf.inputs["Base Color"].default_value = (*palette["cloth"], 1)
            bsdf.inputs["Roughness"].default_value = .86
        elif any(word in name for word in ("trouser", "rubber", "canvas")):
            bsdf.inputs["Base Color"].default_value = (*palette["lower"], 1)
            bsdf.inputs["Roughness"].default_value = .9
        elif any(word in name for word in ("leather", "satchel")):
            bsdf.inputs["Base Color"].default_value = (*palette["leather"], 1)
            bsdf.inputs["Roughness"].default_value = .78
        elif any(word in name for word in ("seam", "trim", "hardware", "brass")):
            bsdf.inputs["Base Color"].default_value = (*palette["accent"], 1)
            bsdf.inputs["Metallic"].default_value = .22

def make_material(name, color, rough=.8, metal=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    return m

def accessory_cube(name, location, dimensions, material, parent):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    bevel = obj.modifiers.new("Soft fabric edges", "BEVEL")
    bevel.width = .025
    bevel.segments = 2
    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    obj.parent = parent
    obj.matrix_parent_inverse = Matrix.Identity(4)
    return obj

variants = [
    {
        "name": "Market_Courier", "scale": (1.00, 1.00, 1.00),
        "palette": {"cloth": (.23,.105,.065), "lower": (.075,.085,.08), "leather": (.10,.055,.03), "accent": (.62,.37,.16)},
        "bag": True, "cap": False, "vest": False,
    },
    {
        "name": "Night_Mechanic", "scale": (1.025, 1.035, 1.015),
        "palette": {"cloth": (.055,.095,.105), "lower": (.045,.05,.05), "leather": (.13,.075,.04), "accent": (.72,.40,.13)},
        "bag": False, "cap": True, "vest": True,
    },
    {
        "name": "Campus_Creative", "scale": (.965, .985, .985),
        "palette": {"cloth": (.12,.19,.18), "lower": (.09,.10,.12), "leather": (.07,.055,.045), "accent": (.42,.30,.17)},
        "bag": True, "cap": True, "vest": False,
    },
]
created_meshes = [base_mesh]
created_rigs = [base_rig]
for spec in variants[1:]:
    rig = base_rig.copy()
    rig.data = base_rig.data.copy()
    bpy.context.collection.objects.link(rig)
    rig.name = "SK_NPC_" + spec["name"] + "_Rig"
    rig.scale = spec["scale"]

    mesh = base_mesh.copy()
    mesh.data = base_mesh.data.copy()
    bpy.context.collection.objects.link(mesh)
    old_world = mesh.matrix_world.copy()
    mesh.parent = rig
    mesh.matrix_world = old_world
    mesh.name = "SK_NPC_" + spec["name"] + "_Body"
    for modifier in mesh.modifiers:
        if modifier.type == "ARMATURE":
            modifier.object = rig
    created_meshes.append(mesh)
    created_rigs.append(rig)

for rig, mesh, spec in zip(created_rigs, created_meshes, variants):
    rig.name = "SK_NPC_" + spec["name"] + "_Rig"
    mesh.name = "SK_NPC_" + spec["name"] + "_Body"
    recolour(mesh, spec["palette"])
    accessory = make_material("NPC_" + spec["name"] + "_Accessory", spec["palette"]["accent"], .72, .08)
    dark = make_material("NPC_" + spec["name"] + "_DarkFabric", spec["palette"]["lower"], .91)
    if spec["bag"]:
        accessory_cube("NPC_" + spec["name"] + "_Backpack", (0,.17,1.35), (.38,.18,.44), dark, rig)
        accessory_cube("NPC_" + spec["name"] + "_Bag_Flap", (0,.27,1.48), (.29,.025,.16), accessory, rig)
    if spec["vest"]:
        accessory_cube("NPC_" + spec["name"] + "_Work_Vest", (0,-.18,1.43), (.57,.035,.52), accessory, rig)
        for x in (-.19,.19):
            accessory_cube("NPC_" + spec["name"] + "_Reflective_Stripe", (x,-.205,1.40), (.045,.018,.43), dark, rig)
    if spec["cap"]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1, location=(0,0,2.22))
        cap = bpy.context.object
        cap.name = "NPC_" + spec["name"] + "_Headwear"
        cap.scale = (.205,.19,.07)
        cap.data.materials.append(accessory)
        cap.parent = rig
        cap.matrix_parent_inverse = Matrix.Identity(4)

def add_locomotion_actions(rig):
    """Author seamless in-place locomotion clips for the crowd AnimationMixers."""
    rig.animation_data_create()
    actions = {
        "Idle": [
            (1, {"spine_02": (0,0,0), "neck": (0,0,0), "head": (0,0,0)}),
            (24, {"spine_02": (.012,0,0), "neck": (-.008,0,.008), "head": (.006,0,-.008)}),
            (48, {"spine_02": (0,0,0), "neck": (0,0,0), "head": (0,0,0)}),
        ],
        "Walk": [
            (1, {"thigh_L": (.34,0,0), "thigh_R": (-.34,0,0), "calf_L": (.08,0,0), "calf_R": (.02,0,0), "upperarm_L": (-.20,0,0), "upperarm_R": (.20,0,0), "spine_02": (.018,0,0)}),
            (13, {"thigh_L": (-.34,0,0), "thigh_R": (.34,0,0), "calf_L": (.02,0,0), "calf_R": (.08,0,0), "upperarm_L": (.20,0,0), "upperarm_R": (-.20,0,0), "spine_02": (-.018,0,0)}),
            (25, {"thigh_L": (.34,0,0), "thigh_R": (-.34,0,0), "calf_L": (.08,0,0), "calf_R": (.02,0,0), "upperarm_L": (-.20,0,0), "upperarm_R": (.20,0,0), "spine_02": (.018,0,0)}),
        ],
        "Run": [
            (1, {"thigh_L": (.62,0,0), "thigh_R": (-.62,0,0), "calf_L": (.28,0,0), "calf_R": (.08,0,0), "upperarm_L": (-.38,0,0), "upperarm_R": (.38,0,0), "spine_02": (.055,0,0)}),
            (9, {"thigh_L": (-.62,0,0), "thigh_R": (.62,0,0), "calf_L": (.08,0,0), "calf_R": (.28,0,0), "upperarm_L": (.38,0,0), "upperarm_R": (-.38,0,0), "spine_02": (-.055,0,0)}),
            (17, {"thigh_L": (.62,0,0), "thigh_R": (-.62,0,0), "calf_L": (.28,0,0), "calf_R": (.08,0,0), "upperarm_L": (-.38,0,0), "upperarm_R": (.38,0,0), "spine_02": (.055,0,0)}),
        ],
    }
    scene = bpy.context.scene
    idle_action = None
    for clip_name, frames in actions.items():
        action = bpy.data.actions.new(clip_name)
        if clip_name == "Idle":
            idle_action = action
        rig.animation_data.action = action
        for frame, poses in frames:
            scene.frame_set(frame)
            for bone_name, rotation in poses.items():
                pose_bone = rig.pose.bones.get(bone_name)
                if pose_bone:
                    pose_bone.rotation_mode = "XYZ"
                    pose_bone.rotation_euler = rotation
                    pose_bone.keyframe_insert(data_path="rotation_euler", frame=frame, group=bone_name)
        for fcurve in getattr(action, "fcurves", []):
            for keyframe in fcurve.keyframe_points:
                keyframe.interpolation = "LINEAR"
        action.use_fake_user = True
    rig.animation_data.action = idle_action
    scene.frame_set(1)

for rig in created_rigs:
    add_locomotion_actions(rig)

# Export each authored rig separately so the runtime can stream one archetype
# per nearby resident instead of cloning a three-character scene per NPC.
op = bpy.ops.export_scene.gltf
supported = {p.identifier for p in op.get_rna_type().properties}
for rig, mesh, spec in zip(created_rigs, created_meshes, variants):
    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    mesh.select_set(True)
    for child in rig.children:
        child.select_set(True)
    bpy.context.view_layer.objects.active = rig
    target = os.path.join(OUT, "Accra_NPC_" + spec["name"] + ".glb")
    options = {
        "filepath": target, "export_format": "GLB", "use_selection": True,
        "export_apply": False, "export_animations": True, "export_animation_mode": "ACTIONS", "export_nla_strips": False,
    }
    op(**{key: value for key, value in options.items() if key in supported})
    if not os.path.isfile(target) or os.path.getsize(target) < 50_000:
        raise SystemExit("NPC variant GLB missing or unexpectedly small: " + target)
    print("PASS: exported rigged NPC archetype " + spec["name"] + " (" + str(os.path.getsize(target)) + " bytes)")
print("NPC_VARIANT_EXPORTS=3")
