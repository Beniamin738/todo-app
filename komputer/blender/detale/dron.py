"""Dron kurierski: panele kadłuba, silniki bezszczotkowe z uzwojeniem, śmigła o profilu lotniczym, zaczep ładunku, gimbal kamery"""
import math
import numpy as np
import bryly as B
from mathutils import Vector
from detale._d2 import *
from detale.reka import slupki, lzej

RY = lambda a: R('y', a)


def wzdluz(d, p): return T(*p) @ Vector(d).to_track_quat('Y', 'Z').to_matrix().to_4x4()


def lam(pts, r, n=12, krok=.06, sk=None): return B.przeciagnij(B.krzywa(pts, False, krok), B.kolo(r, n), skala=sk)


def silnik(p, x, z, i):
    O = T(x, 0, z); D = lambda k, g, *m: p.dodaj(k, g, *m, O)
    D('paint', B.lathe([[0, -.07], [.13, -.07], [.20, -.045], [.236, .005], [.24, .04], [.24, .052], [.233, .055], [.233, .063], [.24, .066], [.24, .088], [.226, .098], [0, .098]], 40, .008)); D('glowM', tocz([(.226, .012), (.2415, .014), (.2415, .024), (.226, .026), (.226, .012)], 40)); D('alu', tocz([(0, .096), (.205, .096), (.205, .108), (.195, .114), (.10, .114), (.095, .16), (0, .16)], 32))
    zw = [(.012, -.036)] + [q for j in range(5) for q in ((.021, -.034 + j * .0145), (.017, -.027 + j * .0145))] + [(.012, .036)]; c = tocz(zw, 8).m(NAX)
    for j in range(9): D('drut', c, T(.135, .142, 0), RY(j / 9 * 2 * PI)); D('blacha', B.box(.012, .046, .05, .003, 1), T(.172, .142, 0), RY(j / 9 * 2 * PI))
    D('alu', tocz([(.176, .168), (.190, .168), (.192, .174), (.192, .236), (.186, .243), (.176, .243), (.176, .168)], 40)); pl = [{'p': B._lagodnie([(r * math.cos(a), r * math.sin(a)) for a, r in [(j * PI / 3 + q, .162) for q in (-.36, -.12, .12, .36)] + [(j * PI / 3 + q, .070) for q in (.18, -.18)]], .012)} for j in range(6)]
    D('alu', B.extr([(.184 * math.cos(a), .184 * math.sin(a)) for a in np.linspace(0, 2 * PI, 41)[:-1]], .014, {'bevel': .003, 'holes': pl}).m(R('x', -PI / 2)), T(0, .240, 0)); D('czern', tocz([(0, .222), (.175, .222), (.175, .224), (0, .224)], 24))
    for j in range(4): [D(m, g, R('x', PI / 2), T(.15, -.0635 + .0, 0), RY(j * PI / 2 + .4)) for m, g in sruba(.017, .010)]


def ramie(p, sx, sz):
    a, b, c = (.8840 * sx, -.10, .8838 * sz), (1.1315 * sx, .02, 1.1313 * sz), (1.33 * sx, .035, 1.33 * sz); L = B.krzywa([a, b, c], False, .04); p.dodaj('carbon', B.przeciagnij(L, B.kolo(.092, 20), skala=lambda t: 1 - .22 * t)); n = len(L)
    for t, r in ((.60, .100), (.70, .097), (.94, .088)):
        i = int(t * (n - 1)); d = L[min(n - 1, i + 1)] - L[i - 1]; M = wzdluz(d, L[i]); p.dodaj('alu', tocz([(.07, -.016), (r, -.016), (r + .005, -.011), (r + .005, .011), (r, .016), (.07, .016), (.07, -.016)], 24), M)
        q = B.box(.030, .03, .045, .006); p.dodaj('alu', q, T(0, 0, 0) @ T(r + .008, 0, 0), RY(-PI / 2 if sz * sx > 0 else PI / 2), M)
    for s in (-.03, .03):  # przewody fazowe pod ramieniem
        e = np.array([-sz, 0, sx]) * s; p.dodaj('w_czerwony' if s < 0 else 'czern', lam([np.array((.98 * sx, -.175, .98 * sz)) + e, np.array((1.13 * sx, -.083, 1.13 * sz)) + e, np.array((1.24 * sx, -.050, 1.24 * sz)) + e, np.array((1.30 * sx, -.035, 1.30 * sz)) + e], .012, 7, .08))


