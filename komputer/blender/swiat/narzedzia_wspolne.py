"""Wspólne dla narzędzi, ozdób i drobiazgów: siatki z normalnymi, pole odległości (odlewy, sierść, tkanina), detale, eksport i podgląd.
Układ przepisu: y w górę, 1 = 10 cm."""
import math, os, sys
import numpy as np
import bpy, bmesh
from mathutils import Matrix, Vector, Euler
TU = os.path.dirname(os.path.abspath(__file__)); BL = os.path.dirname(TU); K = os.path.dirname(BL); sys.path[:0] = [TU, BL]
import bryly as B
from bryly import PI2, lathe, cyl, ring, box, tor, tube, rod, extr, sph, coil, krzywa, przeciagnij, kolo, dome, plane, polacz, napraw, fazuj
from przedmiot import wazone
CEL = K + '/Unreal/Import/Swiat'; SK = .1; B.JAKOSC = .74  # narzędzie do 15 tys. trójkątów, ozdoba do 40 tys.
T = lambda x=0, y=0, z=0: Matrix.Translation((x, y, z))
R = lambda os, st: Matrix.Rotation(math.radians(st), 4, os.upper())
Sk = lambda x, y=None, z=None: Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))


def wzdluz(a, b):
    """Macierz: oś y w zerze -> początek w a, kierunek do b"""
    a, b = Vector(a), Vector(b); return Matrix.Translation(a) @ Vector((0, 1, 0)).rotation_difference((b - a).normalized()).to_matrix().to_4x4()


class S(B.Siatka):
    """Siatka z normalnymi wierzchołków (n) i materiałem na ścianę (mf)"""
    n = None; mf = None
    def m(s, M):
        M = np.asarray(M, float).reshape(4, 4); g = super().m(M); r = S(g.v, g.f, g.uv, g.kat); r.mf = s.mf
        if s.n is not None: q = s.n @ np.linalg.inv(M[:3, :3]); r.n = q / (np.linalg.norm(q, axis=1)[:, None] + 1e-12)
        return r


class Model:
    """Lista [materiał, siatka]. d() dokłada bryłę z przekształceniami stosowanymi po kolei"""
    def __init__(s): s.b = []
    def d(s, mat, g, *M):
        for m in M: g = g.m(m)
        s.b.append([mat, g]); return s
    def wez(s, o, *M):
        for mat, g in (o.b if isinstance(o, Model) else o): s.d(mat, g, *M)
        return s
    def m(s, *M):
        for q in s.b:
            for m in M: q[1] = q[1].m(m)
        return s
    def zakres(s): v = np.concatenate([g.v for _, g in s.b]); return v.min(0), v.max(0)


# ---------------------------------------------------------------- pole odległości
def _tri(a, q):
    q = [np.clip(q[:, i], 0, a.shape[i] - 1.001) for i in range(3)]; i = [x.astype(int) for x in q]; f = [x - y for x, y in zip(q, i)]; o = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1): o = o + a[i[0] + dx, i[1] + dy, i[2] + dz] * (f[0] if dx else 1 - f[0]) * (f[1] if dy else 1 - f[1]) * (f[2] if dz else 1 - f[2])
    return o


NAR = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]; KRAW = [(a, b) for a in range(8) for b in range(a + 1, 8) if sum(x != y for x, y in zip(NAR[a], NAR[b])) == 1]


