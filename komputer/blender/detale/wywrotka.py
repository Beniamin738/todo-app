"""Blaszana wywrotka: tłoczona kabina z błotnikami, skrzynia z klapą na zawiasach, rama z resorami, opony z klockami"""
from detale._d5 import *


def opona(w, s):
    """Koło o szerokości w; s: zewnętrzna strona. Oś y przed obrotem"""
    h = w / 2; o = [('rubber', lathe([[.265, -h * .72], [.29, -h * .86], [.33, -h * .97], [.355, -h], [.375, -h * .97], [.40, -h * .985], [.435, -h * .93], [.468, -h * .80], [.474, -h * .10], [.462, -h * .05], [.462, h * .05], [.474, h * .10], [.468, h * .80], [.435, h * .93], [.40, h * .985], [.375, h * .97], [.355, h], [.33, h * .97], [.29, h * .86], [.265, h * .72], [.265, -h * .72]], faza=.008))]
    k = fazuj(B.napraw(Siatka([(x, y * h, z * (.050 if x < .48 else .043) + y * .03) for x in (.45, .512) for y in (.10, .82) for z in (-1, 1)], [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)])), .008, 1); n = 20
    o.append(('rubber', polacz([wokol(k, n), wokol(k.m(np.diag([1, -1, 1, 1.])), n, 0, math.pi / n)]))); o.append(('rubber', wokol(box(.05, .012, .02, .003).przesun(.418, h * .955, 0), 40)))
    f = plyta([(.262 * math.cos(a), .262 * math.sin(a)) for a in np.linspace(0, PI2, 48, endpoint=False)], .022, .006, [(.178 * math.cos(i * PI2 / 6), .178 * math.sin(i * PI2 / 6), .037) for i in range(6)]).m(OZT)
    o += [('w_czerwony', f.przesun(0, h * .42, 0)), ('w_czerwony', lathe([[.245, h * .40], [.262, h * .5], [.268, h * .78], [.285, h * .88], [.283, h * .94], [.268, h * .95], [.25, h * .80], [.245, h * .40]], faza=.006)), ('w_czerwony', lathe([[0, -h * .3], [.262, -h * .3], [.268, -h * .8], [.285, -h * .9], [.27, -h * .94], [.255, -h * .8], [.25, -h * .42], [0, -h * .42], [0, -h * .3]], faza=.006)), ('black', cyl(.24, .01).przesun(0, h * .15, 0))]
    o += [('w_czerwony', lathe([[0, h * .45], [.115, h * .45], [.105, h * .62], [0, h * .62]])), ('chrome', lathe([[0, h * .6], [.082, h * .6], [.085, h * .70], [.076, h * 1.0], [.055, h * 1.22], [.028, h * 1.31], [0, h * 1.34]])), ('steel', wokol(szesciokat(.017, .02), 6, .098, .5).przesun(0, h * .60, 0))]
    return [(m, g.m(OZ if s > 0 else OZT)) for m, g in o]


