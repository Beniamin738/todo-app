"""Młynek do kawy. Na początku bryły pomocnicze wspólne dla: mlynek, waga, toster, klepsydra, antykythera, foliot."""
import math, os, sys
import numpy as np
import bpy
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bryly as B
from bryly import Siatka, polacz, lathe, cyl, ring, tor, sph, box, extr, tube, rod, ile, fazuj, napraw, przeciagnij, krzywa, kolo, thread
PI, PI2 = math.pi, math.pi * 2
T = lambda x=0, y=0, z=0: Matrix.Translation((x, y, z))
R = lambda os_, k: Matrix.Rotation(k, 4, os_.upper())
DO_Z = R('x', PI / 2)    # oś y bryły -> oś z (do patrzącego)
DO_X = R('z', -PI / 2)   # oś y bryły -> oś x


# ---------- bryły pomocnicze ----------
def _ob(s):
    me = bpy.data.meshes.new('t'); me.from_pydata(s.v.tolist(), [], s.f); me.update(); o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); return o


def wytnij(a, *b, op='DIFFERENCE'):
    """a minus wszystkie b (bryły zamknięte)"""
    A, X = _ob(a), _ob(polacz(list(b))); m = A.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.solver = 'EXACT'; m.use_self = len(b) > 1; m.object = X; e = A.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh()
    s = Siatka([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons], None, a.kat); e.to_mesh_clear()
    for o in (A, X): d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
    return s


def rama(w, d, prof, rc=.02, k=3, faza=.012):
    """Jak lathe, ale na planie prostokąta w na d (xz): prof [(odsunięcie na zewnątrz, y)] od dołu do góry. Gdy koniec = początek, powstaje rama"""
    zam = math.dist(prof[0], prof[-1]) < 1e-6; P = B._zaokraglij_profil(prof, faza) if faza else prof; v, n = [], 4 * (k + 1)
    if zam: P = P[:-1]
    for o, y in P:
        a, b = w / 2 + o, d / 2 + o; r = max(1e-4, min(rc + max(0, o) * .5, a, b))
        for q, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for i in range(k + 1): t = q * PI / 2 + i / k * PI / 2; v.append((sx * (a - r) + r * math.cos(t), y, sz * (b - r) + r * math.sin(t)))
    m = len(P); f = [(i * n + j, ((i + 1) % m) * n + j, ((i + 1) % m) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m if zam else m - 1) for j in range(n)]
    if not zam: f += [tuple(range(n)), tuple(reversed(range((m - 1) * n, m * n)))]
    return napraw(Siatka(v, f))


def _wglab(pts, t):
    """Profil przesunięty o t do środka bryły"""
    q = np.array(pts, float); s = np.gradient(q, axis=0); s /= np.linalg.norm(s, axis=1)[:, None]; w = q - np.stack([s[:, 1], -s[:, 0]], 1) * t; w[:, 0] = np.maximum(w[:, 0], 0); return q, w


def sektor(pts, a0, a1, t, krok=.05):
    """Wycinek powłoki obrotowej (jak lathe) między kątami a0 i a1 o grubości t w głąb"""
    p, q = _wglab(pts, t); o = np.vstack([p, q[::-1]]); m = len(o); k = max(3, int(abs(a1 - a0) / krok)); v = []
    for i in range(k + 1): a = a0 + (a1 - a0) * i / k; v += [(r * math.sin(a), y, r * math.cos(a)) for r, y in o]
    f = [(i * m + j, i * m + m + j, i * m + m + (j + 1) % m, i * m + (j + 1) % m) for i in range(k) for j in range(m)] + [tuple(range(m)), tuple(reversed(range(k * m, k * m + m)))]
    return napraw(Siatka(v, f))


def powloka(pts, t):
    """Obrotowa powłoka o grubości t (do środka) z profilu zewnętrznego"""
    p, q = _wglab(pts, t); return lathe([*p.tolist(), *q[::-1].tolist(), p[0].tolist()], faza=.006)


