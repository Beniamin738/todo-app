"""Wspólne rzeczy świata: spis siatek i ustawień, materiały s_, UV, eksport GLB, wczytywanie do podglądu.
Jednostki i osie jak w przepisie: x w prawo, y w górę, z do patrzącego, 1 = 10 cm. Wymiary w kodzie są w tych jednostkach."""
import json, math, os, sys
import numpy as np
import bpy, bmesh
from mathutils import Matrix, Quaternion, Vector, Euler
SW = os.path.dirname(os.path.abspath(__file__)); BL = os.path.dirname(SW); K = os.path.dirname(BL); sys.path[:0] = [BL, SW]
import bryly as B
import przedmiot as P0
import materialy
from bryly import Siatka, box, cyl, lathe, tube, sph, tor, ring, extr, cog, polacz, przeciagnij, krzywa, kolo, plane, tarcza, PI2
SK = .1; TEX = K + '/Unreal/Import/Tekstury'; WY = K + '/Unreal/Import/Swiat'; ROB = os.environ.get('DZ_ROB', '/tmp/dz-swiat')
los = np.random.default_rng(2024); B.JAKOSC = .55  # świat ma się zmieścić w 500 tys. trójkątów

# ---------------------------------------------------------------- materiały świata
# tex: nazwa zestawu T_s_<tex>_*, cm: rozmiar kafla (u, v) już wliczony w UV siatek, wl: włókna wzdłuż najdłuższego boku bryły
# kolor mnoży BC, sz mnoży szorstkość z ORM; bez tekstur to zwykłe wartości. nit: jasność emisji w cd/m2
def _m(kolor='#ffffff', met=0, sz=.5, tex=None, cm=(20, 20), wl=False, nit=0, krycie=1, **k): return dict(kolor=kolor, met=met, sz=sz, tex=tex, cm=cm, wl=wl, nit=nit, krycie=krycie, **k)
_dr = lambda c, sz=1.0: _m(c, 0, sz, 'drewno', (100, 100), True)
_me = lambda c, sz=1.0: _m(c, 0, sz, 'metal', (80, 80))
S = {
    's_drewno': _dr('#e6d6c8'), 's_drewno_ciemne': _dr('#7d6a62', .85), 's_mahon': _dr('#a8604a', .62), 's_boazeria': _dr('#76695a', .7), 's_drewno_szare': _dr('#8f8d88', 1.25), 's_drewno_zielone': _dr('#56756a', .75),
    's_blat': _m('#ffffff', 0, 1, 'blat', (100, 50), True), 's_deski': _m('#ffffff', 0, .9, 'deski', (100, 100), True), 's_deski_b': _m('#c9bcb2', 0, .75, 'deski', (100, 100), True),
    's_skora': _m('#ffffff', 0, .9, 'skora', (104, 64)), 's_tynk': _m('#fff6e2', 0, 1, 'tynk', (200, 200)), 's_tynk_zielony': _m('#8fa595', 0, .9, 'tynk', (200, 200)), 's_sufit': _m('#8d877c', 0, 1, 'tynk', (200, 200)),
    's_cegla': _m('#ffffff', 0, 1, 'cegla', (104, 104)), 's_cegla_mokra': _m('#8c8a8c', 0, .55, 'cegla', (104, 104)), 's_beton': _m('#ffffff', 0, 1, 'beton', (200, 200)), 's_chodnik': _m('#7e8088', 0, .34, 'beton', (200, 200)),
    's_fasada_a': _m('#b7a78d', 0, .8, 'beton', (200, 200)), 's_fasada_b': _m('#7c8f8c', 0, .8, 'beton', (200, 200)), 's_kamien': _m('#c9c3b4', 0, .8, 'beton', (200, 200)), 's_bruk': _m('#ffffff', 0, .7, 'bruk', (300, 300)),
    's_metal_zielony': _me('#5d7a66', .9), 's_metal_czarny': _me('#3b3a3a', .9), 's_metal_szary': _me('#a3a6a6'), 's_metal_czerwony': _me('#9c3a2c', .8), 's_metal_kremowy': _me('#e3d7b6', .8), 's_rura': _me('#6f6a5e'), 's_zeliwo': _m('#6b6660', .3, 1.1, 'metal', (80, 80)),
    's_emalia': _m('#1f4a38', 0, .16), 's_emalia_biala': _m('#e9e4d6', 0, .2), 's_plandeka': _m('#ffffff', 0, 1, 'plandeka', (100, 100)), 's_brezent': _m('#4a4a3a', 0, .85),
    's_szyba': _m('#dfe9ec', 0, 1, 'szyba', (80, 80), krycie=.12, szklo=1), 's_szklo': _m('#e6f0ee', 0, .04, krycie=.1, szklo=1), 's_szklo_rowki': _m('#cfdcd2', 0, .28, krycie=.45, szklo=1), 's_szklo_zielone': _m('#3f7a52', 0, .08, krycie=.55, szklo=1), 's_szklo_brazowe': _m('#6b3a14', 0, .08, krycie=.7, szklo=1),
    's_woda': _m('#dbe8e6', 0, .02, krycie=.2, szklo=1), 's_kapiel': _m('#b5571c', 0, .05, krycie=.62, nit=2.5, szklo=1),
    's_druki': _m('#ffffff', 0, .75, 'druki', (0, 0)), 's_zloto': _m('#d9a441', .9, .3), 's_firana': _m('#b9a988', 0, .95), 's_czerwona_nic': _m('#a3161a', 0, .8), 's_guma': _m('#1b1a1b', 0, .7), 's_kabel': _m('#0c0c0e', 0, .45),
    's_okno_cieple': _m('#ffb765', 0, .4, nit=10), 's_okno_blade': _m('#ffd9a0', 0, .4, nit=5), 's_okno_zimne': _m('#9fc4ff', 0, .4, nit=6), 's_witryna': _m('#ffb871', 0, .3, nit=4), 's_witryna_zimna': _m('#a8c4e8', 0, .3, nit=2.8), 's_okno_ciemne': _m('#0b0f14', 0, .07),
    's_zarowka': _m('#ffc27a', 0, .3, nit=900), 's_latarnia': _m('#ffb35c', 0, .3, nit=420), 's_jarzeniowka': _m('#cfe6ff', 0, .3, nit=300), 's_kontrolka': _m('#ff3b22', 0, .3, nit=160),
    's_neon_rozowy': _m('#ff2f8e', 0, .3, nit=260), 's_neon_blekit': _m('#39b8ff', 0, .3, nit=230), 's_neon_bursztyn': _m('#ff9a2a', 0, .3, nit=260), 's_neon_czerwony': _m('#ff2a1c', 0, .3, nit=230), 's_neon_zielony': _m('#3dffa0', 0, .3, nit=180), 's_neon_biel': _m('#ffe6c8', 0, .3, nit=170),
    's_deszcz': _m('#a9bccb', 0, .1, krycie=.16),
}

