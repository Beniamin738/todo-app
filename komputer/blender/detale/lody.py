"""Maszynka do lodów: wiadro z klepek z obręczami i pałąkiem, żeliwna głowica, lód z solą dookoła bębenka"""
from detale._d5 import *

ZB = lambda y: .957 + .043 * min(1, (y + 2.05) / 2.2)  # zbieżność wiadra ku dołowi


def zbiez(s): k = np.array([ZB(y) for y in s.v[:, 1]]); s.v = s.v * np.stack([k, np.ones(len(k)), k], 1); return s


def popraw(P):
    # Wiadro
    c = P['wiadro']; c.usun(); n = 18; w = math.pi / n - .0035; ob = [(1.24 * math.sin(a), 1.24 * math.cos(a)) for a in np.linspace(-w, w, 7)] + [(1.115 * math.sin(a), 1.115 * math.cos(a)) for a in np.linspace(w, -w, 5)]; kl = []
    for i in range(n):
        d = .012 * math.sin(i * 2.4); g = plyta(ob, 2.2 - abs(d), .016).m(OZT).przesun(0, -.95 - abs(d) / 2, .006 * math.sin(i * 5.1))
        g.v[:, 1] = np.where(np.abs(g.v[:, 0]) < .19, g.v[:, 1], g.v[:, 1]); kl.append(g.obroc('y', i / n * PI2))
    c.dodaj('paint', zbiez(polacz(kl))); c.dodaj('oak', lathe([[0, -2.0], [1.075, -2.0], [1.085, -1.93], [0, -1.93]]))
    for x in (-.55, 0, .55): c.dodaj('oak', box(.02, .012, 1.8 if not x else 1.5, .004), T(x, -1.927, 0))
    for y in (-1.75, -.3):
        r = 1.246 * ZB(y); dr = .0014 / .065; pas = lambda a, b, h: lathe([[r + a - h * dr, y - h], [r + b - h * dr, y - h], [r + b + h * dr, y + h], [r + a + h * dr, y + h], [r + a - h * dr, y - h]], faza=.006)
        c.dodaj('iron', pas(-.006, .018, .07)); q = -.9 if y < -1 else 2.2; c.dodaj('iron', zawin(plyta(prost(.36, .138, .012), .014, .004), r + .022).obroc('y', q))
        for dx in (-.11, .11):
            for dy in (-.032, .032): c.dodaj('iron', nit(.021, .014), OZ, T(dx * .9, y + dy, r + .028 - .01 * abs(dx)), RY(q))
    # pałąk z drewnianym uchwytem, odłożony na bok, i jego uszy
    for s in (1, -1):
        M = RY(0 if s > 0 else math.pi); r = 1.243 * ZB(-.6); c.dodaj('iron', zawin(plyta(zaokr([(-.09, -.95), (.09, -.95), (.09, -.62), (.05, -.50), (-.05, -.50), (-.09, -.62)], .04), .024, .006), r + .004), M)
        for y in (-.88, -.70): c.dodaj('iron', nit(.026, .018), OZ, T(0, y, r + .016), M)
        c.dodaj('iron', tor(.048, .017).obroc('y', H), T(0, -.555, r + .05), M)
    t = np.linspace(0, math.pi, 25); Rp = 1.335; dr = [(-Rp * math.sin(a), -.60 - .92 * math.sin(a) ** 1.3, (Rp - .09) * math.cos(a) + .035 * math.copysign(1, math.cos(a)) * (abs(math.cos(a)) > .96)) for a in t]
    c.dodaj('iron', rura([(.0, -.512, 1.275), (.035, -.53, 1.30), (.0, -.60, 1.31)] + dr[2:-2] + [(.0, -.60, -1.31), (.035, -.53, -1.30), (.0, -.512, -1.275)], .024, krok=.04))
    c.dodaj('walnut', lathe([[.022, -.30], [.052, -.30], [.066, -.28], [.082, -.12], [.086, 0], [.082, .12], [.066, .28], [.052, .30], [.022, .30], [.022, -.30]]), OZ, T(-Rp - .005, -1.52, 0))
    # odpływ solanki z korkiem i zaczepy głowicy
    a = .52; r = 1.247 * ZB(-1.4); c.dodaj('brass', lathe([[.045, -.02], [.09, -.02], [.09, .012], [.07, .022], [.06, .05], [.045, .05], [.045, -.02]]), OZ, T(0, -1.42, r), RY(a)); c.dodaj('oak', lathe([[0, 0], [.045, 0], [.052, .11], [.045, .125], [0, .125]]), OZ, T(0, -1.42, r), RY(a))
    for s in (-1, 1):
        c.dodaj('iron', zawin(plyta(zaokr([(-.13, -.24), (.13, -.24), (.13, .02), (-.13, .02)], .03), .02, .005), 1.25), RY(s * H)); c.dodaj('iron', polacz([nit(.024, .016).m(OZ).przesun(x, -.05, 1.257) for x in (-.09, .09)]), RY(s * H))

    # Bębenek z pokrywką, dookoła tłuczony lód na soli
    c = P['bebenek']; c.usun(); pr = [[0, -1.8], [.80, -1.8], [.84, -1.76], [.845, -1.6]]
    for y in (-1.5, -.9, -.3): pr += [[.845, y - .05], [.862, y - .025], [.862, y + .025], [.845, y + .05]]
    c.dodaj('alu', lathe(pr + [[.845, .02], [0, .02]])); c.dodaj('chrome', lathe([[.80, .0], [.875, .0], [.895, .02], [.895, .06], [.875, .08], [.82, .085], [.60, .125], [.30, .14], [0, .14]]))
    v, f = [], []; nr, na = 9, 96
    for j in range(nr):
        for i in range(na): r = .86 + (1.112 - .86) * j / (nr - 1); q = i / na * PI2; v.append((r * math.sin(q), 0, r * math.cos(q)))
    v = np.array(v); v[:, 1] = .015 + .06 * (szum(v, 9) - .5) + .05 * (szum(v, 3.3, 4) - .5); f = [(j * na + i, (j + 1) * na + i, (j + 1) * na + (i + 1) % na, j * na + (i + 1) % na) for j in range(nr - 1) for i in range(na)]; c.dodaj('white', B.napraw(Siatka(v, f)))
    rng = np.random.default_rng(4)
    for i in range(74):
        q = i * 2.39996; r = .985 + .055 * math.sin(i * 3.7); k = rng.uniform(.045, .085); c.dodaj('glass', kamien(k, i + .3, (1, .8, 1.15), 1, .4), RX(rng.uniform(0, 6)), RY(rng.uniform(0, 6)), T(r * math.sin(q), .03 + rng.uniform(0, .05), r * math.cos(q)))

    # Skrzynka przekładni: odlew z pogrubionym brzegiem, tabliczką i poprzeczką z zaczepami
    c = P['skrzynka']; c.usun(); obr = prost(2.0, 1.66, .15); otw = [prost(1.8, 1.46, .05)]; PL = lambda o, g, y, d=(), f=.014: plyta(o, g, f, d).m(OZT).przesun(0, y, 0)
    c.dodaj('iron', tnij(PL(obr, .498, .42, otw), cyl(.075, .4).m(OX).przesun(1, .46, 0))); c.dodaj('iron', PL(prost(1.88, 1.54, .1), .03, .19)); c.dodaj('iron', PL(odsun(obr, .028), .05, .638, [odsun(obr, -.05)], .012)); c.dodaj('iron', PL(odsun(obr, .02), .035, .20, [odsun(obr, -.05)], .012))
    for x in (-1, 1):
        for z in (-1, 1): c.dodaj('iron', lathe([[0, .25], [.062, .25], [.068, .27], [.062, .664], [0, .664]]), T(x * .868, 0, z * .698)); c.dodaj('iron', plyta(zaokr([(0, 0), (.055, 0), (.03, .40), (0, .40)], .01, 2), .06, .01), RY(-z * H), T(x * .62, .215, z * .825))
    for z in (-1, 1):
        M = (T(0, .43, 0), T(0, 0, .83), RY(0 if z > 0 else math.pi)); c.dodaj('iron', ramka(prost(1.06, .27, .05), .022, .03, .008), *M); c.dodaj('iron', tekst('LODY · 1926' if z > 0 else 'PATENT No 4', .115, .016), T(0, 0, -.001), *M)
    c.dodaj('iron', lathe([[.075, -.02], [.21, -.02], [.21, .015], [.18, .035], [.075, .035], [.075, -.02]]), OX, T(1.0, .46, 0))
    for a in (.8, 2.35, 3.93, 5.5): c.dodaj('steel', nit(.02, .014), OX, T(1.012, .46 + .19 * math.sin(a), .19 * math.cos(a)))
    for s in (-1, 1):
        r = zaokr([(.98, .145), (1.265, .145), (1.265, -.25), (1.375, -.25), (1.385, .19), (1.34, .25), (1.10, .265), (.98, .27)], [0, .02, .03, .03, .06, .05, .04, 0], 5); q = plyta(r, .20, .02) + plyta(zaokr([(.98, .145), (1.265, .145), (1.265, -.18), (1.35, -.18), (1.36, .16), (.98, .2)], .02, 3), .32, .02); M = np.diag([s, 1, 1, 1.])
        c.dodaj('iron', q, M); m = OX if s > 0 else OXL
        c.dodaj('brass', polacz([radelko(.098, .045, 26, gl=.008).przesun(0, .038, 0), lathe([[0, 0], [.06, 0], [.06, .014], [.088, .016], [.088, .062], [.05, .068], [0, .068]], faza=.004)]), m, T(s * 1.378, .02, 0)); c.dodaj('steel', cyl(.03, .16), OX, T(s * 1.31, .02, 0))

    # Korba
    c = P['korba']; c.usun(); c.dodaj('brass', lathe([[0, -.018], [.12, -.018], [.14, -.005], [.14, .035], [.115, .05], [.10, .075], [0, .075]]), OX); c.dodaj('iron', lathe([[0, .06], [.062, .06], [.062, .40], [0, .40]]), OX)
    c.dodaj('iron', ramie_korby([(0, 0), (-.05, -.25), (-.04, -.52), (0, -.75)], .115, .09, .15, .135, .10, .085), RY(H), T(.46, 0, 0)); c.dodaj('steel', szesciokat(.07, .045), OX, T(.533, 0, 0)); c.dodaj('steel', lathe([[0, .53], [.045, .53], [.045, .585], [.06, .59], [.06, .612], [0, .612]]), OX, T(0, -.75, 0)); dodaj(c, raczka(.475, .14), OX, T(.61, -.75, 0)); c.dodaj('iron', nit(.05, .025), OXL, T(.386, -.75, 0))

    # Wieko: podkładki pod wkręty, żebra, mosiężny wlew oleju z radełkowanym korkiem
    c = P['wieko']; c.usun(); PO = lambda o, g, y, d=(), f=.014: plyta(o, g, f, d).m(OZT).przesun(0, y, 0)
    c.dodaj('iron', PO(prost(2.06, 1.72, .17), .085, -.0075, (), .022)); c.dodaj('iron', PO(prost(1.90, 1.56, .12), .03, .035, [prost(1.84, 1.50, .10)], .01)); c.dodaj('iron', polacz([cyl(.10, .05).przesun(x * .86, .024, z * .68) for x in (-1, 1) for z in (-1, 1)]))
    zb = plyta(zaokr([(.58, -.022), (.90, -.016), (.90, .016), (.58, .022)], .008, 2), .03, .008).m(OZT).przesun(0, .043, 0); c.dodaj('iron', polacz([zb.obroc('y', q) for q in (0, math.pi)])); c.dodaj('iron', polacz([zb.przesun(-.16, 0, 0).obroc('y', q) for q in (H, -H)]))
    c.dodaj('iron', lathe([[0, .03], [.60, .03], [.60, .05], [.575, .066], [.545, .066], [.53, .05], [0, .05]])); c.dodaj('iron', tekst('OLEJ', .075, .012, 1.15), OZT, T(0, .049, .43))
    c.dodaj('brass', wokol(nit(.03, .02), 8, .56, .4), T(0, .064, 0)); c.dodaj('brass', lathe([[0, .04], [.34, .04], [.34, .07], [.325, .085], [.25, .09], [.235, .13], [.21, .145], [0, .145]])); c.dodaj('brass', wokol(wkret(.026, .014), 6, .292, .2), T(0, .086, 0))
    c.dodaj('brass', radelko(.2, .075, 48, gl=.011), T(0, .185, 0)); c.dodaj('brass', lathe([[0, .14], [.17, .14], [.186, .148], [.188, .222], [.17, .232], [.13, .24], [.09, .262], [.05, .278], [0, .28]]))
