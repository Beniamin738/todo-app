"""Buduje modele przedmiotów z dane/przepisy i poprawek z blender/detale/<id>.py.
python przedmiot.py [--podglad] [--bez-detali] id id…   ->  komputer/Unreal/Import/Przedmioty/<id>.glb, dane/powierzchnie/<id>.dzs, (podglądy do --out)"""
import argparse, importlib.util, json, math, os, struct, sys, time
import numpy as np
import bpy, bmesh
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
TU = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, TU); K = os.path.dirname(TU)
import bryly as B
ZUP = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # przepis (y w górę) -> Blender (z w górę)
SK = .1  # 1 jednostka przepisu = 10 cm
MAT = json.load(open(K + '/dane/materialy.json'))


class Czesc:
    """Jedna część: lista brył [materiał, Siatka, nazwa bryły]. Układ lokalny części, jak w przepisie."""
    def __init__(s, d): s.d = d; s.id = d['id']; s.b = []

    def dodaj(s, mat, siatka, *macierze, nazwa='detal'):
        """macierze stosowane po kolei (Matrix.Translation, Matrix.Rotation…)"""
        for M in macierze: siatka = siatka.m(M)
        s.b.append([mat, siatka, nazwa]); return s

    def usun(s, mat=None, f=None, gdzie=None):
        """Usuwa bryły z danego materiału i rodzaju; gdzie(srodek, rozmiar) zawęża wybór. Zwraca liczbę usuniętych"""
        n = len(s.b); s.b = [q for q in s.b if not ((mat is None or q[0] == mat) and (f is None or q[2] == f) and (gdzie is None or gdzie((q[1].v.max(0) + q[1].v.min(0)) / 2, q[1].v.max(0) - q[1].v.min(0))))]; return n - len(s.b)

    def zmien_material(s, z, na):
        for q in s.b:
            if q[0] == z: q[0] = na


class Przedmiot:
    def __init__(s, id, detale=True):
        s.id = id; s.r = json.load(open(f'{K}/dane/przepisy/{id}.json')); s.c = {}
        for d in s.r['czesci']:
            c = s.c[d['id']] = Czesc(d)
            if 'fix' in d: continue
            for q in d['bryly']: g = B.z_przepisu(q['f'], q['a']).m(np.array(q['m']).reshape(4, 4).T); c.b.append([q['mat'], g, q['f']])
        p = f'{TU}/detale/{id}.py'
        if detale and os.path.exists(p): sp = importlib.util.spec_from_file_location('detal_' + id, p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); m.popraw(s)

    def __getitem__(s, k): return s.c[k]
    def macierz(s, d):
        if 'fix' in d: q = Vector((0, 1, 0)).rotation_difference(Vector(d['dir'])); sk = d.get('s', 1)
        else: x = d.get('q', [0, 0, 0, 1]); q = Quaternion((x[3], x[0], x[1], x[2])); sk = 1
        return Matrix.Translation(d['at']) @ q.to_matrix().to_4x4() @ Matrix.Scale(sk, 4)


def wazone(me):
    """Normalne ważone polem: duże ściany zostają płaskie, a odbicie łapie sama faza"""
    ob = bpy.data.objects.new('_wn', me); bpy.context.scene.collection.objects.link(ob); w = ob.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 50
    dg = bpy.context.evaluated_depsgraph_get(); n = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); bpy.data.objects.remove(ob); nazwa = me.name; bpy.data.meshes.remove(me); n.name = nazwa; return n


