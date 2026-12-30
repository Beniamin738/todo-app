"""Wspólne bryły dla detali: reka, dron, holo, scyzoryk, bagnet, katana. Układ przepisu: y w górę, 1 = 10 cm"""
import math
import numpy as np
import bpy, bmesh
import bryly as B
from mathutils import Matrix
PI = math.pi
T = lambda x=0, y=0, z=0: Matrix.Translation((x, y, z))
R = lambda os, k: Matrix.Rotation(k, 4, os.upper())
S = lambda x, y=None, z=None: Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))
NAX, NAZ, NAY = R('z', -PI / 2), R('x', PI / 2), Matrix.Identity(4)  # oś y bryły obrotowej -> x, z, y


def loft(sek, zam=(1, 1), obwod=True, kat=35):
    """Powierzchnia przez kolejne przekroje (n, m, 3). zam: denka na końcach"""
    s = np.asarray(sek, float); n, m = s.shape[:2]; M = m if obwod else m - 1
    f = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(M)]
    if zam[0]: f.append(tuple(reversed(range(m))))
    if zam[1]: f.append(tuple(range(n * m - m, n * m)))
    return B.napraw(B.Siatka(s.reshape(-1, 3), _czyste(f, s.reshape(-1, 3)), None, kat)) if obwod else B.Siatka(s.reshape(-1, 3), _czyste(f, s.reshape(-1, 3)), None, kat)


def _czyste(f, v):
    """Usuwa zdegenerowane narożniki"""
    k = {}; w = [k.setdefault(tuple(np.round(p, 6)), i) for i, p in enumerate(v)]; o = []
    for q in f:
        q = [w[i] for i in q]; q = [x for i, x in enumerate(q) if x != q[i - 1]]
        if len(set(q)) > 2: o.append(tuple(q))
    return o


def pasy(sek, mat, zam=(1, 1)):
    """Loft pocięty na materiały. mat(i, j) -> nazwa dla płatka między przekrojem i, i+1 a kolumną j, j+1. Zwraca {materiał: Siatka}"""
    s = np.asarray(sek, float); n, m = s.shape[:2]; v = s.reshape(-1, 3); g = B.napraw(B.Siatka(v, _czyste([(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(m)], v)))
    # kierunek ścian sprawdzany objętością
    f = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(m)]; mt = [mat(i, j) for i in range(n - 1) for j in range(m)]
    if zam[0]: f.append(tuple(reversed(range(m)))); mt.append(mat(0, 0))
    if zam[1]: f.append(tuple(range(n * m - m, n * m))); mt.append(mat(n - 2, 0))
    vol = sum(np.dot(v[q[0]], np.cross(v[q[a]], v[q[a + 1]])) for q in f for a in range(1, len(q) - 1)); o = {}
    for q, k in zip(f, mt): o.setdefault(k, []).append(q if vol > 0 else q[::-1])
    return {k: _zwarta(B.Siatka(v, _czyste(q, v))) for k, q in o.items()}


def _zwarta(s):
    u = sorted({i for q in s.f for i in q}); k = {a: b for b, a in enumerate(u)}; return B.Siatka(s.v[u], [tuple(k[i] for i in q) for q in s.f], None, s.kat)


def elipsa(a, b, k=2.0, n=40, a0=0):
    """Superelipsa: k=2 zwykła, k=4 prawie prostokąt"""
    o = []
    for i in range(n): t = a0 + i / n * 2 * PI; c, s = math.cos(t), math.sin(t); o.append((a * math.copysign(abs(c) ** (2 / k), c), b * math.copysign(abs(s) ** (2 / k), s)))
    return o


def prost(w, h, r=.03, n=5):
    """Prostokąt z zaokrąglonymi rogami"""
    r = min(r, w / 2.01, h / 2.01); o = []
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 1), (-w / 2 + r, -h / 2 + r, 2), (w / 2 - r, -h / 2 + r, 3)):
        o += [(cx + r * math.cos((a + i / n) * PI / 2), cy + r * math.sin((a + i / n) * PI / 2)) for i in range(n + 1)]
    return o


