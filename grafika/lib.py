# Wspólne narzędzia do ilustracji: kształty w Blenderze, render i drzeworyt.
import bpy, math, os, numpy as np
from mathutils import Vector
from scipy import ndimage as nd
from PIL import Image
OUT = os.environ.get('ART_OUT', '/tmp/art'); os.makedirs(OUT, exist_ok=True)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1); return s
_m = {}
def mat(v=.5, rough=.7, metal=0, emit=0, glass=False):
    k = (v, rough, metal, emit, glass)
    if k in _m:
        try: _m[k].name; return _m[k]
        except ReferenceError: pass
    m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (v, v, v, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (1, 1, 1, 1); b.inputs['Emission Strength'].default_value = emit
    if glass: b.inputs['Transmission Weight'].default_value = 1; b.inputs['Roughness'].default_value = .02
    _m[k] = m; return m
def mesh(verts, faces, m, smooth=True, loc=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1)):
    d = bpy.data.meshes.new('o'); d.from_pydata([tuple(v) for v in verts], [], [tuple(int(i) for i in f) for f in faces]); d.update(); o = bpy.data.objects.new('o', d); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    o.location = loc; o.rotation_euler = rot; o.scale = sc if hasattr(sc, '__len__') else (sc,) * 3
    if smooth: d.polygons.foreach_set('use_smooth', [True] * len(d.polygons))
    return o
def box(x, y, z, sx, sy, sz, m, rot=(0, 0, 0), bev=.006):
    v = [(a * sx / 2, b * sy / 2, c * sz / 2) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]; f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(v, f, m, False, (x, y, z), rot)
    if bev: q = o.modifiers.new('b', 'BEVEL'); q.width = min(bev, min(sx, sy, sz) * .3); q.segments = 2
    return o
def lathe(p, m, loc=(0, 0, 0), rot=(0, 0, 0), n=40, sc=(1, 1, 1)):
    v, f = [], []
    for r, z in p:
        for i in range(n): a = i / n * 2 * math.pi; v.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(len(p) - 1):
        for i in range(n): k = (i + 1) % n; f.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
    o = mesh(v, f, m, True, loc, rot, sc); q = o.modifiers.new('e', 'EDGE_SPLIT'); q.split_angle = .7; return o
def cyl(r, h, m, loc, rot=(0, 0, 0), r2=None, n=32): r2 = r if r2 is None else r2; return lathe([(0, 0), (r, 0), (r2, h), (0, h)], m, loc, rot, n)
def ball(r, m, loc, sc=(1, 1, 1), n=32): return lathe([(max(1e-5, r * math.sin(i / 20 * math.pi)), -r * math.cos(i / 20 * math.pi)) for i in range(21)], m, loc, (0, 0, 0), n, sc)
def tube(pts, r, m, cyclic=False, smooth=True):
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; s = c.splines.new('NURBS' if smooth else 'POLY'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    if smooth: s.order_u = 3; s.use_endpoint_u = not cyclic
    s.use_cyclic_u = cyclic; o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); c.materials.append(m); return o
def text(t, size, m, loc, rot=(math.pi / 2, 0, 0), ext=.004, font=None):
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = size; c.extrude = ext; c.align_x = 'CENTER'; c.align_y = 'CENTER'
    if font: c.font = bpy.data.fonts.load(font)
    o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); c.materials.append(m); o.location = loc; o.rotation_euler = rot; return o
def light(kind, loc, power, to=None, size=.2, angle=60, blend=.4):
    d = bpy.data.lights.new('l', kind); d.energy = power; o = bpy.data.objects.new('l', d); bpy.context.collection.objects.link(o); o.location = loc
    if kind == 'AREA': d.size = size
    elif kind == 'SPOT': d.spot_size = math.radians(angle); d.spot_blend = blend; d.shadow_soft_size = size
    else: d.shadow_soft_size = size
    if to is not None: o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
