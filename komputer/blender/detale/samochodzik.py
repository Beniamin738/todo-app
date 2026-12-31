"""Blaszany samochodzik: tłoczona karoseria z błotnikami, kabina z prawdziwymi oknami i fotelami, atrapa, zderzaki, koła z bieżnikiem."""
import math
import numpy as np
import bmesh
from mathutils import Matrix, Vector
import bryly as B
from detale.lampa import H, PI2, T, R, na, gl, falisty, drut, lekko, _scal

AZ = lambda g: g.obroc('x', H)
AX = lambda g: g.obroc('z', -H)
ARC, YK = .51, -.68  # nadkole: promień i wysokość środka


def skorupa(g, t):
    """Blacha o grubości t: do otwartej powierzchni dokłada wewnętrzną stronę i brzegi"""
    bm = _scal(g); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    if sum(f.normal.dot(f.calc_center_median() - Vector((-.2, -.3, 0))) for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.normal_update()
    n = len(bm.verts); bm.verts.index_update(); v = [p.co[:] for p in bm.verts] + [(p.co - p.normal * t)[:] for p in bm.verts]; f = [[q.index for q in w.verts] for w in bm.faces]; f += [[q + n for q in reversed(w)] for w in f]
    for e in bm.edges:
        if e.is_boundary: l = e.link_loops[0]; a, b = l.vert.index, l.link_loop_next.vert.index; f.append([b, a, a + n, b + n])
    bm.free(); return B.Siatka(v, f)


# --- bryła nadwozia: przekroje wzdłuż x
_k = B.krzywa([[-2.01, -.62, 0], [-2.0, -.36, 0], [-1.94, -.12, 0], [-1.8, .04, 0], [-1.55, .095, 0], [-1.2, .105, 0], [-.3, .11, 0], [.6, .105, 0], [1.1, .09, 0], [1.5, .06, 0], [1.75, .0, 0], [1.9, -.11, 0], [1.98, -.32, 0], [2.0, -.62, 0]], krok=.01)
top = lambda x: float(np.interp(x, _k[:, 0], _k[:, 1]))
szer = lambda x: .83 * (1 - .27 * (max(0, abs(x) - 1.25) / .75) ** 2.6)
rog = lambda x: min(.15, (top(x) + .62) * .6)


def gora(x, z):
    """Wysokość blachy nad punktem (x, z)"""
    q = min(1, abs(z) / szer(x)); return top(x) - rog(x) * (1 - max(0, 1 - q ** 3.2) ** (1 / 3.2)) - .012 * q * q


def bok(x, y):
    """Pół szerokości na wysokości y"""
    ys = top(x) - rog(x)
    if y > ys: return szer(x) * max(0, 1 - min(1, (y - ys) / rog(x)) ** 3.2) ** (1 / 3.2)
    return szer(x) * (1 - .035 * ((ys - y) / .5) ** 2)


def nos(y, z, s):
    """x blachy na przodzie (s=1) albo tyle (s=-1)"""
    a, b = s * 1.3, s * 2.0
    for _ in range(26):
        m = (a + b) / 2
        if gora(m, z) > y: a = m
        else: b = m
    return a


def nadwozie():
    xs = set(np.round(np.linspace(-.62, .62, 7), 4))
    for c in (-1.2, 1.2): xs |= {round(c + ARC * math.cos(a), 4) for a in np.linspace(.118, math.pi - .118, 17)}
    for s in (-1, 1): xs |= {round(s * q, 4) for q in (1.76, 1.81, 1.86, 1.9, 1.935, 1.96, 1.98, 1.992, 1.999)}
    xs = sorted(xs); v = []; nA, nB = 5, 9; m = 2 * (nA + nB) + 1
    for x in xs:
        yb = -.62
        for c in (-1.2, 1.2):
            if abs(x - c) < ARC: yb = max(yb, YK + math.sqrt(ARC ** 2 - (x - c) ** 2))
        T_, r = top(x), rog(x); ys = max(yb + .001, T_ - r); L = [(yb + (ys - yb) * j / nA, 0) for j in range(nA)]; half = [(y, bok(x, y)) for y, _ in L]
        for j in range(nB + 1):
            f = j / nB * H; z = szer(x) * math.cos(f) ** (2 / 3.2); half.append((gora(x, z) if j else ys, z))
        v += [(x, y, z) for y, z in half] + [(x, y, -z) for y, z in half[-2::-1]]
    f = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(len(xs) - 1) for j in range(m - 1)]
    return skorupa(B.Siatka(v, f), .022)


