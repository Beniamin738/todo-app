"""Cyberpunkowa dłoń: pancerz z płyt nad rdzeniem, siłowniki, ścięgna w kanałach, człony palców na sworzniach"""
import math, random
import numpy as np
import bryly as B
from detale._d2 import *

JAX, JAZ = NAX, NAZ


def pp(w, h, r=.03, n=3): return prost(w, h, r, n)


def rura_yz(pr, xs, sk=None):
    """Loft wzdłuż x z obrysu [(z, y)]; sk(x) -> (skala z, skala y, przesunięcie y)"""
    o = []
    for x in xs: a, b, c = sk(x) if sk else (1, 1, 0); o.append([(x, y * b + c, z * a) for z, y in pr])
    return loft(o)


def sworzen(r, l):
    """Sworzeń przegubu, oś z: rowkowany bęben, kołnierze i śruby po bokach"""
    pr = [(0, -l * .5), (r * .9, -l * .5), (r, -l * .45), (r, -l * .28), (r * .8, -l * .25)]
    for i in (-1, 0, 1): pr += [(r * .8, l * (i * .13 - .04)), (r * .92, l * (i * .13 - .03)), (r * .92, l * (i * .13 + .03)), (r * .8, l * (i * .13 + .04))]
    o = [('alu', tocz(pr + [(r * .8, l * .25), (r, l * .28), (r, l * .45), (r * .9, l * .5), (0, l * .5)], 18).m(JAZ))]
    for s in (1, -1): o += [(m, (g if s > 0 else g.m(R('y', PI))).przesun(0, 0, s * l * .5)) for m, g in sruba(r * .48, r * .24)]
    return o


def czlon(p, M, x0, x1, w, h, mt, zw=.88, opuszka=False, swieci=True):
    """Człon palca od przegubu x0 do x1: rdzeń z żebrem, pancerz z boków i góry, guma od spodu, cięgno"""
    L = x1 - x0; a, b = x0 + h * .34, x1 - h * .34; D = lambda k, g, *m: p.dodaj(k, g, *m, M)
    # rdzeń z widełkami po obu stronach
    rd = [(x0 - h * .20, -h * .16), (x0, -h * .28), (a, -h * .30), (b, -h * .28), (x1, -h * .26), (x1 + h * .20, -h * .14), (x1 + h * .20, h * .14), (x1, h * .24), (b, h * .24), (a, h * .26), (x0, h * .24), (x0 - h * .20, h * .16)]
    for s in (1, -1): D('carbon', B.extr(B._lagodnie(rd, h * .12), w * .13, {'bevel': .004}), T(0, 0, s * w * .30))
    D('iron', B.box(b - a, h * .30, w * .46, .008), T((a + b) / 2, -h * .02, 0))
    # pancerz: otwarty od spodu, zwężony ku końcom, z fazą
    zew = [(-.5, -.18), (-.5, .22), (-.38, .44), (-.20, .50), (.20, .50), (.38, .44), (.5, .22), (.5, -.18)]; wew = [(z * .80, (y if y < 0 else y * .80)) for z, y in reversed(zew)]
    prz = [(z * w, y * h) for z, y in B._lagodnie(zew, .06) + wew]; n = 7; xs = [a, a + .006] + list(np.linspace(a + .02, b - .02, n)) + [b - .006, b]
    def sk(x): u = (x - a) / (b - a); e = min(1, .93 + min(x - a, b - x) / .006 * .07); q = (1 - (1 - zw) * u) * e * (1 - .05 * math.sin(PI * u)); return q, q, 0
    D(mt, rura_yz(prz, xs, sk)); ym = lambda u: h * .5 * (1 - (1 - zw) * u) * (1 - .05 * math.sin(PI * u))
    # szew pancerza, śrubki, świecący wskaźnik w ramce
    for u in ((.22,) if L < .3 else (.16, .84)): D('czern', B.box(.006, .0035, w * .40, .001), T(a + (b - a) * u, ym(u) + .0002, 0))
    for s in (1, -1):
        for u in (.2, .8): wstaw(p, sruba(h * .055, h * .03), *([] if s > 0 else [R('y', PI)]), T(a + (b - a) * u, h * .05, s * w * .5 * (1 - (1 - zw) * u) * .953), M)
    if swieci: l = (b - a) * .42; D('czern', B.box(l + .022, .008, .030, .003), T((a + b) / 2, ym(.5) - .001, 0)); D('glowC', B.box(l, .006, .010, .002), T((a + b) / 2, ym(.5) + .0025, 0))
    # opuszka gumowa z rowkami
    N = 5 if L > .25 else 3; q = [[(a + (b - a) * (.06 + .88 * i / (N * 4)), -h * .18 + y * h * (.30 + .05 * math.cos(i / 4 * 2 * PI)) * (1 if y < 0 else 1), z * w * .40 * (1 - (1 - zw) * i / (N * 4))) for z, y in elipsa(1, 1, 2.6, 14)] for i in range(N * 4 + 1)]
    D('rubber', loft(q))
    # cięgna po bokach w przelotkach
    for s in (1, -1): D('steel', B.przeciagnij(B.krzywa([(x0 - h * .15, h * .10, s * w * .40), ((x0 + x1) / 2, h * .02, s * w * .43), (x1 + h * .15, h * .10 * zw, s * w * .38)], False, .08), B.kolo(.0055, 6)))