def odsun(P, d):
    """Obrys zmniejszony o d (d < 0 powiększa). Dla łagodnych, zamkniętych obrysów"""
    P = np.array(P, float)
    if np.allclose(P[0], P[-1]): P = P[:-1]
    a = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); t = np.roll(P, -1, 0) - P; t /= np.linalg.norm(t, axis=1)[:, None] + 1e-12; n = np.stack([-t[:, 1], t[:, 0]], 1) * (1 if a > 0 else -1); q = np.roll(n, 1, 0); m = n + q; m /= np.maximum(.35, 1 + np.sum(n * q, 1))[:, None]
    return [tuple(x) for x in P + m * d]


def bool_(a, b, op='DIFFERENCE', faza=0, seg=2, kat=30):
    """Wycięcie, suma albo część wspólna brył zamkniętych, potem fazy na krawędziach"""
    ob = []
    for s in (a, b):
        me = bpy.data.meshes.new('t'); bm = B._do_bmesh(s); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); x = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(x); ob.append(x)
    m = ob[0].modifiers.new('b', 'BOOLEAN'); m.object = ob[1]; m.operation = op; m.solver = 'EXACT'; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = ob[0].evaluated_get(dg); me = e.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); e.to_mesh_clear()
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.6), verts=bm.verts, edges=bm.edges)
    for x in ob: q = x.data; bpy.data.objects.remove(x); bpy.data.meshes.remove(q)
    s = B._z_bmesh(bm, a.kat); return B.fazuj(s, faza, seg, kat) if faza else s


def wytnij(a, *b, faza=0, seg=2, kat=30): return bool_(a, B.polacz(list(b)), 'DIFFERENCE', faza, seg, kat)


def imbus(r, h=None):
    """Łeb śruby walcowej z gniazdem sześciokątnym, oś z, podstawa w z=0. Zwraca [(materiał, siatka)]"""
    h = h or r * .7; hx = [(r * .56 * math.cos(i * PI / 3), r * .56 * math.sin(i * PI / 3)) for i in range(6)]
    return [('steel', B.extr([(r * math.cos(i / 20 * 2 * PI), r * math.sin(i / 20 * 2 * PI)) for i in range(20)], h, {'bevel': r * .14, 'holes': [{'p': hx}]}).przesun(0, 0, h / 2)), ('czern', B.Siatka([(x, y, h * .25) for x, y in hx], [tuple(range(6))]))]


def nit(r, h=None):
    """Nit z płaskim, lekko wypukłym łbem, oś z"""
    h = h or r * .45; return B.lathe([[r * 1.0, 0], [r, h * .35], [r * .8, h * .8], [r * .4, h], [0, h * 1.03]], 16, .002).m(NAZ)


def wstaw(P, lista, *M):
    for k, s in lista: P.dodaj(k, s, *M)


def opaska(r, w=.03, t=.008):
    """Opaska zaciskowa na wiązkę o promieniu r, oś z"""
    return B.polacz([B.ring(r + t, r - t * .3, w).m(NAZ), B.box(w * .9, w * .9, w * 1.25, .005).przesun(r + w * .3, 0, 0)])


def radelko(R0, h, n=28, g=.006, krzyz=True, seg=3):
    """Walec z moletowaniem (krzyżowym albo prostym), oś y, denka zamknięte"""
    N = n * seg * 2; ny = max(6, int(h / (2 * PI * R0 / n) * seg * 2)) if krzyz else 3; v = []
    tri = lambda x: abs((x % 1) * 2 - 1)
    for i in range(ny + 1):
        y = -h / 2 + h * i / ny; k = min(1, min(i, ny - i) / max(1, ny * .08) + 0) if krzyz else (0 if i in (0, ny) else 1)
        for j in range(N):
            a = j / N * n; b = y / (2 * PI * R0 / n); d = max(tri(a + b), tri(a - b)) if krzyz else tri(a); r = R0 - g + g * (1 - d if krzyz else d) * k * (1.6 if krzyz else 1); r = min(r, R0); v.append((r * math.sin(j / N * 2 * PI), y, r * math.cos(j / N * 2 * PI)))
    f = [(i * N + j, i * N + (j + 1) % N, i * N + N + (j + 1) % N, i * N + N + j) for i in range(ny) for j in range(N)] + [tuple(reversed(range(N))), tuple(range(ny * N, ny * N + N))]
    return B.Siatka(v, f, None, 60)