def camera(loc, to, fov=45, shift=(0, 0)):
    d = bpy.data.cameras.new('cam'); d.sensor_fit = 'HORIZONTAL'; d.angle = math.radians(fov); d.shift_x, d.shift_y = shift; o = bpy.data.objects.new('cam', d); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.camera = o; return o

def render(w, h, spp=48, alpha=False):
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.render.film_transparent = alpha; s.view_settings.view_transform = 'Raw'
    vl = s.view_layers[0]; vl.use_pass_normal = vl.use_pass_z = vl.use_pass_object_index = True
    for i, o in enumerate(o for o in s.objects if o.type in ('MESH', 'CURVE', 'FONT')): o.pass_index = i + 1
    p = f'/tmp/_r{os.getpid()}.exr'; s.render.filepath = p; f = s.render.image_settings
    if hasattr(f, 'media_type'): f.media_type = 'MULTI_LAYER_IMAGE'
    f.file_format = 'OPEN_EXR_MULTILAYER'; f.color_depth = '32'; bpy.ops.render.render(write_still=True)
    import OpenImageIO as oiio
    inp = oiio.ImageInput.open(p); ch = {}
    while True:
        sp = inp.spec(); a = inp.read_image('float').reshape(sp.height, sp.width, -1)
        for i, n in enumerate(sp.channelnames): ch['.'.join(n.split('.')[-2:])] = a[..., i]
        if not inp.seek_subimage(inp.current_subimage() + 1, 0): break
    inp.close(); os.remove(p); g = lambda *k: next(ch[q] for q in k if q in ch); C = 'Combined'
    return dict(L=.3 * g(C + '.R') + .59 * g(C + '.G') + .11 * g(C + '.B'), A=g(C + '.A'), N=np.dstack([g('Normal.X'), g('Normal.Y'), g('Normal.Z')]), Z=g('Depth.Z', 'Depth.V'), I=g('Object Index.X', 'Object Index.V', 'IndexOB.X') if any(k in ch for k in ('Object Index.X', 'Object Index.V', 'IndexOB.X')) else np.zeros_like(g(C + '.R')), cam=np.array(s.camera.matrix_world.to_3x3()))