def siatka_bl(nazwa, bryly, material):
    """Jedna siatka Blendera z wielu brył. Miejsca materiałów noszą klucze z materialy.json"""
    me = bpy.data.meshes.new(nazwa); mats = []; V, F, MI, UV, n = [], [], [], [], 0
    for mat, g, _ in bryly:
        if mat not in mats: mats.append(mat)
        V.append(g.v); byly = set()
        for i, q in enumerate(g.f):  # bez ścian zdublowanych i zapadniętych: validate() usunęłoby je razem z przydziałem materiałów
            k = frozenset(q)
            if len(k) != len(q) or k in byly: continue
            byly.add(k); F.append(tuple(j + n for j in q)); MI.append(mats.index(mat)); UV += g.uv[i] if g.uv else [None] * len(q)
        n += len(g.v)
    v = np.concatenate(V) * SK; me.from_pydata([(x, -z, y) for x, y, z in v], [], F); me.validate(clean_customdata=False)
    if len(me.polygons) != len(F): bad = True; print(f'BŁĄD: {nazwa}: {len(F) - len(me.polygons)} złych ścian, materiały części przepadły')
    else: bad = False; me.polygons.foreach_set('material_index', MI)
    for m in mats: me.materials.append(material(m))
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6); bm.normal_update()
    for f in bm.faces: f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) != 2 or e.link_faces[0].material_index != e.link_faces[1].material_index or e.calc_face_angle(0) > math.radians(34): e.smooth = False
    bm.to_mesh(me); bm.free(); lay = me.uv_layers.new(name='UVMap'); nm = np.zeros(len(me.polygons) * 3); me.polygons.foreach_get('normal', nm); nm = nm.reshape(-1, 3); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); uv = np.zeros((len(me.loops), 2)); napis = [m.startswith('decal') for m in mats]; src = UV if not bad and len(UV) == len(me.loops) else None
    for i, p in enumerate(me.polygons):
        a = p.loop_start; L = range(a, a + p.loop_total)
        if napis[p.material_index] and src and src[a] is not None:
            for l in L: uv[l] = src[l]
            continue
        k = int(np.argmax(np.abs(nm[i]))); ax = [(1, 2), (0, 2), (0, 1)][k]
        for l in L: c = co[me.loops[l].vertex_index]; uv[l] = (c[ax[0]] * 5, c[ax[1]] * 5)  # 1 powtórzenie faktury = 20 cm
    lay.data.foreach_set('uv', uv.ravel()); return wazone(me)


def zbuduj(P, material):
    """Tworzy obiekty w scenie, zwraca {id: obiekt}. Mocowania jednego rodzaju dzielą siatkę"""
    o, fx = {}, {}
    for id, c in P.c.items():
        d = c.d
        if 'fix' in d: me = fx.get(d['fix']) or fx.setdefault(d['fix'], siatka_bl('SM_mocowanie_' + d['fix'], [[m, g, 'fix'] for m, g in B.mocowanie(d['fix'])], material))
        elif not c.b: continue
        else: me = siatka_bl(f'SM_{P.id}_{id}', c.b, material)
        ob = bpy.data.objects.new(f'{P.id}__{id}', me); M = P.macierz(d); M.translation *= SK; ob.matrix_world = ZUP @ M @ ZUP.inverted(); bpy.context.scene.collection.objects.link(ob); o[id] = ob
    bpy.context.view_layer.update(); return o


def prosty_material(k):
    m = bpy.data.materials.get(k)
    if m: return m
    m = bpy.data.materials.new(k); b = m.node_tree.nodes['Principled BSDF']; c, met, ro = (MAT.get(k) or ['#cfc4a8', 0, .6])[:3]; lin = lambda x: x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4; b.inputs['Base Color'].default_value = [*(lin(int(c[i:i + 2], 16) / 255) for i in (1, 3, 5)), 1]; b.inputs['Metallic'].default_value = met; b.inputs['Roughness'].default_value = ro; return m


