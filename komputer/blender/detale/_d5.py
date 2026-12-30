"""Wspólne bryły dla obieraczki, lodów, wrotek, wywrotki, mikrometru i imadła. Układ przepisu (y w górę, 1 = 10 cm)."""
import math
import numpy as np
import bpy, bmesh
from mathutils import Matrix, Vector
import bryly as B
from bryly import Siatka, polacz, fazuj, lathe, cyl, ring, tor, box, extr, krzywa, przeciagnij, kolo, thread, szum, PI2

H = math.pi / 2
T = lambda x=0, y=0, z=0: Matrix.Translation((x, y, z))
RX, RY, RZ = (lambda a, o=o: Matrix.Rotation(a, 4, o) for o in 'XYZ')
OX, OXL, OZ, OZT = RZ(-H), RZ(H), RX(H), RX(-H)  # oś y bryły obrotowej -> +x, -x, +z, -z


def baza(p, X, Y, Z):
    """Macierz z kolumn: początek p i osie X, Y, Z"""
    M = Matrix.Identity(4)
    for i, w in enumerate((X, Y, Z, p)):
        for j in range(3): M[j][i] = float(w[j])
    return M


def _obiekt(s):
    bm = B._do_bmesh(s); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(ob); return ob


def _wynik(ob, kat=35.0):
    dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg); me = e.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); e.to_mesh_clear(); return B._z_bmesh(bm, kat)


def _sprzataj(*l):
    for o in l: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)


def tnij(a, *noze, op='DIFFERENCE'):
    """Prawdziwe wycięcie (albo UNION, INTERSECT)"""
    o = _obiekt(a); n = [_obiekt(x) for x in noze]
    for x in n: m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = x; m.solver = 'EXACT'
    s = _wynik(o, a.kat); _sprzataj(o, *n); return s


def odlew(l, wok=.03, gladz=6, ile=9000, fala=0.0):
    """Odlew: zlewa bryły w jedną, z promieniami na krawędziach i w kątach. ile: liczba trójkątów po uproszczeniu"""
    o = _obiekt(polacz(l)); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = wok; m.use_smooth_shade = True
    m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = gladz; s = _wynik(o); _sprzataj(o)
    if fala: s.v = s.v + _normalne(s) * ((szum(s.v, 7) - .5) * fala)[:, None]
    n = sum(len(f) - 2 for f in s.f)
    if n > ile: o = _obiekt(s); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ile / n; s = _wynik(o); _sprzataj(o)
    return s


def _normalne(s):
    n = np.zeros_like(s.v)
    for f in s.f:
        a, b, c = s.v[f[0]], s.v[f[1]], s.v[f[-1]]; k = np.cross(b - a, c - a)
        for i in f: n[i] += k
    return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12)


def luk(x, y, r, a, b, n=12): return [(x + r * math.cos(a + (b - a) * i / n), y + r * math.sin(a + (b - a) * i / n)) for i in range(n + 1)]


def zaokr(P, r, n=6):
    """Zaokrągla narożniki wieloboku. r: liczba albo lista promieni"""
    m = len(P); o = []
    for i in range(m):
        q = r[i] if isinstance(r, (list, tuple)) else r; a, b, c = (np.array(P[(i + k) % m], float) for k in (-1, 0, 1)); u, w = a - b, c - b; lu, lw = np.hypot(*u), np.hypot(*w); u, w = u / lu, w / lw
        kat = math.acos(max(-1, min(1, float(u @ w))))
        if q <= 0 or kat > 3.05: o.append(tuple(b)); continue
        d = min(q / math.tan(kat / 2), lu * .49, lw * .49); q = d * math.tan(kat / 2); s = b + (u + w) / np.linalg.norm(u + w) * (q / math.sin(kat / 2)); A, C = b + u * d - s, b + w * d - s; t = math.atan2(A[0] * C[1] - A[1] * C[0], A @ C)
        for k in range(n + 1): e = t * k / n; o.append(tuple(s + np.array([A[0] * math.cos(e) - A[1] * math.sin(e), A[0] * math.sin(e) + A[1] * math.cos(e)])))
    return o


def prost(w, h, r, x=0, y=0, n=6): return zaokr([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], r, n)


def odsun(P, d):
    """Obrys odsunięty na zewnątrz o d (ujemne: do środka)"""
    P = np.array(P, float); a = P - np.roll(P, 1, 0); b = np.roll(P, -1, 0) - P; a /= np.linalg.norm(a, axis=1)[:, None] + 1e-12; b /= np.linalg.norm(b, axis=1)[:, None] + 1e-12; t = a + b; t /= np.linalg.norm(t, axis=1)[:, None] + 1e-12
    pole = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); n = np.stack([t[:, 1], -t[:, 0]], 1) * (1 if pole > 0 else -1); k = 1 / np.clip(np.abs(np.sum(t * b, 1)), .5, 1); return [tuple(q) for q in P + n * d * k[:, None]]


