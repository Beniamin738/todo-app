"""Holoprojektor: podstawa z radiatorem i kratkami, konsola przycisków, dławik i wtyk przewodu, pierścień obiektywu z podziałką, wsporniki emiterów"""
import math
import numpy as np
import bryly as B
from mathutils import Matrix
from detale._d2 import *
from detale.reka import slupki, lzej
from detale.dron import wzdluz, lam, RY

GORA, DOL = R('x', -PI / 2), R('x', PI / 2)


def podstawa(P):
    p = P['podstawa']; p.b = []; D = lambda k, g, *m: p.dodaj(k, g, *m)
    pr = [[0, -1.95], [1.27, -1.95], [1.30, -1.944], [1.49, -1.808], [1.5, -1.792], [1.5, -1.745], [1.472, -1.741], [1.472, -1.679], [1.5, -1.675], [1.5, -1.625], [1.494, -1.612], [1.375, -1.512], [1.36, -1.492], [1.36, -.905], [1.346, -.900], [1.346, -.888], [1.36, -.883], [1.36, -.835], [1.348, -.82], [1.25, -.82], [1.24, -.83], [1.24, -1.32], [0, -1.32]]
    g = B.lathe(pr, 80, .008); KR = [math.radians(20 * k + 10) for k in range(18)]
    kr = B.polacz([B.box(.09, .34, .20, .012).przesun(1.36, -1.17, 0).m(RY(a)) for k, a in enumerate(KR) if k % 2 == 0]); sz = B.polacz([B.box(.20, .5, .009, .001).przesun(1.48, -1.79, 0).m(RY(math.radians(a))) for a in (20, 65, 110, 155, 200, 245, 290, 335)]); p.dodaj('paint', wycinaj(g, kr, sz))
    D('glowM', tocz([(1.468, -1.732), (1.490, -1.728), (1.490, -1.692), (1.468, -1.688), (1.468, -1.732)], 80)); D('rubber', tocz([(1.265, -.822), (1.325, -.822), (1.318, -.812), (1.272, -.812), (1.265, -.822)], 72))
    for k, a in enumerate(KR):
        M = RY(a) @ T(1.36, -1.17, 0)
        if k % 2 == 0:
            D('czern', B.box(.006, .335, .195, .001), T(-.040, 0, 0), M); [D('carbon', B.box(.030, .010, .19, .002), R('z', -.5), T(-.014, -.135 + i * .045, 0), M) for i in range(7)]
        else:
            D('alu', B.extr(prost(.20, .34, .018), .012, {'bevel': .003}), RY(PI / 2), T(.004, 0, 0), M); [wstaw(p, sruba(.011, .007), RY(PI / 2), T(.010, y, z), M) for y in (-.145, .145) for z in (-.078, .078)]; D('czern', B.box(.004, .10, .006, .001), T(.0105, 0, -.02), M); D('czern', B.box(.004, .06, .006, .001), T(.0105, -.02, 0), M)
    # żebra radiatora: potrójny profil z dokręceniem
    gr = [(-.045, -.08), (.034, -.08), (.040, -.074), (.040, -.052), (.034, -.046), (-.012, -.046), (-.012, -.020), (.034, -.020), (.040, -.014), (.040, .014), (.034, .020), (-.012, .020), (-.012, .046), (.034, .046), (.040, .052), (.040, .074), (.034, .08), (-.045, .08)]
    zb = B.extr([(x, -z) for x, z in gr][::-1], .5, {'bevel': .006}).m(GORA)
    for k in range(18):
        M = RY(k * PI / 9) @ T(1.38, -1.16, 0); D('carbon', zb, M); D('alu', B.box(.05, .035, .172, .006), T(.004, .17, 0), M); D('alu', B.box(.05, .035, .172, .006), T(.004, -.17, 0), M); wstaw(p, sruba(.013, .008), RY(PI / 2), T(.0285, .17, 0), M); wstaw(p, sruba(.013, .008), RY(PI / 2), T(.0285, -.17, 0), M)
    # konsola
    M = T(0, -1.66, 1.455); D('carbon', B.extr(prost(.80, .235, .05), .12, {'bevel': .012}), M); [wstaw(p, sruba(.013, .008), T(x, y, .060), M) for x in (-.365, .365) for y in (-.08, .08)]
    for x, k in ((-.24, 'glowC'), (0, 'glowM'), (.24, 'lime')):
        D('alu', tocz([(.078, .055), (.100, .055), (.100, .066), (.095, .072), (.082, .072), (.078, .066), (.078, .055)], 28).m(NAZ), T(x, 0, 0), M); D(k, tocz([(0, .058), (.075, .058), (.075, .066), (.056, .068), (.054, .064), (0, .064)], 28).m(NAZ), T(x, 0, 0), M); D('black', tocz([(0, .060), (.052, .060), (.052, .076), (.046, .080), (.03, .077), (0, .076)], 24).m(NAZ), T(x, 0, 0), M)
    zn = lambda *b: B.polacz(b); D('papier', zn(B.box(.004, .026, .001, .0002, 1), B.box(.026, .004, .001, .0002, 1)), T(.24, 0, .0768), M); D('papier', zn(B.box(.004, .024, .001, .0002, 1).przesun(-.006, 0, 0), B.box(.004, .024, .001, .0002, 1).przesun(.006, 0, 0)), T(-.24, 0, .0768), M); D('papier', B.box(.020, .020, .001, .0002, 1), T(0, 0, .0768), M)
    # przewód z dławikiem, odgiętką i wtykiem
    L = B.krzywa([(-1.2, -1.8, -.8), (-1.6, -1.93, -1), (-1.9, -1.93, -.4), (-1.75, -1.93, .3)], False, .07); D('rubber', B.przeciagnij(L, B.kolo(.052, 14))); L = np.array(L)
    i = int(np.argmax(np.hypot(L[:, 0], L[:, 2]) > 1.47)); d = L[i + 1] - L[i - 1]; M = wzdluz(d, L[i]); D('alu', B.extr([(.092 * math.cos(q * PI / 3), .092 * math.sin(q * PI / 3)) for q in range(6)], .05, {'bevel': .007}).m(GORA), T(0, .035, 0), M); D('alu', tocz([(.0, -.06), (.105, -.06), (.105, .006), (.098, .012), (0, .012)], 28), M); D('rubber', tocz([(.052, .055), (.080, .06)] + [q for j in range(5) for q in ((.080 - j * .004, .072 + j * .024), (.064 - j * .002, .076 + j * .024), (.064 - j * .002, .086 + j * .024), (.077 - j * .004, .090 + j * .024))] + [(.052, .19)], 20), M)
    d = L[-1] - L[-3]; M = wzdluz(d, L[-1]); D('rubber', tocz([(.052, -.10), (.066, -.09), (.066, -.07), (.058, -.066), (.058, -.052), (.068, -.048), (.068, -.02), (.072, 0)], 18), M)
    D('alu', tocz([(0, -.01), (.070, -.01), (.076, -.004), (.076, .03), (.070, .034), (.070, .04), (.076, .044), (.076, .13), (.071, .136), (.071, .20), (.062, .20), (.062, .15), (0, .15)], 26), M); D('czern', radelko(.0765, .05, 26, .005, False, 1), T(0, .085, 0), M); D('pom', tocz([(0, .15), (.058, .15), (.058, .175), (0, .175)], 20), M); [D('gold', tocz([(.007, .17), (.007, .192), (0, .197)], 7), T(.034 * math.cos(q), 0, .034 * math.sin(q)), M) for q in np.arange(6) * PI / 3]
    j = len(L) * 2 // 3; D('czern', tocz([(.050, -.012), (.0565, -.012), (.0565, .012), (.050, .012)], 14), wzdluz(L[j + 1] - L[j - 1], L[j]))
    # spód
    D('carbon', tocz([(0, -1.962), (1.18, -1.962), (1.195, -1.955), (1.195, -1.945), (0, -1.945)], 72)); D('papier', napis('HX-3 A1', .13), DOL, T(-.45, -1.9625, .52)); [wstaw(p, sruba(.022, .010), DOL, RY(a) @ T(1.10, -1.962, 0)) for a in np.arange(8) * PI / 4 + .2]
    for i in range(9): D('czern', B.box(.5 - abs(i - 4) * .06, .004, .022, .001), T(0, -1.9625, -.20 + i * .05))
    for x, z in ((.965, .527), (-.939, .573), (-.027, -1.1)): D('rubber', tocz([(0, -2.06), (.118, -2.06), (.130, -2.048), (.128, -2.02), (.120, -2.015), (.120, -2.005), (.128, -2.0), (.122, -1.975)], 28), T(x, 0, z)); D('alu', tocz([(.10, -1.982), (.142, -1.982), (.146, -1.976), (.146, -1.955), (.10, -1.955)], 28), T(x, 0, z))
    for d in P.c.values():
        if d.d.get('of') == 'plyta': x, _, z = d.d['at']; D('brass', tocz([(.022, -.835), (.034, -.835), (.034, -.93), (0, -.93)], 12), T(x * .965, 0, z * .965))


