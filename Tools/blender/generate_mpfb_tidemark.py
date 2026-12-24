"""Experimental TIDEMARK human pipeline using MPFB 2.0.18 + Blender.
This is an isolated prototype: it does not replace shipped player GLBs.
Run inside Blender 4.2+: blender -b --python-exit-code 1 --python Tools/blender/generate_mpfb_tidemark.py
"""
import bpy, os, sys, importlib
from mathutils import Vector
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"Exports","Experimental","TIDEMARK-MPFB")
os.makedirs(OUT,exist_ok=True)
addon_root=os.environ.get("MPFB_ADDON_ROOT")
if not addon_root or not os.path.isdir(addon_root):
    raise RuntimeError("MPFB_ADDON_ROOT must point to the official MPFB src directory")
sys.path.insert(0,os.path.dirname(addon_root))
import mpfb
mpfb.register()
def dynamic_import(package,key):
    for module in sys.modules:
        if module.endswith(package):
            mod=importlib.import_module(module)
            if hasattr(mod,key): return getattr(mod,key)
    raise RuntimeError("MPFB API unavailable: "+package+"."+key)
HumanService=dynamic_import("mpfb.services.humanservice","HumanService")
HumanObjectProperties=dynamic_import("mpfb.entities.objectproperties","HumanObjectProperties")
TargetService=dynamic_import("mpfb.services.targetservice","TargetService")
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
human=HumanService.create_human()
human.name="TIDEMARK_MPFb_Prototype_Basemesh"
for key,value in {"african":.98,"asian":.01,"caucasian":.01,"gender":.15,"age":.24,"muscle":.52,"weight":.43,"height":.55,"proportions":.58}.items():
    try: HumanObjectProperties.set_value(key,value,entity_reference=human)
    except Exception as exc: print("MPFB macro not available",key,str(exc))
TargetService.reapply_macro_details(human)
bpy.context.view_layer.update()
def pbr(name,color,roughness,metallic=0.0,noise_scale=95,bump_strength=.12):
    mat=bpy.data.materials.new(name); mat.diffuse_color=(*color,1); mat.use_nodes=True
    nodes=mat.node_tree.nodes; links=mat.node_tree.links; bs=nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1); bs.inputs["Roughness"].default_value=roughness; bs.inputs["Metallic"].default_value=metallic
    noise=nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value=noise_scale; noise.inputs["Detail"].default_value=3.2; noise.inputs["Roughness"].default_value=.72
    bump=nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=bump_strength; bump.inputs["Distance"].default_value=.018
    links.new(noise.outputs["Fac"],bump.inputs["Height"]); links.new(bump.outputs["Normal"],bs.inputs["Normal"])
    if "Skin" in name:
        bs.inputs["Subsurface Weight"].default_value=.075; bs.inputs["Subsurface Radius"].default_value=(1.0,.43,.22)
    return mat