def plyta(P, g, faza=.012, dziury=(), kat=.7):
    """Płyta z obrysu w xy; dziury: (x, y, r) albo lista punktów"""
    return extr(P, g, {'bevel': faza, 'crease': kat, 'holes': [{'p': d} if hasattr(d[0], '__len__') else {'c': d} for d in dziury]})


def ramka(P, d, g, faza=.008): return plyta(P, g, faza, [odsun(P, -d)])


def rura(P, r, zam=False, n=12, krok=None, skala=None):
    """Rurka bez kul na końcach, r: promień albo (rx, ry)"""
    rx, ry = r if isinstance(r, tuple) else (r, r); L = krzywa(P, zam, krok or max(.03, max(rx, ry) * .8)); return przeciagnij(L, [(x * rx, y * ry) for x, y in kolo(1, n)], zam, skala)


def tasma(P, norm, szer, gr, zam=False, krok=.05, faza=None, gladka=True, skala=None):
    """Pas o szerokości szer i grubości gr. norm(p): kierunek od przedmiotu; pas leży płasko do niego. Zwraca (Siatka, ramki)"""
    L = krzywa(P, zam, krok) if gladka else np.array(P, float)
    if zam and gladka: L = L[:-1]
    n = len(L); Tn = np.roll(L, -1, 0) - np.roll(L, 1, 0) if zam else np.gradient(L, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None] + 1e-12; R = []; v = []; b = faza or min(gr * .3, .012); h, w = gr / 2, szer / 2
    for i in range(n):
        N = np.array(norm(L[i]), float); N -= Tn[i] * (N @ Tn[i]); N /= np.linalg.norm(N) + 1e-12; W = np.cross(Tn[i], N); R.append((L[i], Tn[i], N, W)); k = w * (skala(i / max(1, n - 1)) if skala else 1)
        v += [L[i] + W * x + N * y for x, y in ((-k, -h + b), (-k + b, -h), (k - b, -h), (k, -h + b), (k, h - b), (k - b, h), (-k + b, h), (-k, h - b))]
    m = 8; f = [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(n if zam else n - 1) for j in range(m)]
    if not zam: f += [tuple(reversed(range(m))), tuple(range((n - 1) * m, n * m))]
    return B.napraw(Siatka(v, f)), R


def przekroje(S, zam=False):
    """Skóra przez kolejne przekroje: S[i] to (m, 3) punktów"""
    S = [np.array(q, float) for q in S]; m = len(S[0]); n = len(S); f = [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(n if zam else n - 1) for j in range(m)]
    if not zam: f += [tuple(reversed(range(m))), tuple(range((n - 1) * m, n * m))]
    return B.napraw(Siatka(np.concatenate(S), f))


def toczona(pts, seg=24, faza=.01):
    """Bryła obrotowa o zadanej liczbie segmentów (drobne części)"""
    j = B.JAKOSC; R = max(p[0] for p in pts); B.JAKOSC = 1; B.JAKOSC = seg / (10 + 46 * math.sqrt(R)); g = lathe(pts, faza=faza); B.JAKOSC = j; return g


def nit(r, h=None, seg=14): h = h or r * .6; return toczona([[r, -.006], [r, 0], [r * .92, h * .45], [r * .68, h * .8], [r * .34, h * .97], [0, h]], seg, 0)


def szesciokat(r, h, faza=.14):
    """Łeb śruby albo nakrętka z toczonym ścięciem; oś y, podstawa w zerze"""
    s = plyta([(r * math.cos(i * PI2 / 6), r * math.sin(i * PI2 / 6)) for i in range(6)], h, .002).m(OZT).przesun(0, h / 2, 0)
    return tnij(s, lathe([[0, -.01], [r * 1.05, -.01], [r * 1.05, h - r * faza], [r * .84, h + .0005], [0, h + .0005]], 48, 0), op='INTERSECT')


def sruba6(r, h, podkladka=True, trzpien=0):
    """Śruba z łbem sześciokątnym, podkładką i końcem gwintu. Oś y, podstawa w zerze"""
    p = r * .22 if podkladka else 0; l = [szesciokat(r, h).przesun(0, p, 0)]
    if podkladka: l.append(ring(r * 1.5, r * .5, p).przesun(0, p / 2, 0))
    if trzpien: l += [toczona([[0, 0], [r * .52, 0], [r * .52, trzpien - r * .1], [r * .42, trzpien], [0, trzpien]], 20, 0).przesun(0, p + h, 0)]
    return polacz(l)