for _k, _d in S.items():  # świecąca szyba ma ciemną powierzchnię, inaczej latarnie robią z niej białą planszę
    if _k.startswith(('s_okno_', 's_witryna')) and _d['nit']: _d['em'] = _d['kolor']; _d['kolor'] = '#17130f'; _d['sz'] = .12

# pola atlasu druki (kolumna, wiersz od góry, szerokość, wysokość) w ósmych częściach
DRUKI = {n: (i % 4 * 2, i // 4 * 2, 2, 2) for i, n in enumerate(['zaginal', 'jazz', 'skup', 'gazeta', 'kartka', 'rysunek', 'foto1', 'foto2', 'naprawa', 'tarcza', 'skala', 'ksiazki', '_', 'plan', 'etykiety', 'otwarte'])}
DRUKI.update(kawa=(0, 6, 1, 1), gwozdzie=(1, 6, 1, 1), herbata=(0, 7, 1, 1), olej=(1, 7, 1, 1), znak_otwarte=(6, 6, 2, 1), znak_zamkniete=(6, 7, 2, 1), **{f'et{i}': (4, 6 + .07 + i * .383, 2, .34) for i in range(5)})


def T(x=0, y=0, z=0): return Matrix.Translation((x, y, z))
def rot(rx=0, ry=0, rz=0): return Euler([math.radians(a) for a in (rx, ry, rz)], 'XYZ').to_matrix().to_4x4()


class Model:
    """Jedna siatka SM_<nazwa>. d() dokłada bryłę: najpierw obrót (stopnie), potem przesunięcie"""
    def __init__(s, nazwa): s.n = nazwa; s.b = []; SIATKI[nazwa] = s
    def d(s, mat, g, at=(0, 0, 0), r=(0, 0, 0), sk=None, os_=None, uv=None):
        if sk is not None: g = g.skaluj(*(sk if hasattr(sk, '__len__') else (sk,)))
        kat = g.kat; W = os_ if os_ is not None else (int(np.argmax(np.ptp(g.v, 0))) if S.get(mat, {}).get('wl') else None)
        q = dict(v0=g.v, wl=W, uv=uv or g.uv, los=los.random(2)); M = T(*at) @ rot(*r); h = g.m(M); h.kat = kat; s.b.append((mat, h, q)); return s
    def wstaw(s, inny, at=(0, 0, 0), r=(0, 0, 0), sk=1.0, zmiana=None):
        """Kopiuje bryły innego modelu"""
        M = T(*at) @ rot(*r) @ Matrix.Scale(sk, 4)
        for mat, g, q in inny.b: s.b.append(((zmiana or {}).get(mat, mat), g.m(M), {**q, 'v0': q['v0'] * sk})); 
        return s


SIATKI, OBIEKTY, SWIATLA, MIEJSCA, DODATKI = {}, [], [], {}, {}


def postaw(siatka, pos=(0, 0, 0), r=(0, 0, 0), sk=1, **k):
    q = rot(*r).to_quaternion(); OBIEKTY.append(dict(siatka='SM_' + siatka, pos=[round(float(a), 4) for a in pos], rot=[round(a, 5) for a in (q.x, q.y, q.z, q.w)], skala=sk, **k))


def swiatlo(id, pos, kolor, sila, zasieg, promien=.3, cel=None, kat=None, cien=False, miga=0, **k):
    """sila w lumenach, zasieg do 80, promien źródła (jednostki przepisu). kat: połowa kąta stożka w stopniach, jak w Unrealu"""
    o = dict(id=id, typ='stozek' if kat else 'punkt', pos=[round(float(a), 3) for a in pos], kolor=kolor, sila=sila, zasieg=min(80, zasieg), promien=promien, cien=bool(cien), miga=miga)
    if kat: o.update(cel=list(cel), kat=kat)
    o.update(k); SWIATLA.append(o)


def druk(pole, w, h):
    """Płaszczyzna w x h z polem atlasu druki"""
    g = plane(w, h); return Siatka(g.v, g.f, [_pole(pole, g.uv[0])])


def _pole(pole, uv): x, y, w, h = DRUKI[pole]; m = .012; return tuple(((x + m + u * (w - 2 * m)) / 8, 1 - (y + h - m - v * (h - 2 * m)) / 8) for u, v in uv)


def druk_walec(pole, R, h, kat0=-90, kat=180):
    g = B.walek(R, h, math.radians(kat0), math.radians(kat)); return Siatka(g.v, g.f, [_pole(pole, u) for u in g.uv])


# ---------------------------------------------------------------- bryły pomocnicze
def rura(pts, r=.3, R=None, seg=12, zam=False):
    """Rura po łamanej z łagodnymi kolanami"""
    R = R or r * 2.2; P = [np.array(p, float) for p in pts]; o = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, w = a - b, c - b; lu, lw = np.linalg.norm(u), np.linalg.norm(w); d = min(R, lu * .48, lw * .48); A, C = b + u / lu * d, b + w / lw * d
        o += [(1 - t) ** 2 * A + 2 * t * (1 - t) * b + t * t * C for t in np.linspace(0, 1, 7)]
    return przeciagnij(np.array(o + [P[-1]]), kolo(r, seg))


def bx(w, h, d, r=.05, s=1):
    """Pudełko ze ściętymi (s=1) albo zaokrąglonymi krawędziami; mniej trójkątów niż box"""
    r = min(r, w / 2.05, h / 2.05, d / 2.05); x, y, z = w / 2, h / 2, d / 2
    g = Siatka([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)])
    return B.fazuj(g, r, s, 30) if s else g


def wal(r, h, seg=12, r2=None):
    """Walec o małej liczbie boków, bez zaokrągleń"""
    r2 = r if r2 is None else r2; v = [(q * math.sin(i / seg * PI2), y, q * math.cos(i / seg * PI2)) for q, y in ((r, -h / 2), (r2, h / 2)) for i in range(seg)]; return Siatka(v, [(i, (i + 1) % seg, (i + 1) % seg + seg, i + seg) for i in range(seg)] + [tuple(reversed(range(seg))), tuple(range(seg, seg * 2))])


def pret(a, b, r=.04, seg=8): return przeciagnij(np.array([a, (np.array(a, float) + b) / 2, b], float), kolo(r, seg))
def lina(a, b, zwis, r=.05, n=14, seg=6): a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, n)[:, None]; p = a + (b - a) * t; p[:, 1] -= (4 * zwis * t * (1 - t))[:, 0]; return przeciagnij(p, kolo(r, seg))