skin=pbr("TIDEMARK_Skin_MineralUmber",(.19,.073,.039),.48,0,145,.08)
cloth=pbr("TIDEMARK_SaltWorn_Indigo",(.045,.105,.112),.88,0,68,.20)
rust=pbr("TIDEMARK_Laterite_Rust",(.32,.105,.068),.84,0,54,.18)
glass=pbr("TIDEMARK_SeaGlass",(.19,.43,.37),.22,.18,45,.06)
human.data.materials.clear(); human.data.materials.append(skin)
human.data.name="TIDEMARK_SculptReady_HumanTopology"
rig=HumanService.add_builtin_rig(human,"game_engine")
if isinstance(rig,tuple): rig=next((o for o in rig if getattr(o,"type",None)=="ARMATURE"),None)
if rig is None: rig=next((o for o in bpy.context.scene.objects if o.type=="ARMATURE"),None)
if rig is None: raise RuntimeError("MPFB game_engine rig was not created")
rig.name="TIDEMARK_MPFb_GameRig"
bpy.context.view_layer.update()
coords=[human.matrix_world @ v.co for v in human.data.vertices]
lo=Vector((min(v.x for v in coords),min(v.y for v in coords),min(v.z for v in coords)))
hi=Vector((max(v.x for v in coords),max(v.y for v in coords),max(v.z for v in coords)))
w=hi.x-lo.x; h=hi.z-lo.z; depth=hi.y-lo.y
if w<=0 or h<=0: raise RuntimeError("MPFB base mesh has invalid dimensions")
front=lo.y+depth*.18
verts=[(lo.x+w*.19,front-.020,lo.z+h*.83),(lo.x+w*.32,front-.022,lo.z+h*.81),(lo.x+w*.76,front-.025,lo.z+h*.48),(lo.x+w*.63,front-.020,lo.z+h*.45)]
mesh=bpy.data.meshes.new("TIDEMARK_Asymmetric_RepairSash_Mesh"); mesh.from_pydata(verts,[],[(0,1,2,3)]); mesh.materials.append(cloth); mesh.update()
sash=bpy.data.objects.new("TIDEMARK_Asymmetric_RepairSash",mesh); bpy.context.collection.objects.link(sash)
solid=sash.modifiers.new("Woven fabric thickness","SOLIDIFY"); solid.thickness=.012
bevel=sash.modifiers.new("Soft tailored edges","BEVEL"); bevel.width=.008; bevel.segments=2
bone_name=next((b.name for b in rig.data.bones if "spine" in b.name.lower() or "chest" in b.name.lower()),None)
if bone_name is None: bone_name=next((b.name for b in rig.data.bones if "pelvis" in b.name.lower()),rig.data.bones[0].name)
vg=sash.vertex_groups.new(name=bone_name); vg.add(list(range(len(mesh.vertices))),1.0,"REPLACE")
sash.modifiers.new("Follow MPFB game rig","ARMATURE").object=rig; sash.parent=rig
curve=bpy.data.curves.new("TIDEMARK_SaltStitch_Curve","CURVE"); curve.dimensions="3D"; curve.bevel_depth=.0025; curve.bevel_resolution=2
sp=curve.splines.new("POLY"); sp.points.add(1)
sp.points[0].co=(verts[0][0],verts[0][1]-.004,verts[0][2],1); sp.points[1].co=(verts[2][0],verts[2][1]-.004,verts[2][2],1)
stitch=bpy.data.objects.new("TIDEMARK_SaltStitch",curve); bpy.context.collection.objects.link(stitch); curve.materials.append(rust)
vg2=stitch.vertex_groups.new(name=bone_name); vg2.add(list(range(len(curve.splines[0].points))),1.0,"REPLACE")
stitch.modifiers.new("Follow MPFB game rig","ARMATURE").object=rig; stitch.parent=rig
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=max(.012,w*.025),location=(verts[0][0],verts[0][1]-.012,verts[0][2]-.035))
clasp=bpy.context.object; clasp.name="TIDEMARK_SeaGlass_Clasp"; clasp.data.materials.append(glass)
vg3=clasp.vertex_groups.new(name=bone_name); vg3.add(list(range(len(clasp.data.vertices))),1.0,"REPLACE")
clasp.modifiers.new("Follow MPFB game rig","ARMATURE").object=rig; clasp.parent=rig
blend_path=os.path.join(OUT,"TIDEMARK_MPFb_Prototype.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type in {"MESH","ARMATURE","CURVE"}: obj.select_set(True)
bpy.context.view_layer.objects.active=human
glb_path=os.path.join(OUT,"TIDEMARK_MPFb_Prototype.glb")
bpy.ops.export_scene.gltf(filepath=glb_path,export_format="GLB",export_animations=False,export_skins=True,export_materials="EXPORT")
print("TIDEMARK_MPFB_RESULT",{"blend":blend_path,"glb":glb_path,"bones":len(rig.data.bones),"vertices":len(human.data.vertices),"bounds":[list(lo),list(hi)]})
