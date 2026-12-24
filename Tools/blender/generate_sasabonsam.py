"""Create the Accra Streets Sasabonsam as a textured, rigged game creature.
Blender 4.2+: blender --background --python-exit-code 1 --python Tools/blender/generate_sasabonsam.py
"""
import bpy, math, os, random
import numpy as np
from mathutils import Vector
random.seed(70321)
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"Exports"); os.makedirs(OUT,exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
parts=[]
core_parts=[]
CORE_PREFIXES=("Pelvis","Hip_","Thigh_","Knee_","Root_shin_","Ankle_","Root_foot_","Lower_abdomen","Rib_cage","Sternum","Shoulder_root_","Upper_arm_","Elbow_","Forearm_","Wrist_","Palm_","Neck","Cranium","Jaw","Muzzle","Cheek_")

def tex_image(name, base, seed):
    rng=random.Random(seed); size=512
    img=bpy.data.images.new(name,width=size,height=size,alpha=True)
    px=[]
    for y in range(size):
        for x in range(size):
            n=rng.uniform(-.07,.07)+.05*math.sin(x*.04+math.sin(y*.02)*2)+.025*math.sin(x*.3+y*.07)
            if (x+int(7*math.sin(y*.05)))%89 in (0,1): n-=.1
            f=max(.45,min(1.2,1+n))
            px.extend((base[0]*f,base[1]*f,base[2]*f,1.0))
    img.pixels.foreach_set(px); img.pack(); return img

def material(name,color,rough=.86,metal=0,seed=1):
    img=tex_image(name+"_Albedo",color,seed)
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
    out=n.new("ShaderNodeOutputMaterial"); bs=n.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value=rough; bs.inputs["Metallic"].default_value=metal
    uv=n.new("ShaderNodeTexCoord"); image=n.new("ShaderNodeTexImage"); image.image=img
    l.new(uv.outputs["UV"],image.inputs["Vector"]); l.new(image.outputs["Color"],bs.inputs["Base Color"])
    noise=n.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value=125; noise.inputs["Detail"].default_value=3
    bump=n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=.18; bump.inputs["Distance"].default_value=.018
    l.new(uv.outputs["Generated"],noise.inputs["Vector"]); l.new(noise.outputs["Fac"],bump.inputs["Height"])
    l.new(bump.outputs["Normal"],bs.inputs["Normal"]); l.new(bs.outputs["BSDF"],out.inputs["Surface"])
    return m

bark=material("Sasabonsam_Weathered_Bark",(.105,.057,.029),.95,0,11)
hide=material("Sasabonsam_Leathery_Hide",(.09,.062,.045),.91,0,21)
horn=material("Sasabonsam_Old_Keratin",(.25,.19,.12),.73,.02,31)
moss=material("Sasabonsam_Muted_Moss",(.07,.10,.042),.99,0,41)
membrane=material("Sasabonsam_Root_Fibre",(.045,.038,.03),.96,0,51)
eye=material("Sasabonsam_Amber_Eyes",(.17,.065,.012),.25,.06,61)
scar=material("Sasabonsam_Rust_Scar",(.22,.055,.023),.78,.04,71)

def add_obj(o,name,mat,bone):
    o.name=name
    if mat: o.data.materials.append(mat)
    vg=o.vertex_groups.new(name=bone); vg.add(list(range(len(o.data.vertices))),1.0,"REPLACE")
    (core_parts if name.startswith(CORE_PREFIXES) else parts).append(o); return o

def orb(name,loc,scale,mat,bone,seg=32,rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,radius=1,location=loc)
    o=bpy.context.object; o.scale=scale
    for v in o.data.vertices:
        p=v.co; f=1+.025*(math.sin(p.x*9+p.z*4)*math.sin(p.y*7)+.4*math.sin(p.z*16+p.x*5)); v.co*=f
    for p in o.data.polygons:p.use_smooth=True
    return add_obj(o,name,mat,bone)

def rod(name,a,b,r1,r2,mat,bone,verts=20):
    a,b=Vector(a),Vector(b); d=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=verts,radius1=r1,radius2=r2,depth=d.length,location=(a+b)*.5)
    o=bpy.context.object; o.rotation_mode="QUATERNION"; o.rotation_quaternion=d.to_track_quat("Z","Y")
    be=o.modifiers.new("Soft_edges","BEVEL"); be.width=min(r1,r2)*.2; be.segments=3
    return add_obj(o,name,mat,bone)