def plyta(P):
    p = P['plyta']; p.b = []; D = lambda k, g, *m: p.dodaj(k, g, *m); K = [(.001, 1.14, 0), (-.988, -.569, 1), (.986, -.572, 2)]
    g = B.lathe([[.62, -.07], [1.366, -.07], [1.38, -.058], [1.38, -.006], [1.370, -.002], [1.370, .008], [1.38, .012], [1.38, .054], [1.364, .07], [1.044, .07], [1.040, .060], [1.000, .060], [.996, .07], [.70, .07], [.62, .066], [.62, -.07]], 80, .006); kie = [math.atan2(z, x) for x, z, _ in K]
    w = [B.box(.21, .3, .022, .004).przesun(.85, 0, 0).m(RY(-(a + PI + (i - 4) * .085))) for a in kie for i in range(9)]; s = [B.box(.30, .024, .008, .001).przesun(1.21, .07, 0).m(RY(a)) for a in np.arange(6) * PI / 3]; p.dodaj('paint', wycinaj(g, B.polacz(w), B.polacz(s)))
    D('glowC', tocz([(1.004, .056), (1.008, .072), (1.014, .077), (1.026, .077), (1.032, .072), (1.036, .056), (1.004, .056)], 80))
    # obiektyw: pierścień z radełkiem i podziałką, soczewka z karbami, przysłona
    D('alu', B.lathe([[.595, .02], [.690, .02], [.690, .078], [.684, .084], [.668, .086], [.664, .108], [.655, .116], [.625, .119], [.608, .112], [.600, .095], [.595, .02]], 80, .003)); D('czern', bez_denek(radelko(.669, .016, 64, .005, False, 1)), T(0, .097, 0))
    for i in range(36): D('papier', B.box(.022 if i % 3 else .036, .0015, .004, .0004, 1), T(.708 + (.0 if i % 3 else .007), .0705, 0), RY(i * PI / 18))
    for i in range(12): D('czern', napis(str(i), .030), GORA, T(-.010, .0706, .765), RY(i * PI / 6 + PI / 36))
    D('glass', tocz([(0, -.02), (.597, -.02), (.597, .035), (.585, .046)] + [q for r in (.56, .52, .47, .41) for q in ((r, .046 + (.6 - r) * .19), (r - .004, .046 + (.6 - r) * .19 - .006))] + [(.34, .093), (.2, .098), (0, .10)], 64))
    D('glowC', tocz([(.588, -.034), (.604, -.034), (.604, -.022), (.588, -.022), (.588, -.034)], 64)); D('czern', tocz([(.05, -.0510), (.62, -.0510), (.62, -.0530), (.05, -.0530)], 32))
    for i in range(10): D('steel', B.extr([(.30, -.02), (.62, -.10), (.625, .16), (.36, .20)], .003, {}).m(DOL), R('x', .012), T(0, -.045 - .0006 * i, 0), RY(i * PI / 5))
    # wsporniki emiterów
    ob = [(-.12, 0), (.12, 0), (.112, .10), (.064, .47), (.05, .50), (-.05, .50), (-.064, .47), (-.112, .10)]; dz = [{'p': B._lagodnie([(-.068, .10), (.068, .10), (.050, .235), (-.050, .235)], .015)}, {'p': B._lagodnie([(-.046, .275), (.046, .275), (.034, .385), (-.034, .385)], .012)}]; ram = B.extr(ob, .07, {'bevel': .010, 'holes': dz})
    for (x, z, i), a in zip(K, kie):
        M = T(x, .06, z) @ RY(PI / 2 - a) @ T(0, 0, -.015); D('carbon', ram, M); D('alu', B.extr(prost(.36, .090, .02), .024, {'bevel': .005}).m(GORA), T(0, .020, -.01), M); [wstaw(p, sruba(.018, .010), GORA, T(q, .032, -.01), M) for q in (-.150, .150)]
        for y, w0 in ((.085, .240), (.255, .196), (.420, .156)): D('alu', B.box(w0 * .98, .016, .078, .004), T(0, y, 0), M)
        for y in (.13, .17, .21): D('drut', tocz([(.030, y - .013), (.036, y), (.030, y + .013), (.022, y)], 14), M)
        D('steel', tocz([(0, .09), (.022, .09), (.022, .25), (0, .25)], 12), M); D('nickel', tocz([(0, .27), (.016, .27), (.016, .40), (0, .40)], 10), M); D('alu', tocz([(0, .455), (.050, .455), (.055, .462), (.055, .488), (.046, .500), (.030, .505), (0, .505)], 24), M); D('glowM', kulka(.047, 16, 8), T(0, .50, 0), M)
        for q in range(4): D('alu', lam([(.050, .480, 0), (.057, .505, 0), (.050, .532, 0), (.036, .545, 0)], .006, 6, .02), RY(q * PI / 2 + PI / 4), M)
        D('czern', lam([(.055, .455, -.038), (.075, .34, -.046), (.10, .15, -.046), (.112, .06, -.050), (.10, .005, -.066)], .010, 7, .06), M); [D('papier', B.box(.026, .008, .026, .003), T(xx, y, -.046), M) for xx, y in ((.079, .30), (.098, .16))]
    # spód pokrywy
    D('carbon', B.lathe([[1.06, -.071], [1.19, -.071], [1.19, -.082], [1.06, -.082], [1.06, -.071]], 64, 0)); [wstaw(p, sruba(.014, .008), DOL, RY(a) @ T(1.09, -.082, 0)) for a in np.arange(12) * PI / 6 + .13]
    for a in kie: D('pom', B.box(.05, .025, .09, .004), T(1.02, -.082, 0), RY(-a)); D('w_czerwony', lam([(1.14 * math.cos(a + q), -.092, 1.14 * math.sin(a + q)) for q in np.linspace(.12, 1.7, 9)], .009, 6, .12)); D('czern', lam([(1.115 * math.cos(a + q), -.092, 1.115 * math.sin(a + q)) for q in np.linspace(.12, 1.7, 9)], .009, 6, .12))