def kadlub(P):
    p = P['kadlub']; r0 = [np.array(b['m']).reshape(4, 4).T for b in p.d['bryly'] if b['mat'] == 'alu' and b['f'] == 'cyl']; p.b = []
    pr = [[0, -.62], [.66, -.62], [.70, -.612], [.90, -.538], [.905, -.522], [.922, -.516], [.93, -.526], [1.10, -.46], [1.345, -.232], [1.38, -.19], [1.38, -.082], [1.362, -.078], [1.362, -.026], [1.38, -.022], [1.38, .1], [1.28, .1], [1.26, -.12], [1.02, -.26], [0, -.28]]
    g = B.lathe(pr, 96, .010); wc = []
    for k in range(8): a = PI / 8 + k * PI / 4; wc.append(B.box(.62, .46, .009, .001).przesun(1.13, -.33, 0).m(RY(a)))
    SK = lambda a: RY(a) @ T(1.235, -.334, 0) @ R('z', -.82); WL = (0, PI, PI / 2)
    for a in WL: wc.append(B.box(.09, .17, .56, .012).m(SK(a)))
    p.dodaj('paint', wycinaj(g, *wc)); p.dodaj('czern', tocz([(.70, -.54), (1.07, -.41), (1.30, -.20), (1.30, -.14)], 48))
    for a in WL:
        p.dodaj('czern', B.box(.006, .165, .555, .001), T(-.040, 0, 0), SK(a))
        for j in range(4): p.dodaj('carbon', B.box(.05, .010, .545, .003), R('z', .45), T(-.012, -.06 + j * .04, 0), SK(a))
        p.dodaj('carbon', B.extr(prost(.60, .205, .03), .014, {'bevel': .004, 'holes': [{'p': prost(.55, .155, .015)}]}), RY(PI / 2), T(.002, 0, 0), SK(a))
        for zz in (-.287, .287): wstaw(p, sruba(.012, .008), RY(PI / 2), T(.008, .0, zz), SK(a))
    p.dodaj('glowC', tocz([(1.352, -.066), (1.374, -.064), (1.374, -.040), (1.352, -.038), (1.352, -.066)], 96)); p.dodaj('rubber', tocz([(1.285, .094), (1.36, .094), (1.372, .104), (1.36, .122), (1.33, .128), (1.295, .122), (1.285, .094)], 72))
    for k in range(16): a = (k + .5) * PI / 8; wstaw(p, sruba(.018, .010), RY(PI / 2), T(1.378, .040, 0), RY(a))
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        x, z = 1.4 * sx, 1.4 * sz; ramie(p, sx, sz); silnik(p, x, z, i)
        p.dodaj('alu', tocz([(.594, .186), (.602, .172), (.632, .168), (.648, .186), (.652, .206), (.640, .228), (.606, .232), (.594, .214), (.594, .186)], 64), T(x, 0, z))
        for m in r0[i * 3:i * 3 + 3]:
            c, d = m[:3, 3], m[:3, 1]; w = Vector((c[0] - x, 0, c[2] - z)).normalized(); A, C = Vector((x, .080, z)) + w * .225, Vector((x, .196, z)) + w * .60; p.dodaj('alu', lam([tuple(A), tuple((A + C) / 2 - Vector((0, .02, 0))), tuple(C)], .016, 8, .1, lambda t: 1.25 - .4 * t)); p.dodaj('carbon', B.box(.05, .05, .06, .008), RY(-math.atan2(w.z, w.x)), T(*(Vector((x, .200, z)) + w * .617)))
        w = Vector((sx, 0, sz)).normalized(); p.dodaj('w_czerwony' if sz > 0 else 'w_zielony', polkula(.022, .016, 10, 3), RY(PI / 2), RY(-math.atan2(w.z, w.x)), T(*(Vector((x, .200, z)) + w * .642)))
    # płozy z obejmami, stopami z gumy i poprzeczką
    for s in (1, -1):
        L = [(.50 * s, -.55, .70), (.72 * s, -.90, .815), (.80 * s, -1.07, .76), (.805 * s, -1.105, .55), (.80 * s, -1.11, 0), (.805 * s, -1.105, -.55), (.80 * s, -1.07, -.76), (.72 * s, -.90, -.815), (.50 * s, -.55, -.70)]; p.dodaj('carbon', lam(L, .036, 14, .05))
        for z in (-.42, .42): p.dodaj('rubber', B.przeciagnij([(.803 * s, -1.107 - .0005, z + q) for q in np.linspace(-.17, .17, 9)], B.kolo(.047, 14), skala=lambda t: 1 - .10 * abs(math.sin(t * 8 * PI))))
        for z in (-1, 1):
            d = Vector((.22 * s, -.35, .115 * z)); p.dodaj('alu', tocz([(0, -.03), (.085, -.03), (.085, .0), (.052, .018), (.052, .07), (.036, .075), (0, .075)], 22), wzdluz(d, (.515 * s, -.574, .708 * z))); p.dodaj('alu', tocz([(.035, -.035), (.050, -.03), (.050, .03), (.035, .035), (.035, -.035)], 18), wzdluz(d, (.655 * s, -.796, .781 * z)))
    # luk ładunkowy: szyna, elektromagnesy, szczęki
    p.dodaj('carbon', B.extr(prost(.72, .62, .06), .05, {'bevel': .01, 'holes': [{'p': prost(.22, .16, .03)}]}).m(NAZ), T(0, -.642, -.05)); [p.dodaj('steel', tocz([(0, -.034), (.05, -.034), (.056, -.028), (.056, 0), (0, 0)], 18), T(x, -.666, z - .05)) for x in (-.26, .26) for z in (-.21, .21)]
    for s in (1, -1):
        for x in (-.26, .26):
            pr = [(.0, -.02), (.0, .02), (.05, .02), (.075, -.005), (.075, -.20), (.060, -.235), (.045, -.235), (.055, -.195), (.055, -.02)]; p.dodaj('alu', B.extr(pr, .11, {'bevel': .004}).m(RY(-PI / 2 * s)) if s > 0 else B.extr(pr, .11, {'bevel': .004}).m(RY(PI / 2)), T(x, -.640, -.05 + s * .372))
            wstaw(p, sruba(.016, .010), *([] if s > 0 else [RY(PI)]), T(x, -.70, -.05 + s * .447))
    for a in (.5, 1.2, 1.94, 2.64, 3.64, 4.34, 5.08, 5.78): wstaw(p, sruba(.022, .012), R('x', PI / 2), T(.60 * math.cos(a), -.620, .60 * math.sin(a)))
    p.dodaj('window', tocz([(0, -.630), (.045, -.630), (.05, -.622), (0, -.62)], 16), T(0, 0, .46)); p.dodaj('alu', tocz([(.048, -.62), (.048, -.634), (.066, -.632), (.070, -.62)], 18), T(0, 0, .46)); p.dodaj('czern', napis('DK-9', .10), R('x', PI / 2), T(0, -.6207, -.47))


