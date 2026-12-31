"""Aparat: okleina z ziarnem, stopniowana głowica, prawdziwy obiektyw z pierścieniami i przysłoną, pokrętła z radełkiem"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d4_wspolne import *
XZ = O('x', 90); GORA = O('x', -90)  # płaski obrys: spodem do dołu / wierzchem do góry


def _korpus(P):
    c = P['korpus']; c.usun('chrome'); c.usun('steel'); c.usun('window')
    # okleina na froncie i bokach (kolor obudowy)
    f = lambda x, y: skora(x, y, .062, .009); c.dodaj('paint', faktura(3.26, 1.5, 150, 70, f, -.004, lambda x, y: np.hypot(x, y - .01) > .815), T(0, -.21, .478))
    for s in (-1, 1): c.dodaj('paint', faktura(.8, 1.5, 36, 68, lambda x, y: skora(x, y, .062, .009, 5 * s), -.004), O('y', 90 * s), T(1.703 * s, -.21))
    ob = prost(3.5, 1.05, .1, 5); S_ = [(-.03, -.012), (.0, -.012), (.0, .012), (-.03, .012)]
    c.dodaj('chrome', extr(ob, .19, {'bevel': .025}), XZ, T(0, -1.115)); c.dodaj('chrome', extr(prost(3.46, 1.01, .09, 5), .03, {'bevel': .006}), XZ, T(0, -1.005))
    c.dodaj('chrome', extr(ob, .27, {'bevel': .04}), XZ, T(0, .735)); c.dodaj('chrome', extr(prost(3.46, 1.01, .09, 5), .04, {'bevel': .006}), XZ, T(0, .59))
    # garb pryzmatu, zwężony ku górze
    g = extr([(-.66, 0), (.66, 0), (.6, .1), (.44, .44), (.38, .5), (-.38, .5), (-.44, .44), (-.6, .1)], .95, {'bevel': .035}); g.v[:, 2] *= 1 - .2 * np.clip(g.v[:, 1], 0, 1) / .5; c.dodaj('chrome', g, T(0, .84))
    for x, y, w, h, z, k in ((0, 1.03, .5, .26, .447, -9), (-1.25, .74, .44, .22, .525, 0)): _okno(c, w, h, T(x, y, z) @ O('x', k))
    _okno(c, .4, .2, T(0, 1.05, -.44) @ O('x', 9) @ O('y', 180)); c.dodaj('rubber', listwa(prost(.44, .24, .06), [(-.01, 0), (.05, 0), (.05, .05), (.035, .06), (.005, .06), (-.01, .045)]), O('y', 180), O('x', 9), T(0, 1.05, -.45))
    # okienko światłomierza z żebrowanym rozpraszaczem
    c.dodaj('chrome', listwa(prost(.46, .22, .04), [(-.02, -.02), (.02, -.02), (.02, .012), (.008, .02), (-.02, .008)]), T(1.2, .74, .525)); c.dodaj('pom', faktura(.44, .2, 72, 2, lambda x, y: .007 * np.abs(np.sin(x * 12 / .44 * math.pi)), -.01), T(1.2, .74, .52))
    # stopka lampy: szyny, styk, sprężyna
    c.dodaj('steel', box(.62, .05, .5, .012), T(0, 1.355, -.05))
    for s in (-1, 1): c.dodaj('steel', extr([(-.03, 0), (.012, 0), (.012, .035), (.055, .035), (.055, .055), (-.03, .055)] if s < 0 else [(-.012, 0), (.03, 0), (.03, .055), (-.055, .055), (-.055, .035), (-.012, .035)], .5, {'bevel': .005}), T(.28 * s, 1.375, -.05))
    c.dodaj('czern', cyl(.05, .012), T(0, 1.383, -.05)); c.dodaj('gold', cyl(.026, .02), T(0, 1.386, -.05))
    for x in (-.14, .14): dodaj(c, sruba(.026, 30), GORA, T(x, 1.378, .1))
    # uszy paska
    for s in (-1, 1): c.dodaj('steel', lathe([[0, 0], [.08, 0], [.08, .012], [.05, .025], [.035, .05], [.045, .075], [.035, .1], [0, .105]]), O('z', -90 * s), T(1.7 * s, .5)); c.dodaj('steel', tor(.095, .017), O('x', 90), O('z', -38 * s), T(1.845 * s, .425))
    # spód: gniazdo statywu, klapka baterii, przycisk zwalniania filmu
    M = (XZ, T(0, -1.21))
    for x in (-1.2, 1.2): pass
    c.dodaj('steel', lathe([[.075, 0], [.15, 0], [.15, .012], [.135, .022], [.09, .022], [.075, .01], [.075, 0]]).m(YZ), *M); c.dodaj('czern', lathe([[0, 0], [.076, 0], [.076, .008], [0, .008]]).m(YZ), *M)
    dodaj(c, sruba(.17, 0, 'steel', .035), T(-1.2, 0, 0), *M); c.dodaj('steel', karby([[0, 0], [.09, 0], [.09, .03], [.08, .036], [0, .036]], 24, .006, prog=.95).m(YZ), T(1.2), *M); c.dodaj('chrome', napis('ZORZA 35   Nr 20417', .07, .006), T(.62, -.32, -.001), *M)
    # samowyzwalacz, zwalniacz obiektywu, gniazdo synchronizacji
    c.dodaj('chrome', lathe([[0, 0], [.13, 0], [.13, .02], [.115, .03], [.09, .03], [.085, .05], [.05, .055], [0, .055]]).m(YZ), T(1.2, .28, .485)); c.dodaj('chrome', extr([(-.05, .0), (.05, 0), (.045, -.2), (.06, -.36), (.04, -.42), (-.04, -.42), (-.06, -.36), (-.045, -.2)], .035, {'bevel': .01}), O('z', -6), T(1.2, .28, .545)); dodaj(c, sruba(.034, 65), T(1.2, .28, .562))
    c.dodaj('chrome', lathe([[0, 0], [.1, 0], [.1, .015], [.08, .022], [.075, .012], [.07, .012], [.065, .05], [.055, .058], [0, .055]]).m(YZ), T(-1.02, -.68, .485)); c.dodaj('chrome', lathe([[.03, 0], [.07, 0], [.07, .03], [.055, .035], [.055, .012], [.03, .012], [.03, 0]]).m(YZ), T(-1.36, .36, .485)); c.dodaj('gold', cyl(.018, .05), YZ, T(-1.36, .36, .495)); c.dodaj('czern', cyl(.056, .02), YZ, T(-1.36, .36, .49))


def _okno(c, w, h, M):
    """Okienko: rama, ciemne wnętrze, szybka"""
    c.dodaj('black', listwa(prost(w, h, .035), [(-.004, -.03), (.03, -.03), (.03, .014), (.018, .024), (.006, .024), (-.004, .008)]), M); c.dodaj('window', extr(prost(w, h, .035), .02, {'bevel': .003}), T(0, 0, -.005), M); c.dodaj('glass', extr(prost(w - .02, h - .02, .03), .006, {'bevel': .002}), T(0, 0, .012), M)


def _pokretla(P):
    c = P['czasy']; c.usun('steel'); c.usun('iron')
    c.dodaj('steel', karby([[0, -.1], [.2, -.1], [.2, -.075], [.27, -.07], [.27, .07], [.255, .086], [.236, .1], [0, .1]], 44, .012, -.066, .066, .97)); c.dodaj('chrome', lathe([[.2, -.112], [.3, -.112], [.3, -.1], [.28, -.088], [.2, -.088]])); c.dodaj('red', cyl(.012, .012), T(0, -.095, .286))
    c = P['spust']; c.b = []; c.dodaj('steel', karby([[.085, -.05], [.14, -.05], [.14, .03], [.128, .045], [.1, .05], [.085, .04], [.085, -.05]], 30, .007, -.03, .025, .97)); c.dodaj('red', lathe([[0, -.03], [.08, -.03], [.08, .115], [.072, .13], [.055, .136], [.025, .12], [0, .117]])); c.dodaj('czern', cyl(.016, .008), T(0, .118))
    c = P['naciag']; c.b = []; c.dodaj('chrome', karby([[0, -.06], [.15, -.06], [.15, .03], [.14, .042], [.11, .048], [.1, .06], [0, .06]], 36, .006, -.045, .02, .97)); c.dodaj('chrome', flat([(.06, -.04), (.2, -.17), (.36, -.235), (.42, -.24)], .13, .085, .045), XZ, T(0, .03)); c.dodaj('black', extr(prost(.13, .1, .045), .07, {'bevel': .016}), O('z', -8), T(.4, -.245), XZ, T(0, .03)); dodaj(c, sruba(.05, 40), GORA, T(0, .058))
    c = P['zwrotnik']; c.b = []; c.dodaj('chrome', karby([[0, -.07], [.24, -.07], [.24, .055], [.225, .07], [.19, .07], [.185, .05], [0, .05]], 48, .01, -.05, .04, .97)); c.dodaj('steel', extr(prost(.36, .085, .042), .03, {'bevel': .008}), GORA, T(.01, .072)); c.dodaj('steel', cyl(.05, .05), T(0, .08)); dodaj(c, sruba(.034, 15), GORA, T(0, .104)); c.dodaj('black', karby([[0, 0], [.045, 0], [.05, .02], [.05, .11], [.04, .13], [0, .134]], 16, .004, .02, .11, .95), T(.145, .085))


def _obiektyw(P):
    c = P['obiektyw']; c.b = []; D = lambda m, g, *M: c.dodaj(m, g, *M, YZ)
    D('chrome', lathe([[.5, -.02], [.82, -.02], [.82, .05], [.8, .075], [.77, .08], [.76, .13], [.5, .13], [.5, -.02]], 96, .008))
    for a in (45, 135, 225, 315): c.dodaj('steel', polacz([g for _, g in sruba(.03, a)[:1]]), T(.785 * math.cos(math.radians(a)), .785 * math.sin(math.radians(a)), .073))
    D('red', sph(.026), T(0, .078, -.79))
    # pierścień przysłony z cyframi
    D('black', karby([[.5, .13], [.72, .13], [.72, .175], [.7, .185], [.7, .27], [.5, .27], [.5, .13]], 60, .014, .13, .178, .985, .006)); D('white', polacz([napis_walec(t, .7, .055, .004, 180 + a, .2) for t, a in (('1.8', -48), ('2.8', -32), ('4', -17), ('5.6', 0), ('8', 17), ('11', 32), ('16', 48))]))
    # pierścień ostrości: guma w trzech rzędach
    D('black', lathe([[.5, .27], [.715, .27], [.715, .5], [.5, .5], [.5, .27]], 96))
    for y in (.29, .36, .43): D('rubber', karby([[.7, y], [.74, y], [.74, y + .058], [.7, y + .058], [.7, y]], 40, .03, prog=.98, faza=.004))
    # srebrny tubus ze skalą odległości i czerwoną kreską
    D('chrome', lathe([[.46, .5], [.68, .5], [.68, .6], [.665, .612], [.46, .612], [.46, .5]], 96, .008)); D('czern', polacz([napis_walec(t, .68, .045, .003, 180 + a, .53) for t, a in (('0.5', -56), ('0.7', -38), ('1', -22), ('1.5', -6), ('3', 10), ('7', 24), ('m', 38))])); D('red', polacz([box(.012, .04, .008, .001).przesun(0, .52, .682).obroc('y', math.pi + a) for a in (0, .25, -.25)]))
    # przednia tuleja z gwintem filtra
    zw = [q for i in range(7) for q in ([.565, .8 - .014 * i], [.553, .793 - .014 * i])]; D('black', lathe([[.42, .6], [.62, .6], [.62, .775], [.6, .8], [.575, .8]] + zw + [[.553, .69], [.44, .655], [.42, .64], [.42, .6]], 96, .004))
    c.dodaj('white', napis_luk('ZORZA 1:1.8 f=50', .5, .052, .004, 0, 1.12), T(0, 0, .676)); c.dodaj('white', napis_luk('Nr 88214', .5, .042, .004, 180, 1.2), T(0, 0, .676))
    for t in c.b[-2:]: r = np.hypot(t[1].v[:, 0], t[1].v[:, 1]); t[1].v[:, 2] += (r - .5) * .31
    # soczewki, przegrody i przysłona
    D('glass', soczewka(.425, .055, -.02, .05), T(0, .635)); D('chrome', lathe([[.415, .6], [.44, .6], [.44, .655], [.432, .662], [.415, .65]], 64, .002))
    D('czern', lathe([[.42, .6], [.42, .56], [.4, .55], [.4, .52], [.36, .51], [.36, .47], [.32, .46], [.32, .42], [.5, .42], [.5, .6], [.42, .6]], 64, .003)); D('glass', soczewka(.35, .04, .03, .03), T(0, .5)); D('iron', lathe([[.33, .48], [.36, .48], [.36, .5], [.33, .5], [.33, .48]], 48))
    b = [(.31 * math.cos(a), .31 * math.sin(a)) for a in np.linspace(0, 1.15, 9)] + [(.15 * math.cos(a) + .015, .15 * math.sin(a)) for a in np.linspace(1.3, -.1, 6)]
    for i in range(8): c.dodaj('iron', extr(b, .004, {'bevel': .001}), O('x', 1.6), O('z', i * 45), T(0, 0, .43))
    D('glass', soczewka(.25, .05, .01, .03), T(0, .37)); D('czern', lathe([[0, .3], [.5, .3], [.5, .44], [.32, .44], [.3, .4], [.26, .34], [0, .33]], 48)); D('window', lathe([[0, .33], [.16, .33], [.15, .337], [0, .342]]))


def _tyl(P):
    c = P['tyl']; c.b = []; M = (O('y', 180),); N = lambda m, g, *q: c.dodaj(m, g, *q, *M)
    N('chrome', extr(prost(3.32, 1.64, .07), .07, {'bevel': .012}), T(0, 0, -.01)); N('leather', extr(prost(3.16, 1.42, .05), .04, {'bevel': .012}), T(0, 0, .034))
    N('leather', listwa(prost(3.02, 1.28, .04), [(-.008, .045), (.008, .045), (.004, .056), (-.004, .056)]))
    for y in (-.8, .8): N('chrome', extr(prost(3.36, .08, .03), .12, {'bevel': .015}), T(0, y))
    for y in (-.62, -.31, 0, .31, .62): N('chrome', lathe([[0, -.15], [.036, -.15], [.036, .15], [0, .15]]), T(1.645, y, .035))
    # tarcza przypomnienia czułości filmu
    N('chrome', karby([[.33, 0], [.43, 0], [.43, .02], [.415, .032], [.35, .032], [.34, .02], [.33, .02], [.33, 0]], 72, .008, prog=.99).m(YZ), T(0, 0, .05)); N('steel', lathe([[0, 0], [.335, 0], [.335, .012], [0, .014]]).m(YZ), T(0, 0, .05)); N('czern', napis_kolo([(t, i * 45) for i, t in enumerate(('25', '50', '80', '100', '200', '400', '800', 'ISO'))], .255, .062, .006), T(0, 0, .061)); N('red', extr([(0, .17), (-.03, .11), (.03, .11)], .008, {'bevel': .001}), T(0, 0, .066)); N('steel', lathe([[0, 0], [.09, 0], [.085, .014], [.03, .02], [0, .018]]).m(YZ), T(0, 0, .06))
    for i in range(6): N('chrome', box(.012, .3, .014, .004), T(-1.44 + i * .028, 0, .055))
    # wnętrze klapki: płytka dociskowa ze sprężynami i uszczelki
    c.dodaj('nickel', extr(prost(1.05, .74, .05), .02, {'bevel': .005, 'holes': [{'c': [x, y, .03]} for x in (-.4, .4) for y in (-.26, .26)]}), T(-.3, .1, .068)); c.dodaj('blued', flat([(-.75, .3), (-.3, .32), (.15, .3)], .06, .06, .012), T(0, -.2, .052)); c.dodaj('plotno', listwa(prost(3.2, 1.5, .05), [(-.02, .02), (.02, .02), (.02, .036), (-.02, .036)]))
    c.dodaj('steel', cyl(.04, .9), T(.75, .1, .06))
    for y in (-.36, .56): c.dodaj('brass', box(.1, .03, .08, .008), T(.75, y, .05))


def popraw(P):
    with lekko(P, 0.85):
        wkrety(P); _korpus(P); _pokretla(P); _obiektyw(P); _tyl(P)
        c = P['rolka']; c.usun('steel', 'cyl'); c.dodaj('steel', lathe([[0, -.2], [.05, -.2], [.05, -.175], [.1, -.17], [.1, -.09], [.085, -.08], [.06, -.06], [.06, .06], [.085, .08], [.1, .09], [.1, .17], [.05, .175], [.05, .2], [0, .2]]), YX)
