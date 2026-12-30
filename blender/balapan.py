import bpy, math, os, sys, random
from mathutils import Vector
random.seed(7)
OUT=os.environ.get("OUT_DIR") or os.path.expanduser("~/workspace/your_files/nano-balapan-terakhir")
os.makedirs(OUT,exist_ok=True)
PREV = "--preview" in sys.argv
SCENES=[int(a) for a in sys.argv[sys.argv.index("--scenes")+1].split(",")] if "--scenes" in sys.argv else [1,2,3,4]

def clear():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
    for d in (bpy.data.meshes,bpy.data.curves,bpy.data.cameras,bpy.data.lights):
        pass
def mat(name,color,rough=.6,metal=0,emit=None,estr=0,alpha=1):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,1)
    b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    if alpha<1:
        b.inputs["Alpha"].default_value=alpha; m.surface_render_method='BLENDED'
    if emit:
        b.inputs["Emission Color"].default_value=(*emit,1); b.inputs["Emission Strength"].default_value=estr
    # procedural noise bump (PBR detail)
    nt=m.node_tree; tex=nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value=18
    tex.inputs["Detail"].default_value=4; tex.inputs["Roughness"].default_value=.8
    bump=nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=.12; bump.inputs["Distance"].default_value=.03
    nt.links.new(tex.outputs["Fac"],bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"],b.inputs["Normal"])
    return m
def assign(o,m):
    if o.data and hasattr(o.data,"materials"): o.data.materials.append(m)
    return o
def box(name,loc,scale,m,rot=(0,0,0),bevel=.03):
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot); o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel>0:
        mod=o.modifiers.new("bev","BEVEL"); mod.width=min(bevel,min(scale)/2.01); mod.segments=3
        bpy.ops.object.shade_smooth()
    return assign(o,m)
def sph(name,loc,scale,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc,rotation=rot,segments=32,ring_count=20)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.shade_smooth(); return assign(o,m)
def cyl(name,loc,r,depth,m,rot=(0,0,0),verts=24):
    bpy.ops.mesh.primitive_cylinder_add(location=loc,rotation=rot,radius=r,depth=depth,vertices=verts)
    o=bpy.context.object; o.name=name; bpy.ops.object.shade_smooth(); return assign(o,m)
def limb(name,p1,p2,r,m):
    p1,p2=Vector(p1),Vector(p2); d=p2-p1
    o=cyl(name,(p1+p2)/2,r,d.length,m,verts=18)
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized())
    sph(name+"_j1",p1,(r,r,r),m); sph(name+"_j2",p2,(r,r,r),m)
    return o
