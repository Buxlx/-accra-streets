"""Generate two original TIDEMARK spirit models with distinct silhouettes/material grammars.

Blender 4.x:
  blender --background --python-exit-code 1 --python Tools/blender/generate_tidemark_spirits.py
Outputs separate GLB and FBX files in Exports/. No paid model generation.
"""
import bpy, math, os
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "Exports")
os.makedirs(OUT, exist_ok=True)

def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for material in list(bpy.data.materials):
        bpy.data.materials.remove(material)

def material(name, color, rough=.8, metal=0, transmission=0, emission=None):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if "Transmission Weight" in p.inputs:
        p.inputs["Transmission Weight"].default_value = transmission
    if emission:
        p.inputs["Emission Color"].default_value = (*emission, 1)
        p.inputs["Emission Strength"].default_value = .45
    return m

def smooth(obj, name, mat, bevel=.015):
    obj.name = name
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    if bevel and obj.type == "MESH":
        mod = obj.modifiers.new("Soft sculpted edge", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        obj.modifiers.new("Weighted surface normals", "WEIGHTED_NORMAL")
    return obj

def orb(name, loc, scale, mat, segments=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1, location=loc)
    obj = bpy.context.object
    obj.scale = scale
    return smooth(obj, name, mat, 0)

def tapered(name, a, b, radius_a, radius_b, mat, vertices=24):
    a, b = Vector(a), Vector(b)
    direction = b-a
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius_a, radius2=radius_b, depth=direction.length, location=(a+b)*.5)
    obj = bpy.context.object
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    return smooth(obj, name, mat, .025)

def ribbon(name, points, width, mat):
    curve = bpy.data.curves.new(name + "_Curve", "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 18
    curve.bevel_depth = width
    curve.bevel_resolution = 4
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points)-1)
    for point, co in zip(spline.bezier_points, points):
        point.co = co
        point.handle_left_type = "AUTO"
        point.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj

def halo(name, loc, radius, minor, mat, rotation=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=12, major_radius=radius, minor_radius=minor, location=loc, rotation=rotation)
    return smooth(bpy.context.object, name, mat, 0)

def export_asset(name):
    bpy.ops.object.select_all(action="DESELECT")
    curves = [obj for obj in bpy.context.scene.objects if obj.type == "CURVE"]
    for obj in curves:
        obj.select_set(True)
    if curves:
        bpy.context.view_layer.objects.active = curves[0]
        bpy.ops.object.convert(target="MESH")
    bpy.ops.object.select_all(action="DESELECT")
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            obj.select_set(True)
    selected = [o for o in bpy.context.selected_objects]
    if not selected:
        raise SystemExit("Spirit export contains no renderable geometry: " + name)
    bpy.context.view_layer.objects.active = selected[0]
    gltf = bpy.ops.export_scene.gltf
    supported = {p.identifier for p in gltf.get_rna_type().properties}
    options = {"filepath": os.path.join(OUT, name + ".glb"), "export_format": "GLB", "use_selection": True}
    gltf(**{k:v for k,v in options.items() if k in supported})
    fbx = bpy.ops.export_scene.fbx
    supported = {p.identifier for p in fbx.get_rna_type().properties}
    options = {"filepath": os.path.join(OUT, name + ".fbx"), "use_selection": True, "object_types": {"MESH", "EMPTY"}, "path_mode": "COPY", "embed_textures": True}
    fbx(**{k:v for k,v in options.items() if k in supported})
    path = os.path.join(OUT, name + ".glb")
    if not os.path.isfile(path) or os.path.getsize(path) < 40_000:
        raise SystemExit("Spirit GLB missing or too small: " + path)
    print("PASS: " + name + " (" + str(os.path.getsize(path)) + " bytes)")

# Spirit 1: Tide Wraith — elongated floating silhouette, layered salt membranes,
# sea-glass eyes and long delayed tendrils. Emissive accents remain localised.
clear_scene()
salt = material("TideWraith_Salt_Ceramic", (.69,.72,.65), .58, .08)
brine = material("TideWraith_Deep_Brine", (.035,.12,.14), .28, .22, .18)
sea_glass = material("TideWraith_SeaGlass", (.16,.43,.42), .2, .18, .32, (.10,.38,.34))
copper = material("TideWraith_Oxidised_Copper", (.24,.34,.29), .46, .68)
ink = material("TideWraith_Deep_Indigo", (.035,.045,.09), .35, .25)
orb("TideWraith_Ribcage",(0,0,1.42),(.43,.28,.66),brine)
orb("TideWraith_Abdomen",(0,.015,.91),(.31,.24,.48),salt)
orb("TideWraith_Mask",(0,-.045,2.16),(.29,.20,.38),salt,40,28)
orb("TideWraith_Face_Shadow",(0,-.224,2.15),(.205,.025,.25),ink)
for side in (-1,1):
    orb("TideWraith_Eye",(side*.105,-.252,2.20),(.048,.028,.036),sea_glass,24,16)
    orb("TideWraith_Eye_Pupil",(side*.105,-.278,2.20),(.016,.009,.021),ink,16,10)
    tapered("TideWraith_Crown_Spine",(side*.16,0,2.38),(side*.42,.02,2.88),.085,.008,copper)
    tapered("TideWraith_Arm",(side*.30,0,1.76),(side*.66,-.03,1.14),.105,.055,salt)
    orb("TideWraith_Hand",(side*.68,-.04,1.10),(.09,.08,.12),brine)
    ribbon("TideWraith_Finger_Tendril",[(side*.68,-.04,1.10),(side*.78,-.06,.90),(side*.72,-.08,.67),(side*.86,-.04,.49)],.022,sea_glass)
    ribbon("TideWraith_Mantle_Fin",[(side*.18,.05,1.92),(side*.48,.14,1.76),(side*.76,.20,1.43),(side*.88,.24,1.05)],.045,brine)
    ribbon("TideWraith_Trailing_Membrane",[(side*.12,.20,1.15),(side*.30,.34,.78),(side*.48,.45,.32),(side*.34,.48,.08)],.035,sea_glass)