class Pole:
    """Odlewy i kształty organiczne: łagodne sumy i różnice brył, potem gładka siatka"""
    def __init__(s, lo, hi, h):
        s.lo = np.array(lo, float); s.h = h; s.nn = [int(math.ceil((b - a) / h)) + 1 for a, b in zip(lo, hi)]; s.os = [np.asarray(s.lo[i] + np.arange(s.nn[i]) * h, 'f4') for i in range(3)]; s.d = np.full(s.nn, 9, 'f4')

    def _okno(s, b, k):
        lo, hi = np.array(b[0]) - k - 3 * s.h, np.array(b[1]) + k + 3 * s.h; w = [slice(min(s.nn[i] - 1, max(0, int((lo[i] - s.lo[i]) / s.h))), max(1, min(s.nn[i], int((hi[i] - s.lo[i]) / s.h) + 2))) for i in range(3)]
        return tuple(w), np.meshgrid(*[s.os[i][w[i]] for i in range(3)], indexing='ij', sparse=True)

    def siatka_osi(s): return np.meshgrid(*s.os, indexing='ij', sparse=True)

    def dodaj(s, p, k=0.0):
        f, b = p; w, X = s._okno(b, k); a, d = s.d[w], f(*X); s.d[w] = np.minimum(a, d) if k <= 0 else np.minimum(a, d) - np.maximum(k - np.abs(a - d), 0) ** 2 / (4 * k); return s

    def tnij(s, p, k=0.0):
        f, b = p; w, X = s._okno(b, k); a, d = s.d[w], -f(*X); s.d[w] = np.maximum(a, d) if k <= 0 else np.maximum(a, d) + np.maximum(k - np.abs(a - d), 0) ** 2 / (4 * k); return s

    def przetnij(s, p, k=0.0):
        d = p[0](*s.siatka_osi()); a = s.d; s.d = (np.maximum(a, d) if k <= 0 else np.maximum(a, d) + np.maximum(k - np.abs(a - d), 0) ** 2 / (4 * k)).astype('f4'); return s

    def szum(s, amp, skala, z=0.0, oktawy=1):
        X = s.siatka_osi()
        for i in range(oktawy): q = skala * 2 ** i; s.d = (s.d + (B._vn(*(np.broadcast_to(x, s.d.shape).astype('f8') * q + z + i * 7.3 for x in X)) - .5) * amp * 2 / 2 ** i).astype('f4')
        return s

    def siatka(s, tri=None):
        d = s.d; g = d < 0; c = sum(g[x:g.shape[0] - 1 + x, y:g.shape[1] - 1 + y, z:g.shape[2] - 1 + z].astype('i1') for x, y, z in NAR); act = (c > 0) & (c < 8); idx = np.full(c.shape, -1); n = int(act.sum()); idx[act] = np.arange(n); I = np.argwhere(act)
        D = np.stack([d[I[:, 0] + x, I[:, 1] + y, I[:, 2] + z] for x, y, z in NAR], 1); acc = np.zeros((n, 3)); w = np.zeros(n)
        for a, b in KRAW: da, db = D[:, a], D[:, b]; m = (da < 0) != (db < 0); t = (da / np.where(m, da - db, 1))[:, None]; acc += np.where(m[:, None], np.array(NAR[a]) + (np.array(NAR[b]) - NAR[a]) * t, 0); w += m
        v = (I + acc / w[:, None]) * s.h + s.lo; F = []
        for a in range(3):
            b, e = (a + 1) % 3, (a + 2) % 3; p = [slice(1, -1)] * 3; q = [slice(1, -1)] * 3; p[a] = slice(0, -1); q[a] = slice(1, None); m = g[tuple(p)] != g[tuple(q)]; J = np.argwhere(m); J[:, b] += 1; J[:, e] += 1; q4 = []
            for db, de in ((-1, -1), (0, -1), (0, 0), (-1, 0)): L = J.copy(); L[:, b] += db; L[:, e] += de; q4.append(idx[L[:, 0], L[:, 1], L[:, 2]])
            q4 = np.stack(q4, 1); od = ~g[J[:, 0], J[:, 1], J[:, 2]]; q4[od] = q4[od][:, ::-1]; F.append(q4)
        r = S(v, np.concatenate(F)); r = uprosc(r, tri) if tri and tri < len(r.f) * 2 else r; r.n = s.normalne(r.v); r.kat = 180; return r

    def probka(s, v): return _tri(s.d, (np.asarray(v) - s.lo) / s.h)
    def normalne(s, v, e=1.2):
        g = np.stack([s.probka(v + np.eye(3)[i] * s.h * e) - s.probka(v - np.eye(3)[i] * s.h * e) for i in range(3)], 1); return g / (np.linalg.norm(g, axis=1)[:, None] + 1e-9)
    def krzywizna(s, v, e=2.0):
        """Dodatnia na wypukłych krawędziach"""
        o = s.h * e; return (sum(s.probka(v + np.eye(3)[i] * o) + s.probka(v - np.eye(3)[i] * o) for i in range(3)) - 6 * s.probka(v)) / (o * o)


def kaps(a, b, ra, rb=None):
    a, b = np.array(a, float), np.array(b, float); rb = ra if rb is None else rb; q = b - a; L = max(1e-9, float(q @ q)); m = max(ra, rb)
    def f(X, Y, Z): t = np.clip(((X - a[0]) * q[0] + (Y - a[1]) * q[1] + (Z - a[2]) * q[2]) / L, 0, 1); return np.sqrt((X - a[0] - t * q[0]) ** 2 + (Y - a[1] - t * q[1]) ** 2 + (Z - a[2] - t * q[2]) ** 2) - (ra + (rb - ra) * t)
    return f, (np.minimum(a, b) - m, np.maximum(a, b) + m)


def _lok(c, M):
    c = np.array(c, float); M = np.eye(3) if M is None else np.array(M)[:3, :3]
    return lambda X, Y, Z: [(X - c[0]) * M[0, i] + (Y - c[1]) * M[1, i] + (Z - c[2]) * M[2, i] for i in range(3)]


