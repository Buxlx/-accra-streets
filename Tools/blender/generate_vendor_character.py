"""Accra Streets procedural character foundry.
Creates a detailed, textured, rigged vendor NPC without paid generation APIs.
Run with Blender 4.2+: blender --background --python Tools/blender/generate_vendor_character.py
"""
import bpy, math, os, random
from mathutils import Vector
random.seed(41)
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"Exports"); os.makedirs(OUT,exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def material(name,color,rough=.72,metal=0):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*color,1); p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metal
 # Fine-scale material breakup keeps skin, cotton and leather from reading as flat plastic.
 nodes=m.node_tree.nodes; links=m.node_tree.links
 tex=nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value=145 if name.startswith("Skin") else 82
 tex.inputs["Detail"].default_value=3.2; tex.inputs["Roughness"].default_value=.72
 bump=nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=.11 if name.startswith("Skin") else .19
 bump.inputs["Distance"].default_value=.018 if name.startswith("Skin") else .028
 links.new(tex.outputs["Fac"],bump.inputs["Height"]); links.new(bump.outputs["Normal"],p.inputs["Normal"])
 if name.startswith("Skin"):
  p.inputs["Subsurface Weight"].default_value=.10
  p.inputs["Subsurface Radius"].default_value=(1.0,.42,.22)
 return m
skin=material("Skin - deep warm umber",(0.20,.075,.035),.48)
skinlight=material("Skin highlights",(0.29,.12,.065),.52)
shirt=material("Cloth - indigo teal",(0.025,.17,.16),.88)
shirttrim=material("Cloth seams",(0.65,.43,.20),.8)
trouser=material("Trousers - charcoal",(0.055,.065,.06),.9)
shoe=material("Leather sandals",(0.12,.065,.035),.8)
hair=material("Hair - tightly curled black",(0.012,.009,.008),.92)
white=material("Eye whites",(.72,.63,.49),.45); iris=material("Dark iris",(.035,.018,.012),.35)
def uv(name,loc,scale,mat,seg=32,rings=20):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,radius=1,location=loc)
 o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(mat)
 bpy.ops.object.shade_smooth();return o
def capsule(name,a,b,r,mat,r2=None):
 a,b=Vector(a),Vector(b);d=b-a
 bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(a+b)/2)
 o=bpy.context.object;o.name=name;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');o.data.materials.append(mat)
 bevel=o.modifiers.new("Soft anatomical edges","BEVEL");bevel.width=.035;bevel.segments=3
 o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
 bpy.ops.object.shade_smooth();return o
parts=[]
# body anatomy, dimensions in metres, feet at z=0
parts.append(uv("Pelvis",(0,0,1.02),(.22,.14,.20),trouser))
parts.append(uv("Torso",(0,0,1.39),(.31,.18,.39),shirt))
parts.append(uv("Chest",(0,-.006,1.57),(.34,.19,.22),shirt))
parts.append(capsule("Neck",(0,0,1.68),(0,0,1.82),.085,skin))
# head, jaw and facial structure
parts.append(uv("Head",(0,-.012,2.00),(.19,.17,.245),skin,48,32))
parts.append(uv("Jaw",(0,-.015,1.88),(.15,.15,.12),skin))
# Subtle cheek planes, eyelids, nostrils and ear folds give the face readable anatomy.
for side in (-1,1):
 parts.append(uv("Cheek",(side*.105,-.135,1.955),(.075,.055,.075),skinlight,24,16))
 parts.append(uv("Lower eyelid",(side*.078,-.169,2.018),(.043,.014,.012),skinlight,20,12))
 parts.append(uv("Nostril",(side*.022,-.232,1.965),(.012,.009,.009),hair,12,8))
 parts.append(uv("Ear inner",(side*.194,-.044,2.005),(.014,.027,.038),skinlight,16,10))
parts.append(uv("Nose",(0,-.178,1.99),(.045,.065,.075),skinlight,24,16))
parts.append(uv("Mouth",(0,-.169,1.89),(.055,.018,.014),material("Lips",(.105,.025,.018),.55),24,12))
for side in (-1,1):
 x=side*.078
 parts.append(uv("Ear",(side*.184,0,2.00),(.038,.055,.075),skin))
 parts.append(uv("EyeSocket",(x,-.155,2.045),(.048,.025,.035),hair,24,16))
 parts.append(uv("Eye",(x,-.176,2.045),(.031,.012,.019),white,24,16))
 parts.append(uv("Iris",(x,-.187,2.045),(.012,.007,.013),iris,20,12))
 parts.append(capsule("Eyebrow",(x-side*.035,-.169,2.09),(x+side*.035,-.169,2.10),.012,hair))