_leb = {}
def leb(r, rodzaj='walec'):
    """Łeb wkręta z prawdziwym nacięciem wzdłuż x; oś y, spód na zerze. Zwraca [(materiał, bryła)]"""
    k = (round(r, 4), rodzaj)
    if k not in _leb:
        h = r * (.72 if rodzaj == 'walec' else .5); p = [[0, -.004], [r * .96, -.004], [r, r * .06], [r, h * .62], [r * .88, h * .92], [0, h]] if rodzaj == 'walec' else [[0, -.004], [r, -.004]] + [[r * math.cos(i / 6 * PI / 2), .1 * h + .9 * h * math.sin(i / 6 * PI / 2)] for i in range(7)]
        n = max(16, min(28, ile(r))); g = lathe(p, n, faza=r * .1); w, gl = r * .24, h * .5
        _leb[k] = [('steel', wytnij(g, box(r * 2.4, gl * 2, w, .0001).przesun(0, h, 0))), ('czern', box(r * 1.7, .004, w * .96, .0001).przesun(0, h - gl + .002, 0))]
    return _leb[k]


KIER = {'z': DO_Z, '-z': R('x', -PI / 2), 'y': Matrix.Identity(4), '-y': R('x', PI), 'x': DO_X, '-x': R('z', PI / 2)}


def wkret(c, x, y, z, r=.04, os_='z', kat=.6, mat=None, rodzaj='walec', podkladka=0):
    """Dodaje do części wkręt: łeb patrzy w stronę os_ ('z', '-z', 'y', '-y', 'x', '-x')"""
    M = T(x, y, z) @ KIER[os_] @ R('y', kat)
    if podkladka: c.dodaj(mat or 'steel', ring(r * 1.5, r * .5, r * .22), T(0, r * .1, 0), M); M = M @ T(0, r * .2, 0)
    for m, g in leb(r, rodzaj): c.dodaj(mat if mat and m == 'steel' else m, g, M)


def nit(r, h=None): h = h or r * .6; return lathe([[0, -.004], [r, -.004]] + [[r * math.cos(i / 5 * PI / 2), h * math.sin(i / 5 * PI / 2)] for i in range(6)], 14, faza=0)


def popraw_wkrety(P, pomin=()):
    """Łby wkrętów z przepisu (walec + czarna kreska) zamienia na łby z prawdziwym nacięciem"""
    for id, c in P.c.items():
        if 'fix' in c.d or id in pomin: continue
        Q = c.d['bryly']; glowy, kreski = [], []
        for i, q in enumerate(Q):
            a, M = q['a'], np.array(q['m']).reshape(4, 4).T
            if q['f'] == 'lathe' and len(a[0]) == 5 and a[0][4][0] == 0 and abs(a[0][0][0] / a[0][1][0] - .7) < .02 and a[0][1][0] < .13 and abs(a[0][4][1] / a[0][1][0] - .72) < .03: glowy.append((i, a[0][1][0], M, q['mat']))
            if q['f'] == 'box' and q['mat'] == 'czern' and abs(a[1] / a[0] - .1512) < .006: kreski.append((i, a[0] / 1.72, M))
        zdjac = set()
        for i, r, M, mat in glowy:
            k = [q for q in kreski if q[0] not in zdjac and abs(q[1] / r - 1) < .06 and np.linalg.norm(q[2][:3, 3] - M[:3, 3]) < r * 1.3]
            if not k: continue
            j, _, N = k[0]; zdjac |= {i, j}; Y = M[:3, 1] / np.linalg.norm(M[:3, 1]); X = N[:3, 0] - Y * np.dot(N[:3, 0], Y); X /= np.linalg.norm(X); W = np.eye(4); W[:3, 0], W[:3, 1], W[:3, 2], W[:3, 3] = X, Y, np.cross(X, Y), M[:3, 3]
            for m, g in leb(r): c.b.append([mat if m == 'steel' else m, g.m(W), 'wkret'])
        c.b = [b for i, b in enumerate(c.b) if i not in zdjac]


def karby(pts, n, gl, od=0, seg=2, ksztalt=None):
    """Toczona bryła z karbami na obwodzie (radełko): promienie większe niż od maleją o gl według ksztalt(faza 0..1) -> 0..1"""
    g = lathe(pts, max(n * seg, 10), faza=.004); r = np.hypot(g.v[:, 0], g.v[:, 2]); a = np.arctan2(g.v[:, 0], g.v[:, 2]) / PI2 * n; f = np.array([(ksztalt or (lambda t: 1 - abs(t * 2 - 1)))(x % 1) for x in np.round(a, 5)]); k = np.where(r > od, 1 - gl * f / np.maximum(r, 1e-6), 1); g.v[:, 0] *= k; g.v[:, 2] *= k; return g