def elip(c, r, M=None):
    r = (r,) * 3 if np.isscalar(r) else r; L = _lok(c, M); m = max(r)
    def f(X, Y, Z): p = L(X, Y, Z); a = np.sqrt(sum((q / k) ** 2 for q, k in zip(p, r))); b = np.sqrt(sum((q / k / k) ** 2 for q, k in zip(p, r))); return a * (a - 1) / (b + 1e-6)
    return f, (np.array(c) - m, np.array(c) + m)


def pud(c, w, r=.02, M=None):
    """Pudło o wymiarach w, zaokrąglone promieniem r"""
    L = _lok(c, M); h = [q / 2 - r for q in w]; m = math.sqrt(sum(q * q for q in w)) / 2
    def f(X, Y, Z): p = [np.abs(q) - k for q, k in zip(L(X, Y, Z), h)]; return np.sqrt(sum(np.maximum(q, 0) ** 2 for q in p)) + np.minimum(np.maximum(np.maximum(p[0], p[1]), p[2]), 0) - r
    return f, (np.array(c) - m, np.array(c) + m)


def wal(a, b, r, rr=.01, rb=None):
    """Walec (albo stożek) od a do b, krawędzie zaokrąglone rr"""
    a, b = np.array(a, float), np.array(b, float); rb = r if rb is None else rb; L = np.linalg.norm(b - a); q = (b - a) / L; m = max(r, rb)
    def f(X, Y, Z): x, y, z = X - a[0], Y - a[1], Z - a[2]; t = x * q[0] + y * q[1] + z * q[2]; d = np.sqrt(np.maximum((x - t * q[0]) ** 2 + (y - t * q[1]) ** 2 + (z - t * q[2]) ** 2, 1e-12)); u = d - (r + (rb - r) * np.clip(t / L, 0, 1)) + rr; w = np.abs(t - L / 2) - L / 2 + rr; return np.sqrt(np.maximum(u, 0) ** 2 + np.maximum(w, 0) ** 2) + np.minimum(np.maximum(u, w), 0) - rr
    return f, (np.minimum(a, b) - m, np.maximum(a, b) + m)


def uprosc(g, tri):
    """Mniej trójkątów, ten sam kształt"""
    me = bpy.data.meshes.new('u'); me.from_pydata(g.v.tolist(), [], [tuple(int(i) for i in f) for f in g.f]); ob = bpy.data.objects.new('u', me); bpy.context.scene.collection.objects.link(ob); q = ob.modifiers.new('d', 'DECIMATE'); q.ratio = min(1, tri / max(1, sum(len(f) - 2 for f in g.f))); q.use_collapse_triangulate = True
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); w = e.to_mesh(); r = S([v.co[:] for v in w.vertices], [p.vertices[:] for p in w.polygons], None, g.kat); e.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return r


# ---------------------------------------------------------------- zużycie i detale
def srodki(g): return np.array([g.v[list(q)].mean(0) for q in g.f])


def starte(pole, g, mat, metal, prog=14, sk=7, z=0.0):
    """Lakier starty na krawędziach odlewu: materiał ściany zależy od krzywizny i szumu"""
    c = srodki(g); k = pole.krzywizna(c) * (.25 + 1.5 * B.szum(c, sk, z) ** 1.5) + (B.szum(c, sk * 5, z + 3) - .5) * prog * .5; g.mf = [metal if q > prog else mat for q in k]; return g


def otarte(g, mat, metal, r=.012, ile_=.35, kat=30, krok=.05, sk=6, z=0.0):
    """Fazuje ostre krawędzie, a część fazy odsłania metal"""
    bm = B._do_bmesh(g); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.normal_update(); os_ = lambda: [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(kat)]
    for e in os_():
        n = int(e.calc_length() / krok)
        if n: bmesh.ops.subdivide_edges(bm, edges=[e], cuts=min(n, 60))
    q = bmesh.ops.bevel(bm, geom=os_(), offset=r, segments=2, profile=.5, affect='EDGES', clamp_overlap=True); bm.normal_update(); fz = set(q['faces']); fl = [f in fz for f in bm.faces]; o = B._z_bmesh(bm); o = S(o.v, o.f, None, 35); c = srodki(o); k = B.szum(c, sk, z) * .65 + B.szum(c, sk * 3.7, z + 5) * .35; pr = np.quantile(k, 1 - ile_) if ile_ else 9; o.mf = [metal if a and b > pr else mat for a, b in zip(fl, k)]; return o