def smigla(P):
    for i in range(4):
        p = P[f'smiglo{i}']; s = 1 if p.d['spin']['rate'] > 0 else -1; p.b = []; sek, st = [], []
        for r in np.r_[.055, .075, np.linspace(.11, .50, 9), .53, .55, .558]:
            u = r / .56; c = .040 + .115 * math.sin(PI * min(1, max(0, (u - .08) / 1.02)) ** .62) * (1 - .45 * u); c *= 1 if u < .94 else max(.12, 1 - ((u - .94) / .06) ** 2); kat = .62 - .46 * u ** .7 if r > .08 else .42; g = .030 * (1 - .62 * u) if r < .5 else .009; w = [(-.5, 0), (-.44, .45), (-.25, .85), (0, 1), (.25, .72), (.5, .08), (.5, -.02), (.2, -.10), (-.15, -.18), (-.42, -.30)]; o = []
            for a, b in w: z, y = (a + .10 - .10 * u) * c, b * g; o.append((r, .024 + y * math.cos(kat) - z * math.sin(kat), s * (z * math.cos(kat) + y * math.sin(kat) + .02 * u * u)))
            sek.append(o)
        cz, kn = loft(sek[:10], (1, 0)), loft(sek[9:], (0, 1))
        for k in (0, PI): p.dodaj('orange', cz, RY(k)); p.dodaj('orange', kn, RY(k))
        p.dodaj('orange', B.lathe([[.018, .0], [.066, .0], [.072, .008], [.072, .036], [.062, .046], [.018, .046], [.018, 0]], 24, .004)); p.dodaj('alu', tocz([(.0, -.05), (.05, -.05), (.052, -.045), (.052, 0), (0, 0)], 20)); p.dodaj('alu', tocz([(0, .046), (.036, .046), (.036, .052), (0, .052)], 20))
        p.dodaj('nickel', fazka(), T(0, .052, 0)); p.dodaj('nickel', tocz([(.015, .070), (.022, .070), (.020, .082), (.010, .093), (0, .096)], 14))
        for k in (0, PI): wstaw(p, sruba(.009, .006), R('x', -PI / 2), T(.050, .046, 0), RY(k + PI / 2))