def palec(p, W, czl, konc, zgiecie, M=None):
    """czl: [(początek, koniec)] kolejnych członów; W: szerokość; zgiecie: kąty w przegubach"""
    M = M or T(); K = M; y = 0; mat = ['paint', 'carbon', 'paint']
    for i, (x0, x1) in enumerate(czl):
        w = W * (1 - .10 * i); czlon(p, K, x0, x1, w, w, mat[i], swieci=i < 2); wstaw(p, sworzen(w * .40, w * 1.10), T(x1, 0, 0), K)
        # drążek ścięgna nad przegubem
        p.dodaj('steel', rur([(x1 - w * .55, w * .34, 0), (x1 - w * .1, w * .47, 0), (x1 + w * .1, w * .46, 0), (x1 + w * .55, w * .30, 0)], .009, .05), K)
        K = K @ T(x1, 0, 0) @ R('z', -zgiecie[i]) @ T(-x1, 0, 0)
    x0 = czl[-1][1]; w = W * .80; l = konc - x0; q = []
    for i in range(13): u = i / 12; k = (1 - max(0, (u - .25) / .75) ** 2.2) ** .5 if u < 1 else .02; q.append([(x0 + w * .15 + (l - w * .15) * u, -w * .06 + y * w * .47 * k, z * w * .47 * k) for y, z in elipsa(1, 1, 2.5, 20)])
    p.dodaj('rubber', loft(q), K); q = []
    for i in range(9): u = i / 8; k = (1 - max(0, (u - .3) / .7) ** 2.4) ** .5 if u < 1 else .05; q.append([(x0 + w * .22 + (l * .86 - w * .22) * u, w * (.02 + y * .47 * k), z * w * .45 * k) for y, z in [(-.05, 1), (.45, .94), (.85, .62), (1, .2), (1, -.2), (.85, -.62), (.45, -.94), (-.05, -1)]])
    p.dodaj('alu', loft(q), K)
    for i in range(4): p.dodaj('czern', B.tor(w * .40, .0028, PI).m(R('y', PI / 2)), R('x', PI), S(1, .95, .92), T(x0 + w * .34 + i * l * .10, -w * .08, 0), K) if i < 3 else None


def palce(P):
    for id, a, b, c, zg in (('palec1', (.02, .44), (.44, .76), (.76, 1.0), (.10, .16, .12)), ('palec2', (.02, .50), (.50, .86), (.86, 1.12), (.06, .12, .10)), ('palec3', (.02, .46), (.46, .80), (.80, 1.05), (.10, .17, .13)), ('palec4', (.02, .36), (.36, .62), (.62, .82), (.15, .22, .16))):
        p = P[id]; p.b = []; palec(p, .204, (a, b, c), c[1] + .16, zg); wstaw(p, sworzen(.075, .19), T(.02, 0, 0))
    p = P['kciuk0']; p.b = []; M = R('y', math.atan2(.81, .58)); palec(p, .221, ((.03, .42), (.42, .76)), .93, (.10, .18), M @ R('x', .5)); wstaw(p, sworzen(.085, .21), T(.03, 0, 0), M @ R('x', .5))


