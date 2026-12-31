"""Bryły do modeli przedmiotów. Każda funkcja zwraca Siatka w układzie przepisu (y w górę, 1 = 10 cm).
Nazwy i argumenty takie same jak w js/kit.js i js/mech.js, ale siatki są gęstsze i mają prawdziwe fazy."""
import math
import numpy as np
import bpy, bmesh
from mathutils import Matrix, Vector

PI2 = math.pi * 2
JAKOSC = 1.0  # mnożnik gęstości; detale mogą go zmienić na czas budowy jednej części


class Siatka:
    """v: (n,3), f: lista krotek indeksów, uv: opcjonalnie lista uv na narożnik ściany (tylko napisy), ostre: kąt wygładzania w stopniach"""
    def __init__(s, v, f, uv=None, kat=35.0):
        s.v = np.asarray(v, float).reshape(-1, 3); s.f = [tuple(int(i) for i in q) for q in f]; s.uv = uv; s.kat = kat

    def m(s, M):
        """Przekształcenie macierzą 4x4 (numpy, wierszami). Odbicie lustrzane odwraca ściany."""
        M = np.asarray(M, float).reshape(4, 4); v = s.v @ M[:3, :3].T + M[:3, 3]; f = s.f; uv = s.uv
        if np.linalg.det(M[:3, :3]) < 0:
            f = [q[::-1] for q in f]; uv = [u[::-1] for u in uv] if uv else uv
        return Siatka(v, f, uv, s.kat)

    def przesun(s, x=0, y=0, z=0): return s.m(Matrix.Translation((x, y, z)))
    def obroc(s, os, kat): return s.m(Matrix.Rotation(kat, 4, os.upper()))
    def skaluj(s, x, y=None, z=None): return s.m(np.diag([x, x if y is None else y, x if z is None else z, 1.0]))
    def __add__(s, o): return polacz([s, o])


def polacz(l):
    v, f, uv, n, ma = [], [], [], 0, all(x.uv for x in l)
    for x in l:
        v.append(x.v); f += [tuple(i + n for i in q) for q in x.f]; n += len(x.v)
        if ma: uv += x.uv
    return Siatka(np.concatenate(v), f, uv if ma else None, l[0].kat)


def ile(R, k=1.0):
    """Liczba segmentów na obwodzie koła o promieniu R"""
    return int(max(12, min(128, round((10 + 46 * math.sqrt(max(R, 0))) * k * JAKOSC / 2) * 2)))


def _z_bmesh(bm, kat=35.0):
    bm.verts.ensure_lookup_table(); bm.verts.index_update()
    s = Siatka([v.co[:] for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], None, kat); bm.free(); return s


def _do_bmesh(s):
    bm = bmesh.new(); V = [bm.verts.new(p) for p in s.v]
    for q in s.f:
        try: bm.faces.new([V[i] for i in q])
        except ValueError: pass
    return bm


