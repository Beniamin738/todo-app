"""Tasownica do kart: cokół, toczone nóżki, tacki z wycięciem na kciuk, talie z prawdziwych kart, gumowe rolki"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d4_wspolne import *


def _skrzynia(P):
    c = P['skrzynia']; c.usun('black'); c.usun('gold'); XZ = O('x', 90)  # obrys xy -> poziomo
    c.dodaj('black', extr(prost(3.86, 1.94, .09), .1, {'bevel': .02}), XZ, T(0, -1.69)); c.dodaj('black', extr(prost(3.78, 1.86, .08), .06, {'bevel': .02}), XZ, T(0, -1.62))
    c.dodaj('gold', listwa(prost(3.79, 1.87, .08), [(-.03, -.012), (.0, -.012), (.012, 0), (0, .012), (-.03, .012)]), XZ, T(0, -1.645))
    n = lathe([[0, -.13], [.075, -.13], [.09, -.118], [.128, -.06], [.13, -.02], [.1, .035], [.075, .05], [.075, .06], [.1, .068], [.1, .1], [0, .1]])
    for x in (-1.68, 1.68):
        for z in (-.74, .74):
            c.dodaj('gold', n, T(x, -1.8, z)); c.dodaj('rubber', cyl(.07, .02), T(x, -1.935, z))
            sx, sz = math.copysign(1, x), math.copysign(1, z); k = [[0, -.8], [.062, -.8], [.062, -.755], [.05, -.745], [.05, -.72], [.056, -.71], [.056, -.69], [.043, -.68], [.043, .68], [.056, .69], [.056, .71], [.05, .72], [.05, .745], [.062, .755], [.062, .79], [.045, .81], [0, .815]]
            c.dodaj('gold', karby(k, 10, .012, -.66, .66, .65), T(sx * 1.79, -.75, sz * .84))
    # ramki na bokach i z tyłu, tabliczka wytwórni
    b = [(-.02, -.01), (.02, -.01), (.014, .012), (0, .018), (-.014, .012)]
    for s in (1, -1): c.dodaj('paint', listwa(prost(1.38, 1.3, .1), b), O('y', 90 * s), T(1.8 * s, -.75))
    c.dodaj('paint', listwa(prost(3.2, 1.3, .1), b), O('y', 180), T(0, -.75, -.85))
    M = (O('y', 180), T(0, -.7, -.85)); c.dodaj('gold', extr(prost(1.15, .46, .05), .03, {'bevel': .008}), T(0, 0, .01), *M); c.dodaj('gold', listwa(prost(1.09, .4, .035), [(-.01, .02), (.01, .02), (.004, .034), (-.004, .034)]), *M); c.dodaj('black', napis('ZORZA', .13, .014, .001), T(0, .07, .024), *M); c.dodaj('black', napis('TASOWNICA NR 3', .06, .012), T(0, -.1, .024), *M)
    for x in (-.52, .52): dodaj(c, sruba(.025, 40 * x, 'gold'), T(x, 0, .024), *M)
    for i in range(7): c.dodaj('black', extr(prost(.42, .035, .017), .02, {'bevel': .003}), T(-1.05 + .0, -.3 + i * .08, -.001), *M); c.dodaj('black', extr(prost(.42, .035, .017), .02, {'bevel': .003}), T(1.05, -.3 + i * .08, -.001), *M)
    # łożysko korby
    c.dodaj('gold', lathe([[.055, 0], [.25, 0], [.25, .014], [.235, .024], [.19, .024], [.18, .012], [.055, .012], [.055, 0]]), YX, T(1.798, -.6))
    for a in (45, 135, 225, 315): dodaj(c, sruba(.02, a, 'gold'), T(.215 * math.cos(math.radians(a)), .215 * math.sin(math.radians(a)), .022), O('y', 90), T(1.798, -.6))


def _tacki(P):
    c = P['tacki']; c.b = []
    for s in (-1, 1):
        M = (O('z', 17.19 * s), T(1.1 * s, .2)); L = lambda g: g if s > 0 else g.m(S(-1, 1, 1))  # przepis tacki dla prawej strony, lewa w lustrze
        c.dodaj('chrome', L(box(1.08, .035, 1.41, .01).przesun(.06)), *M)
        b = [(-.6, -.03), (.585, -.03), (.6, -.015)] + [(.6 - .09 + .09 * math.cos(a), .38 + .09 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 7)] + [(.3 - .2 * math.cos(a), .47 - .2 * math.sin(a)) for a in np.linspace(math.pi, 0, 15)][::1] + [(-.38, .47)] + [(-.38 - .22 * math.sin(a), .25 + .22 * math.cos(a)) for a in np.linspace(.2, math.pi / 2, 7)]
        for z in (-.72, .72):
            c.dodaj('chrome', L(extr(b, .032, {'bevel': .008}).przesun(0, 0, z)), *M); q = [p for p in b if p[1] > -.02]; c.dodaj('chrome', L(przeciagnij([(x, y, z) for x, y in q[::1]], kolo(.021, 10))), *M)
            for x in (-.35, .4): dodaj(c, [(m, L(g)) for m, g in sruba(.028, 30 * x)], T(0, .03, .016 * (1 if z > 0 else 1)), O('y', 0 if z > 0 else 180), T(x if s > 0 else -x, 0, z), *M)
        c.dodaj('chrome', L(przeciagnij([(.592, .02, -.72), (.592, .02, 0), (.592, .02, .72)], kolo(.036, 14))), *M)
        for z in (-.34, .34): c.dodaj('velvet', L(box(.9, .008, .2, .003).przesun(.04, .021, z)), *M)
        # rolki podające: wałek i trzy tuleje z rowkami, za nimi nóż szczeliny
        x = .5 * s; c.dodaj('steel', cyl(.03, 1.44), YZ, T(x, .12))
        for z in (-.46, 0, .46): c.dodaj('rubber', karby([[0, -.17], [.09, -.17], [.1, -.16], [.1, .16], [.09, .17], [0, .17]], 26, .01, -.155, .155), YZ, T(x, .12, z)); c.dodaj('steel', ring(.045, .028, .07), YZ, T(x, .12, z + .23) if z < .4 else T(x, .12, .655))
        for z in (-.685, .685): c.dodaj('chrome', extr([(-.07, -.12), (.07, -.12), (.07, .0)] + [(.07 * math.cos(a), .07 * math.sin(a)) for a in np.linspace(.2, math.pi - .2, 9)] + [(-.07, 0)], .04, {'bevel': .008}), T(x, .12, z)); c.dodaj('gold', lathe([[0, 0], [.04, 0], [.036, .014], [.02, .022], [0, .022]]), YZ, T(x, .12, .704) if z > 0 else O('x', 180) @ T(-0, 0, 0), *([] if z > 0 else [T(x, .12, -.704)]))
        c.dodaj('steel', box(.012, .17, 1.3, .003), O('z', 14 * s), T(.375 * s, .17))
    # kieszeń na potasowane karty: rama, aksamit z obniżonym dnem
    XZ = O('x', 90); c.dodaj('chrome', extr(prost(.74, 1.46, .05), .05, {'bevel': .012, 'holes': [{'p': prost(.6, 1.32, .04)}]}), XZ, T(0, .135)); c.dodaj('velvet', box(.64, .03, 1.36, .008), T(0, .125))
    c.dodaj('gold', listwa(prost(.6, 1.32, .04), [(-.004, -.004), (.012, -.004), (.012, .008), (.0, .012), (-.004, .006)]), XZ, T(0, .162))


def _karta(rng, s, i, h, dx):
    g = extr(prost(.92, 1.3, .07, 3), .0084, {'bevel': .0012}).obroc('x', -math.pi / 2); return g.obroc('y', rng.normal(0, .006)).przesun(dx + rng.normal(0, .004), h, rng.normal(0, .006))


def _talia(P):
    c = P['talia']; c.b = []; rng = np.random.default_rng(5)
    for s, n in ((-1, 41), (1, 33)):
        M = (O('z', 17.19 * s), T(1.1 * s, .2)); h0, d = .0295, .0096
        c.dodaj('white', polacz([_karta(rng, s, i, h0 + d * i, .055 * s) for i in range(n)]), *M); h = h0 + d * (n - 1) + .0042; dx = .055 * s; XZ = O('x', -90); c.b[-1][1].kat = 35
        c.dodaj('white', extr(prost(.92, 1.3, .07, 6), .0084, {'bevel': .0014}).m(XZ), T(dx, h + .0052, .004), *M); h += .0096
        if s > 0: c.dodaj('decaldama', plane(.8, 1.16), XZ, T(dx, h + .0012, .004), *M); continue
        # rewers: czerwone pole z białą kratką i medalionem
        f = []; v = []; nx, ny = 11, 16
        c.dodaj('red', extr(prost(.8, 1.18, .04, 4), .002, {'bevel': .0003}).m(XZ), T(dx, h + .0006, .004), *M)
        for i in range(nx):
            for j in range(ny):
                for p in (0, .5):
                    x, y = (i + p - nx / 2 + .25) * .068, (j + p - ny / 2 + .25) * .068
                    if abs(x) > .35 or abs(y) > .54 or math.hypot(x / .17, y / .23) < 1: continue
                    k = len(v); v += [(x - .017, y, 0), (x, y - .026, 0), (x + .017, y, 0), (x, y + .026, 0)]; f.append((k, k + 1, k + 2, k + 3))
        c.dodaj('white', Siatka(v, f), XZ, T(dx, h + .0026, .004), *M); w = [(-.006, 0), (.006, 0), (.006, .0012), (-.006, .0012)]
        for q in (prost(.75, 1.13, .03, 4), [(x * .16, y * .22) for x, y in okrag(0, 0, 1, 40)], [(x * .12, y * .18) for x, y in okrag(0, 0, 1, 40)]): c.dodaj('white', listwa(q, w), XZ, T(dx, h + .0016, .004), *M)
        c.dodaj('white', extr([(.0, .12), (-.075, 0), (0, -.12), (.075, 0)], .002, {'bevel': .0003}).m(XZ), T(dx, h + .002, .004), *M)


def _korba(P):
    c = P['korba']; c.b = []
    c.dodaj('gold', lathe([[0, -.06], [.17, -.06], [.17, -.02], [.155, 0], [.12, .02], [.12, .055], [.105, .07], [0, .07]]), YX); c.dodaj('chrome', cyl(.05, .3), YX, T(.14))
    p = [(.62 + .075 * math.cos(a), .075 * math.sin(a)) for a in np.linspace(-1.45, 1.45, 14)] + [(.1 * math.cos(a), .1 * math.sin(a)) for a in np.linspace(1.75, PI2 - 1.75, 20)]; p[14:14] = [(.45, .045), (.3, .043), (.16, .055)]; p += [(.16, -.055), (.3, -.043), (.45, -.045)]
    c.dodaj('chrome', extr(p, .055, {'bevel': .014}).m(O('z', 90)).m(O('y', 90)), T(.28)); c.dodaj('chrome', lathe([[0, 0], [.075, 0], [.075, .015], [.06, .03], [0, .034]]), YX, T(.305)); dodaj(c, sruba(.034, 20), O('y', 90), T(.336))
    c.dodaj('chrome', cyl(.028, .3), YX, T(.38, .62)); c.dodaj('chrome', lathe([[.028, 0], [.07, 0], [.07, .014], [.055, .024], [.028, .024]]), YX, T(.305, .62))
    c.dodaj('black', lathe([[.03, 0], [.062, 0], [.07, .01], [.085, .06], [.115, .15], [.13, .24], [.132, .3], [.12, .37], [.09, .415], [.05, .43], [0, .43]], 48), YX, T(.355, .62)); c.dodaj('chrome', lathe([[.05, 0], [.078, 0], [.082, .012], [.078, .024], [.05, .024]]), YX, T(.35, .62)); c.dodaj('chrome', lathe([[0, 0], [.04, 0], [.036, .008], [.02, .012], [0, .012]]), YX, T(.784, .62))


def _front(P):
    c = P['front']; c.usun('gold'); c.usun('black')
    c.dodaj('black', extr(prost(2.5, .8, .06), .05, {'bevel': .01}), T(0, 0, .047)); c.dodaj('gold', listwa(prost(2.5, .8, .06), [(-.035, .04), (.035, .04), (.035, .066), (.022, .084), (.008, .09), (-.004, .084), (-.012, .076), (-.026, .082), (-.035, .078)]))
    c.dodaj('gold', listwa(prost(2.38, .68, .03), [(-.005, .071), (.005, .071), (.003, .077), (-.003, .077)])); c.dodaj('paint', listwa(prost(2.8, 1.12, .12), [(-.022, .045), (.022, .045), (.014, .062), (0, .068), (-.014, .062)]))
    for sx in (-1, 1):
        for sy in (-1, 1):  # narożne wachlarze
            g = [extr([(.0, .0)] + [(l * math.cos(a), l * math.sin(a)) for a in np.linspace(a0, a1, 4)], .016, {'bevel': .004}) for a0, a1, l in ((.06, .45, .17), (.55, 1.02, .2), (1.12, 1.51, .17))]; c.dodaj('gold', polacz(g).m(S(sx, sy, 1)), T(-1.17 * sx, -.32 * sy, .076))
    for x in (-1.2, 1.2): c.dodaj('blacha', box(.2, .9, .03, .008), T(x, 0, -.06))


def _rolka(c, r, z, n):
    c.usun('rubber'); c.dodaj('rubber', karby([[.07, -.06], [r - .012, -.06], [r, -.05], [r, .05], [r - .012, .06], [.07, .06]], n, .013), YZ, T(0, 0, z)); c.dodaj('alu', lathe([[.026, -.052], [.072, -.052], [.072, .052], [.06, .052], [.052, .035], [.04, .035], [.036, .06], [.026, .06]]), YZ, T(0, 0, z))


def popraw(P):
    with lekko(P, 0.8):
        wkrety(P); _skrzynia(P); _tacki(P); _talia(P); _korba(P); _front(P); _rolka(P['prawy'], .143, .2, 22); _rolka(P['lewy'], .163, .3, 26)
        c = P['tyl']  # prowadnice kart i żebra płyty
        for y in (-.69, .69): c.dodaj('blacha', box(3.1, .035, .1, .008), T(0, y, -.01))
