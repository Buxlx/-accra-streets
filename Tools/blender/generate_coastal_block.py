"""
Accra Streets — Coastal Neo-Realism district kit generator
Run with Blender 4.x:
  blender --background --python Tools/blender/generate_coastal_block.py
Outputs a modular GLB and FBX into Exports/.
All geometry/materials are authored procedurally; no external paid service required.
"""
import bpy, math, os, random


def export_fbx_compat(filepath, **requested):
    """Call the installed Blender FBX operator using only supported options."""
    operator = bpy.ops.export_scene.fbx
    supported = {p.identifier for p in operator.get_rna_type().properties}
    options = {key: value for key, value in requested.items() if key in supported}
    options["filepath"] = filepath
    operator(**options)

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

# Tropical palms: tapered trunks, curved fronds and a single efficient leaflet mesh.
for tree_x in (-17,17):
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=.28, radius2=.12, depth=6.4, location=(tree_x,-2.0,3.2))
    trunk=bpy.context.object; trunk.name="SM_Tropical_Palm_Trunk"; trunk.data.materials.append(WOOD)
    frond_verts=[]; frond_faces=[]
    crown_z=6.15
    for frond_i in range(9):
        angle=frond_i*math.tau/9
        dx,dy=math.cos(angle),math.sin(angle)
        pts=[(tree_x,-2.0,crown_z),
             (tree_x+dx*.75,-2.0+dy*.55,crown_z+.18),
             (tree_x+dx*1.55,-2.0+dy*1.10,crown_z-.30),
             (tree_x+dx*2.25,-2.0+dy*1.55,crown_z-.95)]
        cable("SM_Palm_Frond_Rachis",pts,.028,LEAF)
        for side in (-1,1):
            for k in range(1,13):
                t=k/13
                cx=tree_x+dx*(.20+t*1.85)
                cy=-2.0+dy*(.14+t*1.30)
                cz=crown_z+.12-t*.88
                lateral=side*(.10+.35*math.sin(t*math.pi))
                lx=-dy*lateral; ly=dx*lateral
                length=.46*(1-.35*t)
                tip=(cx+lx+dx*length,cy+ly+dy*length,cz-.20)
                base=(cx,cy,cz)
                mid=((base[0]+tip[0])*.5,(base[1]+tip[1])*.5,(base[2]+tip[2])*.5+.045)
                w=.045
                idx=len(frond_verts)
                frond_verts.extend([
                    (base[0]-dy*w,base[1]+dx*w,base[2]),
                    (mid[0]-dy*w*.6,mid[1]+dx*w*.6,mid[2]),
                    tip,
                    (mid[0]+dy*w*.6,mid[1]-dx*w*.6,mid[2]),
                    (base[0]+dy*w,base[1]-dx*w,base[2])
                ])
                frond_faces.extend([(idx,idx+1,idx+2),(idx,idx+2,idx+3),(idx,idx+3,idx+4)])
    mesh=bpy.data.meshes.new("Palm_Leaflet_Mesh"); mesh.from_pydata(frond_verts,[],frond_faces); mesh.materials.append(LEAF)
    crown=bpy.data.objects.new("SM_Palm_Leaflet_Canopy",mesh); bpy.context.collection.objects.link(crown)
    for side in (-1,1):
        cyl("SM_Palm_Coconut",(tree_x+side*.12,-2.0,crown_z-.18),.13,.20,WOOD,12)

# Practical shop lights
for x in (-14,-7,-2,6,14):
    cube("SM_Shop_Light_Housing",(x,-8.45,3.0),(.28,.18,.10),DARK,.015)
    cube("SM_Shop_Light_Diffuser",(x,-8.55,2.94),(.22,.05,.035),AMBER,.01)


