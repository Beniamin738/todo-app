"""Zegar wodny: marmurowa kapliczka z kanelowanymi kolumnami, amfora czarnofigurowa, brązowa misa gongu, drzwi z meandrem"""
from detale.mlynek import *


def kolumna(y0, y1, r=.14):
    """Kolumna: baza attycka, żłobiony trzon z lekkim wybrzuszeniem, kielichowa głowica z liśćmi"""
    h = y1 - y0; n = 16
    b = lathe([[0, 0], [r * 1.42, 0], [r * 1.42, .02], [r * 1.46, .035], [r * 1.42, .055], [r * 1.22, .062], [r * 1.16, .078], [r * 1.24, .092], [r * 1.28, .105], [r * 1.22, .12], [r * 1.06, .128], [0, .13]], 40).przesun(0, y0, 0)
    q = [[r * (1 - .03 * t - .13 * t * t), .125 + (h - .37) * t] for t in np.linspace(0, 1, 9)]; q = [[0, .125], [r * 1.02, .125], [r * 1.0, .14]] + q[1:-1] + [[r * .87, h - .26], [r * .9, h - .245], [0, h - .245]]
    s = karby(q, n, .018, r * .8, 6, lambda t: math.sin(t * PI) ** .8 if .1 < t < .9 else 0).przesun(0, y0, 0)
    k = lathe([[0, h - .25], [r * .93, h - .25], [r * .97, h - .238], [r * .9, h - .225], [r * .9, h - .15], [r * 1.0, h - .09], [r * 1.22, h - .05], [r * 1.3, h - .045], [r * 1.3, h - .035], [0, h - .035]], 32).przesun(0, y0, 0); ab = rama(r * 2.2, r * 2.2, [(0, h - .036), (.02, h - .03), (.03, h - .012), (.03, h), (-.05, h)], .01, 2, 0).przesun(0, y0, 0)
    l = [ab, b, s, k]
    for i in range(8):
        for rz in (0, 1):
            a = (i + rz * .5) / 8 * PI2; H = .1 + .055 * rz; w = np.array([(-1, 0), (-1, .5), (-.55, .85), (0, 1), (.55, .85), (1, .5), (1, 0)]); v = []
            for x, t in w: R_ = r * (.92 + .05 * (1 - rz)) + .05 * t ** 3; b_ = a + x * .3; v.append((R_ * math.sin(b_), y0 + h - .245 + H * t - .02 * t ** 4, R_ * math.cos(b_)))
            v += [(x * .82, y, z * .82) for x, y, z in v]; m = 7; l.append(napraw(Siatka(v, [tuple(range(m)), tuple(range(m, 2 * m))] + [(j, (j + 1) % m, m + (j + 1) % m, m + j) for j in range(m)])))
    return polacz(l)


def meander(n, w, h, g, z):
    """Pas greckiego klucza w płaszczyźnie xy, n powtórzeń na szerokość w"""
    s = w / n; o = []; t = min(s, h) * .13; P = [(0, 0), (0, 1), (.8, 1), (.8, .32), (.42, .32), (.42, .64)]
    for i in range(n):
        q = [(-w / 2 + s * (i + .06 + a * .98), (b - .5) * (h - t)) for a, b in P]
        for (a, b), (c, d) in zip(q, q[1:]): o.append(box(abs(c - a) + t, abs(d - b) + t, g, .0001).przesun((a + c) / 2, (b + d) / 2, z))
        if i < n - 1: o.append(box(s * .26 + t * .2, t, g, .0001).przesun(q[2][0] + s * .13, -(h - t) / 2, z))
    return polacz(o)