def pow(f, nu, nv, zam=False):
    """Powierzchnia z funkcji f(u, v) -> (x, y, z)"""
    v = [f(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]; w = nu + 1; return Siatka(v, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(nv) for i in range(nu)])


def dwustronna(g): n = len(g.v); q = B._do_bmesh(g); q.normal_update(); no = np.array([v.normal[:] for v in q.verts]); q.free(); return Siatka(np.concatenate([g.v, g.v - no * .004]), g.f + [tuple(i + n for i in f[::-1]) for f in g.f], None, 80)


LIT = {  # neonowe litery jedną kreską, pole 1 x 1.5; '~' na początku = gładka krzywa
    'A': [[(0, 0), (.5, 1.5), (1, 0)], [(.2, .5), (.8, .5)]], 'B': [[(0, 0), (0, 1.5), (.5, 1.5)], ['~', (.5, 1.5), (.85, 1.35), (.85, .95), (.5, .8)], [(0, .8), (.5, .8)], ['~', (.5, .8), (.98, .65), (.98, .15), (.5, 0)], [(.5, 0), (0, 0)]],
    'C': [['~', (.95, 1.2), (.6, 1.5), (.1, 1.2), (0, .75), (.1, .3), (.6, 0), (.95, .3)]], 'D': [[(.4, 0), (0, 0), (0, 1.5), (.4, 1.5)], ['~', (.4, 1.5), (.85, 1.25), (1, .75), (.85, .25), (.4, 0)]], 'E': [[(.85, 1.5), (0, 1.5), (0, 0), (.85, 0)], [(0, .8), (.7, .8)]],
    'G': [['~', (.95, 1.2), (.6, 1.5), (.1, 1.2), (0, .75), (.1, .3), (.6, 0), (.95, .25)], [(.95, .25), (.95, .7), (.55, .7)]], 'H': [[(0, 0), (0, 1.5)], [(1, 0), (1, 1.5)], [(0, .78), (1, .78)]], 'I': [[(.5, 0), (.5, 1.5)]], 'K': [[(0, 0), (0, 1.5)], [(.95, 1.5), (0, .65)], [(.3, .92), (1, 0)]],
    'L': [[(0, 1.5), (0, 0), (.85, 0)]], 'Ł': [[(.1, 1.5), (.1, 0), (.9, 0)], [(-.15, .6), (.5, 1.0)]], 'M': [[(0, 0), (0, 1.5), (.5, .55), (1, 1.5), (1, 0)]], 'N': [[(0, 0), (0, 1.5), (1, 0), (1, 1.5)]], 'O': [['~o', (.5, 1.5), (.08, 1.2), (0, .75), (.08, .3), (.5, 0), (.92, .3), (1, .75), (.92, 1.2)]],
    'P': [[(0, 0), (0, 1.5), (.5, 1.5)], ['~', (.5, 1.5), (.95, 1.35), (.95, .85), (.5, .7)], [(.5, .7), (0, .7)]], 'R': [[(0, 0), (0, 1.5), (.5, 1.5)], ['~', (.5, 1.5), (.95, 1.35), (.95, .9), (.5, .75)], [(.5, .75), (0, .75)], [(.45, .75), (1, 0)]],
    'S': [['~', (.92, 1.25), (.55, 1.5), (.08, 1.3), (.12, .92), (.5, .76), (.9, .58), (.92, .2), (.45, 0), (.05, .25)]], 'T': [[(0, 1.5), (1, 1.5)], [(.5, 1.5), (.5, 0)]], 'U': [['~', (0, 1.5), (0, 1.0), (.02, .4), (.5, 0), (.98, .4), (1, 1.0), (1, 1.5)]], 'W': [[(0, 1.5), (.25, 0), (.5, 1.1), (.75, 0), (1, 1.5)]],
    'Y': [[(0, 1.5), (.5, .75), (1, 1.5)], [(.5, .75), (.5, 0)]], 'Z': [[(0, 1.5), (1, 1.5), (0, 0), (1, 0)]], '2': [['~', (.05, 1.15), (.45, 1.5), (.92, 1.2), (.75, .75), (0, 0)], [(0, 0), (.95, 0)]], '4': [[(.7, 0), (.7, 1.5), (0, .5), (1, .5)]], ' ': [],
}