def dlon(P):
    p = P['srodrecze']; p.b = []; sz = lambda x: .425 + .235 * (max(0, x + .5) / .98) ** .85; gr = lambda x: .165 + .03 * math.sin(PI * (x + .5) / 1.1)
    # rdzeń dłoni
    xs = np.linspace(-.5, .46, 11); s = [[(x, y * gr(x) * e, z * (sz(x) - .02) * e) for z, y in elipsa(1, 1, 3.4, 36)] for x in xs for e in [min(1, .94 + min(x + .5, .46 - x) * 1.2)]]; p.dodaj('carbon', loft(s))
    # płyty pancerza na grzbiecie: cztery promienie ze szczeliną na ścięgno
    for i in range(3):
        u0, u1 = -1 + 2 * (i + .10) / 3, -1 + 2 * (i + .90) / 3; pr = []
        for xa, xb in ((-.44, -.13), (.115, .40)) if i == 1 else ((-.44, .06), (.09, .40)):
            ob = [(x, u0 * sz(x) * .92) for x in np.linspace(xa, xb, 6)] + [(x, u1 * sz(x) * .92) for x in np.linspace(xb, xa, 6)]; ob = B._lagodnie(ob, .035); g = B.extr([(x, -z) for x, z in ob][::-1], .055, {'bevel': .012}).m(R('x', -PI / 2)); uz = g.v[:, 2] / np.array([sz(x) for x in g.v[:, 0]]); g.v[:, 1] += np.array([gr(x) for x in g.v[:, 0]]) * (1 - np.abs(uz) ** 3.4) ** (1 / 3.4) + .010; p.dodaj('paint', g)
            for x in (xa + .05, xb - .05):
                for u in ((u0 + .10), (u1 - .10)): z = u * sz(x) * .92; wstaw(p, sruba(.013, .008), R('x', -PI / 2), T(x, gr(x) * (1 - abs(z / sz(x)) ** 3.4) ** (1 / 3.4) + .036, z))
    # boczne osłony i poduszki od wewnątrz
    for sg in (1, -1):
        p.dodaj('paint', loft([[(x, y * .115, sg * (sz(x) - .035 + k * .055)) for y, k in ((-1, 0), (-.9, .75), (-.55, 1), (.55, 1), (.9, .75), (1, 0))] for x in np.linspace(-.40, .36, 12)])); 
        for x in (-.33, .29): wstaw(p, sruba(.016, .010), *([] if sg > 0 else [R('y', PI)]), T(x, 0, sg * (sz(x) + .018)))
    for i in range(4): z = -.48 + .32 * i; p.dodaj('rubber', loft([[(x, -gr(x) - .018 + y * .035 * k, z * (sz(x) / .66) + c * .115 * k) for y, c in elipsa(1, 1, 3, 20)] for x, k in ((.10, .5), (.115, .9), (.14, 1), (.36, 1), (.385, .9), (.40, .5))]))
    p.dodaj('rubber', loft([[(x, -gr(x) - .012 + y * .04 * k, .02 + c * .30 * k) for y, c in elipsa(1, 1, 3, 28)] for x, k in ((-.42, .5), (-.40, .9), (-.36, 1), (-.02, 1), (.02, .9), (.04, .5))]))
    for i in range(6): p.dodaj('czern', B.box(.008, .004, .46, .001), T(-.36 + i * .065, -.2385, .02))
    # czujnik na grzbiecie
    O = T(-.02, .20, 0); p.dodaj('carbon', B.lathe([[0, -.02], [.205, -.02], [.205, .022], [.195, .032], [.165, .032], [.160, .018], [0, .018]]), O); p.dodaj('alu', B.lathe([[.128, .016], [.162, .016], [.162, .040], [.156, .048], [.140, .048], [.128, .034], [.128, .016]]), O); p.dodaj('glowC', B.lathe([[0, .044], [.05, .042], [.095, .034], [.120, .022], [.128, .018]][::-1]), O)
    p.dodaj('czern', B.polacz([B.ring(.094, .088, .004), B.ring(.052, .047, .004).przesun(0, .010, 0)]), T(0, .038, 0), O)
    for i in range(6): a = i * PI / 3 + .3; wstaw(p, sruba(.012, .008), R('x', -PI / 2), T(.182 * math.cos(a), .030, .182 * math.sin(a)), O)
    # ścięgna i widełki kostek
    for i in range(4):
        z = -.48 + .32 * i; z0 = z * .52
        for d in (-.018, .018): p.dodaj('steel', rur([(-.50, .125, z0 * 1.08 + d), (-.40, .178, z0 * 1.1 + d), (-.1, .205, z0 * 1.35 + d) if abs(z) > .3 else (-.22, .19, z0 * 1.15 + d), (.25, .212, z * .90 + d), (.42, .185, z * .98 + d), (.54, .115, z + d)], .0075, .09))
        p.dodaj('alu', B.extr(pp(.075, .06, .015), .04, {'bevel': .006}), R('y', PI / 2), T(.37, .205, z * .965)); p.dodaj('brass', tocz([(.0078, -.025), (.013, -.025), (.013, .025), (.0078, .025), (.0078, -.025)], 12).m(JAX), T(.37, .213, z * .965 - .018)); p.dodaj('brass', tocz([(.0078, -.025), (.013, -.025), (.013, .025), (.0078, .025), (.0078, -.025)], 12).m(JAX), T(.37, .213, z * .965 + .018))
        for s in (1, -1): p.dodaj('alu', B.extr(B._lagodnie([(.40, -.10), (.55, -.095), (.62, -.05), (.62, .06), (.55, .105), (.40, .11)], .04), .026, {'bevel': .006}), T(0, .01, z + s * .118)); wstaw(p, sruba(.034, .012), *([] if s > 0 else [R('y', PI)]), T(.565, .012, z + s * .131))
        p.dodaj('alu', tocz([[0, -.105], [.062, -.105], [.07, -.095], [.07, .095], [.062, .105], [0, .105]], 22).m(JAZ), T(.52, .012, z)) if False else p.dodaj('iron', B.box(.05, .15, .22, .015), T(.44, .01, z))