# Tapered hairline and dense curl silhouette rather than a smooth helmet.
parts.append(uv("HairCap",(0,.006,2.17),(.202,.181,.125),hair,48,32))
parts.append(uv("Temple fade L",(-.165,-.005,2.105),(.045,.13,.10),hair,24,16))
parts.append(uv("Temple fade R",(.165,-.005,2.105),(.045,.13,.10),hair,24,16))
for i in range(88):
 a=random.random()*math.tau; z=random.uniform(2.13,2.24); rr=math.sqrt(random.random())
 x=.19*rr*math.cos(a); y=.17*rr*math.sin(a)
 parts.append(uv("HairCurl",(x,y,z),(.019,.019,.018),hair,12,8))
# arms with shoulder, upper arm, elbow, forearm and hands
for side in (-1,1):
 x=side
 parts.append(uv("Shoulder",(x*.30,0,1.59),(.145,.15,.15),shirt))
 # Rolled short sleeves with a contrasting stitched cuff.
 parts.append(capsule("Sleeve",(x*.31,0,1.57),(x*.405,0,1.34),.105,shirt,.082))
 parts.append(capsule("Sleeve cuff",(x*.405,0,1.34),(x*.418,0,1.30),.084,shirttrim,.078))
 parts.append(capsule("UpperArm",(x*.34,0,1.55),(x*.43,-.005,1.27),.085,skin,.067))
 parts.append(uv("Elbow",(x*.43,-.005,1.27),(.07,.07,.07),skin))
 parts.append(capsule("Forearm",(x*.43,-.005,1.27),(x*.46,-.035,1.02),.064,skin,.048))
 parts.append(uv("Palm",(x*.46,-.045,.98),(.07,.045,.075),skin))
 for f in range(4):
  fx=x*(.415+f*.03)
  parts.append(capsule("Finger",(fx,-.05,.96),(fx,-.055,.88+abs(1.5-f)*.008),.012,skin,.009))
 parts.append(capsule("Thumb",(x*.40,-.07,.99),(x*.37,-.075,.92),.018,skin,.012))
 # trousers and articulated legs
 parts.append(capsule("Thigh",(x*.115,0,1.02),(x*.13,0,.58),.115,trouser,.085))
 parts.append(uv("Knee",(x*.13,-.004,.57),(.09,.095,.10),trouser))
 parts.append(uv("Knee panel",(x*.13,-.087,.58),(.075,.018,.07),trouser,20,12))
 parts.append(capsule("Outer trouser seam",(x*.205,-.01,.58),(x*.205,-.01,.18),.008,shirttrim))
 parts.append(capsule("Shin",(x*.13,0,.55),(x*.14,-.015,.14),.072,trouser,.052))
 parts.append(uv("Foot",(x*.14,-.065,.105),(.085,.16,.045),shoe))
 parts.append(uv("SandalStrap",(x*.14,-.11,.14),(.075,.035,.018),shirttrim,20,12))
# shirt collar, buttons, pocket and sleeve cuffs
parts.append(uv("CollarL",(-.055,-.15,1.69),(.07,.025,.045),shirttrim))
parts.append(uv("CollarR",(.055,-.15,1.69),(.07,.025,.045),shirttrim))
for z in (1.59,1.48,1.37,1.26):
 parts.append(uv("ShirtButton",(0,-.194,z),(.012,.008,.012),shirttrim,12,8))
parts.append(uv("ChestPocket",(.19,-.173,1.48),(.065,.012,.075),shirttrim,20,12))
# Tailored clothing details: visible stitching, a cross-body utility strap and wristwatch.
stitch=material("Tailoring - warm ochre",(.72,.48,.22),.82)
leather=material("Crossbody bag - dark leather",(.075,.045,.028),.78)
brass=material("Watch hardware",(.34,.23,.10),.32,.72)
parts.append(capsule("Shirt hem piping",(-.27,-.145,1.12),(.27,-.145,1.12),.012,stitch))
parts.append(capsule("Shirt placket seam",(0,-.199,1.66),(0,-.199,1.22),.009,stitch))
parts.append(capsule("Crossbody strap",(-.22,-.205,1.68),(.22,-.205,1.13),.032,leather))
parts.append(uv("Strap shoulder pad",(-.20,-.208,1.63),(.075,.025,.12),shirttrim,20,12))
parts.append(uv("Utility satchel",(.235,-.13,1.13),(.14,.075,.16),leather,28,18))
parts.append(uv("Satchel clasp",(.235,-.207,1.15),(.035,.012,.025),brass,16,10))
bpy.ops.mesh.primitive_torus_add(major_segments=24,minor_segments=8,location=(-.46,-.035,1.055),major_radius=.052,minor_radius=.012)
watch=bpy.context.object;watch.name="Brass wristwatch";watch.data.materials.append(brass);parts.append(watch)
parts.append(uv("Watch face",(-.46,-.083,1.055),(.032,.012,.032),white,20,12))
# bracelets
for side in (-1,1):
 bpy.ops.mesh.primitive_torus_add(major_segments=24,minor_segments=8,location=(side*.46,-.035,1.05),major_radius=.052,minor_radius=.008)
 o=bpy.context.object;o.name="Woven wrist bracelet";o.data.materials.append(shirttrim);parts.append(o)