def neon(tekst, h, r=None, odst=.42, pion=False):
    """Rurki neonu, napis wyśrodkowany w xy. h: wysokość liter"""
    k = h / 1.5; r = r or h * .042; L = []; x = y = 0; n = len(tekst)
    for c in tekst:
        for P in LIT[c]:
            g = isinstance(P[0], str); q = np.array(P[1:] if g else P, float); q = np.c_[q, np.zeros(len(q))] * k + (x, y, 0)
            if g: L.append(przeciagnij(krzywa(q, 'o' in P[0], h * .06), kolo(r, 8), 'o' in P[0]))
            else: L.append(rura(q, r, r * 2.5, 8))
        if pion: y -= (1.5 + odst) * k
        else: x += (1 + odst if c != ' ' else .7) * k
    g = polacz(L); lo, hi = g.v.min(0), g.v.max(0); return g.przesun(*(-(lo + hi) / 2 * (1, 1, 0)))


def napis(tekst, h, gl=.05, czcionka='grenze.ttf'):
    """Litery z kroju pisma jako bryła, wyśrodkowane w xy"""
    p = next((q for q in (os.environ.get('DZ_CZCIONKI', '') + '/' + czcionka, '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 'C:/Windows/Fonts/georgiab.ttf') if os.path.exists(q)), None)
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = tekst; cu.size = h * 1.45; cu.extrude = gl / 2; cu.resolution_u = 2
    if p: cu.font = bpy.data.fonts.load(p, check_existing=True)
    ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.update(); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); s = B._z_bmesh(bm, 30); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); lo, hi = s.v.min(0), s.v.max(0); return s.przesun(*(-(lo + hi) / 2 * (1, 1, 0)))


# ---------------------------------------------------------------- siatka Blendera, eksport
def do_blendera(m):
    me = bpy.data.meshes.new('SM_' + m.n); mats, V, F, MI, UV, n = [], [], [], [], [], 0
    for mat, g, q in m.b:
        if mat not in mats: mats.append(mat)
        v0, d = q['v0'], S.get(mat); cu, cv = d['cm'] if d and d['tex'] and d['cm'][0] else (20, 20); byly = set()
        for i, f in enumerate(g.f):
            k = frozenset(f)
            if len(k) != len(f) or k in byly: continue
            byly.add(k); F.append(tuple(a + n for a in f)); MI.append(mats.index(mat))
            if q['uv'] is not None: UV += list(q['uv'][i]); continue
            p = v0[list(f)]; no = np.zeros(3)
            for a in range(len(p)): no += np.cross(p[a], p[(a + 1) % len(p)])
            a = int(np.argmax(np.abs(no))); ax = [(2, 1), (0, 2), (0, 1)][a]; w = q['wl']
            if w is not None: ax = (w, next((j for j in ax if j != w), ax[1])) if w != a else (ax[1], ax[0])
            zn = -1 if ax[1] == 2 else 1; o = q['los'] if d and d['wl'] else (0, 0)
            UV += [(c[ax[0]] * 10 / cu + o[0], zn * c[ax[1]] * 10 / cv + o[1]) for c in p]
        V.append(g.v); n += len(g.v)
    v = np.concatenate(V) * SK; me.from_pydata(np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1).tolist(), [], F)
    lay = me.uv_layers.new(name='UVMap'); lay.data.foreach_set('uv', np.array(UV, np.float32).ravel()); me.polygons.foreach_set('material_index', MI)
    for k in mats: me.materials.append(bpy.data.materials.get(k) or bpy.data.materials.new(k))
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.normal_update()
    for f in bm.faces: f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) != 2 or e.link_faces[0].material_index != e.link_faces[1].material_index or e.calc_face_angle(0) > math.radians(34): e.smooth = False
    bm.to_mesh(me); bm.free(); return P0.wazone(me)


