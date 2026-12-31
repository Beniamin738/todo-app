"""Maszyna do pisania: wklęsłe klawisze w obwódkach na dźwigniach, wałek z papierem, podpórka, podziałka, radełkowane gałki"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d4_wspolne import *
BOK = Matrix(((0, 0, -1, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))  # obrys (z, y) -> bok maszyny


def _korpus(P):
    c = P['korpus']; c.usun('black'); c.usun('paint', 'extr'); c.usun('paint', gdzie=lambda s, r: r[2] > 2 and r[1] < .3)
    o = zaokr([(-1.35, -1.05), (1.5, -1.05), (1.45, -.75), (.35, -.1), (-.2, .3), (-1.35, .3)], [0, .03, .12, .3, .25, .09])
    for s in (-1, 1):
        c.dodaj('paint', extr(o, .2, {'bevel': .045}), BOK, T(1.52 * s, 0, .1)); w = [(-.018, -.006), (.018, -.006), (.01, .012), (-.01, .012)]; g = listwa(odsun(o, -.11), w); c.dodaj('paint', g, BOK if s < 0 else BOK @ S(1, 1, -1), T(1.62 * s, 0, .1))
        for z, y in ((-1.02, .1), (-1.02, -.72), (1.02, -.72)): dodaj(c, sruba(.045, 40 * z + 70 * y), O('y', 90 * s), T(1.619 * s, y, z))
        c.dodaj('podklad', box(.09, .4, 1.36, .015), T(1.3 * s, -.85, -.12))
    c.dodaj('paint', extr(prost(3.3, 3.0, .12), .22, {'bevel': .05}), O('x', 90), T(0, -1.15, .1)); c.dodaj('black', listwa(prost(3.3, 3.0, .12), [(-.03, -.01), (.004, -.01), (.004, .01), (-.03, .01)]), O('x', 90), T(0, -1.225, .1))
    # czarna misa klawiatury i grzebień prowadzący dźwignie
    c.dodaj('black', box(2.86, .04, 1.0, .008), T(0, -1.03, 1.0)); y0, y1 = -1.03, -.66; H = []
    for x, y, _ in KL: H.append({'p': [(x - .016, y0 + .03), (x + .016, y0 + .03), (x + .016, y1 - .03), (x - .016, y1 - .03)]})
    c.dodaj('black', extr([(-1.42, y0), (1.42, y0), (1.42, y1), (-1.42, y1)], .025, {'bevel': .003, 'holes': H}), T(0, 0, .652))
    # tył: kratka wentylacyjna i tabliczka
    M = (O('y', 180), T(0, 0, -1.27))
    for i in range(9): c.dodaj('black', extr(prost(.7, .035, .017), .02, {'bevel': .003}), T(0, -.1 - i * .07, -.003), *M)
    c.dodaj('brass', extr(prost(.8, .26, .03), .02, {'bevel': .004}), T(0, .1, .008), *M); c.dodaj('black', napis('ZORZA', .1, .008), T(0, .135, .018), *M); c.dodaj('black', napis('MODEL 22   Nr 40318', .045, .007), T(0, .035, .018), *M)
    for x in (-.36, .36): dodaj(c, sruba(.018, 30, 'brass'), T(x, .1, .018), *M)
    c.dodaj('chrome', listwa(prost(2.6, .16, .05), [(-.012, -.004), (.012, -.004), (.008, .012), (-.008, .012)]), T(0, -.93, 1.592))


KL = []


def _klawisze(P):
    c = P['klawisze']; c.b = []; ob = lathe([[.088, -.028], [.112, -.03], [.123, -.018], [.125, 0], [.12, .018], [.108, .026], [.096, .02], [.088, .006], [.088, -.028]], 32, .001); r = np.linspace(0, 1, 6)
    kr = lathe([[0, -.024], [.09, -.024]] + [[.09 * t, .002 + .012 * t * t] for t in r[::-1]], 32, .0001); n = 24; v, f, uv = [], [], []
    for x, y, z in KL:
        c.dodaj('chrome', ob, T(x, y, z)); c.dodaj('cream', kr, T(x, y, z)); w0 = .5 - z / .32 * .357 / .9; b = len(v); q = [(0, 0)] + [(.082 * t * math.cos(i / n * PI2), .082 * t * math.sin(i / n * PI2)) for t in (.34, .67, 1) for i in range(n)]; v += [(x + a, y + .0035 + .012 * (a * a + d * d) / .0081, z - d) for a, d in q]; U = [((x + a) / 2.6 + .5, w0 + d / .9) for a, d in q]; F = [(0, i + 1, (i + 1) % n + 1) for i in range(n)] + [(1 + k * n + i, 1 + k * n + n + i, 1 + k * n + n + (i + 1) % n, 1 + k * n + (i + 1) % n) for k in (0, 1) for i in range(n)]; f += [tuple(b + i for i in q) for q in F]; uv += [tuple(U[i] for i in q) for q in F]
        # trzonek i dźwignia biegnąca do grzebienia
        yd = {-.32: y - .2, 0.: y - .13, .32: y - .1}[round(z, 2)]; g = [(z - .018, y - .02), (z + .018, y - .02), (z + .022, yd - .02), (z - .02, yd - .028), (-.332, yd - .02), (-.332, yd + .02), (z - .05, yd + .02), (z - .018, yd + .06)] if z > -.3 else [(z - .012, y - .02), (z + .018, y - .02), (z + .018, yd - .03), (z - .012, yd - .03)]
        c.dodaj('iron', extr(g[::-1], .018, {'bevel': .003}), BOK, T(x)); c.dodaj('iron', cyl(.05, .014), T(x, y - .03, z))
    c.dodaj('decallit', Siatka(v, f, uv)); c.dodaj('iron', cyl(.012, 2.6), YX, T(0, -.2, -.29))


def _wozek(P):
    c = P['wozek']; c.b = []; V = lambda m, g, *M: c.dodaj(m, g, YX, *M)
    V('rubber', lathe([[0, -1.36], [.25, -1.36], [.26, -1.35], [.26, 1.35], [.25, 1.36], [0, 1.36]], 72)); V('steel', cyl(.035, 3.3))
    for s in (-1, 1):
        k = lathe([[.03, 0], [.255, 0], [.255, .02], [.2, .026], [.18, .014], [.08, .014], [.07, .03], [.03, .03]]); c.dodaj('steel', k, O('z', -90 * s), T(1.358 * s))
        o = zaokr([(-.35, -.3), (.35, -.3), (.35, .12), (.12, .2), (-.35, .2)], [.08, .08, .12, .1, .06]); c.dodaj('chrome', extr(o, .05, {'bevel': .012, 'holes': [{'c': [-.27, -.22, .025]}, {'c': [.27, -.22, .025]}]}), BOK, T(1.435 * s))
        g = karby([[.035, 0], [.12, 0], [.12, .02], [.225, .03], [.24, .045], [.24, .2], [.225, .218], [.18, .225], [.17, .21], [0, .21]], 48, .012, .05, .195, .97); c.dodaj('black', g, O('z', -90 * s), T(1.575 * s)); c.dodaj('chrome', lathe([[0, 0], [.1, 0], [.095, .01], [.05, .016], [0, .016]]), O('z', -90 * s), T(1.785 * s)); c.dodaj('steel', lathe([[.03, 0], [.07, 0], [.07, .1], [.03, .1]]), O('z', -90 * s), T(1.47 * s))
    c.dodaj('steel', extr([(r * math.cos(a), r * math.sin(a)) for i in range(40) for r, a in (((.2, (i + .1) / 40 * PI2)), (.235, (i + .5) / 40 * PI2), (.2, (i + .9) / 40 * PI2))], .025, {'bevel': .003}), BOK, T(-1.4)); c.dodaj('steel', flat([(.33, .16), (.27, .1), (.225, .02)], .05, .03, .02), BOK, T(-1.4))
    # podpórka papieru, listwa z podziałką, przycisk z rolkami
    L = [(-.2, -.27), (-.3, -.12), (-.33, .1), (-.345, .34)]; Q = krzywa([(z, y, 0) for z, y in L], krok=.05)[:, :2]; c.dodaj('black', extr([tuple(p) for p in Q] + [(p[0] + .014, p[1]) for p in Q[::-1]], 2.3, {'bevel': .003}), BOK)
    c.dodaj('chrome', box(2.76, .085, .012, .003), T(0, .02, .285)); c.dodaj('czern', polacz([box(.006, .05 if i % 10 == 0 else .036 if i % 5 == 0 else .022, .004, .0005).przesun(-1.25 + i * .05, .062 - (.05 if i % 10 == 0 else .036 if i % 5 == 0 else .022) / 2, .292) for i in range(51)])); c.dodaj('czern', polacz([napis(str(i * 10), .024, .003, gest=1).przesun(-1.25 + i * .5 + (.035 if i < 5 else -.035), .002, .2905) for i in range(6)]))
    V('chrome', cyl(.016, 2.8), T(0, .27, .3))
    for s in (-1, 1):
        V('rubber', karby([[.016, -.09], [.05, -.09], [.056, -.082], [.056, .082], [.05, .09], [.016, .09]], 20, .005, -.08, .08), T(.55 * s, .27, .29)); V('chrome', ring(.03, .016, .03), T(.67 * s, .27, .3)); c.dodaj('chrome', flat([(.3, .275), (.29, .2), (.27, .08)], .05, .06, .018), BOK, T(1.395 * s)); V('chrome', lathe([[0, 0], [.03, 0], [.03, .01], [0, .016]]), T(1.4 * s, .09, .27))
        c.dodaj('chrome', box(.06, .07, .05, .01), T(.95 * s, -.27, .27)); c.dodaj('black', box(.075, .05, .012, .004), T(.95 * s, -.25, .3))
    V('steel', cyl(.022, 2.85), T(0, -.27, .27)); V('steel', cyl(.022, 2.85), T(0, -.27, -.27)); c.dodaj('steel', box(2.7, .05, .012, .003), T(0, -.27, .24)); c.dodaj('steel', polacz([box(.012, .02, .014, .002).przesun(-1.3 + i * .05, -.236, .24) for i in range(53)]))


def _kartka(P):
    c = P['kartka']; c.b = []; R = .2635; S0 = [(.16 + R * math.cos(a), -.4 + R * math.sin(a)) for a in np.linspace(-.1, .17, 6)]; a = .17
    for i in range(30): a += .0018 + (.0045 if i > 18 else 0); S0.append((S0[-1][0] - .0455 * math.sin(a), S0[-1][1] + .0455 * math.cos(a)))
    S0 = np.array(S0); d = np.r_[0, np.cumsum(np.hypot(*np.diff(S0, axis=0).T))]; t = np.gradient(S0, axis=0); t /= np.hypot(*t.T)[:, None]; N = np.stack([t[:, 1], -t[:, 0]], 1)

    def plat(w, od, do, wys, nx=10, ny=34, uv=False):
        v, f, u = [], [], []
        for j in range(ny + 1):
            s = od + (do - od) * j / ny; p = [np.interp(s, d, S0[:, k]) for k in (0, 1)]; n = [np.interp(s, d, N[:, k]) for k in (0, 1)]
            for i in range(nx + 1): x = (i / nx - .5) * w; h = wys + .012 * max(0, s - .5) * math.cos(x * 1.4); v.append((x, p[1] + n[1] * h, p[0] + n[0] * h)); u.append((i / nx, j / ny))
        f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; return Siatka(v, f, [tuple(u[k] for k in q) for q in f] if uv else None)
    A = plat(1.9, 0, d[-1], .0035); B_ = plat(1.9, 0, d[-1], -.0015); m = len(A.v); nx, ny = 10, 34; k = [i for i in range(nx + 1)] + [(j + 1) * (nx + 1) - 1 for j in range(1, ny + 1)] + [ny * (nx + 1) + i for i in range(nx - 1, -1, -1)] + [j * (nx + 1) for j in range(ny - 1, 0, -1)]
    c.dodaj('white', Siatka(np.concatenate([A.v, B_.v]), A.f + [tuple(i + m for i in q[::-1]) for q in B_.f] + [(k[i], k[i] + m, k[(i + 1) % len(k)] + m, k[(i + 1) % len(k)]) for i in range(len(k))])); c.dodaj('decallist', plat(1.56, .36, d[-1] - .02, .0048, uv=True))


def _reszta(P):
    c = P['dzwignia']; c.b = []; L = krzywa([(0, 0, 0), (-.13, .15, .13), (-.24, .25, .34), (-.31, .285, .58)], krok=.03); el = [(.02 * math.cos(a), .052 * math.sin(a)) for a in np.linspace(0, PI2, 16, endpoint=False)]
    c.dodaj('chrome', przeciagnij(L, el, skala=lambda t: 1.15 - .35 * math.sin(t * math.pi) + .35 * max(0, t - .7) / .3)); c.dodaj('chrome', sph(.07).m(S(.55, .8, 1.15)), T(-.31, .285, .585)); c.dodaj('chrome', lathe([[0, -.07], [.085, -.07], [.085, -.04], [.07, -.03], [.07, .03], [.055, .045], [0, .05]]), O('z', 35)); dodaj(c, sruba(.04, 20), O('x', -90), T(0, .049), O('z', 35))
    c = P['pokrywa']; dec = [q[1] for q in c.b if q[0] == 'decalzorza2'][0]; c.b = []; o = zaokr([(-.55, .28), (-.5, .36), (.12, .22), (.6, -.18), (.56, -.26), (.08, .12)], [.02, .04, .2, .03, .03, .16])
    c.dodaj('paint', extr(o, 2.8, {'bevel': .02}), BOK); n = np.array((0, .64, .768)); c.dodaj('decalzorza2', dec.przesun(*(-n * .047)))
    a, b = np.array((.16, .187)), np.array((.585, -.167))  # listwa ozdobna i przetłoczenia wzdłuż skosu (z, y)
    for t, r in ((.86, .012), (.93, .012)): p = a + (b - a) * t; c.dodaj('chrome', cyl(r, 2.62), YX, T(0, p[1] + .001, p[0]))
    for i in range(12):
        z = -.36 + i * .032; c.dodaj('black', extr(prost(.5, .014, .007), .012, {'bevel': .002}), O('x', -90 + 12.7), T(0, .36 - (z + .5) * .2258 - .0035, z))
    for s in (-1, 1): c.dodaj('blacha', box(.12, .02, .5, .004), O('x', 13), T(1.2 * s, .24, -.2))


def popraw(P):
    with lekko(P, 0.85):
        KL[:] = [(round(q['m'][12], 4), round(q['m'][13], 4), round(q['m'][14], 4)) for q in P['klawisze'].d['bryly'] if q['mat'] == 'cream']; wkrety(P); _korpus(P); _klawisze(P); _wozek(P); _kartka(P); _reszta(P)
        c = P['spacja']; c.b = []; c.dodaj('cream', extr(zaokr([(-.1, -.05), (.1, -.05), (.1, .02), (.04, .05), (-.08, .05), (-.1, .03)], [.01, .015, .03, .03, .02, .015]), 1.5, {'bevel': .02}), BOK)
        for x in (-.5, .5): c.dodaj('iron', box(.03, .05, .3, .006), T(x, -.02, -.2))
