"""
Accra Streets — Coastal Neo-Realism district kit generator
Run with Blender 4.x:
  blender --background --python Tools/blender/generate_coastal_block.py
Outputs a modular GLB and FBX into Exports/.
All geometry/materials are authored procedurally; no external paid service required.
"""
import bpy, math, os, random
from mathutils import Vector
random.seed(27)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "Exports")
os.makedirs(OUT, exist_ok=True)

# Clean scene
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials): bpy.data.materials.remove(m)

def mat(name, color, rough=0.8, metallic=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metallic
    return m
PLASTER=mat("M_Sunwashed_Coral_Plaster",(0.56,.30,.20))
CREAM=mat("M_Chalk_Cream",(0.78,.68,.52))
TEAL=mat("M_Faded_Teal",(0.08,.28,.27))
BLUE=mat("M_Faded_Cobalt",(0.08,.19,.34))
DARK=mat("M_Aged_Steel",(0.075,.085,.08),.42,.72)
GLASS=mat("M_Tinted_Glass",(.025,.095,.11),.18,.35)
WOOD=mat("M_Worn_Timber",(.25,.12,.055))
RUST=mat("M_Rust",(0.30,.105,.045),.72,.2)
DUST=mat("M_Laterite_Dust",(.36,.16,.065))
ASPHALT=mat("M_Patched_Asphalt",(.075,.082,.078),.94)
LEAF=mat("M_Tropical_Leaf",(.045,.19,.075),.8)
AMBER=mat("M_Warm_Light",(1.0,.39,.08),.3)
WHITE=mat("M_Faded_White",(.72,.68,.58))

def bevel(obj, amount=.035, seg=2):
    mod=obj.modifiers.new("Soft worn edges","BEVEL"); mod.width=amount; mod.segments=seg
    obj.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return obj

def cube(name, loc, scale, material, edge=.025):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name
    o.dimensions=scale; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:o.data.materials.append(material)
    if edge: bevel(o,edge)
    return o

def cyl(name, loc, radius, depth, material, vertices=16, rot=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc, rotation=rot or (0,0,0))
    o=bpy.context.object; o.name=name
    if material:o.data.materials.append(material)
    bevel(o,.012,2); return o

def cable(name, points, radius=.018, material=DARK):
    c=bpy.data.curves.new(name,"CURVE"); c.dimensions='3D'; c.bevel_depth=radius; c.bevel_resolution=3
    s=c.splines.new('BEZIER'); s.bezier_points.add(len(points)-1)
    for bp,co in zip(s.bezier_points,points):
        bp.co=co; bp.handle_left_type='AUTO'; bp.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); o.data.materials.append(material); return o

def facade_window(x,y,z,w=1.25,h=1.45):
    cube("SM_Window_Recess",(x,y,z),(w+.18,.16,h+.18),DARK,.025)
    cube("SM_Window_Glass",(x,y-.095,z),(w,.035,h),GLASS,.01)
    for xx in (x-w/2,x+w/2): cube("SM_Window_Frame",(xx,y-.13,z),(.055,.08,h+.12),CREAM,.008)
    for zz in (z-h/2,z+h/2): cube("SM_Window_Frame",(x,y-.13,zz),(w+.05,.08,.055),CREAM,.008)
    cube("SM_Window_Mullion",(x,y-.16,z),(.035,.06,h),DARK,.006)
    cube("SM_Window_Sill",(x,y-.20,z-h/2-.08),(w+.22,.30,.09),CREAM,.02)

def balcony(x,y,z,w=2.0):
    cube("SM_Balcony_Slab",(x,y-.52,z),(w,.92,.16),CREAM,.035)
    cube("SM_Balcony_Rail_Top",(x,y-.96,z+.48),(w,.055,.055),DARK,.015)
    for i in range(9):
        xx=x-w/2+i*w/8
        cube("SM_Balcony_Baluster",(xx,y-.96,z+.23),(.035,.045,.48),DARK,.008)