def zapisz_modul(nazwa):
    """GLB dla każdej siatki modułu oraz zapis roboczy do podglądu"""
    os.makedirs(WY, exist_ok=True); os.makedirs(ROB, exist_ok=True); info = {}; mes = {}
    for n, m in SIATKI.items():
        me = do_blendera(m); mes[n] = me; me.calc_loop_triangles(); ob = bpy.data.objects.new('SM_' + n, me); bpy.context.scene.collection.objects.link(ob); bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True)
        p = f'{WY}/SM_{n}.glb'; bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_materials='EXPORT', export_image_format='NONE', export_animations=False, export_tangents=False)
        info[n] = [len(me.loop_triangles), os.path.getsize(p)]; bpy.data.objects.remove(ob); me.use_fake_user = True
    bpy.data.libraries.write(f'{ROB}/{nazwa}.blend', set(mes.values()), fake_user=True)
    json.dump(dict(obiekty=OBIEKTY, swiatla=SWIATLA, miejsca=MIEJSCA, dodatki=DODATKI, info=info), open(f'{ROB}/{nazwa}.json', 'w'), ensure_ascii=False)
    print(nazwa, len(info), 'siatek', sum(q[0] for q in info.values()), 'trójkątów', f'{sum(q[1] for q in info.values()) / 1e6:.1f} MB', '| w scenie', sum(info[o['siatka'][3:]][0] for o in OBIEKTY if o['siatka'][3:] in info), '| największe', sorted(((v[0], k) for k, v in info.items()), reverse=True)[:6], flush=True)


