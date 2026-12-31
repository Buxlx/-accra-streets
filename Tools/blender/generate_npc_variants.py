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
    """Full-body, phase-based gait: weight transfer, pelvis/chest counter-rotation,
    heel/toe articulation, opposing arm swing and a steadier head."""
    import math
    rig.animation_data_create()
    scene = bpy.context.scene

    # Keep each take isolated while it is keyed, then bind it to an NLA
    # strip. Merely creating bpy.data.actions is not enough: unassigned actions
    # are not guaranteed to be exported with the armature into GLB.
    for track in list(rig.animation_data.nla_tracks):
        rig.animation_data.nla_tracks.remove(track)

    def key_pose(action, frame, poses):
        for track in rig.animation_data.nla_tracks:
            track.mute = True
        rig.animation_data.action = action
        scene.frame_set(frame)
        for bone_name, rotation in poses.items():
            pose_bone = rig.pose.bones.get(bone_name)
            if pose_bone:
                pose_bone.rotation_mode = "XYZ"
                pose_bone.rotation_euler = rotation
                pose_bone.keyframe_insert(data_path="rotation_euler", frame=frame, group=bone_name)

    idle = bpy.data.actions.new("Idle")
    generated_actions = [idle]
    for frame, breath in ((1, 0.0), (13, 0.012), (25, 0.0), (37, -0.009), (49, 0.0)):
        key_pose(idle, frame, {
            "pelvis": (0.006, 0.0, 0.012 * math.sin(frame * 0.12)),
            "spine_02": (breath, 0.0, -breath * 0.22),
            "spine_03": (breath * 0.45, 0.0, breath * 0.12),
            "neck": (-breath * 0.18, 0.0, 0.0),
            "head": (-breath * 0.12, 0.0, 0.0),
            "upperarm_L": (0.018, 0.0, -0.075),
            "upperarm_R": (0.012, 0.0, 0.082),
            "calf_L": (0.018, 0.0, 0.0),
            "calf_R": (0.008, 0.0, 0.0),
        })

    def gait_pose(phase, running=False):
        stride = 0.58 if running else 0.34
        knee_peak = 0.82 if running else 0.62
        arm_swing = 0.48 if running else 0.29
        left_knee = 0.07 + knee_peak * max(0.0, -math.sin(phase))
        right_knee = 0.07 + knee_peak * max(0.0, -math.sin(phase + math.pi))
        pelvis_yaw = math.cos(phase) * (0.085 if running else 0.065)
        pelvis_roll = math.sin(phase * 2.0) * (0.028 if running else 0.022)
        counter = -pelvis_yaw * 0.48
        left_ankle = 0.08 * max(0.0, math.cos(phase)) - 0.19 * max(0.0, math.sin(phase - math.pi * 0.5))
        right_ankle = 0.08 * max(0.0, math.cos(phase + math.pi)) - 0.19 * max(0.0, math.sin(phase + math.pi - math.pi * 0.5))
        left_toe = 0.13 * max(0.0, math.sin(phase - math.pi * 0.5))
        right_toe = 0.13 * max(0.0, math.sin(phase + math.pi - math.pi * 0.5))
        left_elbow = 0.18 + max(0.0, math.sin(phase + 0.35)) * (0.30 if running else 0.18)
        right_elbow = 0.18 + max(0.0, math.sin(phase + math.pi + 0.35)) * (0.30 if running else 0.18)
        return {
            "thigh_L": (stride * math.cos(phase), 0.0, 0.0),
            "thigh_R": (stride * math.cos(phase + math.pi), 0.0, 0.0),
            "calf_L": (left_knee, 0.0, 0.0),
            "calf_R": (right_knee, 0.0, 0.0),
            "foot_L": (left_ankle, 0.0, 0.0),
            "foot_R": (right_ankle, 0.0, 0.0),
            "ball_L": (left_toe, 0.0, 0.0),
            "ball_R": (right_toe, 0.0, 0.0),
            "clavicle_L": (0.0, 0.0, -0.022 * math.cos(phase)),
            "clavicle_R": (0.0, 0.0, -0.022 * math.cos(phase + math.pi)),
            "upperarm_L": (-arm_swing * math.cos(phase), 0.0, -0.035),
            "upperarm_R": (-arm_swing * math.cos(phase + math.pi), 0.0, 0.035),
            "lowerarm_L": (-left_elbow, 0.0, -0.015),
            "lowerarm_R": (-right_elbow, 0.0, 0.015),
            "hand_L": (0.0, math.sin(phase + 0.55) * 0.025, -0.012),
            "hand_R": (0.0, math.sin(phase + math.pi + 0.55) * 0.025, 0.012),
            "pelvis": (0.018 + math.cos(phase * 2.0) * 0.012, pelvis_yaw, pelvis_roll),
            "spine_01": (0.0, -pelvis_yaw * 0.22, -pelvis_roll * 0.20),
            "spine_02": (0.012 * math.sin(phase * 2.0), counter, -pelvis_roll * 0.28),
            "spine_03": (0.008 * math.sin(phase * 2.0 + 0.3), counter * 0.42, 0.0),
            "neck": (0.0, -pelvis_yaw * 0.10, 0.0),
            "head": (-0.008 * math.sin(phase * 2.0), -pelvis_yaw * 0.24, 0.0),
        }

    for clip_name, running in (("Walk", False), ("Run", True)):
        action = bpy.data.actions.new(clip_name)
        generated_actions.append(action)
        cycle_frames = 24 if running else 32
        frame_count = 16
        for index in range(frame_count + 1):
            phase = 2.0 * math.pi * index / frame_count
            frame = 1 + round(cycle_frames * index / frame_count)
            key_pose(action, frame, gait_pose(phase, running))

    for action in generated_actions:
        if action is None:
            raise RuntimeError("Missing authored humanoid animation action")
        action.use_fake_user = True
        for fcurve in getattr(action, "fcurves", []):
            for key in fcurve.keyframe_points:
                key.interpolation = "BEZIER"
                key.handle_left_type = "AUTO_CLAMPED"
                key.handle_right_type = "AUTO_CLAMPED"
        # NLA strips give the glTF exporter a concrete, named take for every
        # action. Keep them muted during authoring to prevent pose contamination.
        rig.animation_data.action = None
        track = rig.animation_data.nla_tracks.new()
        track.name = action.name
        track.mute = True
        strip = track.strips.new(action.name, int(action.frame_range[0]), action)
        strip.blend_type = "REPLACE"
        strip.extrapolation = "NOTHING"
    for track in rig.animation_data.nla_tracks:
        track.mute = False
    rig.animation_data.action = None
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
        "export_apply": False, "export_animations": True, "export_animation_mode": "ACTIONS", "export_nla_strips": True,
    }
    op(**{key: value for key, value in options.items() if key in supported})
    if not os.path.isfile(target) or os.path.getsize(target) < 50_000:
        raise SystemExit("NPC variant GLB missing or unexpectedly small: " + target)
    print("PASS: exported rigged NPC archetype " + spec["name"] + " (" + str(os.path.getsize(target)) + " bytes)")
print("NPC_VARIANT_EXPORTS=3")
