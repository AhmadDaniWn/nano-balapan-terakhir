import bpy, math, os, random
from mathutils import Vector
random.seed(7)
OUT = os.path.expanduser("~/workspace/lumajang")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
D = math.radians

def mat(name, color, rough=0.8, metal=0.0, emit=None, emit_str=1.0):
    m = bpy.data.materials.new(name)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        try:
            b.inputs["Emission Color"].default_value = (*emit, 1)
            b.inputs["Emission Strength"].default_value = emit_str
        except Exception:
            pass
    # procedural PBR micro-detail: noise -> bump + roughness variation
    nt = m.node_tree
    tex = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 14
    noise.inputs["Detail"].default_value = 5
    noise.inputs["Roughness"].default_value = 0.75
    bumpn = nt.nodes.new("ShaderNodeBump")
    bumpn.inputs["Strength"].default_value = 0.22
    bumpn.inputs["Distance"].default_value = 0.06
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (max(0.05, rough - 0.18),) * 3 + (1,)
    ramp.color_ramp.elements[1].position = 0.8
    ramp.color_ramp.elements[1].color = (min(1.0, rough + 0.15),) * 3 + (1,)
    nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bumpn.inputs["Height"])
    nt.links.new(bumpn.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Roughness"])
    return m

ASPHALT = mat("asphalt", (0.03, 0.03, 0.035), 0.95)
CONCRETE = mat("concrete", (0.35, 0.34, 0.32), 0.9)
GRASS = mat("grass", (0.04, 0.16, 0.03), 1.0)
GRASS2 = mat("grass2", (0.06, 0.22, 0.04), 1.0)
WHITE = mat("white", (0.75, 0.74, 0.70), 0.7)
CREAM = mat("cream", (0.65, 0.55, 0.38), 0.8)
ROOF = mat("roof", (0.25, 0.08, 0.04), 0.85)
ROOF_D = mat("roof_d", (0.08, 0.05, 0.04), 0.85)
GLASS = mat("glass", (0.05, 0.12, 0.18), 0.15, metal=0.4)
GREEN_DOME = mat("dome", (0.02, 0.25, 0.18), 0.35, metal=0.3)
GOLD = mat("gold", (0.6, 0.4, 0.08), 0.3, metal=0.8)
TRUNK = mat("trunk", (0.12, 0.07, 0.04), 1.0)
LEAF = mat("leaf", (0.03, 0.14, 0.03), 1.0)
LEAF2 = mat("leaf2", (0.05, 0.20, 0.04), 1.0)
WATER = mat("water", (0.03, 0.15, 0.22), 0.1, metal=0.2)
MOUNTAIN = mat("semeru", (0.28, 0.36, 0.45), 1.0)
MOUNTAIN2 = mat("semeru2", (0.10, 0.16, 0.14), 1.0)
RED = mat("red", (0.5, 0.03, 0.03), 0.6)
MARK = mat("marking", (0.8, 0.8, 0.75), 0.8)
LAMP = mat("lamp", (0.9, 0.8, 0.5), 0.4, emit=(1.0, 0.8, 0.45), emit_str=2.0)

def box(name, loc, scale, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    ob = bpy.context.active_object; ob.name = name
    ob.scale = scale; ob.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material: ob.data.materials.append(material)
    return ob

def cyl(name, loc, r, depth, material, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc)
    ob = bpy.context.active_object; ob.name = name; ob.rotation_euler = rot
    if material: ob.data.materials.append(material)
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def cone(name, loc, r1, r2, depth, material, rot=(0, 0, 0), verts=32):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc)
    ob = bpy.context.active_object; ob.name = name; ob.rotation_euler = rot
    if material: ob.data.materials.append(material)
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def sphere(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=loc)
    ob = bpy.context.active_object; ob.name = name; ob.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material: ob.data.materials.append(material)
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def text_obj(body, loc, size, material, rot=(D(90), 0, 0)):
    cu = bpy.data.curves.new(body, "FONT")
    cu.body = body; cu.size = size; cu.extrude = size * 0.12
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    ob = bpy.data.objects.new(body, cu)
    scene.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = rot
    if material: cu.materials.append(material)
    return ob

def tree(x, y, s=1.0, big=False):
    cyl("trunk", (x, y, 1.6 * s), 0.22 * s, 3.2 * s, TRUNK)
    n = 7 if big else 4
    for i in range(n):
        a = i / n * 2 * math.pi
        r = (2.6 if big else 1.5) * s
        sphere("canopy", (x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55,
                          (4.6 if big else 4.0) * s + random.uniform(-0.3, 0.5) * s),
               (r, r, r * 0.62), LEAF if i % 2 else LEAF2)
    sphere("canopy_top", (x, y, (5.6 if big else 4.8) * s),
           ((3.0 if big else 1.8) * s,) * 2 + ((1.9 if big else 1.2) * s,), LEAF2)

def lamp(x, y):
    cyl("lamp_pole", (x, y, 3), 0.07, 6, CONCRETE)
    sphere("lamp_head", (x, y, 6.1), (0.28, 0.28, 0.28), LAMP)

# ---------- ground, roads ----------
box("ground", (0, 0, -0.25), (420, 420, 0.25), mat("earth", (0.10, 0.14, 0.06), 1))
# ring roads around alun-alun (square 76x76)
for (x, y, sx, sy) in [(0, 44, 62, 6), (0, -44, 62, 6), (44, 0, 6, 44), (-44, 0, 6, 44)]:
    box("road", (x, y, 0.02), (sx, sy, 0.04), ASPHALT)
# main avenues extending out
box("jl_pb_sudirman", (0, -95, 0.02), (7, 48, 0.04), ASPHALT)
box("jl_utara", (0, 95, 0.02), (7, 48, 0.04), ASPHALT)
box("jl_timur", (95, 0, 0.02), (48, 7, 0.04), ASPHALT)
box("jl_barat", (-95, 0, 0.02), (48, 7, 0.04), ASPHALT)
# road markings
for i in range(-14, 15):
    if abs(i) > 2:
        box("mark", (0, i * 6.5, 0.08), (0.18, 1.6, 0.02), MARK)
        box("mark", (i * 6.5, 0, 0.08), (1.6, 0.18, 0.02), MARK)
for i in range(-9, 10):
    box("mark", (i * 6.5, 44, 0.08), (1.6, 0.18, 0.02), MARK)
    box("mark", (i * 6.5, -44, 0.08), (1.6, 0.18, 0.02), MARK)

# ---------- alun-alun ----------
box("alun_lawn", (0, 0, 0.06), (38, 38, 0.06), GRASS)
box("alun_path_x", (0, 0, 0.10), (38, 2.2, 0.04), CONCRETE)
box("alun_path_y", (0, 0, 0.10), (2.2, 38, 0.04), CONCRETE)
cyl("alun_circle", (0, 0, 0.12), 9, 0.08, CONCRETE, verts=48)
cyl("fountain_basin", (0, 0, 0.5), 5.5, 0.8, WHITE, verts=48)
cyl("fountain_water", (0, 0, 0.85), 5.0, 0.15, WATER, verts=48)
cyl("monument", (0, 0, 7), 0.9, 13, WHITE, verts=4)
cone("monument_top", (0, 0, 14.6), 1.3, 0.1, 2.4, GOLD, verts=4)
tree(-22, 20, 1.7, big=True)   # pohon beringin ikonik
tree(24, 22, 1.1); tree(-26, -24, 1.0); tree(26, -20, 1.15)
for x in range(-33, 34, 11):
    tree(x, 34, 0.85); tree(x, -34, 0.85)
    if abs(x) > 6:
        tree(34, x, 0.85); tree(-34, x, 0.85)
for x in range(-36, 37, 12):
    lamp(x, 39.5); lamp(x, -39.5); lamp(39.5, x); lamp(-39.5, x)
# landmark letters facing south road
text_obj("ALUN ALUN", (0, -36.5, 2.2), 3.2, WHITE)
text_obj("LUMAJANG", (0, -36.5, -0.6 + 1.6), 4.2, WHITE)

# ---------- Masjid Agung KH Anas Mahfudz (west) ----------
mx, my = -68, 18
box("masjid_base", (mx, my, 4), (15, 13, 4), WHITE)
box("masjid_roof_slab", (mx, my, 8.4), (16, 14, 0.5), GREEN_DOME)
sphere("masjid_dome", (mx, my, 9.5), (9.5, 9.5, 7.5), GREEN_DOME)
cone("dome_finial", (mx, my, 17.8), 0.5, 0.05, 2.2, GOLD)
for dx in (-17, 17):
    cyl("minaret", (mx + dx, my, 11), 1.5, 22, WHITE)
    cyl("minaret_balcony", (mx + dx, my, 17), 2.2, 0.8, GREEN_DOME)
    cone("minaret_cap", (mx + dx, my, 24.5), 2.0, 0.1, 5, GREEN_DOME)
for i in range(-2, 3):
    box("masjid_window", (mx + 15.1, my + i * 4.5, 4), (0.15, 1.2, 2.6), GLASS)
    box("masjid_arch", (mx + i * 5.5, my - 13.1, 3.4), (1.6, 0.15, 3.0), GLASS)
text_obj("MASJID AGUNG", (mx, my - 14.5, 1.4), 1.8, GREEN_DOME)

# ---------- Pendopo Arya Wiraraja (south-east) ----------
px, py = 30, -66
box("pendopo_floor", (px, py, 0.5), (16, 11, 0.5), CONCRETE)
for dx in range(-14, 15, 7):
    for dy in (-9, 9):
        cyl("pendopo_pillar", (px + dx, py + dy, 4.5), 0.45, 8, TRUNK)
cone("pendopo_roof_low", (px, py, 10.5), 19, 9, 4.5, ROOF_D, verts=4)
bpy.context.active_object.rotation_euler = (0, 0, D(45))
bpy.context.active_object.scale = (1, 0.72, 1)
cone("pendopo_roof_top", (px, py, 14.5), 10, 1.5, 4.5, ROOF_D, verts=4)
bpy.context.active_object.rotation_euler = (0, 0, D(45))
bpy.context.active_object.scale = (1, 0.72, 1)
text_obj("PENDOPO ARYA WIRARAJA", (px, py - 13.5, 1.3), 1.7, WHITE)

# ---------- Kantor Bupati (south-west) ----------
kx, ky = -34, -66
box("kantor", (kx, ky, 6), (18, 10, 6), WHITE)
box("kantor_roof", (kx, ky, 12.6), (19, 11, 0.7), ROOF)
for i in range(-3, 4):
    for j in range(2):
        box("kantor_window", (kx + i * 4.6, ky + 10.1, 4 + j * 5), (1.5, 0.15, 1.8), GLASS)
text_obj("KANTOR BUPATI LUMAJANG", (kx, ky + 12.5, 1.3), 1.7, WHITE,
         rot=(D(90), 0, D(180)))
# flag pole + merah putih
cyl("flagpole", (kx, ky + 16, 7), 0.12, 14, CONCRETE)
box("flag_red", (kx + 1.6, ky + 16, 13.2), (1.6, 0.06, 0.55), RED)
box("flag_white", (kx + 1.6, ky + 16, 12.1), (1.6, 0.06, 0.55), WHITE)

# ---------- ruko / shops around ----------
shop_colors = [(0.55, 0.35, 0.15), (0.15, 0.3, 0.45), (0.5, 0.15, 0.12),
               (0.2, 0.4, 0.25), (0.6, 0.5, 0.2), (0.35, 0.2, 0.45)]
signs = ["TOKO", "WARUNG", "KOPI", "BENGKEL", "APOTEK", "MART", "SATE", "BAKSO"]
def ruko(x, y, rotz, i):
    c = mat(f"shop{i}_{x}_{y}", shop_colors[i % len(shop_colors)], 0.8)
    h = random.uniform(7, 11)
    b = box("ruko", (x, y, h / 2), (5.5, 5, h / 2), c)
    b.rotation_euler = (0, 0, rotz)
    r = box("ruko_roof", (x, y, h + 0.4), (5.9, 5.4, 0.4), ROOF_D)
    r.rotation_euler = (0, 0, rotz)
    fx, fy = math.sin(rotz), -math.cos(rotz)
    s = box("ruko_sign", (x + fx * 5.2, y + fy * 5.2, h - 1.2), (4.6, 0.25, 0.9), WHITE)
    s.rotation_euler = (0, 0, rotz)
    g = box("ruko_glass", (x + fx * 5.1, y + fy * 5.1, 2.2), (4.4, 0.2, 2.2), GLASS)
    g.rotation_euler = (0, 0, rotz)

i = 0
for x in range(-55, 56, 12):
    if abs(x) > 14:
        ruko(x, 58, D(180), i); i += 1
    if abs(x) > 20:
        ruko(x, -58, 0, i); i += 1
for y in range(-33, 34, 12):
    ruko(58, y, D(-90), i); i += 1
    if y < -5 or y > 33:
        ruko(-58, y, D(90), i); i += 1
# Plaza Lumajang block (east)
box("plaza", (78, 34, 9), (14, 12, 9), mat("plaza_c", (0.45, 0.42, 0.4), 0.6))
box("plaza_glass", (63.8, 34, 9), (0.3, 10, 7), GLASS)
text_obj("PLAZA LUMAJANG", (63.5, 34, 16), 2.4, RED, rot=(D(90), 0, D(-90)))

# ---------- Kali Asem + Jembatan Pelangi (north-west) ----------
box("kali_asem", (-78, 78, 0.0), (55, 9, 0.15), WATER, rot=(0, 0, D(35)))
box("river_bank", (-78, 66, 0.1), (55, 2.5, 0.3), CONCRETE, rot=(0, 0, D(35)))
box("bridge_deck", (-62, 62, 1.2), (16, 6, 0.6), ASPHALT, rot=(0, 0, D(-55)))
rainbow = [(0.6, 0.02, 0.02), (0.6, 0.25, 0.02), (0.6, 0.55, 0.02),
           (0.03, 0.45, 0.1), (0.02, 0.2, 0.6), (0.3, 0.05, 0.5)]
for k in range(9):
    t = -14 + k * 3.5
    cx = -62 + math.cos(D(-55)) * t
    cy = 62 + math.sin(D(-55)) * t
    for j, col in enumerate(rainbow):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=6.5 - j * 0.55, minor_radius=0.16,
            major_segments=32, minor_segments=8, location=(cx, cy, 1.6))
        ob = bpy.context.active_object
        ob.name = "pelangi_arch"
        ob.rotation_euler = (0, D(90), D(-55))
        ob.data.materials.append(mat(f"rainbow{j}", col, 0.4, emit=col, emit_str=1.6))
