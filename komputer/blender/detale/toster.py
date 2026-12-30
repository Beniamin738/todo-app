"""Toster sprężynowy: tłoczony lakierowany płaszcz, chromowana góra z jednego kawałka, bakelitowe boki, mechanizm czasowy"""
from detale.mlynek import *


def gwiazda(R1, r1, h):
    """Czteroramienna gwiazda z graniami, spód z=0"""
    v = [(0, 0, h)] + [((R1 if i % 2 == 0 else r1) * math.sin(i * PI / 4), (R1 if i % 2 == 0 else r1) * math.cos(i * PI / 4), .006) for i in range(8)]; v += [(x, y, 0) for x, y, _ in v[1:]]
    return napraw(Siatka(v, [(0, i + 1, (i + 1) % 8 + 1) for i in range(8)] + [(i + 1, i + 9, (i + 1) % 8 + 9, (i + 1) % 8 + 1) for i in range(8)] + [tuple(range(9, 17))]))


def kromka(w, h, d, z=0):
    """Kromka pszennego chleba: wypukły grzbiet, porowate boki, wgłębiony miąższ"""
    n, m, o = 22, 9, []; q = [(-w / 2 + .05, -h / 2), (w / 2 - .05, -h / 2), (w / 2, -h / 2 + .06), (w / 2 - .02, h * .16), (w / 2 + .015, h * .3), (w / 2 - .06, h * .43), (w * .2, h * .5), (-w * .2, h * .5), (-w / 2 + .06, h * .43), (-w / 2 - .015, h * .3), (-w / 2 + .02, h * .16), (-w / 2, -h / 2 + .06)]
    L = krzywa([(x, y, 0) for x, y in q], True, .05)[:-1]; N = len(L); v = []; f = []
    prof = [(0, 0), (.35, -d * .43), (.72, -d * .42), (.9, -d * .44), (.965, -d * .46), (1, -d * .3), (1.004, 0), (1, d * .3), (.965, d * .46), (.9, d * .44), (.72, d * .42), (.35, d * .43)][1:]; M = len(prof)
    for s, zz in prof: v += [(x * s, y * s, zz) for x, y, _ in L]
    v = np.array(v); a = B.szum(v, 16, z) - .5; b = B.szum(v, 45, z + 9) - .5; v[:, 2] += (a * .012 + b * .014) * np.sign(v[:, 2]); v[:, :2] *= 1 + (a * .02)[:, None]
    f = [(i * N + j, i * N + (j + 1) % N, i * N + N + (j + 1) % N, i * N + N + j) for i in range(M - 1) for j in range(N)] + [tuple(range(N)), tuple(range((M - 1) * N, M * N))]
    return napraw(Siatka(v, f))