def radelko(r, h, n=36, gl=.014, dna=True):
    """Radełkowanie krzyżowe wokół osi y, środek w zerze"""
    dh = PI2 * r / n * .8; rz = max(1, int(round(h / dh))) * 2; N = 2 * n; v, f = [], []
    for j in range(rz + 1):
        for i in range(N): a = i / N * PI2; q = r + (gl if (i + j) % 2 and 0 < j < rz else 0) - (gl if j in (0, rz) else 0); v.append((q * math.sin(a), (j / rz - .5) * h, q * math.cos(a)))
    ix = lambda i, j: j * N + i % N
    for j in range(rz):
        for i in range(N):
            a, b, c, d = ix(i, j), ix(i + 1, j), ix(i + 1, j + 1), ix(i, j + 1); f += [(a, b, d), (b, c, d)] if (i + j) % 2 else [(a, b, c), (a, c, d)]
    if dna: f += [tuple(ix(i, 0) for i in reversed(range(N))), tuple(ix(i, rz) for i in range(N))]
    return S(v, f, None, 12)


def rowkowany(prof, n=6, gl=.02, seg=72, szer=.5, od=0, do=9):
    """Toczony uchwyt z podłużnymi rowkami: prof [(r, y)]; rowki tylko między od i do"""
    seg = int(round(max(n * 5, seg * .7) / n)) * n; P = [np.array(q, float) for q in B._zaokraglij_profil(prof, .02)]; v, f, idx = [], [], []; Q = [P[0]]
    for a, b in zip(P, P[1:]): k = max(1, int(np.hypot(*(b - a)) / .11)); Q += [a + (b - a) * i / k for i in range(1, k + 1)]
    for r, y in Q:
        if r < 1e-3: idx.append([len(v)] * seg); v.append((0, y, 0)); continue
        idx.append([len(v) + j for j in range(seg)]); w = min(1, max(0, (y - od) / .08)) * min(1, max(0, (do - y) / .08)); w = w * w * (3 - 2 * w)
        for j in range(seg): a = j / seg * PI2; c = max(0, (math.cos(a * n) - (1 - 2 * szer)) / (2 * szer)); q = r - gl * w * math.sqrt(c); v.append((q * math.sin(a), y, q * math.cos(a)))
    for a, b in zip(idx, idx[1:]):
        for j in range(seg):
            q = [a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]]; q = [x for i, x in enumerate(q) if x != q[i - 1]]
            if len(q) > 2: f.append(q)
    return S(v, f, None, 40)


def przekroj(w, d, e=2.6, n=36):
    """Zaokrąglony prostokąt (superelipsa) jako lista [x, y]"""
    p = lambda c: math.copysign(abs(c) ** (2 / e), c); return np.array([(w / 2 * p(math.cos(i / n * PI2)), d / 2 * p(math.sin(i / n * PI2))) for i in range(n)])


def lina(P, przekroje, up=(0, 0, 1), kat=50):
    """Bryła rozpięta na przekrojach ustawionych wzdłuż punktów P; up wyznacza kierunek osi y przekroju"""
    P = np.asarray(P, float); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; up = np.array(up, float); v = []; m = len(przekroje[0])
    for p, t, q in zip(P, T_, przekroje): y = up - t * (up @ t); y /= np.linalg.norm(y); x = np.cross(y, t); v += [p + x * a + y * b for a, b in q]
    n = len(P); f = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(m)] + [tuple(reversed(range(m))), tuple(range(n * m - m, n * m))]; return S(v, f, None, kat)


def napis(t, wys=.1, gr=.006, font=None, szer=None):
    """Tekst jako bryła w płaszczyźnie xy, wyśrodkowany, przód na +z"""
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = wys * 1.42; c.extrude = gr / 2; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 2 if wys > .055 else 1; c.space_character = 1.06
    if font: c.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new('t', c); me = o.to_mesh(); s = S([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons], None, 20); o.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.curves.remove(c); s.v[:, 2] += gr / 2
    if szer: s.v[:, 0] *= szer / np.ptp(s.v[:, 0])
    return s


def sruba(r=.05, typ='krzyz', mat='steel', h=None):
    """Łeb śruby nad płaszczyzną y=0, oś +y. typ: krzyz, plaska, imbus, szesc"""
    h = h or r * .6; m = Model()
    if typ == 'szesc': return m.d(mat, fazuj(cyl(r * 1.1, h, None, 6), r * .1, 2), T(0, h / 2, 0)).d(mat, lathe([[0, 0], [r * .8, 0], [r * .72, h * .06], [0, h * .06]]), T(0, h, 0))
    n = 18; k = [(r * math.cos(i / n * PI2), r * math.sin(i / n * PI2)) for i in range(n)]; a, b = r * .13, r * .62
    if typ == 'krzyz': H = [(a, a), (a, b), (-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a), (-a, -b), (a, -b), (a, -a), (b, -a), (b, a)]
    elif typ == 'imbus': H = [(r * .48 * math.cos(i / 6 * PI2), r * .48 * math.sin(i / 6 * PI2)) for i in range(6)]
    else: H = [(r * .9, a), (-r * .9, a), (-r * .9, -a), (r * .9, -a)]
    m.d(mat, extr(k, h, {'bevel': h * .2, 'holes': [{'p': H}]}), R('x', -90), T(0, h / 2, 0)); return m.d('czern', cyl(r * .9, h * .1, None, 12), T(0, h * .1, 0))