text_obj("JEMBATAN PELANGI", (-48, 50, 1.2), 1.8, WHITE, rot=(D(90), 0, D(35)))

# ---------- Gunung Semeru backdrop (west) ----------
cone("semeru", (-540, 360, 55), 190, 8, 118, MOUNTAIN, verts=48)
cone("semeru_slope", (-430, 270, 30), 130, 10, 64, MOUNTAIN2, verts=48)
cone("hill_east", (280, 190, 26), 130, 10, 55, MOUNTAIN2, verts=48)
for k in range(6):
    sphere("semeru_smoke", (-540 + k * 9, 360 - k * 3, 120 + k * 5),
           (9 + k * 3.5, 8 + k * 3, 5 + k * 1.6),
           mat(f"smoke{k}", (0.55, 0.55, 0.58), 1.0))

# ---------- simple vehicles ----------
def car(x, y, rotz, color):
    c = mat(f"car{x}{y}", color, 0.35, metal=0.4)
    b = box("car_body", (x, y, 0.75), (2.1, 0.95, 0.55), c); b.rotation_euler = (0, 0, rotz)
    t = box("car_top", (x, y, 1.45), (1.15, 0.85, 0.45), GLASS); t.rotation_euler = (0, 0, rotz)
    for dx, dy in [(-1.4, -0.95), (1.4, -0.95), (-1.4, 0.95), (1.4, 0.95)]:
        wx = x + dx * math.cos(rotz) - dy * math.sin(rotz)
        wy = y + dx * math.sin(rotz) + dy * math.cos(rotz)
        cyl("wheel", (wx, wy, 0.42), 0.42, 0.3, ASPHALT, rot=(D(90), 0, rotz))