def wnetrze(P):
    slupki(P, 'moc', 'proc'); p = P['spod']; p.usun('carbon', 'cyl'); O = [(1.18 * math.cos(a), 1.18 * math.sin(a)) for a in np.linspace(0, 2 * PI, 81)[:-1]]
    p.dodaj('carbon', B.extr(O, .05, {'bevel': .006}), T(0, 0, -.07)); p.dodaj('papier', napis('HX-3 B2', .05), T(-.18, -1.02, -.0442))
    p = P['wysc']; [p.dodaj('carbon', B.box(.014, .36, .022, .003), T(1.219, 0, 0), RY(k * PI / 9)) for k in range(18)]


def promienie(P):
    """Promienie ekranu: proste pręty, wystarczy 6 boków"""
    p = P['ekran']; q = [b for b in p.d['bryly'] if b['f'] == 'rod']; p.usun('glowC', 'rod')
    for b in q:
        A, C = np.array(b['a'][0], float), np.array(b['a'][1], float); r = b['a'][2]; l = float(np.linalg.norm(C - A)); p.dodaj(b['mat'], tocz([(0, 0), (r, 0), (r, l), (0, l)], 6), wzdluz(C - A, A), Matrix(np.array(b['m']).reshape(4, 4).T.tolist()))


def popraw(P):
    promienie(P)
    for f, q in ((podstawa, .62), (plyta, .75), (wnetrze, .7)): B.JAKOSC = q; f(P)
    B.JAKOSC = 1.0; lzej(P)
