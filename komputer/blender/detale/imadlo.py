"""Imadło: odlewy z promieniami, obrotnica z podziałką, kowadełko, karbowane wkładki szczęk, śruba z przetyczką"""
from detale._d5 import *


def wkladka(c, x, s):
    """Hartowana wkładka szczęki; s: strona robocza (+1 w prawo)"""
    c.dodaj('steel', plyta(prost(1.8, .4, .012), .13, .012), RY(s * H), T(x - s * .005, .66, 0)); M = (RY(s * H), T(x + s * .0605, .66, 0)); c.dodaj('steel', karby(1.752, .352, 72, 14, .013), *M)
    for z in (-.55, .55): c.dodaj('steel', lathe([[0, 0], [.074, 0], [.074, .014], [.068, .017], [.058, .010], [0, .010]], faza=.003), OZ, T(z, 0, .001), *M); c.dodaj('steel', tnij(cyl(.057, .012).przesun(0, .010, 0), box(.13, .02, .016, .001).przesun(0, .017, 0)), OZ, RZ(.5 + z), T(z, 0, .001), *M)


def popraw(P):
    # Podstawa: kołnierz z uszami, stożek obrotnicy, pierścień z podziałką, dwie śruby blokujące
    c = P['podstawa']; c.usun(); S = T(-.2, 0, 0); uch = [(1.2 * math.cos(q), 1.2 * math.sin(q)) for q in (math.pi / 4 + i * H for i in range(4))]
    l = [lathe([[0, -1.61], [1.235, -1.61], [1.25, -1.59], [1.25, -1.53], [1.20, -1.50], [0, -1.50]], faza=.02), lathe([[0, -1.55], [1.05, -1.55], [1.0, -1.465], [0, -1.465]]), lathe([[0, -1.48], [.90, -1.48], [.90, -1.40], [.85, -1.33], [.80, -1.22], [.79, -1.13], [0, -1.13]])]
    for x, z in uch: l.append(cyl(.27, .185).przesun(x, -1.518, z)); l.append(box(.9, .10, .34, .03).przesun(.75, -1.49, 0).obroc('y', -math.atan2(z, x)))
    for q in (0, H, math.pi, 3 * H): l.append(box(.30, .06, .06, .02).przesun(1.02, -1.49, 0).obroc('y', q))
    for s in (-1, 1): l.append(cyl(.12, .16).m(OZ).przesun(0, -1.26, s * .86))
    c.dodaj('paint', odlew(l, .028, 5, 15000, .003), S); c.dodaj('steel', lathe([[.88, -1.47], [1.0, -1.47], [1.0, -1.442], [.90, -1.405], [.88, -1.405], [.88, -1.47]], 96), S)
    zn = [box(.075 if i % 6 == 0 else .05, .004, .007, .001).przesun(.952, -1.4215, 0).m(T()) for i in range(1)]; n = np.array([.0347, .1, 0]) / math.hypot(.0347, .1); kr = lambda d: box(d, .005, .0075, .001).m(RZ(-.334)).przesun(.955, -1.4245, 0)
    c.dodaj('czern', polacz([kr(.085 if i % 6 == 0 else .055).obroc('y', i / 72 * PI2) for i in range(72)]), S)
    for x, z in uch: c.dodaj('steel', sruba6(.125, .085, True, .04), RY(x + z * .7), T(x, -1.428, z), S)
    for s in (-1, 1):
        M = (OZ if s > 0 else OZT, T(-.2, -1.26, s * .93)); c.dodaj('steel', lathe([[0, 0], [.085, 0], [.085, .02], [.055, .03], [.055, .06], [.075, .07], [.08, .10], [.08, .15], [.06, .175], [0, .18]]), *M)
        c.dodaj('steel', polacz([cyl(.022, .46).m(OX), *[toczona([[0, -.04], [.028, -.03], [.04, 0], [.028, .03], [0, .04]], 14, .006).m(OX).przesun(e * .23, 0, 0) for e in (-1, 1)]]), RZ(.35 * s), T(-.2, -1.26, s * 1.055))

    # Korpus: jeden odlew, frezowane koryto, kowadełko
    c = P['korpus']; c.usun(); blok = zaokr([(-1.38, -.45), (-1.39, -.10), (-1.50, .18), (-1.54, .30), (-1.54, .44), (-.975, .44), (-.975, .80), (-.50, .80), (-.50, -.45)], [0, .3, .3, .05, .04, .10, .06, .03, 0])
    l = [box(2.26, .86, 1.07, .05).przesun(-.25, -.71, 0), lathe([[0, -1.125], [.78, -1.125], [.79, -1.11], [.79, -1.04], [.72, -.98], [.60, -.86], [0, -.86]]).przesun(-.2, 0, 0), plyta(blok, 1.0, .03), plyta(zaokr([(-.94, .40), (-.80, .28), (-.50, .28), (-.50, .82), (-.93, .82)], [.04, .06, .02, .03, .07]), 1.68, .04), plyta(zaokr([(-.90, .35), (-.50, .35), (-.50, -.05)], .02), 1.30, .02), box(.62, .16, .92, .03).przesun(-1.24, .36, 0)]
    for s in (-1, 1): l += [box(.10, .72, .10, .02).przesun(x, -.70, s * .55) for x in (-1.30, .80)] + [box(2.2, .09, .12, .03).przesun(-.25, -.335, s * .54)]
    g = odlew(l, .028, 5, 17000, .003); g = tnij(g, box(2.07, .79, .868, .003).przesun(-.25, -.657, 0)); c.dodaj('paint', g)
    for s in (-1, 1): M = (RY(0 if s > 0 else math.pi), T(-.25, -.70, s * .528)); c.dodaj('paint', tekst('No 5 · 1911' if s > 0 else 'LANE ŻELIWO', .17 if s > 0 else .16, .022), *M)
    c.dodaj('steel', plyta(prost(.56, .90, .03), .10, .014), OZT, T(-1.265, .495, 0)); c.dodaj('steel', polacz([wkret(.045, .014).przesun(-1.265 + x, .543, z) for x in (-.2, .2) for z in (-.36, .36)])); wkladka(c, -.415, 1)
    c.dodaj('steel', szesciokat(.06, .05), OXL, T(-1.385, -.62, 0)); c.dodaj('steel', polacz([wkret(.05, .025).m(OZ).przesun(.1, -.47, .528), wkret(.05, .025).m(OZ).przesun(.5, -.47, .528)]))

    # Szczęka ruchoma: rama z żebrem, piasta śruby
    c = P['szczeka']; c.usun(); pr = zaokr([(.15, -.12), (.33, -.16), (.33, -.75), (1.14, -.75), (1.32, -.60), (1.34, -.25), (1.14, .32), (.88, .68), (.62, .82), (.15, .82)], [.02, .04, .03, .16, .14, .2, .5, .25, .12, .02], 8)
    l = [plyta(pr, .52, .02), ramka(pr, .12, .92, .03), plyta(zaokr([(.15, .30), (.40, .30), (.58, .42), (.63, .80), (.60, .82), (.15, .82)], [.02, .06, .08, .02, .03, .02]), 1.68, .04), plyta(zaokr([(.15, .35), (.50, .35), (.15, .0)], .02), 1.25, .02), lathe([[0, .70], [.27, .70], [.29, .72], [.29, 1.33], [.26, 1.37], [0, 1.37]]).m(OX).przesun(0, -.45, 0), plyta(zaokr([(.4, -.52), (1.2, -.52), (1.2, -.38), (.4, -.38)], .02), .84, .02)]
    c.dodaj('paint', odlew(l, .028, 5, 15000, .003)); c.dodaj('paint', tekst('150', .19, .024), T(.72, .02, .255)); c.dodaj('paint', tekst('150', .19, .024), RY(math.pi), T(.72, .02, -.255)); wkladka(c, .085, -1)
    c.dodaj('brass', lathe([[0, 0], [.028, 0], [.028, .03], [.04, .035], [.04, .06], [.02, .08], [0, .08]]), T(1.17, -.165, 0)); c.dodaj('steel', polacz([wkret(.055, .02).m(OXL).przesun(.322, y, z) for y in (-.3, -.62) for z in (-.32, .32)]))

    # Dźwignia: łeb śruby z przetykanym drążkiem
    c = P['dzwignia']; c.usun(); c.dodaj('steel', lathe([[0, -.175], [.19, -.175], [.205, -.16], [.205, -.115], [.185, -.10], [.145, -.085], [.125, -.05], [.125, -.02], [.15, .02], [.21, .06], [.238, .11], [.242, .16], [.242, .32], [.232, .365], [.20, .41], [.12, .44], [.10, .465], [0, .475]], faza=.014), OX)
    c.dodaj('steel', polacz([lathe([[.058, -.05], [.105, -.05], [.10, .0], [.085, .012], [.058, .012], [.058, -.05]]).przesun(0, .235, 0).m(m) for m in (RX(0), RX(math.pi))]), RX(.7), T(.24, 0, 0)); c.dodaj('chrome', lathe([[0, -1.0], [.055, -1.0], [.055, 1.0], [0, 1.0]]), RX(.7), T(.24, 0, 0))
    k = [[.055, -.14], [.075, -.13], [.078, -.105]] + [[.118 * math.sin(q), -.118 * math.cos(q)] for q in np.linspace(.75, math.pi, 14)]; kula = lathe([[max(0, a), b] for a, b in k], faza=.004)
    for q in (0, math.pi): c.dodaj('chrome', kula, T(0, 1.05, 0), RX(.7 + q), T(.24, 0, 0))
    c.dodaj('steel', thread(.095, .12, .05, .05), T(-.03, 0, 0))

    # Osłona śruby z tabliczką
    c = P['oslona']; c.usun('paint'); c.usun('brass'); c.dodaj('paint', plyta(prost(1.0, 1.12, .07), .095, .018), OZT, T(0, -.0025, 0)); c.dodaj('paint', ramka(prost(.94, 1.06, .05), .035, .02, .008), OZT, T(0, .046, 0)); c.dodaj('paint', polacz([cyl(.085, .02).przesun(x, .042, z) for x in (-.38, .38) for z in (-.44, .44)]))
    c.dodaj('brass', plyta(prost(.62, .42, .05), .036, .008), OZT, T(0, .062, 0)); c.dodaj('brass', ramka(prost(.60, .40, .04), .018, .014, .005), OZT, T(0, .082, 0)); c.dodaj('brass', polacz([nit(.016, .012, 12).przesun(x, .079, z) for x in (-.268, .268) for z in (-.168, .168)]))
    c.dodaj('paint', polacz([plyta(prost(.09, .30, .04, x, 0), .016, .007).m(OZT).przesun(0, .045, 0) for x in (-.40, .40)]))

    # Mechanizm: kołnierze śruby, nakrętka ze ścięciami i smarowniczką, łożysko z koszykiem
    c = P['sruba']; c.dodaj('steel', polacz([lathe([[0, y - .02], [.13, y - .02], [.14, y - .01], [.14, y + .01], [.13, y + .02], [0, y + .02]]) for y in (-.44, .44)]), OX)
    c = P['nakr']; c.dodaj('brass', plyta(prost(.20, .10, .02), .03, .006), T(0, 0, .152)); c.dodaj('steel', polacz([wkret(.03, .012).m(OZ).przesun(0, y, .178) for y in (-.14, .14)]))
    c = P['loz']; c.dodaj('brass', polacz([ring(.185, .135, .008).przesun(0, y, 0) for y in (-.014, .014)]), OX)