def nadgarstek(P):
    p = P['nadgarstek']; p.b = []; pr = [[0, -.15], [.415, -.15], [.44, -.142], [.44, -.108], [.40, -.100]]
    for i in range(5): y = -.082 + i * .030; pr += [[.418, y], [.418, y + .010], [.385, y + .015], [.385, y + .025]]
    p.dodaj('alu', B.lathe([[.30, -.152], [.43, -.152], [.444, -.14], [.444, -.112], [.43, -.10], [.30, -.10], [.30, -.152]]).m(JAX)); p.dodaj('alu', B.lathe([[.30, .10], [.43, .10], [.444, .112], [.444, .14], [.43, .152], [.30, .152], [.30, .10]]).m(JAX))
    n = 40; m = []
    for i in range(25): u = i / 24; m.append([.388 + .028 * math.cos(u * 6 * 2 * PI), -.105 + .21 * u])
    p.dodaj('rubber', tocz([(.32, -.105)] + m + [(.32, .105)], 56).m(JAX)); p.dodaj('carbon', B.lathe([[0, -.145], [.31, -.145], [.31, .145], [0, .145]]).m(JAX)); p.dodaj('glowM', B.lathe([[.438, .120], [.4465, .121], [.4465, .131], [.438, .132], [.438, .12]]).m(JAX))
    for i in range(12):
        a = (i + .5) / 12 * 2 * PI
        for s in (1, -1): wstaw(p, sruba(.018, .012), R('y', s * PI / 2), T(s * .150, .365 * math.cos(a), .365 * math.sin(a)))
    for a in (.7, 2.44, 3.84, 5.58): p.dodaj('steel', tocz([(0, -(.22) / 2), (.013, -(.22) / 2), (.013, (.22) / 2), (0, (.22) / 2)], 10).m(JAX), T(0, .428 * math.cos(a), .428 * math.sin(a))); [p.dodaj('brass', tocz([[.013, -.012], [.024, -.010], [.024, .010], [.013, .012]], 12).m(JAX), T(s * .098, .428 * math.cos(a), .428 * math.sin(a))) for s in (1, -1)]
    for x in (-.146, .146): p.dodaj('gold', B.polacz([tocz([(0, -.007), (.010, -.007), (.010, .007), (0, .007)], 8).m(JAX).przesun(x * 1.03, .13 * math.cos(i * PI / 4), .13 * math.sin(i * PI / 4)) for i in range(8)])); p.dodaj('czern', B.ring(.20, .06, .008).m(JAX), T(x * 1.0, 0, 0))