def deska_palce(L, H, t, n, meski, otwor=None, faza=.006):
    """Deska L na H (xy, środek w zerze) z wpustami na palce po bokach; meski: czy skrajny dolny palec sięga końca"""
    p, h = [], H / n; x = lambda i: L / 2 - (0 if (i % 2 == 0) == meski else t)
    for i in range(n): p += [(x(i), -H / 2 + i * h), (x(i), -H / 2 + (i + 1) * h)]
    p += [(-a, b) for a, b in reversed(p)]; q = [a for i, a in enumerate(p) if a != p[i - 1]]; o = []
    for i, b in enumerate(q):  # bez punktów na prostej
        a, c = q[i - 1], q[(i + 1) % len(q)]
        if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) > 1e-9: o.append(b)
    return extr(o, t, {'bevel': faza, 'crease': .5, 'holes': [{'p': otwor}] if otwor else []})


def skrzynka(w, h, d, t, n, otwor=None, faza=.006):
    """Cztery deski łączone na palce, środek w zerze, otwarta z góry i z dołu"""
    f = deska_palce(w, h, t, n, True, otwor, faza).przesun(0, 0, d / 2 - t / 2); b = deska_palce(w, h, t, n, True, None, faza).przesun(0, 0, -d / 2 + t / 2); s = deska_palce(d, h, t, n, False, None, faza).obroc('y', PI / 2)
    return polacz([f, b, s.przesun(w / 2 - t / 2), s.przesun(-w / 2 + t / 2)])


def bruzda(pkt, r=.012, zam=True):
    """Wałek wzdłuż łamanej: narzędzie do żłobienia albo wypukła listewka"""
    return napraw(przeciagnij(np.array(list(pkt) + ([pkt[0]] if zam else []), float), kolo(r, 6), zam))


def ramka_pkt(w, h, wc=.0, x0=0, y0=0, z=0, n=5):
    """Punkty prostokątnej ramki w płaszczyźnie xy z wklęsłymi narożnikami o promieniu wc"""
    o = []
    for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        if not wc: o.append((x0 + sx * w / 2, y0 + sy * h / 2, z)); continue
        for i in range(n + 1): a = PI / 2 * (i / n if q % 2 else 1 - i / n); o.append((x0 + sx * (w / 2 - wc * math.cos(a)), y0 + sy * (h / 2 - wc * math.sin(a)), z))
    return o


def sypkie(w, d, h, z=0, nx=44, nz=54, ziarno=.02):
    """Kupka proszku na planie w na d: spód na zerze, wierzch nierówny"""
    x, y = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-d / 2, d / 2, nz), indexing='ij'); p = np.stack([x.ravel(), y.ravel()], 1); q = np.c_[p[:, 0], np.zeros(len(p)), p[:, 1]]; e = np.minimum(1, np.minimum(w / 2 - abs(p[:, 0]), d / 2 - abs(p[:, 1])) / .12 + .12)
    H = h * (.45 + .4 * np.exp(-((p[:, 0] / w * 2.2) ** 2 + ((p[:, 1] / d + .12) * 2.2) ** 2)) + .35 * B.szum(q, 5, z)) * e + ziarno * (B.szum(q, 38, z + 3) - .5) + ziarno * .7 * (B.szum(q, 90, z + 5) - .5); H = np.maximum(H, .004); n = nx * nz; I = lambda i, j: i * nz + j
    v = np.concatenate([np.c_[p[:, 0], H, p[:, 1]], [[-w / 2, 0, -d / 2], [w / 2, 0, -d / 2], [w / 2, 0, d / 2], [-w / 2, 0, d / 2]]])
    f = [(I(i, j), I(i, j + 1), I(i + 1, j + 1), I(i + 1, j)) for i in range(nx - 1) for j in range(nz - 1)] + [(n, n + 1, n + 2, n + 3), (n, *[I(i, 0) for i in range(nx)], n + 1), (n + 3, *[I(i, nz - 1) for i in range(nx)], n + 2), (n, *[I(0, j) for j in range(nz)], n + 3), (n + 1, *[I(nx - 1, j) for j in range(nz)], n + 2)]
    return napraw(Siatka(v, f))


