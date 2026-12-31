"""Lombard, ulica i targ. narzedzia/bl.sh swiat/lombard.py [--buduj pokoj,stol,…] [--spis] [--render Stol,Menu,…] [--szer 700] [--probki 48] [--odbicia 0]
--buduj: siatki modułu -> Unreal/Import/Swiat/SM_*.glb i zapis roboczy (DZ_ROB); --spis: dane/swiat.json i materialy_swiata.json z zapisów roboczych; --render: ujęcia z miejsc kamery."""
import argparse, glob, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lombard_wspolne as W
from lombard_wspolne import *
MODULY = ['pokoj', 'stol', 'rupiecie', 'lada', 'zaplecze', 'ulica', 'targ', 'ujecia']


def czytaj():
    o = dict(obiekty=[], swiatla=[], miejsca={}, dodatki={}, info={})
    for n in MODULY:
        p = f'{ROB}/{n}.json'
        if not os.path.exists(p): continue
        q = json.load(open(p))
        for k in ('obiekty', 'swiatla'): o[k] += q[k]
        for k in ('miejsca', 'dodatki', 'info'): o[k].update(q[k])
    return o


def spis():
    q = czytaj(); d = q['dodatki']; q['swiatla'].sort(key=lambda s: s.get('waga', 9)); sw = [{k: v for k, v in s.items() if k != 'waga'} for s in q['swiatla']]
    wy = {'_opis': 'Układ przepisu: x w prawo, y w górę, z do patrzącego, 1 = 10 cm. rot: kwaternion [x, y, z, w]. sila w lumenach, kat: połowa stożka w stopniach, fov: poziomy.', 'siatki': q['obiekty'], 'swiatla': sw, 'miejsca': q['miejsca'], **d}
    p = K + '/dane/swiat.json'; L = ['{']
    for i, (k, v) in enumerate(wy.items()):
        kon = ',' if i < len(wy) - 1 else ''; J = lambda x: json.dumps(x, ensure_ascii=False)
        if isinstance(v, list) and v and isinstance(v[0], dict): L += [f' {J(k)}: ['] + [f'  {J(x)}' + (',' if j < len(v) - 1 else '') for j, x in enumerate(v)] + [' ]' + kon]
        else: L.append(f' {J(k)}: {J(v)}{kon}')
    open(p, 'w').write('\n'.join(L + ['}']) + '\n'); json.load(open(p)); zapisz_materialy(); tri = sum(q['info'].get(o['siatka'][3:], [0])[0] for o in q['obiekty']); print('swiat.json:', len(q['obiekty']), 'obiektów,', len(sw), 'świateł, trójkątów w scenie', tri, 'w plikach', sum(v[0] for v in q['info'].values()), f'{sum(v[1] for v in q["info"].values()) / 1e6:.1f} MB')


