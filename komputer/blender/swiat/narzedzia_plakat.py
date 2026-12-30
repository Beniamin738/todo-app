"""Plakat z walki: własna ilustracja w stylu drzeworytu -> Unreal/Import/Tekstury/T_plakat_BC|_N|_ORM.png.
1) narzedzia/bl.sh swiat/narzedzia_plakat.py KATALOG   (światło i normalne dwóch bokserów)
2) python3 blender/swiat/narzedzia_plakat.py KATALOG   (rycina, napisy, zużycie papieru; tylko numpy i PIL)"""
import math, os, sys
import numpy as np
W, H = 768, 1040  # sama scena; cały plakat ma ten sam wymiar


def scena(kat):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from narzedzia_wspolne import Pole, kaps, elip, pud, S, bpy, Vector, Matrix
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    def bokser(z0, dol):
        P = Pole((-1.55, -.75, -.55), (1.0, 1.45, .55), .0135); k = lambda *a, r=.05: P.dodaj(kaps(*a), r)
        k((-.62, -.2, 0), (-.6, .15, 0), .2, .185); k((-.6, .15, 0), (-.47, .5, 0), .185, .225, r=.1); k((-.52, .48, -.13), (-.45, .56, .13), .17, .17, r=.1)  # tułów
        for i in range(3): P.dodaj(elip((-.42 - i * .012, .17 - i * .11, .06), (.075, .05, .07)), .03).dodaj(elip((-.42 - i * .012, .17 - i * .11, -.06), (.075, .05, .07)), .03)
        P.dodaj(elip((-.32, .5, .1), (.1, .11, .12)), .04).dodaj(elip((-.32, .5, -.1), (.1, .11, .12)), .04); k((-.42, .64, 0), (-.3, .86, 0), .1, .092, r=.06)
        P.dodaj(elip((-.22, 1.03, 0), (.145, .165, .125)), .03).dodaj(elip((-.13, .93, 0), (.1, .075, .085)), .05).dodaj(elip((-.075, 1.05, 0), (.05, .025, .08)), .03).dodaj(kaps((-.075, 1.03, 0), (-.035, .985, 0), .02, .032), .02).dodaj(elip((-.055, .925, 0), (.03, .018, .045)), .015).dodaj(elip((-.075, .87, 0), (.045, .035, .05)), .03); P.tnij(elip((-.07, 1.0, .06), (.04, .022, .03)), .02); [P.dodaj(elip((-.25, .99, q * .12), (.03, .045, .018)), .01) for q in (-1, 1)]
        q = 1 if dol else -1; y = .92 if not dol else .86  # ręka zadająca cios
        k((-.42, .62, q * .2), (-.02, .74, q * .2), .105, .078, r=.05); P.dodaj(elip((-.38, .63, q * .22), (.13, .12, .11)), .05); k((-.02, .74, q * .2), (.36, y - .02, q * .08), .078, .052); k((.33, y - .03, q * .09), (.39, y, q * .07), .07, .075, r=.02); R = Matrix.Rotation(.3, 4, 'Z'); P.dodaj(elip((.52, y + .03, q * .04), (.15, .12, .12), R), .03).dodaj(elip((.47, y + .1, q * .1), (.09, .05, .05), R), .02)
        k((-.5, .6, -q * .2), (-.42, .3, -q * .3), .1, .08); k((-.42, .3, -q * .3), (-.12, .55, -q * .24), .075, .05); P.dodaj(elip((-.06, .64, -q * .22), (.115, .14, .115)), .03)  # garda
        k((-.63, -.25, 0), (-.63, -.75, .0), .24, .27, r=.03); return P.siatka(60000)
    def obiekt(g, n, kol, z=0, lustro=False):
        v = g.v.copy(); nn = g.n.copy() if g.n is not None else None; f = g.f
        if lustro: v[:, 0] *= -1; f = [q[::-1] for q in f]
        me = bpy.data.meshes.new(n); me.from_pydata([(x, -c, y) for x, y, c in v], [], [tuple(int(i) for i in q) for q in f]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.update()
        for i, (a, b) in enumerate(kol): m = bpy.data.materials.new(f'{n}{i}'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (a, a, a, 1); p.inputs['Roughness'].default_value = b; me.materials.append(m)
        mi = []
        for p in me.polygons:
            x, _, y = p.center; x = -x if lustro else x; reka = x > .315 or (math.hypot(x + .06, y - .64) < .165 and x > -.21); mi.append(1 if reka else 2 if y < -.12 else 3 if (x < -.2 and y > 1.06 + (x + .2) * .5) else 0)
        me.polygons.foreach_set('material_index', mi); o = bpy.data.objects.new(n, me); o.location = (0, -z, 0); s.collection.objects.link(o); return o
    a = obiekt(bokser(0, False), 'a', [(.62, .4), (.3, .25), (.8, .6), (.03, .8)]); a.location = (-.30, 0, 0); b = obiekt(bokser(0, True), 'b', [(.5, .4), (.75, .3), (.06, .6), (.04, .8)], 0, True); b.location = (.30, .12, -.02)
    w = s.world = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1); cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.42; cam.location = (0, -6, .47); cam.rotation_euler = (math.pi / 2, 0, 0); s.collection.objects.link(cam); s.camera = cam
    for p, e, z in (((-2.2, -2.2, 3.2), 230, .5), ((2.4, .9, 2.4), 210, .5), ((0, -4, -1.5), 14, 2)): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = z; o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (Vector((0, 0, .6)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o)
    s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.cycles.use_denoising = True; s.cycles.max_bounces = 2; s.render.threads_mode = 'FIXED'; s.render.threads = 2; s.render.resolution_x, s.render.resolution_y = W, H; s.view_settings.view_transform = 'Raw'; s.render.film_transparent = True; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'; s.render.filepath = kat + '/plakat_L.png'; bpy.ops.render.render(write_still=True)
    m = bpy.data.materials.new('nn'); m.use_nodes = True; t = m.node_tree; g = t.nodes.new('ShaderNodeNewGeometry'); e = t.nodes.new('ShaderNodeEmission'); v = t.nodes.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY_ADD'; v.inputs[1].default_value = (.5, .5, .5); v.inputs[2].default_value = (.5, .5, .5); t.links.new(g.outputs['Normal'], v.inputs[0]); t.links.new(v.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
    for o in (a, b):
        for i in range(len(o.data.materials)): o.data.materials[i] = m
    s.cycles.samples = 8; s.render.filepath = kat + '/plakat_N.png'; bpy.ops.render.render(write_still=True)


def rycina(kat):
    from PIL import Image, ImageFont, ImageDraw
    K = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); rng = np.random.default_rng(12)
    def wcz(p): im = Image.open(p); a = np.asarray(im).astype('f4'); return a / (65535 if a.max() > 255 else 255)
    def G(a, r):  # rozmycie Gaussa
        k = max(1, int(r * 3)); w = np.exp(-.5 * (np.arange(-k, k + 1) / r) ** 2); w /= w.sum(); a = a.astype('f4')
        for o in (0, 1): a = np.pad(a, [(k, k) if i == o else (0, 0) for i in (0, 1)], 'edge'); a = np.apply_along_axis(lambda q: np.convolve(q, w, 'valid'), o, a)
        return a
    L4, N4 = wcz(kat + '/plakat_L.png'), wcz(kat + '/plakat_N.png'); A = L4[..., 3]; L = np.clip(L4[..., :3].mean(2), 0, 1); L = np.clip(L * 1.5, 0, 1) ** .55; n = N4[..., :3] * 2 - 1; nx, ny = G(n[..., 0] * A, 3), G(-n[..., 2] * A, 3); Y, X = np.mgrid[0:H, 0:W].astype('f4')
    # kreski rylca: linie wzdłuż formy (faza przesunięta wysokością kształtu), grubość ze światła
    ws = G(rng.random((H, W)).astype('f4'), 7); ws = (ws - ws.mean()) / ws.std(); drz = G(rng.random((H, W)).astype('f4'), 1.2); drz = (drz - drz.mean()) / drz.std()
    faza = (Y * .86 + X * .28) + 34 * nx - 26 * ny + 1.1 * ws; fala = .5 + .5 * np.sin(faza * 2 * math.pi / 7.6); ink = 1 / (1 + np.exp(-(G(L, .8) * 1.22 - .12 - fala) * 11)); ink *= np.clip(L * 7 - .5, 0, 1); ink = np.where(L > .9, 1, ink)
    # tło: promienie od miejsca ciosów, wyrywane rylcem
    cx, cy = W * .5, H * .34; a = np.arctan2(Y - cy, X - cx); r = np.hypot(X - cx, Y - cy); pr = np.sin(a * 64 + 1.3 * np.sin(a * 7)) + .5 * np.sin(a * 151 + 2) + .25 * ws; sz = np.interp(r, [0, 90, 260, 620], [2, -.05, .38, 1.12]) + .22 * np.sin(a * 13 + r * .008); tlo = 1 / (1 + np.exp(-(pr - sz) * 6)); kont = np.clip(G((A > .5).astype('f4'), 5) * 3, 0, 1); tlo *= 1 - kont
    e = np.abs(np.gradient(G(n[..., 0], .7))[1]) + np.abs(np.gradient(G(n[..., 2], .7))[0]) + np.abs(np.gradient(G(n[..., 1], .7))[1]); ink = ink * (1 - np.clip(e * 5 - .75, 0, 1)); o = np.where(A > .5, ink, tlo)
    im = Image.fromarray((np.clip(o, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); F = lambda p, w: ImageFont.truetype(f'{os.path.dirname(K)}/fonts/{p}.woff2', w); GT, GR = 'grenze-gotisch-latin-600-normal', 'grenze-latin-600-normal'
    def tekst(t, y, w, f, kol, roz=0):  # rozstrzelony napis na środku
        q = [(c, F(f, w)) for c in t]; S_ = sum(g.getlength(c) + roz for c, g in q) - roz; x = (W - S_) / 2
        for c, g in q: d.text((x, y), c, font=g, fill=kol, anchor='ls'); x += g.getlength(c) + roz
    y0 = int(H * .735); d.rectangle((0, y0, W, H), fill=236); d.rectangle((0, y0 + 10, W, y0 + 15), fill=0); tekst('RUNDA 12', y0 + 126, 162, GT, 0, 2); d.rectangle((60, y0 + 146, W - 60, y0 + 149), fill=0); tekst('KOWAL  ×  BRZYTWA', y0 + 192, 50, GR, 0, 5); tekst('SALA ZA TORAMI · SOBOTA · 21:00', y0 + 231, 28, GR, 0, 3)
    d.rectangle((0, 0, W, 92), fill=0); tekst('OSTATNIA WALKA SEZONU', 74, 42, GR, 236, 7); o = np.asarray(im).astype('f4') / 255; b = 26; ram = (X < b) | (X > W - b) | (Y < b) | (Y > H - b); o = np.where(ram, .93, o); o = np.where((np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y)) > b - 6) & ram, 0, o)
    o = np.clip(G(o, .6) + drz * .035 * (o > .2), 0, 1); o = np.where((o < .3) & (drz * .6 + ws * .5 > 2.1), .55, o)  # niedobicia farby
    ink3, pap = np.array([24, 20, 20.]), np.array([222, 205, 170.]); C = ink3 + (pap - ink3) * o[..., None]; cz = (X > b + 8) & (X < W - b - 8) & (Y > y0) & (Y < y0 + 146) & (Y > y0 + 16); C = np.where((cz & (o < .5))[..., None], C * .3 + np.array([134, 30, 26.]) * .7, C)  # druga farba: czerwień tytułu
    pl = G(rng.random((H, W)).astype('f4'), 60); pl = (pl - pl.min()) / np.ptp(pl); br = np.clip(1 - np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y)) / 60, 0, 1); k = 1 - .16 * pl - .2 * br ** 2; zg = sum(np.exp(-((q - c) / 1.6) ** 2) for q, c in ((X, W / 2), (Y, H / 3), (Y, H * 2 / 3))); C = C * (k - 0 * zg)[..., None] * np.array([1, .985, .94]) ** (pl[..., None] * 2); C = C + (np.array([200, 186, 156.]) - C) * (zg * (.35 + .25 * np.clip(drz, -1, 1)))[..., None] * .6
    T = K + '/Unreal/Import/Tekstury'; os.makedirs(T, exist_ok=True); sv = lambda a, n, w: Image.fromarray(np.clip(a, 0, 255).astype('u1')).resize(w, Image.LANCZOS).save(f'{T}/T_plakat_{n}.png', optimize=True); sv(C, 'BC', (768, 1024))
    h = zg * 1.4 + ws * .25 + drz * .05; gy, gx = np.gradient(G(h, 1)); q = np.dstack([-gx * 1.2, gy * 1.2, np.ones_like(gx)]); q /= np.linalg.norm(q, axis=2)[..., None]; sv(q * 127.5 + 127.5, 'N', (256, 256)); sv(np.dstack([np.full((H, W), 255.), 185 + 25 * pl - 30 * (1 - o), np.zeros((H, W))]), 'ORM', (256, 256)); Image.fromarray(np.clip(C, 0, 255).astype('u1')).save(kat + '/plakat.png')


if __name__ == '__main__':
    try: import bpy  # noqa
    except ImportError: rycina(sys.argv[1])
    else: scena(sys.argv[1])