def przedramie(P):
    p = P['przedramie']; p.b = []; X0, X1 = -2.28, .38
    zew = B._lagodnie([(-.64, .04), (-.715, -.03), (-.715, -.40), (-.60, -.585), (.60, -.585), (.715, -.40), (.715, -.03), (.64, .04)], .03); g = B.extr(zew, X1 - X0, {'bevel': .022}).m(R('y', PI / 2)).przesun((X0 + X1) / 2, 0, 0)
    wn = [B.box(2.45, .60, 1.20, .012).przesun(-.95, -.055 + 0, 0)]; row = [B.box(.014, 1.4, .036, .001).przesun(x, -.3, s * .72) for x in (-2.04, .10) for s in (1, -1)] + [B.box(3, .012, .030, .001).przesun(-1, -.405, s * .722) for s in (1, -1)]
    kie = [B.extr(B._lagodnie([(-.94, -.125), (.94, -.125), (.94, .06), (.84, .125), (-.94, .125)], .02), .10, {'bevel': .003}).przesun(-.97, -.195, s * .725) for s in (1, -1)]
    p.dodaj('paint', wycinaj(g, *wn, *row, *kie, faza=.0045, seg=1))
    for s in (1, -1):
        M = [] if s > 0 else [R('y', PI), T(-1.94, 0, 0)]; D = lambda k, q, *m: p.dodaj(k, q, *m, *M)
        # we wnęce: siłownik, żebra i listwa świecąca
        D('carbon', B.extr(B._lagodnie([(-.925, -.11), (.925, -.11), (.925, .055), (.83, .11), (-.925, .11)], .02), .012, {'bevel': .002}), T(-.97, -.195, .679))
        D('alu', tocz([[0, -.42], [.040, -.42], [.046, -.41], [.046, -.36], [.040, -.352], [.040, .36], [.046, .368], [.046, .42], [.036, .43], [0, .43]], 22).m(JAX), T(-1.28, -.150, .705)); D('chrome', tocz([(0, -(.62) / 2), (.020, -(.62) / 2), (.020, (.62) / 2), (0, (.62) / 2)], 16).m(JAX), T(-.60, -.150, .705)); D('steel', tocz([[.02, -.02], [.034, -.018], [.034, .018], [.02, .02]], 20).m(JAX), T(-.84, -.150, .705))
        for x in (-1.75, -.27): D('steel', B.extr(B._lagodnie([(-.055, -.05), (.055, -.05), (.055, .02), (.02, .05), (-.02, .05), (-.055, .02)], .015), .05, {'bevel': .006}), T(x, -.150, .705)); [D(m, q, T(x, -.15, .730)) for m, q in sruba(.022, .012)]
        D('czern', B.extr(pp(1.76, .050, .02), .016, {'bevel': .004}), T(-.97, -.272, .686))
        for i in range(3): D('glowC', B.extr(pp(.55, .018, .008), .012, {'bevel': .003}), T(-1.555 + .585 * i, -.272, .692))
        D('drut', rur([(-1.70, -.225, .695), (-1.5, -.218, .700), (-1.0, -.222, .700), (-.5, -.218, .700), (-.32, -.19, .70)], .0075, .06)); [D('czern', B.box(.022, .024, .02, .003), T(x, -.22, .697)) for x in (-1.45, -1.1, -.7)]
        # śruby pancerza i kratka
        for x in (-2.14, .20):
            for y in (-.08, -.34): [D(m, q, T(x, y, .714)) for m, q in sruba(.026, .016)]
        for i in range(5): D('czern', B.extr(pp(.018, .16, .008), .004, {'bevel': .001}), R('z', -.35), T(.02 - .0 + .035 * i + .02 if False else -2.235 + .0 * i, -.2, .7145)) if False else None
        D('carbon', B.extr(pp(.12, .10, .015), .012, {'bevel': .003}), T(.24, -.21, .715)); D('czern', napis('L4' if s > 0 else 'R4', .05), T(.24, -.21, .7215))
    # płozy od spodu i dolne płyty
    for x, w in ((-1.72, .86), (-.95, .56), (-.22, .76)):
        p.dodaj('carbon', B.extr(pp(w, 1.10, .06), .05, {'bevel': .014}).m(JAZ), T(x, -.605, 0)); [wstaw(p, sruba(.022, .014), R('x', PI / 2), T(x + a * (w / 2 - .07), -.630, b * .46)) for a in (1, -1) for b in (1, -1)]
    for i in range(6): p.dodaj('czern', B.extr(pp(.018, .60, .008), .006, {'bevel': .002}).m(JAZ), T(-1.10 + i * .06, -.630, 0))
    # łokieć: złącze obrotowe z pierścieniem śrub i dławnicami
    C = T(0, -.27, 0); p.dodaj('carbon', B.lathe([[0, -2.60], [.44, -2.60], [.50, -2.585], [.555, -2.54], [.555, -2.40], [.53, -2.385], [.53, -2.355], [.555, -2.34], [.555, -2.27], [0, -2.27]]).m(R('z', -PI / 2)), C); p.dodaj('alu', B.lathe([[.52, -2.34], [.588, -2.335], [.60, -2.32], [.60, -2.27], [.588, -2.255], [.52, -2.25], [.52, -2.34]]).m(R('z', -PI / 2)), C); p.dodaj('alu', B.lathe([[.40, -2.62], [.455, -2.612], [.46, -2.59], [.40, -2.59], [.40, -2.62]]).m(R('z', -PI / 2)), C)
    for i in range(12): a = (i + .5) / 12 * 2 * PI; wstaw(p, sruba(.022, .014), R('y', -PI / 2), T(-2.585, .50 * math.cos(a), .50 * math.sin(a)), C) if False else p.dodaj('steel', nitek(.018), R('y', -PI / 2), T(-2.335, .568 * math.cos(a), .568 * math.sin(a)), C)
    for i in range(24): a = i / 24 * 2 * PI; p.dodaj('czern', B.box(.10, .006, .030, .002), T(-2.47, .555, 0), R('x', a), C)
    kab = [('w_czerwony', [(-2.60, -.01, 0), (-2.75, 0, 0), (-2.95, -.16, 0)]), ('black', [(-2.60, -.19, .247), (-2.75, -.207, .285), (-2.99, -.34, .209)]), ('black', [(-2.60, -.48, -.153), (-2.75, -.5425, -.1766), (-3.07, -.63, -.1295)]), ('w_niebieski', [(-2.60, -.48, .1527), (-2.75, -.543, .176), (-3.03, -.63, .129)]), ('w_żółty', [(-2.60, -.189, -.247), (-2.75, -.207, -.285), (-3.11, -.339, -.209)])]
    for m, k in kab:
        p.dodaj(m, B.przeciagnij(B.krzywa(k, False, .05), B.kolo(.036, 12))); a = np.array(k[0]); p.dodaj('czern', tocz([[.036, -.10], [.046, -.10]] + [q for i in range(4) for q in ([.050 + i * .003, -.09 + i * .022], [.044 + i * .003, -.078 + i * .022])] + [[.062, .0], [.036, .0]], 16).m(R('z', -PI / 2)), T(a[0] - .015, a[1], a[2])); p.dodaj('brass', B.cyl(.070, .03, None, 6).m(R('z', PI / 2)), T(-2.612, a[1], a[2]))
        L = B.krzywa(k, False, .03); e = L[-1]; d = L[-1] - L[-3]; q = Vector(d).to_track_quat('Y', 'Z').to_matrix().to_4x4(); p.dodaj('nickel', tocz([[0, -.06], [.040, -.06], [.043, -.05], [.043, .02], [.036, .03], [.036, .045], [0, .045]], 18), q, T(*e)); p.dodaj('gold', B.polacz([tocz([(.006, -.025), (.006, .02), (0, .025)], 6).przesun(.018 * math.cos(i * PI / 2), .065, .018 * math.sin(i * PI / 2)) for i in range(4)]), q, T(*e))
        t = L[int(len(L) * .55)]; d = L[int(len(L) * .55) + 1] - t; p.dodaj('czern', tocz([(.034, -.011), (.041, -.011), (.041, .011), (.034, .011), (.034, -.011)], 14), Vector(d).to_track_quat('Y', 'Z').to_matrix().to_4x4(), T(*t))
    # kołnierz nadgarstka
    p.dodaj('alu', B.lathe([[.22, .33], [.405, .33], [.425, .345], [.425, .366], [.22, .366], [.22, .33]]).m(R('z', -PI / 2)), C)


