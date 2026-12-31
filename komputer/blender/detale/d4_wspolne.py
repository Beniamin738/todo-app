"""Bryły wspólne dla radia, aparatu, maszyny, kłódki, zapalniczki i tasownicy (układ przepisu: y w górę, 1 = 10 cm)"""
import math
import numpy as np
import bpy, bmesh
import bryly as B
from bryly import *
from mathutils import Matrix, Vector

def T(x=0, y=0, z=0): return Matrix.Translation((x, y, z))
def O(os, st): return Matrix.Rotation(math.radians(st), 4, os.upper())
def S(x, y=None, z=None): return Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))
YZ = O('x', 90)   # bryła obrotowa: oś y -> z (przód)
YX = O('z', -90)  # oś y -> x


def modyf(s, fn):
    """Zmienia promień bryły obrotowej: fn(kąt, y, r) -> r"""
    x, y, z = s.v.T; r = np.hypot(x, z); a = np.arctan2(x, z); q = fn(a, y, r); k = np.where(r > 1e-6, q / np.maximum(r, 1e-6), 1); return Siatka(np.stack([x * k, y, z * k], 1), s.f, None, s.kat)


def karby(profil, n, d, od=None, do=None, prog=.8, faza=.006, ostre=0):
    """Bryła obrotowa z n prostymi rowkami o głębokości d na odcinku od..do i promieniu > prog*R"""
    R = max(q[0] for q in profil); k = 4 if n * 4 >= ile(R) else 4 * math.ceil(ile(R) / n / 4); s = lathe(profil, n * k if n * k > 8 else 12, faza); ys = [q[1] for q in profil]; od = min(ys) - 1 if od is None else od; do = max(ys) + 1 if do is None else do

    def f(a, y, r):
        p = np.abs((a / PI2 * n) % 1 - .5) * 2; p = p if ostre else np.clip(p * 2 - 1, 0, 1); return np.where((r > prog * R) & (y > od) & (y < do), r - d * p, r)
    return modyf(s, f)


def krata(R, h, n, d, wiersze=None, faza=.0):
    """Walec z radełkiem w romby (n rombów na obwodzie)"""
    pz = PI2 * R / n; w = wiersze or max(2, int(round(h / pz))); k = w * 4; ys = np.linspace(-h / 2, h / 2, k + 1); s = lathe([[0, -h / 2], *[[R, y] for y in ys], [0, h / 2]], max(n * 4, 12), .0001)

    def f(a, y, r):
        u = a / PI2 * n; v = (y / h + .5) * w; t = lambda q: 1 - np.abs((q % 1) - .5) * 2; g = np.maximum(t(u + v), t(u - v)); br = np.clip((h / 2 - np.abs(y)) / max(1e-6, h / k), 0, 1); return np.where(r > R * .9, r - d * np.where(br > .5, g, .8), r)
    return modyf(s, f)


def sruba(r, kat=0, mat='steel', h=None):
    """Łeb wkrętu z prawdziwym nacięciem, oś z, spód w zerze. Zwraca [(materiał, siatka)]"""
    h = h or r * .72; w = r * .13; n = 14; a0 = math.asin(w / r); P = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(a0, math.pi - a0, n)]; g = extr(P, h * .62, {'bevel': r * .12}).przesun(0, 0, h * .69); g.v[:, 2] -= (np.hypot(g.v[:, 0], g.v[:, 1]) / r) ** 2 * h * .1 * (g.v[:, 2] > h * .8)
    M = O('z', kat); return [(mat, polacz([g, g.obroc('z', math.pi), lathe([[r * .7, -.004], [r, 0], [r, h * .45], [0, h * .45]]).m(YZ)]).m(M)), ('czern', box(r * 1.86, w * 1.9, h * .06, .0005).przesun(0, 0, h * .47).m(M))]