def tabliczka(w, h, g=.016, wc=.05):
    """Blaszka znamionowa w płaszczyźnie xy (spód z=0): wklęsłe rogi i wypukła ramka"""
    return polacz([extr([q[:2] for q in ramka_pkt(w, h, wc)], g, {'bevel': .004, 'crease': .5}).przesun(0, 0, g / 2), bruzda(ramka_pkt(w - .05, h - .05, wc, z=g), .005)])


def zaluzja(c, mat, x, y, z, w, h=.07, g=.05, tyl=False):
    """Wytłoczony skrzelowy wlot powietrza, otwarty od dołu; patrzy w +z albo (tyl) w -z"""
    M = T(x, y, z) @ (R('y', PI) if tyl else Matrix.Identity(4)); q = [(-.004, h / 2), (g * .45, h * .3), (g * .85, 0), (g, -h * .3), (g, -h / 2), (-.004, -h / 2)]
    c.dodaj(mat, extr(q, w, {'bevel': .008, 'crease': .8}), R('y', -PI / 2), M); c.dodaj('czern', box(w * .93, .004, g * .72, .0001), T(0, -h / 2 - .001, g * .45), M)


def belka(w, h, d, otw=(), faza=.007, r=.02):
    """Płaskownik w xy z zaokrąglonymi rogami i otworami [(x, y, r)]"""
    o = [(sx * (w / 2 - r) + r * math.cos(q * PI / 2 + i * PI / 6), sy * (h / 2 - r) + r * math.sin(q * PI / 2 + i * PI / 6)) for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for i in range(4)]
    return extr(o, d, {'bevel': faza, 'crease': .5, 'holes': [{'c': list(q)} for q in otw]})


def galka(P, id, R_, sruba, gr=(-.04, .026), n=48):
    """Zamienia ząbki pokręteł (dziesiątki klocków) na radełkowany krążek"""
    c = P[id]; c.usun('brass'); a, b = gr; c.dodaj('brass', karby([[0, a], [R_ * .9, a], [R_ * .93, a + .006], [R_ * 1.045, a + .012], [R_ * 1.045, b - .014], [R_ * .93, b - .002], [R_ * .9, b], [0, b]], n, .012, R_), DO_Z)