def fazka(): return B.extr([(.026 * math.cos(k * PI / 3), .026 * math.sin(k * PI / 3)) for k in range(6)], .020, {'bevel': .003}).m(R('x', -PI / 2)).przesun(0, .010, 0)


def kamera(P):
    p = P['kamera']; p.b = []; D = lambda k, g, *m: p.dodaj(k, g, *m)
    D('carbon', B.extr(prost(.36, .30, .06), .26, {'bevel': .016}), T(0, 0, -.01)); D('black', B.extr(prost(.33, .27, .045), .03, {'bevel': .008}), T(0, 0, .13)); [D('carbon', B.box(.30, .008, .03, .002), T(0, -.10 + i * .034, -.150)) for i in range(7)]
    D('alu', B.lathe([[.112, .13], [.150, .13], [.150, .165], [.144, .168], [.144, .176], [.150, .179], [.150, .235], [.143, .252], [.128, .262], [.118, .262], [.112, .245], [.112, .13]], 40, .004).m(NAZ)); D('czern', bez_denek(radelko(.1525, .032, 30, .005, False, 1)).m(NAZ), T(0, 0, .206)); D('czern', tocz([(.112, .245), (.095, .235), (.075, .20), (.05, .185), (0, .184)], 28).m(NAZ)); D('window', tocz([(.114, .250), (.09, .264), (.05, .274), (0, .278)], 28).m(NAZ))
    for s in (1, -1):  # jarzmo z silnikami osi
        D('alu', B.extr(B._lagodnie([(-.05, .20), (.05, .20), (.055, .10), (.05, -.05), (0, -.075), (-.05, -.05), (-.055, .10)], .03), .022, {'bevel': .005}), RY(PI / 2), T(s * .207, .0, -.02)); D('carbon', tocz([(0, 0), (.062, 0), (.066, .006), (.066, .022), (.058, .030), (0, .030)], 24).m(R('z', -s * PI / 2)), T(s * .216, -.012, -.02)); [D(m, g, RY(s * PI / 2), T(s * .246, -.012, -.02)) for m, g in sruba(.024, .008)]; D('alu', tocz([(0, 0), (.05, 0), (.05, .025), (0, .025)], 16).m(R('z', -s * PI / 2)), T(s * .172, -.012, -.02))
    D('alu', B.extr(prost(.436, .10, .02), .024, {'bevel': .006}).m(NAZ), T(0, .200, -.02)); D('alu', tocz([(0, .20), (.085, .20), (.09, .206), (.09, .232), (.08, .24), (.05, .24), (.05, .32), (0, .32)], 24), T(0, 0, -.06)); D('rubber', tocz([(.05, .245), (.066, .25), (.055, .262), (.066, .274), (.055, .286), (.066, .298), (.05, .304)], 18), T(0, 0, -.06))
    D('black', tocz([(0, 0), (.026, 0), (.026, .012), (.020, .016), (0, .016)], 14).m(NAZ), T(.135, .105, .140)); D('glowM', polkula(.014, .008, 10, 2), T(.135, .105, .156)); D('czern', tocz([(0, 0), (.018, 0), (.018, .010), (0, .010)], 12).m(NAZ), T(-.135, .105, .143)); D('window', polkula(.013, .006, 10, 2), T(-.135, .105, .153))
    for x, y in ((-.14, -.11), (.14, -.11)): wstaw(p, sruba(.013, .007), T(x, y, .144))
    D('czern', lam([(-.10, .14, -.13), (-.10, .20, -.17), (-.06, .27, -.14), (-.045, .30, -.08)], .012, 8, .05))