# ---------------------------------------------------------------- podgląd w Cycles
def material(k):
    """Materiał do podglądu; te same dane trafiają do materialy_swiata.json"""
    if k not in S: return materialy.material(k)
    m = bpy.data.materials.get('p_' + k)
    if m: return m
    d = S[k]; m = bpy.data.materials.new('p_' + k); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; I = b.inputs; kol = [*materialy.rgb(d['kolor']), 1]; wy = N['Material Output']
    I['Base Color'].default_value = kol; I['Metallic'].default_value = d['met']; I['Roughness'].default_value = d['sz']
    if d['nit']: I['Emission Color'].default_value = [*materialy.rgb(d.get('em', d['kolor'])), 1]; I['Emission Strength'].default_value = d['nit'] / 683
    nm = None
    def tex(q, dane): t = N.new('ShaderNodeTexImage'); t.image = materialy._obraz(f'{TEX}/T_s_{d["tex"]}_{q}.png', dane); return t.outputs['Color']
    if d['tex']:
        ma = lambda q: os.path.exists(f'{TEX}/T_s_{d["tex"]}_{q}.png')
        if ma('BC'): x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = kol; L.new(tex('BC', False), x.inputs[6]); L.new(x.outputs[2], I['Base Color'])
        if ma('ORM'):
            z = N.new('ShaderNodeSeparateColor'); L.new(tex('ORM', True), z.inputs[0]); q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.use_clamp = True; q.inputs[1].default_value = d['sz']; L.new(z.outputs[1], q.inputs[0]); L.new(q.outputs[0], I['Roughness'])
            if not d['met']: L.new(z.outputs[2], I['Metallic'])
        if ma('N'): nm = N.new('ShaderNodeNormalMap'); L.new(tex('N', True), nm.inputs['Color']); L.new(nm.outputs[0], I['Normal'])
    if d.get('szklo'):  # cienka szyba: przezroczysta, z odbiciem Fresnela; krople załamują tylko dla oka
        tr = N.new('ShaderNodeBsdfTransparent'); w = 1 - d['krycie'] if d['krycie'] < .3 else 1 - d['krycie'] * .8; tr.inputs[0].default_value = [1 - (1 - c) * (1 - w) * 1.6 if d['krycie'] < .3 else c ** .7 * w ** .5 for c in kol[:3]] + [1]; gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = min(d['sz'], .3) if not d['tex'] else .05; fr = N.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.45; mx = N.new('ShaderNodeMixShader'); dno = tr
        if d['tex'] or k == 's_szklo_rowki':
            rf = N.new('ShaderNodeBsdfRefraction'); rf.inputs['IOR'].default_value = 1.22 if d['tex'] else 1.3; rf.inputs['Roughness'].default_value = .0 if d['tex'] else .12; rf.inputs['Color'].default_value = tr.inputs[0].default_value; lp = N.new('ShaderNodeLightPath'); m2 = N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'], m2.inputs[0]); L.new(tr.outputs[0], m2.inputs[1]); L.new(rf.outputs[0], m2.inputs[2]); dno = m2
            if nm: nm.inputs['Strength'].default_value = 1.0; [L.new(nm.outputs[0], q.inputs['Normal']) for q in (rf, gl, fr)]
        L.new(fr.outputs[0], mx.inputs[0]); L.new(dno.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); os2 = mx
        if d['nit']: em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = kol; em.inputs[1].default_value = d['nit'] / 683; os2 = N.new('ShaderNodeAddShader'); L.new(mx.outputs[0], os2.inputs[0]); L.new(em.outputs[0], os2.inputs[1])
        L.new(os2.outputs[0], wy.inputs[0])
    elif d['krycie'] < 1: I['Alpha'].default_value = d['krycie']
    return m


def zapisz_materialy():
    o = {'_opis': 'kolor (sRGB) mnoży teksturę BC, szorstkosc mnoży kanał G z ORM (gdy są tekstury); bez tekstur to zwykłe wartości. emisja: kolor świecenia, emisja_nit: jasność w cd/m2. krycie < 1: przezroczyste (M_Szklo). UV w siatkach mają już skalę kafla, nic nie trzeba mnożyć. T_*_N w zapisie OpenGL, jak pozostałe.'}
    for k, d in S.items():
        q = dict(kolor=d['kolor'], metalicznosc=d['met'], szorstkosc=d['sz'], krycie=d['krycie'], emisja=d.get('em', d['kolor']) if d['nit'] else None, emisja_nit=d['nit'], szklo=bool(d.get('szklo')))
        if d['tex']: q['tekstury'] = {t: f'T_s_{d["tex"]}_{t}' for t in ('BC', 'N', 'ORM') if os.path.exists(f'{TEX}/T_s_{d["tex"]}_{t}.png')}; q['kafel_cm'] = list(d['cm'])
        o[k] = q
    os.makedirs(WY, exist_ok=True); json.dump(o, open(WY + '/materialy_swiata.json', 'w'), ensure_ascii=False, indent=1)