def root_curve(name,points,radius,mat,bone):
    c=bpy.data.curves.new(name+"_Curve","CURVE"); c.dimensions="3D"; c.resolution_u=14
    c.bevel_depth=radius; c.bevel_resolution=4
    s=c.splines.new("BEZIER"); s.bezier_points.add(len(points)-1)
    for bp,p in zip(s.bezier_points,points):
        bp.co=p; bp.handle_left_type="AUTO"; bp.handle_right_type="AUTO"
    o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.convert(target="MESH")
    o=bpy.context.object
    for p in o.data.polygons:p.use_smooth=True
    return add_obj(o,name,mat,bone)

# Rooted legs and feet: weight-bearing silhouette, not a floating spirit orb.
orb("Pelvis",(0,0,1.02),(.36,.29,.30),bark,"pelvis")
for side,tag in [(-1,"L"),(1,"R")]:
    x=side
    orb("Hip_"+tag,(x*.21,0,.99),(.22,.24,.26),hide,"thigh_"+tag)
    rod("Thigh_"+tag,(x*.18,0,1.02),(x*.25,0,.63),.20,.15,hide,"thigh_"+tag)
    orb("Knee_"+tag,(x*.25,0,.62),(.16,.17,.16),bark,"calf_"+tag)
    rod("Root_shin_"+tag,(x*.25,0,.62),(x*.22,.03,.20),.145,.105,bark,"calf_"+tag)
    orb("Ankle_"+tag,(x*.22,-.015,.18),(.13,.15,.14),hide,"foot_"+tag)
    orb("Root_foot_"+tag,(x*.22,-.13,.10),(.18,.30,.105),bark,"foot_"+tag)
    for k in range(3):
        tx=x*.22+(k-1)*.08
        rod("Toe_"+tag+str(k),(tx,-.22,.105),(tx+side*.015,-.42,.065),.062,.032,hide,"foot_"+tag,14)
        rod("Talons_"+tag+str(k),(tx+side*.015,-.41,.065),(tx+side*.02,-.53,.035),.034,.003,horn,"foot_"+tag,12)
    for k in range(4):
        orb("Shin_scute_"+tag+str(k),(x*.27,-.11,.34+k*.10),(.095,.042,.055),bark,"calf_"+tag,18,10)

# Torso: broad upper rib cage, corded abdomen, shoulders and long arms.
orb("Lower_abdomen",(0,-.01,1.36),(.31,.245,.31),hide,"spine_01",34,22)
orb("Rib_cage",(0,.01,1.76),(.48,.315,.39),bark,"spine_02",40,28)
orb("Sternum",(0,-.28,1.77),(.20,.05,.29),hide,"spine_02",28,18)
for side,tag in [(-1,"L"),(1,"R")]:
    for k in range(4):
        z=1.52+k*.105
        rod("Rib_plate_"+tag+str(k),(side*.10,-.24,z),(side*.36,-.11,z-.045),.032,.014,bark,"spine_02",12)
    orb("Shoulder_root_"+tag,(side*.43,.015,1.98),(.24,.27,.23),bark,"upperarm_"+tag)
    rod("Upper_arm_"+tag,(side*.43,0,1.98),(side*.53,-.02,1.42),.17,.13,hide,"upperarm_"+tag)
    orb("Elbow_"+tag,(side*.53,-.02,1.41),(.14,.15,.15),bark,"lowerarm_"+tag)
    rod("Forearm_"+tag,(side*.53,-.02,1.42),(side*.64,-.075,.67),.145,.088,bark,"lowerarm_"+tag)
    orb("Wrist_"+tag,(side*.64,-.08,.66),(.105,.12,.12),hide,"hand_"+tag)
    orb("Palm_"+tag,(side*.66,-.13,.52),(.125,.095,.17),hide,"hand_"+tag)
    for k in range(4):
        fx=side*.66+(k-1.5)*.064
        mid=(fx+side*.012,-.22,.34-(k%2)*.02); tip=(fx+side*.025,-.27,.22-(k%2)*.02)
        rod("Finger_"+tag+str(k),(fx,-.18,.48),mid,.036,.024,hide,"hand_"+tag,12)
        rod("Claw_"+tag+str(k),mid,tip,.027,.003,horn,"hand_"+tag,12)
    for k in range(5):
        orb("Forearm_scute_"+tag+str(k),(side*(.64-.018*k),-.145,.78+k*.12),(.105,.042,.05),bark,"lowerarm_"+tag,16,10)
    root_curve("Wrist_root_"+tag,[(side*.64,0,.72),(side*.72,.02,.58),(side*.70,.01,.44)],.02,membrane,"hand_"+tag)