def wkrety(P, pomin=()):
    """Zamienia łby z czarną kreską na wkręty z nacięciem"""
    for id, c in P.c.items():
        if 'fix' in c.d or id in pomin: continue
        q = c.d['bryly']; M = [np.array(x['m']).reshape(4, 4).T for x in q]; zle, nowe = set(), []
        for i, x in enumerate(q):
            if x['f'] != 'box' or x['mat'] != 'czern' or abs(x['a'][0] / x['a'][1] - 6.615) > .03: continue
            r = x['a'][0] / 1.72; k = [j for j, y in enumerate(q) if y['f'] == 'lathe' and j not in zle and len(y['a'][0]) == 5 and abs(y['a'][0][1][0] - r) < 1e-4 and np.linalg.norm(M[j][:3, 3] - M[i][:3, 3]) < r * 1.2]
            if not k: continue
            j = k[0]; zle |= {i, j}; ob = M[i][:3, :3]; R = np.eye(4); R[:3, :3] = ob; R[:3, 3] = M[j][:3, 3]; nowe += [(m, g.m(R)) for m, g in sruba(r, 0, q[j]['mat'])]
        c.b = [b for i, b in enumerate(c.b) if i not in zle]
        for m, g in nowe: c.dodaj(m, g, nazwa='wkret')


def napis(t, wys, gl=.01, faza=0, gest=3):
    """Wypukłe litery, środek w zerze, przodem do +z; spód w z = 0"""
    cu = bpy.data.curves.new('n', 'FONT'); cu.body = t; cu.size = wys * 1.38; cu.extrude = gl / 2 - faza; cu.bevel_depth = faza; cu.bevel_resolution = 0; cu.resolution_u = gest; cu.align_x = 'CENTER'; cu.fill_mode = 'BOTH'; ob = bpy.data.objects.new('n', cu); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.update(); me = ob.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); ob.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); s = B._z_bmesh(bm); a, b = s.v.min(0), s.v.max(0); return s.przesun(-(a[0] + b[0]) / 2, -wys / 2, gl / 2)


def napis_kolo(slowa, R, wys, gl=.01, na_zewnatrz=True, gest=2):
    """[(tekst, kąt od góry zgodnie z zegarem w stopniach)] na okręgu w płaszczyźnie xy"""
    o = []
    for t, a in slowa:
        g = napis(t, wys, gl, gest=gest); o.append((g if na_zewnatrz else g.obroc('z', math.pi)).przesun(0, R).obroc('z', -math.radians(a)))
    return polacz(o)


def napis_luk(t, R, wys, gl=.01, a0=0, odstep=1.0, gest=2):
    """Napis po łuku, środek pod kątem a0 od góry (zegarowo)"""
    sz = [.36 if c in ' .:,1' else .62 if c not in 'MW' else .8 for c in t]; d = [wys * s * 1.25 * odstep / R for s in sz]; a = -sum(d) / 2; o = []
    for c, w in zip(t, d):
        if c != ' ': o.append((c, a0 + math.degrees(a + w / 2)))
        a += w
    return napis_kolo(o, R, wys, gl, gest=gest)


def faktura(w, h, nx, ny, f, spod=-.01, maska=None):
    """Płat z rzeźbą z = f(x, y), brzegi opuszczone do spod. maska(x, y) -> bool wycina oczka siatki"""
    x, y = np.meshgrid(np.linspace(-w / 2, w / 2, nx + 1), np.linspace(-h / 2, h / 2, ny + 1)); z = f(x, y); v = np.stack([x, y, z], -1).reshape(-1, 3); i = np.arange(ny)[:, None] * (nx + 1) + np.arange(nx)[None]; q = np.stack([i, i + 1, i + nx + 2, i + nx + 1], -1).reshape(-1, 4)
    if maska is not None: c = v[q].mean(1); q = q[maska(c[:, 0], c[:, 1])]
    e = np.concatenate([q[:, [k, (k + 1) % 4]] for k in range(4)]); s = {tuple(p) for p in e.tolist()}; br = [(a, b) for a, b in s if (b, a) not in s]; m = {}; vv = v.tolist(); fs = q.tolist()
    for a, b in br:
        for p in (a, b):
            if p not in m: m[p] = len(vv); vv.append([v[p][0], v[p][1], spod])
        fs.append([a, m[a], m[b], b])
    uz = sorted({i for q in fs for i in q}); nr = {a: b for b, a in enumerate(uz)}; return Siatka([vv[i] for i in uz], [[nr[i] for i in q] for q in fs])