# Drzeworyt: kreski biegną w poprzek pochylenia powierzchni, a ich grubość zależy od światła.
def woodcut(r, pitch=5.2, expo=1.0, gamma=.62, line=1.0, seed=4, wash=.34, lo=.05, hi=.9, base_angle=.5, noise=1.0, cav=0.0, sharp=0.0, fine=None, vig=0, at=(.5, .5)):
    H, W = r['L'].shape; Y, X = np.mgrid[0:H, 0:W]; rad = np.hypot((X / W - at[0]), (Y / H - at[1]) * min(1.2, H / W)); L = np.clip(r['L'] * expo * np.exp(-vig * rad ** 2), 0, None); L = L / (1 + .25 * L); L = np.clip(L, 0, 1) ** gamma; L = nd.gaussian_filter(L, .7); H, W = L.shape; u = W / 900; L = np.clip(L + sharp * (L - nd.gaussian_filter(L, 9 * u)), 0, 1); rng = np.random.default_rng(seed)
    L = np.clip((L - lo) / (hi - lo), 0, 1); L = L * L * (3 - 2 * L) * .55 + L * .45
    n = r['N'] @ r['cam']; nx, ny = nd.gaussian_filter(n[..., 0], 2), nd.gaussian_filter(-n[..., 1], 2); m = np.hypot(nx, ny)
    # kierunek kreski: prostopadle do rzutu normalnej; na płaskich ścianach stały kąt
    k = np.clip((m - .12) / .3, 0, 1); a = np.arctan2(nx, -ny); base_angle = base_angle + (((r['I'] * .618) % 1) - .5) * 1.7; c2, s2 = k * np.cos(2 * a) + (1 - k) * np.cos(2 * base_angle), k * np.sin(2 * a) + (1 - k) * np.sin(2 * base_angle)
    c2, s2 = nd.gaussian_filter(c2, 3), nd.gaussian_filter(s2, 3); a = .5 * np.arctan2(s2, c2); dx, dy = np.cos(a), np.sin(a)
    q = rng.random((H, W)).astype('f4'); F = lambda t: nd.gaussian_filter(q, t * .27) - nd.gaussian_filter(q, t * .62); q = F(pitch) if fine is None else np.where(fine, (lambda z: z / z.std())(F(pitch * .62)), (lambda z: z / z.std())(F(pitch))); Y, X = np.mgrid[0:H, 0:W].astype('f4'); acc = q.copy()
    for sgn in (1, -1):
        px, py = X.copy(), Y.copy(); ox, oy = dx * sgn, dy * sgn
        for i in range(24):
            px += ox * 1.7; py += oy * 1.7; ix, iy = np.clip(px, 0, W - 1).astype(int), np.clip(py, 0, H - 1).astype(int); vx, vy = dx[iy, ix], dy[iy, ix]; f = np.where(vx * ox + vy * oy < 0, -1, 1); ox, oy = vx * f, vy * f; acc += q[iy, ix]
    # wyrównanie histogramu, żeby próg odpowiadał jasności
    loc = np.sqrt(nd.gaussian_filter(acc * acc, 16)) + 1e-6; e = acc / loc; e = .5 + .5 * np.tanh(e * 1.05); ink = 1 / (1 + np.exp(-(L * 1.12 - .06 - e) * 13)); ink *= np.clip(L * 9 - .35, 0, 1)
    out = ink * (1 - wash) + wash * L; out = np.where(L > .93, np.maximum(out, .97), out)
    # kontur: skoki głębi i zmiana przedmiotu
    z = np.log(np.clip(r['Z'], .05, 400)); ez = np.hypot(nd.sobel(z, 0), nd.sobel(z, 1)); en = sum(np.hypot(nd.sobel(n[..., i], 0), nd.sobel(n[..., i], 1)) for i in range(3)); I = r['I']; ei = (nd.maximum_filter(I, 3) != nd.minimum_filter(I, 3))
    w = nd.gaussian_filter(rng.random((H, W)), 9); w = (w - w.min()) / np.ptp(w); E = np.clip(np.clip(ez * 3 - .15, 0, 1) + np.clip(en * .22 - .3, 0, .8) + ei * .7, 0, 1); E = nd.gaussian_filter(nd.maximum_filter(E, 3) if W > 1000 else E, .8) * line * (.65 + .6 * w); E = np.clip(E, 0, 1)
    if cav:  # wklęsłości: ryte zmarszczki, usta, powieki
        Nx, Ny = nd.gaussian_filter(n[..., 0], 1.3 * u), nd.gaussian_filter(-n[..., 1], 1.3 * u); dv = np.gradient(Nx, axis=1) + np.gradient(Ny, axis=0); same = nd.gaussian_filter((nd.maximum_filter(I, 5) == nd.minimum_filter(I, 5)).astype('f4'), 1); c = np.clip(-dv * u * 9 * cav - .22, 0, 1) * same; out = out * (1 - nd.gaussian_filter(c, .7))
    near = nd.gaussian_filter(L, 5); out = out * (1 - E * np.clip(near * 2.6, 0, 1)); rim = E * np.clip(1 - near * 3.2, 0, 1) * np.clip(near * 9, .0, 1); out = np.maximum(out, rim * (.1 + .55 * w))
    gr = nd.gaussian_filter(rng.random((H, W)), .7) - .5; return np.clip(out + gr * .13 * noise * (out > .04), 0, 1)
BLACK, BONE = np.array([13, 12, 13]), np.array([233, 224, 205])
def save(o, name, a=None, q=74, size=None):
    im = BLACK + (BONE - BLACK) * o[..., None]; im = Image.fromarray(im.clip(0, 255).astype('u1'))
    if a is not None: im.putalpha(Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')))
    if size: im = im.resize(size, Image.LANCZOS)
    p = f'{OUT}/{name}'; im.save(p, quality=q, method=6) if name.endswith('webp') else im.save(p); print(name, im.size, os.path.getsize(p) // 1024, 'KB', flush=True)