def wkret(r, h, szpara=.16):
    """Płaski łeb z prawdziwym nacięciem. Oś y, podstawa w zerze"""
    s = toczona([[0, 0], [r, 0], [r, h * .55], [r * .86, h * .9], [r * .6, h], [0, h * 1.05]], 22, .004); return tnij(s, box(r * 2.2, h, r * szpara * 1.6, .001).przesun(0, h * 1.1, 0))


def radelko(R, h, n, rzedy=None, gl=.012, romb=False):
    """Pas radełkowany wokół osi y (sama powierzchnia boczna). romb: krzyżowe"""
    v, f = [], []
    if not romb:
        w = [(-h / 2, 0), (-h / 2 + gl, 1), (h / 2 - gl, 1), (h / 2, 0)]; m = n * 4
        for y, k in w:
            for i in range(m): a = i / m * PI2; r = R - gl + (gl * k if i % 4 in (1, 2) else 0); v.append((r * math.sin(a), y, r * math.cos(a)))
    else:
        r0 = rzedy or max(4, int(round(h / (PI2 * R / n)))); w = range(2 * r0 + 1); m = 2 * n
        for j in w:
            for i in range(m): a = i / m * PI2; r = R - gl + (gl if (i + j) % 2 and 0 < j < 2 * r0 else 0); v.append((r * math.sin(a), -h / 2 + h * j / (2 * r0), r * math.cos(a)))
    for j in range(len(w) - 1):
        for i in range(m):
            a, b, c, d = j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i
            f += [(a, b, c, d)] if not romb else [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
    return Siatka(v, f)


def karby(w, h, nx, ny, gl=.012):
    """Płytka z krzyżowym karbem w płaszczyźnie xy, czoło w +z, płaska rama dookoła"""
    v = [(-w / 2 + w * i / nx, -h / 2 + h * j / ny, gl if (i + j) % 2 and 0 < i < nx and 0 < j < ny else 0) for j in range(ny + 1) for i in range(nx + 1)]; f = []
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; b, c, d = a + 1, a + nx + 2, a + nx + 1; f += [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
    return Siatka(v, f)


def tekst(t, wys, gr, odstep=1.0, res=2):
    """Wypukłe litery w płaszczyźnie xy, wyśrodkowane, wysokość wys, wystają o gr w +z"""
    cu = bpy.data.curves.new('n', 'FONT'); cu.body = t; cu.size = 1; cu.resolution_u = res; cu.space_character = odstep; cu.extrude = .5; ob = bpy.data.objects.new('n', cu); bpy.context.scene.collection.objects.link(ob); dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg); me = e.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); e.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); s = B._z_bmesh(bm, 30); a, b = s.v.min(0), s.v.max(0); k = wys / (b[1] - a[1]); s.v = np.stack([(s.v[:, 0] - (a[0] + b[0]) / 2) * k, (s.v[:, 1] - (a[1] + b[1]) / 2) * k, (s.v[:, 2] + .5) * gr], 1); return s


def zawin(s, R):
    """Zawija płaską siatkę (xy, z na zewnątrz) na walec wokół osi y o promieniu R"""
    a = s.v[:, 0] / R; r = R + s.v[:, 2]; return Siatka(np.stack([r * np.sin(a), s.v[:, 1], r * np.cos(a)], 1), s.f, s.uv, s.kat)


