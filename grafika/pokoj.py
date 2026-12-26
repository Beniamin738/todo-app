# Zaplecze lombardu, w którym odnawia się rzeczy: blat, skórzana podkładka i ściana z oknem.
#   ART_OUT=/tmp/art python grafika/pokoj.py blat|mata|sciana [próbki]
# Jednostki takie jak w grze: rzecz na środku ma promień około 2,4. Blat ma 18 × 30, mata 11 × 13, ściana 24 × 16.
import bpy, sys, os, math, random
import numpy as np
from mathutils import Vector
what = sys.argv[1]; SPP = int(sys.argv[2]) if len(sys.argv) > 2 else 96; OUT = os.environ.get('ART_OUT', '/tmp/art'); os.makedirs(OUT, exist_ok=True); random.seed(7); np.random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.image_settings.file_format = 'PNG'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.02, .026, .04, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6

def mat(name, col, rough=.6, metal=0, emit=0, bump=None, wood=None, spec=.5, brick=False, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); l.new(tc.outputs['Object'], mp.inputs[0])
    def ramp(src, stops):
        r = n.new('ShaderNodeValToRGB'); l.new(src, r.inputs[0]); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = (*c, 1) if len(c) == 3 else c
        return r.outputs[0]
    def noise(scale, detail=6, vec=None, dist=0):
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail; t.inputs['Distortion'].default_value = dist; l.new(vec or mp.outputs[0], t.inputs['Vector']); return t.outputs[0]
    def bumpit(src, s, d=.05, prev=None):
        k = n.new('ShaderNodeBump'); k.inputs['Strength'].default_value = s; k.inputs['Distance'].default_value = d; l.new(src, k.inputs['Height'])
        if prev: l.new(prev, k.inputs['Normal'])
        return k.outputs[0]
    if wood:
        mp.inputs['Scale'].default_value = wood; mp.inputs['Location'].default_value = (random.random() * 20, random.random() * 20, random.random() * 20); g = noise(1.6, 12, dist=1.4); f = noise(9, 8, dist=.4); c = ramp(g, [(.32, [x * .35 for x in col]), (.5, col), (.66, [min(1, x * 1.75) for x in col])]); d = ramp(f, [(.35, (.35, .33, .3)), (.6, (1, 1, 1))])
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .7; l.new(c, mx.inputs[6]); l.new(d, mx.inputs[7]); l.new(mx.outputs[2], b.inputs['Base Color']); l.new(ramp(f, [(.3, (.75,) * 3), (.7, (rough,) * 3)]), b.inputs['Roughness']); l.new(bumpit(f, .35, .04), b.inputs['Normal'])
    if brick:
        t = n.new('ShaderNodeTexBrick'); l.new(mp.outputs[0], t.inputs['Vector']); mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0); t.inputs['Scale'].default_value = 1; t.inputs['Brick Width'].default_value = 1.9; t.inputs['Row Height'].default_value = .62; t.inputs['Mortar Size'].default_value = .045; t.inputs['Mortar Smooth'].default_value = .4; t.inputs['Color1'].default_value = (*col, 1); t.inputs['Color2'].default_value = (*[x * .55 for x in col], 1); t.inputs['Mortar'].default_value = (.05, .045, .04, 1)
        d = noise(2.2, 8); mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .8; l.new(t.outputs[0], mx.inputs[6]); l.new(ramp(d, [(.3, (.3, .3, .3)), (.65, (1.2, 1.15, 1.1))]), mx.inputs[7]); l.new(mx.outputs[2], b.inputs['Base Color']); inv = n.new('ShaderNodeInvert'); l.new(t.outputs['Fac'], inv.inputs[1]); l.new(bumpit(d, .5, .1, bumpit(inv.outputs[0], .9, .12)), b.inputs['Normal'])
    if bump == 'skora':
        v = n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 13; l.new(mp.outputs[0], v.inputs['Vector']); big = noise(.7, 7); fine = noise(5, 9); l.new(ramp(big, [(.3, [x * .7 for x in col]), (.55, col), (.75, [min(1, x * 1.35 + .004) for x in col])]), b.inputs['Base Color']); l.new(ramp(fine, [(.35, (.5,) * 3), (.65, (.7,) * 3)]), b.inputs['Roughness']); l.new(bumpit(fine, .25, .05, bumpit(v.outputs[0], .35, .03)), b.inputs['Normal'])
    if bump == 'stary': f = noise(3, 9); l.new(ramp(f, [(.35, [x * .4 for x in col]), (.6, col)]), b.inputs['Base Color']); l.new(bumpit(f, .3, .05), b.inputs['Normal'])
    return m
