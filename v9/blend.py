import bpy,bmesh,gzip,json,math,sys,time,pathlib
from mathutils import Matrix,Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
d=pathlib.Path(args[0]); out=pathlib.Path(args[1]); out.mkdir(exist_ok=True); frames=[int(x) for x in args[2].split(',')]
SAMPLES=int(args[3]) if len(args)>3 else 24
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SAMPLES; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.08; cy.use_denoising=True
cy.max_bounces=5; cy.diffuse_bounces=3; cy.glossy_bounces=2; sc.render.use_persistent_data=True
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=int(__import__("os").environ.get("PCT","100")); sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.15
def lin(h): 
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]; return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]+[1]
# jenis permukaan: (roughness, skala noise, variasi warna, tinggi bump)
JENIS={'#a9a298':(.85,9,.22,.35),'#7c8f55':(.95,14,.45,.6),'#8d8478':(.8,8,.2,.3),'#3d4a4a':(.15,3,.1,.02),'#e9dcc0':(.9,18,.08,.18),'#cfe0d6':(.9,18,.08,.18),'#eecfb4':(.9,18,.08,.18),'#d9c9a8':(.9,18,.1,.2),'#cfd6ea':(.9,18,.08,.18),
 '#8a4a3a':(.6,6,.3,.4),'#a8553f':(.6,6,.3,.4),'#6b6f78':(.45,6,.2,.3),'#8a6a44':(.55,3,.35,.25),'#c9a46a':(.45,3,.3,.15),'#5a3d2c':(.55,4,.35,.25),'#b5643f':(.7,12,.2,.2),'#3f7a3a':(.75,7,.55,.9),'#c8362f':(.25,2,.03,0),'#3f7fc4':(.3,2,.03,0),'#1c1c20':(.5,30,.2,.2)}
MATS={}
NYALA={'#ffdf9e':('#ffc66a',2.6),'#fff0c8':('#ffe2a8',7),'#ffd9a0':('#ffcf88',7),'#fff6d8':('#fff2cc',6),'#ff2a2a':('#ff1a1a',4),'#ff1f1f':('#ff1010',14),'#1f5bff':('#1244ff',16),'#eef6ff':('#eaf4ff',4),
 '#ff2f3f':('#ff2030',5),'#ff8a1f':('#ff7a10',5),'#ffd21f':('#ffc810',5),'#35d04a':('#20d040',5),'#1fb6ff':('#10a8ff',5),'#3f5bff':('#2a44ff',5),'#b23cff':('#a020ff',5)}