def paczka(P):
    p = P['paczka']; dec = [b for b in p.b if b[0].startswith('decal')]; p.b = []; W, H, G = .95, .5, .85; n = 7
    p.dodaj('bread', B.box(W - .012, H - .012, G - .012, .012)); D = lambda k, g, *m: p.dodaj(k, g, *m); s = .0045
    # klapy z góry i z dołu, boki z krawędzią tektury falistej
    for y in (-1, 1):
        for z in (-1, 1): D('bread', B.box(W, .008, G / 2 - .006, .003, 1), T(0, y * (H / 2 - .004), z * (G / 4 + .001)))
        D('oak', B.box(W - .01, .002, .008, .0005, 1), T(0, y * (H / 2 - .007), 0))
    for z in (-1, 1): D('bread', B.box(W - .02, H - .03, .008, .003, 1), T(0, 0, z * (G / 2 - .005)))
    for x in (-1, 1): D('bread', B.box(.008, H - .03, G - .02, .003, 1), T(x * (W / 2 - .004), 0, 0))
    # taśma z lekko nierównym brzegiem
    q = B.krzywa([(0, H / 2, G / 2 + .001), (0, H / 2 + .001, G / 4), (0, H / 2 + .001, 0), (0, H / 2 + .001, -G / 4), (0, H / 2, -G / 2 - .001)], False, .1); D('cream', B.box(.15, .003, G + .004, .001, 1), T(0, H / 2 + .0008, 0)); D('cream', B.box(.15, .003, G + .004, .001, 1), T(0, -H / 2 - .0008, 0))
    for z in (-1, 1): D('cream', B.box(.15, .16, .003, .001, 1), T(0, .172, z * (G / 2 + .0008))); D('cream', B.box(.15, .13, .003, .001, 1), T(0, -.187, z * (G / 2 + .0008)))
    for z in (1, -1):  # znaki transportowe
        M = [] if z > 0 else [RY(PI)]
        for x in (-.36, -.27): D('czern', B.Siatka([(-.012, -.05, 0), (.012, -.05, 0), (.012, .01, 0), (.032, .01, 0), (0, .05, 0), (-.032, .01, 0), (-.012, .01, 0)], [(0, 1, 2, 3, 4, 5, 6)]), T(x, -.10, G / 2 + .0002), *M)
        D('czern', B.box(.17, .006, .001, .0003, 1), T(-.315, -.165, G / 2 + .0002), *M); D('czern', napis('K9 0417', .040), T(-.29, .15, G / 2 + .0003), *M)
    p.b += dec