def obj(o, m, bev=0, seg=3):
    o.data.materials.append(m)
    if bev: k = o.modifiers.new('b', 'BEVEL'); k.width = bev; k.segments = seg; k.limit_method = 'ANGLE'
    for p in o.data.polygons: p.use_smooth = True
    if bev: o.modifiers.new('w', 'WEIGHTED_NORMAL')
    return o
def box(m, s, p, r=(0, 0, 0), bev=.03): bpy.ops.mesh.primitive_cube_add(size=1, location=p, rotation=r); o = bpy.context.object; o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False); return obj(o, m, bev)
def cyl(m, r, h, p, rot=(0, 0, 0), bev=.02, r2=None): bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=r, radius2=r if r2 is None else r2, depth=h, location=p, rotation=rot); return obj(bpy.context.object, m, bev)
def tor(m, R, r, p, rot=(0, 0, 0)): bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=80, minor_segments=20, location=p, rotation=rot); return obj(bpy.context.object, m)
def wire(m, pts, r):
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 5; s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 4
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.data.materials.append(m); return o
def area(p, at, size, col, e): L = bpy.data.lights.new('l', 'AREA'); L.size = size; L.color = col; L.energy = e; o = bpy.data.objects.new('l', L); o.location = p; o.rotation_euler = (Vector(at) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); o.visible_glossy = size < 6; return o
def cam_ortho(p, rot, scale): c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = scale; o = bpy.data.objects.new('c', c); o.location = p; o.rotation_euler = rot; sc.collection.objects.link(o); sc.camera = o
WARM, COLD = (1, .69, .38), (.42, .6, 1)
steel, brass, black = mat('stal', (.5, .51, .53), .32, 1), mat('mosiadz', (.62, .4, .14), .3, 1), mat('czern', (.012, .012, .014), .45)
OAK = (.27, .135, .062)