def ac_unit(x,y,z):
    cube("SM_AC_Outdoor_Unit",(x,y-.20,z),(.58,.34,.43),CREAM,.06)
    cyl("SM_AC_Fan",(x,y-.39,z),.14,.035,DARK,24,(math.pi/2,0,0))
    for a in range(4):
        ang=a*math.pi/2
        cube("SM_AC_Grille",(x+math.cos(ang)*.105,y-.414,z+math.sin(ang)*.105),(.018,.018,.20),DARK,.005)

# Ground / street section: 32m x 22m block frontage
cube("SM_Road",(0,5,-.22),(36,13,.42),ASPHALT,.03)
cube("SM_Sidewalk",(0,-2.35,-.08),(36,2.3,.28),CREAM,.04)
cube("SM_Laterite_Ver ge".replace(" ",""),(0,-4.0,-.12),(36,1.2,.18),DUST,.04)
for x in range(-17,18,4):
    cube("SM_Kerb_Stone",(x,-3.55,.02),(3.8,.22,.22),DARK,.025)
# Drain channel with repeated covers and dark recess
cube("SM_Open_Drain",(0,-3.18,-.06),(35,.42,.12),DARK,.01)
for x in range(-17,18,1):
    cube("SM_Drain_Grate",(x,-3.18,.015),(.055,.36,.035),DARK,.006)

# Main mixed-use facade, three distinct bays
for bay,(cx,paint) in enumerate([(-10,PLASTER),(0,CREAM),(10,TEAL)]):
    cube("SM_Building_Bay_%02d"%bay,(cx,-7,5.0),(10.0,1.5,10.0),paint,.06)
    # roof parapet and weathered cap
    cube("SM_Roof_Parapet",(cx,-7,10.1),(10.1,1.7,.42),CREAM,.035)
    # ground-floor shop glazing and roller shutter
    cube("SM_Shop_Shadow_Recess",(cx,-7.84,1.45),(8.7,.18,2.7),DARK,.02)
    cube("SM_Shop_Glass",(cx,-7.96,1.52),(5.6,.055,2.35),GLASS,.01)
    cube("SM_Roller_Shutter",(cx-3.55,-7.97,1.48),(1.15,.08,2.45),RUST,.018)
    for xx in [cx-2.8,cx+2.8]:
        cube("SM_Shop_Pilaster",(xx,-8.03,1.55),(.18,.24,2.95),CREAM,.02)
    # signboard fascia and awning
    cube("SM_Signboard",(cx,-8.02,3.15),(8.4,.20,.64),BLUE if bay==1 else RUST,.025)
    cube("SM_Awning",(cx,-8.42,2.83),(8.65,.95,.12),TEAL if bay==2 else WOOD,.025)
    for xx in range(-4,5):
        cube("SM_Awning_Rib",(cx+xx*.95,-8.43,2.76),(.035,.88,.05),CREAM,.005)
    # upper floors: varied windows and balconies
    for floor,z in enumerate((5.0,8.0)):
        for col,dx in enumerate((-3.0,0,3.0)):
            facade_window(cx+dx,-7.83,z,1.35,1.55)
            if (bay+floor+col)%2==0: balcony(cx+dx,-7.8,z-.82,2.0)
        ac_unit(cx+3.8,-7.85,z+.15)
    # roof water tank, parapet vents
    cyl("SM_Rooftop_Water_Tank",(cx+2.9,-6.8,11.15),.72,1.5,BLUE,24)
    for xx in (-3.8,-1.9,0,1.9,3.8):
        cube("SM_Parapet_Vent",(cx+xx,-7.0,10.58),(.22,.25,.55),DARK,.02)

# Rooftop satellite dishes and aerials
for x in (-13,7,13):
    cyl("SM_Satellite_Dish",(x,-6.2,11.15),.48,.06,WHITE,24,(.3,0,0))
    cyl("SM_Aerial_Mast",(x,-6.2,11.7),.035,1.1,DARK,10)