def spaw(P, r=.03, krok=.6, z=1):
    """Lico spoiny: zachodzące na siebie łuski"""
    L = krzywa(P, krok=r * krok); D = np.gradient(L, axis=0); g = []
    for i, (p, t) in enumerate(zip(L, D)): k = 1 + .12 * math.sin(i * 2.3 + z); s = lathe([[0, -.35], [.8, -.2], [1, .1], [0, .35]], 7); g.append(s.skaluj(r * k).m(wzdluz(p, p + t)))
    return polacz(g)


def zageszcz(g, krok):
    """Dzieli długie krawędzie, żeby dało się wygiąć bryłę"""
    bm = B._do_bmesh(g); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(7):
        e = [x for x in bm.edges if x.calc_length() > krok]
        if not e: break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    o = B._z_bmesh(bm); return S(o.v, o.f, None, g.kat)


def gnij(g, f): r = S(np.array([f(*p) for p in g.v]), g.f, g.uv, g.kat); r.mf = getattr(g, 'mf', None); return r


def _ico(n):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1); bm.verts.index_update(); v = [x.co[:] for x in bm.verts]; f = [[x.index for x in q.verts] for q in bm.faces]; bm.free(); return v, f


def babelki(rng, P, ile_, r=(.02, .09), rozrzut=.05):
    """Piana: grona kulek o różnej wielkości wokół punktów P"""
    g = []; I = {k: _ico(k) for k in (1, 2, 3)}
    for _ in range(ile_): p = P[rng.integers(len(P))] + rng.normal(0, rozrzut, 3); q = r[0] + (r[1] - r[0]) * rng.random() ** 2.5; g.append(B.Siatka(*I[3 if q > .08 else 2 if q > .03 else 1]).skaluj(q).przesun(*p))
    o = polacz(g); return S(o.v, o.f, None, 80)


# ---------------------------------------------------------------- zapis i podgląd
def material(k):
    m = bpy.data.materials.get(k)
    if m: return m
    if k.startswith('decal'):
        m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; p = [q for q in sorted(os.listdir(CEL)) if q.endswith(f'_{k}.png')] if os.path.isdir(CEL) else []; b.inputs['Roughness'].default_value = .6
        if p: t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(CEL + '/' + p[0], check_existing=True); nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[1], b.inputs['Alpha'])
        return m
    if k in WLASNE:
        from materialy import rgb
        c, met, ro = WLASNE[k]; m = bpy.data.materials.new(k); m.use_nodes = True; I = m.node_tree.nodes['Principled BSDF'].inputs; I['Base Color'].default_value = [*rgb(c), 1]; I['Metallic'].default_value = met; I['Roughness'].default_value = ro; return m
    from materialy import material as mm
    return mm(k)


def _narozne(g):
    """Rozdziela bryłę na wierzchołki, ściany, normalne narożników i numery ścian źródłowych"""
    bm = bmesh.new(); V = [bm.verts.new(p) for p in g.v]; lay = bm.faces.layers.int.new('nr')
    for i, q in enumerate(g.f):
        try: f = bm.faces.new([V[j] for j in q]); f[lay] = i; f.smooth = True
        except ValueError: pass
    if not g.uv: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    bm.normal_update()
    for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) <= math.radians(g.kat)
    t = bpy.data.meshes.new('t'); bm.to_mesh(t); bm.free(); t = wazone(t); v = np.zeros(len(t.vertices) * 3); t.vertices.foreach_get('co', v); f = [p.vertices[:] for p in t.polygons]; cn = np.zeros(len(t.loops) * 3); t.corner_normals.foreach_get('vector', cn); nr = np.zeros(len(t.polygons), int); t.attributes['nr'].data.foreach_get('value', nr); bpy.data.meshes.remove(t); return v.reshape(-1, 3), f, cn.reshape(-1, 3), nr