JENIS_BASAH={'#2b2d33','#30323a','#0d1c30'}
def mat(col):
    if col in MATS: return MATS[col]
    m=bpy.data.materials.new(col); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; base=lin(col)
    rough,skala,var,bump=JENIS.get(col.lower(),(.72,45,.1,.08))
    if col.lower() in JENIS_BASAH: rough,skala,var,bump=(.16 if col.lower()=='#0d1c30' else .34),6,.25,.12
    b.inputs['Roughness'].default_value=rough; b.inputs['Base Color'].default_value=base
    geo=nt.nodes.new('ShaderNodeNewGeometry') if col.lower() in JENIS else nt.nodes.new('ShaderNodeTexCoord')
    nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=skala; nz.inputs['Detail'].default_value=6
    nt.links.new(geo.outputs['Position' if col.lower() in JENIS else 'Object'],nz.inputs['Vector'])
    mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=1-var; mr.inputs['To Max'].default_value=1+var*.5
    nt.links.new(nz.outputs['Fac'],mr.inputs['Value'])
    mix=nt.nodes.new('ShaderNodeVectorMath'); mix.operation='SCALE'; mix.inputs[0].default_value=base[:3]
    nt.links.new(mr.outputs['Result'],mix.inputs['Scale']); nt.links.new(mix.outputs[0],b.inputs['Base Color'])
    if bump:
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.04
        nt.links.new(nz.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
    if col.lower() in NYALA:
        ec,es=NYALA[col.lower()]; b.inputs['Emission Color'].default_value=lin(ec); b.inputs['Emission Strength'].default_value=es
    MATS[col]=m; return m
FM={}
def facemat(i):
    if i in FM: return FM[i]
    m=bpy.data.materials.new(i); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.55
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(str((d/'muka'/f'{i}.png').resolve())); t.extension='CLIP'
    nt.links.new(t.outputs['Color'],b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'],b.inputs['Alpha']); FM[i]=m; return m
ME={}
def mesh(k):
    if k in ME: return ME[k]
    V=[];F=[]
    if k=='ring':
        w,h,dp,r,tp=.8,.78,.2,.1,1
    else: w,h,dp,r,tp=[float(x) for x in k.split(',')]
    half=[w/2,h/2,dp/2]; r=min(r,*half); N=8; idx={}
    def vert(q):
        inner=[max(-(half[m]-r),min(half[m]-r,q[m])) for m in range(3)]
        n=Vector([q[m]-inner[m] for m in range(3)])
        p=Vector(inner)+(n.normalized()*r if r and n.length>1e-9 else Vector((0,0,0))) if r else Vector(q)
        t=1+(tp-1)*(p[1]/(h or 1)+.5); p.x*=t; p.z*=t
        key=tuple(round(v,5) for v in p)
        if key not in idx: idx[key]=len(V); V.append(key)
        return idx[key]
    for a in range(3):
        for s in (-1,1):
            b,c=(a+1)%3,(a+2)%3
            def at(i,j):
                q=[0,0,0]; q[a]=s*half[a]; q[b]=(i/N*2-1)*half[b]; q[c]=(j/N*2-1)*half[c]; return vert(q)
            for i in range(N):
                for j in range(N):
                    f=[at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)]
                    if s<0: f=f[::-1]
                    u=[]
                    for x in f:
                        if x not in u: u.append(x)
                    if len(u)>2: F.append(u)
    me=bpy.data.meshes.new(k); me.from_pydata(V,[],F); me.validate()
    for p in me.polygons: p.use_smooth=True
    me.materials.append(None); ME[k]=me; return me
def plane(i,size):
    k=f'muka{i}{size}'
    if k in ME: return ME[k]
    h=size/2; me=bpy.data.meshes.new(k); me.from_pydata([(-h,-h,0),(h,-h,0),(h,h,0),(-h,h,0)],[],[(0,1,2,3)])
    uv=me.uv_layers.new()
    for n,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[n].uv=c
    me.materials.append(facemat(i)); ME[k]=me; return me
# langit, cahaya, kamera
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']
tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,2.6); nt.links.new(tc.outputs['Generated'],mp.inputs['Vector'])
nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3.2; nz.inputs['Detail'].default_value=10; nz.inputs['Roughness'].default_value=.62; nt.links.new(mp.outputs[0],nz.inputs['Vector'])
rp=nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.47; rp.color_ramp.elements[1].position=.7; nt.links.new(nz.outputs['Fac'],rp.inputs['Fac']); nt.links.new(rp.outputs['Color'],bg.inputs['Color'])
su=bpy.data.lights.new('s','SUN'); so=bpy.data.objects.new('s',su); sc.collection.objects.link(so)
def lampu(nm,tipe):
    l=bpy.data.lights.new(nm,tipe); o=bpy.data.objects.new(nm,l); sc.collection.objects.link(o); return o
key=lampu('key','AREA'); key.data.size=3
PL=[lampu(f'p{i}','POINT') for i in range(4)]
# kabut volumetrik untuk malam
bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); vm=bpy.data.meshes.new('vol'); bm.to_mesh(vm); bm.free()
vmat=bpy.data.materials.new('vol'); vmat.use_nodes=True; vt=vmat.node_tree; vt.nodes.remove(vt.nodes['Principled BSDF'])
pv=vt.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value=.011; pv.inputs['Color'].default_value=(.6,.7,1,1); pv.inputs['Anisotropy'].default_value=.35
vt.links.new(pv.outputs[0],vt.nodes['Material Output'].inputs['Volume']); vm.materials.append(vmat)
vo=bpy.data.objects.new('vol',vm); sc.collection.objects.link(vo); vo.scale=(44,60,14); vo.location=(0,14,6.5); cy.volume_bounces=0; cy.volume_step_rate=2
def suasana(env,lok):
    malam=env=='malam'; ruang=env=='ruang'
    rp.color_ramp.elements[0].color=(.004,.008,.028,1) if malam else (.3,.5,.85,1)
    rp.color_ramp.elements[1].color=(.035,.04,.075,1) if malam else (1.15,1.02,.9,1)
    bg.inputs['Strength'].default_value=1.0 if malam else .85
    su.energy=.5 if malam else (0 if ruang else 3.8); su.color=(.5,.65,1) if malam else (1,.82,.58); su.angle=math.radians(3)
    so.rotation_euler=(C.to_3x3()@Vector((.62,.5 if not malam else .8,.42))).to_track_quat('Z','Y').to_euler()
    vo.hide_render=not(malam and lok in('jembatan','jalan'))
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.sensor_fit='VERTICAL'
# bloom
sc.use_nodes=True; ct=sc.node_tree; rl=ct.nodes.get('Render Layers') or ct.nodes.new('CompositorNodeRLayers'); cp=ct.nodes.get('Composite') or ct.nodes.new('CompositorNodeComposite')
gl=ct.nodes.new('CompositorNodeGlare'); gl.glare_type='BLOOM'; gl.threshold=1.1; gl.mix=-.55; gl.size=7
ct.links.new(rl.outputs['Image'],gl.inputs['Image']); ct.links.new(gl.outputs['Image'],cp.inputs['Image'])
sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.45; cy.motion_blur_position='START'
def M4(M): return C@Matrix([[M[c*4+i] for c in range(4)] for i in range(4)])
def kamera(k):
    e=C.to_3x3()@Vector(k['e']); c=C.to_3x3()@Vector(k['c']); return e,(c-e).to_track_quat('-Z','Y').to_euler(),(c-e).length,c
