"""Accra Streets — six distinct international residential architecture archetypes.
Run: blender --background --python Tools/blender/generate_architecture_pack.py
Exports a compact, textured, collision-proxy-ready GLB/FBX kit and a 1920x1080 review render.
"""
import bpy, math, os, random
from mathutils import Vector

random.seed(2812)
bpy.context.scene.unit_settings.system="METRIC"
bpy.context.scene.unit_settings.scale_length=1.0
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "Exports")
os.makedirs(OUT, exist_ok=True)
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

def material(name, color, rough=.78, metal=0.0, noise_scale=7.0, bump=.07):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    nodes=m.node_tree.nodes; links=m.node_tree.links; p=nodes.get("Principled BSDF")
    p.inputs["Metallic"].default_value=metal
    size=256; rng=random.Random(sum((i+1)*ord(ch) for i,ch in enumerate(name)))
    albedo_pixels=[]; rough_pixels=[]; height_pixels=[]
    for y in range(size):
        for x in range(size):
            broad=(math.sin(x*.021+len(name)*.7)*math.cos(y*.017+len(name)*.31)+1)*.5
            mid=(math.sin(x*.093+y*.071+len(name))*math.cos(y*.11-x*.037)+1)*.5
            grain=rng.random(); streak=max(0,math.sin((x*.035+y*.012+len(name))*2.1))**16
            tone=max(.52,min(1.18,.76+broad*.22+mid*.12+grain*.06-streak*.12))
            albedo_pixels.extend((min(1,color[0]*tone),min(1,color[1]*tone),min(1,color[2]*tone),1))
            rv=max(.25,min(1,rough+(broad-.5)*.22+(grain-.5)*.10))
            rough_pixels.extend((rv,rv,rv,1))
            hv=max(0,min(1,.35+broad*.25+mid*.24+grain*.16-streak*.12))
            height_pixels.extend((hv,hv,hv,1))
    def image_map(suffix,pixels,space):
        img=bpy.data.images.new(name+"_"+suffix,width=size,height=size,alpha=False)
        img.pixels.foreach_set(pixels);img.colorspace_settings.name=space;img.pack()
        node=nodes.new("ShaderNodeTexImage");node.name=name+"_"+suffix+"_Texture";node.image=img
        texcoord=nodes.new("ShaderNodeTexCoord");links.new(texcoord.outputs["UV"],node.inputs["Vector"])
        node.interpolation="Linear";node.extension="REPEAT"
        return node
    albedo=image_map("Albedo",albedo_pixels,"sRGB")
    roughness=image_map("Roughness",rough_pixels,"Non-Color")
    height=image_map("MicroHeight",height_pixels,"Non-Color")

    # Bake the generated micro-height field into a tangent-space normal image.
    # Blender's Bump node is not a dependable glTF material export path; the
    # Normal Map node is supported by glTF and preserves this surface detail.
    normal_pixels=[]
    for y in range(size):
        ym,yp=(y-1)%size,(y+1)%size
        for x in range(size):
            xm,xp=(x-1)%size,(x+1)%size
            left=height_pixels[4*(y*size+xm)]
            right=height_pixels[4*(y*size+xp)]
            down=height_pixels[4*(ym*size+x)]
            up=height_pixels[4*(yp*size+x)]
            nx=-(right-left)*2.0
            ny=-(up-down)*2.0
            nz=1.0
            inv=1.0/math.sqrt(nx*nx+ny*ny+nz*nz)
            normal_pixels.extend((nx*inv*.5+.5,ny*inv*.5+.5,nz*inv*.5+.5,1.0))
    normal=image_map("Normal",normal_pixels,"Non-Color")

    links.new(albedo.outputs["Color"],p.inputs["Base Color"])
    links.new(roughness.outputs["Color"],p.inputs["Roughness"])
    normal_map=nodes.new("ShaderNodeNormalMap")
    normal_map.space="TANGENT"
    normal_map.inputs["Strength"].default_value=max(.35,min(1.0,bump*8.0))
    links.new(normal.outputs["Color"],normal_map.inputs["Color"])
    links.new(normal_map.outputs["Normal"],p.inputs["Normal"])
    return m

