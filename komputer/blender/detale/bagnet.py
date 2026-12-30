"""Bagnet: głownia ze struzyną, kuty jelec z pierścieniem, rzeźbione okładziny z orzecha, skórzana pochwa z okuciami"""
import math, random
import numpy as np
import bryly as B
from detale._d2 import *

CYFRY = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg', 'A': 'abcefg', 'E': 'adefg', 'H': 'bcefg', 'L': 'def', 'P': 'abefg'}
ODC = {'a': (0, 1, 0), 'b': (.5, .5, 1), 'c': (.5, -.5, 1), 'd': (0, -1, 0), 'e': (-.5, -.5, 1), 'f': (-.5, .5, 1), 'g': (0, 0, 0)}


def bite(txt, h, gr=.12):
    """Numer wybity znakami: wąskie kreski leżące w płaszczyźnie xy (z = 0), środek w zerze"""
    v, f = [], []; w = h * .52; kr = w * 1.55
    for i, zn in enumerate(txt):
        for s in CYFRY.get(zn, ''):
            x, y, pion = ODC[s]; cx = (i - (len(txt) - 1) / 2) * kr + x * w; cy = y * h / 2; a, b = (gr * h / 2, h / 4 + gr * h / 2) if pion else (w / 2, gr * h / 2); k = len(v); v += [(cx - a, cy - b, 0), (cx + a, cy - b, 0), (cx + a, cy + b, 0), (cx - a, cy + b, 0)]; f.append((k, k + 1, k + 2, k + 3))
    return B.Siatka(v, f)


def glownia(P):
    p = P['glownia']; p.b = []; xs = np.r_[-.55, -.545, np.linspace(-.5, -.26, 5), np.linspace(-.24, -.12, 10), np.linspace(-.1, 1.80, 40), np.linspace(1.82, 1.98, 14), np.linspace(2.02, 2.36, 8), np.linspace(2.38, 2.95, 34)]; sek = []; yt = .07
    for x in xs:
        q = max(0, (x - 2.36) / .59); q2 = max(0, (x - 2.18) / .77); g = .24 - .02 * (x + .55) / 2.9; d = -.24 + .04 * (x + .55) / 2.75; top = g - (g - yt) * (1.25 * q - .25 * q * q) - .018 * math.sin(PI * q); bot = d + (yt - d) * (1 - (1 - q2 ** 2.1) ** .62 if q2 < 1 else 1)
        if q >= 1: top = bot = yt
        w = max(1e-4, top - bot); tz = .046 * min(1, (w / .30) ** .6) if q2 > 0 else .046; tz = max(tz, .0004); ric = min(1, max(0, (x + .30) / .10)); sp = tz * (1 - .94 * min(1, q * 2.2)) if q > 0 else tz  # grzbiet przechodzi w pióro
        gb = top - (.018 + .10 * min(1, q * 1.6)) * min(1, w / .3); szl = bot + (w * .46) * ric + (1 - ric) * .012 * (w > .1); t2 = (.0012 + (tz - .006) * (1 - ric))
        k = 0 if x <= -.24 or x >= 1.97 else math.sqrt(max(0, 1 - max(0, (-.12 - x) / .12) ** 2)) if x < -.12 else math.sqrt(max(0, 1 - max(0, (x - 1.82) / .15) ** 2)) if x > 1.82 else 1
        c = .068 + .012 * (x + .2) / 2.1; pol = .052 * k ** .5 + 1e-4; b = [(top, 0), (top, sp - min(.006, sp * .3)), (top - .006 * min(1, w), sp), (gb, tz)]
        # struzyna z ostrą krawędzią i półokrągłym dnem
        cc = min(c, gb - .06) if q == 0 else (gb + szl) / 2; b += [(cc + (pol if q == 0 else (gb - szl) * .3) * a, tz - .026 * k * (1 - a * a) ** .6) for a in (1, .92, .7, .4, 0, -.4, -.7, -.92, -1)]
        b += [(szl, tz)]; b += [(bot + (szl - bot) * u, t2 + (tz - t2) * (u ** 1.12)) for u in (.7, .4, .13)] + [(bot + (szl - bot) * .0, t2 * .4)]
        sek.append([(x, y, z) for y, z in b] + [(x, y, -z) for y, z in reversed(b[1:])])
    n = len(b); m = len(sek[0]); kol = lambda j: min(j, m - 1 - j)
    for mt, g in pasy(sek, lambda i, j: 'alu' if kol(j) >= n - 2 and xs[i] > -.22 else 'steel').items(): p.dodaj(mt, g, T(0, .35, 0), nazwa='glownia')
    for zn in (1, -1):
        M = [] if zn > 0 else [R('y', PI)]; p.dodaj('czern', bite('2741' if zn > 0 else '87', .055), *M, T(-.41, .44, zn * .0464)); st = [(.026 * (1 if i % 2 else .42) * math.cos(i * PI / 5 + PI / 2 + PI / 5), .026 * (1 if i % 2 else .42) * math.sin(i * PI / 5 + PI / 2 + PI / 5)) for i in range(10)]
        p.dodaj('czern', B.Siatka([(a, b, 0) for a, b in st] + [(0, 0, 0)], [(10, i, (i + 1) % 10) for i in range(10)]), *M, T(-.41, .36, zn * .0464)); p.dodaj('czern', B.ring(.044, .040, .001).m(NAZ), T(-.41, .36, zn * .0462))