def panel(P):
    p = P['panel']; dec = [b for b in p.b if b[0].startswith('decal')]; p.b = []; plyta = B.extr(B._lagodnie([(-1.28, -.61), (-1.22, -.67), (1.22, -.67), (1.28, -.61), (1.28, .61), (1.22, .67), (-1.22, .67), (-1.28, .61)], .02), .096, {'bevel': .016}).m(JAZ)
    wc = [B.box(1.52, .05, .52, .012).przesun(-.2, .045, 0), B.box(.012, .02, 1.5, .001).przesun(-1.02, .048, 0), B.box(.012, .02, 1.5, .001).przesun(.62, .048, 0), B.box(1.64, .02, .012, .001).przesun(-.2, .048, .42), B.box(1.64, .02, .012, .001).przesun(-.2, .048, -.42)] + [B.box(.055, .3, .86, .02).przesun(x, 0, 0) for x in (.72, .84, .96, 1.08)]
    p.dodaj('paint', wycinaj(plyta, *wc, faza=.004, seg=1)); p.dodaj('carbon', B.extr(pp(1.50, .50, .03), .05, {'bevel': .008}).m(JAZ), T(-.2, .050, 0))
    for x in (.72, .84, .96, 1.08): p.dodaj('carbon', B.extr(pp(.016, .85, .006), .07, {'bevel': .003}).m(JAZ), R('z', -.5), T(x, .0, 0))
    p.dodaj('czern', B.extr(pp(.50, .94, .02), .014, {'bevel': .003}).m(JAZ), T(.90, -.045, 0))
    # ekran: ramka, szyba, wykres i słupki
    p.dodaj('nickel', B.extr(pp(.96, .30, .02), .014, {'bevel': .004, 'holes': [{'p': pp(.90, .24, .012)}]}).m(JAZ), T(-.38, .079, 0)); p.dodaj('window', B.box(.905, .004, .245, .001), T(-.38, .0765, 0)); r = random.Random(2); g = []
    for i in range(16): h = .02 + .13 * abs(math.sin(i * .7)) * r.uniform(.6, 1); g.append(B.box(.012, .003, h, .0006, 1).przesun(-.80 + i * .020, .0798, .095 - h / 2))
    w = [(-.43 + i * .0115, .0798, .02 + .055 * math.sin(i * .55) * math.exp(-((i - 16) / 11) ** 2)) for i in range(34)]; g += [B.box(math.dist(a, b) + .004, .003, .006, .0005, 1).obroc('y', -math.atan2(b[2] - a[2], b[0] - a[0])).przesun((a[0] + b[0]) / 2, .0798, (a[2] + b[2]) / 2) for a, b in zip(w, w[1:])]
    g += [B.box(.40, .003, .0035, .0005, 1).przesun(-.24, .0798, z) for z in (-.085, .095)] + [B.box(.09 * k, .003, .010, .001, 1).przesun(.0 + .045 * k, .0798, z) for z, k in ()] + [B.box(.03, .003, .02, .001, 1).przesun(-.79 + i * .042, .0798, -.095) for i in range(5)]; p.dodaj('glowC', B.polacz(g)); p.b += dec
    for x, z in ((-.9, -.21), (-.9, .21), (.5, -.21), (.5, .21)): wstaw(p, sruba(.014, .008), R('x', -PI / 2), T(x, .0745, z))
    p.dodaj('czern', napis('RK-02', .055), R('x', -PI / 2), T(-1.15, .0485, .30), ); p.dodaj('w_czerwony', B.extr(pp(.10, .03, .006), .006, {'bevel': .002}).m(JAZ), T(.45, .050, .55))
    # spód: uszczelka i kratownica żeber
    p.dodaj('rubber', B.extr(pp(2.42, 1.17, .05), .016, {'bevel': .005, 'holes': [{'p': pp(2.36, 1.11, .04)}]}).m(JAZ), T(0, -.052, 0))
    for x in (-1.0, -.6, -.2, .2, .6): p.dodaj('carbon', B.box(.022, .03, 1.08, .005), T(x, -.058, 0))
    for z in (-.3, .3): p.dodaj('carbon', B.box(1.72, .026, .022, .005), T(-.24, -.056, z))
    for x in (-1.15, 0, 1.15):
        for z in (-.55, .55): p.dodaj('carbon', tocz([[.045, -.03], [.075, -.03], [.075, .01], [.045, .01], [.045, -.03]], 20), T(x, -.062, z)); p.dodaj('nickel', tocz([[.045, 0], [.088, 0], [.092, .006], [.080, .012], [.045, .008]], 16), T(x, .043, z))