def blotnik(c, s):
    """Tłoczony garb nad kołem z zawiniętą krawędzią"""
    th = np.linspace(.10, math.pi - .10, 29); v = []; pr = [(ARC - .006, .905, 0), (ARC - .012, .935, 0), (ARC, .952, 0)] + [(ARC + .15 * q, None, q) for q in (.12, .3, .5, .7, .86, 1)]
    for a in th:
        for r, z, q in pr:
            x, y = c + r * math.cos(a), YK + r * math.sin(a); y = max(y, -.63) if r > ARC else y; zb = bok(max(-1.98, min(1.98, x)), min(y, .0)) - .006; k = math.cos(q * H) ** 1.1 if q < 1 else 0; e = min(1, (a - .1) / .5 + .55, (math.pi - .1 - a) / .5 + .55)
            z = zb + (.956 * e + .83 * (1 - e) - zb) * k if z is None else z * e + (z - .125) * (1 - e); v.append((x, y, s * z))
    m = len(pr); return skorupa(B.Siatka(v, [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(len(th) - 1) for j in range(m - 1)]), .014)


# --- kabina: obrys zaokrąglonego prostokąta na wysokości h, u = numer odcinka + położenie na nim
def kab(u, h, d=0):
    """Punkt kabiny. Odcinki: 0 przód, 1 róg, 2 bok +z, 3 róg, 4 tył, 5 róg, 6 bok -z, 7 róg. d: odsunięcie na zewnątrz"""
    hh = min(h, .64); w = float(np.interp(hh, [.06, .3, .64], [.69, .665, .575])); xf = float(np.interp(hh, [.06, .2, .64], [.82, .755, .46])); xb = float(np.interp(hh, [.06, .2, .45, .64], [-1.47, -1.44, -1.3, -1.1])); rc = .15; k = 1.0; y = h
    if h > .64: f = min(1, (h - .64)) * H; k = max(0, math.cos(f)) ** .72; y = .64 + .222 * math.sin(f) ** .85  # dach: h od .64 do 1.64
    s, q = int(u) % 8, u - int(u); a = lambda x0, z0, a0: (x0 + rc * math.cos(a0 + q * H), z0 + rc * math.sin(a0 + q * H)); x1, x0, z1 = xf - rc, xb + rc, w - rc
    if s == 0: z = -z1 + 2 * z1 * q; x = xf + .05 * (1 - (z / z1) ** 2)
    elif s == 1: x, z = a(x1, z1, 0)
    elif s == 2: x, z = x1 + (x0 - x1) * q, w + .02 * math.sin(math.pi * q)
    elif s == 3: x, z = a(x0, z1, H)
    elif s == 4: z = z1 - 2 * z1 * q; x = xb - .06 * (1 - (z / z1) ** 2)
    elif s == 5: x, z = a(x0, -z1, 2 * H)
    elif s == 6: x, z = x0 + (x1 - x0) * q, -w - .02 * math.sin(math.pi * q)
    else: x, z = a(x1, -z1, 3 * H)
    xm = -.36; n = Vector((x - xm, 0, z * 1.6)).normalized(); return (xm + (x - xm) * k + n.x * d, y, z * k + n.z * d)