PLASTER=material("PBR_Sunwashed_Plaster",(0.69,.55,.40),.9)
CREAM=material("PBR_Chalk_Limestone",(.82,.75,.62),.86)
CONCRETE=material("PBR_Exposed_Concrete",(.36,.38,.36),.94)
TERRACOTTA=material("PBR_Terracotta_Tile",(.38,.12,.065),.83)
TIMBER=material("PBR_Sunbleached_Timber",(.29,.16,.085),.82)
DARK=material("PBR_Powder_Coated_Steel",(.055,.075,.075),.48,.62)
GLASS=material("PBR_Tinted_Glazing",(.035,.12,.15),.18,.28,bump=.012)
WHITE=material("PBR_Warm_White",(.87,.84,.75),.86)
STONE=material("PBR_Courtyard_Stone",(.44,.43,.37),.92)
GREEN=material("PBR_Tropical_Foliage",(.045,.18,.075),.88)
WATER=material("PBR_Still_Courtyard_Water",(.025,.12,.15),.12,.22,bump=.01)
RUST=material("PBR_Aged_Copper",(.26,.12,.065),.54,.42)
AMBER=material("PBR_Warm_Light",(1.0,.45,.12),.32,.08)

def bevel(o, amount=.025):
    if amount:
        mod=o.modifiers.new("Small construction edge bevel","BEVEL"); mod.width=amount; mod.segments=2
    return o

def cube(name, loc, dims, mat, edge=.025, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name
    o.dimensions=dims; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:o.data.materials.append(mat)
    if rot:o.rotation_euler=rot
    return bevel(o,edge)

def cylinder(name, loc, radius, depth, mat, vertices=20, rot=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=radius,depth=depth,location=loc,rotation=rot or (0,0,0))
    o=bpy.context.object;o.name=name
    if mat:o.data.materials.append(mat)
    return bevel(o,.012)

def curve(name, pts, radius, mat):
    c=bpy.data.curves.new(name,"CURVE");c.dimensions="3D";c.bevel_depth=radius;c.bevel_resolution=3
    s=c.splines.new("BEZIER");s.bezier_points.add(len(pts)-1)
    for bp,p in zip(s.bezier_points,pts):bp.co=p;bp.handle_left_type="AUTO";bp.handle_right_type="AUTO"
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(mat);return o

def window(prefix,x,y,z,w=1.25,h=1.35,barred=False):
    cube(prefix+"_Window_Reveal",(x,y,z),(w+.22,.16,h+.22),DARK,.012)
    cube(prefix+"_Window_Glass",(x,y-.105,z),(w,.035,h),GLASS,.008)
    for xx in (x-w/2,x+w/2):cube(prefix+"_Window_Frame",(xx,y-.14,z),(.055,.07,h+.12),CREAM,.008)
    for zz in (z-h/2,z+h/2):cube(prefix+"_Window_Frame",(x,y-.14,zz),(w+.05,.07,.055),CREAM,.008)
    cube(prefix+"_Window_Sill",(x,y-.21,z-h/2-.08),(w+.24,.28,.09),STONE,.015)
    if barred:
        for k in range(5):cube(prefix+"_Security_Bar",(x-w*.42+k*w*.21,y-.19,z),(.025,.04,h),DARK,.004)

def door(prefix,x,y,z=1.05,w=1.05,h=2.1,mat=TIMBER):
    cube(prefix+"_Door_Recess",(x,y,z),(w+.18,.18,h+.16),DARK,.012)
    cube(prefix+"_Door_Leaf",(x,y-.115,z),(w,.055,h),mat,.012)
    cube(prefix+"_Door_Handle",(x+w*.34,y-.16,z),(.045,.04,.14),RUST,.008)

def planter(x,y,plantmat=GREEN):
    cube("Landscape_Planter",(x,y,.28),(1.0,.75,.48),STONE,.06)
    for i in range(5):
        xx=x+random.uniform(-.35,.35); yy=y+random.uniform(-.24,.24)
        cylinder("Tropical_Shrub_Stem",(xx,yy,.72),.045,.85,TIMBER,8)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.35,location=(xx,yy,1.0+random.random()*.35))
        leaf=bpy.context.object;leaf.name="Tropical_Shrub_Canopy";leaf.scale=(.8,.8,1.25);leaf.data.materials.append(plantmat)

COLLIDER_INDEX=-1
def collider(prefix,x,y,w,d,h):
    # UCX-prefixed convex boxes become Unreal collision hulls. The browser
    # loader hides these helper meshes after registering their world bounds.
    global COLLIDER_INDEX
    COLLIDER_INDEX+=1
    proxy=cube("UCX_Accra_Residential_Architecture_%02d"%COLLIDER_INDEX,(x,y,h/2),(w,d,h),DARK,0)
    proxy.hide_render=True
    return proxy