def okladzina(x0, x1, hy, z0, z1, rowki, sr):
    """Okładzina z orzecha: wypukła, z poprzecznymi rowkami pod palce. sr: miejsca bez rowków (x, promień)"""
    xs = np.linspace(x0, x1, 200); sek = []; r = .12
    for x in xs:
        d = min(x - x0, x1 - x); e = r - d if d < r else 0; h = hy - (r - math.sqrt(max(0, r * r - e * e))) * .8 if e else hy; h -= .014 * (.5 - .5 * math.cos((x - x0) / (x1 - x0) * 2 * PI)) ; kon = math.sqrt(max(0, 1 - max(0, (.055 - d) / .055) ** 2)); o = [(x, -h, z0), (x, -h, z0 + .02)]
        for j in range(25):
            u = -1 + 2 * j / 24; y = h * math.sin(u * PI / 2) * (1 if abs(u) < 1 else 1); k = 1 - abs(y / h) ** 3.2; z = z0 + .02 + (z1 - z0 - .02) * (k * .55 + .45 * math.sqrt(max(0, 1 - (y / h) ** 2))) * (.45 + .55 * kon)
            for a, b in ((rowki, 1),):
                f = (x - x0) / a; g = abs((f % 1) - .5) * a; mas = min([1] + [max(0, min(1, (math.hypot(x - cx, y * .8) - cr) / .035)) for cx, cr in sr]) * (1 if .12 < x - x0 and x1 - x > .12 else 0); z -= .026 * mas * max(0, 1 - (g / .020) ** 2) ** .7 * max(0, 1 - (abs(y) / (h * .93)) ** 6)
            o.append((x, y, z))
        o += [(x, h, z0 + .02), (x, h, z0)]; sek.append(o)
    return loft(sek)