def slupki(P, *ids, dl=.047):
    """Słupki dystansowe i wkręty w otworach montażowych płytki drukowanej"""
    for id in ids:
        p = P[id]
        for b in p.b:  # punkty lutownicze i szpilki złącza: lekkie stożki
            if b[0] == 'gold' and b[2] == 'cyl': c, w = (b[1].v.max(0) + b[1].v.min(0)) / 2, b[1].v.max(0) - b[1].v.min(0); r, h = w[0] / 2, w[2]; b[1] = tocz([(r, -h / 2), (r * .7, h / 2), (0, h / 2)], 8).m(NAZ).przesun(*c)
        o = [b[1].v.mean(0) for b in p.b if b[0] == 'gold' and b[2] == 'ring']
        for x, y, _ in o: p.dodaj('brass', B.cyl(.020, dl, None, 6).m(NAZ), T(x, y, -.0175 - dl / 2)); p.dodaj('nickel', tocz([[0, 0], [.018, 0], [.018, .008], [.012, .013], [0, .014]], 12).m(NAZ), T(x, y, .021)); p.dodaj('czern', B.polacz([B.box(.022, .004, .002, .0005, 1), B.box(.004, .022, .002, .0005, 1)]), T(x, y, .0352))


def wneka(P):
    slupki(P, 'mozg'); p = P['plyta']; p.usun('carbon'); dz = [{'p': [(a + x, b + y) for a, b in prost(w, h, .04)]} for x, y, w, h in ((-1.0, -.35, .20, .26), (.28, .33, .30, .14), (.93, .40, .20, .12), (-.62, -.44, .5, .07))]
    p.dodaj('carbon', B.extr(prost(2.4, 1.14, .04), .05, {'bevel': .006, 'holes': dz}), T(0, 0, -.07)); p.dodaj('iron', B.box(2.36, 1.10, .01, .002), T(0, 0, -.099))
    for y in (-.18, .10): p.dodaj('czern', B.box(1.9, .010, .004, .001), T(0, y - .02, -.0445))
    p.dodaj('papier', napis('RK-02 A4', .05), T(.72, .47, -.0440)); p.dodaj('w_żółty', B.box(.16, .05, .003, .001), T(-.40, .50, -.0440))
    p = P['wysc']; p.dodaj('stbraz', B.polacz([B.box(.012, .02, .30, .003).przesun(-1.1 + i * .2, s * .566, .1) for i in range(12) for s in (1, -1)])); p.zmien_material('podklad', 'carbon'); p.zmien_material('stbraz', 'carbon')
    p = P['serwo']; p.dodaj('iron', B.polacz([tocz([[.1015, -.012], [.118, -.012], [.118, .012], [.1015, .012], [.1015, -.012]], 22).m(NAX).przesun(x, 0, 0) for x in (-.03, .075)])); p.dodaj('papier', B.box(.05, .10, .002, .0005), T(-.075 + .1, 0, .1005) if False else T(.02, 0, .1012))