def popraw(P):
    popraw_wkrety(P)
    c = P['obudowa']; c.b = []
    # Góra: jeden chromowany odlew z dwiema szczelinami o wywiniętych brzegach
    S = [(-.37, .44), (.37, .44)]
    c.dodaj('chrome', wytnij(rama(2.5, 1.68, [(-.03, .8), (.0, .805), (.006, .82), (0, .87), (-.02, .91), (-.06, .938), (-.12, .95), (-.4, .952)], .1, 5, .006), *[rama(1.86, d, [(0, .7), (0, 1.1)], .05, 4, 0).przesun(0, 0, z) for z, d in S]))
    for z, d in S: c.dodaj('chrome', rama(1.86, d, [(.012, .945), (.03, .95), (.028, .962), (.008, .968), (-.006, .955), (-.008, .84), (0, .84), (.004, .945), (.012, .945)], .05, 4, 0), T(0, 0, z))
    # Front i boki
    c.dodaj('paint', rama(2.36, 1.98, [(-.03, .68), (0, .68), (0, .77), (-.01, .792), (-.03, .8), (-.075, .8), (-.085, .806), (-.1, .806), (-.11, .8), (-.3, .8)], .06, 4, .005), DO_Z, T(0, -.16, 0))
    c.dodaj('chrome', gwiazda(.3, .125, .05), T(0, .3, .8)); c.dodaj('chrome', tor(.36, .009), T(0, .3, .8))
    for i, y in enumerate((-.55, -.39, -.23)): c.dodaj('chrome', box(2.0 - .25 * i, .04, .04, .014), T(0, y, .806))
    for s in (-1, 1):
        g = rama(1.5, 1.98, [(-.03, -.06), (0, -.055), (0, .03), (-.012, .05), (-.035, .06), (-.3, .06)], .09, 5, .006).m(DO_Z).obroc('y', s * PI / 2); n = [bruzda([(s * .06, y, -.6), (s * .06, y, .6)], .013, False) for y in (.72, .66, .6)] + [bruzda([(s * .06, y, -.6), (s * .06, y, .6)], .013, False) for y in (-.86, -.8)]
        if s > 0: n = n[:3] + [bruzda([(.06, y, -.6), (.06, y, .18)], .013, False) for y in (-.86, -.8)] + [box(.08, 1.16, .07, .001).przesun(.05, .13, .55)]
        c.dodaj('black', wytnij(g, *n), T(s * 1.24, -.16, 0))
        # uchwyt: kształtka z bakelitu na dwóch tulejach ze śrubami
        L = krzywa([[s * 1.29, .15, -.4], [s * 1.43, .175, -.385], [s * 1.51, .195, -.27], [s * 1.535, .2, 0], [s * 1.51, .195, .27], [s * 1.43, .175, .385], [s * 1.29, .15, .4]], krok=.035); q = [(math.cos(i / 14 * PI2), math.sin(i / 14 * PI2)) for i in range(14)]
        c.dodaj('black', napraw(przeciagnij(L, [(abs(a) ** .7 * math.copysign(.05, a), abs(b) ** .7 * math.copysign(.075, b)) for a, b in q])))
        for z in (-.4, .4): c.dodaj('black', lathe([[0, 0], [.125, 0], [.125, .02], [.105, .035], [0, .036]]), R('z', -s * PI / 2), T(s * 1.3, .15, z))
        for y in (.45, -.95): wkret(c, s * 1.3, y, -.62, .035, 'x' if s > 0 else '-x', .7, 'chrome', 'soczewka')
    c.dodaj('chrome', extr([(-.05, -.6), (.05, -.6), (.05, .6), (-.05, .6)], .008, {'bevel': .003, 'holes': [{'p': [(-.034, -.58), (.034, -.58), (.034, .58), (-.034, .58)]}]}), R('y', PI / 2), T(1.302, -.03, .55)); c.dodaj('czern', box(.004, 1.15, .068, .0001), T(1.262, -.03, .55))
    for i in range(9): t = (-120 + i * 30) / 180 * PI; c.dodaj('chrome', box(.006, .045 if i % 2 == 0 else .03, .009, .002), T(0, .235, 0), R('x', t), T(1.3, -.75, .5))
    # Podstawa, tacka na okruchy, nóżki, przewód z odgiętką i wtyczką
    c.dodaj('black', rama(2.6, 1.7, [(-.05, -1.27), (-.01, -1.265), (0, -1.25), (0, -1.18), (-.012, -1.165), (-.04, -1.155), (-.045, -1.14), (-.05, -1.13), (-.3, -1.13)], .08, 4, .006))
    c.dodaj('chrome', box(1.5, .055, .03, .01), T(0, -1.21, .85)); c.dodaj('chrome', wytnij(cyl(.12, .02), box(.4, .1, .2, .001).przesun(0, 0, -.1)), T(0, -1.21, .855))
    N = lathe([[0, -1.41], [.06, -1.41], [.065, -1.39], [.13, -1.395], [.145, -1.38], [.145, -1.33], [.16, -1.27], [0, -1.27]], 26)
    for x in (-1, 1):
        for z in (-.6, .6): c.dodaj('rubber', N, T(x, 0, z)); c.dodaj('steel', nit(.045, .02), R('x', PI), T(x, -1.395, z))
    K = [[-1.2, -1.05, -.6], [-1.36, -1.06, -.65], [-1.62, -1.2, -.75], [-1.72, -1.34, -.5], [-1.73, -1.36, -.2], [-1.66, -1.36, .1], [-1.62, -1.35, .3]]; c.dodaj('rubber', tube(K, .032))
    c.dodaj('rubber', karby([[0, 0], [.062, 0], [.062, .05], [.045, .2], [0, .2]], 8, 0), R('z', PI / 2), R('y', -.25), T(-1.29, -1.055, -.63)); c.dodaj('black', lathe([[.03, 0], [.1, 0], [.1, .025], [.08, .035], [.03, .035], [.03, 0]]), R('z', PI / 2), T(-1.3, -1.055, -.63))
    W = T(-1.61, -1.345, .3) @ R('y', .15)
    c.dodaj('bakelit', lathe([[0, -.02], [.04, -.02], [.05, .02], [.062, .06], [.07, .1], [.125, .16], [.125, .24], [.115, .25], [0, .25]]).skaluj(1, 1, .62), DO_Z, W)
    for x in (-.055, .055): c.dodaj('nickel', lathe([[0, .24], [.02, .24], [.02, .37], [.012, .385], [0, .386]]), DO_Z, T(x, 0, 0), W)
    # Wnętrze szczelin: osłony i druty prowadzące
    for z in (-.115, .235, .485):
        for i in range(6): c.dodaj('steel', cyl(.011, 1.6, seg=8), T(-.7 + i * .28, .05, z))
        for y in (.8, -.72): c.dodaj('steel', cyl(.013, 1.72, seg=8), R('z', PI / 2), T(0, y, z))
    c.dodaj('mika', box(1.8, 1.4, .012, .001), T(0, .0, .575)); c.dodaj('mika', box(1.8, 1.4, .012, .001), T(0, .0, .05))
    for z in (.56, .065):
        for i in range(12): c.dodaj('glowN', box(1.7, .012, .006, .0001), T(0, -.6 + i * .11, z))
    c = P['grzanka1']; c.b = []; c.dodaj('bread', kromka(1.5, 1.4, .13, 1)); c = P['grzanka2']; c.b = []; c.dodaj('bread', kromka(1.5, 1.4, .13, 7))

    c = P['dzwignia']; c.b = []
    c.dodaj('steel', box(.14, .035, .055, .006), T(-.02, 0, 0)); L = box(.18, .14, .34, .055)
    c.dodaj('black', wytnij(L, *[bruzda([(.09, y, -.13), (.09, y, .13)], .008, False) for y in (-.03, 0, .03)]), T(.13, 0, 0)); c.dodaj('chrome', box(.012, .13, .3, .005), T(.036, 0, 0))
    c = P['pokretlo']; c.b = []
    c.dodaj('black', karby([[0, -.02], [.18, -.02], [.185, -.01], [.185, .01], [.165, .02], [.158, .1], [.148, .115], [0, .115]], 24, .012, .15, 4, lambda t: .5 - .5 * math.cos(t * PI2)), DO_X); c.dodaj('chrome', lathe([[0, .113], [.115, .113], [.115, .12], [.1, .124], [0, .122]]), DO_X); c.dodaj('red', box(.006, .075, .016, .002), T(.123, .065, 0)); c.dodaj('black', box(.045, .2, .035, .012), T(.13, 0, 0))

    c = P['tyl']; c.b = []; z = R('x', -PI / 2)
    c.dodaj('paint', rama(2.36, 1.9, [(-.13, 0), (-.115, -.01), (-.115, -.05), (0, -.05), (0, .025), (-.01, .043), (-.03, .05), (-.32, .05), (-.33, .058), (-.35, .058), (-.36, .05), (-.6, .05)], .05, 4, .005), z)
    for i in range(6): zaluzja(c, 'paint', 0, -.4 + i * .15, -.05, 1.4, .085, .05, True)
    c.dodaj('brass', tabliczka(.6, .2, .012, .03), R('y', PI), T(.0, -.66, -.05)); [c.dodaj('brass', box(l, .012, .008, .002), T(0, -.66 + y, -.063)) for l, y in ((.4, .045), (.46, .01), (.26, -.03))]
    for x in (-.255, .255): c.dodaj('steel', nit(.014, .01), z, T(x, -.66, -.06))

    # Mechanizm
    c = P['plyta']; c.usun('blacha'); c.usun('czern', 'box', lambda s, r: s[1] > .83)
    c.dodaj('blacha', belka(2.2, 1.8, .04, [(-.62, .31, .14), (.62, .31, .14), (0, -.05, .05), (-.9, -.35, .04), (.9, -.6, .04), (-.25, -.8, .035)], .01, .05), T(0, 0, -.06))
    for x in (-.969, .969): c.dodaj('blacha', box(.03, 1.6, .05, .008), T(x, 0, -.03))
    for i in range(6): zaluzja(c, 'blacha', -.75 + i * .3, .84, -.042, .16, .035, .02)
    c.dodaj('blacha', box(1.0, .03, .02, .008), T(.0, -.05, -.038))
    c = P['wozek']; c.usun('blacha'); c.dodaj('blacha', belka(1.72, .075, .024, [(x, 0, .018) for x in (-.7, -.52, -.36, .2, .36, .6, .72)], .005, .015)); c.dodaj('blacha', box(1.72, .014, .09, .004), T(0, .035, -.03))
    for x in (-.14, .02): c.dodaj('steel', lathe([[.02, -.055], [.05, -.055], [.05, -.045], [.043, -.04], [.043, .04], [.05, .045], [.05, .055], [.02, .055], [.02, -.055]]), T(x, 0, -.08))
    for g in ('g1', 'g2'):
        c = P[g]; c.usun('blacha'); c.usun('glowN', gdzie=lambda s, r: r[1] < .02 and r[0] > .5)
        for i in range(17): c.dodaj('glowN', box(.62, .02, .005, .002), T(0, -.27 + i * .0338, .013))  # płaska taśma oporowa
        for y in (-.32, .32): c.dodaj('blacha', belka(.76, .04, .034, [(0, 0, .01), (-.2, 0, .01), (.2, 0, .01)], .005, .012), T(0, y, .004))
        for x in (-.345, .345): c.dodaj('blacha', box(.022, .62, .03, .005), T(x, 0, .002))
        for y in (-.2, .24): c.dodaj('brass', nit(.014, .01), DO_Z, T(-.325, y, .008))
    galka(P, 'regul', .13, 0)