car(-20, -44, 0, (0.6, 0.6, 0.62)); car(26, 44, D(180), (0.05, 0.05, 0.06))
car(44, -18, D(90), (0.5, 0.05, 0.05)); car(-3.5, -78, D(90), (0.1, 0.2, 0.5))
car(3.5, 82, D(-90), (0.7, 0.7, 0.68))


# ---------- EXPANSION: wider city, terrain, atmosphere ----------
# procedural terrain ring (displaced grid, flat in the city center)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=96, y_subdivisions=96, size=900, location=(0, 0, -0.4))
terr = bpy.context.active_object; terr.name = "terrain"
for v in terr.data.vertices:
    x, y = v.co.x, v.co.y
    d = math.hypot(x, y)
    if d > 150:
        h = (math.sin(x * 0.018) * math.cos(y * 0.015) * 6
             + math.sin(x * 0.05 + y * 0.03) * 2.2
             + math.cos(y * 0.07) * 1.4)
        v.co.z += h * min(1.0, (d - 150) / 130)
terr.data.materials.append(mat("terrain_c", (0.07, 0.15, 0.045), 1.0))
for pol in terr.data.polygons: pol.use_smooth = True

# sawah (rice fields) patches
sawah_cols = [(0.10, 0.30, 0.05), (0.22, 0.38, 0.06), (0.38, 0.42, 0.10), (0.06, 0.24, 0.08)]
for i in range(26):
    sx = random.choice([-1, 1]) * random.uniform(120, 230)
    sy = random.uniform(-190, 190)
    if abs(sy) < 16: continue
    box("sawah", (sx, sy, 0.05), (random.uniform(16, 30), random.uniform(10, 20), 0.06),
        mat(f"sawah{i}", sawah_cols[i % 4], 0.55))