def fazuj(s, r=.01, seg=2, kat=30.0):
    """Zaokrągla ostre krawędzie (kąt większy niż kat)"""
    bm = _do_bmesh(s); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.normal_update()
    e = [x for x in bm.edges if len(x.link_faces) == 2 and x.calc_face_angle(0) > math.radians(kat)]
    if e: bmesh.ops.bevel(bm, geom=e, offset=r, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    return _z_bmesh(bm, s.kat)


def _zaokraglij_profil(p, r=.012):
    """Małe łuki w narożnikach profilu obrotowego: krawędź łapie światło"""
    p = [np.array(q[:2], float) for q in p]; p = [q for i, q in enumerate(p) if not i or np.hypot(*(q - p[i - 1])) > 1e-6]; o = [p[0]] if p else []
    for i in range(1, len(p) - 1):
        a, b, c = p[i - 1], p[i], p[i + 1]; u, w = a - b, c - b; lu, lw = np.hypot(*u), np.hypot(*w); kos = float(np.dot(u, w) / (lu * lw)); kat = math.acos(max(-1, min(1, kos)))
        if kat > math.radians(152): o.append(b); continue
        d = min(r, lu * .3, lw * .3); A, C = b + u / lu * d, b + w / lw * d
        for t in (0, .33, .67, 1): o.append((1 - t) ** 2 * A + 2 * t * (1 - t) * b + t * t * C)
    if len(p) > 1: o.append(p[-1])
    return o


def lathe(pts, seg=None, faza=.012):
    """Bryła obrotowa wokół y, profil [promień, wysokość] od dołu do góry po zewnętrznej stronie"""
    R = max(q[0] for q in pts); zam = np.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 1e-6; P = _zaokraglij_profil(pts, min(faza, R * .12)); n = max(seg or 0, ile(R)) if not seg or seg > 8 else seg
    v, f, idx = [], [], []
    for r, y in P:
        if r < 1.5e-4: idx.append([len(v)] * n); v.append((0, y, 0))
        else:
            b = len(v); idx.append([b + j for j in range(n)]); v += [(r * math.sin(j / n * PI2), y, r * math.cos(j / n * PI2)) for j in range(n)]
    if zam: idx[-1] = idx[0]
    for a, b in zip(idx, idx[1:]):
        for j in range(n):
            k = (j + 1) % n; q = [a[j], a[k], b[k], b[j]]; q = [x for i, x in enumerate(q) if x != q[i - 1]]
            if len(set(q)) > 2: f.append(q)
    return Siatka(v, f)


def cyl(r, h, r2=None, seg=None): r2 = r if r2 is None else r2; return lathe([[0, -h / 2], [r, -h / 2], [r2, h / 2], [0, h / 2]], seg)
def ring(R, r, h): return lathe([[r, -h / 2], [R, -h / 2], [R, h / 2], [r, h / 2], [r, -h / 2]])
def cup(r, h, t=.08): return lathe([[0, h / 2 - t], [r - t, h / 2 - t], [r - t, -h / 2], [r, -h / 2], [r, h / 2], [0, h / 2]])


def dome(r, h, t=0, r0=0):
    o = [[max(r0, r * math.cos(i / 20 * math.pi / 2)), h * math.sin(i / 20 * math.pi / 2)] for i in range(21)]
    return lathe([[max(0, a - t), b - t] for a, b in reversed(o)] + o if t else [[0, 0]] + o)


def sph(r):
    n = max(12, ile(r) // 2); return lathe([[r * math.sin(i / n * math.pi), -r * math.cos(i / n * math.pi)] for i in range(n + 1)], faza=0)


def tor(R, r, arc=PI2):
    n, m, zam = max(12, int(ile(R) * arc / PI2)), max(10, ile(r)), arc > PI2 - 1e-4; v = []; N = n if zam else n + 1
    for i in range(N):
        a = i / n * arc
        for j in range(m): b = j / m * PI2; v.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    f = [(i * m + j, ((i + 1) % N) * m + j, ((i + 1) % N) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)]
    if not zam: f += [tuple(range(m)), tuple(reversed(range(n * m, n * m + m)))]
    return Siatka(v, f)


def krzywa(pts, zam=False, krok=.03):
    """Catmull-Rom dośrodkowy, równe odstępy. Zwraca tablicę punktów"""
    pts = [tuple(q) + (0,) * (3 - len(q)) for q in pts]  # punkty mogą być płaskie (x, y)
    P = np.asarray(pts, float); n = len(P)
    if n == 2 and not zam: return np.linspace(P[0], P[1], 3)
    ext = np.vstack([P[-1], P, P[0], P[1]]) if zam else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(ext) - 2):
        p = ext[i - 1:i + 3]; t = [0.0]
        for a, b in zip(p, p[1:]): t.append(t[-1] + max(1e-6, np.linalg.norm(b - a) ** .5))
        for u in np.linspace(t[1], t[2], 24, endpoint=False):
            A = [(t[k + 1] - u) / (t[k + 1] - t[k]) * p[k] + (u - t[k]) / (t[k + 1] - t[k]) * p[k + 1] for k in range(3)]; B = [(t[k + 2] - u) / (t[k + 2] - t[k]) * A[k] + (u - t[k]) / (t[k + 2] - t[k]) * A[k + 1] for k in range(2)]; o.append((t[2] - u) / (t[2] - t[1]) * B[0] + (u - t[1]) / (t[2] - t[1]) * B[1])
    o.append(P[0] if zam else P[-1]); o = np.array(o); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; k = max(4, int(math.ceil(d[-1] / krok))); s = np.linspace(0, d[-1], k + 1)
    return np.stack([np.interp(s, d, o[:, i]) for i in range(3)], 1)


def przeciagnij(P, przekroj, zam=False, skala=None):
    """Przekrój [(x, y)] prowadzony po łamanej P bez skręcania. skala(t) zmienia grubość"""
    P = np.asarray(P, float); n = len(P); T = np.gradient(P, axis=0)
    if zam: P = P[:-1]; n -= 1; T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; up = np.array([0, 0, 1.0]) if abs(T[0][2]) < .9 else np.array([1.0, 0, 0]); N = np.cross(up, T[0]); N /= np.linalg.norm(N); NN = [N]
    for i in range(1, n): N = N - T[i] * np.dot(N, T[i]); N /= np.linalg.norm(N) + 1e-12; NN.append(N)
    NN = np.array(NN); B = np.cross(T, NN)
    if zam:  # wyrównanie obrotu na styku
        e = math.atan2(np.dot(NN[0], B[-1]), np.dot(NN[0], NN[-1])); a = np.linspace(0, e, n)[:, None]; NN, B = NN * np.cos(a) + B * np.sin(a), B * np.cos(a) - NN * np.sin(a)
    m = len(przekroj); q = np.array(przekroj, float); v = np.concatenate([P[i] + (NN[i] * q[:, :1] + B[i] * q[:, 1:]) * (skala(i / (n - 1)) if skala else 1) for i in range(n)])
    f = [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(n if zam else n - 1) for j in range(m)]
    if not zam: f += [tuple(reversed(range(m))), tuple(range((n - 1) * m, n * m))]
    return Siatka(v, f)


def kolo(r, n): return [(r * math.cos(i / n * PI2), r * math.sin(i / n * PI2)) for i in range(n)]


def tube(pts, r=.05, closed=False, seg=None):
    L = krzywa(pts, closed, max(.018, r * .55) / JAKOSC); g = przeciagnij(L, kolo(r, max(10, ile(r))), closed)
    return g if closed else polacz([g, sph(r).przesun(*pts[0]), sph(r).przesun(*pts[-1])])


def rod(a, b, r=.04): return tube([a, [(x + y) / 2 for x, y in zip(a, b)], b], r)


def coil(R, r, h, turns):
    N = int(turns * max(20, ile(R) // 2)); P = [(R * math.cos(t), h * (i / N - .5), R * math.sin(t)) for i in range(N + 1) for t in [i / N * turns * PI2]]
    return przeciagnij(P, kolo(r, 10))


def spiral(R0, R1, r, turns):
    """Płaska taśma sprężyny zegarowej, na sztorc wzdłuż y"""
    N = int(round(turns * 56)); th = min(r * .45, (R1 - R0) / turns * .2); h = r * 1.5; b = th * .5; q = [(-th, -h + b), (-th, h - b), (-th + b, h), (th - b, h), (th, h - b), (th, -h + b), (th - b, -h), (-th + b, -h)]; m = len(q); v = []
    for i in range(N + 1):
        a = i / N * turns * PI2; R = R0 + (R1 - R0) * i / N; v += [((R + x) * math.cos(a), y, (R + x) * math.sin(a)) for x, y in q]
    f = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(N) for j in range(m)] + [tuple(reversed(range(m))), tuple(range(N * m, N * m + m))]
    return Siatka(v, f)


def zwoje(r, h, n, seg=None):
    """Ciasno nawinięty drut: prawdziwa linia śrubowa na rdzeniu"""
    n = max(1, int(round(n))); w = h / n / 2; k = max(18, ile(r)) if n < 40 else 18; N = n * k; P = [((r - w) * math.cos(t), -h / 2 + w + (h - 2 * w) * i / N, (r - w) * math.sin(t)) for i in range(N + 1) for t in [i / k * PI2]]
    return polacz([przeciagnij(P, kolo(w * 1.02, 6 if n > 16 else 8)), cyl(max(.002, r - w), h * .995)])


def flat(pts, w0=.08, w1=None, th=.03):
    """Płaskownik po łuku w płaszczyźnie xy, szerokość od w0 do w1"""
    w1 = w0 if w1 is None else w1; L = krzywa(pts, krok=.03); n = len(L); T = np.gradient(L, axis=0); T[:, 2] = 0; T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; S = np.stack([T[:, 1], -T[:, 0], T[:, 2] * 0], 1); b = min(th * .28, .008); h = th / 2; v = []
    for i in range(n):
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        for x, z in ((-w, -h + b), (-w, h - b), (-w + b, h), (w - b, h), (w, h - b), (w, -h + b), (w - b, -h), (-w + b, -h)): v.append(L[i] + S[i] * x + np.array([0, 0, z]))
    f = [(i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j) for i in range(n - 1) for j in range(8)] + [tuple(reversed(range(8))), tuple(range(n * 8 - 8, n * 8))]
    return napraw(Siatka(v, f))


def napraw(s):
    """Ustawia ściany na zewnątrz"""
    bm = _do_bmesh(s); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return _z_bmesh(bm, s.kat)


def _vn(x, y, z):
    def h(a, b, c): s = np.sin(a * 127.1 + b * 311.7 + c * 74.7) * 43758.5453; return s - np.floor(s)
    i, j, k = np.floor(x), np.floor(y), np.floor(z); f, g, e = x - i, y - j, z - k; u, v, w = (t * t * (3 - 2 * t) for t in (f, g, e)); m = lambda a, b, t: a + (b - a) * t
    return m(m(m(h(i, j, k), h(i + 1, j, k), u), m(h(i, j + 1, k), h(i + 1, j + 1, k), u), v), m(m(h(i, j, k + 1), h(i + 1, j, k + 1), u), m(h(i, j + 1, k + 1), h(i + 1, j + 1, k + 1), u), v), w)


def szum(p, skala=1.0, z=0.0): p = np.asarray(p, float) * skala + z; return _vn(p[:, 0], p[:, 1], p[:, 2])


def klebek(a, b, c, amp=.2, z=1):
    s = sph(1.0); x, y, q = s.v.T; k = 1 + amp * ((_vn(x * 2.2 + z, y * 2.2, q * 2.2) - .5) * 1.6 + (_vn(x * 6 + z, y * 6, q * 6) - .5) * .7); s.v = np.stack([x * a * k, y * b * k, q * c * k], 1); return s


def box(w, h, d, r=.05, step=None):
    """Prostopadłościan z zaokrąglonymi krawędziami"""
    r = min(r, w / 2.01, h / 2.01, d / 2.01); x, y, z = w / 2, h / 2, d / 2
    s = Siatka([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)])
    if min(w, h, d) <= .016 and max(w, h, d) < .32: return s
    return fazuj(s, r, 4 if r > .05 else 3 if r > .02 else 2, 30)


def extr(outline, depth, o=None):
    """Wyciągnięty obrys w xy, wyśrodkowany w z. o: bevel, crease, holes [{c:[x,y,r]} albo {p:[[x,y]]}]"""
    o = o or {}; bev = min(o.get('bevel', .03), depth * .45); holes = o.get('holes', []); cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = max(1e-4, depth / 2 - bev); cu.bevel_depth = bev; cu.offset = -bev; cu.bevel_resolution = 1 if bev < .02 else 2

    def dodaj(P):
        P = [tuple(q) for i, q in enumerate(P) if not i or math.dist(q, P[i - 1]) > 1e-5]
        if math.dist(P[0], P[-1]) < 1e-5: P = P[:-1]
        s = cu.splines.new('POLY'); s.points.add(len(P) - 1); s.use_cyclic_u = True
        for q, p in zip(s.points, P): q.co = (p[0], p[1], 0, 1)
    dodaj(outline)
    for h in holes:
        if 'c' in h: x, y, r = h['c'][:3]; n = ile(r); dodaj([(x + r * math.cos(i / n * PI2), y + r * math.sin(i / n * PI2)) for i in range(n)])
        else: dodaj(h['p'])
    ob = bpy.data.objects.new('t', cu); me = ob.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); ob.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return _z_bmesh(bm, math.degrees(o.get('crease', .7)) if o.get('crease', .7) > .55 else 32)