def kamien(r, z, sp=(1, 1, 1), stopien=2, amp=.35):
    """Nieregularna bryłka: ziemia, kruszywo, lód"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=stopien, radius=1); s = B._z_bmesh(bm, 25); rng = np.random.default_rng(int(z * 977) + 5); d = np.ones(len(s.v)) * 9
    for _ in range(9): n = rng.normal(size=3); n /= np.linalg.norm(n); h = rng.uniform(1 - amp, 1); q = s.v @ n; d = np.minimum(d, np.where(q > 1e-3, h / np.maximum(q, 1e-3), 9))
    k = np.minimum(1, d) * (1 + .12 * (szum(s.v, 2.3, z) - .5)); s.v = s.v * k[:, None] * r * np.array(sp); return s


def lozysko(R, r, h, n=8, kul=.028, Rk=None, tarcze=False):
    """Łożysko kulkowe, oś y: [(materiał, siatka)]"""
    Rk = Rk or (R + r) / 2; a, b = Rk + kul * .55, Rk - kul * .55; g = h / 2; w = kul * .75; kr = [(kul * math.cos(t), kul * math.sin(t)) for t in np.linspace(-.8, .8, 6)]
    zew = lathe([[a, -g], [R, -g], [R, g], [a, g], *[[Rk + x, y] for x, y in reversed(kr)], [a, -g]], faza=.004); wew = lathe([[r, -g], [b, -g], *[[Rk - x, y] for x, y in kr], [b, g], [r, g], [r, -g]], faza=.004)
    ku = polacz([toczona([[kul * math.sin(i / 8 * math.pi), -kul * math.cos(i / 8 * math.pi)] for i in range(9)], 14, 0).przesun(Rk * math.cos(i / n * PI2), 0, Rk * math.sin(i / n * PI2)) for i in range(n)])
    kosz = lathe([[Rk - kul * .4, w * .55], [Rk + kul * .4, w * .55], [Rk + kul * .4, w * .85], [Rk - kul * .4, w * .85], [Rk - kul * .4, w * .55]], faza=.002); o = [('chrome', zew), ('chrome', wew), ('steel', ku), ('brass', kosz), ('brass', kosz.m(np.diag([1, -1, 1, 1.])))]
    if tarcze: o += [('steel', ring(a + .004, b - .004, .006).przesun(0, s * (g - .012), 0)) for s in (-1, 1)]
    return o


def raczka(l, r, okucie=True):
    """Toczona drewniana rączka wzdłuż y od zera: [(materiał, siatka)]"""
    p = [(.72, 0), (.80, .02), (.80, .07), (.70, .10), (.66, .13), (.78, .22), (.94, .36), (1, .50), (.97, .64), (.86, .78), (.70, .88), (.52, .95), (.30, .99), (0, 1)]; K = krzywa([(a * r, b * l, 0) for a, b in p[4:]], krok=l / 26); o = [('walnut', lathe([[0, 0], *[(a * r, b * l) for a, b in p[:4]], *[(max(0, x), y) for x, y, _ in K[:-1]], [0, l]], faza=.006))]
    if okucie: o += [('brass', lathe([[.5 * r, -.012], [.84 * r, -.012], [.84 * r, .055 * l], [.80 * r, .075 * l], [.5 * r, .075 * l]], faza=.004)), ('steel', nit(r * .24, r * .12).przesun(0, l - .004, 0))]
    return o


def ramie_korby(P, r0, r1, h, w0, w1, g):
    """Kute ramię korby w płaszczyźnie xy po punktach P: zwężany płaskownik z zaokrąglonymi bokami i oczka o promieniach r0, r1 i grubości h"""
    L = krzywa([(x, y, 0) for x, y in P], krok=.045); n = len(L); Tn = np.gradient(L, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None]; S = []
    for i in range(n):
        t = i / (n - 1); w = (w0 + (w1 - w0) * t) / 2; N = np.array([-Tn[i][1], Tn[i][0], 0]); S.append([L[i] + N * w * math.copysign(abs(math.cos(a)) ** .6, math.cos(a)) + np.array([0, 0, g / 2 * math.copysign(abs(math.sin(a)) ** .6, math.sin(a))]) for a in np.linspace(0, PI2, 16, endpoint=False)])
    ok = lambda r: lathe([[0, -h / 2], [r * .86, -h / 2], [r, -h / 2 + .02], [r, h / 2 - .02], [r * .86, h / 2], [0, h / 2]], faza=.01).m(OZ)
    return polacz([przekroje(S), ok(r0).przesun(*L[0]), ok(r1).przesun(*L[-1])])


def szew_formy(P, z=0, w=.008, g=.012):
    """Ślad podziału formy: cienka krawędź wzdłuż obrysu"""
    return plyta(odsun(P, w), g, .003, [odsun(P, -.03)]).przesun(0, 0, z)


def rzad(s, n, dx=0, dy=0, dz=0): return polacz([s.przesun(dx * i, dy * i, dz * i) for i in range(n)])


def wokol(s, n, R=0, a0=0, os='Y'):
    """n kopii dookoła osi; przed obrotem przesunięcie o R wzdłuż x"""
    return polacz([s.przesun(R, 0, 0).obroc(os, a0 + i / n * PI2) for i in range(n)])


def dodaj(c, l, *M):
    """Dokłada do części listę [(materiał, siatka)]"""
    for m, s in l: c.dodaj(m, s, *M)


def szwy(R, w, dl=.035, co=.06, gr=.007, odst=.012):
    """Ścieg wzdłuż ramek z tasma(); w to odległość od osi pasa"""
    L = np.array([q[0] for q in R]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; o = []
    for s in np.arange(co / 2, d[-1], co):
        i = max(1, min(len(R) - 1, int(np.searchsorted(d, s)))); p, t, n, b = R[i]; q = L[i - 1]; c = q + (p - q) * (s - d[i - 1]) / max(1e-9, d[i] - d[i - 1])
        o.append(toczona([[0, -dl / 2], [gr, -dl / 4], [gr, dl / 4], [0, dl / 2]], 6, 0).m(baza(c + n * odst + b * w, np.cross(t, n), t, n)))
    return polacz(o)