def scena(ozdoby=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; q = czytaj(); mes = {}
    for n in MODULY:
        p = f'{ROB}/{n}.blend'
        if os.path.exists(p):
            with bpy.data.libraries.load(p) as (a, b): b.meshes = [x for x in a.meshes if x.startswith('SM_')]
            for me in b.meshes: mes[me.name.split('.')[0]] = me
    for x in list(bpy.data.materials): x.name = 'z_' + x.name  # puste materiały z zapisów roboczych
    for me in mes.values():
        for i, m in enumerate(list(me.materials)): me.materials[i] = material(m.name[2:].split('.')[0])
    R = P0.ZUP; ob = []
    for o in q['obiekty']:
        me = mes.get(o['siatka'])
        if me is None:
            p = f'{WY}/{o["siatka"]}.glb'
            if not os.path.exists(p) or not ozdoby: continue
            byly = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); nowe = [x for x in bpy.data.objects if x not in byly]; me = next(x.data for x in nowe if x.type == 'MESH'); [bpy.data.objects.remove(x) for x in nowe]; mes[o['siatka']] = me
            for i, m in enumerate(me.materials): me.materials[i] = material(m.name.split('.')[0])
        x, y, z, w = o['rot']; sk = o['skala']; sk = sk if isinstance(sk, list) else [sk] * 3; b = bpy.data.objects.new(o['siatka'], me); M = T(*[a * SK for a in o['pos']]) @ Quaternion((w, x, y, z)).to_matrix().to_4x4() @ Matrix.Diagonal((*sk, 1)); b.matrix_world = R @ M @ R.inverted(); s.collection.objects.link(b)
        if o.get('cien') is False: b.visible_shadow = False
    for o in q['swiatla']:
        cd = o['sila'] / (2 * math.pi * (1 - math.cos(math.radians(o['kat'])))) if o['typ'] == 'stozek' else o['sila'] / (4 * math.pi)
        l = bpy.data.lights.new(o['id'], 'SPOT' if o['typ'] == 'stozek' else 'POINT'); l.energy = cd * 4 * math.pi / 683 * math.pi / math.pi; l.color = materialy.rgb(o['kolor']); l.shadow_soft_size = max(.005, o['promien'] * SK); l.use_shadow = bool(o['cien']) or CIENIE; b = bpy.data.objects.new(o['id'], l); P = Vector((o['pos'][0], -o['pos'][2], o['pos'][1])) * SK; b.location = P
        if o['typ'] == 'stozek': l.spot_size = math.radians(2 * o['kat']); l.spot_blend = .5; C = Vector((o['cel'][0], -o['cel'][2], o['cel'][1])) * SK; b.rotation_euler = (C - P).to_track_quat('-Z', 'Y').to_euler()
        l.use_nodes = True; nt = l.node_tree; em = next(x for x in nt.nodes if x.type == 'EMISSION'); lp = nt.nodes.new('ShaderNodeLightPath'); a = [nt.nodes.new('ShaderNodeMath') for _ in range(4)]; z = o['zasieg'] * SK  # okno zaniku jak w Unrealu
        for x, op, w in zip(a, ('DIVIDE', 'POWER', 'SUBTRACT', 'MULTIPLY'), (z, 4, 0, 0)): x.operation = op; x.inputs[1].default_value = w; x.use_clamp = op != 'DIVIDE'
        nt.links.new(lp.outputs['Ray Length'], a[0].inputs[0]); nt.links.new(a[0].outputs[0], a[1].inputs[0]); a[2].inputs[0].default_value = 1; nt.links.new(a[1].outputs[0], a[2].inputs[1]); nt.links.new(a[2].outputs[0], a[3].inputs[0]); nt.links.new(a[2].outputs[0], a[3].inputs[1]); nt.links.new(a[3].outputs[0], em.inputs['Strength'])
        s.collection.objects.link(b); b.visible_glossy = o['promien'] <= .6; b.visible_camera = b.visible_transmission = False
    return q


def ekspozycja(q, nazwa):
    """To samo liczenie co w grze (DzLombard::UstalEkspozycje, ADzOko::Miejsce)"""
    st = np.array(q['dodatki']['stol']['pos']); nat = 0
    for o in q['swiatla']:
        if o.get('ozdoba'): continue
        d = st - o['pos']; r2 = max(.01, float(d @ d) / 100); cd = o['sila'] / (4 * math.pi)
        if o['typ'] == 'stozek': k = np.array(o['cel'], float) - o['pos']; kat = math.radians(o['kat']); cd = o['sila'] / (2 * math.pi * (1 - math.cos(kat))) if k @ d / np.linalg.norm(k) / np.linalg.norm(d) >= math.cos(kat) else 0
        nat += cd / r2
    lum = max(.05, nat * .3 / math.pi); E = q['dodatki'].get('ekspozycja', -4.4); S = min(E, max(E - 4, math.log2(.45 / lum))); return (S if nazwa == 'Stol' else E + (S - E) * .35 if nazwa == 'Warsztat' else E) + q['miejsca'][nazwa].get('dekspozycja', 0)


