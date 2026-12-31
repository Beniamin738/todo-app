"""Zegar z wieży: tynkowana wieża z narożnikami z ciosów, dach z karpiówki, dzwon, kuta rama, kamienne ciężary na linie"""
from detale.mlynek import *


def lina(r, h, skok=.16):
    """Skręcona z trzech żył lina wzdłuż y od 0 do h"""
    n = int(h / skok * 10); return polacz([napraw(przeciagnij([(r * .5 * math.cos(a), h * i / n, r * .5 * math.sin(a)) for i in range(n + 1) for a in [i / n * h / skok * PI2 + k * PI2 / 3]], kolo(r * .56, 6))) for k in range(3)])


def popraw(P):
    popraw_wkrety(P)
    rng = np.random.default_rng(3)
    c = P['skrzynia']; c.b = []
    # Wieża: ściany z wnękami strzelnic, ciosy na narożnikach
    g = rama(2.36, 2.8, [(-.14, -.335), (-.14, .455), (-.13, .475), (-.01, .475), (0, .465), (0, -.465), (-.01, -.475), (-.14, -.475)], .02, 3, .006).m(DO_Z)
    okno = extr([(-.11, -.3), (.11, -.3), (.11, .12)] + [(.11 * math.cos(i / 8 * PI), .12 + .16 * math.sin(i / 8 * PI)) for i in range(1, 9)], .16, {'bevel': .0001}); O = [okno.obroc('y', PI / 2).przesun(s * 1.18, .55, -.06) for s in (-1, 1)]
    c.dodaj('paint', wytnij(g, *O), T(0, -.1, 0))
    for s in (-1, 1):
        k = R('y', s * PI / 2); W = T(s * 1.18, .45, -.06)
        c.dodaj('stone', extr([(-.16, -.35), (.16, -.35), (.16, .12)] + [(.16 * math.cos(i / 10 * PI), .12 + .21 * math.sin(i / 10 * PI)) for i in range(1, 11)], .03, {'bevel': .008, 'holes': [{'p': [(-.11, -.3), (.11, -.3), (.11, .12)] + [(.11 * math.cos(i / 8 * PI), .12 + .16 * math.sin(i / 8 * PI)) for i in range(1, 9)]}]}), T(0, 0, .01), k, W)
        c.dodaj('stone', box(.4, .05, .07, .01), T(0, -.355, .03), k, W); c.dodaj('czern', box(.22, .58, .006, .001), T(0, -.01, -.075), k, W)
        for x in (-.04, .04): c.dodaj('iron', cyl(.009, .56, seg=8), T(x, -.02, -.03), k, W)
        for y in (-.15, .03): c.dodaj('iron', box(.22, .02, .008, .002), T(0, y, -.03), k, W)
        for z0, z1 in ((.475, 1), (-.475, -1)):  # ciosy
            for i in range(9): l = .2 if i % 2 else .12; c.dodaj('paint', rama(l, .29, [(0, -.004), (0, .008), (-.01, .018), (-.03, .018)], .008, 1, 0), DO_Z, k, T(s * 1.18, -1.33 + i * .305, z0 - z1 * (l / 2 + .006)))
    for sx in (-1, 1):
        for i in range(9): l = .24 if i % 2 == 0 else .15; c.dodaj('paint', rama(l, .29, [(0, -.004), (0, .008), (-.01, .018), (-.03, .018)], .008, 1, 0), DO_Z, R('y', PI), T(sx * (1.18 - l / 2 - .006), -1.33 + i * .305, -.475))
    # Belki podstawy i pomostu
    c.dodaj('oak', rama(2.7, 1.25, [(-.02, -1.64), (0, -1.625), (0, -1.55), (-.015, -1.535), (-.04, -1.525), (-.06, -1.505), (-.1, -1.49), (-.5, -1.485)], .015, 2, .006))
    c.dodaj('oak', rama(2.6, 1.15, [(-.1, 1.29), (-.08, 1.3), (-.05, 1.325), (-.015, 1.335), (0, 1.35), (0, 1.41), (-.012, 1.425), (-.3, 1.43)], .015, 2, .006)); [c.dodaj('czern', box(2.56, .003, .006, .0001), T(0, 1.4305, z)) for z in (-.35, -.12, .12, .35)]
    for x in np.linspace(-1.1, 1.1, 8): c.dodaj('oak', box(.08, .06, .09, .012), T(x, 1.275, .53))
    # Dzwonnica: słupy z zastrzałami, belka, krokwie
    for x in (-.74, .74):
        for z in (-.3, .3):
            c.dodaj('oak', wytnij(box(.12, .74, .12, .012), *[box(.3, .5, .02, .0001).m(R('y', PI / 4 + q * PI / 2) @ T(0, 0, .092)) for q in range(4)]), T(x, 1.78, z)); c.dodaj('oak', rama(.12, .12, [(.02, 1.428), (.025, 1.44), (.02, 1.47), (0, 1.485), (-.03, 1.485)], .01, 2, 0), T(x, 0, z))
            s = -math.copysign(1, x); c.dodaj('oak', box(.055, .34, .055, .008), R('z', -s * PI / 4), T(x + s * .13, 1.99, z))
            for y in (1.89, 2.06): c.dodaj('oak', lathe([[0, 0], [.014, 0], [.012, .012], [0, .014]], 8, faza=0), DO_Z, T(x + s * (.03 if y < 2 else .2), y, z + .027))
        c.dodaj('oak', box(.1, .1, .84, .012), T(x, 2.15, 0))
    c.dodaj('oak', box(1.62, .1, .11, .014), T(0, 2.13, 0)); [c.dodaj('iron', box(.13, .012, .13, .003), T(0, y, 0)) for y in (2.186, 2.074)]
    ks = math.atan2(.58, .81)
    for s in (-1, 1):
        M = R('z', -s * ks); S = T(s * .5, 2.34, 0)
        c.dodaj('oak', box(1.27, .025, 1.04, .004), T(0, -.035, 0), M, S)
        for z in (-.48, -.3, 0, .3, .48): c.dodaj('oak', box(1.2, .06, .06, .008), T(0, -.075, z), M, S)
        # karpiówka: siedem rzędów z przesunięciem o pół dachówki
        w = .118; kar = extr([(-w / 2, .1), (-w / 2, -.08), (-w * .4, -.105), (-w * .2, -.122), (0, -.128), (w * .2, -.122), (w * .4, -.105), (w / 2, -.08), (w / 2, .1)], .022, {'bevel': .003, 'crease': .6})
        for r in range(8):
            u = -.53 + r * .156; pol = r % 2; m = 9 + pol
            for i in range(m):
                z = (i - (m - 1) / 2) * .122; z = max(-.5 - .02, min(.52, z)); d = rng.uniform(-1, 1, 3)
                c.dodaj('clay', kar, R('z', d[0] * .015), T(0, 0, .016 + d[1] * .003), R('x', -.1), R('x', -PI / 2), R('y', s * PI / 2), T(s * u, 0, z), M, S)
    gs = sektor([[.075, -.09], [.082, -.06], [.075, .09]], -1.7, 1.7, .016, .35)
    for i in range(8): c.dodaj('clay', gs, R('x', -PI / 2), T(0, 2.655, -.49 + i * .14))
    for z in (-.53, .53): c.dodaj('oak', box(.09, .5, .035, .008), T(0, 2.4, z)); c.dodaj('oak', box(1.1, .07, .035, .008), T(0, 2.17, z))

    # Dzwon odlewany z pierścieniami i koroną, serce na jarzmie
    c = P['dzwon']; c.b = []
    c.dodaj('bronze', lathe([[.33, -.545], [.375, -.56], [.398, -.55], [.4, -.525], [.38, -.47], [.372, -.465], [.374, -.45], [.366, -.442], [.352, -.41], [.31, -.31], [.272, -.21], [.262, -.2], [.262, -.19], [.254, -.18], [.254, -.165], [.246, -.155], [.232, -.1], [.21, -.05], [.17, -.018], [.1, -.004], [0, 0], [0, -.035], [.14, -.045], [.19, -.09], [.22, -.2], [.27, -.33], [.31, -.45], [.33, -.545]], 72, faza=.006))
    for a in range(4): c.dodaj('bronze', tor(.045, .014), R('y', a * PI / 4), T(0, .03, 0))
    c.dodaj('iron', cyl(.012, .4), T(0, -.25, 0)); c.dodaj('iron', lathe([[0, -.6], [.022, -.6], [.022, -.585], [.03, -.575], [.07, -.545], [.08, -.51], [.066, -.47], [.03, -.44], [0, -.435]])); c.dodaj('iron', tor(.03, .008), T(0, -.055, 0))
    # Ciężary: ociosane kamienie w obejmie, kuty hak, skręcona lina
    for id, h in (('ciezar1', .78), ('ciezar2', .48)):
        c = P[id]; c.b = []; g = lathe([[0, -.5], [.15, -.5], [.205, -.475], [.232, -.4], [.24, -.3], [.232, -.2], [.21, -.1], [.17, -.03], [.08, 0], [0, .005]], 22, faza=.02); u = B.szum(g.v, 9, h) - .5; q = B.szum(g.v, 26, h) - .5; k = 1 + np.where(np.hypot(g.v[:, 0], g.v[:, 2]) > .05, u * .11 + q * .05, 0); g.v[:, 0] *= k; g.v[:, 2] *= k; c.dodaj('stone', g)
        c.dodaj('iron', lathe([[.215, -.315], [.243, -.315], [.243, -.255], [.215, -.255], [.215, -.315]], 40))
        for a in (0, PI / 2, PI, -PI / 2):
            c.dodaj('iron', B.flat([[.236, -.31, 0], [.244, -.2, 0], [.214, -.07, 0], [.13, .012, 0], [0, .03, 0]], .014, .014, .05), R('y', a)); c.dodaj('iron', nit(.017, .012), DO_X, T(.249, -.285, 0), R('y', a))
        c.dodaj('iron', lathe([[0, .02], [.045, .02], [.045, .035], [.018, .045], [.018, .07], [0, .07]])); c.dodaj('iron', tor(.04, .011), T(0, .1, 0)); c.dodaj('rope', tor(.045, .015), R('y', PI / 2), T(0, .15, 0)); c.dodaj('rope', polacz([cyl(.034, .014).przesun(0, .2 + i * .015, 0) for i in range(4)])); c.dodaj('rope', lina(.03, h - .2), T(0, .2, 0))

    # Tarcza: rama z desek, stopniowany kołnierz, słońce z graniami
    c = P['tarcza']; c.b = [b for b in c.b if b[0].startswith('decal')]
    c.dodaj('paint', rama(2.26, 2.7, [(-.03, -.05), (0, -.045), (0, .025), (-.01, .042), (-.03, .05), (-.05, .05), (-.058, .04), (-.075, .036), (-.09, .044), (-.1, .05), (-.4, .05)], .015, 3, .005), DO_Z)
    c.dodaj('blue', lathe([[0, .04], [.97, .04], [.97, .07], [.955, .08], [0, .08]], 80), DO_Z, T(0, .16, 0))
    c.dodaj('gold', lathe([[.95, .045], [1.05, .045], [1.05, .06], [1.035, .072], [1.02, .076], [1.015, .1], [1.0, .114], [.985, .114], [.97, .1], [.96, .085], [.95, .08], [.95, .045]], 88), DO_Z, T(0, .16, 0)); c.dodaj('gold', tor(.55, .006), T(0, .16, .083))
    v = [(0, 0, .035)]; n = 24
    for i in range(n): r = (.42 if i % 4 == 0 else .33) if i % 2 == 0 else .17; v.append((r * math.sin(i / n * PI2), r * math.cos(i / n * PI2), .003))
    v += [(x, y, -.006) for x, y, _ in v[1:]]; c.dodaj('gold', napraw(Siatka(v, [(0, i + 1, (i + 1) % n + 1) for i in range(n)] + [(i + 1, i + 1 + n, (i + 1) % n + 1 + n, (i + 1) % n + 1) for i in range(n)] + [tuple(range(n + 1, 2 * n + 1))])), T(0, .16, .083))
    c.dodaj('gold', lathe([[.03, .085], [.15, .085], [.155, .1], [.14, .118], [.1, .124], [.03, .124], [.03, .085]]), DO_Z, T(0, .16, 0))
    for x in (-.8, .8): c.dodaj('gold', napraw(Siatka([(0, 0, .035), (0, .12, .004), (.1, 0, .004), (0, -.12, .004), (-.1, 0, .004), (0, .12, -.006), (.1, 0, -.006), (0, -.12, -.006), (-.1, 0, -.006)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 8, 4), (4, 8, 5, 1), (5, 6, 7, 8)])), T(x, -1.14, .05))
    c.dodaj('gold', box(1.2, .035, .03, .01), T(0, -1.14, .06)); [c.dodaj('gold', nit(.032, .022), DO_Z, T(x, -1.14, .05)) for x in (-.64, .64)]
    c = P['reka']; c.b = []; k = math.atan2(.48, .88)
    c.dodaj('gold', extr([(-.018, -.06), (-.04, -.16), (.04, -.16), (.018, -.06), (.03, 0), (.02, .4), (.05, .45), (.115, .49), (.06, .55), (.03, .62), (0, .74), (-.03, .62), (-.06, .55), (-.115, .49), (-.05, .45), (-.02, .4), (-.03, 0)], .022, {'bevel': .007, 'crease': .6, 'holes': [{'c': [0, .505, .026]}]}), R('z', k))
    c.dodaj('gold', wytnij(cyl(.09, .022).m(DO_Z), cyl(.075, .1).m(DO_Z).przesun(.035, .02, 0)), T(.085, -.155, 0)); c.dodaj('iron', lathe([[0, -.03], [.09, -.03], [.1, -.02], [.1, .008], [.085, .022], [.06, .028], [0, .028]]), DO_Z)

    # Wnętrze: osobne deski, kliny w kutej ramie
    c = P['rama']; c.usun('oak'); c.usun('czern', 'box', lambda s, r: r[1] > 1)
    for a, b in ((-1, -.5), (-.5, .1), (.1, .62), (.62, 1)): c.dodaj('oak', box(b - a - .008, 2.5, .05, .008), T((a + b) / 2, 0, -.09))
    c.dodaj('czern', box(1.98, 2.48, .01, .001), T(0, 0, -.108))
    for x in (-.94, .94):
        for y in (-1.12, 1.18): c.dodaj('iron', napraw(Siatka([(-.075, -.012, .0), (.075, -.02, .0), (.075, .02, .0), (-.075, .012, .0), (-.075, -.012, .02), (.075, -.02, .02), (.075, .02, .02), (-.075, .012, .02)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)])), R('z', .3), T(x, y + math.copysign(.09, -y), .04))