OKNA = [(.03, .97, 0), (2.05, 2.47, 2), (2.56, 2.96, 2), (4.04, 4.96, 4), (6.04, 6.44, 6), (6.53, 6.95, 6)]  # boczne szyby w lustrzanym układzie
H0, H1 = .185, .605


def kabina():
    us = [.03, .2, .35, .5, .65, .8, .97] + [1 + i / 5 for i in range(6)] + [2.05, 2.19, 2.33, 2.47, 2.56, 2.69, 2.83, 2.96] + [3 + i / 5 for i in range(6)] + [4.04, 4.2, 4.35, 4.5, 4.65, 4.8, 4.96] + [5 + i / 5 for i in range(6)] + [6.04, 6.17, 6.31, 6.44, 6.53, 6.67, 6.81, 6.95] + [7 + i / 5 for i in range(6)]
    hs = [.06, .12, H0, .3, .41, .51, H1, .64] + [.64 + q for q in (.1, .22, .36, .5, .64, .78, .9, .97)]; n = len(us); v = [kab(u, h) for h in hs for u in us]; f, g = [], {}
    for i in range(len(hs) - 1):
        for j in range(n):
            q = (i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j); a, b = us[j], us[(j + 1) % n]
            if hs[i] >= H0 and hs[i + 1] <= H1 and any(o0 <= a and b <= o1 for o0, o1, _ in OKNA): continue
            f.append(q)
    f.append(tuple((len(hs) - 1) * n + j for j in range(n))); return skorupa(B.Siatka(v, f), .024)


def szyba(o0, o1):
    U, V = np.linspace(o0 - .015, o1 + .015, 9), np.linspace(H0 - .015, H1 + .015, 6); v = [kab(u, h, -.012) for h in V for u in U]; n = len(U)
    return skorupa(B.Siatka(v, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(V) - 1) for j in range(n - 1)]), .008)


def ramka(o0, o1, r=.0105):
    L = []; hu = min(.05, (o1 - o0) * .09); hh = .035
    for u, h, a0 in ((o1 - hu, H1 - hh, 0), (o0 + hu, H1 - hh, 1), (o0 + hu, H0 + hh, 2), (o1 - hu, H0 + hh, 3)):
        for t in (0, .5, 1): a = (a0 + t) * H; L.append(kab(u + hu * 1.15 * math.cos(a), h + hh * 1.2 * math.sin(a), .004))
    return drut(L, r, True, .05, 7)


def linia(L, r=.0045): return drut(L, r, krok=.06, n=5)