def popraw(P):
    popraw_wkrety(P)
    c = P['skrzynia']; c.b = []
    # Korpus: jedna bryła z wywiniętym brzegiem, na bokach płyciny
    c.dodaj('paint', rama(2.3, 2.9, [(-.13, -.345), (-.13, .455), (-.118, .475), (-.01, .475), (0, .465), (0, -.465), (-.01, -.475), (-.13, -.475)], .02, 3, .006).m(DO_Z))
    for s in (-1, 1): c.dodaj('paint', rama(.6, 2.3, [(0, -.004), (0, .012), (-.012, .02), (-.03, .02), (-.035, .008), (-.05, .004), (-.05, -.004), (0, -.004)], .01, 2, 0), DO_Z, R('y', s * PI / 2), T(s * 1.15, 0, -.12))
    c.dodaj('paint', rama(1.8, 2.4, [(0, -.004), (0, .012), (-.015, .022), (-.05, .022), (-.06, .008), (-.08, .004), (-.08, -.004), (0, -.004)], .01, 2, 0), DO_Z, R('y', PI), T(0, 0, -.475))
    # Stopnie i gzyms z ząbkami
    c.dodaj('stone', rama(3, 1.55, [(-.03, -1.82), (0, -1.81), (0, -1.7), (-.02, -1.68), (-.05, -1.665), (-.5, -1.66)], .015, 2, .008))
    c.dodaj('stone', rama(2.96, 1.32, [(-.04, -1.665), (-.03, -1.65), (0, -1.63), (.004, -1.61), (0, -1.59), (-.03, -1.575), (-.035, -1.56), (-.035, -1.48), (-.05, -1.46), (-.5, -1.46)], .015, 2, .006))
    c.dodaj('stone', rama(2.92, 1.2, [(-.06, 1.448), (-.05, 1.45), (-.05, 1.5), (-.015, 1.51), (-.01, 1.525), (0, 1.535), (.004, 1.555), (0, 1.575), (-.012, 1.59), (-.5, 1.59)], .012, 2, .005))
    z = box(.058, .044, .035, .004)
    for i in range(27): c.dodaj('stone', z, T(-1.36 + i * 2.72 / 26, 1.478, .562))
    for s in (-1, 1):
        for i in range(10): c.dodaj('stone', z, R('y', PI / 2), T(s * 1.422, 1.478, -.48 + i * .105))
    for i in range(9): c.dodaj('clay' if i % 2 else 'bronze', rama(.1, .05, [(0, 0), (0, .006), (-.012, .014), (-.024, .014)], .004, 1, 0), DO_Z, T(-1.12 + i * .28, 1.555, .6))
    k = kolumna(-1.46, 1.448)
    for x in (-1.3, 1.3):
        c.dodaj('stone', k, T(x, 0, .3)); c.dodaj('clay', lathe([[.1, 1.2], [.13, 1.2], [.136, 1.21], [.13, 1.222], [.1, 1.222], [.1, 1.2]]), T(x, 0, .3))

    # Amfora: cienkościenna, z czarnymi pasami i ornamentem
    c = P['amfora']; c.b = []
    pr = [[.0, .012], [.16, .012], [.2, 0], [.225, .004], [.235, .03], [.22, .055], [.165, .075], [.15, .1], [.165, .14], [.24, .24], [.36, .38], [.455, .53], [.492, .66], [.485, .77], [.43, .88], [.33, .97], [.225, 1.03], [.178, 1.07], [.165, 1.14], [.16, 1.22], [.175, 1.27], [.215, 1.3], [.238, 1.32], [.24, 1.345], [.225, 1.358], [.205, 1.355], [.185, 1.33], [.14, 1.26], [.13, 1.1], [0, 1.05]]
    c.dodaj('clay', lathe(pr, 64, faza=.01)); Rr = lambda y: float(np.interp(y, [q[1] for q in pr[8:23]], [q[0] for q in pr[8:23]]))
    pas = lambda a, b, h=.004: lathe([[Rr(y) + h * (0 if j in (0, 9) else 1), y] for j, y in enumerate([a, *np.linspace(a, b, 8), b])] + [[Rr(b) - .01, b], [Rr(a) - .01, a], [Rr(a), a]], 64, faza=0)
    for a, b in ((.105, .2), (.36, .385), (.4, .415), (.56, .58), (.76, .78), (1.055, 1.075), (1.285, 1.345)): c.dodaj('black', pas(a, b))
    for i in range(36): a = i / 36 * PI2; c.dodaj('black', sektor([[Rr(y) + .004, y] for y in (.9, .93, .97, 1.0, 1.02)], a - .045, a + .045, .012, .05))  # języczki na barku
    for i in range(24): a = i / 24 * PI2; c.dodaj('black', sektor([[Rr(y) + .004, y] for y in (.205, .24, .28, .33)], a - .05, a + .05, .01, .06))  # promienie nad stopą
    n = 22
    for i in range(n):  # meander na brzuścu
        for a0, a1, y0, y1 in ((0, .16, .6, .74), (.0, .86, .715, .74), (.7, .86, .64, .74), (.34, .86, .64, .663), (.34, .5, .64, .695), (0, 1.0, .6, .62)): c.dodaj('black', sektor([[Rr(y) + .0045, y] for y in (y0, y1)], (i + a0) / n * PI2, (i + a1) / n * PI2, .012, .1))
    q = [(math.cos(i / 12 * PI2) * .05 * (1 + .18 * math.cos(3 * i / 12 * PI2 * 2)), math.sin(i / 12 * PI2) * .024) for i in range(12)]
    for s in (-1, 1):
        L = krzywa([[s * .155, 1.19, 0], [s * .26, 1.235, 0], [s * .36, 1.21, 0], [s * .415, 1.12, 0], [s * .415, 1.0, 0], [s * .37, .9, 0]], krok=.03); c.dodaj('clay', napraw(przeciagnij(L, [(b, a) for a, b in q]))); c.dodaj('clay', lathe([[0, -.02], [.07, -.02], [.055, .02], [0, .03]]), R('z', -s * .75), T(s * .38, .9, 0))

    # Misa gongu
    c = P['talerz']; c.b = []
    c.dodaj('bronze', lathe([[0, -.03], [.14, -.03], [.145, -.02], [.13, -.008], [.075, .008], [.045, .03], [.035, .08], [.05, .12], [.062, .14], [.05, .16], [.035, .2], [.036, .27], [.06, .31], [.1, .335], [0, .335]]))
    c.dodaj('bronze', powloka([[0, .335], [.1, .336], [.24, .345], [.36, .378], [.44, .43], [.475, .468]], .014)); c.dodaj('bronze', tor(.473, .011), R('x', PI / 2), T(0, .472, 0))
    for r, y in ((.2, .355), (.225, .357), (.33, .381)): c.dodaj('bronze', tor(r, .005), R('x', PI / 2), T(0, y, 0))
    c.dodaj('gold', sph(.1), T(.05, .456, .02))

    # Drzwi: rama z profilem, tarcza w kołnierzu z perełek, meander między listwami
    c = P['drzwi']; c.usun('paint'); c.usun('bronze'); c.usun('clay'); c.usun('cream')
    c.dodaj('paint', rama(2.2, 2.8, [(-.03, -.05), (0, -.045), (0, .025), (-.01, .04), (-.03, .05), (-.05, .05), (-.058, .04), (-.075, .036), (-.09, .044), (-.1, .05), (-.4, .05)], .015, 3, .005), DO_Z)
    c.dodaj('cream', lathe([[0, .04], [.87, .04], [.87, .062], [.85, .066], [0, .066]], 72), DO_Z, T(0, .3, 0))
    c.dodaj('bronze', lathe([[.845, .045], [.935, .045], [.935, .062], [.92, .074], [.905, .078], [.9, .1], [.885, .11], [.87, .108], [.855, .09], [.845, .066], [.845, .045]], 80), DO_Z, T(0, .3, 0))
    d = lathe([[0, 0], [.013, .002], [.016, .009], [.011, .017], [0, .02]], 8, faza=0)
    for i in range(60): a = i / 60 * PI2; c.dodaj('bronze', d, DO_Z, T(.92 * math.cos(a), .3 + .92 * math.sin(a), .068))
    c.dodaj('bronze', polacz([extr([(.13 * math.sin(a - .3), .13 * math.cos(a - .3)), (.3 * math.sin(a), .3 * math.cos(a)), (.13 * math.sin(a + .3), .13 * math.cos(a + .3))], .008, {'bevel': .002}) for a in [i / 8 * PI2 for i in range(8)]]), T(0, .3, .074)); c.dodaj('bronze', lathe([[.03, .066], [.16, .066], [.16, .08], [.13, .088], [.03, .088], [.03, .066]]), DO_Z, T(0, .3, 0))
    for y in (-.86, -1.16):
        c.dodaj('bronze', box(1.7, .045, .035, .012), T(0, y, .06)); [c.dodaj('bronze', nit(.022, .014), DO_Z, T(x, y, .076)) for x in (-.8, .8)]
    c.dodaj('clay', meander(9, 1.6, .2, .014, .054), T(0, -1.01, 0))
    for s in (-1, 1):  # palmety w górnych rogach
        for i in range(5): a = s * (.75 + (i - 2) * .42); c.dodaj('clay', lathe([[0, 0], [.012, .01], [.026, .09], [.02, .125], [0, .14]], 10, faza=0).skaluj(1, 1, .35), T(0, .035, 0), R('z', -a), T(s * .78, 1.06, .05))
        c.dodaj('clay', nit(.035, .015), DO_Z, T(s * .78, 1.06, .05))
    c = P['wskaz']; c.b = []; k = math.atan2(.64, .76)
    c.dodaj('bronze', extr([(-.018, -.05), (-.03, -.14), (-.06, -.19), (-.04, -.24), (0, -.255), (.04, -.24), (.06, -.19), (.03, -.14), (.018, -.05), (.022, .3), (.05, .36), (.09, .395), (.06, .44), (.03, .5), (0, .62), (-.03, .5), (-.06, .44), (-.09, .395), (-.05, .36), (-.022, .3)], .02, {'bevel': .006, 'crease': .6, 'holes': [{'c': [0, .41, .022]}]}), R('z', k))
    c.dodaj('gold', lathe([[0, -.03], [.07, -.03], [.09, -.02], [.092, .0], [.08, .012], [.06, .018], [.055, .026], [0, .026]]), DO_Z)

    # Wnętrze: osobne deski, kołki
    c = P['tylna']; c.usun('oak'); c.usun('czern', 'box', lambda s, r: r[1] > 1)
    for x, w in ((-.725, .47), (-.24, .47), (.24, .47), (.725, .47)): c.dodaj('oak', box(w + .004, 2.6, .05, .008), T(x, 0, -.1))
    c.dodaj('czern', box(1.9, 2.58, .01, .001), T(0, 0, -.118))