# Utility poles and sagging cables across the street
for x in (-16,0,16):
    cyl("SM_Utility_Pole",(x,-1.2,5.1),.13,10.2,WOOD,12)
    for z in (8.4,8.8,9.2):
        cube("SM_Cross_Arm",(x,-1.2,z),(1.35,.12,.12),DARK,.02)
for z in (8.45,8.85,9.25):
    cable("SM_Overhead_Cable", [(-16,-1.2,z),( -8,-1.0,z-.65),(0,-1.2,z-.85),(8,-1.0,z-.55),(16,-1.2,z)],.022,DARK)

# Roadside kiosk with shutters, service opening, cooler, shelves and stock
cube("SM_Kiosk_Core",(-12,-3.0,1.55),(3.0,1.7,3.0),TEAL,.06)
cube("SM_Kiosk_Roof",(-12,-3.0,3.15),(3.35,2.05,.16),RUST,.04)
cube("SM_Kiosk_Counter",(-12,-3.9,1.15),(2.7,.16,.16),WOOD,.02)
cube("SM_Kiosk_Service_Window",(-12,-3.88,2.15),(1.8,.08,1.0),DARK,.015)
for x in (-12.7,-12.25,-11.8,-11.35):
    for z in (1.95,2.25,2.55):
        cube("SM_Kiosk_Stock",(x,-3.98,z),(.22,.12,.22),[AMBER,BLUE,CREAM,RUST][int(abs(x*10+z*10))%4],.018)
cube("SM_Kiosk_Cooler",(-13.05,-3.45,1.0),(.52,.55,1.65),CREAM,.05)
cube("SM_Kiosk_Cooler_Glass",(-13.05,-3.74,1.0),(.40,.035,1.35),GLASS,.01)

# Roadside stools, crates, tyres, and a small mechanic bay
for i in range(3):
    x=-5+i*.75
    cyl("SM_Plastic_Stool_Seat",(x,-2.2,.55),.27,.12,BLUE,20)
    for a in range(3):
        ang=a*2*math.pi/3
        cyl("SM_Stool_Leg",(x+math.cos(ang)*.18,-2.2+math.sin(ang)*.18,.28),.035,.55,DARK,8)
for i in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=.42,minor_radius=.13,major_segments=24,minor_segments=10,location=(5+i*.9,-2.5,.35))
    o=bpy.context.object; o.name="SM_Stacked_Tyre"; o.data.materials.append(DARK)
for x in (8,9.0):
    cube("SM_Plastic_Crate",(x,-2.45,.45),(.72,.68,.78),BLUE,.035)

# Tropical tree trunks and layered leaf clusters
for x in (-17,17):
    cyl("SM_Tropical_Tree_Trunk",(x,-2.0,3.0),.22,6.0,WOOD,12)
    for i in range(7):
        ang=i*2*math.pi/7
        leaf=cyl("SM_Tropical_Crown_Leaf",(x+math.cos(ang)*1.0,-2+math.sin(ang)*.7,5.7+random.random()*.5),.22,2.6,LEAF,8,(.55*math.sin(ang),.55*math.cos(ang),ang))
        leaf.scale=(.7,.7,1.6)

# Practical shop lights
for x in (-14,-7,-2,6,14):
    cube("SM_Shop_Light_Housing",(x,-8.45,3.0),(.28,.18,.10),DARK,.015)
    cube("SM_Shop_Light_Diffuser",(x,-8.55,2.94),(.22,.05,.035),AMBER,.01)

# Export all scene geometry as GLB and FBX
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"Accra_Coastal_Block.glb"),export_format='GLB',use_selection=True,export_apply=True)
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT,"Accra_Coastal_Block.fbx"),use_selection=True,apply_scale_options='FBX_SCALE_ALL',bake_space_transform=False)
print("Exported Accra_Coastal_Block.glb and .fbx to", OUT)