def skora(x, y, sk=.05, gl=.006, z=0.):
    """Ziarno okleiny: wypukłe komórki"""
    p, q = x / sk + z, y / sk; i, j = np.floor(p), np.floor(q); d1 = np.full(x.shape, 9.); d2 = d1.copy()
    h = lambda a, b, c: np.modf(np.abs(np.sin(a * 127.1 + b * 311.7 + c) * 43758.5453))[0]
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            d = np.hypot(i + a + h(i + a, j + b, 1.) - p, j + b + h(i + a, j + b, 7.) - q); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    return gl * np.clip((d2 - d1) * 2.2, 0, 1) ** .6


def prost(w, h, r, n=5, x=0, y=0):
    """Obrys prostokąta z zaokrąglonymi rogami"""
    r = min(r, w / 2 - 1e-4, h / 2 - 1e-4); o = []
    for sx, sy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1): t = math.radians(a + 90 * i / n); o.append((x + sx * (w / 2 - r) + r * math.cos(t), y + sy * (h / 2 - r) + r * math.sin(t)))
    return o


def okrag(x, y, r, n=None): n = n or ile(r); return [(x + r * math.cos(i / n * PI2), y + r * math.sin(i / n * PI2)) for i in range(n)]


def odsun(P, d):
    """Obrys odsunięty na zewnątrz o d (ujemne: do środka)"""
    q = np.array(P, float)
    if np.hypot(*(q[0] - q[-1])) < 1e-5: q = q[:-1]
    a, b = q - np.roll(q, 1, 0), np.roll(q, -1, 0) - q; a /= np.linalg.norm(a, axis=1)[:, None] + 1e-12; b /= np.linalg.norm(b, axis=1)[:, None] + 1e-12; t = a + b; t /= np.linalg.norm(t, axis=1)[:, None] + 1e-12; n = np.stack([t[:, 1], -t[:, 0]], 1); pole = np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]); k = 1 / np.maximum(.5, np.sum(n * np.stack([a[:, 1], -a[:, 0]], 1), 1)); return (q + n * (d * k)[:, None] * (1 if pole > 0 else -1)).tolist()


def listwa(P, przekroj, zam=True):
    """Przekrój [(na zewnątrz, z)] poprowadzony po zamkniętym obrysie w xy"""
    P = [tuple(p[:2]) for p in P]
    if math.dist(P[0], P[-1]) < 1e-5: P = P[:-1]
    w = [odsun(P, d) for d, _ in przekroj]; n, m = len(P), len(przekroj); v = [(w[j][i][0], w[j][i][1], przekroj[j][1]) for i in range(n) for j in range(m)]; f = [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)]; return napraw(Siatka(v, f))


def drut(pts, r=.017, mat='w_czerwony', goly=.05):
    """Przewód w izolacji z ocynowanymi końcami. Zwraca [(materiał, siatka)]"""
    L = krzywa(pts, False, max(.018, r * .8)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; w = (d > goly) & (d < d[-1] - goly); return [(mat, przeciagnij(L[w], kolo(r, 10))), ('olow', przeciagnij(L, kolo(r * .5, 7)))]


def przytnij(s, os, od=None, do=None):
    """Obcina bryłę płaszczyznami prostopadłymi do osi i zamyka przekrój"""
    bm = B._do_bmesh(s); k = 'xyz'.index(os)
    for g, zn in ((do, 1), (od, -1)):
        if g is None: continue
        n = [0, 0, 0]; n[k] = zn; c = [0, 0, 0]; c[k] = g; r = bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=c, plane_no=n, clear_outer=True); e = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
        if e: bmesh.ops.holes_fill(bm, edges=e)
    return B._z_bmesh(bm, s.kat)


def dodaj(c, lista, *M):
    for m, g in lista: c.dodaj(m, g, *M)
    return c