def pokrywa(P):
    p = P['pokrywa']; dec = [b for b in p.b if b[0].startswith('decal')]; p.b = []; E = lambda f, d=0: ((1.3 - d) * math.cos(f), (.52 - d) * math.sin(f)); zew = [(1.30, 0), (1.306, .012)]
    for i in range(1, 27):
        f = i / 26 * 1.19
        if any(abs(f - q) < .024 for q in (.72,)): x, y = E(f); zew += [E(f - .012), E(f - .010, .012), E(f + .008, .012), E(f + .010)]
        else: zew.append(E(f))
    zew += [(.47, .462), (0, .47)]; wew = [E(i / 14 * PI / 2, .07) for i in range(15)][::-1]; g = tocz([(0, .45 - .001)] + wew[1:] + zew, 88); wc = [B.box(.50, .5, .009, .001).przesun(.72, .36, 0).m(RY(-math.radians(a))) for a in (53, 125, 197, 269, 341)]
    M = [T(s * .82, .42, 0) @ R('z', -s * .55) for s in (-1, 1)]; wc += [B.box(.44, .22, .15, .02).m(m) for m in M]; g = wycinaj(g, *wc); g.kat = 35; p.dodaj('paint', g); p.dodaj('czern', tocz([(1.22, .02)] + [E(i / 10 * PI / 2, .074) for i in range(1, 11)], 40))
    for m in M:
        p.dodaj('carbon', B.extr(prost(.50, .20, .045), .022, {'bevel': .006, 'holes': [{'p': prost(.43, .135, .02)}]}).m(R('x', -PI / 2)), T(0, .006, 0), m); [p.dodaj('carbon', B.box(.012, .055, .14, .003), R('z', .6), T(-.18 + .06 * i, -.022, 0), m) for i in range(7)]; [wstaw(p, sruba(.013, .008), R('x', -PI / 2), T(x, .016, 0), m) for x in (-.232, .232)]
    # szczyt: płyta z włókna, świecący pierścień w rowku
    p.dodaj('carbon', B.lathe([[0, .44], [.50, .44], [.50, .497], [.485, .510], [.33, .548], [.30, .5735], [.292, .5745], [0, .5745]], 72, .008)); p.dodaj('carbon', B.lathe([[.545, .44], [.60, .44], [.590, .470], [.558, .492], [.538, .488], [.538, .44]], 72, .004)); p.dodaj('glowC', tocz([(.500, .47), (.504, .486), (.524, .486), (.538, .470)], 72)); p.dodaj('alu', tocz([(.262, .5745), (.266, .5775), (.284, .5775), (.288, .5745)], 60))
    for i in range(6): wstaw(p, sruba(.016, .010), R('x', -PI / 2), R('z', -.24), T(.42, .5235, 0), RY(i * PI / 3 + .3))
    for d in P.c.values():  # gniazda wkrętów
        if d.d.get('of') == 'pokrywa': q = Vector(d.d['at']) - Vector(p.d['at']); p.dodaj('nickel', tocz([(.05, -.004), (.090, -.012), (.098, -.004), (.094, .004), (.080, .006), (.05, .004)], 26), wzdluz(d.d['dir'], tuple(q)))
    # spód: żebra i krawędź
    for i in range(10): L = [(*E(f, .078), 0) for f in np.linspace(.12, 1.2, 7)]; p.dodaj('carbon', loft([[(x, y, -.008), (x, y, .008), (x - .02 * math.cos(f), y - .022, .008), (x - .02 * math.cos(f), y - .022, -.008)] for (x, y, _), f in zip(L, np.linspace(.12, 1.2, 7))]), RY(i * PI / 5 + .15))
    p.b += dec


def wnetrze(P):
    slupki(P, 'kontroler', 'esc'); p = P['plyta']; p.usun('carbon'); O = [(1.16 * math.cos(a), 1.16 * math.sin(a)) for a in np.linspace(0, 2 * PI, 81)[:-1]]
    p.dodaj('carbon', B.extr(O, .05, {'bevel': .006, 'holes': [{'c': c} for c in ((.12, .78, .08), (.10, .55, .05), (-.95, -.08, .06), (-.86, -.55, .07), (.98, .30, .05), (-1.0, .22, .04))]}), T(0, 0, -.07)); p.dodaj('iron', tocz([(0, 0), (1.14, 0), (1.14, .008), (0, .008)], 48).m(NAZ), T(0, 0, -.104)); p.dodaj('papier', napis('DK-9 A2', .055), T(-.55, -.80, -.0442))
    p = P['wysc']; [p.dodaj('carbon', B.box(.014, .17, .02, .003), T(1.232, -.01, 0), RY((i + .5) * PI / 8)) for i in range(16)]
    p = P['bat']
    z = [(.35, -.06, .03), (.40, -.07, .05), (.43, -.13, .03), (.40, -.19, .01)]
    for i, k in enumerate(('czern', 'w_niebieski', 'w_żółty', 'papier')): p.dodaj(k, lam([(a, b + i * .012, c) for a, b, c in z], .0055, 6, .04))
    p.dodaj('pom', B.box(.05, .065, .035, .004), T(.395, -.185, .01)); P['bat'].dodaj('czern', B.box(.02, .24, .14, .008), T(.352, 0, 0))
    # uzwojenia: ta sama grubość, mniej boków drutu
    p = P['gimbal']; p.usun('drut'); r, h, n = .040684, .0578, 8; w = h / n; c = tocz([(r - w, -h / 2)] + [q for j in range(n) for q in ((r, -h / 2 + (j + .5) * w), (r - w * .55, -h / 2 + (j + 1) * w))][:-1] + [(r - w, h / 2)], 14)
    for i in range(12): p.dodaj('drut', c, S(1, 1, .85), T(0, .185, 0), R('z', i * PI / 6))


def popraw(P):
    for f, q in ((kadlub, .8), (smigla, .8), (kamera, .7), (paczka, 1), (pokrywa, .9), (wnetrze, .8)): B.JAKOSC = q; f(P)
    B.JAKOSC = 1.0; lzej(P)