@lekko
def popraw(P):
    # --- karoseria
    c = P['karoseria']; nap = [q for q in c.b if q[0].startswith('decal')]; c.b = nap
    c.dodaj('paint', nadwozie()); c.dodaj('paint', kabina())
    for x in (-1.2, 1.2):
        for s in (-1, 1): c.dodaj('paint', blotnik(x, s))
    for o0, o1, _ in OKNA: c.dodaj('window', szyba(o0, o1)); c.dodaj('chrome', ramka(o0, o1, .013 if _ in (0, 4) else .0105))
    c.dodaj('chrome', drut([kab(u, .655, .004) for u in np.arange(0, 8, .25)], .012, True, .07, 7)); c.dodaj('black', drut([kab(u, .105, .004) for u in np.arange(0, 8, .25)], .012, True, .09, 6))
    # wnętrze: fotele, deska, kierownica
    c.dodaj('black', B.box(1.75, .03, 1.15, .01).przesun(-.36, .115, 0))
    for x, w in ((.02, .46), (.02, -.46), (-.78, 0)):
        sz = .4 if w else .95; z = .27 * (1 if w > 0 else -1) if w else 0
        c.dodaj('leather', B.box(.36, .13, sz, .05).przesun(x, .19, z)); c.dodaj('leather', B.box(.12, .36, sz, .05).obroc('z', .2).przesun(x - .2, .34, z))
    c.dodaj('black', B.box(.12, .13, 1.0, .04).przesun(.56, .19, 0)); c.dodaj('cream', B.tor(.105, .011).obroc('y', H).obroc('z', .5).przesun(.38, .31, .27)); c.dodaj('steel', B.rod((.38, .31, .27), (.55, .22, .27), .012))
    # podsadki pod wkręty
    for x, z, y in ((1.72, .72, .02), (1.72, -.72, .02), (-1.72, .72, .08), (-1.72, -.72, .08)): c.dodaj('paint', B.lathe([[0, -.3], [.13, -.3], [.12, -.1], [.106, -.03], [.098, -.017], [0, -.016]], 28, .008), na((x, y, z), (math.copysign(.25, x), 1, 0)))
    # reflektory w opływowych gondolach
    for z in (-.5, .5):
        M = T((0, -.16, z)); c.dodaj('paint', AX(B.lathe([[0, 1.36]] + gl([[.05, 1.4], [.13, 1.52], [.178, 1.7], [.188, 1.86]], .06) + [[.186, 1.9], [0, 1.9]], 36, .003)), M)
        c.dodaj('chrome', AX(B.lathe([[.15, 1.885], [.196, 1.885], [.203, 1.9], [.2, 1.925], [.186, 1.945], [.165, 1.95], [.158, 1.94]] + gl([[.15, 1.925], [.1, 1.885], [.03, 1.866]], .03) + [[0, 1.865]], 40, .003)), M)
        c.dodaj('glass', AX(B.lathe([[0, 1.932], [.162, 1.932]] + gl([[.16, 1.945], [.12, 1.985], [.06, 2.006], [0, 2.012]], .03), 32, 0)), M); c.dodaj('glowN', B.sph(.026).przesun(1.91, 0, 0), M)
        # tylne lampy
        x = nos(-.25, z, -1); n = na((x, -.25, z), (-1, .12, math.copysign(.22, z))); c.dodaj('chrome', B.lathe([[.05, -.04], [.092, -.04], [.096, .0], [.09, .022], [.076, .026], [.05, .02]], 28, .004), n); c.dodaj('red', B.lathe([[0, 0], [.076, 0], [.076, .026]] + gl([[.07, .036], [.045, .056], [0, .064]], .015), 24, 0), n)
    # atrapa chłodnicy
    kz = np.linspace(-1, 1, 13); czolo = lambda zz, yy, d: (nos(yy, zz, 1) + d, yy, zz)
    hg = lambda zz: .125 * max(0, 1 - (abs(zz) / .40) ** 2.6) ** .5
    v = [czolo(q * .385, -.37 + e * hg(q * .385) * .96, .004) for e in (-1, 0, 1) for q in kz]; c.dodaj('czern', skorupa(B.Siatka(v, [(i * 13 + j, i * 13 + j + 1, i * 13 + 14 + j, i * 13 + 13 + j) for i in range(2) for j in range(12)]), .004))
    c.dodaj('chrome', drut([czolo(.4 * math.copysign(abs(math.cos(a)) ** .75, math.cos(a)), -.37 + .128 * math.sin(a), .008) for a in np.arange(28) / 28 * PI2], .019, True, .05, 8))
    for i in range(5): y = -.45 + i * .04; w = .4 * (1 - min(.99, abs(y + .37) / .128) ** 2) ** .385 * .97; c.dodaj('chrome', drut([czolo(q * w, y, .014) for q in (-1, -.5, 0, .5, 1)], .0095, krok=.1, n=6))
    c.dodaj('chrome', drut([czolo(0, y, .02) for y in (-.49, -.43, -.37, -.31, -.25)], .016, krok=.05))
    # ozdoba i listwa maski, linie podziału, listwy boczne, klamki, wycieraczki
    c.dodaj('chrome', B.przeciagnij(B.krzywa([[x, gora(x, 0) + .006, 0] for x in (.86, 1.1, 1.35, 1.6, 1.78, 1.88)], krok=.05), [(.6 * math.cos(a), math.sin(a)) for a in np.arange(8) / 8 * PI2], skala=lambda t: .009 + .012 * t))
    c.dodaj('chrome', B.sph(1).skaluj(.12, .028, .026).przesun(1.72, gora(1.72, 0) + .034, 0))
    for s in (-1, 1):
        w = lambda x, z: [x, gora(x, z) + .0015, z * s]
        c.dodaj('czern', linia([w(.9, 0), w(.9, .3), w(.94, .47), w(1.08, .53), w(1.4, .5), w(1.66, .42), w(1.82, .3), w(1.86, .15), w(1.87, 0)]))
        c.dodaj('czern', linia([w(-1.55, 0), w(-1.55, .3), w(-1.6, .44), w(-1.76, .46), w(-1.9, .43), [nos(-.3, .4, -1) - .0015, -.3, .4 * s], [nos(-.42, .33, -1) - .0015, -.42, .33 * s], [nos(-.44, 0, -1) - .0015, -.44, 0]]))
        b = lambda x, y: [x, y, s * (bok(x, y) + .0012)]
        c.dodaj('czern', linia([b(.6, .02), b(.61, -.1), b(.58, -.28), b(.5, -.46), b(.4, -.53), b(0, -.535), b(-.36, -.53), b(-.42, -.45), b(-.43, -.2), b(-.42, .02)]))
        L = [[x, -.035 - .02 * abs(x) ** 2 * .3, s * (bok(x, -.035 - .006 * x * x) + .004)] for x in np.linspace(-1.75, 1.72, 13)]; c.dodaj('chrome', B.przeciagnij(B.krzywa(L, krok=.09), [(.55 * math.cos(a), math.sin(a)) for a in np.arange(8) / 8 * PI2] if 0 else B.kolo(1, 7), skala=lambda t: .006 + .012 * min(1, 5 * t, 5 * (1 - t))))
        z0 = bok(-.3, -.1); c.dodaj('chrome', B.box(.17, .028, .018, .008).przesun(-.29, -.1, s * (z0 + .03))); c.dodaj('chrome', AZ(B.cyl(.014, .04)).przesun(-.355, -.1, s * (z0 + .01))); c.dodaj('chrome', AZ(B.lathe([[0, -.02], [.024, -.02], [.024, .006], [0, .01]], 16, .002)).skaluj(1, 1, s).przesun(-.225, -.1, s * (z0 + .008)))
        q = [kab(.5 + s * .1, .16, .02), kab(.5 + s * .16, .3, .022), kab(.5 + s * .24, .43, .018)]; c.dodaj('steel', drut(q, .006, krok=.05, n=6)); c.dodaj('czern', drut([kab(.5 + s * .1, .33, .012), kab(.5 + s * .22, .4, .012), kab(.5 + s * .36, .46, .012)], .007, krok=.06, n=6)); c.dodaj('chrome', B.sph(.017).przesun(*kab(.5 + s * .1, .16, .015)))
        # tarcza numeru: emaliowana blaszka z rantem
        zt = .845; c.dodaj('white', AZ(B.lathe([[0, -.03], [.243, -.03], [.243, .004], [.236, .012], [0, .012]], 48, .002)).skaluj(1, 1, s).przesun(0, -.3, s * zt))
    c.dodaj('chrome', B.box(.05, .035, .2, .012).przesun(nos(-.2, 0, -1) - .02, -.2, 0)); c.dodaj('white', B.box(.012, .13, .36, .004).obroc('z', -.04).przesun(nos(-.5, 0, -1) - .012, -.525, 0))
    c.dodaj('brass', B.lathe([[.052, .845], [.15, .845], [.155, .855], [.14, .872], [.1, .876], [.09, .884], [.052, .884]], 32, .003).przesun(-.45, 0, 0))
    podwozie(P['podwozie'])
    for id, s in (('k1', 1), ('k2', -1), ('k3', 1), ('k4', -1)): kolo_(P[id], s)
    # --- kluczyk z jednej blachy
    c = P['kluczyk']; c.b = []
    c.dodaj('brass', B.lathe([[0, -.1], [.05, -.1], [.05, -.045], [.105, -.04], [.112, -.03], [.112, .025], [.1, .04], [.06, .046], [.05, .06], [.05, .4], [.062, .42], [.062, .62], [.045, .65], [0, .655]], 32, .004))
    ob = gl([[.0, .075], [.06, .1], [.16, .185], [.27, .205], [.39, .15], [.435, .02], [.4, -.1], [.31, -.17], [.18, -.165], [.07, -.1], [0, -.08]], .045); ob = ob[:-1] + [[-x, y] for x, y in reversed(ob)][:-1]
    dz = [[.27, .115], [.345, .07], [.355, -.005], [.305, -.075], [.22, -.08], [.165, -.025], [.175, .06], [.27, .115]]
    c.dodaj('brass', B.extr(ob, .07, {'bevel': .018, 'holes': [{'p': gl([[s * x, y] for x, y in dz], .035)[:-1]} for s in (-1, 1)]}).przesun(0, .62, 0))