def colonial_veranda(cx,cy):
    p="ARCH_Colonial_Veranda";w,d,h=8.2,6.4,4.5
    cube(p+"_Body",(cx,cy,h/2),(w,d,h),PLASTER,.055)
    # Pitched roof planes and visible eaves create a recognisable silhouette.
    cube(p+"_Roof_Left",(cx-2.05,cy,4.85),(4.35,7.0,.22),TERRACOTTA,.018,(0,-.30,0))
    cube(p+"_Roof_Right",(cx+2.05,cy,4.85),(4.35,7.0,.22),TERRACOTTA,.018,(0,.30,0))
    cube(p+"_Veranda_Slab",(cx,cy-3.75,.24),(7.6,1.55,.22),STONE,.025)
    for dx in (-3.1,-1.05,1.05,3.1):
        cylinder(p+"_Veranda_Column",(cx+dx,cy-4.25,1.75),.13,3.05,CREAM,20)
    cube(p+"_Veranda_Beam",(cx,cy-4.25,3.30),(7.7,.24,.22),CREAM,.025)
    for dx in (-2.55,2.55):window(p,cx+dx,cy-3.25,2.65,1.45,1.55,True)
    door(p,cx,cy-3.3)
    cube(p+"_Gable_Fascia",(cx,cy-3.2,4.85),(8.7,.14,.16, ),CREAM,.012)
    for dx in (-3.7,3.7):cube(p+"_Roof_Edge",(cx+dx,cy,4.95),(.12,7.15,.15),WHITE,.012)
    cube(p+"_Rainwater_Tank_Base",(cx+2.7,cy+1.6,4.72),(1.5,1.5,.3),DARK,.025)
    cylinder(p+"_Water_Tank",(cx+2.7,cy+1.6,5.45),.62,1.25,DARK,24)
    collider(p,cx,cy,w,d,h)

def tropical_modernist(cx,cy):
    p="ARCH_Tropical_Modernist";w,d,h=8.2,6.3,5.3
    cube(p+"_Body",(cx,cy,h/2),(w,d,h),CONCRETE,.035)
    cube(p+"_Floating_Roof",(cx,cy,5.48),(9.0,7.15,.3),WHITE,.025)
    cube(p+"_Deep_Canopy",(cx,cy-3.9,3.55),(8.9,1.35,.18),CONCRETE,.018)
    # Horizontal brise-soleil, vertical privacy fins and breeze-block screen.
    for level in (2.45,3.05,3.65):
        cube(p+"_Horizontal_Sunshade",(cx,cy-3.72,level),(8.3,.55,.10),WHITE,.012)
    for dx in (-3.25,-2.65,2.65,3.25):
        cube(p+"_Vertical_Fin",(cx+dx,cy-3.45,2.55),(.16,.38,3.8),DARK,.012)
    for ix in range(5):
        for iz in range(3):
            cube(p+"_Breeze_Block",(cx+1.35+ix*.34,cy-3.55,1.45+iz*.38),(.23,.18,.24),CREAM,.018)
    window(p,cx-1.35,cy-3.28,2.7,2.0,1.45)
    door(p,cx-2.9,cy-3.3)
    cube(p+"_Balcony_Slab",(cx,cy-4.05,4.2),(4.5,1.0,.16),STONE,.018)
    cube(p+"_Balcony_Rail_Top",(cx,cy-4.55,4.75),(4.5,.06,.06),DARK,.012)
    for ix in range(13):cube(p+"_Balcony_Rail",(cx-2.2+ix*.366,cy-4.55,4.48),(.035,.04,.55),DARK,.006)
    collider(p,cx,cy,w,d,h)