# wider city: housing / ruko blocks (LOD: simple forms far from center)
house_cols = [(0.62, 0.55, 0.45), (0.55, 0.42, 0.32), (0.48, 0.52, 0.58),
              (0.60, 0.48, 0.38), (0.42, 0.50, 0.42), (0.58, 0.40, 0.34)]
hi = 0
for gx in range(-150, 151, 15):
    for gy in range(-150, 151, 15):
        if max(abs(gx), abs(gy)) < 68: continue
        if abs(gx) < 12 or abs(gy) < 12: continue          # avenues
        if gx < -40 and gy > 40 and abs((gy - 78) - (gx + 78) * 0.7) < 14: continue  # river
        if random.random() < 0.30: continue
        x = gx + random.uniform(-3, 3); y = gy + random.uniform(-3, 3)
        h = random.uniform(5, 13) * (1.25 if max(abs(gx), abs(gy)) < 95 else 0.8)
        c = mat(f"house{hi}", house_cols[hi % len(house_cols)], 0.85)
        box("house", (x, y, h / 2), (random.uniform(4.5, 6.5), random.uniform(4.5, 6), h / 2), c)
        cone("house_roof", (x, y, h + 1.1), 7.2, 0.6, 2.4,
             ROOF if hi % 3 else ROOF_D, verts=4)
        bpy.context.active_object.rotation_euler = (0, 0, D(45))
        if random.random() < 0.55:
            tree(x + random.uniform(-8, 8), y + random.uniform(-8, 8), random.uniform(0.7, 1.15))
        hi += 1