def zloz(nazwa, model):
    """Jedna siatka z normalnymi policzonymi osobno dla każdej bryły, więc przenikające się części mają ostre styki"""
    V, F, N, MI, UV, mats, n0 = [], [], [], [], [], [], 0
    for mat, g in model.b:
        n = getattr(g, 'n', None); mf = getattr(g, 'mf', None); uv = g.uv
        if n is None: v, f, cn, nr = _narozne(g); mf = [mf[i] for i in nr] if mf else None; uv = [uv[i] for i in nr] if uv else None
        else:
            v, f, byly, zo = g.v, [], set(), []
            for i, q in enumerate(g.f):  # bez ścian zapadniętych i powtórzonych
                k = frozenset(int(j) for j in q)
                if len(k) == len(q) and k not in byly: byly.add(k); f.append(q); zo.append(i)
            mf = [mf[i] for i in zo] if mf else None; cn = n[[i for q in f for i in q]]
        for q in dict.fromkeys(mf or [mat]):
            if q not in mats: mats.append(q)
        MI += [mats.index(q) for q in mf] if mf else [mats.index(mat)] * len(f); V.append(v); F += [tuple(int(i) + n0 for i in q) for q in f]; n0 += len(v); N.append(cn); UV += [u for q in uv for u in q] if uv else [None] * sum(len(q) for q in f)
    v = np.concatenate(V) * SK; v = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1); cn = np.concatenate(N); cn = np.stack([cn[:, 0], -cn[:, 2], cn[:, 1]], 1); me = bpy.data.meshes.new(nazwa); me.from_pydata(v.tolist(), [], F); me.update()
    assert len(me.loops) == len(cn) == len(UV), (nazwa, len(me.loops), len(cn), len(UV))
    for m in mats: me.materials.append(material(m))
    me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', [True] * len(F)); lay = me.uv_layers.new(name='UVMap'); ls = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', ls); co = v[ls] * 5; fn = np.zeros(len(F) * 3); me.polygons.foreach_get('normal', fn); ax = np.repeat(np.abs(fn.reshape(-1, 3)).argmax(1), [len(q) for q in F]); uv = np.stack([np.where(ax == 0, co[:, 1], co[:, 0]), np.where(ax == 2, co[:, 1], co[:, 2])], 1)
    for i, u in enumerate(UV):
        if u is not None: uv[i] = u
    lay.data.foreach_set('uv', uv.ravel()); me.normals_split_custom_set(cn.tolist()); return me


def zapisz(nazwa, model):
    """Eksport jednej siatki do GLB; zwraca (obiekt, trójkąty, bajty)"""
    os.makedirs(CEL, exist_ok=True); me = zloz(nazwa, model); ob = bpy.data.objects.new(nazwa, me); bpy.context.scene.collection.objects.link(ob); bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); p = f'{CEL}/{nazwa}.glb'
    bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_materials='EXPORT', export_image_format='NONE', export_animations=False, export_tangents=False); me.calc_loop_triangles(); return ob, len(me.loop_triangles), os.path.getsize(p)