def render(q, nazwa, szer, probki, odbicia, plik, deszcz=True):
    s = bpy.context.scene; m = q['miejsca'][nazwa]; s.render.engine = 'CYCLES'; c = s.cycles; c.samples = probki; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.device = 'CPU'; c.max_bounces = 10; c.diffuse_bounces = odbicia; c.glossy_bounces = 3; c.transmission_bounces = 6; c.transparent_max_bounces = 24; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 30; c.use_light_tree = True; s.render.threads_mode = 'FIXED'; s.render.threads = 4
    s.render.resolution_x = szer; s.render.resolution_y = round(szer * 9 / 16); s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'None'; s.view_settings.exposure = ekspozycja(q, nazwa) + 9.42
    if not s.world: s.world = bpy.data.worlds.new('w')
    s.world.use_nodes = True; bg = s.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (.35, .42, .62, 1); bg.inputs[1].default_value = float(os.environ.get('DZ_NIEBO', .06)) / 683
    cam = bpy.data.cameras.new('k'); cam.sensor_fit = 'HORIZONTAL'; cam.angle = math.radians(m['fov']); cam.clip_start = .01; cam.clip_end = 200; b = bpy.data.objects.new('_kam', cam); P, C = (Vector((v[0], -v[2], v[1])) * SK for v in (m['pos'], m['cel'])); b.location = P; b.rotation_euler = (C - P).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(b); s.camera = b
    if nazwa == 'Stol': cam.dof.use_dof = True; cam.dof.focus_distance = (C - P).length; cam.dof.aperture_fstop = 2.8
    krople = []
    if deszcz and 'deszcz' in q['dodatki']:  # smugi jak w DzLombard::DodajDeszcz, tylko do podglądu
        r = np.random.default_rng(5); D = Model('_deszcz')
        for o in q['dodatki']['deszcz']:
            for _ in range(180): p = np.array(o['pos']) + (r.random(3) - .5) * o['rozmiar']; h = r.uniform(.6, 1.6); D.d('s_deszcz', Siatka([(-.008, -h, 0), (.008, -h, 0), (.008, h, 0), (-.008, h, 0), (0, -h, -.008), (0, -h, .008), (0, h, .008), (0, h, -.008)], [(0, 1, 2, 3), (4, 5, 6, 7)]), p)
        me = do_blendera(D); me.materials[0] = material('s_deszcz'); w = bpy.data.objects.new('_deszcz', me); s.collection.objects.link(w); w.visible_shadow = False; krople.append(w)
    s.render.filepath = plik; s.render.image_settings.file_format = 'PNG'; t = time.time(); bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(w) for w in krople]; print(nazwa, f'{time.time() - t:.0f} s, ekspozycja {ekspozycja(q, nazwa):.2f}', flush=True)


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--buduj', default=''); a.add_argument('--spis', action='store_true'); a.add_argument('--render', default=''); a.add_argument('--szer', type=int, default=700); a.add_argument('--probki', type=int, default=40); a.add_argument('--odbicia', type=int, default=0); a.add_argument('--cienie', type=int, default=0); a.add_argument('--out', default=ROB); a.add_argument('--kam', help='pos;cel;fov zamiast miejsca'); a = a.parse_args(); CIENIE = bool(a.cienie)
    for n in filter(None, a.buduj.split(',')):
        t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.collection
        for x in (W.SIATKI, W.OBIEKTY, W.SWIATLA, W.MIEJSCA, W.DODATKI): x.clear()
        __import__('lombard_' + n).zbuduj(); zapisz_modul(n); print(n, f'{time.time() - t:.0f} s', flush=True)
    if a.spis: spis()
    if a.render:
        q = scena()
        if a.kam: p, c, f = a.kam.split(';'); q['miejsca']['proba'] = dict(pos=eval(p), cel=eval(c), fov=float(f))
        for n in a.render.split(','): render(q, n, a.szer, a.probki, a.odbicia, f'{a.out}/{n.lower()}.png')