def popraw(P):
    # Kabina: słupek z dachem, maska i osobne błotniki
    c = P['kabina']; c.usun(); L = np.diag([1, 1, -1, 1.]); A = (1.3, -.68)
    kab = zaokr([(.42, -.5), (.42, 1.05), (1.24, 1.05), (1.42, .30), (1.42, -.085)], [.03, .16, .12, .03, 0], 8) + luk(*A, .6, 1.37, math.pi - .3, 16); c.dodaj('paint', plyta(kab, 1.44, .055))
    mas = zaokr([(1.30, -.40), (1.30, .285), (1.95, .205), (2.085, .10), (2.085, -.47), (1.95, -.47), (1.80, -.2)], [0, .02, .10, .10, .03, .02, .1], 7); c.dodaj('paint', plyta(mas, .90, .07))
    blo = zaokr([(1.12, .02), (1.20, .075), (1.72, .06), (2.0, -.02), (2.06, -.20), (2.06, -.5)], [0, .05, .3, .14, .08, .02], 7) + luk(*A, .6, .3, 1.8, 16)
    for s in (1, -1):
        M = T(0, 0, s * .555); c.dodaj('paint', plyta(blo, .35, .06), M); c.dodaj('paint', rura([(x, y, s * .728) for x, y in luk(*A, .612, .28, math.pi - .28, 18)], .020, n=10))
        okno = zaokr([(.60, .32), (1.23, .32), (1.115, .86), (.60, .86)], .045); m = T(0, 0, s * .724); lic = np.eye(4) if s > 0 else L
        drz = [(.50, -.42)] + luk(*A, .655, math.radians(156), math.radians(93), 12) + zaokr([(1.335, .27), (1.19, .93), (.50, .93)], [.02, .07, .05]); drz = drz[:-0 or None]
        c.dodaj('paint', plyta(drz, .026, .009, [odsun(okno, .012)]), m); c.dodaj('window', plyta(okno, .012, .003), T(0, 0, s * .722)); c.dodaj('chrome', ramka(odsun(okno, .014), .026, .026, .009), T(0, 0, s * .735)); c.dodaj('black', plyta(prost(.022, .54, .008, .80, .59), .016, .004), T(0, 0, s * .728))
        c.dodaj('chrome', rura([(.57, .19, s * .735), (.575, .192, s * .765), (.66, .195, s * .770), (.76, .19, s * .768)], (.012, .017), n=10)); c.dodaj('chrome', lathe([[0, 0], [.03, 0], [.03, .01], [.018, .018], [0, .018]]), OZ if s > 0 else OZT, T(.575, .19, s * .735))
        for y in (.05, .22): c.dodaj('chrome', cyl(.016, .09), T(1.325, y, s * .737))
        t = tekst('No 7', .15, .012); c.dodaj('cream', t, RY(0 if s > 0 else math.pi), T(.82, .03, s * .734)); c.dodaj('paint', plyta(prost(.36, .035, .015, .74, -.16), .02, .008), m)
        c.dodaj('paint', rura([(.46, .985, s * .705), (.8, .99, s * .715), (1.19, .985, s * .705)], .016, n=8)); c.dodaj('steel', polacz([nit(.016, .01, 10).m(OZ if s > 0 else OZT).przesun(.462, y, s * .720) for y in (-.35, -.1, .15, .4, .65, .88)]))
        c.dodaj('chrome', rura([(1.31, .33, s * .725), (1.34, .40, s * .80), (1.35, .50, s * .84)], .011, n=8)); c.dodaj('chrome', lathe([[0, -.012], [.05, -.012], [.068, 0], [.068, .012], [0, .012]]), OXL, T(1.35, .545, s * .84)); c.dodaj('glass', cyl(.06, .004), OXL, T(1.336, .545, s * .84))
        # reflektor
        R = (OX, T(2.05, -.2, s * .5)); c.dodaj('chrome', lathe([[0, -.10], [.10, -.09], [.165, -.03], [.178, .02], [.195, .035], [.198, .055], [.185, .072], [.165, .070], [.158, .045], [.158, .02], [0, .02]], faza=.006), *R); c.dodaj('white', lathe([[0, .022], [.157, .022], [.155, .05], [.10, .03], [0, .026]], faza=.002), *R); c.dodaj('glass', lathe([[.160, .050], [.157, .072], [.13, .098], [.09, .117], [.045, .127], [0, .13]], faza=0), *R)
        c.dodaj('orange', nit(.035, .035), T(1.90, .035, s * .60)); c.dodaj('chrome', ring(.046, .03, .02), T(1.90, .032, s * .60))
    # szyba przednia z ramką, słupkiem i wycieraczkami
    W = baza((1.352, .597, 0), (0, 0, -1), (-.2272, .9738, 0), (.9738, .2272, 0)); sz = prost(1.14, .50, .06); c.dodaj('window', plyta(sz, .02, .004), T(0, 0, 0), W); c.dodaj('chrome', ramka(odsun(sz, .014), .03, .05, .011), W); c.dodaj('chrome', plyta(prost(.028, .50, .01), .045, .009), W)
    for x in (-.30, .27): c.dodaj('steel', rura([(x, -.29, .03), (x + .02, -.20, .035), (x + .14, .06, .026)], .007, n=6), W); c.dodaj('black', box(.012, .26, .012, .002), RZ(-.45), T(x + .12, .02, .020), W)
    # atrapa chłodnicy: ciemne wgłębienie, ramka, żebra
    G = baza((2.088, -.20, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0)); gr = zaokr([(-.27, -.235), (.27, -.235), (.30, .16), (.22, .235), (-.22, .235), (-.30, .16)], .05); c.dodaj('black', plyta(gr, .014, .003), G); c.dodaj('chrome', ramka(odsun(gr, .02), .032, .05, .012), T(0, 0, .012), G)
    for i in range(6): y = -.17 + i * .066; c.dodaj('chrome', plyta(prost(.545 + .02 * min(i, 3) - .03 * max(0, i - 3), .024, .011, 0, y), .034, .010), T(0, 0, .018), G)
    c.dodaj('chrome', plyta(prost(.028, .44, .01), .05, .012), T(0, 0, .02), G); c.dodaj('red', plyta(zaokr([(-.045, .20), (0, .155), (.045, .20), (.045, .255), (-.045, .255)], .008, 3), .02, .006), T(0, 0, .042), G)
    # maska: listwa, ozdoba, żaluzje
    a = math.atan2(-.08, .65); nm = lambda x: .285 - (x - 1.30) * .123; c.dodaj('chrome', plyta(prost(.50, .022, .010), .02, .007), OZT, RZ(a), T(1.66, nm(1.66) + .004, 0)); c.dodaj('chrome', przekroje([[(x, y + r * 1.1 * math.cos(t), .55 * r * math.sin(t)) for t in np.linspace(0, PI2, 12, endpoint=False)] for x, y, r in ((1.62, .285, .004), (1.70, .285, .022), (1.80, .272, .036), (1.90, .245, .034), (1.955, .225, .006))]))
    for s in (1, -1): c.dodaj('paint', polacz([plyta(prost(.036, .20, .017), .022, .010).m(OZT).m(RZ(a + .12)).przesun(x, nm(x) + .004, s * .27) for x in np.arange(1.50, 1.80, .058)]))
    for x in (.62, .84, 1.06): c.dodaj('paint', plyta(prost(.05, 1.1, .024), .018, .008), OZT, T(x, 1.05, 0))

    # Skrzynia: blachy z przetłoczeniami, klapa na zawiasach z łańcuszkami, osłona nad kabiną
    c = P['skrzynia']; c.usun(); y0, y1 = -.35, .54
    c.dodaj('paint', plyta(prost(2.46, 1.68, .04), .035, .008), OZT, T(0, y0 + .02, 0)); os = zaokr([(1.205, y0), (1.25, y0), (1.25, .875), (1.68, .945), (1.68, .975), (1.205, .905)], [.01, .01, .05, .01, .01, .06]); c.dodaj('paint', plyta(os, 1.62, .010))
    c.dodaj('paint', polacz([plyta(prost(.40, .04, .018), .02, .008).m(OZT).m(RZ(.163)).przesun(1.45, .942, z) for z in (-.55, -.18, .18, .55)]))
    for s in (1, -1):
        c.dodaj('paint', plyta([(-1.21, y0), (1.24, y0), (1.24, y1), (-1.21, y1)], .034, .008), T(0, 0, s * .826)); c.dodaj('paint', plyta(zaokr([(1.23, .50), (1.23, .90), (1.13, .90), (.80, .55), (.80, .50)], .02, 3), .03, .008), T(0, 0, s * .795))
        for i in range(5): c.dodaj('paint', plyta(zaokr([(-.055, -.27), (.055, -.27), (.045, .50), (-.045, .50)], .02, 3), .05, .016), T(-1 + i * .5, 0, s * .862))
        for i in range(4):
            for y in (-.13, .10, .33): c.dodaj('paint', plyta(prost(.32, .075, .036), .028, .012), T(-.75 + i * .5, y, s * .843))
        c.dodaj('chrome', rura([(-1.27, .56, s * .853), (0, .56, s * .853), (1.27, .56, s * .853)], .046, n=16, krok=.6)); c.dodaj('chrome', polacz([lathe([[0, 0], [.046, 0], [.040, .022], [.02, .034], [0, .036]]).m(OX if e > 0 else OXL).przesun(e * 1.269, .56, s * .853) for e in (-1, 1)]))
        for x in (-1.0, .95): c.dodaj('paint', plyta(prost(.22, .15, .03), .036, .008), RX(-s * .24), T(x, -.352, s * .858))
        c.dodaj('steel', polacz([nit(.018, .012, 10).m(OZ if s > 0 else OZT).przesun(-1 + i * .5, y, s * .886) for i in range(5) for y in (-.21, .44)]))
    B0 = baza((-1.245, .085, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0)); kl = prost(1.60, .80, .03); c.dodaj('paint', plyta(kl, .034, .01), B0); c.dodaj('paint', ramka(kl, .07, .03, .012), T(0, 0, .022), B0)
    for x in (-.4, .4): c.dodaj('paint', plyta(prost(.06, .68, .025, x), .032, .014), T(0, 0, .024), B0); c.dodaj('steel', polacz([cyl(.030, .15).m(OX).przesun(x, .435, .02), plyta(prost(.10, .13, .02, x, .375), .016, .005).przesun(0, 0, .040)]), B0)
    c.dodaj('steel', cyl(.018, 1.66), OX, T(0, .435, .02), B0); c.dodaj('cream', tekst('PIACH · ŻWIR', .10, .010), T(0, .06, .016), B0)
    for x in (-.70, .70): c.dodaj('steel', rura([(x, -.32, .03), (x, -.36, .06), (x, -.42, .055), (x + .05, -.44, .055)], .015, n=8), B0); c.dodaj('steel', nit(.035, .02), OZ, T(x, -.30, .032), B0)
    og = rura([(-.022, -.008, 0), (-.022, .008, 0), (0, .017, 0), (.022, .008, 0), (.022, -.008, 0), (0, -.017, 0)], .006, True, 6, .012)
    for s in (1, -1):
        for i in range(9): t = i / 8; c.dodaj('steel', og, RX(H * (i % 2)), RZ(-.95 + .9 * t), T(-1.295 - .012 * math.sin(t * 3), .30 - .27 * t - .06 * math.sin(t * math.pi), s * .79))
    # ładunek: usypisko z bryłami
    nx, nz = 46, 32; X, Z = np.meshgrid(np.linspace(-1.20, 1.19, nx), np.linspace(-.80, .80, nz)); v = np.stack([X.ravel(), X.ravel() * 0, Z.ravel()], 1); wys = lambda x, z: .02 + .30 * np.exp(-((x + .42) / .42) ** 2 - (z / .55) ** 2) + .27 * np.exp(-((x - .45) / .5) ** 2 - ((z + .1) / .6) ** 2); v[:, 1] = wys(v[:, 0], v[:, 2]) + .09 * (szum(v, 5) - .5) + .05 * (szum(v, 13, 3) - .5)
    c.dodaj('coffee', B.napraw(Siatka(v, [(j * nx + i, (j + 1) * nx + i, (j + 1) * nx + i + 1, j * nx + i + 1) for j in range(nz - 1) for i in range(nx - 1)]))); rng = np.random.default_rng(3)
    for i in range(95):
        x, z = rng.uniform(-1.1, 1.1), rng.uniform(-.72, .72); r = .035 + .085 * rng.random() ** 2.2; c.dodaj('coffee' if i % 5 else 'clay', kamien(r, i + .1, (1.15, .8, 1), 1 if r < .075 else 2, .42), RY(i * 1.7), RX(i * .9), T(x, float(wys(x, z)) + r * .25, z))

    # Rama: tłoczony spód, podłużnice, resory, mosty, zbiornik, zderzaki
    c = P['rama']; c.usun(); c.dodaj('black', plyta(prost(4.06, .98, .08), .05, .012), OZT, T(0, -.60, 0)); c.dodaj('black', ramka(prost(4.08, 1.0, .09), .035, .11, .012), OZT, T(0, -.625, 0))
    for s in (1, -1):
        c.dodaj('iron', plyta(zaokr([(-1.98, -.60), (1.95, -.60), (1.95, -.50), (1.6, -.42), (-1.98, -.42)], .02, 3), .05, .010, [prost(.22, .06, .03, x, -.50) for x in (-1.62, -.9, -.45, .75)]), T(0, 0, s * .428)); c.dodaj('iron', plyta(prost(3.5, .09, .01), .02, .006), OZT, T(-.2, -.425, s * .455)); c.dodaj('steel', polacz([nit(.017, .011, 10).m(OZ if s > 0 else OZT).przesun(x, y, s * .453) for x in (-1.85, -1.4, -.68, -.2, .3, .55) for y in (-.46, -.55)]))
        for x0 in (-1.25, 1.3):
            for i in range(3): q = .34 - i * .085; g, _ = tasma([(x0 - q, -.665 - .018 * i + .09 * (q / .34) ** 2 * .6 - .0, s * .56), (x0, -.715 - .018 * i, s * .56), (x0 + q, -.665 - .018 * i + .09 * (q / .34) ** 2 * .6, s * .56)], lambda p: (0, 1, 0), .09, .015, krok=.07); c.dodaj('steel', g)
            c.dodaj('iron', polacz([box(.10, .075, .12, .012).przesun(x0, -.715, s * .56), *[lathe([[0, -.055], [.032, -.055], [.032, .055], [0, .055]]).m(OZ).przesun(x0 + e * .345, -.615, s * .56) for e in (-1, 1)]]))
        c.dodaj('rubber', plyta(prost(.30, .33, .03), .016, .005), RY(H), T(-1.90, -.76, s * .83)); c.dodaj('steel', box(.03, .035, .32, .006), T(-1.90, -.60, s * .83)); c.dodaj('iron', box(.03, .03, .40, .006), T(-1.90, -.61, s * .62))
        c.dodaj('iron', plyta(zaokr([(-2.03, -.46), (-1.88, -.46), (-1.91, -.22), (-1.955, -.175), (-2.0, -.22)], .02, 4), .035, .008), T(0, 0, s * .60)); c.dodaj('steel', nit(.03, .02), OZ if s > 0 else OZT, T(-1.955, -.225, s * .617)); c.dodaj('iron', box(.12, .05, .2, .01), T(-1.955, -.48, s * .52))
        c.dodaj('red', nit(.05, .035), OXL, T(-2.045, -.575, s * .36)); c.dodaj('chrome', ring(.062, .046, .02), OXL, T(-2.045, -.575, s * .36))
    for x in (-1.25, 1.3): c.dodaj('steel', lathe([[0, -.875], [.045, -.875], [.055, -.86], [.055, .86], [.045, .875], [0, .875]]), OZ, T(x, -.78, 0))
    c.dodaj('iron', lathe([[0, -.62], [.075, -.62], [.08, -.55], [.085, -.24], [.13, -.15], [.165, -.06], [.165, .06], [.13, .15], [.085, .24], [.08, .55], [.075, .62], [0, .62]]), OZ, T(-1.25, -.78, 0)); c.dodaj('iron', lathe([[0, 0], [.11, 0], [.10, .05], [.05, .085], [0, .09]]), OXL, T(-1.38, -.78, 0)); c.dodaj('steel', cyl(.035, 1.9), OX, RZ(.035), T(-.2, -.745, 0)); c.dodaj('iron', plyta(zaokr([(1.24, -.84), (1.36, -.84), (1.36, -.72), (1.24, -.72)], .02, 3), 1.24, .02))
    c.dodaj('chrome', przekroje([[(2.08 + k * dx - .10 * (abs(z) / .85) ** 4, -.55 + k * dy, z) for dx, dy in ((-.05, -.115), (.03, -.12), (.07, -.09), (.08, -.05), (.066, 0), (.08, .05), (.07, .09), (.03, .12), (-.05, .115), (-.055, 0))] for z, k in [(-.85, .55), (-.845, .85), (-.83, 1)] + [(z, 1) for z in np.linspace(-.75, .75, 13)] + [(.83, 1), (.845, .85), (.85, .55)]]))
    for z in (-.36, .36): c.dodaj('chrome', plyta(prost(.15, .27, .05), .05, .018), RY(H), T(2.15, -.545, z))
    c.dodaj('cream', plyta(prost(.36, .115, .02), .014, .004), RY(H), T(2.155, -.55, 0)); c.dodaj('black', tekst('W · 1932', .06, .006), RY(H), T(2.162, -.55, 0)); c.dodaj('steel', polacz([nit(.011, .008, 8).m(OX).przesun(2.162, -.55, z) for z in (-.16, .16)]))
    c.dodaj('steel', lathe([[0, -.30], [.09, -.30], [.125, -.285], [.13, -.27], [.13, .27], [.125, .285], [.09, .30], [0, .30]]), OX, T(.02, -.66, -.64)); c.dodaj('iron', polacz([ring(.139, .128, .035).m(OX).przesun(x, -.66, -.64) for x in (-.16, .20)])); c.dodaj('brass', lathe([[0, 0], [.04, 0], [.04, .035], [.03, .042], [0, .042]]), T(-.05, -.535, -.66)); c.dodaj('iron', polacz([box(.035, .05, .2, .008).przesun(x, -.60, -.52) for x in (-.16, .20)]))
    c.dodaj('iron', plyta(zaokr([(-.24, -.60), (.04, -.60), (.0, -.37), (-.06, -.31), (-.14, -.31), (-.20, -.37)], .03, 4), .03, .008), T(0, 0, .47)); c.dodaj('iron', cyl(.075, .06), OZ, T(-.1, -.42, .508)); c.dodaj('steel', rura([(.9, -.70, -.35), (.2, -.71, -.36), (-.9, -.71, -.34), (-1.0, -.72, -.45), (-1.02, -.72, -.60)], .035, n=10, krok=.06))

    for k in ('k1', 'k2', 'k3', 'k4'): d = P[k].d; w = .3 if d['at'][0] > 0 else .36; P[k].usun(); dodaj(P[k], opona(w, 1 if d['at'][2] > 0 else -1))

    c = P['korbka']; c.usun(); c.dodaj('brass', lathe([[0, -.08], [.09, -.08], [.10, -.07], [.10, .0], [.075, .02], [.075, .055], [0, .055]]), OZ); c.dodaj('steel', ramie_korby([(0, 0), (.02, -.15), (0, -.30)], .062, .05, .062, .062, .05, .036), T(0, 0, .082)); c.dodaj('steel', szesciokat(.035, .025), OZ, T(0, 0, .11)); c.dodaj('steel', cyl(.02, .06), OZ, T(0, -.30, .12)); c.dodaj('black', lathe([[0, -.06], [.045, -.06], [.05, -.05], [.075, .0], [.08, .03], [.065, .075], [.03, .092], [0, .095]]), OZ, T(0, -.30, .19))