def mediterranean_villa(cx,cy):
    p="ARCH_Mediterranean_Villa";w,d,h=8.2,6.3,4.5
    cube(p+"_Body",(cx,cy,h/2),(w,d,h),CREAM,.05)
    # Roof slabs are deliberately asymmetrical, with thick tile edges.
    cube(p+"_Roof_Left",(cx-2.0,cy,4.85),(4.4,7.0,.22),TERRACOTTA,.018,(0,-.34,0))
    cube(p+"_Roof_Right",(cx+2.0,cy,4.85),(4.4,7.0,.22),TERRACOTTA,.018,(0,.34,0))
    for row in range(4):
        for ix in range(11):
            cube(p+"_Roof_Tile",(cx-3.8+ix*.76,cy-3.25+row*.48,5.0-row*.11),(.68,.34,.07),TERRACOTTA,.012)
    for dx in (-2.7,2.7):
        cylinder(p+"_Loggia_Column",(cx+dx,cy-4.0,1.65),.16,3.0,WHITE,24)
        window(p,cx+dx,cy-3.25,2.55,1.35,1.5)
    door(p,cx,cy-3.28,mat=TIMBER)
    cube(p+"_Loggia_Beam",(cx,cy-4.0,3.22),(6.4,.28,.22),WHITE,.025)
    curve(p+"_Loggia_Entry_Arch",[(cx-2.7,cy-4.08,1.1),(cx-2.7,cy-4.08,2.45),(cx-1.9,cy-4.08,3.12),(cx,cy-4.08,3.38),(cx+1.9,cy-4.08,3.12),(cx+2.7,cy-4.08,2.45),(cx+2.7,cy-4.08,1.1)],.095,WHITE)
    cube(p+"_Courtyard_Wall",(cx+5.0,cy-2.0,1.05),(.22,4.6,2.1),CREAM,.025)
    planter(cx+3.8,cy-3.8)
    collider(p,cx,cy,w,d,h)

def brutalist_loft(cx,cy):
    p="ARCH_Brutalist_Loft";w,d,h=8.2,6.3,5.5
    cube(p+"_Concrete_Mass",(cx,cy,h/2),(w,d,h),CONCRETE,.025)
    for z in (2.1,4.15):
        cube(p+"_Cantilever_Slab",(cx,cy-3.7,z),(9.0,1.15,.28),STONE,.018)
    cube(p+"_Glazing_Recess",(cx,cy-3.23,3.05),(5.6,.15,3.6),DARK,.012)
    cube(p+"_Glazing",(cx,cy-3.34,3.05),(5.2,.035,3.2),GLASS,.008)
    for ix in range(9):cube(p+"_Steel_Mullion",(cx-2.45+ix*.61,cy-3.39,3.05),(.045,.045,3.25),DARK,.006)
    for dx in (-3.4,3.4):
        cube(p+"_Concrete_Fin",(cx+dx,cy-3.62,3.0),(.20,.55,4.8),CREAM,.015)
    cube(p+"_Industrial_Door",(cx,cy-3.4,1.1),(1.2,.08,2.1),TIMBER,.012)
    for ix in range(8):cube(p+"_Rooftop_Screen",(cx-3.2+ix*.9,cy+1.9,5.85),(.55,.18,.55),DARK,.012)
    collider(p,cx,cy,w,d,h)

def japanese_influenced(cx,cy):
    p="ARCH_Japanese_Influenced";w,d,h=8.2,6.3,4.5
    cube(p+"_Body",(cx,cy,h/2),(w,d,h),WHITE,.04)
    cube(p+"_Broad_Eave",(cx,cy-3.8,4.65),(9.0,1.45,.18),TIMBER,.018)
    cube(p+"_Roof_Slab",(cx,cy,4.82),(8.8,7.0,.24),DARK,.018)
    for ix in range(19):
        x=cx-3.25+ix*.36
        cube(p+"_Timber_Slat",(x,cy-3.52,2.0),(.075,.18,3.4),TIMBER,.008)
    window(p,cx+1.5,cy-3.2,2.6,1.65,1.45)
    door(p,cx-2.3,cy-3.2)
    cube(p+"_Entry_Court_Wall",(cx+4.65,cy-2.2,1.0),(.22,3.5,2.0),STONE,.025)
    planter(cx-4.3,cy-3.6)
    collider(p,cx,cy,w,d,h)

def minimalist_courtyard(cx,cy):
    p="ARCH_Minimalist_Courtyard";w,d,h=8.2,6.3,4.9
    cube(p+"_Main_Volume",(cx-.7,cy,h/2),(6.8,d,h),WHITE,.025)
    cube(p+"_Floating_Frame_Top",(cx,cy-3.7,5.0),(9.1,.22,.22),CREAM,.012)
    for dx in (-4.35,4.35):cube(p+"_Frame_Pier",(cx+dx,cy-3.7,2.5),(.22,.22,5.0),CREAM,.012)
    cube(p+"_Tall_Glazing",(cx,cy-3.28,2.55),(3.0,.035,3.6),GLASS,.008)
    for ix in range(13):cube(p+"_Timber_Screen",(cx-2.9+ix*.48,cy-3.55,2.45),(.055,.12,3.8),TIMBER,.006)
    cube(p+"_Private_Courtyard_Wall",(cx+5.1,cy-1.5,1.0),(.22,4.4,2.0),WHITE,.02)
    cube(p+"_Reflecting_Pool",(cx+3.7,cy-3.0,.10),(2.2,2.8,.12),WATER,.025)
    collider(p,cx,cy,w,d,h)

