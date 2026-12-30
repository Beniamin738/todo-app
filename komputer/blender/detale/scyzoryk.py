"""Scyzoryk oficerski: warstwy z blach i podkładek, ostrza z piętą, szlifem i wcięciem na paznokieć, okładziny na nitach"""
import math, random
import numpy as np
import bryly as B
from detale._d2 import *


def stad(R0, x=1.25, n=14, w=1.0):
    """Obrys stadionu"""
    return [(x + R0 * w * math.sin(PI * i / n), -R0 * math.cos(PI * i / n)) for i in range(n + 1)] + [(-x - R0 * w * math.sin(PI * i / n), R0 * math.cos(PI * i / n)) for i in range(n + 1)]


def kopula(P0, h, brzeg, podc=0, n=7):
    """Okładzina: płaska z zaokrąglonym obrzeżem o szerokości brzeg; od z = 0 do h"""
    s = [[(x, y, 0) for x, y in P0], [(x, y, h * .30) for x, y in P0]]
    for i in range(1, n + 1): a = i / n * PI / 2; s.append([(x, y, h * (.30 + .70 * math.sin(a))) for x, y in odsun(P0, brzeg * (1 - math.cos(a)))])
    return loft(s)


def ostrze(gora, dol, pieta, t0, otw, nacie, mat_tnie='alu'):
    """Klinga noża kieszonkowego. gora, dol: krzywe od nasady do czubka (parami), t0: połowa grubości"""
    n = len(gora); sek = []
    for i in range(n):
        g, d = np.array(gora[i]), np.array(dol[i]); w = np.hypot(*(d - g)); u = i / (n - 1); t = t0 * (1 - .30 * u) * min(1, (w / .16) ** .7); r = max(0, min(1, (u - pieta) / .05)); k = max(1e-4, w)
        szl = .30 if r else .0; b = [(0, 0), (0, t * .8), (min(.012, w * .1), t), (.30 * (1 - 0) + 0 * r, t)]
        b = [(0, t * .82), (min(.02, w * .1) / k, t), (.24, t)] + [(.24 + .70 * v, t * (1 - r * (v ** 1.15) * .90)) for v in (.25, .5, .75, .93)] + [(1, t * (1 - .985 * r))]
        P_ = lambda v: g + (d - g) * v; sek.append([(*P_(v), z) for v, z in b] + [(*P_(v), -z) for v, z in reversed(b)])
    m = len(sek[0]); kol = lambda j: min(j, m - 2 - j) if j < m - 1 else 0; N = len(b)
    return pasy(sek, lambda i, j: mat_tnie if N - 2 <= j <= N and i / n > pieta + .04 else 'steel')