# Layered open street jacket: tailored front panels, lapels, zip track and hem.
jacket=material("Jacket - deep petrol cotton",(.018,.105,.098),.86)
zipper=material("Zip hardware - aged brass",(.48,.31,.12),.34,.72)
def panel(name,verts,faces,mat):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.materials.append(mat);mesh.update()
 obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj);parts.append(obj)
 solid=obj.modifiers.new("Fabric thickness","SOLIDIFY");solid.thickness=.018
 bevel=obj.modifiers.new("Soft fabric edge","BEVEL");bevel.width=.012;bevel.segments=2
 obj.modifiers.new("Weighted fabric normals","WEIGHTED_NORMAL")
 return obj
panel("Jacket front left",[(-.29,-.125,1.17),(-.025,-.192,1.17),(-.025,-.213,1.66),(-.245,-.15,1.70)],[(0,1,2,3)],jacket)
panel("Jacket front right",[(.025,-.192,1.17),(.29,-.125,1.17),(.245,-.15,1.70),(.025,-.213,1.66)],[(0,1,2,3)],jacket)
parts.append(capsule("Jacket zip",(-.006,-.218,1.20),(-.006,-.224,1.64),.009,zipper))
for z in (1.28,1.38,1.48,1.58):
 parts.append(uv("Jacket snap",(.19,-.196,z),(.012,.009,.012),zipper,12,8))
parts.append(capsule("Jacket hem",(-.27,-.15,1.17),(.27,-.15,1.17),.018,shirttrim))
parts.append(capsule("Left lapel",(-.24,-.18,1.69),(-.04,-.22,1.53),.025,shirttrim))
parts.append(capsule("Right lapel",(.24,-.18,1.69),(.04,-.22,1.53),.025,shirttrim))
# Cargo pockets with raised flaps, stitching and snaps.
for side in (-1,1):
 px=side*.235
 panel("Cargo pocket",( (px-.07,-.112,.83),(px+.07,-.112,.83),(px+.065,-.115,.99),(px-.065,-.115,.99) ),[(0,1,2,3)],trouser)
 parts.append(capsule("Cargo pocket flap",(px-.07,-.137,.98),(px+.07,-.137,.98),.012,shirttrim))
 parts.append(uv("Cargo pocket snap",(px,-.15,.97),(.012,.008,.012),zipper,12,8))
# Footwear and tailored garment details improve the close third-person silhouette.
for side in (-1,1):
 x=side*.14
 parts.append(uv("Sneaker sole",(x,-.075,.075),(.105,.205,.045),material("Rubber sole",(.025,.028,.027),.92),24,12))
 parts.append(uv("Sneaker upper",(x,-.085,.13),(.10,.18,.075),material("Canvas sneaker",(.12,.16,.15),.82),24,16))
 for lace in range(3):
  parts.append(capsule("Shoe lace",(x-.045,-.21,.16+lace*.012),(x+.045,-.21,.16+lace*.012),.008,shirttrim))
 parts.append(uv("Trouser pocket",(side*.235,-.132,.91),(.065,.018,.10),trouser,20,12))
parts.append(capsule("Collar back",(-.08,.13,1.68),(.08,.13,1.68),.025,shirttrim))
parts.append(uv("Satchel fabric label",(.235,-.207,1.12),(.045,.009,.025),shirttrim,16,10))
# Join character meshes for clean single mesh export, retaining material slots
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
body=bpy.context.object;body.name="SK_Vendor_Amani_Body"
# Add humanoid skeleton and automatic weights
arm=bpy.data.armatures.new("Vendor_Humanoid_Rig");rig=bpy.data.objects.new("SK_Vendor_Amani_Rig",arm);bpy.context.collection.objects.link(rig);rig.show_in_front=True
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
def bone(name,head,tail,parent=None):
 b=arm.edit_bones.new(name);b.head=head;b.tail=tail
 if parent:b.parent=arm.edit_bones[parent]
 return b