def zarys(t, m, esc=0, fine=1):
    """Obrys koła zębatego. Zęby ewolwentowe z zaokrągloną stopą; esc: ostre zęby wychwytowe (znak = kierunek)"""
    p = []
    if esc:
        rp = t * m / 2; ro, ri = rp + m * .9, rp - m * 1.1; prof = [(.02, ri), (.3, ri), (.42, ri + (ro - ri) * .22), (.52, ri + (ro - ri) * .55), (.62, ro), (.68, ro), (.7, ri)]
        for i in range(t):
            q = [((i + (1 - f if esc < 0 else f)) / t * PI2, r) for f, r in prof]; p += reversed(q) if esc < 0 else q
        return [(r * math.cos(a), r * math.sin(a)) for a, r in p], ri, rp
    n = t * fine; M = m / fine; rp = t * m / 2; ro, ri = rp + M * .9, rp - M * 1.1; rb = rp * math.cos(math.radians(20)); inv = lambda r: math.sqrt(max(0, (r / rb) ** 2 - 1)) - math.acos(min(1, rb / r)); pol = math.pi / (2 * n) * .94; k = 3 if n > 60 else 5; bok = []
    for i in range(k + 1): r = max(rb, ri) + (ro - max(rb, ri)) * i / k; bok.append((max(pol * .3, pol + inv(rp) - inv(r)), r))
    if rb > ri: bok = [(bok[0][0] * 1.06, ri + (rb - ri) * .4), *bok]
    bok = [(min(math.pi / n * .92, bok[0][0] * 1.32), ri), *bok]
    for i in range(n): c = (i + .5) / n * PI2; p += [(c - a, r) for a, r in bok] + [(c + a, r) for a, r in reversed(bok)]
    return [(r * math.cos(a), r * math.sin(a)) for a, r in p], ri, rp