def okladki(P):
    p = P['okladka']; p.b = []; X0, X1 = -.843, .993; g = okladzina(X0, X1, .408, -.10, .1125, .118, [(-.72, .115), (.70, .20)]); wn = B.extr(prost(1.56, .60, .08), .22, {'bevel': .01}).przesun(.06, 0, -.10 - .035); otw = B.polacz([B.cyl(.052, .5, None, 20).m(NAZ).przesun(x, 0, 0) for x in (-.72, .70)]); p.dodaj('walnut', wytnij(wytnij(g, wn), otw, faza=0)) if False else p.dodaj('walnut', wytnij(g, wn))
    p.dodaj('oak', B.extr(prost(1.555, .595, .08), .006, {'bevel': .001}).przesun(.06, 0, -.0285))
    for x in (-.72, .70): p.dodaj('brass', B.lathe([[.055, -.02], [.055, .004], [.088, .010], [.104, .006], [.110, -.004], [.110, -.03]]).m(NAZ), T(x, 0, .1125)); p.dodaj('brass', B.ring(.095, .05, .10).m(NAZ), T(x, 0, -.055))
    pl = B.extr(prost(.44, .215, .05), .02, {'bevel': .005}); p.dodaj('brass', pl, T(.70, 0, .106)); p.dodaj('brass', B.przeciagnij([(a, b, 0) for a, b in prost(.405, .18, .04)] + [(.2025, .05, 0)], B.kolo(.0035, 6), True), T(.70, 0, .1165))
    for x, t in ((.558, '27'), (.842, '41')): p.dodaj('czern', bite(t, .06), T(x, 0, .1165))
    for x in (.505, .895):
        for y in (-.075, .075): p.dodaj('steel', nit(.009), T(x, y, .115))
    p = P['rekojesc']; p.b = []; g = okladzina(X0, X1, .408, .15, .345, .118, [(-.72, .115), (.70, .115)]).obroc('x', PI).przesun(-1.7, .35, 0); p.dodaj('walnut', g)
    for x in (-2.42, -1.0):
        p.dodaj('brass', B.lathe([[0, 0], [.105, 0], [.105, .012], [.095, .022], [.082, .024], [.078, .018], [0, .018]]).m(R('x', -PI / 2)), T(x, .35, -.335)); p.dodaj('steel', B.lathe([[0, 0], [.07, 0], [.07, .014], [.055, .024], [0, .026]]).m(R('x', -PI / 2)), T(x, .35, -.350)); p.dodaj('czern', B.box(.016, .13, .004, .001), T(x, .35, -.3745))
    # rama trzpienia: jedna sztuka z wycięciami na przycisk i rygiel
    ram = B.extr(prost(1.865, .812, .06), .30, {'bevel': .012, 'holes': [{'p': prost(1.735, .66, .05)}]}).przesun(-1.6275, .35, .02); ram = wytnij(ram, B.cyl(.118, .3).przesun(-2.36, .72, .06), B.box(.2, .24, .19, .02).przesun(-2.55, .245, .06), faza=0); p.dodaj('iron', ram)
    dz = [{'p': [(x + a, y + b) for a, b in prost(w, h, .035)]} for x, y, w, h in ((.13, .215, .52, .085), (-.17, -.10, .17, .22), (.62, -.20, .30, .09), (.80, .22, .12, .10))]; dz += [{'c': [x, y, .03]} for x, y in ((-.30, .22), (-.42, -.02), (.40, -.24))]
    p.dodaj('steel', B.extr(prost(1.75, .70, .05), .05, {'bevel': .006, 'holes': dz}), T(-1.6275, .35, -.115)); p.dodaj('oak', B.extr(prost(1.75, .70, .05), .02, {'bevel': .002}), T(-1.6275, .35, -.148))
    for x, y in ((-2.42, .07), (-2.42, .63), (-.83, .07), (-.83, .63)): p.dodaj('iron', nit(.03, .014), T(x, y, -.0905))
    p.dodaj('czern', bite('2741', .05), T(-1.95, .055, -.0895))
    # głowica z wycięciem T na wspornik lufy
    ob = B._lagodnie([(-2.553, -.075), (-2.553, .775), (-2.66, .805), (-2.82, .80), (-2.915, .755), (-2.945, .68), (-2.945, .30), (-2.95, .08), (-2.93, -.04), (-2.87, -.10), (-2.76, -.105), (-2.66, -.09)], .06); g = B.extr(ob[::-1], .60, {'bevel': .05}); g = wytnij(g, B.box(.5, .14, .13, .004).przesun(-2.80, .77, 0), B.box(.5, .075, .26, .004).przesun(-2.80, .665, 0), B.cyl(.060, .2).m(NAZ).przesun(-2.75, .28, .31), faza=.006, seg=1); p.dodaj('iron', g)
    for zn in (1, -1):
        M = [] if zn > 0 else [R('y', PI)]
        p.dodaj('steel', B.lathe([[0, 0], [.098, 0], [.098, .012], [.088, .016], [.086, .008], [.076, .008], [.074, .030], [.06, .038], [0, .034]]).m(NAZ), *M, T(-2.75, .48, zn * .298)); p.dodaj('steel', B.lathe([[0, 0], [.05, 0], [.052, .006], [.03, .012], [0, .013]]).m(NAZ), *M, T(-2.75, .08, zn * .299))
        p.dodaj('czern', bite('A7' if zn > 0 else '12', .06), *M, T(-2.66, .28 if zn < 0 else .20, zn * .3005) if zn < 0 else T(-2.64, .20, .3005))
    p.dodaj('steel', B.lathe([[0, 0], [.055, 0], [.057, .01], [.048, .022], [0, .024]]).m(NAZ), T(-2.75, .28, .235)); p.dodaj('czern', B.box(.085, .012, .004, .001).obroc('z', .5), T(-2.75, .28, .2595))