bone("root",(0,0,.05),(0,0,.25));bone("pelvis",(0,0,.95),(0,0,1.15),"root")
bone("spine_01",(0,0,1.15),(0,0,1.42),"pelvis");bone("spine_02",(0,0,1.42),(0,0,1.65),"spine_01")
bone("neck",(0,0,1.65),(0,0,1.82),"spine_02");bone("head",(0,0,1.82),(0,0,2.16),"neck")
for s,n in ((-1,"L"),(1,"R")):
 bone("clavicle_"+n,(s*.08,0,1.62),(s*.29,0,1.59),"spine_02")
 bone("upperarm_"+n,(s*.29,0,1.59),(s*.43,0,1.27),"clavicle_"+n)
 bone("lowerarm_"+n,(s*.43,0,1.27),(s*.46,0,1.02),"upperarm_"+n)
 bone("hand_"+n,(s*.46,0,1.02),(s*.46,0,.90),"lowerarm_"+n)
 # Five metacarpal/finger chains per hand for expressive gestures and grip animation.
 for finger in range(5):
  fx=s*(.405+finger*.027)
  bone("finger_"+n+"_"+str(finger),(fx,-.045,.96),(fx,-.055,.88),"hand_"+n)
 bone("thigh_"+n,(s*.11,0,1.03),(s*.13,0,.57),"pelvis")
 bone("calf_"+n,(s*.13,0,.57),(s*.14,0,.14),"thigh_"+n)
 bone("foot_"+n,(s*.14,0,.14),(s*.14,-.16,.10),"calf_"+n)
bpy.ops.object.mode_set(mode='OBJECT')
# Skin with automatic weights; if Blender's solver fails, retain rig + mesh as separate objects.
body.select_set(True);rig.select_set(True);bpy.context.view_layer.objects.active=rig
try:bpy.ops.object.parent_set(type='ARMATURE_AUTO')
except Exception as e:print("AUTO WEIGHT WARNING",e)
# Blender's automatic solver can leave small clavicle/finger bones unweighted.
# Explicitly bind those regions so GLB exporters retain the complete 30-joint rig.
def bind_region(bone_name, center, radius, fallback_count=14):
 group=body.vertex_groups.get(bone_name) or body.vertex_groups.new(name=bone_name)
 origin=Vector(center)
 distances=[((body.matrix_world @ vertex.co-origin).length,vertex.index) for vertex in body.data.vertices]
 selected=[index for distance,index in distances if distance<=radius]
 if len(selected)<fallback_count:
  selected=[index for distance,index in sorted(distances)[:fallback_count]]
 if selected: group.add(selected,.72,'REPLACE')
for side,name in ((-1,"L"),(1,"R")):
 bind_region("clavicle_"+name,(side*.19,0,1.60),.19)
 for finger in range(5):
  fx=side*(.405+finger*.027)
  bind_region("finger_"+name+"_"+str(finger),(fx,-.05,.92),.075,10)
# camera and studio lighting
world=bpy.context.scene.world or bpy.data.worlds.new("World");bpy.context.scene.world=world;world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(.22,.28,.27,1);world.node_tree.nodes["Background"].inputs[1].default_value=.45
def area(name,loc,power,size,color,target):
 d=bpy.data.lights.new(name,"AREA");d.energy=power;d.shape='DISK';d.size=size;d.color=color
 o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area("Large soft key",(3,-5,4),520,4,(1,.78,.60),(0,0,1))
area("Cool fill",(-3,-3,2.5),300,3,(.55,.75,1),(0,0,1))
area("Hair rim",(1,2,3.5),650,2,(1,.55,.28),(0,0,1.4))
bpy.ops.object.camera_add(location=(3,-6,2.2));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.08))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=52
scene=bpy.context.scene;scene.camera=cam;scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.resolution_x=900;scene.render.resolution_y=1100;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
# floor
floor=material("Studio floor",(.075,.10,.10),.92)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015));bpy.context.object.data.materials.append(floor)
# output
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"Vendor_Character_Source.blend"))
# Remove the studio floor from the runtime mesh export; retain camera/lights only for the render.
studio_floor=bpy.data.objects.get("Plane")
if studio_floor: bpy.data.objects.remove(studio_floor,do_unlink=True)
# Export only the skinned character and armature; keep studio camera/lights out of runtime asset.
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active=rig
gltf_op=bpy.ops.export_scene.gltf; gltf_supported={p.identifier for p in gltf_op.get_rna_type().properties}
gltf_opts={"filepath":os.path.join(OUT,"Accra_Vendor_Amani.glb"),"export_format":"GLB","use_selection":True,"export_apply":True,"export_animations":False}
gltf_op(**{k:v for k,v in gltf_opts.items() if k in gltf_supported})
# FBX exporter compatibility across Blender minor versions
op=bpy.ops.export_scene.fbx; supported={p.identifier for p in op.get_rna_type().properties}
opts={"filepath":os.path.join(OUT,"Accra_Vendor_Amani.fbx"),"use_selection":True,"object_types":{'MESH','ARMATURE'},"add_leaf_bones":False,"bake_anim":False}
op(**{k:v for k,v in opts.items() if k in supported})
scene.render.filepath=os.path.join(OUT,"Accra_Vendor_Amani_Preview.png");bpy.ops.render.render(write_still=True)
print("Generated detailed rigged vendor character")