def lyzka(p, a, b, z, gl=.012, w=.026):
    """Wcięcie na paznokieć: półksiężyc przyciemnionej, wklęsłej powierzchni"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.hypot(*d); kat = math.atan2(d[1], d[0]); c = (a + b) / 2; g = B.Siatka([(x, y, 0) for x, y in [(-l / 2, 0), (-l * .3, .001), (0, .002), (l * .3, .001), (l / 2, 0), (l * .3, -w * .75), (0, -w), (-l * .3, -w * .75)]], [tuple(range(8))[::-1]]); p.dodaj('iron', g if z > 0 else g.m(S(1, 1, -1)), R('z', kat), T(c[0], c[1], z))
    pt = np.array([(-l / 2, 0, 0), (-l * .3, -w * .75, 0), (0, -w, 0), (l * .3, -w * .75, 0), (l / 2, 0, 0)]); p.dodaj('chrome', B.przeciagnij(B.krzywa(pt, False, .03), B.kolo(.0035, 6)), R('z', kat), T(c[0], c[1], z))


def ostrza(P):
    # duże ostrze: pióro, pięta z otworem na nit
    p = P['ostrze']; p.b = []; n = 60; G, D = [], []
    A, C = np.array([.02, .335]), np.array([1.47, 1.93]); bz = lambda q, u: sum(np.array(c, float) * k for c, k in zip(q, ((1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3)))
    gora = [(-.17, .16), (.42, .78), (.80, 1.28), (1.49, 1.93)]; dol = [(.14, -.10), (.80, .56), (1.66, 1.38), (1.505, 1.945)]
    for i in range(n): u = i / (n - 1); G.append(bz(gora, u)); D.append(bz(dol, u))
    for m, g in ostrze(G, D, .20, .045, None, None).items(): p.dodaj(m, g, nazwa='ostrze')
    pi = B.extr([(a, b) for a, b in B._lagodnie([(-.24, -.02), (-.19, -.13), (-.06, -.20), (.09, -.185), (.18, -.10), (.20, .05), (.02, .22), (-.12, .20), (-.20, .12)], .05)], .088, {'bevel': .008, 'holes': [{'c': [0, -.1, .06]}]}); p.dodaj('steel', pi); p.dodaj('brass', B.ring(.062, .0, .092).m(NAZ) if False else B.cyl(.0605, .094).m(NAZ), T(0, -.1, 0)); p.dodaj('steel', B.cyl(.034, .098).m(NAZ), T(0, -.1, 0))
    for z in (1, -1): lyzka(p, (.46, .765), (.74, 1.095), z * .0405, w=.04)
    k = math.atan2(1.15, 1.0); M = [R('z', k), T(.215, .255, .0445)]; p.dodaj('czern', napis('INOX', .055), *M); p.dodaj('czern', napis('1938', .042), R('z', k), T(.285, .20, .0440))
    # małe ostrze
    p = P['male']; p.b = []; G, D = [], []; dol = [(.20, .15), (-.28, .62), (-.50, .96), (-.835, 1.50)]; gora = [(-.14, -.06), (-.44, .30), (-1.02, 1.12), (-.845, 1.512)]
    for i in range(n := 46): u = i / (n - 1); G.append(bz(dol, u)); D.append(bz(gora, u))
    for m, g in ostrze(G, D, .22, .040, None, None).items(): p.dodaj(m, g, nazwa='ostrze')
    p.dodaj('steel', B.extr(B._lagodnie([(.24, -.02), (.19, -.13), (.06, -.20), (-.09, -.185), (-.17, -.10), (-.17, .02), (.02, .20), (.14, .18), (.21, .10)], .05), .078, {'bevel': .008})); p.dodaj('brass', B.cyl(.0605, .084).m(NAZ), T(0, -.1, 0)); p.dodaj('steel', B.cyl(.034, .088).m(NAZ), T(0, -.1, 0))
    for z in (1, -1): lyzka(p, (-.47, .985), (-.30, .74), z * .0365, w=.034)
    # otwieracz z hakiem i wkrętakiem na końcu
    p = P['otwieracz']; p.b = []; ob = [(-.14, -.02), (.14, -.02), (.145, .40), (.13, .62), (.145, .70), (.10, .80), (.035, .86), (.01, .925), (.045, .955), (.105, .955), (.135, 1.0), (.12, 1.075), (.06, 1.14), (.055, 1.215), (-.095, 1.215), (-.13, 1.13), (-.165, 1.02), (-.17, .85), (-.155, .60), (-.142, .30)]
    g = B.extr(B._lagodnie(ob, .025), .088, {'bevel': .010}); y = g.v[:, 1]; g.v[:, 2] *= np.clip(1 - (y - 1.09) / .125 * .55, .45, 1); p.dodaj('steel', g); p.dodaj('alu', B.Siatka([(.135, 1.0, 0), (.12, 1.075, 0), (.06, 1.14, 0), (.03, 1.10, .0452), (.055, 1.03, .0452), (.06, .97, .0452)], [(0, 1, 2, 3, 4, 5)]))
    for z in (1, -1): lyzka(p, (-.085, .60), (-.085, .34), z * .0445, w=.036)
    for m, s in ():
        pass
    p.dodaj('brass', B.cyl(.06, .094).m(NAZ), T(0, .06, 0)); p.dodaj('steel', B.cyl(.034, .098).m(NAZ), T(0, .06, 0))
    # korkociąg: jeden drut przechodzący w ostrzący się zwój
    p = P['korkociag']; p.b = []; pt = [(.0, .02, 0), (0, -.10, 0), (0, -.20, 0), (.03, -.26, .015)]; N = 110
    for i in range(N + 1): t = i / N; a = t * 4.6 * 2 * PI + .5; r = .078 * min(1, .5 + t * 6) ; pt.append((r * math.cos(a), -.30 - .77 * t, r * math.sin(a)))
    L = B.krzywa(pt, False, .016); p.dodaj('steel', B.przeciagnij(L, B.kolo(.031, 12), skala=lambda t: 1 if t < .88 else max(.04, (1 - t) / .12) ** .7))
    p.dodaj('steel', B.extr(B._lagodnie([(-.075, -.06), (.075, -.06), (.085, .06), (-.085, .06)], .03), .085, {'bevel': .01}), T(0, .01, 0)); p.dodaj('steel', B.lathe([[0, 0], [.05, 0], [.052, .02], [.04, .05], [.031, .06], [0, .06]]).m(R('x', PI)), T(0, -.045, 0))


def korpus(P):
    p = P['korpus']; p.b = []; O = stad(.5); O2 = stad(.47)
    p.dodaj('paint', kopula(O, .165, .075), R('y', PI), T(0, 0, -.335))
    for x, k in ((-1.38, 1), (1.38, 1), (.72, .8)): y = 0 if k == 1 else -.2; p.dodaj('nickel', B.lathe([[0, 0], [.075 * k, 0], [.075 * k, .004], [.06 * k, .013], [.03 * k, .017], [0, .018]]).m(R('x', -PI / 2)), T(x, y, -.499)); p.dodaj('nickel', B.ring(.092 * k, .078 * k, .006).m(NAZ), T(x, y, -.500))
    # rama: przekładki mosiężne i sprężyny tworzą grzbiet; w środku pusto na narzędzia
    pas = lambda z, gr, mt, wys=.47, sz=.07: p.dodaj(mt, B.extr(stad(wys), gr, {'bevel': min(.008, gr * .22), 'holes': [{'p': stad(wys - sz, 1.25)}]}), T(0, 0, z))
    p.dodaj('brass', B.extr(O2, .035, {'bevel': .006}), T(0, 0, -.318)); p.dodaj('steel', B.extr(stad(.462), .10, {'bevel': .008}), T(0, 0, -.250)); p.dodaj('brass', B.extr(O2, .030, {'bevel': .006}), T(0, 0, -.185))
    pas(-.125, .085, 'steel', .463); pas(-.068, .026, 'brass'); pas(-.005, .095, 'steel', .463); pas(.057, .026, 'brass'); pas(.118, .092, 'steel', .463); pas(.180, .030, 'brass'); pas(.245, .095, 'steel', .463); pas(.305, .024, 'brass')
    # szczeliny, z których wychodzą narzędzia, i łby sprężyn na grzbiecie
    for z in (-.250, -.125, -.005, .118, .245):
        p.dodaj('czern', B.box(1.5, .004, .066, .001), T(-.05, .4632 if abs(z) > 0 else .4632, z))
        for x in (-.95, .02, .95): p.dodaj('steel', B.cyl(.018, .004).m(Matrix.Identity(4)), T(x, -.4635, z))
    # ucho i kółka do smyczy
    p.dodaj('nickel', B.extr(B._lagodnie([(-1.66, -.075), (-1.66, .075), (-1.80, .075), (-1.86, .03), (-1.86, -.09), (-1.80, -.135), (-1.72, -.12)], .04), .05, {'bevel': .010, 'holes': [{'c': [-1.795, -.03, .034]}]}))
    for d, r in ((0, .0105), (.022, .0105)): L = [(.155 * math.cos(a), .155 * math.sin(a), (d - .011) + .0) for a in np.linspace(0, 2 * PI, 49)]; p.dodaj('chrome', B.przeciagnij(np.array(L), B.kolo(r, 10), True), R('y', PI / 2 - .5), T(-1.90, -.145, 0))
    p.dodaj('chrome', B.tor(.105, .016), R('y', .4), R('z', .6), T(-2.03, -.325, .02)); p.dodaj('chrome', B.tor(.085, .014), R('x', PI / 2 - .3), R('z', .7), T(-2.13, -.455 + .0, .02))


def okladzina(P):
    p = P['okladzina']; g = [b for b in p.b if b[0] == 'gold' and b[2] == 'extr'][0]; p.b = []; O = stad(.5); q = kopula(O, .17, .075).przesun(0, 0, -.085); kan = [B.extr(prost(.86, .052, .024), .08, {'bevel': .004}).przesun(-.62, .405, .085), B.extr(prost(.40, .036, .017), .08, {'bevel': .003}).przesun(1.02, -.385, .085)]
    q = wytnij(q, *kan, B.cyl(.335, .05, None).m(NAZ).przesun(0, 0, .085), faza=0); p.dodaj('paint', q)
    p.dodaj('gold', B.lathe([[.300, 0], [.334, 0], [.334, .026], [.328, .034], [.306, .034], [.300, .026], [.300, 0]]).m(NAZ), T(0, 0, .058)); p.dodaj('blue', B.cyl(.302, .012).m(NAZ), T(0, 0, .066))
    # gwiazda z fasetami
    v = [(0, 0, .034)]; f = []
    for i in range(10): r = .245 if i % 2 == 0 else .100; a = PI / 2 + i * PI / 5; v.append((r * math.cos(a), r * math.sin(a), .0))
    f = [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)]; p.dodaj('gold', B.Siatka(v, f, None, 5), T(0, 0, .0722)); p.dodaj('gold', B.przeciagnij([(.278 * math.cos(a), .278 * math.sin(a), 0) for a in np.linspace(0, 2 * PI, 61)], B.kolo(.0045, 6), True), T(0, 0, .072))
    # igła i pęseta wsunięte w gniazda okładziny
    p.dodaj('cream', B.extr(prost(.10, .044, .018), .055, {'bevel': .010}), T(-1.00, .405, .062)); p.dodaj('steel', B.extr(prost(.74, .030, .012), .02, {'bevel': .003}), T(-.57, .405, .056)); p.dodaj('steel', B.extr(prost(.36, .022, .010), .02, {'bevel': .004}), T(1.03, -.385, .058)); p.dodaj('cream', B.extr(prost(.05, .032, .010), .045, {'bevel': .008}), T(.850, -.385, .062))
    # nity wzdłuż krawędzi i podkładki wkrętów
    for i in range(5):
        for s in (1, -1): p.dodaj('brass', B.lathe([[0, 0], [.022, 0], [.022, .003], [.015, .009], [0, .011]], 14, .001).m(NAZ), T(s * (.50 + .13 * i), .28, .0845)); p.dodaj('czern', B.ring(.026, .021, .003).m(NAZ), T(s * (.50 + .13 * i), .28, .0845))
    for x, y, k in ((-1.38, 0, 1), (1.38, 0, 1), (.72, -.2, .82)): p.dodaj('nickel', B.lathe([[.06 * k, -.01], [.06 * k, .010], [.088 * k, .012], [.104 * k, .006], [.108 * k, -.002], [.108 * k, -.01]]).m(NAZ), T(x, y, .085))
    # spód: mosiężna wkładka z blachy, na niej kołki prowadzące
    p.dodaj('brass', B.extr(stad(.462), .018, {'bevel': .003, 'holes': [{'p': [(a + x, b) for a, b in prost(w, .34, .1)]} for x, w in ((-.62, .74), (.40, .62))]}), T(0, 0, -.092))
    for x, y in ((-1.38, 0), (1.38, 0), (.72, -.2)): p.dodaj('steel', B.ring(.075, .045, .05).m(NAZ), T(x, y, -.10))


def mechanizm(P):
    p = P['blacha']; dec = [b for b in p.b if b[0].startswith('decal')]; p.b = []
    p.dodaj('steel', B.extr(stad(.41, 1.24), .03, {'bevel': .006}), T(0, 0, -.03)); dz = [{'c': [x, y, r]} for x, y, r in ((-1.0, -.13, .055), (-.12, .12, .05), (1.0, -.10, .055), (.0, -.10, .032))] + [{'p': [(a + x, b + y) for a, b in prost(w, h, .035)]} for x, y, w, h in ((.72, -.06, .30, .10), (-.42, -.09, .34, .08))]; p.dodaj('stmos', B.extr(stad(.38, 1.23), .03, {'bevel': .006, 'holes': dz}), T(0, 0, -.01)); p.b += dec
    for i in range(9): x = -1.1 + i * .275; p.dodaj('steel', nit(.026, .014), T(x, .34, .004))
    # pierścieniowe ślady szlifowania i nacięcia montażowe
    for x in (-.62, .52): p.dodaj('czern', napis('N7' if x < 0 else 'III', .045), T(x + .02, .245 if x < 0 else .24, .0056))
    slot = lambda p: None
    for id, r in (('osg', .1), ('osm', .1), ('srodek', .06), ('osk', .075)):  # nity: tulejka z rowkiem i łeb z fazą
        p = P[id]; p.usun('brass', 'ring'); w = {'osg': (.145, .09), 'osm': (.145, .09), 'srodek': (.087, .054), 'osk': (.10875, .0675)}[id]; p.dodaj('brass', B.lathe([[w[1], -.065], [w[0], -.065], [w[0], -.045], [w[0] * .93, -.040], [w[0] * .93, -.033], [w[0], -.028], [w[0], -.020], [w[0] * .92, -.013], [w[1], -.013]]).m(NAZ))
        p.dodaj('nickel', B.ring(w[1] * 1.28, w[1], .012).m(NAZ), T(0, 0, .0))
    for id, s in (('osg', 1), ('osm', -1)):
        p = P[id]; p.usun('steel', 'extr'); p.dodaj('steel', B.extr(B._lagodnie([(s * x, y) for x, y in [(-.16, -.12), (.12, -.16), (.16, .1), (-.05, .18), (-.18, .08)]][::s], .03), .05, {'bevel': .008, 'holes': [{'c': [s * -.115, .06, .016]}]}), T(0, 0, -.06))
    # sprężyny grzbietowe: płynny kształt zamiast klocka
    def spr(p, s, x0, x1, kon):
        p.usun('steel', 'extr'); g = []
        for i in range(40): u = i / 39; x = x0 + (x1 - x0) * u; t = .080 - .034 * math.sin(PI * min(1, u * 1.1)) + (.0 if u < .86 else .07 * ((u - .86) / .14) ** 1.5); g.append((x, -.05 + t))
        ob = [(x0, -.05), (x1, -.05)] + g[::-1] if x1 > x0 else [(x1, -.05), (x0, -.05)] + g; p.dodaj('steel', B.extr(B._lagodnie(ob, .008), .1, {'bevel': .010}))
    spr(P['grzbiet'], 1, -.6, .68, 1); spr(P['grzbiet2'], -1, .5, -.74, 1); p = P['grzbiet']; p.usun('brass'); p.dodaj('brass', B.lathe([[0, -.06], [.035, -.06], [.035, .052], [.042, .055], [.038, .066], [0, .07]]).m(NAZ), T(-.52, -.01, 0)); p.dodaj('czern', napis('2', .04), T(.30, -.022, .0503)); P['grzbiet2'].dodaj('brass', B.lathe([[0, -.056], [.026, -.056], [.026, .052], [.02, .06], [0, .062]]).m(NAZ), T(-.18, -.022, 0))
    # nożyczki: prawdziwe ostrza z uszkiem na sprężynę
    p = P['nozyczki']; p.usun('steel', 'extr'); p.usun('nickel', 'extr')
    r1 = [(.30, .150), (.265, .172), (.16, .125), (.045, .060), (0, .056), (-.05, .030), (-.20, -.050), (-.335, -.155), (-.26, -.148), (-.10, -.082), (-.03, -.055), (.03, -.045), (.06, -.005), (.17, .075)]
    def ram(pt, mt, z): p.dodaj(mt, B.extr(B._lagodnie(pt, .012), .026, {'bevel': .005, 'holes': [{'c': [pt[1][0] - .035, pt[1][1] - .036 if pt[1][1] > 0 else pt[1][1] + .036, .011]}]}), T(0, 0, z))
    ram(r1, 'steel', 0); ram([(x, -y) for x, y in r1][::-1], 'nickel', .028) if False else p.dodaj('nickel', B.extr(B._lagodnie([(x, -y) for x, y in r1][::-1], .012), .026, {'bevel': .005, 'holes': [{'c': [.232, -.130, .011]}]}), T(0, 0, .028))
    for z, s in ((.0135, -1), (.0415, 1)): p.dodaj('alu', B.Siatka([(-.05, s * .030, z), (-.20, s * -.050, z), (-.325, s * -.148, z), (-.20, s * -.066, z), (-.05, s * .014, z)], [(0, 1, 2, 3, 4) if s > 0 else (4, 3, 2, 1, 0)])) if s > 0 else None
    p = P['sprn']; p.dodaj('steel', B.lathe([[0, -.02], [.034, -.02], [.034, .008], [.028, .016], [0, .018]]).m(NAZ), T(-.18, .078, 0))


def popraw(P): korpus(P); ostrza(P); okladzina(P); mechanizm(P)