def zdjecie(ob, plik, kat=(-.5, .45), rozmiar=420, probki=24, zblizenie=1.0, cel=None, podloga=True, tlo=.3, sila=1.0):
    """Render jednego obiektu na ciemnym blacie; kat: (obrót, pochylenie) kamery w radianach"""
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c_ = s.cycles; c_.samples = probki; c_.use_denoising = True; c_.device = 'CPU'; c_.max_bounces = 6; c_.sample_clamp_indirect = 4; s.render.threads_mode = 'FIXED'; s.render.threads = 2; s.render.resolution_x = s.render.resolution_y = rozmiar; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    for o in [o for o in bpy.data.objects if o.name.startswith('_')]: bpy.data.objects.remove(o)
    for o in s.collection.objects: o.hide_render = o is not ob
    if not s.world or not s.world.name.startswith('_w'): w = s.world = bpy.data.worlds.new('_w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.32, .36, .45, 1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value = tlo
    v = np.zeros(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); lo, hi = v.min(0), v.max(0); c = Vector((cel[0] * SK, -cel[2] * SK, cel[1] * SK)) if cel else Vector((lo + hi) / 2); r = float(np.linalg.norm(hi - lo)) / 2; y, x = kat; Q = Matrix.Rotation(y, 4, 'Z') @ Matrix.Rotation(math.pi / 2 - x, 4, 'X'); cam = bpy.data.objects.new('_k', bpy.data.cameras.new('k')); cam.data.lens = 75 * zblizenie; cam.data.clip_start = .001; cam.matrix_world = Matrix.Translation(c) @ Q @ Matrix.Translation((0, 0, 4.0 * r)); s.collection.objects.link(cam); s.camera = cam
    for i, (p, w, k, z) in enumerate((((-1.7, 1.8, 1.0), 1.0, (1, .86, .68), 1.6), ((2.2, .7, .6), .5, (.6, .76, 1), 1.4), ((.3, 1.3, -2.0), .8, (1, .93, .85), 2.2))):
        l = bpy.data.lights.new('_l', 'AREA'); l.energy = 230 * w * r * r * sila; l.size = r * z; l.color = k; o = bpy.data.objects.new(f'_l{i}', l); q = c + (Q.to_3x3() @ Vector(p)) * r * 1.7; q[2] = max(q[2], lo[2] + r * .8); o.location = q; o.rotation_euler = (c - q).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o)
    if podloga:
        me = bpy.data.meshes.new('_p'); q = r * 40; me.from_pydata([(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.get('_blat')
        if not m: m = bpy.data.materials.new('_blat'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.07, .055, .045, 1); b.inputs['Roughness'].default_value = .55
        me.materials.append(m); o = bpy.data.objects.new('_p', me); o.location = (0, 0, lo[2] - .0004); s.collection.objects.link(o)
    s.render.filepath = os.path.abspath(plik); s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- bryły z obrysów i graniastosłupy (pole)
def wiel(P, gr, rr=.02, z=0.0):
    """Wielokąt P w płaszczyźnie xy, pogrubiony w z do grubości gr (liczba albo f(X, Y)), krawędzie zaokrąglone rr"""
    P = np.array(P, float); lo, hi = P.min(0), P.max(0); G = gr if callable(gr) else (lambda X, Y: gr); gm = .6 if callable(gr) else gr
    def f(X, Y, Z):
        d = np.full(np.broadcast_shapes(X.shape, Y.shape), 1e9); s = np.ones(d.shape); n = len(P)
        for i in range(n):
            a, b = P[i], P[i - 1]; ex, ey = b - a; wx, wy = X - a[0], Y - a[1]; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-12), 0, 1); d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2); c1, c2, c3 = Y >= a[1], Y < b[1], ex * wy > ey * wx; s = np.where((c1 & c2 & c3) | ~(c1 | c2 | c3), -s, s)
        u = s * np.sqrt(d) + rr; w = np.abs(Z - z) - G(X, Y) / 2 + rr; return np.sqrt(np.maximum(u, 0) ** 2 + np.maximum(w, 0) ** 2) + np.minimum(np.maximum(u, w), 0) - rr
    return f, ((lo[0], lo[1], z - gm / 2), (hi[0], hi[1], z + gm / 2))


def gran(a, b, r, n=6, rot=0.0):
    """Graniastosłup n-kątny (r = promień wpisany) od a do b, tylko osie x, y, z"""
    a, b = np.array(a, float), np.array(b, float); k = int(np.argmax(np.abs(b - a))); i, j = [(1, 2), (2, 0), (0, 1)][k]; c, h = (a[k] + b[k]) / 2, abs(b[k] - a[k]) / 2; m = np.full(3, r * 1.42)
    def f(X, Y, Z):
        p = [X, Y, Z]; u, v = p[i] - a[i], p[j] - a[j]; d = np.abs(p[k] - c) - h
        for q in range(n): t = rot + q / n * PI2; d = np.maximum(d, u * math.cos(t) + v * math.sin(t) - r)
        return d
    return f, (np.minimum(a, b) - m, np.maximum(a, b) + m)


def rowek(P, f, szer=.006, gl=.012):
    """Szew połówek obudowy: płytki rowek tam, gdzie |f(X, Y, Z)| < szer"""
    P.d = np.maximum(P.d, -np.maximum(np.abs(f(*P.siatka_osi())) - szer, -P.d - gl)).astype('f4'); return P


def nakladka(P, f, wyp=.012, k=.02):
    """Druga warstwa na odlewie (guma na rękojeści): powierzchnia P odsunięta o wyp i przycięta polem f"""
    Q = Pole(P.lo, P.lo + (np.array(P.nn) - 1) * P.h, P.h); Q.d = (P.d - wyp).astype('f4'); d = f(*P.siatka_osi()); a = Q.d; Q.d = (np.maximum(a, d) + np.maximum(k - np.abs(a - d), 0) ** 2 / (4 * k)).astype('f4'); return Q


def luk(c, r, a0, a1, n=12): return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def przewod(P, r=.03, krok=.07, n=9):
    """Kabel: rzadsza siatka niż tube, z zaślepionymi końcami"""
    g = przeciagnij(krzywa(P, krok=krok), kolo(r, n)); return S(g.v, g.f, None, 60)


def gwint(r0, r1, p, dl):
    """Gwint z pierścieni wzdłuż y, środek w zerze"""
    n = int(dl / p); return lathe([[0, -dl / 2], *[q for i in range(n) for q in ([r0, (i + .1) * p - dl / 2], [r1, (i + .5) * p - dl / 2])], [r0, dl / 2], [0, dl / 2]], None, 0)