# ---------- młynek ----------
def popraw(P):
    popraw_wkrety(P)
    # Skrzynka: deski na palce, front z jednego kawałka z otworem na szufladkę, profilowany cokół
    c = P['skrzynka']; c.b = []
    g = skrzynka(2.2, 1.6, 2.2, .14, 8, [(-.7, -.5), (.7, -.5), (.7, .3), (-.7, .3)], .01); r = bruzda(ramka_pkt(1.72, 1.34, .12, z=1.1), .011)
    c.dodaj('paint', wytnij(g, r.obroc('y', PI / 2), r.obroc('y', -PI / 2), r.obroc('y', PI)), T(0, -.8, 0))
    c.dodaj('paint', rama(2.2, 2.2, [(.17, -1.74), (.2, -1.73), (.2, -1.66), (.17, -1.65), (.16, -1.63), (.1, -1.62), (.055, -1.6), (.035, -1.575), (0, -1.57), (-.15, -1.57)], .02))
    N = lathe([[0, -1.87], [.1, -1.87], [.125, -1.85], [.14, -1.82], [.125, -1.785], [.09, -1.77], [.1, -1.755], [.17, -1.75], [.17, -1.735], [0, -1.735]], 20)
    for x in (-1, 1):
        for z in (-1, 1): c.dodaj('brass', N, T(x, 0, z))
    c.dodaj('walnut', wytnij(box(1.92, .05, 1.92, .004), cyl(.4, .2)), T(0, -.45, 0))
    for x in (-.66, .66): c.dodaj('wood', box(.07, .05, 1.86, .008), T(x, -1.265, 0)); c.dodaj('wood', box(.05, .2, 1.86, .008), T(x + math.copysign(.055, x), -1.14, 0))
    c.dodaj('brass', tabliczka(.86, .26, .014, .06), T(0, -.245, 1.1))
    zi = wytnij(sph(1).skaluj(.052, .034, .016), bruzda([(-.06, -.006, .016), (-.02, .004, .016), (.02, -.004, .016), (.06, .006, .016)], .005, False))  # ziarno kawy
    for x, y, k in ((-.05, .012, .5), (.05, .012, -.5), (0, -.045, PI / 2 + .1), (-.15, -.01, -.3), (.15, -.01, .3), (-.24, .012, .4), (.24, .012, -.4)): c.dodaj('brass', zi, R('z', k), T(x, -.245 + y, 1.114))
    for x in (-.36, .36): c.dodaj('brass', nit(.017, .012), DO_Z, T(x, -.245, 1.113))
    for x in (-1, 1):
        for y in (-.1, -1.5): wkret(c, x, y, 1.1, .03, 'z', x + y, 'brass', 'soczewka')

    # Szufladka: front z wypuszczoną płyciną, pudełko na palce, zmielona kawa
    c = P['szuflada']; c.b = []
    c.dodaj('paint', rama(1.34, .74, [(0, -.03), (0, .035), (-.012, .047), (-.055, .047), (-.06, .04), (-.13, .085), (-.14, .09), (-.3, .09)], .012, faza=.004), DO_Z)
    c.dodaj('wood', skrzynka(1.2, .5, 1.5, .06, 5, faza=.004), T(0, -.06, -.78)); c.dodaj('wood', box(1.1, .03, 1.4, .003), T(0, -.27, -.78))
    c.dodaj('coffee', sypkie(1.075, 1.375, .2), T(0, -.256, -.78))
    c.dodaj('brass', lathe([[0, .088], [.17, .088], [.17, .1], [.15, .108], [.145, .116], [.09, .122], [.055, .14], [.05, .17], [.07, .19], [.115, .215], [.13, .26], [.12, .305], [.085, .34], [.04, .352], [.035, .347], [0, .35]]), DO_Z)
    for i in range(4): c.dodaj('brass', nit(.014, .009), T(.125, .112, 0), R('y', PI / 4 + i * PI / 2), DO_Z)

    # Kopuła: podstawa z profilowaną krawędzią i otworem, powłoka z klapką do zasypywania, kołnierz na gwoździkach
    c = P['pokrywa']; c.b = []
    c.dodaj('paint', wytnij(rama(2.4, 2.4, [(-.1, -.07), (-.04, -.07), (-.035, -.05), (0, -.04), (0, .02), (-.012, .032), (-.03, .04), (-.05, .062), (-.065, .07), (-.2, .07)], .025, faza=.006), cyl(.84, 1)))
    k = lambda y: .915 * math.sqrt(max(0, 1 - ((y - .2) / .83) ** 2))  # promień kopuły na wysokości y
    luk = [[k(y), y] for y in .2 + .83 * np.sin(np.linspace(0, math.asin(.9), 16))]
    c.dodaj('brass', powloka([[1.02, .072], [1.02, .1], [1.0, .115], [.955, .12], [.94, .135], [.915, .15], *luk[:-1], [.33, .97], [.29, 1.0], [.29, 1.02], [.3, 1.03], [.24, 1.045], [.235, 1.1], [.215, 1.14], [.16, 1.16], [.125, 1.16]], .028))
    c.dodaj('brass', tor(.905, .022), R('x', PI / 2), T(0, .2, 0)); c.dodaj('brass', tor(.3, .018), R('x', PI / 2), T(0, 1.005, 0))
    c.dodaj('steel', ring(.128, .068, .2), T(0, 1.06, 0)); c.dodaj('brass', karby([[.235, 1.05], [.258, 1.055], [.258, 1.09], [.235, 1.095]], 48, .01, .24))
    for i in range(12): c.dodaj('brass', nit(.02, .014), T(.985, .116, 0), R('y', i / 12 * PI2 + .13))
    y0, y1, a = .33, .8, .32; pas = lambda a0, b0, da, wys, gr: sektor([[k(y) + wys, y] for y in np.linspace(a0, b0, 12 if b0 - a0 > .1 else 4)], a - da, a + da, gr); nach = lambda y: R('x', -math.asin((y - .2) / .83) * .95)
    c.dodaj('brass', pas(y0, y1, .42, .02, .03)); c.dodaj('brass', pas(y0 - .03, y0 + .012, .95, .034, .05)); c.dodaj('brass', pas(y1 - .012, y1 + .026, .95, .03, .05))
    for s in (-1, 1):
        c.dodaj('brass', pas(y0 + .012, y1 - .012, .02, .033, .02), R('y', s * .36))  # wzmocnione krawędzie klapki
        for y, w in ((y0 - .009, .034), (y1 + .007, .03)): c.dodaj('steel', nit(.013, .009), DO_Z, nach(y), T(0, y, k(y) + w - .002), R('y', a + s * .9))
    c.dodaj('brass', lathe([[0, 0], [.06, 0], [.06, .008], [.025, .016], [.02, .04], [.045, .06], [.05, .085], [.035, .11], [0, .118]]), DO_Z, nach(.56), T(0, .56, k(.56) + .015), R('y', a))

    # Korba: odkuwany płaskownik z okiem, toczony uchwyt na sworzniu
    c = P['korba']; c.b = []
    c.dodaj('steel', lathe([[0, -.07], [.13, -.07], [.15, -.055], [.15, .035], [.135, .05], [.12, .055], [.115, .07], [0, .07]]))
    c.dodaj('steel', box(.09, .36, .09, .01), T(0, -.24, 0)); c.dodaj('steel', cyl(.045, .1), T(0, -.44, 0))
    L = krzywa([[.08, 0, 0], [.22, .02, 0], [.45, .115, 0], [.85, .03, 0], [1.1, .035, 0], [1.24, .08, 0]], krok=.025); q = [(-1, -.75), (-1, .75), (-.55, 1), (.55, 1), (1, .75), (1, -.75), (.55, -1), (-.55, -1)]
    c.dodaj('steel', napraw(przeciagnij(L, [(a * .024, b * .062) for a, b in q], skala=lambda t: 1.12 - .34 * t)))
    c.dodaj('steel', lathe([[.03, .05], [.085, .05], [.095, .06], [.095, .1], [.085, .11], [.03, .11], [.03, .05]]), T(1.3, 0, 0))
    c.dodaj('steel', lathe([[0, .012], [.045, .014], [.062, .03], [.062, .05], [.034, .051], [.034, .15], [0, .15]]), T(1.3, 0, 0))
    c.dodaj('brass', lathe([[.03, .114], [.1, .114], [.108, .122], [.108, .142], [.095, .158], [.092, .2], [.03, .2], [.03, .114]]), T(1.3, 0, 0))
    c.dodaj('wood', lathe([[.03, .165], [.105, .17], [.118, .19], [.1, .215], [.098, .23], [.135, .3], [.165, .39], [.168, .45], [.15, .53], [.112, .585], [.1, .6], [.106, .615], [.098, .635], [.06, .652], [.03, .655], [.03, .165]], faza=.008), T(1.3, 0, 0))
    c.dodaj('steel', lathe([[0, .645], [.05, .645], [.046, .66], [.025, .672], [0, .675]]), T(1.3, 0, 0))

    # Wnętrze: wykładzina z otworem na szufladkę, blat z lejkiem
    c = P['wysc']; c.b = []; c.dodaj('walnut', wytnij(skrzynka(1.916, 1.43, 1.916, .018, 6, faza=.003), box(1.42, .82, .4, .001).przesun(0, -.155, .96)), T(0, .055, 0))
    c.dodaj('walnut', box(1.88, .02, 1.88, .002), T(0, -.65, 0))
    c = P['spod']; c.usun('podklad', 'box'); c.usun('coffee')
    c.dodaj('podklad', wytnij(box(1.9, 1.9, .05, .012), cyl(.47, 1).m(DO_Z)), T(0, 0, -.06))
    wkret(c, .84, -.84, -.035, .055, 'z', 1.1)
    c.dodaj('iron', lathe([[.5, -.03], [.47, -.03], [.4, -.2], [.4, -.24], [.415, -.24], [.415, -.2], [.485, -.045], [.5, -.045], [.5, -.03]]), DO_Z)
    c.dodaj('coffee', sypkie(.5, .5, .05, 4, 26, 26).m(DO_Z), T(0, 0, -.21))
    for i in range(16): t = i * 2.4; r_ = .74 + .1 * ((i * 7) % 5) / 5; c.dodaj('coffee', box(.026, .016, .02, .006), R('z', i), R('y', i * 2), T(r_ * math.cos(t), r_ * math.sin(t), -.03))
    # Wał: czworokąt, gwint i pierścień
    c = P['wal']; c.usun('brass'); c.dodaj('brass', lathe([[.045, -.024], [.085, -.024], [.092, -.012], [.092, .012], [.085, .024], [.045, .024], [.045, -.024]]), DO_Z, T(0, 0, -.04)); wkret(c, .088, 0, -.04, .014, 'x')
    c = P['slimak']; c.usun('iron'); c.dodaj('iron', lathe([[.05, -.155], [.088, -.155], [.092, -.148], [.079, -.14], [.079, .14], [.092, .155], [.088, .165], [.05, .165], [.05, -.155]]), DO_Z)
    # Żarna: żłobiony stożek i pierścień z zębami piłowymi
    c = P['zarno']; c.b = []; n, m = 168, 20; v = []
    for j in range(m + 1):
        s = j / m; y = -.1 + .26 * s; r = .418 - .225 * s ** .85
        for i in range(n): f = i / n * 12 % 1; h = f / .78 if f < .78 else (1 - f) / .22; q = r - .034 + .036 * h ** 1.3; t = (i / n - s * .13) * PI2; v.append((q * math.cos(t), q * math.sin(t), y))
    c.dodaj('iron', napraw(Siatka(v, [(j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i) for j in range(m) for i in range(n)] + [tuple(range(n)), tuple(range(m * n, m * n + n))])))
    c.dodaj('iron', lathe([[.1, -.13], [.4, -.13], [.415, -.12], [.415, -.1], [.1, -.1], [.1, -.13]]), DO_Z); c.dodaj('steel', lathe([[.05, .14], [.14, .14], [.14, .155], [.13, .163], [.05, .163], [.05, .14]]), DO_Z)
    c = P['wieniec']; c.usun('iron'); c.usun('steel', 'box'); c.usun('steel', 'ring'); n = 26
    g = lathe([[.462, -.12], [.655, -.12], [.655, -.09], [.63, -.075], [.63, .05], [.7, .065], [.7, .12], [.56, .12], [.5, .105], [.462, .02], [.462, -.12]], n * 7, faza=.008); r = np.hypot(g.v[:, 0], g.v[:, 2]); f = np.round(np.arctan2(g.v[:, 0], g.v[:, 2]) / PI2 * n, 4) % 1; q = 1 + np.where(r < .53, .04 * np.where(f < .8, f / .8, (1 - f) / .2), 0) / r; g.v[:, 0] *= q; g.v[:, 2] *= q; c.dodaj('iron', g, DO_Z)
    for i in range(3): c.dodaj('iron', box(.05, .16, .1, .012), T(.64, 0, -.03), R('z', i / 3 * PI2 + 2.5))
    # Poprzeczka: odlew z żebrem i tuleją
    c = P['poprz']; k3 = math.atan2(-.4, .81)
    for s in (-1, 1): c.dodaj('iron', box(.56, .03, .05, .01), T(s * .42, 0, .03), R('z', k3))
    c.usun('mosiadz'); c.usun('steel', 'cyl'); c.dodaj('iron', lathe([[.07, .0], [.135, .0], [.13, .03], [.11, .05], [.07, .05], [.07, 0]]), DO_Z); c.dodaj('mosiadz', lathe([[.053, -.05], [.075, -.05], [.075, .055], [.068, .064], [.053, .064], [.053, -.05]]), DO_Z)
    c = P['poprz_n']; c.b = []
    for x, y in ((-.81, .4), (.81, -.4)): c.dodaj('brass', lathe([[0, -.33], [.075, -.33], [.075, -.3], [.055, -.29], [.05, .24], [.065, .255], [.065, .33], [0, .33]]), DO_Z, T(x, y, .3))
    # Nakrętka grubości: falisty obwód
    c = P['regul']; c.usun('brass'); c.dodaj('brass', karby([[0, -.05], [.2, -.05], [.21, -.038], [.21, .036], [.2, .05], [.176, .052], [.17, .048], [0, .048]], 22, .03, .18, 8, lambda t: .5 - .5 * math.cos(t * PI2)), DO_Z)
    c = P['zatrzask']; c.usun('steel', 'box'); c.dodaj('steel', rama(.15, .1, [(0, -.01), (0, .006), (-.006, .01), (-.03, .01)], .012, faza=0), DO_Z, T(-.2, -.02, .015))