# Neck and actual facial landmarks, brow, jaw, cheek bones, muzzle and eyes.
rod("Neck",(0,.01,1.98),(0,.01,2.20),.145,.12,hide,"neck",22)
orb("Cranium",(0,-.01,2.27),(.245,.235,.285),bark,"head",36,26)
orb("Jaw",(0,-.105,2.12),(.19,.19,.13),hide,"head",26,18)
orb("Muzzle",(0,-.225,2.19),(.115,.085,.105),hide,"head",22,14)
for side,tag in [(-1,"L"),(1,"R")]:
    orb("Cheek_"+tag,(side*.155,-.14,2.22),(.095,.09,.11),bark,"head",22,14)
    orb("Eye_socket_"+tag,(side*.105,-.214,2.31),(.075,.04,.062),hide,"head",22,14)
    orb("Eye_"+tag,(side*.105,-.251,2.31),(.036,.018,.031),eye,"head",18,12)
    orb("Brow_"+tag,(side*.105,-.241,2.365),(.095,.045,.04),bark,"head",20,12)
    rod("Keratin_tusk_"+tag,(side*.11,-.22,2.17),(side*.14,-.26,2.06),.044,.004,horn,"head",12)

# Crown of wind-swept roots, not oversized fantasy horns.
root_curve("Crown_root_L",[(-.12,.03,2.46),(-.25,.19,2.62),(-.46,.34,2.58),(-.60,.44,2.76)],.061,bark,"head")
root_curve("Crown_root_R",[(.12,.04,2.46),(.23,.22,2.68),(.42,.36,2.72),(.53,.48,2.91)],.065,bark,"head")
root_curve("Keratin_branch_L",[(-.16,.10,2.43),(-.31,.24,2.50),(-.38,.45,2.66)],.03,horn,"head")
root_curve("Keratin_branch_R",[(.16,.10,2.44),(.28,.27,2.54),(.34,.48,2.74)],.027,horn,"head")
for i in range(9):
    x=-.19+i*.047; y=.15+.025*math.sin(i*1.7)
    root_curve("Hanging_root_hair_"+str(i),[(x,y,2.40),(x*1.18,y+.07,2.25),(x*1.28,y+.11,2.02+(i%4)*.035)],.018+(i%3)*.003,bark,"head",)

# Bark plates, moss and scar give the back/torso a layered silhouette.
orb("Back_mantle",(0,.245,1.78),(.39,.13,.48),bark,"spine_02",32,20)
for i in range(20):
    a=i*math.tau/20; z=1.42+(i%6)*.115
    orb("Bark_plate_"+str(i),(.34*math.sin(a),-.24*math.cos(a),z),
        (.075+(i%3)*.01,.035,.052+(i%2)*.012),bark if i%4 else hide,"spine_02",14,9)