def jelec(P):
    p = P['jelec']; p.b = []; cy = 1.12 - .42; r0, r1 = .315, .170; k = math.sqrt(max(0, r0 ** 2 - .16 ** 2)); a0 = math.asin(.16 / r0); ob = [(r0 * math.sin(PI - a0 - (2 * PI - 2 * a0) * i / 44), cy + r0 * math.cos(PI - a0 - (2 * PI - 2 * a0) * i / 44)) for i in range(45)]
    lew = [(-.165, .33), (-.205, .24), (-.212, .05), (-.212, -.25), (-.19, -.36), (-.13, -.45), (-.075, -.505)]; ob = [(x, y) for x, y in ob] + lew + [(-x, y) for x, y in reversed(lew)]
    g = B.extr(B._lagodnie(ob, .05), .155, {'bevel': .028, 'holes': [{'c': [0, cy, r1]}]}); O = R('y', -PI / 2); M = T(-.622, .42, 0); p.dodaj('iron', g, O, M)
    p.dodaj('steel', B.lathe([[r1 - .003, -.082], [r1 + .022, -.084], [r1 + .022, -.078], [r1 - .001, .06], [r1 + .022, .078], [r1 + .022, .084], [r1 - .003, .082], [r1 - .010, .07], [r1 - .010, -.07], [r1 - .003, -.082]]).m(NAX), T(-.622, 1.12, 0))
    # ramię dolne zakończone kulą
    L = B.krzywa([(-.622, -.02, 0), (-.622, -.10, 0), (-.615, -.155, 0), (-.592, -.20, 0)], False, .012); p.dodaj('iron', B.przeciagnij(L, elipsa(.075, .075, 3, 24), skala=lambda t: 1 - .42 * t)); p.dodaj('iron', B.sph(.066), T(-.585, -.222, 0)); p.dodaj('iron', B.tor(.048, .012).m(R('x', PI / 2)), R('z', .35), T(-.598, -.172, 0))
    for zn in (1, -1):
        for y in (.19, .53): p.dodaj('steel', B.lathe([[0, 0], [.043, 0], [.043, .006], [.03, .014], [0, .016]]).m(NAZ), *([] if zn > 0 else [R('y', PI)]), T(-.622, y, zn * .211))
        p.dodaj('czern', bite('1916' if zn > 0 else '2741', .062), *([] if zn > 0 else [R('y', PI)]), R('z', PI / 2), T(-.622, .36, zn * .2125))
    p.dodaj('leather', B.extr(prost(.20, .56, .06), .018, {'bevel': .005, 'holes': [{'p': prost(.088, .47, .02)}]}).m(O), T(-.535, .35, 0))
    p.dodaj('steel', B.extr(prost(.26, .62, .07), .014, {'bevel': .004, 'holes': [{'p': prost(.10, .49, .02)}]}).m(O), T(-.548, .35, 0))