# Blat: x w prawo, y w głąb (gra: -z). Środek podkładki w (0, 0)
def blat():
    y0, y1 = -11, 19; n = 7; W = 18 / n
    for i, k in enumerate([1, .8, 1.15, .9, 1.1, .82, 1.05]): box(mat(f'deska{i}', [c * k for c in OAK], .5, wood=(1.5, .16, 1)), (W - .035, y1 - y0 + .4, .5), (-9 + W * (i + .5), (y0 + y1) / 2, -.25 + random.uniform(-.012, .012)), bev=.045)
    if what == 'mata' or what == 'blat':
        ox = mat('skora', (.055, .02, .016), .5, bump='skora'); box(ox, (10.6, 12.6, .12), (0, 0, .06), bev=.05); st = mat('nic', (.42, .3, .16), .8)
        for s in (-1, 1):
            for k in range(58): box(st, (.035, .13, .02), (s * 5.05, -5.95 + k * .209, .125), bev=.008)
            for k in range(49): box(st, (.13, .035, .02), (-5.0 + k * .209, s * 6.05, .125), bev=.008)
        for sx in (-1, 1):
            for sy in (-1, 1): box(brass, (1, 1, .14), (sx * 4.9, sy * 5.9, .075), bev=.03); cyl(brass, .09, .08, (sx * 4.65, sy * 5.65, .16)); cyl(brass, .09, .08, (sx * 5.1, sy * 5.65, .16)); cyl(brass, .09, .08, (sx * 4.65, sy * 6.1, .16))
    # drobiazgi dookoła podkładki
    def driver(x, y, a, c): m = mat('rekojesc', c, .3, coat=.5); d = Vector((math.cos(a), math.sin(a), 0)); cyl(m, .24, 1.7, Vector((x, y, .24)) + d * 0, (0, math.pi / 2, a), .08); cyl(steel, .075, 2.2, Vector((x, y, .2)) + d * 1.9, (0, math.pi / 2, a)); cyl(brass, .16, .2, Vector((x, y, .22)) + d * .92, (0, math.pi / 2, a))
    driver(-7.2, -2.5, 1.45, (.35, .05, .02)); driver(-6.4, 1.6, 1.7, (.5, .27, .03)); driver(7.3, -4.4, 1.62, (.02, .06, .045))
    tor(brass, .85, .1, (6.9, 1.9, .1)); g = mat('szklo', (.35, .42, .45), .05, coat=1); cyl(g, .8, .08, (6.9, 1.9, .1)); cyl(mat('raczka', (.02, .016, .014), .3, coat=.6), .15, 1.9, (7.3, .1, .15), (math.pi / 2, 0, .23), .05)
    for _ in range(26): x, y = random.choice([-1, 1]) * random.uniform(5.7, 8.7), random.uniform(-9, 16); r = random.uniform(.1, .2); (tor if random.random() < .5 else lambda m, a, b, p: cyl(m, a * .8, .08, p))(random.choice([steel, brass]), r, r * .3, (x, y, .05))
    box(mat('olowek', (.45, .22, .03), .4, coat=.4), (.16, 3.4, .16), (6.4, 5.4, .1), (0, 0, .5)); box(steel, (.55, 5, .04), (-7.4, 7.5, .03), (0, 0, -.2), .01)
    box(mat('notes', (.05, .045, .05), .6), (3, 4, .5), (-7, 13, .25), (0, 0, .15)); box(mat('kartki', (.6, .55, .45), .9), (2.9, 3.9, .4), (-7, 13, .28), (0, 0, .15))
    area((-5, 1, 13), (.2, 0, 0), 3, WARM, 2600); area((2, 22, 9), (0, 8, 0), 9, COLD, 1500); area((9, -14, 14), (0, 0, 0), 10, (1, .84, .7), 900)

def miasto():
    W, Hh = 1400, 1000; y, x = np.mgrid[0:Hh, 0:W]; im = np.zeros((Hh, W, 3)); g = (y / Hh)[..., None]; im += np.array([.012, .02, .045]) * (1 - g) + np.array([.055, .05, .075]) * g
    cols = [(1, .55, .2), (1, .72, .4), (.25, .6, 1), (.1, .8, .75), (1, .2, .22), (.95, .2, .5), (1, .85, .6)]
    for i in range(130): cx, cy, r = random.uniform(0, W), Hh * (.35 + .62 * random.random() ** .8), random.uniform(14, 58); c = np.array(random.choice(cols)) * random.uniform(.12, .9); d = np.hypot(x - cx, y - cy) / r; k = np.clip((1 - d) * 9, 0, 1) * (.72 + .4 * np.clip(d, 0, 1) ** 4); im += k[..., None] * c * .55
    src = im.copy()
    for i in range(1500): # krople: mały, odwrócony obraz miasta
        cx, cy = random.uniform(10, W - 10), random.uniform(10, Hh - 10); r = random.uniform(1.5, 4) if random.random() < .8 else random.uniform(5, 11); a, b, c0, d0 = int(max(0, cy - r * 1.3)), int(min(Hh, cy + r * 1.3)), int(max(0, cx - r)), int(min(W, cx + r)); yy, xx = np.mgrid[a:b, c0:d0]; u, v = (xx - cx) / r, (yy - cy) / (r * 1.25); q = u * u + v * v < 1; sx, sy = np.clip(cx - u * 160, 0, W - 1).astype(int), np.clip(cy - v * 190, 0, Hh - 1).astype(int); drop = src[sy, sx] * 1.25 + .02 + .18 * np.clip(-v - u * .6 - .55, 0, 1)[..., None]; im[a:b, c0:d0][q] = drop[q]
    m = bpy.data.images.new('miasto', W, Hh, float_buffer=True); a = np.ones((Hh, W, 4), np.float32); a[..., :3] = im[::-1]; m.pixels.foreach_set(a.ravel()); return m

