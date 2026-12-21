"""
Accra Streets — reusable Coastal Neo-Realism street-dressing kit.
Generates a combined GLB/FBX set: market parasol, vendor handcart,
stacked produce crates, metal bin, stool, jerrycans, tyre stack, planter,
bollards and a drain module. Blender 4.x/5.x.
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
random.seed(41)
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"Exports"); os.makedirs(OUT,exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
def mat(n,c,metal=0,rough=.75):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*c,1); p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
 noise=m.node_tree.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value=8; noise.inputs["Detail"].default_value=3
 bump=m.node_tree.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=.12; bump.inputs["Distance"].default_value=.018
 m.node_tree.links.new(noise.outputs["Fac"],bump.inputs["Height"]); m.node_tree.links.new(bump.outputs["Normal"],p.inputs["Normal"])
 return m
TEAL=mat("M_Prop_Faded_Teal",(.04,.22,.21)); BLUE=mat("M_Prop_Cobalt",(.035,.13,.27))
RUST=mat("M_Prop_Oxidised_Red",(.32,.10,.045),.22); STEEL=mat("M_Prop_Galvanised_Steel",(.30,.33,.31),.78,.42)
DARK=mat("M_Prop_Rubber",(.018,.021,.02),0,.94); WOOD=mat("M_Prop_Timber",(.25,.12,.055))
CREAM=mat("M_Prop_Chalk",(.73,.65,.49)); YELLOW=mat("M_Prop_Market_Yellow",(.72,.40,.07))
GREEN=mat("M_Prop_Plant",(.07,.22,.09)); GLASS=mat("M_Prop_Glass",(.025,.08,.08),.2,.22)
def cube(n,loc,dim,m,b=.025):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object;o.name=n;o.dimensions=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if m:o.data.materials.append(m)
 if b:
  mod=o.modifiers.new("Edge wear bevel","BEVEL");mod.width=b;mod.segments=3
  o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
 return o
def cyl(n,loc,r,d,m,rot=(0,0,0),v=24):
 bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d,location=loc,rotation=rot);o=bpy.context.object;o.name=n
 if m:o.data.materials.append(m)
 mod=o.modifiers.new("Edge bevel","BEVEL");mod.width=.012;mod.segments=2
 o.modifiers.new("Weighted normals","WEIGHTED_NORMAL");return o
def torus(n,loc,r,minor,m,rot=(0,0,0)):
 bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=minor,major_segments=32,minor_segments=10,location=loc,rotation=rot);o=bpy.context.object;o.name=n;o.data.materials.append(m);return o
# Market parasol: pole, radial ribs, canopy sectors and hanging valance.
cyl("SM_Parasol_Pole",(0,0,1.55),.045,3.1,STEEL)
cyl("SM_Parasol_Hub",(0,0,2.95),.12,.18,STEEL)
for i in range(12):
 a=i*math.tau/12
 # radial canopy rib
 curve=bpy.data.curves.new("Parasol_Rib","CURVE");curve.dimensions="3D";curve.bevel_depth=.012;curve.bevel_resolution=2
 sp=curve.splines.new("POLY");sp.points.add(2)
 for p,co in zip(sp.points,[(0,0,2.98),(math.cos(a)*.85,math.sin(a)*.85,2.78),(math.cos(a)*1.65,math.sin(a)*1.65,2.48)]):p.co=(*co,1)
 ob=bpy.data.objects.new("SM_Parasol_Rib",curve);bpy.context.collection.objects.link(ob);ob.data.materials.append(STEEL)
 # fabric wedge using triangle mesh
 a0=a-.20;a1=a+.20
 verts=[(0,0,2.98),(math.cos(a0)*1.65,math.sin(a0)*1.65,2.48),(math.cos(a1)*1.65,math.sin(a1)*1.65,2.48)]
 mesh=bpy.data.meshes.new("Parasol_Fabric");mesh.from_pydata(verts,[],[(0,1,2)]);mesh.materials.append([TEAL,YELLOW,RUST,CREAM][i%4])
 ob=bpy.data.objects.new("SM_Parasol_Canopy_Panel",mesh);bpy.context.collection.objects.link(ob)
# Vendor handcart with deck, handles, axle, spoked wheels and cargo.
cube("SM_Handcart_Deck",(4,0,.62),(1.55,.88,.16),WOOD,.055)
for x in (3.35,4.65):
 for y in (-.34,.34):cube("SM_Handcart_Leg",(x,y,.35),(.08,.08,.62),STEEL,.018)
cyl("SM_Handcart_Axle",(4,0,.40),.045,1.05,STEEL,(math.pi/2,0,0))
for y in (-.52,.52):
 torus("SM_Handcart_Wheel",(4,y,.42),.34,.07,DARK,(math.pi/2,0,0))
 cyl("SM_Handcart_Hub",(4,y,.42),.10,.12,STEEL,(math.pi/2,0,0))
 for a in range(8):
  ang=a*math.tau/8
  cube("SM_Handcart_Spoke",(4+math.cos(ang)*.17,y,.42+math.sin(ang)*.17),(.025,.025,.34),STEEL,.008).rotation_euler[1]=-ang
for y in (-.30,.30):
 cube("SM_Handcart_Handle",(5.05,y,.88),(.85,.055,.055),STEEL,.018)
# Produce crates with open slatted sides and visible contents.
for idx,(x,y,z,m) in enumerate([(3.65,-.03,1.12,BLUE),(4.30,-.03,1.12,TEAL)]):
 cube("SM_Produce_Crate_Base",(x,y,z),( .56,.62,.10),m,.02)
 for k in range(5):
  cube("SM_Produce_Crate_Slat",(x,y-.30+k*.15,z+.24),(.58,.035,.36),m,.012)
 for xx in (x-.28,x+.28):
  cube("SM_Produce_Crate_End",(xx,y,z+.22),(.035,.62,.38),m,.012)
 for n in range(5):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.105,location=(x+random.uniform(-.18,.18),y+random.uniform(-.18,.18),z+.52))
  fruit=bpy.context.object;fruit.name="SM_Market_Produce";fruit.data.materials.append([YELLOW,RUST,GREEN][n%3])
# Metal refuse bin with rim, lid and foot pedal.
cube("SM_Street_Bin_Body",(-3,0,.68),(.78,.72,1.25),STEEL,.08)
cube("SM_Street_Bin_Lid",(-3,0,1.34),(.88,.82,.13),DARK,.06)
cube("SM_Street_Bin_Front_Panel",(-3,-.37,.83),(.50,.025,.52),DARK,.02)
cube("SM_Street_Bin_Pedal",(-3,-.48,.18),(.24,.18,.06),STEEL,.018)
# Plastic stool: contoured seat and tapered legs.
cyl("SM_Street_Stool_Seat",(-1,0,.58),.30,.13,BLUE)
for a in range(3):
 ang=a*math.tau/3
 cyl("SM_Street_Stool_Leg",(-1+math.cos(ang)*.20,math.sin(ang)*.20,.30),.035,.52,BLUE,v=12)
# Jerrycans with shoulder, neck and handle recesses.
for x,m in [(-5,TEAL),(-4.25,YELLOW)]:
 cube("SM_Jerrycan_Body",(x,0,.48),(.52,.32,.86),m,.07)
 cube("SM_Jerrycan_Neck",(x,.0,.94),(.22,.20,.14),m,.025)
 torus("SM_Jerrycan_Handle",(x,0,.99),.11,.035,m,(math.pi/2,0,0))
# Tyre stack with tread-like grooves.
for z in (.42,.70,.98):
 torus("SM_Stacked_Tyre",(6,0,z),.39,.14,DARK)
 for i in range(16):
  a=i*math.tau/16
  cube("SM_Tyre_Tread_Block",(6+math.cos(a)*.53,0,z+math.sin(a)*.12),(.08,.22,.07),DARK,.015)
# Concrete planter with soil and tropical foliage.
cube("SM_Planter_Pot",(8,0,.48),(.88,.72,.82),CREAM,.09)
cube("SM_Planter_Soil",(8,0,.91),(.72,.56,.06),WOOD,.03)
for i in range(9):
 a=i*math.tau/9
 cyl("SM_Planter_Stem",(8+math.cos(a)*.16,math.sin(a)*.16,1.35),.018,.85,GREEN,v=8)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.20,location=(8+math.cos(a)*.30,math.sin(a)*.25,1.55+random.random()*.20))
 leaf=bpy.context.object;leaf.name="SM_Planter_Leaf";leaf.scale=(.55,.28,1.25);leaf.data.materials.append(GREEN)
# Roadside bollards and drain channel module.
for x in (-7,-6.35,-5.7):
 cyl("SM_Concrete_Bollard",(x,2,.48),.14,.92,CREAM,v=16)
 cyl("SM_Bollard_Reflective_Band",(x,2,.72),.145,.12,YELLOW,v=16)
cube("SM_Drain_Module",(10,0,.10),(3.0,.65,.18),DARK,.02)
for x in [9.0+i*.22 for i in range(10)]:
 cube("SM_Drain_Slot",(x,0,.205),(.055,.52,.035),STEEL,.006)
# Preview is deliberately neutral studio so roughness and silhouette can be reviewed.
world=bpy.data.worlds.new("W_Street_Props_Studio") if not bpy.data.worlds else bpy.data.worlds[0]
bpy.context.scene.world=world;world.use_nodes=True
world.node_tree.nodes["Background"].inputs["Color"].default_value=(.18,.22,.25,1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value=.65
ld=bpy.data.lights.new("L_Props_Key","AREA");ld.energy=2200;ld.size=9
lo=bpy.data.objects.new("L_Props_Key",ld);bpy.context.collection.objects.link(lo);lo.location=(2,-5,9)
cd=bpy.data.cameras.new("CAM_Street_Props");cam=bpy.data.objects.new("CAM_Street_Props",cd);bpy.context.collection.objects.link(cam)
cam.location=(12,-17,10);direction=Vector((1,0,1))-Vector(cam.location);cam.rotation_euler=direction.to_track_quat("-Z","Y").to_euler();cd.lens=48
scene=bpy.context.scene;scene.camera=cam;scene.render.engine="CYCLES";scene.cycles.samples=16
scene.cycles.device='CPU'
scene.cycles.use_denoising=False
scene.render.resolution_x=1440;scene.render.resolution_y=900;scene.render.image_settings.file_format="PNG"
scene.render.filepath=os.path.join(OUT,"Accra_Street_Dressing_Preview.png");scene.view_settings.view_transform="AgX"
bpy.ops.render.render(write_still=True)
bpy.ops.object.select_all(action="DESELECT")
for ob in bpy.context.scene.objects:
 if ob.type in {"MESH","CURVE"}:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"Accra_Street_Dressing.glb"),export_format="GLB",use_selection=True,export_apply=True)
export_fbx_compat(os.path.join(OUT,"Accra_Street_Dressing.fbx"), apply_scale_options="FBX_SCALE_ALL")
print("Exported Accra_Street_Dressing.glb and .fbx")
