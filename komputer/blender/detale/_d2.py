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


def wytnij(a, *b, faza=0, seg=2, kat=30): return wycinaj(a, *b, faza=faza, seg=seg, kat=kat)  # po kolei: zachodzące na siebie wycięcia dawały pustą bryłę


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


def _luk(cx, cy, rx, ry, a0, a1, n=9): return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


ZNAKI = {'0': [_luk(0, 0, .28, .5, 90, 450, 18)], '1': [[(-.16, .3), (.04, .5), (.04, -.5)]], '2': [_luk(0, .22, .27, .28, 165, -30) + [(-.28, -.5), (.29, -.5)]], '3': [_luk(-.02, .25, .25, .25, 150, -90), _luk(-.02, -.24, .28, .26, 90, -150)],
         '4': [[(.12, -.5), (.12, .5), (-.3, -.18), (.3, -.18)]], '5': [[(.25, .5), (-.2, .5), (-.24, .06)] + _luk(-.02, -.18, .28, .32, 110, -140)], '6': [[(.16, .5), (-.18, .05)] + _luk(0, -.2, .26, .3, 160, 520, 16)], '7': [[(-.28, .5), (.28, .5), (-.06, -.5)]],
         '8': [_luk(0, .25, .22, .25, 270, 630, 14), _luk(0, -.24, .28, .26, 90, 450, 14)], '9': [_luk(0, .2, .26, .3, 340, -20 - 0, 16), [(.25, .1), (-.12, -.5)]], 'A': [[(-.3, -.5), (0, .5), (.3, -.5)], [(-.19, -.12), (.19, -.12)]], 'B': [[(-.24, -.5), (-.24, .5), (.02, .5)] + _luk(.02, .26, .2, .24, 80, -80) + _luk(.02, -.25, .24, .25, 80, -90) + [(-.24, -.5)]], 'C': [_luk(.03, 0, .3, .5, 50, 310, 14)], 'D': [[(-.25, -.5), (-.25, .5)] + _luk(-.05, 0, .32, .5, 85, -85, 12) + [(-.25, -.5)]],
         'E': [[(.25, .5), (-.24, .5), (-.24, -.5), (.26, -.5)], [(-.24, .03), (.16, .03)]], 'H': [[(-.26, .5), (-.26, -.5)], [(.26, .5), (.26, -.5)], [(-.26, 0), (.26, 0)]], 'K': [[(-.24, .5), (-.24, -.5)], [(.26, .5), (-.24, -.05), (.28, -.5)]], 'N': [[(-.26, -.5), (-.26, .5), (.26, -.5), (.26, .5)]], 'R': [[(-.24, -.5), (-.24, .5), (.02, .5)] + _luk(.02, .24, .22, .26, 80, -80) + [(-.24, 0)], [(0, 0), (.28, -.5)]], 'X': [[(-.27, .5), (.27, -.5)], [(.27, .5), (-.27, -.5)]], 'V': [[(-.28, .5), (0, -.5), (.28, .5)]], '-': [[(-.18, 0), (.18, 0)]], 'M': [[(-.3, -.5), (-.26, .5), (0, -.2), (.26, .5), (.3, -.5)]], 'T': [[(-.3, .5), (.3, .5)], [(0, .5), (0, -.5)]], 'I': [[(0, .5), (0, -.5)]], 'P': [[(-.24, -.5), (-.24, .5), (.02, .5)] + _luk(.02, .24, .23, .26, 80, -80) + [(-.24, 0)]]}