for i in range(8):
    side=-1 if i%2 else 1
    orb("Moss_patch_"+str(i),(side*(.31+(i%3)*.02),-.10,1.47+(i%4)*.13),
        (.055,.022,.035),moss,"spine_02",14,9)
for i in range(3):
    root_curve("Back_root_"+str(i),[(-.17+i*.17,.27,1.98),(-.31+i*.31,.40,1.82),(-.42+i*.42,.48,1.62-(i%2)*.1)],.027,membrane,"spine_02")
root_curve("Old_rust_scar",[(.04,-.322,1.87),(.12,-.33,1.82),(.20,-.29,1.78)],.012,scar,"spine_02")

# Full humanoid skeleton. Rigidly weighted pieces preserve clean pivots for the first game pass.
arm=bpy.data.armatures.new("SK_Sasabonsam_RigData")
rig=bpy.data.objects.new("SK_Sasabonsam_Rig",arm); bpy.context.collection.objects.link(rig); rig.show_in_front=True
bpy.context.view_layer.objects.active=rig; rig.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
def bone(name,h,t,parent=None):
    b=arm.edit_bones.new(name); b.head=h; b.tail=t
    if parent:b.parent=arm.edit_bones[parent]
bone("root",(0,0,.04),(0,0,.25))
bone("pelvis",(0,0,.93),(0,0,1.18),"root")
bone("spine_01",(0,0,1.18),(0,0,1.58),"pelvis")
bone("spine_02",(0,0,1.58),(0,0,1.96),"spine_01")
bone("neck",(0,0,1.96),(0,0,2.18),"spine_02")
bone("head",(0,0,2.18),(0,0,2.43),"neck")
for side,tag in [(-1,"L"),(1,"R")]:
    bone("upperarm_"+tag,(side*.35,0,1.98),(side*.53,0,1.42),"spine_02")
    bone("lowerarm_"+tag,(side*.53,0,1.42),(side*.64,-.05,.67),"upperarm_"+tag)
    bone("hand_"+tag,(side*.64,-.05,.67),(side*.66,-.13,.40),"lowerarm_"+tag)
    bone("thigh_"+tag,(side*.16,0,1.02),(side*.25,0,.62),"pelvis")
    bone("calf_"+tag,(side*.25,0,.62),(side*.22,.02,.20),"thigh_"+tag)
    bone("foot_"+tag,(side*.22,.02,.20),(side*.22,-.30,.08),"calf_"+tag)
bpy.ops.object.mode_set(mode="OBJECT")

# Fuse anatomical base forms into one continuous shell; keep small details as a second mesh.
bpy.ops.object.select_all(action="DESELECT")
for o in core_parts:o.select_set(True)
body=core_parts[0]; bpy.context.view_layer.objects.active=body; bpy.ops.object.join()
body.name="SK_Sasabonsam_OrganicBody"; body.data.name="SK_Sasabonsam_OrganicGeometry"
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
union=body.modifiers.new("Organic_Voxel_Union","REMESH")
union.mode="VOXEL"; union.voxel_size=.025
bpy.ops.object.modifier_apply(modifier=union.name)
soft=body.modifiers.new("Sculpt_Smoothing","SMOOTH")
soft.factor=.78; soft.iterations=5
bpy.ops.object.modifier_apply(modifier=soft.name)
body.data.materials.clear(); body.data.materials.append(bark)
for poly in body.data.polygons:
    poly.material_index=0; poly.use_smooth=True
# Rebuild smooth skin weights from each vertex's nearest rest-pose bone segments.
bone_segments=[]
for bone_data in rig.data.bones:
    if bone_data.name!="root":
        bone_segments.append((bone_data.name,np.asarray(bone_data.head_local[:],dtype=np.float32),np.asarray(bone_data.tail_local[:],dtype=np.float32)))