def cone(name,loc,r1,r2,depth,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(location=loc,rotation=rot,radius1=r1,radius2=r2,depth=depth,vertices=28)
    o=bpy.context.object; o.name=name; bpy.ops.object.shade_smooth(); return assign(o,m)
def torus(name,loc,major,minor,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(location=loc,rotation=rot,major_radius=major,minor_radius=minor,major_segments=40,minor_segments=14)
    o=bpy.context.object; o.name=name; bpy.ops.object.shade_smooth(); return assign(o,m)
def text_obj(name,body,loc,size,m,rot=(math.radians(90),0,0)):
    bpy.ops.object.text_add(location=loc,rotation=rot); o=bpy.context.object; o.name=name
    o.data.body=body; o.data.size=size; o.data.align_x='CENTER'; o.data.align_y='CENTER'; o.data.extrude=.012
    return assign(o,m)
def light(name,typ,loc,energy,color,rot=(0,0,0),size=2):
    d=bpy.data.lights.new(name,typ); d.energy=energy; d.color=color
    if typ=='AREA': d.size=size
    if typ=='SUN': d.angle=.12
    o=bpy.data.objects.new(name,d); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
    return o
def camera(loc,target,lens=42,fstop=4):
    d=bpy.data.cameras.new("cam"); d.lens=lens; d.dof.use_dof=True; d.dof.aperture_fstop=fstop
    o=bpy.data.objects.new("cam",d); bpy.context.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    d.dof.focus_distance=(Vector(target)-Vector(loc)).length
    bpy.context.scene.camera=o; return o
def world(color,strength=.5):
    w=bpy.data.worlds.new("W"); bpy.context.scene.world=w; w.use_nodes=True
    bg=w.node_tree.nodes["Background"]; bg.inputs[0].default_value=(*color,1); bg.inputs[1].default_value=strength
def fog_cube(loc,scale,density,color):
    o=box("fog",loc,scale,mat("fogmat",(1,1,1)),bevel=0)
    m=bpy.data.materials.new("vol"); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new("ShaderNodeOutputMaterial"); vol=nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value=density; vol.inputs["Color"].default_value=(*color,1)
    vol.inputs["Anisotropy"].default_value=.4
    nt.links.new(vol.outputs[0],out.inputs["Volume"])
    o.data.materials.clear(); o.data.materials.append(m); return o
def particles(n,area,z,m,r=.012):
    for i in range(n):
        sph("p",(random.uniform(-area,area),random.uniform(-area*.6,area*1.6),random.uniform(.2,z)),(r,r,r),m)

# palette / character lock
SKIN=mat("skin",(.72,.48,.34),.55); SKIN2=mat("skin2",(.62,.40,.27),.55); SKIN3=mat("skin3",(.78,.55,.40),.55)
HAIR=mat("hair",(.015,.012,.012),.45); BLACK=mat("black",(.02,.02,.025),.5)
NAVY=mat("navy",(.03,.06,.16),.55); REDJ=mat("redjacket",(.45,.03,.04),.5); OLIVE=mat("olive",(.16,.20,.08),.6)
JEANS=mat("jeans",(.08,.12,.22),.7); PANTS=mat("pants",(.05,.05,.06),.7); WHITE=mat("white",(.9,.9,.88),.4)
GREY=mat("grey",(.35,.37,.40),.5,.3); CHROME=mat("chrome",(.7,.72,.75),.18,.9); TIRE=mat("tire",(.012,.012,.014),.85)
ASPHALT=mat("asphalt_wet",(.025,.027,.032),.22,.05); CONCRETE=mat("concrete",(.32,.33,.34),.8)
GRASS=mat("grass",(.05,.22,.05),.9); LEAF=mat("leaf",(.04,.18,.05),.85); LEAF2=mat("leaf2",(.08,.30,.07),.85)
TRUNK=mat("trunk",(.16,.09,.05),.9); WATER=mat("water",(.02,.10,.16),.08,.1)
HEADL=mat("headlight",(1,.9,.65),.2,0,(1,.82,.45),6)

def face(x,y,z,skin,look=0,smile=.5,brow=0,head_tilt=0):
    sph("head",(x,y,z),(.21,.20,.25),skin)
    # hair cap + fringe
    sph("hair",(x,y+.035,z+.075),(.225,.215,.24),HAIR)
    box("fringe",(x,y-.145,z+.155),(.33,.09,.10),HAIR,rot=(.35,0,head_tilt),bevel=.05)
    for s in (-1,1):
        sph("eye_w",(x+s*.082+look,y-.185,z+.015),(.038,.02,.045),WHITE)
        sph("eye",(x+s*.082+look*1.4,y-.20,z+.015),(.020,.012,.026),BLACK)
        box("brow",(x+s*.085,y-.19,z+.095),(.085,.018,.02),HAIR,rot=(0,0,s*brow),bevel=.008)
        sph("ear",(x+s*.205,y,z),(.035,.045,.06),skin)
        sph("cheek",(x+s*.12,y-.17,z-.06),(.045,.02,.035),mat("blush",(.75,.35,.28),.7))
    sph("nose",(x,y-.205,z-.035),(.032,.035,.045),skin)
    # mouth: smile arc approximated by thin torus segment (full small torus clipped by face)
    t=torus("mouth",(x,y-.185,z-.115),.055,.011,mat("lips",(.35,.10,.09),.5),rot=(0,0,0))
    t.scale=(1,.45,1)

def person(x,y,rot_yaw,jacket,skin,pose="stand",scale=1.0,helmet_on=True):
    # local forward = -Y rotated by yaw around Z; build in local then rotate group via empty
    root=bpy.data.objects.new("person",None); bpy.context.collection.objects.link(root)
    root.location=(x,y,0); root.rotation_euler=(0,0,rot_yaw); root.scale=(scale,scale,scale)
    before=set(bpy.data.objects)
    bow = .28 if pose=="bow" else 0
    hipz=.92; shz=1.42-bow*.5; shy=-bow*.35
    # legs
    if pose=="ride":
        limb("thighL",(-.16,0,1.02),(-.30,-.42,.78),.105,JEANS); limb("shinL",(-.30,-.42,.78),(-.30,-.30,.42),.085,JEANS)
        limb("thighR",(.16,0,1.02),(.30,-.42,.78),.105,JEANS); limb("shinR",(.30,-.42,.78),(.30,-.30,.42),.085,JEANS)
        box("shoeL",(-.30,-.38,.38),(.13,.30,.09),BLACK,bevel=.035); box("shoeR",(.30,-.38,.38),(.13,.30,.09),BLACK,bevel=.035)
        hipz=1.05; shz=1.58; shy=-.18
    elif pose=="walk":
        limb("legL",(-.14,0,hipz),(-.16,-.28,.48),.10,JEANS); limb("shinL",(-.16,-.28,.48),(-.15,-.42,.07),.08,JEANS)
        limb("legR",(.14,0,hipz),(.17,.24,.50),.10,JEANS); limb("shinR",(.17,.24,.50),(.18,.38,.10),.08,JEANS)
        box("shoeL",(-.15,-.50,.06),(.13,.30,.09),WHITE,bevel=.035); box("shoeR",(.18,.42,.08),(.13,.30,.09),WHITE,rot=(-.3,0,0),bevel=.035)
    else:
        limb("legL",(-.14,0,hipz),(-.17,-.03,.48),.10,JEANS); limb("shinL",(-.17,-.03,.48),(-.18,-.02,.07),.08,JEANS)
        limb("legR",(.14,0,hipz),(.18,.04,.48),.10,JEANS); limb("shinR",(.18,.04,.48),(.20,.05,.07),.08,JEANS)
        box("shoeL",(-.18,-.10,.06),(.13,.30,.09),BLACK,bevel=.035); box("shoeR",(.20,-.03,.06),(.13,.30,.09),BLACK,bevel=.035)
    # torso jacket (tapered capsule-ish)
    sph("hips",(0,0,hipz+.05),(.235,.185,.185),JEANS)
    t=sph("torso",(0,shy*.5,(hipz+shz)/2+.08),(.275,.205,.42),jacket); t.rotation_euler=(bow,0,0)
    box("zipper",(0,shy-.20,(hipz+shz)/2),(.03,.025,.42),GREY,rot=(bow,0,0),bevel=.01)
    sph("hood",(0,shy+.17,shz+.02),(.24,.13,.18),jacket)
    # arms by pose
    if pose=="ride":
        limb("armL",(-.30,shy,shz),(-.42,-.38,1.22),.085,jacket); limb("foreL",(-.42,-.38,1.22),(-.34,-.72,1.12),.07,jacket)
        limb("armR",(.30,shy,shz),(.42,-.38,1.22),.085,jacket); limb("foreR",(.42,-.38,1.22),(.34,-.72,1.12),.07,jacket)
        sph("handL",(-.34,-.74,1.12),(.075,.075,.075),skin); sph("handR",(.34,-.74,1.12),(.075,.075,.075),skin)
    elif pose=="raise":  # Dika warning, one hand up
        limb("armL",(-.30,shy,shz),(-.48,-.10,1.15),.085,jacket); limb("foreL",(-.48,-.10,1.15),(-.42,-.28,.88),.07,jacket)
        sph("handL",(-.42,-.30,.85),(.075,)*3,skin)
        limb("armR",(.30,shy,shz),(.52,-.18,1.72),.085,jacket); limb("foreR",(.52,-.18,1.72),(.46,-.30,2.02),.07,jacket)
        sph("handR",(.46,-.31,2.06),(.08,)*3,skin)
    elif pose=="point":  # Riko challenge
        limb("armL",(-.30,shy,shz),(-.50,.02,1.12),.085,jacket); limb("foreL",(-.50,.02,1.12),(-.44,-.20,.86),.07,jacket)
        sph("handL",(-.44,-.22,.83),(.075,)*3,skin)
        limb("armR",(.30,shy,shz),(.48,-.34,1.40),.085,jacket); limb("foreR",(.48,-.34,1.40),(.40,-.66,1.44),.07,jacket)
        sph("handR",(.39,-.70,1.44),(.075,)*3,skin)
    elif pose=="bow":  # holding helmet in front, head down handled by face pos
        limb("armL",(-.30,shy,shz),(-.44,-.30,1.02),.085,jacket); limb("foreL",(-.44,-.30,1.02),(-.20,-.52,.86),.07,jacket)
        limb("armR",(.30,shy,shz),(.44,-.30,1.02),.085,jacket); limb("foreR",(.44,-.30,1.02),(.20,-.52,.86),.07,jacket)
        sph("handL",(-.19,-.54,.85),(.075,)*3,skin); sph("handR",(.19,-.54,.85),(.075,)*3,skin)
        
        if helmet_on: helmet(0,-.55,.72,BLACK)
    elif pose=="walk":
        limb("armL",(-.30,shy,shz),(-.46,.18,1.12),.085,jacket); limb("foreL",(-.46,.18,1.12),(-.42,.02,.86),.07,jacket)
        sph("handL",(-.42,0,.83),(.075,)*3,skin)
        limb("armR",(.30,shy,shz),(.46,-.20,1.12),.085,jacket); limb("foreR",(.46,-.20,1.12),(.42,-.34,.88),.07,jacket)
        sph("handR",(.42,-.36,.85),(.075,)*3,skin)
    else:
        limb("armL",(-.30,shy,shz),(-.46,-.04,1.12),.085,jacket); limb("foreL",(-.46,-.04,1.12),(-.42,-.16,.86),.07,jacket)
        limb("armR",(.30,shy,shz),(.46,-.04,1.12),(.085),jacket) if False else limb("armR",(.30,shy,shz),(.46,-.04,1.12),.085,jacket)
        limb("foreR",(.46,-.04,1.12),(.42,-.16,.86),.07,jacket)
        sph("handL",(-.42,-.18,.83),(.075,)*3,skin); sph("handR",(.42,-.18,.83),(.075,)*3,skin)
    headz=shz+.42-bow*.35; heady=shy-.06-bow*.25
    face(0,heady,headz,skin,look=.01,brow=.25 if pose in("point","raise") else 0)
    for o in set(bpy.data.objects)-before:
        o.parent=root
    return root

def helmet(x,y,z,m):
    sph("helmet",(x,y,z),(.24,.26,.24),m)
    box("visor",(x,y-.20,z+.03),(.36,.10,.16),mat("visor",(.05,.08,.12),.12,.4),rot=(.25,0,0),bevel=.04)
    box("helmstripe",(x,y,z+.235),(.07,.42,.03),WHITE,bevel=.01)

def motor(x,y,yaw,body_mat,scale=1.0):
    root=bpy.data.objects.new("motor",None); bpy.context.collection.objects.link(root)
    root.location=(x,y,0); root.rotation_euler=(0,0,yaw); root.scale=(scale,)*3
    before=set(bpy.data.objects)
    # forward -Y. wheels
    for wy in (-.78,.78):
        torus("wheel",(0,wy,.36),.30,.085,TIRE,rot=(0,math.radians(90),0))
        cyl("hub",(0,wy,.36),.09,.10,CHROME,rot=(0,math.radians(90),0))
        for a in range(0,360,60):
            limb("spoke",(0,wy,.36),(0,wy+.27*math.cos(math.radians(a)),.36+.27*math.sin(math.radians(a))),.018,CHROME)
    # frame/body sport fairing
    box("fairing",(0,-.42,.72),(.42,.95,.52),body_mat,rot=(-.18,0,0),bevel=.13)
    sph("tank",(0,-.08,.92),(.24,.42,.24),body_mat)
    box("seat",(0,.42,.94),(.34,.72,.16),BLACK,rot=(.10,0,0),bevel=.07)
    box("tail",(0,.82,1.02),(.26,.42,.18),body_mat,rot=(.38,0,0),bevel=.07)
    box("engine",(0,.05,.48),(.36,.55,.36),mat("engine",(.10,.11,.13),.45,.6),bevel=.08)
    limb("forkL",(-.13,-.78,.36),(-.15,-.58,1.02),.035,CHROME); limb("forkR",(.13,-.78,.36),(.15,-.58,1.02),.035,CHROME)
    limb("swingL",(-.14,.78,.36),(-.16,.18,.52),.04,GREY); limb("swingR",(.14,.78,.36),(.16,.18,.52),.04,GREY)
    # handlebar at y=-.72 z=1.12 to match rider hands
    cyl("handlebar",(0,-.72,1.12),.028,.78,CHROME,rot=(0,math.radians(90),0))
    cyl("gripL",(-.34,-.72,1.12),.04,.16,BLACK,rot=(0,math.radians(90),0))
    cyl("gripR",(.34,-.72,1.12),.04,.16,BLACK,rot=(0,math.radians(90),0))
    box("windshield",(0,-.66,1.12),(.40,.04,.42),mat("shield",(.25,.45,.60),.08,.2,alpha=.55),rot=(-.45,0,0),bevel=.03)
    sph("headlight",(0,-.86,.84),(.17,.07,.13),HEADL)
    box("frontfender",(0,-.80,.70),(.30,.55,.07),body_mat,rot=(-.25,0,0),bevel=.03)
    cyl("exhaust",(.24,.55,.42),.075,.72,CHROME,rot=(math.radians(90),0,0))
    for s in (-1,1):
        limb("mirrorstalk",(s*.30,-.70,1.14),(s*.46,-.78,1.34),.018,BLACK)
        box("mirror",(s*.48,-.79,1.37),(.17,.035,.11),BLACK,bevel=.03)
        box("stripe",(s*.225,-.42,.76),(.02,.70,.10),WHITE,rot=(-.18,0,0),bevel=.008)
    for o in set(bpy.data.objects)-before: o.parent=root
    return root

def tree(x,y,s=1,leaf=LEAF):
    limb("trunk",(x,y,0),(x+.15*s,y,1.6*s),.14*s,TRUNK)
    for dx,dy,dz,r in [(0,0,2.2,1.15),(-.7,.1,1.8,.8),(.7,-.1,1.9,.85),(0,.5,2.6,.8)]:
        sph("canopy",(x+dx*s,y+dy*s,dz*s),(r*s,r*s,r*.8*s),leaf)
def lamp_post(x,y,color=(1,.75,.45),energy=60):
    cyl("pole",(x,y,1.8),.05,3.6,GREY)
    sph("lampbulb",(x,y,3.65),(.14,.14,.14),mat("bulb"+str(color),color,.3,0,color,5))
    light("lamp",'POINT',(x,y,3.6),energy,color)
def ground_road(w=14,l=40):
    box("road",(0,6,-.06),(w,l,.12),ASPHALT,bevel=0)
    # lane markings
    for i in range(-4,14):
        box("mark",(0,i*2.2,.012),(.16,1.1,.012),mat("paint",(.85,.85,.8),.4),bevel=0)
    for s in (-1,1):
        box("kerb",(s*(w/2+.35),6,.09),(.7,l,.18),CONCRETE,bevel=0)
def setup_render():
    sc=bpy.context.scene; sc.render.engine='CYCLES'
    sc.cycles.samples=10 if PREV else 12; sc.cycles.use_denoising=True
    sc.cycles.device='CPU'; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.05
    sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=3; sc.cycles.transparent_max_bounces=2; sc.cycles.volume_bounces=0
    try:
        sc.cycles.volume_step_rate=4
    except Exception: pass
    sc.render.resolution_x=540 if PREV else 1080; sc.render.resolution_y=960 if PREV else 1920
    sc.render.resolution_percentage=100; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.film_transparent=False
    try: sc.cycles.volume_bounces=1
    except Exception: pass

RAINBOW=[(1,.1,.15),(1,.45,.05),(1,.85,.1),(.15,.9,.3),(.1,.55,1),(.45,.2,1),(1,.25,.8)]

def scene1():
    clear(); world((.012,.025,.07),.55); setup_render()
    ground_road(9,44)
    # river sides + bridge deck rails with rainbow lights
    box("riverL",(-8.5,8,-.25),(7,44,.1),WATER,bevel=0); box("riverR",(8.5,8,-.25),(7,44,.1),WATER,bevel=0)
    for s in (-1,1):
        for i in range(13):
            y=-4+i*2.0
            cyl("railpost",(s*4.6,y,.55),.045,1.1,CHROME)
            c=RAINBOW[i%len(RAINBOW)]
            sph("rainbowbulb",(s*4.6,y,1.18),(.11,.11,.11),mat(f"rb{i%7}",c,.3,0,c,7))
            if i%3==0: light("rblight",'POINT',(s*4.4,y,1.3),14,c)
        cyl("railbar",(s*4.6,8,1.12),.035,26,CHROME,rot=(math.radians(90),0,0))
        cyl("railbar2",(s*4.6,8,.65),.03,26,CHROME,rot=(math.radians(90),0,0))
    # arch over bridge far
    for i in range(17):
        a=math.pi*i/16; x=5.2*math.cos(a); z=1.0+4.6*math.sin(a); c=RAINBOW[i%7]
        sph("archbulb",(x,13,z),(.16,.16,.16),mat(f"rb{i%7}",c,.3,0,c,8))
    for s in (-1,1): cyl("archleg",(s*5.2,13,1.6),.14,3.4,GREY)
    text_obj("sign","JEMBATAN PELANGI",(0,12.8,5.9),.34,mat("signm",(1,.85,.3),.4,0,(1,.7,.2),2.2))
    for x,y in [(-6,2),(6,4),(-6.5,10),(6.5,12)]: tree(x,y,1.3)
    for x,y in [(-4.2,-1),(4.2,5),(-4.2,9)]: lamp_post(x,y)
    # distant city blocks + windows
    for i in range(10):
        x=random.choice([-11,-9,9,11])+random.uniform(-1,1); y=14+random.uniform(0,10); h=random.uniform(3,7)
        box("building",(x,y,h/2),(3,3,h),mat("bld",(.05,.07,.12),.8),bevel=.05)
        for _ in range(8):
            box("window",(x+random.uniform(-1,1),y-1.52,random.uniform(.6,h-.4)),(.28,.03,.36),
                mat("win",(1,.75,.4),.4,0,(1,.65,.3),2.5),bevel=0)
    # Nano riding black motor toward camera-left diagonal, rim light
    motor(.1,.9,math.radians(-18),mat("motorblack",(.015,.015,.02),.28,.35),1.05)
    p=person(.1,.9,math.radians(-18),NAVY,SKIN,"ride",1.05)
    light("rim",'AREA',(-3.5,5,3.2),900,(.45,.75,1),rot=(math.radians(70),0,math.radians(-30)),size=3)
    light("key",'AREA',(3,-4,4.5),650,(1,.8,.6),rot=(math.radians(55),0,math.radians(25)),size=3)
    light("headbeam",'SPOT',(-.4,.2,1.0),180,(1,.85,.55),rot=(math.radians(78),0,math.radians(12)))
    fog_cube((0,12,2.2),(16,22,4.5),.012,(.55,.68,.9))
    particles(90,7,3.5,mat("dust",(.8,.85,1),.5,0,(.6,.7,1),1.2),.014)
    camera((2.2,-6.6,2.0),(0,2.2,1.35),lens=36,fstop=3.2)

def scene2():
    clear(); world((.014,.03,.08),.5); setup_render(); ground_road(11,40)
    for x,y in [(-5.5,0),(5.5,3),(-5.5,8),(5.5,11)]: lamp_post(x,y)
    for x,y in [(-7,5),(7,7),(-7,12)]: tree(x,y,1.25)
    # shop rows background
    for s in (-1,1):
        for i in range(4):
            y=4+i*4.2; h=3.6+i*.4
            box("shop",(s*8.2,y,h/2),(4.4,3.8,h),mat(f"shop{s}{i}",(.10+ .03*i,.09,.12),.8),bevel=.04)
            box("shopwin",(s*5.95,y,1.35),(.06,2.6,1.7),mat("shopglass",(.5,.75,.9),.15,.2,(.35,.55,.75),1.4),bevel=0)
            box("awning",(s*5.8,y,2.45),(1.0,3.0,.08),mat("awn",(.5,.08,.08) if i%2 else (.05,.25,.35),.7),rot=(0,s*.35,0),bevel=.02)
    text_obj("toko","TOKO MAKMUR",(-5.9,6.1,3.05),.34,mat("tokosign",(1,.8,.3),.4,0,(1,.65,.2),2),rot=(math.radians(90),0,math.radians(90)))
    # Nano left black, Riko right red, Dika center-back warning
    motor(-1.35,.5,math.radians(-28),mat("motorblack",(.015,.015,.02),.28,.35),1.0)
    person(-1.35,.5,math.radians(-28),NAVY,SKIN,"ride",1.0)
    motor(1.45,.8,math.radians(28),mat("motorred",(.32,.02,.03),.25,.35),1.0)
    person(1.95,1.9,math.radians(18),REDJ,SKIN2,"point",1.02)
    person(.1,3.1,math.radians(0),OLIVE,SKIN3,"raise",1.02)
    light("key",'AREA',(0,-5,5),800,(1,.82,.62),rot=(math.radians(55),0,0),size=4)
    light("rim",'AREA',(-4,6,3.5),800,(.45,.75,1),rot=(math.radians(70),0,math.radians(-25)),size=3)
    fog_cube((0,11,2),(18,20,4),.010,(.55,.68,.9))
    particles(70,7,3.2,mat("dust",(.8,.85,1),.5,0,(.6,.7,1),1.0),.013)
    camera((0,-8.2,2.1),(0,1.6,1.25),lens=36,fstop=4)

def police_car(x,y,yaw):
    root=bpy.data.objects.new("patrol",None); bpy.context.collection.objects.link(root)
    root.location=(x,y,0); root.rotation_euler=(0,0,yaw); before=set(bpy.data.objects)
    box("carbody",(0,0,.62),(1.85,4.3,.78),WHITE,bevel=.16)
    box("carcab",(0,.15,1.22),(1.65,2.2,.72),mat("carglass",(.06,.14,.22),.12,.4),bevel=.14)
    box("carstripeL",(-.94,0,.68),(.03,4.0,.34),NAVY,bevel=0); box("carstripeR",(.94,0,.68),(.03,4.0,.34),NAVY,bevel=0)
    box("carhoodstripe",(0,-1.75,1.03),(1.2,1.0,.04),NAVY,bevel=.02)
    for sx in (-.82,.82):
        for sy in (-1.45,1.45):
            torus("carwheel",(sx,sy,.38),.30,.11,TIRE,rot=(0,math.radians(90),0))
            cyl("carhub",(sx,sy,.38),.15,.08,CHROME,rot=(0,math.radians(90),0))
    sph("carheadL",(-.58,-2.16,.72),(.24,.06,.15),HEADL); sph("carheadR",(.58,-2.16,.72),(.24,.06,.15),HEADL)
    box("grille",(0,-2.16,.55),(.95,.05,.30),BLACK,bevel=.03)
    # light bar red/blue
    box("lightbar",(0,.15,1.68),(1.25,.42,.16),BLACK,bevel=.05)
    box("redlight",(-.32,.15,1.72),(.55,.36,.18),mat("redlamp",(1,.05,.08),.25,0,(1,.04,.06),9),bevel=.05)
    box("bluelight",(.32,.15,1.72),(.55,.36,.18),mat("bluelamp",(.08,.25,1),.25,0,(.08,.3,1),9),bevel=.05)
    text_obj("polisi_side","POLISI",(-.97,0,.70),.34,WHITE,rot=(math.radians(90),0,math.radians(-90)))
    text_obj("polisi_front","POLISI",(0,-2.20,1.02),.30,NAVY)
    for o in set(bpy.data.objects)-before: o.parent=root
    return root

def scene3():
    clear(); world((.012,.028,.075),.5); setup_render(); ground_road(11,42)
    for x,y in [(-5.5,1),(5.5,6),(-5.5,11)]: lamp_post(x,y)
    for x,y in [(-7,7),(7,10),(-7,14)]: tree(x,y,1.3)
    for s in (-1,1):
        for i in range(3):
            y=6+i*5; box("bld",(s*8.6,y,2.2),(4.6,4.2,4.4),mat("bld2",(.06,.08,.13),.85),bevel=.05)
            for _ in range(6):
                box("win",(s*6.25,y+random.uniform(-1.4,1.4),random.uniform(.8,3.8)),(.05,.4,.5),
                    mat("win",(1,.75,.4),.4,0,(1,.65,.3),2.2),bevel=0)
    police_car(1.9,4.6,math.radians(-14))
    light("redglow",'POINT',(1.2,3.2,2.0),260,(1,.08,.1))
    light("blueglow",'POINT',(2.7,3.2,2.0),260,(.15,.35,1))
    # officer standing firm left of car
    person(.15,2.6,math.radians(8),NAVY,SKIN2,"stand",1.04)
    # officer cap + badge + belt (approx at world pos, yaw ~facing camera)
    cyl("cap",(.15,2.52,2.06),.24,.13,NAVY); box("capbrim",(.15,2.28,2.0),(.34,.24,.035),BLACK,bevel=.015)
    sph("badge",(.02,2.36,1.55),(.05,.02,.06),mat("gold",(1,.75,.2),.3,.8,(1,.6,.1),.6))
    # Nano bowed holding helmet, black motor beside
    motor(-2.1,.9,math.radians(72),mat("motorblack",(.015,.015,.02),.28,.35),1.0)
    person(-.85,.35,math.radians(-8),NAVY,SKIN,"bow",1.03)
    light("key",'AREA',(-2,-5,4.6),650,(1,.84,.66),rot=(math.radians(55),0,math.radians(-15)),size=3.5)
    light("rimred",'AREA',(-4,5,2.6),500,(1,.15,.18),rot=(math.radians(70),0,math.radians(-30)),size=3)
    light("rimblue",'AREA',(4.5,5,2.6),500,(.2,.45,1),rot=(math.radians(70),0,math.radians(30)),size=3)
    fog_cube((0,12,2),(18,20,4),.009,(.55,.65,.9))
    particles(60,7,3,mat("dust",(.8,.85,1),.5,0,(.6,.7,1),.9),.013)
    camera((-.4,-7.8,2.05),(.1,2.0,1.2),lens=38,fstop=4)

def scene4():
    clear(); world((.45,.68,.95),.85); setup_render()
    box("plaza",(0,7,-.06),(22,34,.12),mat("paving",(.55,.52,.47),.85),bevel=0)
    box("grassL",(-8,7,.02),(6,30,.08),GRASS,bevel=0); box("grassR",(8,7,.02),(6,30,.08),GRASS,bevel=0)
    for i in range(9): box("paveline",(0,-3+i*2.6,.015),(9,.14,.015),mat("paveline",(.4,.38,.34),.85),bevel=0)
    # big banyan center back
    limb("banyan",(0,11,0),(.3,11,3.2),.42,TRUNK)
    for dx,dy,dz,r in [(0,0,4.6,2.6),(-2,.3,4.0,1.8),(2,-.2,4.1,1.9),(0,.8,5.6,1.9)]:
        sph("banyancanopy",(dx,11+dy,dz),(r,r,r*.72),LEAF2)
    for i in range(12):
        a=i/12*math.tau; limb("root",(math.cos(a)*1.4,11+math.sin(a)*1.0,2.6),(math.cos(a)*2.0,11+math.sin(a)*1.5,0),.05,TRUNK)
    # fountain
    cyl("fountainbasin",(3.8,6.5,.28),1.25,.55,CONCRETE); cyl("fountainwater",(3.8,6.5,.58),1.1,.06,WATER)
    cyl("fountainpole",(3.8,6.5,1.0),.14,.95,CONCRETE)
    for i in range(16):
        a=i/16*math.tau
        limb("jet",(3.8,6.5,1.55),(3.8+math.cos(a)*.95,6.5+math.sin(a)*.95,.62),.022,mat("jetm",(.65,.85,1),.15,0,(.4,.65,.9),.7))
    # mosque dome + minaret back right, pendopo left
    box("mosque",(7.5,17,1.6),(6,4,3.2),WHITE,bevel=.06)
    sph("dome",(7.5,17,4.1),(1.9,1.9,1.5),mat("dome",(.05,.35,.30),.35,.3))
    cone("domespire",(7.5,17,5.9),.16,.02,.9,mat("gold",(1,.75,.2),.3,.8))
    cyl("minaret",(10.6,17,3.2),.42,6.4,WHITE); cone("minarettop",(10.6,17,6.9),.62,.05,1.1,mat("dome",(.05,.35,.30),.35,.3))
    box("pendopo",(-7.5,16,1.1),(6.5,4.5,2.2),mat("pendopo",(.85,.78,.66),.8),bevel=.05)
    cone("pendoporoof",(-7.5,16,3.3),4.4,.4,1.7,mat("roof",(.30,.12,.07),.8),rot=(0,0,math.radians(45)))
    for x,y in [(-5.5,2),(5.8,1),(-6,9),(6.2,12),(-4.5,14)]: tree(x,y,1.15,LEAF2)
    for x,y in [(-4.2,-1),(4.2,3),(-4.2,8)]: lamp_post(x,y,(1,.85,.6),18)
    # benches
    for x,y in [(-3.4,4.5),(3.2,10.5)]:
        box("bench",(x,y,.48),(1.9,.5,.1),TRUNK,bevel=.03); box("benchback",(x,y+.28,.82),(1.9,.08,.55),TRUNK,bevel=.03)
    person(-.85,.4,math.radians(-12),NAVY,SKIN,"walk",1.03)
    person(.85,.75,math.radians(12),OLIVE,SKIN3,"walk",1.03)
    light("sun",'SUN',(6,-4,12),4.2,(1,.82,.58),rot=(math.radians(48),0,math.radians(35)))
    light("fill",'AREA',(0,-6,5),350,(.75,.85,1),rot=(math.radians(55),0,0),size=5)
    fog_cube((0,16,2.5),(24,16,5),.006,(.85,.9,1))
    particles(50,8,4,mat("pollen",(1,.9,.6),.5,0,(1,.8,.4),.8),.014)
    camera((0,-7.4,2.0),(0,2.2,1.35),lens=38,fstop=5)


def scene5():
    # close-up telepon Ibu: ruang tunggu malam, Nano duduk menunduk pegang HP "IBU"
    clear(); world((.02,.035,.07),.45); setup_render()
    box("floor",(0,3,-.06),(16,18,.12),mat("floor",(.16,.18,.22),.35),bevel=0)
    box("wall",(0,6.5,2.4),(16,.3,4.8),mat("wall",(.20,.24,.32),.85),bevel=0)
    for i in range(3):
        box("windowglow",(-3.6+i*3.6,6.3,3.1),(2.2,.08,1.7),mat("nightwin",(.25,.45,.70),.2,0,(.2,.4,.65),1.1),bevel=.02)
        box("winframe",(-3.6+i*3.6,6.28,3.1),(.08,.1,1.7),GREY,bevel=0)
    # bench
    box("benchseat",(0,1.15,.62),(3.4,.75,.14),TRUNK,bevel=.04)
    box("benchback",(0,1.55,1.12),(3.4,.12,.85),TRUNK,bevel=.04)
    for sx in (-1.5,1.5): box("benchleg",(sx,1.15,.3),(.12,.6,.6),GREY,bevel=.02)
    # Nano bowed holding helmet pose repurposed: phone in front instead (helmet hidden by phone close)
    person(0,.55,math.radians(-6),NAVY,SKIN,"bow",1.12,helmet_on=False)
    # phone with IBU screen in front of hands, glowing
    box("phone",(0,-.12,1.02),(.34,.045,.62),BLACK,rot=(-.35,0,0),bevel=.03)
    box("phonescreen",(0,-.155,1.03),(.30,.02,.55),mat("screen",(.75,.88,1),.2,0,(.55,.75,1),2.6),rot=(-.35,0,0),bevel=.01)
    text_obj("ibu","IBU",(0,-.19,1.22),.17,NAVY,rot=(math.radians(70),0,0))
    text_obj("panggil","memanggil...",(0,-.185,.98),.075,GREY,rot=(math.radians(70),0,0))
    sph("calldot",(-.09,-.19,.82),(.045,.02,.045),mat("greendot",(.1,.9,.3),.3,0,(.1,.9,.3),3))
    sph("calldot2",(.09,-.19,.82),(.045,.02,.045),mat("reddot",(.95,.12,.12),.3,0,(.95,.1,.1),3))
    light("key",'AREA',(-2.2,-3.5,3.4),520,(1,.85,.68),rot=(math.radians(55),0,math.radians(-18)),size=2.5)
    light("phoneglow",'POINT',(0,-.5,1.25),26,(.6,.8,1))
    light("rim",'AREA',(2.8,3.5,3.0),420,(.45,.7,1),rot=(math.radians(70),0,math.radians(30)),size=2.5)
    particles(35,5,3,mat("dust",(.8,.85,1),.5,0,(.6,.7,1),.7),.011)
    camera((.55,-3.6,1.75),(0,.35,1.30),lens=46,fstop=2.8)

FUNCS={1:scene1,2:scene2,3:scene3,4:scene4,5:scene5}
import time
for n in SCENES:
    t0=time.time(); FUNCS[n]()
    name=f"blender-frame-{n}"+("-prev" if PREV else "")+".jpg"
    bpy.context.scene.render.filepath=os.path.join(OUT,name)
    bpy.context.scene.render.image_settings.file_format='JPEG'; bpy.context.scene.render.image_settings.quality=90
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name} in {time.time()-t0:.1f}s samples={bpy.context.scene.cycles.samples}")