print("HOUSES", hi)

# Stadion Semeru (north-east)
stx, sty = 118, 92
cyl("stadion_field", (stx, sty, 0.3), 26, 0.5, GRASS2, verts=48)
bpy.context.active_object.scale = (1.35, 1, 1)
bpy.ops.mesh.primitive_torus_add(major_radius=30, minor_radius=5.5, major_segments=48,
                                 minor_segments=10, location=(stx, sty, 4.5))
st = bpy.context.active_object; st.name = "stadion_stands"; st.scale = (1.35, 1, 0.75)
st.data.materials.append(mat("stadion_c", (0.55, 0.56, 0.58), 0.8))
text_obj("STADION SEMERU", (stx, sty - 38, 1.6), 2.6, WHITE)
for dx in (-38, 38):
    cyl("floodlight", (stx + dx, sty + 24, 11), 0.35, 22, CONCRETE)
    box("floodlight_head", (stx + dx, sty + 24, 22.5), (3.2, 0.5, 1.8), LAMP)

# Pasar (market hall, south-east)
mkx, mky = 96, -84
box("pasar", (mkx, mky, 5), (22, 14, 5), CREAM)
cone("pasar_roof", (mkx, mky, 13), 26, 4, 6, ROOF, verts=4)
bpy.context.active_object.rotation_euler = (0, 0, D(45))
bpy.context.active_object.scale = (1, 0.68, 1)
text_obj("PASAR LUMAJANG", (mkx, mky - 16, 1.6), 2.4, RED)