def powierzchnie(P, obiekty, gestosc=900, minimum=60):
    """Punkty próbne na częściach obudowy (do liczenia postępu) wraz z tym, czy narzędzie tam sięgnie po wyjęciu kawałka"""
    rng = np.random.default_rng(7); out = {}; mats = []; zewn = {i for k in P.r['kawalki'] for i in k['ids']}; kaw = {i: k for k in P.r['kawalki'] for i in k['ids']}; tr = {}
    for id in zewn:
        if id not in obiekty: continue
        me = obiekty[id].data; me.calc_loop_triangles(); v = np.array([q.co[:] for q in me.vertices]) / SK; v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); t = np.array([q.vertices[:] for q in me.loop_triangles]); tr[id] = (v, t, [me.materials[q.material_index].name for q in me.loop_triangles])
    for id, (v, t, mn) in tr.items():
        a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; n = np.cross(b - a, c - a); ar = np.linalg.norm(n, axis=1) / 2; ok = ar > 1e-10; n[ok] /= (ar[ok] * 2)[:, None]; S = ar.sum(); N = int(min(4000, max(minimum, S * gestosc / 6))); i = rng.choice(len(t), N, p=ar / S); r1, r2 = np.sqrt(rng.random(N)), rng.random(N); pt = a[i] * (1 - r1)[:, None] + b[i] * (r1 * (1 - r2))[:, None] + c[i] * (r1 * r2)[:, None]
        vv, tt, m0 = [], [], 0  # przeszkody: cały kawałek, nie tylko ta część
        for j in kaw[id]['ids']:
            if j in tr: off = np.array(P.c[j].d['at']) - np.array(P.c[id].d['at']) + (0 if kaw[id]['baza'] else np.array(kaw[id]['przesuniecia'].get(j, [0, 0, 0])) - np.array(kaw[id]['przesuniecia'].get(id, [0, 0, 0]))); vv.append(tr[j][0] + off); tt.append(tr[j][1] + m0); m0 += len(tr[j][0])
        bvh = BVHTree.FromPolygons(np.concatenate(vv).tolist(), np.concatenate(tt).tolist()); K6 = [Vector(q).normalized() for q in [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), *[(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], *[(x, y, 0) for x in (-1, 1) for y in (-1, 1)], *[(x, 0, z) for x in (-1, 1) for z in (-1, 1)], *[(0, y, z) for y in (-1, 1) for z in (-1, 1)]]]; L = []
        for p, j in zip(pt, i):
            q = Vector(n[j]); w = Vector(p) + q * .004; e = sum(1 for d in K6 if d.dot(q) > .3 and bvh.ray_cast(w, d)[0] is None); m = mn[j]
            if m not in mats: mats.append(m)
            L.append((*p, *n[j], S / N, mats.index(m), 1 if e >= 3 else 0))
        out[id] = L
    b = bytearray(b'DZS1' + struct.pack('<I', len(mats)))
    for m in mats: e = m.encode(); b += bytes([len(e)]) + e
    b += struct.pack('<I', len(out))
    for id, L in out.items():
        e = id.encode(); b += bytes([len(e)]) + e + struct.pack('<I', len(L))
        for q in L: b += struct.pack('<7f2B', *q)
    os.makedirs(K + '/dane/powierzchnie', exist_ok=True); open(f'{K}/dane/powierzchnie/{P.id}.dzs', 'wb').write(b); return {k: sum(q[8] for q in L) / len(L) for k, L in out.items()}


def eksport(P, obiekty):
    """GLB: węzły <id>__<część>, siatki SM_<id>_<część> w układzie części, bez przekształceń (ustawia je gra)"""
    d = K + '/Unreal/Import/Przedmioty'; os.makedirs(d, exist_ok=True); back = {}
    for ob in obiekty.values(): back[ob.name] = ob.matrix_world.copy(); ob.matrix_world = Matrix.Identity(4)
    bpy.ops.object.select_all(action='DESELECT'); byly = set()
    for id, ob in obiekty.items():
        if ob.data.name in byly or 'fix' in P.c[id].d: continue
        byly.add(ob.data.name); ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{d}/{P.id}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_materials='EXPORT', export_image_format='NONE', export_animations=False, export_tangents=False)
    for ob in obiekty.values(): ob.matrix_world = back[ob.name]
    return os.path.getsize(f'{d}/{P.id}.glb')


def tylko(P, obiekty, tryb):
    """tryb: 'zamkniety' (bez wnętrza), 'otwarty' (sama baza i mechanizm)"""
    baza = next(k for k in P.r['kawalki'] if k['baza'])['ids']; fix = lambda d: P.c[d['of']].d
    for id, ob in obiekty.items():
        d = P.c[id].d; w = d.get('in') or ('fix' in d and fix(d).get('in')); ob.hide_render = (bool(d.get('ghost')) or (bool(w) and not d.get('peek'))) if tryb == 'zamkniety' else not (w or id in baza)


