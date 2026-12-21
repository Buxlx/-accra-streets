"""
Accra Streets — original fictional trotro hero vehicle.
Blender 5.x / 4.x. Produces a detailed, game-ready GLB + FBX source mesh.
Dimensions are authored in metres; vehicle faces +X.
"""
import bpy, math, os


def export_fbx_compat(filepath, **requested):
    """Call the installed Blender FBX operator using only supported options."""
    operator = bpy.ops.export_scene.fbx
    supported = {p.identifier for p in operator.get_rna_type().properties}
    options = {key: value for key, value in requested.items() if key in supported}
    options["filepath"] = filepath
    operator(**options)

from mathutils import Vector
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"Exports"); os.makedirs(OUT,exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
def material(name,color,metal=0.0,rough=.5):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1); p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
    return m
PAINT=material("M_Trotro_Faded_Cobalt",(.035,.16,.31),.18,.38)
CREAM=material("M_Trotro_Warm_Ivory",(.82,.72,.55),0,.66)
GLASS=material("M_Trotro_Tinted_Glass",(.012,.045,.06),.35,.16)
RUBBER=material("M_Tyre_Rubber",(.018,.022,.021),0,.88)
METAL=material("M_Brushed_Steel",(.22,.25,.24),.78,.34)
DARK=material("M_Grille_Charcoal",(.025,.03,.03),.25,.5)
LIGHT=material("M_Headlamp",(.92,.75,.42),.1,.22)
RED=material("M_Tail_Lamp",(.55,.018,.012),.05,.28)
SEAT=material("M_Seat_Fabric",(.16,.12,.09),0,.9)
INK=material("M_Livery_Coral",(.72,.20,.10),.05,.48)
def cube(name,loc,dim,mat,bevel=.03):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if mat:o.data.materials.append(mat)
    if bevel:
        b=o.modifiers.new("Rounded stamped edges","BEVEL"); b.width=bevel; b.segments=3
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o
def cyl(name,loc,r,depth,mat,rot=(0,0,0),verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=loc,rotation=rot)
    o=bpy.context.object; o.name=name
    if mat:o.data.materials.append(mat)
    b=o.modifiers.new("Edge chamfer","BEVEL"); b.width=.012; b.segments=2
    o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o
def torus(name,loc,major,minor,mat,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=40,minor_segments=12,location=loc,rotation=rot)
    o=bpy.context.object; o.name=name; o.data.materials.append(mat); return o
def text_obj(body,loc,size,mat):
    c=bpy.data.curves.new("Livery_Lettering","FONT"); c.body=body; c.size=size; c.extrude=.001
    o=bpy.data.objects.new("TXT_"+body.replace(" ","_"),c); bpy.context.collection.objects.link(o); o.location=loc; o.data.materials.append(mat); return o

# Chassis, lower sill, body shell and roof crown.
cube("SM_Trotro_Chassis",(0,0,.78),(4.75,1.82,.42),DARK,.10)
cube("SM_Trotro_Body",(0,0,1.55),(4.62,1.94,1.72),PAINT,.22)
cube("SM_Trotro_Roof",(0,0,2.46),(4.25,1.88,.20),CREAM,.10)
cube("SM_Trotro_Beltline",(0,-.985,1.10),(4.25,.045,.12),INK,.025)
cube("SM_Trotro_Front_Bumper",(2.34,0,.72),(.20,2.02,.20),METAL,.05)
cube("SM_Trotro_Rear_Bumper",(-2.34,0,.72),(.20,2.02,.20),METAL,.05)
# Front windshield and rear glass.
cube("SM_Trotro_Windshield",(2.02,0,1.92),(.055,1.62,.88),GLASS,.07)
cube("SM_Trotro_Rear_Glass",(-2.02,0,1.93),(.055,1.55,.72),GLASS,.06)
# Side windows, pillars, sliding door seam and handles.
for side in (-1,1):
    y=side*.986
    for x in (-1.38,-.48,.42,1.24):
        cube("SM_Trotro_Side_Window",(x,y,2.03),(.70,.045,.64),GLASS,.06)
        cube("SM_Trotro_Window_Rubber",(x,y-side*.026,2.03),(.76,.025,.70),DARK,.045)
    for x in (-1.86,-.90,0,.90,1.82):
        cube("SM_Trotro_Pillar",(x,y-side*.018,2.03),(.065,.055,.80),CREAM,.018)
    cube("SM_Trotro_Sliding_Door_Seam",(-.18,y-side*.012,1.55),(.018,.025,1.45),DARK,.004)
    cube("SM_Trotro_Door_Handle",(.35,y-side*.045,1.47),(.20,.035,.045),METAL,.018)
    # Mirrors on sturdy arms.
    cube("SM_Trotro_Mirror_Arm",(1.82,side*1.10,1.92),(.08,.32,.06),METAL,.02)
    cube("SM_Trotro_Side_Mirror",(1.82,side*1.27,2.02),(.12,.10,.24),DARK,.035)