def cog(t, m=.05, th=.07, o=None):
    """Koło zębate. o: hole, spokes, rot, fine, esc. Pełne koła dostają toczone zagłębienie między wieńcem a piastą"""
    o = o or {}; esc, fine, sp, hole = o.get('esc', 0), o.get('fine', 1), o.get('spokes', 0), o.get('hole', .025); P, ri, rp = zarys(t, m, esc, fine); M = m if esc else m / fine; ri = rp - M * 1.1; Ri = ri - max(.04, rp * .11); hub = max(.075, rp * .24); aw = .034 + rp * .05; H = [{'c': [0, 0, hole]}]
    if sp and Ri - hub > .06:
        for i in range(sp):
            a, b = i / sp * PI2, (i + 1) / sp * PI2; x = aw / 2 / Ri; y = min(PI2 / sp * .42, aw * .75 / hub); f = min(.03, (Ri - hub) * .2); N = 14
            A = [(Ri * math.cos(a + x + (b - a - 2 * x) * k / N), Ri * math.sin(a + x + (b - a - 2 * x) * k / N)) for k in range(N + 1)] + [(hub * math.cos(b - y - (b - a - 2 * y) * k / 8), hub * math.sin(b - y - (b - a - 2 * y) * k / 8)) for k in range(9)]; H.append({'p': _lagodnie(A, f)})
    g = extr(P, th, {'bevel': min(.007, th * .15), 'holes': H, 'crease': .5}); return g.obroc('z', o.get('rot', 0))