def sprezyna_dociskowa(R0, r, h, zw): return B.coil(R0, r, h, zw)


def mieszek(pts, R0, r1, krok=.03):
    """Karbowany wąż po krzywej: promień od r1 do R0"""
    L = B.krzywa(pts, False, krok / 4); n = len(L); P = B.przeciagnij(L, B.kolo(1, max(12, B.ile(R0) // 2)), skala=lambda t: r1 + (R0 - r1) * (.5 + .5 * math.cos(t * (n - 1) / 4 * 2 * PI))); return P


def rur(pts, r, krok=None):
    """Lekki przewód: mniej ścian niż B.tube, płaskie końce"""
    return B.przeciagnij(B.krzywa(pts, False, krok or max(.03, r * 1.2)), B.kolo(r, 10 if r < .03 else 14))


def siatka_oplotu(pts, r, n=8, g=.006):
    """Oplot przewodu: dwie rodziny skośnych włókien na rdzeniu"""
    L = B.krzywa(pts, False, .02); o = [B.przeciagnij(L, B.kolo(r - g, 12))]; k = len(L); T_ = np.gradient(L, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; up = np.array([0, 0, 1.0]) if abs(T_[0][2]) < .9 else np.array([1.0, 0, 0]); N = np.cross(up, T_[0]); N /= np.linalg.norm(N); NN = [N]
    for i in range(1, k): N = N - T_[i] * np.dot(N, T_[i]); N /= np.linalg.norm(N); NN.append(N)
    NN = np.array(NN); BB = np.cross(T_, NN); s = np.arange(k) * .02 / (r * 3.2) * 2 * PI
    for z in (1, -1):
        for j in range(n): a = s * z / 2 + j / n * 2 * PI; o.append(B.przeciagnij(L + (NN * np.cos(a)[:, None] + BB * np.sin(a)[:, None]) * (r - g * (.35 if z > 0 else .6)), B.kolo(g, 5)))
    return B.polacz(o)


def kulka(r=1.0, n=10, m=6):
    """Kula z małą liczbą ścian"""
    v = [(0, 0, -r)] + [(r * math.sin(i / m * PI) * math.cos(j / n * 2 * PI), r * math.sin(i / m * PI) * math.sin(j / n * 2 * PI), -r * math.cos(i / m * PI)) for i in range(1, m) for j in range(n)] + [(0, 0, r)]; k = len(v) - 1
    f = [(0, 1 + (j + 1) % n, 1 + j) for j in range(n)] + [(1 + i * n + j, 1 + i * n + (j + 1) % n, 1 + i * n + n + (j + 1) % n, 1 + i * n + n + j) for i in range(m - 2) for j in range(n)] + [(k, k - n + j, k - n + (j + 1) % n) for j in range(n)]
    return B.Siatka(v, f, None, 80)


def polkula(r=1.0, h=None, n=10, m=3):
    """Kopułka bez denka, oś z"""
    h = h or r; v = [(r * math.cos(i / m * PI / 2) * math.cos(j / n * 2 * PI), r * math.cos(i / m * PI / 2) * math.sin(j / n * 2 * PI), h * math.sin(i / m * PI / 2)) for i in range(m) for j in range(n)] + [(0, 0, h)]
    f = [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for i in range(m - 1) for j in range(n)] + [(m * n - n + j, m * n - n + (j + 1) % n, m * n) for j in range(n)]
    return B.Siatka(v, f, None, 80)