def pierscien(R, r, n=12, m=5): a = np.arange(n) / n * PI2; g = przeciagnij(np.stack([R * np.cos(np.r_[a, 0]), R * np.sin(np.r_[a, 0]), np.zeros(n + 1)], 1), kolo(r, m), True); return S(g.v, g.f, None, 100)


def kulka(a, b=None, c=None, n=2): return S(*_ico(n), None, 180).skaluj(a, a if b is None else b, a if c is None else c)


# Barwy, których nie ma w materialy.json; import czyta je z GLB: kolor, metaliczność, szorstkość
WLASNE = {'n_gabka': ('#d9a63a', 0, .95), 'n_zmywak': ('#2f5a34', 0, .95), 'n_flanela': ('#c98a3c', 0, .95), 'n_piana': ('#eef0ee', 0, .35), 'n_karton': ('#8a6a44', 0, .9), 'n_lisc': ('#466b33', 0, .5), 'n_lisc_jasny': ('#86a544', 0, .45), 'n_lisc_suchy': ('#7a5a2c', 0, .8), 'n_siersc': ('#5e4a38', 0, .75), 'n_siersc_ciemna': ('#1d1815', 0, .7), 'n_siersc_jasna': ('#a08463', 0, .8), 'n_siersc_biala': ('#d3c6b2', 0, .85), 'n_nos': ('#8f5650', 0, .45)}


def tkanina(w, d, n, przeszkody, klatki=70, wys=1.0, obrot=0.0, grub=.014, sztyw=.6, tasuj=0.0, ziarno=1, przypnij=None):
    """Kawałek materiału opuszczony na przeszkody (lista Siatek w układzie przepisu) i podłogę y=0; zwraca dwustronną siatkę"""
    s = bpy.context.scene; rng = np.random.default_rng(ziarno); v = [((i / n - .5) * w, (j / n - .5) * d, 0) for j in range(n + 1) for i in range(n + 1)]; v = np.array(v); c, q = math.cos(obrot), math.sin(obrot); v = np.stack([v[:, 0] * c - v[:, 1] * q, v[:, 0] * q + v[:, 1] * c, wys + tasuj * (B.szum(np.c_[v[:, :2], v[:, :1] * 0], 2.1, ziarno) - .5) + rng.normal(0, .002, len(v))], 1); f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    def ob(nz, v, f): me = bpy.data.meshes.new(nz); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(int(i) for i in q) for q in f]); me.update(); o = bpy.data.objects.new(nz, me); s.collection.objects.link(o); return o
    K_ = [ob('_f', [(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [(0, 1, 2, 3)])] + [ob('_x', np.stack([g.v[:, 0], -g.v[:, 2], g.v[:, 1]], 1), g.f) for g in przeszkody]
    for o in K_: o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = .02; o.collision.cloth_friction = 12
    t = ob('_t', v, f); m = t.modifiers.new('c', 'CLOTH'); z = m.settings; z.quality = 6; z.mass = .25; z.tension_stiffness = z.compression_stiffness = 12; z.shear_stiffness = 4; z.bending_stiffness = sztyw; z.air_damping = 1.2; k = m.collision_settings; k.use_self_collision = True; k.self_distance_min = .02; k.distance_min = .015; m.point_cache.frame_end = klatki + 5
    if przypnij: g = t.vertex_groups.new(name='p'); [g.add([i], 1.0, 'ADD') for i, p in enumerate(v) if przypnij(*p)]; z.vertex_group_mass = 'p'
    for i in range(1, klatki): s.frame_set(i)
    e = t.evaluated_get(bpy.context.evaluated_depsgraph_get()); a = np.array([p.co[:] for p in e.data.vertices]); s.frame_set(1)
    for o in [t] + K_: bpy.data.objects.remove(o)
    v = np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); f = np.array(f); fn = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]]); vn = np.zeros_like(v); [np.add.at(vn, f[:, i], fn) for i in range(4)]; vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-12; N = len(v); r = [i for i in range(n)] + [n + j * (n + 1) for j in range(n)] + [n * (n + 1) + n - i for i in range(n)] + [(n - j) * (n + 1) for j in range(n)]; L = len(r)
    g = S(np.concatenate([v + vn * grub / 2, v - vn * grub / 2]), [tuple(q) for q in f] + [tuple(q[::-1] + N) for q in f] + [(r[i], r[i] + N, r[(i + 1) % L] + N, r[(i + 1) % L]) for i in range(L)], None, 75); g.v[:, 1] -= g.v[:, 1].min(); g.rab = [g.v[i] for i in r]; return g