def _lagodnie(P, r):
    """Zaokrągla ostre narożniki zamkniętego wieloboku"""
    n = len(P); o = []
    for i in range(n):
        a, b, c = (np.array(P[(i + k) % n], float) for k in (-1, 0, 1)); u, w = a - b, c - b; lu, lw = np.hypot(*u), np.hypot(*w); kat = math.acos(max(-1, min(1, float(np.dot(u, w) / (lu * lw + 1e-12)))))
        if kat > 2.6: o.append(tuple(b)); continue
        A, C = b + u / lu * min(r, lu * .45), b + w / lw * min(r, lw * .45); o += [tuple((1 - t) ** 2 * A + 2 * t * (1 - t) * b + t * t * C) for t in (0, .33, .67, 1)]
    return o


def thread(r0, r1, p, length, x0=0, hand=1, starts=1):
    """Gwint trapezowy wzdłuż x"""
    if starts > 1: return polacz([thread(r0, r1, p, length, x0 + i * p / starts, hand, 1 / starts) for i in range(int(starts))])
    w = min(1, starts); N = 40; a, b = (-length / 2 - x0) / p * PI2, (length / 2 - x0) / p * PI2; n = int(math.ceil((b - a) / PI2 * N)); v = []
    for i in range(n + 1):
        t = a + (b - a) * i / n; x = x0 + t / PI2 * p; k = min(1, min(i, n - i) / (N * .35)); rc = r0 + (r1 - r0) * k
        for d, r in ((-.37 * w, r0 * .98), (-.17 * w, r0 + (rc - r0) * .93), (-.14 * w, rc), (.14 * w, rc), (.17 * w, r0 + (rc - r0) * .93), (.37 * w, r0 * .98)): v.append((max(-length / 2, min(length / 2, x + d * p)), r * math.cos(t), hand * r * math.sin(t)))
    f = [(i * 6 + j, i * 6 + 6 + j, i * 6 + 7 + j, i * 6 + j + 1) for i in range(n) for j in range(5)]; return Siatka(v, f if hand > 0 else [q[::-1] for q in f])