def podglad(P, obiekty, plik, tryb='otwarty', rozmiar=900, probki=48, kat=None, zblizenie=1.0, cel=None):
    """Szybki render w Cycles. kat: (y, x) w radianach jak w grze"""
    s = bpy.context.scene; tylko(P, obiekty, tryb); s.render.engine = 'CYCLES'; s.cycles.samples = probki; s.cycles.use_denoising = False; s.cycles.device = 'CPU'; s.render.threads_mode = 'FIXED'; s.render.threads = 2; s.render.resolution_x = s.render.resolution_y = rozmiar; s.view_settings.view_transform = 'AgX'
    if not s.world: s.world = bpy.data.worlds.new('w')
    s.world.color = (.05, .055, .07); g = P.r; y, x = kat or g['def']['open' if tryb == 'otwarty' else 'view']; r = g['promien'] * SK; c = Vector(cel) * SK if cel else (Vector(g['mech']['o']) if tryb == 'otwarty' and g['mech'] else Vector(g['srodek'])) * SK
    if tryb == 'otwarty' and g['mech'] and not cel: r = min(r, g['mech']['R'] * SK * 1.25)
    R = Matrix.Rotation(-y, 4, 'Y') @ Matrix.Rotation(-x, 4, 'X'); d = 4.6 * r / zblizenie
    for o in [o for o in bpy.data.objects if o.name.startswith('_')]: bpy.data.objects.remove(o)
    cam = bpy.data.objects.new('_kamera', bpy.data.cameras.new('k')); cam.data.lens = 70; cam.data.clip_start = .001; cam.matrix_world = ZUP @ Matrix.Translation(c) @ R @ Matrix.Translation((0, 0, d)); s.collection.objects.link(cam); s.camera = cam
    for nz, p, w, k in (('_klucz', (-1.6, 2.2, 2.4), 1.0, (1, .82, .6)), ('_okno', (2.4, 1.0, 1.0), .55, (.55, .72, 1)), ('_tyl', (.5, 1.8, -2.4), .7, (1, .9, .8))):
        l = bpy.data.lights.new(nz, 'AREA'); l.energy = 260 * w * r * r; l.size = r * 1.6; l.color = k; lo = bpy.data.objects.new(nz, l); q = c + (R @ Vector((*p, 0))).to_3d() * r * 1.5; lo.location = (ZUP @ q.to_4d()).to_3d(); lo.rotation_euler = ((ZUP @ c.to_4d()).to_3d() - lo.location).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(lo)
    s.render.filepath = plik; s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)


def czysto(): bpy.ops.wm.read_factory_settings(use_empty=True)


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('ids', nargs='+'); a.add_argument('--podglad', action='store_true'); a.add_argument('--bez-detali', action='store_true'); a.add_argument('--bez-eksportu', action='store_true'); a.add_argument('--out', default='.'); a.add_argument('--rozmiar', type=int, default=800); a = a.parse_args(sys.argv[1:])
    try: from materialy import material  # prawdziwe materiały, gdy są gotowe
    except Exception as e: print('zwykłe materiały:', e); material = prosty_material
    for id in a.ids:
        t = time.time(); czysto(); P = Przedmiot(id, not a.bez_detali); o = zbuduj(P, material); tri = 0
        for ob in o.values(): ob.data.calc_loop_triangles(); tri += len(ob.data.loop_triangles)
        info = [f'{tri} trójkątów']
        if not a.bez_eksportu: e = powierzchnie(P, o); info += [f'{eksport(P, o) / 1e6:.1f} MB', 'dostępne: ' + ' '.join(f'{k}={v:.2f}' for k, v in e.items())]
        if a.podglad:
            for t2 in ('zamkniety', 'otwarty'): podglad(P, o, os.path.abspath(f'{a.out}/{id}_{t2}.png'), t2, a.rozmiar)
        print(id, '; '.join(info), f'{time.time() - t:.0f} s', flush=True)