for i in range(3):
    a=i*math.tau/3
    ribbon("TideWraith_Salt_Tendril_"+str(i),[(math.cos(a)*.12,.18,1.0),(math.cos(a)*.30,.34,.62),(math.cos(a+.4)*.55,.42,.28),(math.cos(a+.8)*.72,.48,.08)],.018,salt)
halo("TideWraith_Broken_Halo",(0,.16,2.67),.52,.025,copper,(.28,.18,.12))
for side in (-1,1):
    orb("TideWraith_Salt_Node",(side*.23,.08,1.65),(.08,.07,.15),salt,20,12)
export_asset("Accra_TideWraith")

# Spirit 2: Copper Threshold — broad grounded guardian with asymmetric shell plates,
# heavy limbs, a carved mask and restrained oxidised-metal focal details.
clear_scene()
storm = material("CopperGuardian_Storm_Charcoal",(.055,.067,.067),.78,.18)
patina = material("CopperGuardian_Oxidised_Copper",(.19,.32,.27),.48,.72)
rust = material("CopperGuardian_Rust",(.34,.12,.065),.62,.42)
stone = material("CopperGuardian_Salt_Stone",(.48,.47,.39),.92,.02)
eye = material("CopperGuardian_Amber_Core",(.72,.26,.055),.22,.18,0,(.95,.16,.025))
orb("CopperGuardian_Torso",(0,0,1.52),(.63,.39,.68),storm)
orb("CopperGuardian_Abdomen",(0,-.02,.92),(.47,.34,.43),stone)
orb("CopperGuardian_Mask",(0,-.19,2.12),(.39,.19,.39),patina,40,28)
orb("CopperGuardian_Face_Plate",(0,-.35,2.08),(.29,.035,.27),storm)
for side in (-1,1):
    orb("CopperGuardian_Eye",(side*.15,-.389,2.16),(.052,.026,.045),eye,24,16)
    tapered("CopperGuardian_Leg",(side*.28,0,.88),(side*.34,-.03,.18),.19,.12,stone)
    orb("CopperGuardian_Foot",(side*.35,-.13,.13),(.22,.34,.13),storm)
    tapered("CopperGuardian_Arm",(side*.48,0,1.79),(side*(.68 if side<0 else .94),-.05,1.02),.19,.11,patina)
    orb("CopperGuardian_Knuckle",(side*(.68 if side<0 else .94),-.06,.96),(.17,.15,.18),rust)
    for claw in range(3):
        x=side*(.65+claw*.10)
        tapered("CopperGuardian_Claw",(x,-.12,.94),(x+side*.05,-.17,.72),.038,.006,storm,16)
# One high shell shoulder and one low broken plate create an asymmetric read.
orb("CopperGuardian_Left_Pauldron",(-.58,.02,1.94),(.38,.43,.28),rust)
orb("CopperGuardian_Right_Plate",(.55,.05,1.73),(.26,.34,.18),patina)
for i in range(5):
    x=-.38+i*.19
    tapered("CopperGuardian_Chest_Rib",(x,-.365,1.78),(x+.035,-.40,1.28),.025,.008,copper if False else patina,12)
# Carved seams and mineral cracks, not random glowing lines.
for side in (-1,1):
    ribbon("CopperGuardian_Mask_Incision",[(side*.04,-.394,2.28),(side*.12,-.40,2.17),(side*.08,-.40,2.04)],.012,rust)
halo("CopperGuardian_Threshold_Ring",(0,.27,1.68),.83,.045,patina,(.1,.28,.04))
halo("CopperGuardian_Broken_Ring",(0,.29,2.24),.53,.026,rust,(.38,-.22,.15))
for side in (-1,1):
    orb("CopperGuardian_Rivet",(side*.42,-.34,1.78),(.045,.025,.045),patina,16,10)
export_asset("Accra_CopperGuardian")
print("TIDEMARK_SPIRIT_EXPORTS=2")