# Front fascia, grille, lamps, indicators and fictional plate.
cube("SM_Trotro_Front_Fascia",(2.355,0,1.16),(.07,1.45,.34),CREAM,.04)
cube("SM_Trotro_Grille",(2.40,0,1.13),(.035,.72,.17),DARK,.025)
for i in range(9):
    cube("SM_Trotro_Grille_Slat",(2.425,-.32+i*.08,1.13),(.018,.018,.15),METAL,.006)
for y in (-.68,.68):
    cyl("SM_Trotro_Headlamp",(2.42,y,1.28),.15,.05,LIGHT,(0,math.pi/2,0))
    cube("SM_Trotro_Indicator",(2.425,y,1.00),(.035,.18,.07),RED,.02)
cube("SM_Trotro_Number_Plate",(2.43,0,.88),(.025,.48,.12),DARK,.012)
text_obj("AS-204",(2.448,-.18,.85),.085,CREAM)
# Rear lamps.
for y in (-.70,.70):
    cube("SM_Trotro_Rear_Lamp",(-2.39,y,1.20),(.06,.18,.42),RED,.025)
# Wheels: rubber, sidewall, steel hub, lug nuts and arches.
for x in (-1.48,1.48):
    for side in (-1,1):
        y=side*1.00
        torus("SM_Trotro_Tyre",(x,y,.72),.39,.15,RUBBER,(math.pi/2,0,0))
        torus("SM_Trotro_Sidewall_Ring",(x,y-side*.018,.72),.29,.025,METAL,(math.pi/2,0,0))
        cyl("SM_Trotro_Wheel_Hub",(x,y-side*.045,.72),.255,.10,METAL,(math.pi/2,0,0))
        cyl("SM_Trotro_Hub_Cap",(x,y-side*.105,.72),.10,.025,DARK,(math.pi/2,0,0))
        for n in range(8):
            a=n*math.tau/8
            cyl("SM_Trotro_Lug_Nut",(x+math.cos(a)*.19,y-side*.11,.72+math.sin(a)*.19),.022,.025,CREAM,(math.pi/2,0,0),12)
# Wheel arch trim and mudflaps.
for x in (-1.48,1.48):
    for side in (-1,1):
        cube("SM_Trotro_Mudflap",(x-.18,side*1.00,.35),(.36,.045,.42),RUBBER,.03)
# Interior floor, dashboard, front seats and passenger bench rows.
cube("SM_Trotro_Interior_Floor",(0,0,1.05),(3.95,1.50,.10),DARK,.02)
cube("SM_Trotro_Dashboard",(1.52,0,1.58),(.55,1.48,.20),DARK,.04)
for y in (-.48,.48):
    cube("SM_Trotro_Front_Seat_Cushion",(1.02,y,1.25),(.62,.58,.18),SEAT,.08)
    cube("SM_Trotro_Front_Seat_Back",(.78,y,1.58),(.16,.58,.62),SEAT,.08)
for x in (-.30,-1.10):
    cube("SM_Trotro_Passenger_Bench",(x,0,1.27),(.48,1.36,.18),SEAT,.07)
    cube("SM_Trotro_Bench_Back",(x-.19,0,1.55),(.16,1.36,.48),SEAT,.07)
# Steering wheel and gear lever.
torus("SM_Trotro_Steering_Wheel",(1.48,-.48,1.72),.22,.025,DARK,(math.pi/2,0,0))
cyl("SM_Trotro_Gear_Lever",(1.20,-.40,1.38),.025,.35,METAL)
# Roof rack and marker lamps.
for y in (-.68,.68):
    cube("SM_Trotro_Roof_Rack_Rail",(0,y,2.65),(3.45,.045,.08),METAL,.02)
for x in (-1.65,-.85,0,.85,1.65):
    cube("SM_Trotro_Roof_Rack_Crossbar",(x,0,2.65),(.045,1.42,.07),METAL,.02)
for y in (-.65,.65):
    for x in (-1.75,1.75):
        cube("SM_Trotro_Roof_Marker_Light",(x,y,2.53),(.16,.08,.045),LIGHT,.02)
# Distinct fictional side livery, restrained rather than cartoonish.
for side in (-1,1):
    y=side*1.015
    cube("SM_Trotro_Livery_Stripe",(-.05,y,1.20),(3.75,.025,.12),INK,.025)
    # Decorative geometric route motif.
    for i in range(5):
        cube("SM_Trotro_Livery_Motif",(-1.55+i*.18,y-side*.018,1.37),(.10,.018,.10),CREAM,.012)
