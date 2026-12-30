"""Wrotka na klucz: tłoczona rama, odlewane wózki na gumowych poduszkach, kółka z łożyskami, skórzany zapiętek z klamrą"""
from detale._d5 import *


def wozek():
    """Wózek przedni w układzie osi kółek (środek osi w zerze, tył w stronę -x)"""
    o = [('steel', plyta(prost(.56, .44, .05), .035, .008).m(OZT).przesun(-.02, .3525, 0)), ('steel', polacz([sruba6(.034, .03).m(RX(math.pi)).przesun(x, .336, z) for x in (-.24, .20) for z in (-.165, .165)]))]
    guma = lambda y, h, r: lathe([[.03, y], [r * .84, y], [r * .97, y + h * .2], [r, y + h * .5], [r * .97, y + h * .8], [r * .84, y + h], [.03, y + h], [.03, y]])
    o += [('steel', lathe([[0, .335], [.15, .335], [.16, .325], [.16, .305], [.03, .305], [0, .305]]).przesun(-.15, 0, 0)), ('rubber', polacz([guma(.215, .095, .145), guma(.075, .085, .125)]).przesun(-.15, 0, 0)), ('steel', ring(.145, .03, .014).przesun(-.15, .068, 0)), ('steel', cyl(.034, .4).przesun(-.15, .17, 0)), ('steel', szesciokat(.062, .045).m(RX(math.pi)).przesun(-.15, .06, 0))]
    pl = plyta(zaokr([(-.30, .155), (-.30, .215), (-.06, .225), (.06, .09), (.10, 0), (.02, -.08), (-.08, -.04), (-.07, .10)], .03), .13, .02)
    o.append(('iron', odlew([cyl(.155, .062).przesun(-.15, .186, 0), pl, cyl(.088, .70).m(OZ), cyl(.105, .06).m(OZ).przesun(0, 0, .33), cyl(.105, .06).m(OZ).przesun(0, 0, -.33), przekroje([[(.02 + .05 * math.cos(a), y, z + r * math.sin(a)) for a in np.linspace(0, PI2, 12, endpoint=False)] for y, z, r in ((.0, 0, .30), (.07, 0, .20), (.15, 0, .10))]), przekroje([[(x, y + r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, PI2, 12, endpoint=False)] for x, y, r in ((.0, .05, .07), (.12, .19, .055), (.20, .275, .045), (.21, .31, .035))])], .019, 4, 3600)))
    return o


def kolko(s):
    """Kółko, strona s to zewnętrzna"""
    o = [('w_czerwony', lathe([[.196, -.15], [.235, -.17], [.29, -.17], [.30, -.158], [.325, -.158], [.335, -.17], [.365, -.168], [.405, -.145], [.42, -.10], [.42, .10], [.405, .145], [.365, .168], [.335, .17], [.325, .158], [.30, .158], [.29, .17], [.235, .17], [.196, .15], [.196, -.15]], faza=.016))]
    o += [('chrome', lathe([[.172, -.16], [.20, -.165], [.205, -.155], [.196, -.145], [.196, .145], [.205, .155], [.20, .165], [.172, .16], [.172, -.16]], faza=.004)), ('steel', ring(.174, .06, .02).przesun(0, .04, 0))]
    o += [(m, g.przesun(0, .115, 0)) for m, g in lozysko(.172, .062, .075, 8, .03)]; o += [('steel', ring(.172, .07, .012).przesun(0, -.14, 0)), ('steel', ring(.085, .054, .055).przesun(0, -.183, 0)), ('steel', ring(.098, .054, .012).przesun(0, .158, 0)), ('brass', szesciokat(.075, .046).przesun(0, .164, 0))]
    return [(m, g.m(OZ if s > 0 else OZT)) for m, g in o]