def napis_walec(t, R, wys, gl=.006, kat=0, y=0, gest=2):
    """Napis owinięty na walcu o osi y, środek pod kątem kat (stopnie, 0 = +z)"""
    g = napis(t, wys, gl, gest=gest); a = g.v[:, 0] / R + math.radians(kat); r = R + g.v[:, 2] - .001; return Siatka(np.stack([r * np.sin(a), g.v[:, 1] + y, r * np.cos(a)], 1), g.f)


def soczewka(R, prz, tyl, gr, n=9):
    """Soczewka o osi y: strzałki krzywizny z przodu (góra) i z tyłu, grubość na brzegu gr"""
    k = np.linspace(0, 1, n); return lathe([[R * t, -gr / 2 - tyl * (1 - t * t)] for t in k] + [[R * t, gr / 2 + prz * (1 - t * t)] for t in k[::-1]], faza=.0005)


def zaokr(P, R, n=5):
    """Wielobok z łukami w narożnikach, R: promień wspólny albo lista"""
    k = len(P); o = []
    for i in range(k):
        r = R[i] if isinstance(R, (list, tuple)) else R; a, b, c = (np.array(P[(i + q) % k], float) for q in (-1, 0, 1)); u, w = a - b, c - b; lu, lw = np.hypot(*u), np.hypot(*w); r = min(r, lu * .45, lw * .45)
        if r < 1e-5: o.append(tuple(b)); continue
        A, C = b + u / lu * r, b + w / lw * r; o += [tuple((1 - t) ** 2 * A + 2 * t * (1 - t) * b + t * t * C) for t in np.linspace(0, 1, n + 1)]
    return o


def _uprosc(P, tol):
    """Douglas-Peucker na zamkniętym obrysie"""
    p = np.array(P, float); n = len(p); zost = np.zeros(n + 1, bool); zost[[0, n // 2, n]] = True; q = np.vstack([p, p[:1]]); st = [(0, n // 2), (n // 2, n)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        d = q[b] - q[a]; l = np.hypot(*d) + 1e-12; w = q[a + 1:b] - q[a]; e = np.abs(w[:, 0] * d[1] - w[:, 1] * d[0]) / l; i = int(np.argmax(e))
        if e[i] > tol: zost[a + 1 + i] = True; st += [(a, a + 1 + i), (a + 1 + i, b)]
    return [tuple(x) for x in p[zost[:n]]]


class lekko:
    """Na czas budowy przedmiotu: mniej odcinków na małych kołach i zębach, bryły z przepisu zbudowane na nowo"""
    def __init__(s, P, q=.8, tol=.0014): s.P, s.q, s.tol = P, q, tol

    def __enter__(s):
        s.stare = B.JAKOSC, B.zarys, B._zaokraglij_profil; B.JAKOSC = s.q; z, f = s.stare[1:]

        def zarys(*a): o, ri, rp = z(*a); return _uprosc(o, s.tol), ri, rp

        def profil(p, r=.012):
            if r > .0065: return f(p, r)
            p = [np.array(q[:2], float) for q in p]; p = [q for i, q in enumerate(p) if not i or np.hypot(*(q - p[i - 1])) > 1e-6]; o = [p[0]]
            for a, b, c in zip(p, p[1:], p[2:]):
                u, w = a - b, c - b; lu, lw = np.hypot(*u), np.hypot(*w)
                if np.dot(u, w) / (lu * lw) < -.883 or r < .0008: o.append(b); continue
                o += [b + u / lu * min(r, lu * .3), b + w / lw * min(r, lw * .3)]
            return o + p[-1:]
        B.zarys, B._zaokraglij_profil = zarys, profil
        for c in s.P.c.values():
            if 'fix' not in c.d: c.b = [[q['mat'], B.z_przepisu(q['f'], q['a']).m(np.array(q['m']).reshape(4, 4).T), q['f']] for q in c.d['bryly']]

    def __exit__(s, *a): B.JAKOSC, B.zarys, B._zaokraglij_profil = s.stare