def pochwa(P):
    r = random.Random(4); p = P['pochwa']; p.b = []; C = (-.75, -.10); hy = lambda x: .300 - .075 * max(0, (x + 1.1) / 3.7) ** 1.5; hz = lambda x: .142 - .035 * (x + 1.1) / 3.7
    def sk(x, k=0, dy=0): return [(x, C[0] + dy + (hy(x) + k) * a, C[1] + (hz(x) + k) * b) for a, b in elipsa(1, 1, 2.5, 72)]
    # skóra: przetłoczenie wzdłuż szwu i lekko nierówna powierzchnia
    sek = []
    for x in np.linspace(-.90, 2.30, 90):
        s = []
        for _, y, z in sk(x):
            dy = y - (-.75 + hy(x) * .70); f = -.010 * math.exp(-(dy / .012) ** 2) + .006 * math.exp(-((abs(dy) - .035) / .014) ** 2) if z > -.05 else 0; f -= .007 * math.exp(-((y - (-.75 - hy(x) * .62)) / .010) ** 2) if z > -.05 else 0; f += .004 * (float(B.szum([[x * 3, y * 4, z * 4]], 1)[0]) - .5); s.append((x, y, z + f))
        sek.append(s)
    p.dodaj('leather', loft(sek)); st = B.przeciagnij(np.array([(-.040, 0, -.008), (-.034, 0, .002), (-.015, 0, .0065), (.015, 0, .0065), (.034, 0, .002), (.040, 0, -.008)]), B.kolo(.0085, 7)).obroc('z', .10)
    zf = lambda x, y: C[1] + hz(x) * max(0, 1 - (abs(y - C[0]) / hy(x)) ** 2.5) ** .4
    for i in range(31): x = -.79 + i * .0985; y = -.75 + hy(x) * .70; p.dodaj('rope', st, R('x', -.55), T(x, y, zf(x, y) - .005)) if x < 2.24 else None
    # gardziel: stalowe okucie z otworem i guzikiem żabki
    kol = lambda l, dy=0: loft([sk(x, k, dy) for x, k in l]); g = kol([(-1.235, .012), (-1.228, .030), (-1.21, .034), (-1.195, .028), (-1.185, .022), (-.835, .020), (-.825, .015)]); ot = loft([[(x, C[0] + .262 * a, C[1] + .068 * b) for a, b in elipsa(1, 1, 5, 40)] for x in (-1.30, -1.0)]); p.dodaj('iron', wytnij(g, ot, faza=.005, seg=1)); p.dodaj('czern', loft([[(x, C[0] + .263 * a, C[1] + .069 * b) for a, b in elipsa(1, 1, 5, 40)] for x in (-1.005, -1.0)]))
    for s in (1, -1): p.dodaj('blued', B.flat([(-1.215, -.55, 0), (-1.12, -.55, 0), (-1.02, -.55, 0)], .07, .05, .008), T(0, -.2 if s > 0 else 0, 0) if False else T(0, -.20, C[1] + s * .060))
    p.dodaj('steel', B.lathe([[0, 0], [.045, 0], [.045, .03], [.032, .04], [.032, .07], [.060, .085], [.066, .10], [.05, .118], [0, .124]]).m(NAZ), T(-1.035, -.80, .058))
    for y in (-.62, -.98): p.dodaj('steel', nit(.022, .012), T(-.875, y, zf(-.875, y) + .018))
    # okucie dolne z kulą
    s = [(2.215, .002), (2.22, .016), (2.24, .018), (2.255, .012)]; q = [sk(x, k) for x, k in s]
    for i in range(16): u = i / 15; x = 2.27 + .40 * u; w = (1 - u ** 2.6) ** .62 * .86 + .14 if u < 1 else .14; q.append([(x, C[0] + (hy(2.25) + .012) * a * w, C[1] + (hz(2.25) + .012) * b * (.3 + .7 * w)) for a, b in elipsa(1, 1, 2.4, 72)])
    p.dodaj('iron', loft(q)); p.dodaj('iron', B.sph(.074), T(2.725, C[0], C[1])); p.dodaj('iron', B.tor(.034, .012).m(R('y', PI / 2)), T(2.672, C[0], C[1])); p.dodaj('steel', nit(.02, .012), T(2.30, -.62, zf(2.25, -.62) + .004)); p.dodaj('steel', nit(.02, .012), T(2.30, -.88, zf(2.25, -.88) + .004))
    # kółko i ucho
    p.dodaj('steel', B.tor(.165, .022), R('x', .25), T(-1.02, -.262, -.115)); p.dodaj('iron', B.extr([(-.07, -.05), (.07, -.05), (.07, .0), (.045, .055), (-.045, .055), (-.07, 0)], .05, {'bevel': .01, 'holes': [{'c': [0, .012, .026]}]}), R('y', PI / 2), T(-1.02, -.405 - .0, -.11))
    # żabka z tkanej taśmy: obejma na pochwie i szlufka na pas
    obw = lambda k, n=64: [(C[0] + (hy(-1) + k) * a, C[1] + (hz(-1) + k) * b) for a, b in elipsa(1, 1, 2.5, n)]
    def tasma(x0, x1, k, gr): w = x1 - x0; pr = [(x0, 0), (x0, gr * .8), (x0 + .01, gr)] + [(x0 + w * (i + .5) / 11, gr * (1.0 if i % 2 else 1.16)) for i in range(11)] + [(x1 - .01, gr), (x1, gr * .8), (x1, 0)]; return loft([[(a, *q) for a, h in pr for q in [obw(k + h)[i % 64]]] for i in range(65)], (0, 0))
    p.dodaj('cloth', tasma(-1.165, -.985 + .06, .020, .016))
    pt = [(-.94, -.262), (-.60, -.268), (-.34, -.262), (-.16, -.285), (-.115, -.315), (-.15, -.345), (-.34, -.335), (-.60, -.315), (-.80, -.305), (-.93, -.29)]; L = B.krzywa([(0, a, b) for a, b in pt], False, .02); n = len(L); t = np.gradient(L, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; N = np.stack([t[:, 0] * 0, -t[:, 2], t[:, 1]], 1); pr = [(-.13, -.006), (-.13, .006)] + [(-.12 + .24 * i / 10, .008 if i % 2 else .0105) for i in range(11)] + [(.13, .006), (.13, -.006), (0, -.009)]
    p.dodaj('cloth', loft([[(-1.04 + a, L[i][1] + N[i][1] * b, L[i][2] + N[i][2] * b) for a, b in pr] for i in range(n)]))
    for x in (-1.13, -.95):
        for y in (-.62, -.86): p.dodaj('copper', nit(.024, .014), R('x', PI), T(x, y, -.318))
    q = B.przeciagnij(np.array([(-.016, 0, -.004), (-.010, 0, .004), (.010, 0, .004), (.016, 0, -.004)]), B.kolo(.0045, 5))
    for i in range(9): p.dodaj('rope', q, R('x', PI), T(-1.14 + i * .025, -.70, -.327)); p.dodaj('rope', q, R('x', PI), T(-1.14 + i * .025, -.78, -.323))


def mechanizm(P):
    p = P['dno']; n = [q[1].v.mean(0) for q in p.b]; p.b = []
    for q in n: p.dodaj('iron', nit(.024, .014), T(q[0], q[1] + .0, -.031))
    # trzpień
    p = P['trzpien']; p.b = []; ob = B._lagodnie([(-.5, -.06), (-.47, -.088), (.30, -.10), (.36, -.10), (.36, -.085), (.5, -.085), (.5, .085), (.36, .085), (.36, .10), (.30, .10), (-.47, .088), (-.5, .06)], .025); p.dodaj('steel', B.extr(ob, .095, {'bevel': .01, 'holes': [{'c': [.34, 0, .046]}, {'c': [-.44, 0, .058]}, {'p': [(a + .08, b) for a, b in prost(.20, .06, .029)]}]}))
    p.dodaj('brass', B.lathe([[0, -.08], [.046, -.08], [.046, .05], [.062, .054], [.060, .068], [.03, .080], [0, .082]]).m(NAZ), T(.34, 0, 0)); p.dodaj('czern', bite('2741', .055), T(-.20, 0, .0478))
    for i in range(26): p.dodaj('steel', B.box(.004, .165, .003, .0008).obroc('z', .4), T(-.33 + .0 * i + i * .0, 0, 0)) if False else None
    # listwa nitów jelca
    p = P['klin']; p.b = []; p.dodaj('iron', B.extr(prost(.16, .52, .05), .08, {'bevel': .014, 'holes': [{'c': [0, 0, .035]}]}))
    for y in (-.16, .16): p.dodaj('steel', B.lathe([[0, -.02], [.066, -.02], [.066, -.006], [.058, .002], [.050, .002], [.050, .012], [.044, .034], [.026, .05], [0, .055]]).m(NAZ), T(0, y, .046)); p.dodaj('steel', B.cyl(.045, .11).m(NAZ), T(0, y, 0))
    p.dodaj('czern', bite('27', .04), T(0, .075, .0402)); p.dodaj('czern', B.cyl(.034, .004).m(NAZ), T(0, 0, -.02))
    # nity trzpienia
    p = P['nit']; p.usun('steel', 'cyl'); p.usun('brass', 'ring'); p.dodaj('brass', B.lathe([[.054, -.065], [.087, -.065], [.087, -.028], [.080, -.016], [.054, -.016]]).m(NAZ)); p.dodaj('brass', B.lathe([[.060, -.07], [.108, -.07], [.108, -.03], [.100, -.018], [.070, -.018], [.060, -.028]]).m(NAZ), T(.44, 0, 0)); p.dodaj('steel', B.lathe([[0, -.11], [.06, -.11], [.06, .085], [.076, .090], [.078, .100], [.062, .116], [.03, .124], [0, .125]]).m(NAZ), T(.44, 0, 0)); p.dodaj('czern', B.cyl(.010, .003).m(NAZ), T(.44, 0, .1255))
    # przycisk zatrzasku: moletowany bok i wklęsłe czoło
    p = P['przycisk']; p.b = []; p.dodaj('steel', radelko(.0995, .066, 40, .005, True, 2), T(0, -.008, 0)); p.dodaj('steel', B.lathe([[0, .031], [.02, .031], [.075, .040], [.086, .044], [.0945, .036], [.0945, .024], [0, .024]])); p.dodaj('steel', B.lathe([[0, -.18], [.044, -.18], [.05, -.17], [.05, -.08], [.062, -.074], [.062, -.05], [.094, -.048], [.094, -.04], [0, -.04]]))
    p = P['spr']; 
    # rygiel
    p = P['rygiel']; p.b = []; ob = B._lagodnie([(-.24, -.05), (.10, -.05), (.10, .05), (-.155, .05), (-.185, .035)], .012); p.dodaj('steel', wytnij(B.extr(ob, .16, {'bevel': .008}), B.box(.10, .03, .3, .004).przesun(-.01, .055, 0), B.cyl(.040, .4).przesun(0, 0, 0), faza=.003, seg=1)); p.dodaj('steel', B.lathe([[0, -.21], [.028, -.21], [.035, -.20], [.035, .085], [.028, .09], [0, .09]])); p.dodaj('steel', B.thread(.034, .041, .022, .10).m(R('z', PI / 2)), T(0, -.155, 0))
    p.dodaj('steel', B.lathe([[0, 0], [.018, 0], [.018, .006], [.010, .012], [0, .013]]).m(NAZ), T(-.11, 0, .079)); p.dodaj('czern', bite('3', .04), T(.066, 0, .0802))
    # nakrętka okrągła z wycięciami na klucz
    p = P['nakr']; p.b = []; z = [(.0935 * r * math.cos(a), .0935 * r * math.sin(a)) for i in range(4) for d, r in ((-.7, 1), (-.45, 1), (-.2, 1), (-.16, .80), (.16, .80), (.2, 1), (.45, 1)) for a in [i * PI / 2 + PI / 4 + d]]; g = B.extr(z, .085, {'bevel': .008, 'holes': [{'c': [0, 0, .042]}]}).m(R('x', -PI / 2)); p.dodaj('brass', g); p.dodaj('steel', B.lathe([[.05, .046], [.108, .046], [.112, .053], [.108, .064], [.05, .064], [.05, .046]]))
    # odpływ: obejmy i lut
    p = P['kanal']
    for x, y, z in ((-.15, .008, -.008), (.16, .014, -.005)): p.dodaj('steel', B.lathe([[.0355, -.02], [.042, -.02], [.042, .02], [.0355, .02], [.0355, -.02]]).m(NAX), T(x, y, z)); p.dodaj('steel', B.box(.04, .07, .010, .003), T(x, y - .062, z - .015)); wstaw(p, imbus(.015, .010), T(x, y - .075, z - .011))


def popraw(P): glownia(P); okladki(P); jelec(P); pochwa(P); mechanizm(P)