# Ściana: x w prawo, z w górę, stoi na tylnej krawędzi blatu (z = 0)
def sciana():
    box(mat('cegla', (.3, .11, .07), .85, brick=True), (40, .5, 26), (0, .9, 8), bev=0); fr = mat('rama', (.035, .042, .04), .45, bump='stary'); WX, WZ, X0, Z0 = 11, 9.6, -1.2, 2.6
    city = bpy.data.materials.new('miasto'); city.use_nodes = True; n = city.node_tree.nodes; l = city.node_tree.links; n.clear(); t = n.new('ShaderNodeTexImage'); t.image = miasto(); e = n.new('ShaderNodeEmission'); e.inputs[1].default_value = 1.7; o = n.new('ShaderNodeOutputMaterial'); l.new(t.outputs[0], e.inputs[0]); l.new(e.outputs[0], o.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(X0, .6, Z0 + WZ / 2), rotation=(math.pi / 2, 0, 0)); p = bpy.context.object; p.scale = (WX, WZ, 1); p.data.materials.append(city)
    for i in range(5): box(fr, (.34 if i in (0, 4) else .16, .5, WZ + .3), (X0 - WX / 2 + WX * i / 4, .42, Z0 + WZ / 2))
    for i in range(5): box(fr, (WX + .3, .5, .34 if i in (0, 4) else .16), (X0, .42, Z0 + WZ * i / 4))
    ok = mat('parapet', [c * .8 for c in OAK], .5, wood=(.2, 1.4, 1.4)); box(ok, (WX + 1.4, 1.5, .28), (X0, 0, Z0 - .25), bev=.06)
    # szafka z szufladkami
    dk = mat('szafka', [c * .9 for c in OAK], .5, wood=(.25, 1.5, 1.5)); fc = mat('front', [c * 1.25 for c in OAK], .45, wood=(.3, 1.6, 1.6)); box(dk, (6.4, 2, 2.05), (-3.6, -.9, 1.02), bev=.05)
    for i in range(4):
        for j in range(2): box(fc, (1.42, .12, .86), (-5.95 + i * 1.57, -1.93, .54 + j * .97), bev=.04); tor(brass, .13, .035, (-5.95 + i * 1.57, -2.05, .5 + j * .97), (math.pi / 2, 0, 0)); box(brass, (.5, .03, .22), (-5.95 + i * 1.57, -2, .78 + j * .97), bev=.01)
    def jar(x, y, z, r, h, c, k=.6): cyl(mat('sloik', c, .06, coat=1), r, h, (x, y, z + h / 2), bev=.08); cyl(steel if k > .5 else brass, r * .92, .22, (x, y, z + h + .1), bev=.04)
    jar(-6, -.9, 2.05, .5, 1.1, (.16, .08, .02)); jar(-4.9, -.8, 2.05, .42, .85, (.03, .09, .07), .3); jar(-3.9, -1, 2.05, .36, 1.3, (.2, .13, .05))
    r = mat('radio', (.13, .035, .02), .35, coat=.6); box(r, (2, 1, 1.25), (-2, -.9, 2.68), bev=.16); box(mat('tkanina', (.25, .17, .08), .95), (.95, .05, .85), (-2.4, -1.42, 2.68), bev=.02); box(mat('skala', (1, .62, .25), .5, emit=2.2), (.6, .04, .3), (-1.5, -1.42, 2.95), bev=.02); cyl(brass, .14, .12, (-1.5, -1.45, 2.42), (math.pi / 2, 0, 0))
    # lampa kreślarska
    lm = mat('lampa', (.022, .07, .058), .35, coat=.4); cyl(lm, .95, .3, (6.4, -1.4, .15), bev=.08); wire(lm, [(6.4, -1.4, .3), (6.5, -1.3, 2.2), (7.7, -1.2, 4.4)], .11); wire(lm, [(7.7, -1.2, 4.4), (6.9, -1.4, 6), (5.3, -1.6, 7.3)], .11); tor(brass, .2, .08, (7.7, -1.2, 4.4), (math.pi / 2, 0, 0)); cyl(lm, 1.25, 1.5, (4.7, -1.7, 6.9), (0, .55, 0), .03, .4); cyl(mat('zar', WARM, .5, emit=26), .62, .1, (4.32, -1.72, 6.26), (0, .55, 0))
    # narzędzia na ścianie i półka
    box(ok, (4.6, 1.3, .22), (7.6, .1, 9), bev=.05); jar(6.3, 0, 9.1, .45, 1, (.05, .1, .12)); jar(7.4, .1, 9.1, .38, .75, (.2, .06, .03), .3); box(mat('ks1', (.12, .02, .02), .7), (.35, 1, 1.5), (8.5, 0, 9.85)); box(mat('ks2', (.02, .05, .08), .7), (.4, 1, 1.35), (8.95, 0, 9.78)); box(mat('ks3', (.14, .1, .03), .7), (.3, 1, 1.6), (9.35, 0, 9.9))
    for i, (h, c) in enumerate([(2.3, steel), (1.9, brass), (2.6, steel)]): x = 6.6 + i * 1; cyl(black, .06, .4, (x, .5, 7.7 - i * .1), (math.pi / 2, 0, 0)); box(c, (.22, .1, h), (x, .5, 7.6 - h / 2), bev=.04); tor(c, .27, .1, (x, .5, 7.5), (math.pi / 2, 0, 0)); tor(c, .32, .11, (x, .5, 7.5 - h), (math.pi / 2, 0, 0))
    # skrzynka i puszki po prawej
    box(mat('skrzynka', (.045, .055, .05), .5, metal=.4, bump='stary'), (3, 1.7, 1.2), (2.4, -.7, .6), bev=.08); box(brass, (.35, .1, .3), (2.4, -1.57, .85), bev=.03); wire(black, [(1.6, -.7, 1.2), (1.8, -.7, 1.7), (3, -.7, 1.7), (3.2, -.7, 1.2)], .09); cyl(mat('puszka', (.3, .12, .03), .4, metal=.3, bump='stary'), .55, 1.3, (9, -.9, .65), bev=.05)
    wire(black, [(8.5, .5, 14), (6, -.4, 11), (2, -.2, 12.3), (-6, -.2, 13)], .05)
    box(mat('stol', [c * .8 for c in OAK], .5, wood=(1.4, .2, 1)), (40, 14, .5), (0, -6.2, -.25), bev=0)
    area((4.3, -1.8, 6), (3.2, -3.2, 0), .9, WARM, 900); area((-8, -9, 12), (-3, 0, 3), 4, WARM, 2300); area((13, -9, 13), (7, 0, 6), 4, WARM, 1300); area((X0, -.2, Z0 + WZ / 2), (X0, -9, 0), 6, COLD, 600)

(sciana if what == 'sciana' else blat)()
if what == 'blat': cam_ortho((0, 4, 30), (0, 0, 0), 30); sc.render.resolution_x, sc.render.resolution_y = 1008, 1680
if what == 'mata': cam_ortho((0, 0, 30), (0, 0, 0), 13); sc.render.resolution_x, sc.render.resolution_y = 1232, 1456
if what == 'sciana':
    c = bpy.data.cameras.new('c'); c.lens = 85; c.sensor_width = 36; o = bpy.data.objects.new('c', c); d = 24 * 85 / 36; o.location = (0, -d - .5, 8); o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o); sc.camera = o; c.dof.use_dof = True; c.dof.focus_distance = d - 13; c.dof.aperture_fstop = .05; sc.render.resolution_x, sc.render.resolution_y = 1440, 960
sc.render.filepath = f'{OUT}/{what}.png'; bpy.ops.render.render(write_still=True)