def napis(txt, h, gr=.11, odst=.86):
    """Znaki wybite puncą: płaskie wstążki w płaszczyźnie xy, środek w zerze"""
    v, f = [], []; g = gr * h / 2
    for i, zn in enumerate(txt):
        cx = (i - (len(txt) - 1) / 2) * odst * h
        for l in ZNAKI.get(zn, []):
            P = np.array(l) * h; k = len(v); t = np.gradient(P, axis=0) if len(P) > 1 else P
            for j, p in enumerate(P):
                a = P[j] - P[j - 1] if j else P[1] - P[0]; b = P[j + 1] - P[j] if j < len(P) - 1 else a; a, b = a / (np.hypot(*a) + 1e-9), b / (np.hypot(*b) + 1e-9); m = a + b; m = np.array([-m[1], m[0]]); l2 = np.hypot(*m); m = m / l2 if l2 > .2 else np.array([-a[1], a[0]]); q = min(2.2, 1 / max(.3, abs(float(np.dot(m, (-a[1], a[0])))))); v += [(cx + p[0] + m[0] * g * q, p[1] + m[1] * g * q, 0), (cx + p[0] - m[0] * g * q, p[1] - m[1] * g * q, 0)]
            f += [(k + 2 * j, k + 2 * j + 1, k + 2 * j + 3, k + 2 * j + 2) for j in range(len(P) - 1)]
    s = B.Siatka(v, f); return s


def tocz(pts, n=16):
    """Lekka bryła obrotowa wokół y: dokładnie podany profil i liczba boków, bez dodatkowych zaokrągleń"""
    v, f, I = [], [], []; zam = math.dist(pts[0], pts[-1]) < 1e-6
    for r, y in (pts[:-1] if zam else pts):
        if r < 1e-5: I.append([len(v)] * n); v.append((0, y, 0))
        else: k = len(v); I.append([k + j for j in range(n)]); v += [(r * math.sin(j / n * 2 * PI), y, r * math.cos(j / n * 2 * PI)) for j in range(n)]
    if zam: I.append(I[0])
    for a, b in zip(I, I[1:]):
        for j in range(n):
            q = [a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]]; q = [x for i, x in enumerate(q) if x != q[i - 1]]
            if len(set(q)) > 2: f.append(tuple(q))
    return B.Siatka(v, f)


def sruba(r, h=None, n=12):
    """Lekki łeb z gniazdem sześciokątnym (ok. 80 trójkątów), oś z"""
    h = h or r * .6; v, f = [], []
    for q, z in ((r, 0), (r, h * .8), (r * .86, h)): v += [(q * math.cos(i / n * 2 * PI), q * math.sin(i / n * 2 * PI), z) for i in range(n)]
    f += [(k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i) for k in (0, 1) for i in range(n)]; s, d = 3 * n, 3 * n + 6; hx = [(r * .5 * math.cos(i * PI / 3), r * .5 * math.sin(i * PI / 3)) for i in range(6)]; v += [(x, y, h) for x, y in hx] + [(x, y, h * .35) for x, y in hx]
    for i in range(6): a, b, c = 2 * n + 2 * i, 2 * n + 2 * i + 1, 2 * n + (2 * i + 2) % n; f += [(a, b, s + i), (b, c, s + (i + 1) % 6, s + i), (s + i, s + (i + 1) % 6, d + (i + 1) % 6, d + i)]
    return [('steel', B.Siatka(v, f)), ('czern', B.Siatka(v[d:], [tuple(range(6))]))]


def nitek(r, h=None, n=12):
    """Lekki nit, oś z"""
    h = h or r * .5; return tocz([(r, 0), (r * .92, h * .5), (r * .6, h * .9), (0, h)], n).m(NAZ)


def wycinaj(a, *b, faza=0, seg=1, kat=30):
    """Jak wytnij, ale po kolei: bezpieczne, gdy wycięcia zachodzą na siebie"""
    for x in b:
        g = bool_(a, x)
        if len(g.f) > 3: a = g
    return B.fazuj(a, faza, seg, kat) if faza else a


def bez_denek(g):
    """Sama pobocznica (np. radełko na pierścieniu z otwartym środkiem), oś y"""
    r = np.hypot(g.v[:, 0], g.v[:, 2]); return B.Siatka(g.v, [f for f in g.f if len(f) <= 4 and min(r[list(f)]) > .5 * r.max()], None, g.kat)