# Site layout: a shared pedestrian lane, planted buffers and six visibly different homes.
cube("Site_Pedestrian_Lane",(0,2,-.16),(47,35,.28),STONE,.03)
cube("Site_Laterite_Edge",(0,-15,-.10),(47,1.3,.18),TERRACOTTA,.025)
for x in range(-22,24,4):
    cube("Site_Paving_Joint",(x,2,-.005),(.025,34,.012),DARK,.002)
colonial_veranda(-18,-3.0)
tropical_modernist(-9,-3.0)
mediterranean_villa(0,-3.0)
brutalist_loft(9,-3.0)
japanese_influenced(18,-3.0)
minimalist_courtyard(0,8.5)
for x,y in [(-22,-10),(-14,-10),(-5,-10),(5,-10),(14,-10),(22,-10),(-22,8),(22,8)]:
    planter(x,y)
for x in (-22,22):
    cylinder("Site_Light_Pole",(x,2,2.2),.075,4.4,DARK,12)
    cylinder("Site_Light_Diffuser",(x,2,4.5),.18,.12,AMBER,16)

# Presentation ground, camera and soft late-afternoon lighting.
ground=cube("Presentation_Ground",(0,1,-.12),(55,42,.24),STONE,.02)
world=bpy.context.scene.world or bpy.data.worlds.new("Coastal_World");bpy.context.scene.world=world;world.use_nodes=True
world.node_tree.nodes["Background"].inputs["Color"].default_value=(.30,.39,.43,1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value=.45
bpy.ops.object.light_add(type="AREA",location=(-15,-18,24));key=bpy.context.object;key.name="Warm_Coastal_Sun";key.data.energy=5200;key.data.shape="DISK";key.data.size=11;key.rotation_euler=(math.radians(28),0,math.radians(-28))
bpy.ops.object.light_add(type="AREA",location=(18,9,13));fill=bpy.context.object;fill.name="Cool_Sky_Fill";fill.data.energy=2100;fill.data.color=(.55,.72,1);fill.data.size=15;fill.rotation_euler=(math.radians(22),0,math.radians(145))
bpy.ops.object.camera_add(location=(34,-48,29));cam=bpy.context.object;cam.name="Architecture_Review_Camera";target=Vector((0,0,2.0));direction=target-cam.location;cam.rotation_euler=direction.to_track_quat("-Z","Y").to_euler();cam.data.lens=44;bpy.context.scene.camera=cam
scene=bpy.context.scene;scene.render.engine="CYCLES";scene.cycles.samples=8;scene.cycles.device="CPU";scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.04;scene.cycles.max_bounces=3;scene.cycles.diffuse_bounces=1;scene.cycles.glossy_bounces=1
scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.view_settings.view_transform="AgX"
scene.render.image_settings.file_format="PNG";scene.render.filepath=os.path.join(OUT,"Accra_Residential_Architecture_Preview.png")
bpy.ops.render.render(write_still=True)

# Export only mesh/curve architectural assets. Presentation lights and camera stay out.
bpy.ops.object.select_all(action="DESELECT")
for o in scene.objects:
    if o.type in {"MESH","CURVE"}:
        o.select_set(True)
bpy.context.view_layer.objects.active=next(o for o in scene.objects if o.type=="MESH" and o.name.startswith("ARCH_"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"Accra_Residential_Architecture.glb"),export_format="GLB",use_selection=True,export_apply=True,export_texcoords=True,export_normals=True,export_materials="EXPORT",export_cameras=False,export_lights=False)
fbx=bpy.ops.export_scene.fbx
supported={p.identifier for p in fbx.get_rna_type().properties}
opts={"filepath":os.path.join(OUT,"Accra_Residential_Architecture.fbx"),"use_selection":True,"apply_scale_options":"FBX_SCALE_ALL","bake_space_transform":False,"add_leaf_bones":False,"mesh_smooth_type":"FACE","path_mode":"COPY","embed_textures":True}
fbx(**{k:v for k,v in opts.items() if k in supported})
print("[Accra Streets] Exported six residential architecture archetypes: Colonial veranda, tropical modernist, Mediterranean villa, brutalist loft, Japanese-influenced and minimalist courtyard.")