def bevelCog(t, m, ap, o=None):
    h = ap * .34; g = cog(t, m, h, o).przesun(0, 0, h / 2); k = 1 - g.v[:, 2] / ap; g.v[:, 0] *= k; g.v[:, 1] *= k; return g


def crownCog(t, m, o=None):
    o = o or {}; fine = o.get('fine', 1); rot, sp = o.get('rot', 0), o.get('spokes', 0); t *= fine; m /= fine; R = t * m / 2; w = math.pi * m * .46; l = m * 1.9; g = [ring(R + .03, R * .8 if sp else .03, .035).obroc('x', math.pi / 2).przesun(0, 0, -m - .015)]
    for i in range(sp): g.append(box(R * .7, .05, .03, .01).przesun(R * .35, 0, -m - .015).obroc('z', i / sp * PI2))
    z = fazuj(napraw(Siatka([(-.028, -w / 2, -l / 2), (.028, -w / 2, -l / 2), (.028, w / 2, -l / 2), (-.028, w / 2, -l / 2), (-.028, -w * .28, l / 2), (.028, -w * .28, l / 2), (.028, w * .28, l / 2), (-.028, w * .28, l / 2)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)])), .004, 1)
    for i in range(t): g.append(z.przesun(R, 0, -m + l / 2).obroc('z', rot + (i + .5) / t * PI2))
    return polacz(g)