weight_groups={name:body.vertex_groups.new(name=name) for name,_,_ in bone_segments}
# Vectorized point-to-bone distances keep this practical on the full fused mesh.
points=np.asarray([v.co[:] for v in body.data.vertices],dtype=np.float32)
distances=np.empty((len(points),len(bone_segments)),dtype=np.float32)
for bone_index,(name,a,b) in enumerate(bone_segments):
    ab=b-a; denom=max(float(np.dot(ab,ab)),1e-8)
    offsets=points-a
    t=np.clip(np.sum(offsets*ab[None,:],axis=1)/denom,0.0,1.0)
    nearest=offsets-t[:,None]*ab[None,:]
    distances[:,bone_index]=np.sqrt(np.sum(nearest*nearest,axis=1))
nearest_indices=np.argpartition(distances,2,axis=1)[:,:3]
nearest_distances=np.take_along_axis(distances,nearest_indices,axis=1)
nearest_weights=1.0/np.power(nearest_distances+.085,2.4)
nearest_weights/=np.maximum(nearest_weights.sum(axis=1,keepdims=True),1e-8)
# Quantize to 1/64 increments and batch group writes by value.
quantized=np.clip(np.rint(nearest_weights*64.0)/64.0,1.0/64.0,1.0)
for bone_index,(name,a,b) in enumerate(bone_segments):
    rows,cols=np.where(nearest_indices==bone_index)
    if not len(rows): continue
    values=quantized[rows,cols]
    group=weight_groups[name]
    for weight in np.unique(values):
        indices=rows[values==weight]
        if len(indices): group.add(indices.astype(int).tolist(),float(weight),"REPLACE")
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(island_margin=.018); bpy.ops.object.mode_set(mode="OBJECT")
body.parent=rig
mod=body.modifiers.new("Sasabonsam_OrganicSkin","ARMATURE"); mod.object=rig
# Join eyes, root hair, bark plates, moss, scar, horns, fingers and claws separately.
bpy.ops.object.select_all(action="DESELECT")
for o in parts:o.select_set(True)
detail=parts[0]; bpy.context.view_layer.objects.active=detail; bpy.ops.object.join()
detail.name="SK_Sasabonsam_Details"; detail.data.name="SK_Sasabonsam_DetailGeometry"
detail.parent=rig
detail_mod=detail.modifiers.new("Sasabonsam_DetailSkin","ARMATURE"); detail_mod.object=rig
for poly in detail.data.polygons: poly.use_smooth=True

def action(name,frames):
    a=bpy.data.actions.new(name); rig.animation_data_create(); rig.animation_data.action=a
    for pb in rig.pose.bones:
        pb.rotation_mode="XYZ"; pb.rotation_euler=(0,0,0)
    for frame,poses in frames:
        bpy.context.scene.frame_set(frame)
        for bn,rot in poses.items():
            pb=rig.pose.bones.get(bn)
            if pb:
                pb.rotation_mode="XYZ"; pb.rotation_euler=rot
                pb.keyframe_insert(data_path="rotation_euler",frame=frame,group=bn)
    return a
idle=action("Idle",[(1,{"spine_02":(0,0,0),"neck":(0,0,0),"head":(0,0,0),"upperarm_L":(0,0,-.02),"upperarm_R":(0,0,.02)}),(24,{"spine_02":(.018,0,0),"neck":(-.012,0,.01),"head":(.01,0,-.012),"upperarm_L":(0,0,-.035),"upperarm_R":(0,0,.035)}),(48,{"spine_02":(0,0,0),"neck":(0,0,0),"head":(0,0,0),"upperarm_L":(0,0,-.02),"upperarm_R":(0,0,.02)})])
walk=action("Walk",[(1,{"thigh_L":(.32,0,0),"thigh_R":(-.32,0,0),"upperarm_L":(-.18,0,0),"upperarm_R":(.18,0,0),"spine_02":(.025,0,0)}),(13,{"thigh_L":(-.32,0,0),"thigh_R":(.32,0,0),"upperarm_L":(.18,0,0),"upperarm_R":(-.18,0,0),"spine_02":(-.025,0,0)}),(25,{"thigh_L":(.32,0,0),"thigh_R":(-.32,0,0),"upperarm_L":(-.18,0,0),"upperarm_R":(.18,0,0),"spine_02":(.025,0,0)})])
attack=action("Attack",[(1,{"upperarm_R":(0,0,-.18),"lowerarm_R":(0,0,.1)}),(7,{"spine_02":(-.08,0,-.10),"upperarm_R":(-.28,0,-.95),"lowerarm_R":(.12,0,.36),"head":(.04,0,.08)}),(13,{"spine_02":(.06,0,.10),"upperarm_R":(.22,0,.82),"lowerarm_R":(-.12,0,-.28),"head":(-.04,0,-.07)}),(20,{"upperarm_R":(0,0,-.18),"lowerarm_R":(0,0,.1)})])
flinch=action("Flinch",[(1,{"spine_02":(0,0,0),"head":(0,0,0)}),(5,{"spine_02":(-.12,0,0),"head":(.12,0,-.08),"upperarm_L":(-.18,0,-.25),"upperarm_R":(-.18,0,.25)}),(10,{"spine_02":(0,0,0),"head":(0,0,0)})])
rig.animation_data.action=idle