def kunci(o,a,b):
    o.animation_data_clear()
    for fr,m in((1,a),(2,b)):
        o.matrix_world=m; o.keyframe_insert('location',frame=fr); o.keyframe_insert('rotation_euler',frame=fr); o.keyframe_insert('scale',frame=fr)
pool=[]
for f in frames:
    t0=time.time(); r=json.load(gzip.open(d/f'{f:05d}.json.gz','rt'))
    suasana(r['env'],r['lok']); nx=r.get('next'); nl=0; biru=[]
    cy.samples=1 if r.get('hitam') else SAMPLES
    for n,it in enumerate(r['it']):
        kind,M,col=it[0],it[1],it[2]
        me=plane(col,it[3]) if kind=='muka' else mesh(kind)
        if n==len(pool):
            o=bpy.data.objects.new('o',me); sc.collection.objects.link(o); pool.append(o)
        o=pool[n]; o.data=me; o.hide_render=False
        if kind!='muka':
            o.material_slots[0].link='OBJECT'; o.material_slots[0].material=mat(col)
        kunci(o,M4(M),M4(nx['M'][n] if nx else M))
        if kind!='muka' and col.lower() in('#ff1f1f','#1f5bff') and nl<2:
            L=PL[nl]; L.data.color=(1,.03,.02) if col.lower()=='#ff1f1f' else (.02,.1,1); L.data.energy=260; L.location=M4(M).translation+Vector((0,0,.4)); L.hide_render=False; nl+=1
    for o in pool[len(r['it']):]: o.hide_render=True
    e,rot,jarak,c=kamera(r['cam']); e2,rot2,_,_=kamera(nx['cam'] if nx else r['cam'])
    co.animation_data_clear()
    for fr,(p,q) in enumerate(((e,rot),(e2,rot2)),1):
        co.location=p; co.rotation_euler=q; co.keyframe_insert('location',frame=fr); co.keyframe_insert('rotation_euler',frame=fr)
    cam.angle_y=math.radians(r['cam']['fv']); cam.dof.use_dof=True; cam.dof.focus_distance=jarak; cam.dof.aperture_fstop=.6 if r['dof'] else 2.2
    # lampu pengisi wajah
    key.location=c+(e-c).normalized()*3.2+Vector((1.6,0,2.2)); key.rotation_euler=(c-key.location).to_track_quat('-Z','Y').to_euler()
    key.data.energy={'malam':110,'ruang':230,'pagi':45}[r['env']]; key.data.color=(1,.86,.72) if r['env']=='malam' else (1,.96,.92)
    if r['sirine'] and nl==0:
        for j,(dx,col_) in enumerate(((-2.4,(1,.03,.02)),(2.4,(.02,.1,1)))):
            L=PL[j]; L.data.color=col_; L.location=c+Vector((dx,0,1.0))+(e-c).normalized()*1.2; L.data.energy=190 if (f//6)%2==j else 6; L.hide_render=False
        nl=2
    for L in PL[nl:]: L.hide_render=True
    sc.frame_set(1)
    sc.render.filepath=str((out/f'{f:05d}.png').resolve()); bpy.ops.render.render(write_still=True)
    print(f'frame {f}: {time.time()-t0:.1f} s',flush=True)