# Taman Hutan Kota (city forest, north)
for i in range(46):
    tree(random.uniform(-30, 55), random.uniform(105, 150), random.uniform(0.9, 1.5))

# volumetric clouds
def cloud_mat():
    m = bpy.data.materials.new("cloud_vol")
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = 0.055
    vol.inputs["Color"].default_value = (0.95, 0.96, 1.0, 1)
    try: vol.inputs["Anisotropy"].default_value = 0.35
    except Exception: pass
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    # disconnect surface
    for l in list(out.inputs["Surface"].links):
        nt.links.remove(l)
    return m
CLOUD = cloud_mat()
for i in range(14):
    cx, cy, cz = random.uniform(-330, 330), random.uniform(60, 380), random.uniform(95, 150)
    for j in range(5):
        sphere("cloud", (cx + random.uniform(-26, 26), cy + random.uniform(-10, 10),
                         cz + random.uniform(-4, 5)),
               (random.uniform(16, 30), random.uniform(10, 16), random.uniform(5, 8)), CLOUD)

# atmosphere: light haze volume over the city (volumetric lighting / scattering)
bpy.ops.mesh.primitive_cube_add(location=(0, 40, 45))
haze = bpy.context.active_object; haze.name = "atmosphere"
haze.scale = (340, 340, 48)
hm = bpy.data.materials.new("haze_vol")
hnt = hm.node_tree
hout = next(n for n in hnt.nodes if n.type == "OUTPUT_MATERIAL")
hvol = hnt.nodes.new("ShaderNodeVolumePrincipled")
hvol.inputs["Density"].default_value = 0.0016
hvol.inputs["Color"].default_value = (0.82, 0.88, 1.0, 1)
try: hvol.inputs["Anisotropy"].default_value = 0.5
except Exception: pass
hnt.links.new(hvol.outputs[0], hout.inputs["Volume"])
for l in list(hout.inputs["Surface"].links):
    hnt.links.remove(l)
haze.data.materials.append(hm)

# dust / pollen particles drifting over the square
bpy.ops.mesh.primitive_plane_add(size=150, location=(0, 0, 6))
emitter = bpy.context.active_object; emitter.name = "dust_emitter"
emitter.hide_render = True
ps = emitter.modifiers.new("dust", "PARTICLE_SYSTEM").particle_system
ps.settings.count = 900
ps.settings.lifetime = 240
ps.settings.frame_start = 1
ps.settings.frame_end = 240
ps.settings.normal_factor = 0.25
ps.settings.factor_random = 0.6
ps.settings.particle_size = 0.045
ps.settings.render_type = "HALO"
scene.frame_set(120)

# ---------- sky, sun, camera ----------
world = bpy.data.worlds.new("world"); scene.world = world; world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.35, 0.55, 0.85, 1)
bg.inputs[1].default_value = 1.15

sun_data = bpy.data.lights.new("sun", "SUN")
sun_data.energy = 5.0
sun_data.color = (1.0, 0.88, 0.72)
sun_data.angle = D(2)
sun = bpy.data.objects.new("sun", sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = (D(52), D(18), D(-135))

cam = bpy.data.cameras.new("cam"); cam.lens = 42; cam.clip_end = 1200
cam_ob = bpy.data.objects.new("cam", cam); scene.collection.objects.link(cam_ob)
cam_ob.location = (168, -196, 128)
cam_ob.rotation_euler = (Vector((-14, 10, 2)) - cam_ob.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam_ob

scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.cycles.max_bounces = 8
scene.cycles.diffuse_bounces = 5
scene.cycles.glossy_bounces = 5
scene.cycles.volume_bounces = 2
try:
    scene.cycles.use_fast_gi_approximation = True
    scene.cycles.ao_bounces_render = 2
except Exception:
    pass
scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.5
cam.dof.use_dof = True
cam.dof.aperture_fstop = 9.0
cam.dof.focus_distance = 265
scene.cycles.use_denoising = True
scene.render.resolution_x = 1280
scene.render.resolution_y = 960
try:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
except Exception:
    pass

print("OBJECTS", len(bpy.data.objects))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "kota_lumajang.blend"))
scene.render.filepath = os.path.join(OUT, "kota_lumajang.png")
bpy.ops.render.render(write_still=True)
print("DONE")