from mathutils import Vector


def popraw(P):
    for f, q in ((przedramie, .6), (panel, .5), (nadgarstek, .55), (dlon, .5), (palce, .5), (wneka, .6)): B.JAKOSC = q; f(P)
    B.JAKOSC = 1.0; lzej(P)


def lzej(P, *wiecej):
    """Drobne części mechanizmu z biblioteki: ten sam kształt, mniej boków"""
    B.JAKOSC = .55
    for id, c in P.c.items():
        if 'bryly' not in c.d or not c.d.get('in'): continue
        maly = [q for q in c.d['bryly'] if q['f'] in ('lathe', 'ring', 'cyl', 'tube', 'zwoje', 'sph', 'tor', *wiecej) and not q['mat'].startswith('decal')]
        for q in maly:
            g = B.z_przepisu(q['f'], q['a']).m(np.array(q['m']).reshape(4, 4).T); w = g.v.max(0) - g.v.min(0); s0 = (g.v.max(0) + g.v.min(0)) / 2
            for b in c.b:
                if b[0] == q['mat'] and b[2] == q['f'] and len(b[1].v) > len(g.v) and np.abs((b[1].v.max(0) + b[1].v.min(0)) / 2 - s0).max() < 3e-3 and np.abs(b[1].v.max(0) - b[1].v.min(0) - w).max() < .02: b[1] = g; break
    B.JAKOSC = 1.0