# Camera and light for vehicle preview.
world=bpy.data.worlds.new("W_Vehicle_Studio") if not bpy.data.worlds else bpy.data.worlds[0]
bpy.context.scene.world=world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs["Color"].default_value=(.16,.22,.28,1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value=.5
sun_data=bpy.data.lights.new("L_Vehicle_Key","AREA"); sun_data.energy=1800; sun_data.shape='DISK'; sun_data.size=7
sun=bpy.data.objects.new("L_Vehicle_Key",sun_data); bpy.context.collection.objects.link(sun); sun.location=(3,-5,7)
cam_data=bpy.data.cameras.new("CAM_Trotro_Hero"); cam=bpy.data.objects.new("CAM_Trotro_Hero",cam_data)
bpy.context.collection.objects.link(cam); cam.location=(6,-8,4)
direction=Vector((0,0,1.35))-Vector(cam.location); cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler(); cam_data.lens=55
scene=bpy.context.scene; scene.camera=cam; scene.render.engine='CYCLES'
scene.cycles.samples=24
scene.cycles.device='CPU'
scene.cycles.use_denoising=False; scene.render.resolution_x=1280; scene.render.resolution_y=720
scene.render.image_settings.file_format='PNG'; scene.render.filepath=os.path.join(OUT,"Accra_Trotro_Preview.png")
scene.view_settings.view_transform='AgX'; bpy.ops.render.render(write_still=True)
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type in {"MESH","CURVE"}: obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"Accra_Trotro_Hero.glb"),export_format="GLB",use_selection=True,export_apply=True)
export_fbx_compat(os.path.join(OUT,"Accra_Trotro_Hero.fbx"), apply_scale_options="FBX_SCALE_ALL")
# Compose the exported hero vehicle into the exported district mesh for a
# gameplay-distance street review. This is a Blender asset assembly preview,
# not an Unreal runtime screenshot.
district_glb = os.path.join(OUT, "Accra_Coastal_Block.glb")
if os.path.isfile(district_glb):
    bpy.ops.import_scene.gltf(filepath=district_glb)

    vehicle_meshes = [
        obj for obj in bpy.context.scene.objects
        if obj.name.startswith(("SM_Trotro", "TXT_"))
    ]
    if vehicle_meshes:
        bounds = [
            obj.matrix_world @ Vector(corner)
            for obj in vehicle_meshes
            for corner in obj.bound_box
        ]
        min_z = min(point.z for point in bounds)
        center_x = (min(point.x for point in bounds) + max(point.x for point in bounds)) * 0.5
        center_y = (min(point.y for point in bounds) + max(point.y for point in bounds)) * 0.5
        offset = Vector((4.0 - center_x, -19.0 - center_y, -min_z))
        vehicle_set = set(vehicle_meshes)
        roots = [obj for obj in vehicle_meshes if obj.parent not in vehicle_set]
        for obj in roots:
            obj.location += offset

    # Add the generated market/street-prop set to the same composition,
    # positioned along the public sidewalk in front of the shopfronts.
    props_glb = os.path.join(OUT, "Accra_Street_Dressing.glb")
    if os.path.isfile(props_glb):
        scene_objects_before_props = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=props_glb)
        imported_props = [obj for obj in bpy.context.scene.objects if obj not in scene_objects_before_props]
        props_offset = Vector((-3.5, -10.65, 0.0))
        for obj in imported_props:
            obj.location += props_offset

    coastal_world = bpy.data.worlds.new("W_Gameplay_Coastal_Haze")
    bpy.context.scene.world = coastal_world
    coastal_world.use_nodes = True
    coastal_world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.19, 0.28, 0.34, 1)
    coastal_world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.34

    sun_data = bpy.data.lights.new("L_Gameplay_Coastal_Sun", "SUN")
    sun_data.energy = 1.35
    sun_data.angle = math.radians(20)
    sun_obj = bpy.data.objects.new("L_Gameplay_Coastal_Sun", sun_data)
    bpy.context.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = (math.radians(28), math.radians(-24), math.radians(-28))

    fill_data = bpy.data.lights.new("L_Gameplay_Street_Fill", "AREA")
    fill_data.energy = 950
    fill_data.shape = "DISK"
    fill_data.size = 20
    fill_obj = bpy.data.objects.new("L_Gameplay_Street_Fill", fill_data)
    bpy.context.collection.objects.link(fill_obj)
    fill_obj.location = (3, -30, 12)
    fill_obj.rotation_euler = (math.radians(22), 0, math.radians(12))

    gameplay_camera_data = bpy.data.cameras.new("CAM_Gameplay_Street_Review")
    gameplay_camera = bpy.data.objects.new("CAM_Gameplay_Street_Review", gameplay_camera_data)
    bpy.context.collection.objects.link(gameplay_camera)
    gameplay_camera.location = (19, -44, 7.5)
    target = Vector((0, -16.0, 3.2))
    gameplay_camera.rotation_euler = (target - Vector(gameplay_camera.location)).to_track_quat("-Z", "Y").to_euler()
    gameplay_camera_data.lens = 36

    gameplay_scene = bpy.context.scene
    gameplay_scene.camera = gameplay_camera
    gameplay_scene.render.engine = "CYCLES"
    gameplay_scene.cycles.samples = 24
    gameplay_scene.cycles.device = "CPU"
    gameplay_scene.cycles.use_denoising = False
    gameplay_scene.render.resolution_x = 1600
    gameplay_scene.render.resolution_y = 900
    gameplay_scene.render.resolution_percentage = 100
    gameplay_scene.render.image_settings.file_format = "PNG"
    gameplay_scene.render.filepath = os.path.join(OUT, "Accra_Gameplay_Street_Preview.png")
    gameplay_scene.view_settings.view_transform = "AgX"
    bpy.ops.render.render(write_still=True)

print("Exported Accra_Trotro_Hero.glb and .fbx")