def podwozie(c):
    c.b = []
    ob = B._lagodnie([(-1.95, -.6), (-1.75, -.74), (-1.72, -.74), (-1.71, -.56), (-.69, -.56), (-.68, -.74), (.68, -.74), (.69, -.56), (1.71, -.56), (1.72, -.74), (1.75, -.74), (1.95, -.6), (1.95, .6), (1.75, .74), (1.72, .74), (1.71, .56), (.69, .56), (.68, .74), (-.68, .74), (-.69, .56), (-1.71, .56), (-1.72, .74), (-1.75, .74), (-1.95, .6)], .05)
    c.dodaj('black', B.extr(ob, .1, {'bevel': .014}).obroc('x', H).przesun(0, -.72, 0))
    for z in (-.38, .38): c.dodaj('black', B.box(3.2, .04, .09, .015).przesun(0, -.785, z))
    for x in (-.45, 0, .45): c.dodaj('black', B.box(.07, .03, .6, .012).przesun(x, -.78, 0))
    for x in (-1.2, 1.2):
        c.dodaj('steel', AZ(B.lathe([[0, -.86], [.035, -.86], [.042, -.85], [.042, .85], [.035, .86], [0, .86]], 20, .003)).przesun(x, -.74, 0))
        for z in (-.5, .5): c.dodaj('blacha', B.box(.16, .1, .03, .008).przesun(x, -.79, z)); c.dodaj('brass', AZ(B.lathe([[.042, -.03], [.062, -.03], [.062, .03], [.042, .03]], 20, .003)).przesun(x, -.74, z))
    pr = [(.0, -.078), (.014, -.066), (.026, -.04), (.032, 0), (.026, .04), (.014, .066), (0, .078), (-.012, .07), (.008, .03), (.014, 0), (.008, -.03), (-.012, -.07)]
    for s in (-1, 1):  # zderzaki: wypukła listwa zawinięta na rogach
        L = B.krzywa([[1.62, 0, -.97], [1.8, 0, -.95], [1.93, 0, -.84], [2.015, 0, -.55], [2.045, 0, 0], [2.015, 0, .55], [1.93, 0, .84], [1.8, 0, .95], [1.62, 0, .97]], krok=.075); T_ = np.gradient(L, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; m = len(pr); v = []
        for p, t in zip(L, T_): n = np.array([t[2], 0, -t[0]]); v += [p + n * a + np.array([0, b - .62, 0]) for a, b in pr]
        g = B.napraw(B.Siatka(v, [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(len(L) - 1) for j in range(m)] + [tuple(range(m)), tuple(range(len(v) - m, len(v)))])); c.dodaj('chrome', g if s > 0 else g.skaluj(-1, 1, 1))
        for z in (-.45, .45):
            c.dodaj('chrome', B.lathe([[0, -.15], [.035, -.148], [.052, -.12], [.055, 0], [.05, .1], [.035, .14], [.015, .155], [0, .157]], 20, .004).skaluj(1.0, 1, .95).przesun(s * 2.06, -.6, z)); c.dodaj('steel', B.box(.2, .05, .06, .01).przesun(s * 1.96, -.66, z))
    for s in (-1, 1):  # stopnie z gumowymi ryflami
        c.dodaj('chrome', B.box(1.3, .05, .2, .02).przesun(0, -.69, s * .84))
        for i in range(5): c.dodaj('rubber', B.box(1.2, .012, .016, .004).przesun(0, -.663, s * (.775 + i * .032)))
    c.dodaj('steel', B.tube([[-.5, -.8, .22], [-1.0, -.82, .22], [-1.6, -.8, .28], [-2.06, -.79, .3]], .032)); c.dodaj('steel', B.lathe([[0, -.24], [.05, -.24], [.075, -.2], [.075, .2], [.05, .24], [0, .24]], 20, .008).obroc('z', H).przesun(-.8, -.815, .22))


def kolo_(c, s):
    """Koło: opona z klockami bieżnika, biały pas, tłoczona felga z otworami, chromowany dekielek"""
    c.b = []; S = lambda g: g.skaluj(1, 1, s)
    op = [[.27, -.1], [.3, -.122], [.35, -.13], [.395, -.118], [.42, -.1], [.436, -.082], [.44, -.075], [.44, -.047], [.431, -.044], [.431, -.032], [.44, -.029], [.44, .029], [.431, .032], [.431, .044], [.44, .047], [.44, .075], [.436, .082], [.42, .1], [.395, .118], [.35, .13], [.3, .122], [.27, .1]]
    c.dodaj('rubber', AZ(falisty(op, 144, lambda a, r, y: -.013 * ((a * 36 / PI2 + (.5 if y > 0 else 0)) % 1 > .72) if r > .4395 and abs(y) > .035 else 0 * a)))
    c.dodaj('white', S(AZ(B.lathe([[.275, .108], [.285, .122], [.305, .1285], [.352, .1355], [.36, .133], [.36, .12], [.275, .1]], 56, .002))))
    otw = [{'c': [.185 * math.cos(i * PI2 / 10), .185 * math.sin(i * PI2 / 10), .02]} for i in range(10)]
    c.dodaj('steel', S(AZ(B.lathe([[.215, .085], [.25, .092], [.262, .118], [.274, .122], [.28, .116], [.275, .09], [.275, -.1], [.262, -.112], [.25, -.1], [.25, .06], [.215, .07], [.215, .085]], 48, .003))))
    c.dodaj('steel', S(B.extr([(.222 * math.cos(a), .222 * math.sin(a)) for a in np.arange(48) / 48 * PI2], .018, {'bevel': .003, 'holes': otw}).przesun(0, 0, .076))); c.dodaj('czern', S(AZ(B.lathe([[0, .02], [.25, .02], [.25, .03], [0, .03]], 32, 0)))); c.dodaj('steel', S(AZ(B.lathe([[0, -.1], [.055, -.1], [.055, .06], [0, .06]], 20, .003)))); c.dodaj('steel', S(AZ(B.lathe([[0, -.03], [.25, -.03], [.25, -.04], [0, -.04]], 32, 0))))
    c.dodaj('chrome', S(AZ(B.lathe([[0, .08], [.142, .08], [.148, .088], [.14, .1], [.125, .104]] + gl([[.118, .11], [.095, .14], [.05, .16]], .025) + [[.045, .166], [.036, .17], [0, .172]], 40, .003))))
    for i in range(5): a = i * PI2 / 5 + .3; c.dodaj('iron', AZ(B.lathe([[0, 0], [.013, 0], [.013, .012], [.008, .018], [0, .018]], 6, 0)).skaluj(1, 1, s).przesun(.156 * math.cos(a), .156 * math.sin(a), s * .084))