def popraw(P):
    # Rama: tłoczone koryto, wózki
    c = P['rama']; c.usun(); O = zaokr([(-1.75, -.2), (-1.68, -.32), (-1.36, -.32), (-1.30, -.25), (-.98, -.25), (-.90, -.495), (.90, -.495), (.98, -.25), (1.30, -.25), (1.36, -.32), (1.68, -.32), (1.75, -.2), (1.75, .2), (1.68, .32), (1.36, .32), (1.30, .25), (.98, .25), (.90, .495), (-.90, .495), (-.98, .25), (-1.30, .25), (-1.36, .32), (-1.68, .32), (-1.75, .2)], .05, 4)
    c.dodaj('steel', plyta(O, .05, .012).m(OZT), T(0, -.597, 0)); c.dodaj('steel', polacz([plyta(prost(.9, .045, .022, 0, z), .02, .009).m(OZT).przesun(0, -.623, 0) for z in (-.3, -.1, .1, .3)]))
    B1 = zaokr([(-.86, -.615), (.86, -.615), (.95, -.50), (.97, -.285), (-.97, -.285), (-.95, -.50)], [.05, .05, .08, .03, .03, .08])
    for s in (-1, 1):
        c.dodaj('steel', plyta(B1, .032, .01), T(0, 0, s * .48)); c.dodaj('steel', polacz([plyta(prost(.44, .15, .07, x, -.45), .024, .011) for x in (-.56, 0, .56)]), T(0, 0, s * .498)); c.dodaj('steel', polacz([nit(.024, .016).m(OZ if s > 0 else OZT).przesun(x, y, s * .495) for x in (-.86, -.28, .28, .86) for y in ((-.45,) if abs(x) < .5 else (-.36, -.52))]))
    W = wozek()
    for x in (1.15, -1.15): dodaj(c, W, RY(0 if x > 0 else math.pi), T(x, -1.0, 0)); c.dodaj('steel', lathe([[0, -.78], [.042, -.78], [.055, -.765], [.055, .765], [.042, .78], [0, .78]]), OZ, T(x, -1.0, 0))
    for k in ('k1', 'k2', 'k3', 'k4'): P[k].usun(); dodaj(P[k], kolko(1 if P[k].d['at'][2] > 0 else -1))

    # Zapiętek: skórzana cholewka na stalowej obejmie, pasek z klamrą
    c = P['pieta']; c.usun(); xc = -1.12; gora = lambda a: .67 - .20 * abs((a - math.pi) / 1.12) ** 2.6; kat = np.linspace(math.pi - 1.12, math.pi + 1.12, 61); pt = lambda a, r, y: (xc + r * math.cos(a), y, r * math.sin(a)); wyp = lambda k: .672 - .035 * math.sin(k * math.pi) + .018 * k; S = []
    for a in kat: t = gora(a); K = np.linspace(0, 1, 9); S.append([pt(a, wyp(k), -.12 + (t + .12) * k) for k in K] + [pt(a, wyp(k) - .045, -.12 + (t + .12) * k) for k in K[::-1]])
    c.dodaj('leather', przekroje(S)); g = [pt(a, wyp(1) - .022, gora(a)) for a in kat]; c.dodaj('leather', rura(g[::4], .03, n=10))
    def sciezka(h, od=.004): return [(np.array(pt(a, wyp(h(a)) + od, -.12 + (gora(a) + .12) * h(a))), np.array([-math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, math.sin(a)]), np.array([0, 1., 0])) for a in kat]
    for h in (lambda a: 1 - .075 / (gora(a) + .12), lambda a: 1 - .12 / (gora(a) + .12), lambda a: .27): c.dodaj('cream', szwy(sciezka(h), 0, odst=.002))
    tyl = [pt(math.pi, wyp(k) + .012, -.10 + .72 * k) for k in np.linspace(0, 1, 9)]; s, R = tasma(tyl, lambda p: (-1, 0, 0), .16, .022); c.dodaj('leather', s); c.dodaj('cream', szwy(R, .06)); c.dodaj('cream', szwy(R, -.06))
    ob = [(-.80, -.20, .49), (-.96, -.14, .62)] + [pt(a, .70, -.055 + .03 * math.cos(a - math.pi)) for a in np.linspace(1.72, PI2 - 1.72, 21)] + [(-.96, -.14, -.62), (-.80, -.20, -.49)]; s, R = tasma(ob, lambda p: (p[0] - xc, 0, p[2]), .13, .028); c.dodaj('steel', s)
    for i in (12, len(R) // 2 - 5, len(R) // 2 + 5, len(R) - 13): p, t, n, b = R[i]; c.dodaj('brass', nit(.03, .02), baza(p + n * .013, t, n, b))
    C0 = np.array([-1.12, .40, 0]); nor = lambda p: p - C0; s, R = tasma([(-1.44, .36, .655), (-1.33, .46, .665), (-1.10, .68, .60), (-.86, .88, .37), (-.77, .97, 0), (-.86, .88, -.37), (-1.10, .68, -.60), (-1.33, .46, -.665), (-1.44, .36, -.655)], nor, .17, .03); c.dodaj('leather', s); c.dodaj('cream', szwy(R, .066, odst=.013)); c.dodaj('cream', szwy(R, -.066, odst=.013)); m = len(R)
    for i in (1, m - 2): p, t, n, b = R[i]; c.dodaj('brass', nit(.042, .024), baza(p + n * .014, t, n, b))
    kl = int(m * .24); p, t, n, b = R[kl]; M = baza(p + n * .036, t, b, np.cross(t, b)); zw = 1 if np.cross(t, b) @ n > 0 else -1
    c.dodaj('brass', polacz([rura([(x, y, 0) for x, y in zaokr([(-.10, -.115), (.10, -.115), (.10, .115), (-.10, .115)], .035, 3)], .017, True, 10), rura([(-.10, 0, .012 * zw), (0, 0, .03 * zw), (.105, 0, .022 * zw)], .013, n=8), rura([(-.10, -.11, 0), (-.10, 0, 0), (-.10, .11, 0)], .019, n=10)]), M)
    s, Q = tasma([q[0] + q[2] * (.030 if i > kl + 3 else .020) for i, q in enumerate(R) if kl + 1 <= i <= int(m * .56)], nor, .155, .022, skala=lambda t: 1 if t < .88 else max(.12, 1 - ((t - .88) / .12) ** 2 * .88)); c.dodaj('leather', s); c.dodaj('cream', szwy(Q[:-6], .058, odst=.009)); c.dodaj('cream', szwy(Q[:-6], -.058, odst=.009))
    for i in range(6, len(Q) - 5, 3): p, t, n, b = Q[i]; c.dodaj('brass', toczona([[.013, 0], [.022, 0], [.022, .004], [.013, .006], [.013, 0]], 14, 0), baza(p + n * .010, t, n, b)); c.dodaj('czern', toczona([[0, 0], [.013, 0], [0, .001]], 12, 0), baza(p + n * .0115, t, n, b))
    p, t, n, b = R[kl + 5]; o = zaokr([(-.098, -.03), (.098, -.03), (.098, .056), (-.098, .056)], .025, 3); s, _ = tasma([p + b * x + n * y for x, y in o], lambda q: q - p - n * .012, .05, .018, True, gladka=False); c.dodaj('leather', s)

    # Zaciski noska: wygięte łapy z blachy, przykręcone od spodu
    c = P['nosek']; c.usun()
    for z in (-1, 1):
        s, R = tasma([(1.25, -.305, z * .24), (1.25, -.305, z * .50), (1.25, -.275, z * .625), (1.25, -.17, z * .668), (1.25, .02, z * .68), (1.25, .14, z * .66), (1.25, .212, z * .58), (1.25, .205, z * .47)], lambda p, z=z: (0, p[1] + .02, p[2] - z * .3), .48, .032, krok=.04, skala=lambda t: 1 - .28 * max(0, (t - .45) / .55) ** 1.5); c.dodaj('steel', s)
        c.dodaj('steel', rura([(1.08, .198, z * .465), (1.25, .198, z * .46), (1.42, .198, z * .465)], .024, n=10)); m = OZ if z > 0 else OZT; c.dodaj('steel', polacz([plyta(prost(.035, .20, .017, x, -.03), .02, .009) for x in (1.13, 1.37)]), T(0, 0, z * .692)); c.dodaj('leather', plyta(prost(.36, .09, .03, 1.25, .115), .018, .006), RX(-z * .22), T(0, .0, z * .628))
        for x in (1.06, 1.44): c.dodaj('steel', nit(.032, .022), m, T(x, -.12, z * .688))
        c.dodaj('steel', szesciokat(.05, .032), m, T(1.25, -.10, z * .69)); c.dodaj('steel', ring(.075, .03, .01), m, T(1.25, -.10, z * .694))

    # Platforma: blacha z zawiniętym brzegiem, karbowana guma w ramce, znaczek
    c = P['platforma']; obr = [tuple(q) for q in c.d['bryly'][0]['a'][0]]; c.usun(); pl = lambda o, g, y, f=.01, d=(): plyta(o, g, f, d).m(OZT).przesun(0, y, 0)
    c.dodaj('paint', pl(obr, .05, .035, .02)); c.dodaj('paint', pl(odsun(obr, -.003), .11, -.005, .014, [odsun(obr, -.04)])); A = np.array(obr); G = A[A[:, 1] > 0]; G = G[np.argsort(G[:, 0])]; sz = lambda x: float(np.interp(x, G[:, 0], G[:, 1]))
    X = np.linspace(-1.27, 1.25, 30); mata = zaokr([(x, -(sz(x) - .075)) for x in X] + [(x, sz(x) - .075) for x in X[::-1]], .06, 4); c.dodaj('rubber', pl(odsun(mata, -.012), .016, .064, .004)); c.dodaj('steel', pl(mata, .02, .064, .006, [odsun(mata, -.018)]))
    for x in np.arange(-1.18, 1.2, .068):
        w = sz(x) - .115
        for a, b in ([(-w, w)] if abs(x) > .19 else [(-w, -.20), (.20, w)]): c.dodaj('rubber', fazuj(box(.034, .018, b - a, .001), .007, 1), T(x, .078, (a + b) / 2))
    c.dodaj('brass', lathe([[0, .06], [.165, .06], [.165, .078], [.15, .088], [.135, .088], [.128, .078], [0, .078]])); c.dodaj('brass', tekst('KURIER', .038, .010), OZT, T(0, .077, -.045)); c.dodaj('brass', tekst('1932', .058, .010), OZT, T(0, .077, .035)); c.dodaj('paint', polacz([plyta(prost(.10, .5 if x < 0 else .72, .045, x, 0), .016, .007).m(OZT).przesun(0, .062, 0) for x in (-1.52, 1.56)]))

    # Mechanizm: prawdziwe łożyska i gumowe poduszki
    for k in ('l1', 'l2', 'l3', 'l4'): P[k].usun(); dodaj(P[k], lozysko(.17, .035, .1, 8, .03, .1), OZ)
    for k in ('g1', 'g2'):
        c = P[k]; c.usun(); pr = [[.035, -.108]]
        for i in range(3): y = -.108 + i * .072; pr += [[.088, y + .004], [.104, y + .020], [.108, y + .036], [.104, y + .052], [.088, y + .068]]
        c.dodaj('rubber', lathe(pr + [[.035, .108], [.035, -.108]], faza=.006), OZ); c.dodaj('steel', polacz([lathe([[.03, -.011], [.112, -.011], [.116, 0], [.112, .011], [.03, .011], [.03, -.011]], faza=.003).przesun(0, y, 0) for y in (-.119, .119)]), OZ); c.dodaj('steel', szesciokat(.05, .018), OZ, T(0, 0, .128))