# COASTAL REALISM PASS: weathered PBR, lived-in details and cinematic preview.
def weathered_surface(material, scale=6.5, strength=.14):
    nt=material.node_tree; nodes=nt.nodes; links=nt.links
    bsdf=nodes.get("Principled BSDF")
    tex=nodes.new("ShaderNodeTexCoord")
    noise=nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value=scale
    noise.inputs["Detail"].default_value=5.0
    noise.inputs["Roughness"].default_value=.72
    links.new(tex.outputs["Generated"],noise.inputs["Vector"])
    ramp=nodes.new("ShaderNodeValToRGB")
    base=bsdf.inputs["Base Color"].default_value
    ramp.color_ramp.elements[0].color=(base[0]*(1-strength),base[1]*(1-strength),base[2]*(1-strength),1)
    ramp.color_ramp.elements[1].color=(min(1,base[0]*(1+strength)),min(1,base[1]*(1+strength)),min(1,base[2]*(1+strength)),1)
    links.new(noise.outputs["Fac"],ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"],bsdf.inputs["Base Color"])
    bump=nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=.10
    bump.inputs["Distance"].default_value=.025
    links.new(noise.outputs["Fac"],bump.inputs["Height"])
    links.new(bump.outputs["Normal"],bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value=.78
for surface in (PLASTER,CREAM,TEAL,BLUE,DARK,WOOD,RUST,DUST,ASPHALT):
    weathered_surface(surface,4.2 if surface==ASPHALT else 6.5,.20 if surface in (PLASTER,CREAM) else .12)

# Individual shutter ribs catch highlights instead of reading as flat slabs.
for bay_x in (-10,0,10):
    for i in range(19):
        cube("SM_Shutter_Slat",(bay_x-3.55,-8.025,.34+i*.125),(1.13,.035,.018),DARK,.004)

# Fictional original shop lettering, no real-world trademarks.
for x,label,ink in [(-10,"COASTAL MART",WHITE),(0,"KASA WORKS",CREAM),(10,"PALM & PEPPER",WHITE)]:
    font=bpy.data.curves.new("TXT_Fictional_Shop_Sign","FONT")
    font.body=label; font.align_x='CENTER'; font.size=.34; font.extrude=.002
    obj=bpy.data.objects.new("TXT_Fictional_Shop_Sign",font)
    bpy.context.collection.objects.link(obj)
    obj.location=(x,-8.145,3.06); obj.rotation_euler=(math.pi/2,0,0)
    obj.data.materials.append(ink)

# Security grille bars and balcony laundry establish lived-in scale.
for bx in (-10,0,10):
    for z in (5.0,8.0):
        for dx in (-3.0,0,3.0):
            for bar in (-.52,-.26,0,.26,.52):
                cube("SM_Window_Security_Bar",(bx+dx+bar,-8.015,z),(.022,.035,1.36),DARK,.004)
    for dx,cloth in [(-2.55,PLASTER),(2.55,BLUE)]:
        cube("SM_Balcony_Laundry",(bx+dx,-8.92,7.48),(1.0,.035,.72),cloth,.012)

# Asphalt repairs and shallow rain pools.
for x,y,w,h in [(-13,2,2.4,1.1),(-7,6,1.6,.7),(3,1,3.0,.8),(12,7,2.0,1.0)]:
    patch=cube("SM_Asphalt_Repair",(x,y,.006),(w,h,.018),DARK,.10)
    patch.rotation_euler[2]=random.uniform(-.16,.16)
puddle_mat=mat("M_Rain_Puddle",(.035,.075,.075),.12,.18)
for x,y,rx,ry in [(-9,4,.9,.34),(2,7,1.2,.42),(11,3,.65,.28)]:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=12,location=(x,y,.018))
    puddle=bpy.context.object; puddle.name="SM_Shallow_Rain_Puddle"
    puddle.scale=(rx,ry,.012)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    puddle.data.materials.append(puddle_mat)

# Subtle runoff streaks below parapets.
stain_mat=mat("M_Monsoon_Runoff_Stain",(.20,.16,.12),.98)
for x in (-14.2,-5.8,4.3,13.8):
    for j in range(3):
        cube("SM_Wall_Runoff_Stain",(x+j*.16,-7.765,1.9-random.random()*.35),
             (.035,.012,random.uniform(.45,1.0)),stain_mat,.012)

# STREET BLOCK LAYOUT PASS: put the carriageway and public realm on the
# street-facing side of the shopfronts, not hidden behind the buildings.
for obj in bpy.context.scene.objects:
    name = obj.name
    if name.startswith(("SM_Road", "SM_Asphalt_Repair", "SM_Shallow_Rain_Puddle")):
        obj.location.y -= 24.0
    elif name.startswith("SM_Sidewalk"):
        obj.location.y -= 8.3
    elif name.startswith("SM_Laterite_Verge"):
        obj.location.y -= 9.2
    elif name.startswith("SM_Kerb_Stone"):
        obj.location.y -= 7.8
    elif name.startswith(("SM_Open_Drain", "SM_Drain_Grate")):
        obj.location.y -= 9.1
    elif name.startswith(("SM_Utility_Pole", "SM_Cross_Arm", "SM_Overhead_Cable")):
        obj.location.y -= 12.2
    elif name.startswith("SM_Kiosk"):
        obj.location.y -= 7.0
    elif name.startswith(("SM_Plastic_Stool", "SM_Stool_Leg")):
        obj.location.y -= 8.3
    elif name.startswith(("SM_Stacked_Tyre", "SM_Plastic_Crate")):
        obj.location.y -= 10.2
    elif name.startswith(("SM_Tropical_Palm", "SM_Palm_")):
        obj.location.y -= 9.4

# STREET SURFACE DETAIL PASS: faded markings, paver joints and a repaired speed hump.
road_marking = mat("M_Faded_Road_Marking", (0.62, 0.59, 0.50), 0.92)
for dash_x in range(-17, 18, 4):
    if -9.0 < dash_x < 4.0:
        continue
    cube("SM_Road_Centre_Dash", (dash_x, -19.0, 0.002), (1.75, 0.12, 0.018), road_marking, 0.012)

for stripe_index in range(8):
    stripe_x = -8.2 + stripe_index * 1.45
    cube("SM_Pedestrian_Crossing_Stripe", (stripe_x, -19.0, 0.004),
         (0.72, 10.4, 0.018), road_marking, 0.012)

# Raised speed table with worn alternating paint, separate from collision proxy.
speed_bump = cube("SM_Speed_Hump_Base", (11.5, -19.0, 0.045), (0.62, 11.8, 0.11), DARK, 0.10)
for stripe_index in range(10):
    y = -24.2 + stripe_index * 1.15
    if stripe_index % 2 == 0:
        cube("SM_Speed_Hump_Worn_Paint", (11.5, y, 0.108), (0.60, 0.56, 0.025), AMBER, 0.035)

# Sidewalk slab joints add scale and break up the single broad concrete surface.
for joint_x in range(-17, 18):
    cube("SM_Sidewalk_Paver_Joint", (joint_x, -10.65, 0.067), (0.022, 2.05, 0.012), DUST, 0.003)
for crack_x, crack_y in [(-14.4,-10.2),(-4.3,-11.0),(5.7,-10.0),(14.2,-11.1)]:
    cable("SM_Sidewalk_Hairline_Crack",
          [(crack_x,crack_y,0.069),(crack_x+0.20,crack_y+0.06,0.069),
           (crack_x+0.32,crack_y-0.03,0.069)],0.008,DARK)

# Street lamps mounted toward the carriageway on the utility-pole line.
for lamp_x in (-16, 0, 16):
    cube("SM_Street_Lamp_Arm", (lamp_x, -14.5, 9.35), (0.12, 2.1, 0.10), DARK, 0.025)
    cube("SM_Street_Lamp_Housing", (lamp_x, -15.6, 9.28), (0.62, 0.42, 0.16), DARK, 0.06)
    cube("SM_Street_Lamp_Diffuser", (lamp_x, -15.6, 9.18), (0.48, 0.30, 0.035), AMBER, 0.018)
    lamp_data = bpy.data.lights.new("L_Street_Lamp_Warm", "POINT")
    lamp_data.energy = 65
    lamp_data.color = (1.0, 0.58, 0.31)
    lamp_data.shadow_soft_size = 1.0
    lamp_obj = bpy.data.objects.new("L_Street_Lamp_Warm", lamp_data)
    bpy.context.collection.objects.link(lamp_obj)
    lamp_obj.location = (lamp_x, -15.6, 8.9)

# Dusk practicals and humid coastal sky for a high-quality review render.
for x in (-14,-7,-2,6,14):
    light_data=bpy.data.lights.new("L_Shop_Warm_Practical","POINT")
    light_data.energy=85; light_data.color=(1.0,.48,.22); light_data.shadow_soft_size=.55
    lamp=bpy.data.objects.new("L_Shop_Warm_Practical",light_data)
    bpy.context.collection.objects.link(lamp); lamp.location=(x,-8.9,2.8)
world=bpy.data.worlds.new("W_Coastal_Humid_Sky") if not bpy.data.worlds else bpy.data.worlds[0]
bpy.context.scene.world=world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs["Color"].default_value=(.19,.29,.36,1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value=.42
sun_data=bpy.data.lights.new("L_Tropical_Late_Afternoon","SUN")
sun_data.energy=2.2; sun_data.angle=math.radians(18)
sun=bpy.data.objects.new("L_Tropical_Late_Afternoon",sun_data)
bpy.context.collection.objects.link(sun)
sun.rotation_euler=(math.radians(28),math.radians(-24),math.radians(-28))
camera_data=bpy.data.cameras.new("CAM_Coastal_Block_Hero")
camera=bpy.data.objects.new("CAM_Coastal_Block_Hero",camera_data)
bpy.context.collection.objects.link(camera)
camera.location=(24,-52,17.0)
direction=Vector((0,-14.5,4.6))-Vector(camera.location)
camera.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
camera_data.lens=36
scene=bpy.context.scene; scene.camera=camera
scene.render.engine='CYCLES'
scene.cycles.samples=32
scene.cycles.device='CPU'
scene.cycles.use_denoising=False
scene.render.resolution_x=1920; scene.render.resolution_y=1080
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.filepath=os.path.join(OUT,"Accra_Coastal_Block_Preview.png")
scene.view_settings.view_transform='AgX'
bpy.ops.render.render(write_still=True)

# GLB/FBX cannot preserve arbitrary Blender Noise/ColorRamp graphs. Rather
# than flattening every surface to one colour (the old export path), bake
# deterministic, seamless tileable PBR maps into packed image textures. This
# keeps the beauty render procedural while the shipped game assets retain
# albedo, roughness, metallic and tangent-space normal detail.
from array import array

def make_tileable_surface_maps(material, seed, resolution=256):
    bsdf = material.node_tree.nodes.get("Principled BSDF")
    base = tuple(float(v) for v in material.diffuse_color[:3])
    rough_base = float(bsdf.inputs["Roughness"].default_value)
    metal_base = float(bsdf.inputs["Metallic"].default_value)

    # Periodic multi-frequency field: seamless at all four texture borders.
    heights = [[0.0] * resolution for _ in range(resolution)]
    for y in range(resolution):
        v = y / resolution
        for x in range(resolution):
            u = x / resolution
            value = 0.0
            for octave, amplitude in ((3, .42), (7, .25), (15, .16), (31, .10), (61, .07)):
                phase_a = seed * .173 + octave * .71
                phase_b = seed * .319 + octave * 1.13
                value += amplitude * (
                    math.sin(math.tau * (octave * u + phase_a)) *
                    math.cos(math.tau * (octave * v + phase_b))
                )
            heights[y][x] = value

    albedo_pixels = array("f")
    rough_pixels = array("f")
    metal_pixels = array("f")
    normal_pixels = array("f")
    for y in range(resolution):
        ym, yp = (y - 1) % resolution, (y + 1) % resolution
        for x in range(resolution):
            xm, xp = (x - 1) % resolution, (x + 1) % resolution
            h = heights[y][x]
            detail = max(-1.0, min(1.0, h * 1.65))
            wear = max(0.0, min(1.0, .5 + detail * .5))
            albedo_variation = .82 + .18 * wear
            albedo_pixels.extend((
                max(0.0, min(1.0, base[0] * albedo_variation)),
                max(0.0, min(1.0, base[1] * albedo_variation)),
                max(0.0, min(1.0, base[2] * albedo_variation)),
                1.0
            ))
            rough = max(.18, min(1.0, rough_base + detail * .075))
            rough_pixels.extend((rough, rough, rough, 1.0))
            metal = max(0.0, min(1.0, metal_base + detail * .025))
            metal_pixels.extend((metal, metal, metal, 1.0))
            dx = (heights[y][xp] - heights[y][xm]) * 2.6
            dy = (heights[yp][x] - heights[ym][x]) * 2.6
            nx, ny, nz = -dx, -dy, 1.0
            inv_len = 1.0 / math.sqrt(nx * nx + ny * ny + nz * nz)
            normal_pixels.extend((
                nx * inv_len * .5 + .5,
                ny * inv_len * .5 + .5,
                nz * inv_len * .5 + .5,
                1.0
            ))

    def packed_image(suffix, pixels, colorspace):
        image = bpy.data.images.new(
            material.name + "_" + suffix,
            width=resolution, height=resolution, alpha=True,
            float_buffer=False
        )
        image.pixels.foreach_set(pixels)
        image.colorspace_settings.name = colorspace
        image.pack()
        return image

    return (
        packed_image("T_Albedo", albedo_pixels, "sRGB"),
        packed_image("T_Roughness", rough_pixels, "Non-Color"),
        packed_image("T_Metallic", metal_pixels, "Non-Color"),
        packed_image("T_Normal", normal_pixels, "Non-Color"),
    )

def build_exportable_pbr_textures():
    for index, material in enumerate(list(bpy.data.materials)):
        if not material.use_nodes:
            continue
        nodes = material.node_tree.nodes
        links = material.node_tree.links
        bsdf = nodes.get("Principled BSDF")
        if bsdf is None:
            continue
        albedo, roughness, metallic, normal = make_tileable_surface_maps(
            material, seed=27 + index * 19
        )
        for socket_name, image, label in (
            ("Base Color", albedo, "T_Albedo"),
            ("Roughness", roughness, "T_Roughness"),
            ("Metallic", metallic, "T_Metallic"),
        ):
            socket = bsdf.inputs.get(socket_name)
            if socket is None:
                continue
            for link in list(socket.links):
                links.remove(link)
            texture = nodes.new("ShaderNodeTexImage")
            texture.name = material.name + "_" + label
            texture.label = label + " (packed game texture)"
            texture.image = image
            texture.extension = "REPEAT"
            links.new(texture.outputs["Color"], socket)

        normal_input = bsdf.inputs.get("Normal")
        if normal_input is not None:
            for link in list(normal_input.links):
                links.remove(link)
            normal_texture = nodes.new("ShaderNodeTexImage")
            normal_texture.name = material.name + "_T_Normal"
            normal_texture.label = "T_Normal (packed tangent-space normal)"
            normal_texture.image = normal
            normal_texture.extension = "REPEAT"
            normal_map = nodes.new("ShaderNodeNormalMap")
            normal_map.space = "TANGENT"
            links.new(normal_texture.outputs["Color"], normal_map.inputs["Color"])
            links.new(normal_map.outputs["Normal"], normal_input)

build_exportable_pbr_textures()

# Export all scene geometry as GLB and FBX
bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.context.scene.objects:
    if obj.type in {'MESH','CURVE'}:
        obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"Accra_Coastal_Block.glb"),export_format='GLB',use_selection=True,export_apply=True)
# Keep generated PBR images alongside the native FBX handoff as well as
# embedded in GLB, so Unreal imports do not silently lose material maps.
export_fbx_compat(
    os.path.join(OUT,"Accra_Coastal_Block.fbx"),
    apply_scale_options='FBX_SCALE_ALL',
    bake_space_transform=False,
    path_mode='COPY',
    embed_textures=True
)
print("Exported Accra_Coastal_Block.glb and .fbx to", OUT)