def shell(w, h, d, t, open='', r=.05):
    """Skrzynka z jednego kawałka, bez nakładających się ścian. open: litery otwartych boków (t d l r f b)"""
    S = {'l': (0, -1), 'r': (0, 1), 'd': (1, -1), 't': (1, 1), 'b': (2, -1), 'f': (2, 1)}; H = (w / 2, h / 2, d / 2); v = []
    for wew in (0, 1):
        for i in range(8):
            z = [1 if i >> k & 1 else -1 for k in range(3)]; v.append([z[k] * (H[k] - (t if wew and next(q for q, e in S.items() if e == (k, z[k])) not in open else 0)) for k in range(3)])
    bok = lambda k, z, o: [o + i for i in range(8) if (i >> k & 1) == (z > 0)]; f = []
    kw = lambda q: [q[0], q[1], q[3], q[2]]
    for q, (k, z) in S.items():
        if q not in open: f += [kw(bok(k, z, 0)), kw(bok(k, z, 8))]; continue
        for n, (k2, z2) in S.items():
            if k2 != k and n not in open: e = [i for i in bok(k, z, 0) if (i >> k2 & 1) == (z2 > 0)]; f.append([e[0], e[1], e[1] + 8, e[0] + 8])
    return fazuj(napraw(Siatka(v, f)), min(r, t * .4), 3, 30)


def dookola(g, n, R, y=0, a0=0): return polacz([g.przesun(R, y, 0).obroc('y', a0 + i / n * PI2) for i in range(n)])


# Napisy: płaszczyzny z UV (0..1)
def plane(w, h): return Siatka([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], [((0, 0), (1, 0), (1, 1), (0, 1))])


def tarcza(R):
    n = ile(R); v = [(0, 0, 0)] + [(R * math.cos(i / n * PI2), R * math.sin(i / n * PI2), 0) for i in range(n)]; u = [(.5 + x / R / 2, .5 + y / R / 2) for x, y, _ in v]; f = [(0, i + 1, (i + 1) % n + 1) for i in range(n)]; return Siatka(v, f, [tuple(u[i] for i in q) for q in f])


def walek(R, h, a0, arc):
    n = 24; v, f, uv = [], [], []
    for i in range(n + 1): a = a0 + arc * i / n; v += [(R * math.sin(a), -h / 2, R * math.cos(a)), (R * math.sin(a), h / 2, R * math.cos(a))]
    for i in range(n): f.append((i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1)); uv.append(((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)))
    return Siatka(v, f, uv)


# Wkręty, nakrętki i kołki obudowy: oś y, łeb nad zerem
def mocowanie(rodzaj):
    ax = lambda y: Matrix.Translation((0, y, 0))
    if rodzaj == 'screw': return [('steel', lathe([[0, -.02], [.1, -.02], [.1, .028], [.088, .046], [.05, .056], [0, .059]])), ('czern', box(.19, .03, .022, .003).m(ax(.046))), ('steel', cyl(.04, .3, .045).m(ax(-.17))), ('steel', thread(.036, .05, .042, .27).obroc('z', math.pi / 2).m(ax(-.18)))]
    if rodzaj == 'nut': return [('brass', fazuj(cyl(.14, .11, .14, 6), .012, 2).m(ax(.04))), ('steel', cyl(.06, .16).m(ax(.06))), ('steel', ring(.17, .065, .02).m(ax(-.015)))]
    return [('wood', lathe([[0, -.02], [.085, -.02], [.085, .03], [.05, .06], [0, .066]])), ('wood', cyl(.05, .3, .055).m(ax(-.16)))]


def z_przepisu(f, a):
    """Bryła z zapisu {f, a} w dane/przepisy"""
    if f == 'mesh': v = np.array(a[0]).reshape(-1, 3); i = a[1] or list(range(len(v))); return Siatka(v, [i[k:k + 3] for k in range(0, len(i), 3)])
    if f == 'T.PlaneGeometry': return plane(a[0]['width'], a[0]['height'])
    if f == 'T.RingGeometry': return tarcza(a[0]['outerRadius'])
    if f == 'T.CylinderGeometry': return walek(a[0]['radiusTop'], a[0]['height'], a[0].get('thetaStart', 0), a[0].get('thetaLength', PI2))
    if f == 'lathe': return lathe(a[0])
    a = [q for q in a]
    while a and a[-1] is None: a.pop()
    return globals()[f](*a)