# Studio is render-only and is not selected for GLB/FBX delivery.
world=bpy.context.scene.world or bpy.data.worlds.new("Sasabonsam_Studio")
bpy.context.scene.world=world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(.045,.055,.05,1)
world.node_tree.nodes["Background"].inputs[1].default_value=.38
def light(name,loc,power,size,color,target):
    d=bpy.data.lights.new(name,"AREA"); d.energy=power; d.shape="DISK"; d.size=size; d.color=color
    o=bpy.data.objects.new(name,d); bpy.context.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
light("Warm_key",(3,-4,4.2),650,3.8,(1,.78,.58),(0,0,1.35))
light("Cool_fill",(-3,-3,2.8),390,3.2,(.52,.70,1),(0,0,1.35))
light("Back_rim",(1.8,2.8,3.4),720,2.4,(.95,.48,.22),(0,0,1.55))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.025))
floor=bpy.context.object; floor.name="STUDIO_FLOOR"
fm=bpy.data.materials.new("Studio_floor"); fm.diffuse_color=(.045,.06,.055,1); floor.data.materials.append(fm)
bpy.ops.object.camera_add(location=(3.8,-6.9,2.6))
cam=bpy.context.object; cam.rotation_euler=(Vector((0,0,1.42))-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.lens=58
scene=bpy.context.scene; scene.camera=cam; scene.render.engine="CYCLES"; scene.cycles.samples=32
scene.cycles.use_denoising=False; scene.render.resolution_x=1100; scene.render.resolution_y=1400
scene.render.resolution_percentage=100; scene.view_settings.view_transform="AgX"; scene.frame_set(1)
scene.render.filepath=os.path.join(OUT,"Accra_Sasabonsam_Preview.png")
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"Accra_Sasabonsam_Source.blend"))
bpy.ops.object.select_all(action="DESELECT"); body.select_set(True); detail.select_set(True); rig.select_set(True)
bpy.context.view_layer.objects.active=rig

gltf=bpy.ops.export_scene.gltf; gp={p.identifier for p in gltf.get_rna_type().properties}
gopts={"filepath":os.path.join(OUT,"Accra_Sasabonsam.glb"),"export_format":"GLB","use_selection":True,"export_animations":True,"export_animation_mode":"ACTIONS","export_nla_strips":False,"export_apply":False}
gltf(**{k:v for k,v in gopts.items() if k in gp})
fbx=bpy.ops.export_scene.fbx; fp={p.identifier for p in fbx.get_rna_type().properties}
fopts={"filepath":os.path.join(OUT,"Accra_Sasabonsam.fbx"),"use_selection":True,"object_types":{"MESH","ARMATURE"},"add_leaf_bones":False,"bake_anim":True,"bake_anim_use_all_actions":True,"bake_anim_use_nla_strips":False}
fbx(**{k:v for k,v in fopts.items() if k in fp})
print("PASS: generated rigged Sasabonsam with PBR materials and Idle/Walk/Attack/Flinch clips")
