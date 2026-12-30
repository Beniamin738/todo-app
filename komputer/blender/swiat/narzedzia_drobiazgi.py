"""Drobiazgi na blat i półki. Środek podstawy w zerze, leżą na y=0"""
from narzedzia_wspolne import *


def _srubka(m, rng, p, dl=.3, r=.028, mat='steel', lezy=True, typ=None, kier=None):
    """Mała śruba: łeb, gwint; leży na boku pod losowym kątem"""
    k = Model().d(mat, lathe([[0, 0], [r * 1.9, 0], [r * 1.9, r * .9], [r * 1.3, r * 1.5], [0, r * 1.6]], 8, .004)).d('czern', box(r * 2.6, r * .3, r * .4, .001), T(0, r * 1.55, 0)); n = 5; g = [[0, -dl]] + [q for i in range(n) for q in ([r * .8, -dl + (i + .1) * dl * .8 / n], [r * 1.1, -dl + (i + .55) * dl * .8 / n])] + [[r * .9, -dl * .18], [r * .9, 0], [0, 0]]; k.d(mat, lathe(g, 8, 0))
    a = rng.random() * 360; m.wez(k, *( [R('z', 90 + (kier if kier is not None else 4)), R('y', a), T(p[0], p[1] + r * 1.3, p[2])] if lezy else [T(*p)]))


def _nakretka(m, p, r=.06, mat='brass', kat=0): k = [(r * math.cos(i / 6 * PI2), r * math.sin(i / 6 * PI2)) for i in range(6)]; m.d(mat, extr(k, r * .8, {'bevel': .006, 'holes': [{'p': [(r * .5 * math.cos(i / 10 * PI2), r * .5 * math.sin(i / 10 * PI2)) for i in range(10)]}]}), R('x', -90), R('y', kat), T(p[0], p[1] + r * .4, p[2]))


def tacka():
    m = Model(); rng = np.random.default_rng(3); w, d, h = 4.2, 2.7, .34; O = lambda a, r=.3: B._lagodnie([(-w / 2 + a, -d / 2 + a), (w / 2 - a, -d / 2 + a), (w / 2 - a, d / 2 - a), (-w / 2 + a, d / 2 - a)], max(.03, r - a)); P = [(0.0, h), (-.05, h + .02), (-.075, h - .02), (-.05, h - .05), (0, h - .025), (.05, .05), (.08, .0)]; pr = [(-.0, h), (.06, .03), (.1, .0)]
    pr = [(-.03, h + .015), (-.075, h), (-.075, h - .045), (-.03, h - .055), (0, h - .02), (.05, .045), (.075, .012), (.12, .0)]; wn = [(-.03, h + .015), (.022, h - .01), (.068, .06), (.095, .032), (.14, .022)]; v, f, n = [], [], len(O(0))
    ob = [(a, y) for a, y in reversed(pr)] + wn[1:]
    for a, y in ob: v += [(x, y, -z) for x, z in O(a)]
    for i in range(len(ob) - 1): f += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    f += [tuple(reversed(range(n))), tuple(range((len(ob) - 1) * n, len(ob) * n))]; g = napraw(B.Siatka(v, f)); g = S(g.v, g.f, None, 40); q = srodki(g); g.mf = ['stmos' if a > .74 else 'blacha' for a in B.szum(q, 1.9) * .6 + B.szum(q, 8) * .4]; m.d('blacha', g)
    for x, z, a, b in ((1.02, 0, .03, d - .34), (1.5, -.3, .93, .03)): m.d('blacha', box(a, .2, b, .008), T(x, .12, z))
    for i in range(9): _srubka(m, rng, (1.28 + .5 * rng.random(), .025 + .03 * (i % 2), -1.05 + .55 * rng.random()), .2 + .1 * rng.random(), .024, ['steel', 'brass'][i % 3 == 0])
    for i in range(6): _nakretka(m, (1.2 + .6 * rng.random(), .025, .0 + .9 * rng.random()), .05 + .02 * (i % 2), ['brass', 'steel'][i % 2], i * 23)
    for i in range(4): m.d('nickel', ring(.07, .035, .012), T(1.2 + .16 * i, .03 + .004 * i, .75 - .12 * i))
    m.d('steel', coil(.045, .009, .3, 7), R('z', 90), R('y', 30), T(1.5, .075, .25)); m.d('brass', B.cog(18, .018, .04, {'spokes': 0}), R('x', -90), T(1.35, .045, .95)); return m


def pudelko():
    m = Model(); rng = np.random.default_rng(6); w, d, h = 1.3, .9, .42; m.d('n_karton', B.shell(w, h, d, .025, 't', .01), T(0, h / 2, 0)); m.d('n_karton', gnij(zageszcz(B.shell(w + .05, .2, d + .05, .022, 'd', .01), .4), lambda x, y, z: (x, y + .02 * x * z, z)), R('x', -14), T(.12, .11, -.93)); m.d('papier', box(.8, .24, .006, .001), T(0, .21, d / 2 + .002)); m.d('czern', napis('WKRĘTY M4', .075, .003), T(0, .24, d / 2 + .005)); m.d('w_czerwony', napis('100 szt.', .05, .003), T(0, .15, d / 2 + .005))
    for i in range(52): _srubka(m, rng, ((rng.random() - .5) * .95, .16 + .16 * (i / 52) + .05 * rng.random(), (rng.random() - .5) * .55), .26, .026, 'steel' if i % 6 else 'brass', True, None, rng.normal(0, 22))
    m.d('steel', box(w - .08, .16, d - .08, .01), T(0, .1, 0)); [_srubka(m, rng, (x, 0, z), .26, .026) for x, z in ((.85, .2), (.95, .5), (.3, .75))]; return m


def puszka(kol, otwarta):
    m = Model(); rng = np.random.default_rng(len(kol)); r, h = .52, 1.15; g = lathe([[0, .02], [r - .03, .02], [r - .02, 0], [r + .012, .0], [r + .016, .025], [r, .05], [r, .34], [r + .008, .35], [r, .36], [r, h - .06], [r + .012, h - .045], [r + .016, h - .015], [r, h], [r - .09, h], [r - .09, h - .05], [r - .03, h - .05]] + ([[r - .02, .85], [0, .85]] if otwarta else [[0, h - .05]]), 44, .006); m.d('blacha', S(g.v, g.f, None, 32)); w = B.walek(r + .004, .66, -2.6, 5.2); m.d('papier', S(w.v, w.f, None, 60), T(0, .7, 0)); w = B.walek(r + .007, .2, -2.6, 5.2); m.d(kol, S(w.v, w.f, None, 60), T(0, .55, 0)); wal_ = lambda t, wys, mt, y: m.d(mt, gnij(napis(t, wys, .004), lambda x, a, z: ((r + .009 + z) * math.sin(x / r), a, (r + .009 + z) * math.cos(x / r))), T(0, y, 0)); wal_('EMALIA', .15, 'czern', .87); wal_('do metalu i drewna', .045, 'czern', .74); wal_('0,8 l', .07, 'cream', .55)
    uch = [((r + .03) * math.cos(a), h - .2 - (.42 if otwarta else .5) * math.sin(a) * 1.0, (r + .03) * math.sin(a)) for a in np.linspace(0, math.pi, 13)]; m.d('steel', przewod(uch, .014, .1, 6)); [m.d('steel', lathe([[0, 0], [.05, 0], [.04, .03], [0, .035]], 12), R('z', -90 * s), T(s * r, h - .2, 0)) for s in (-1, 1)]
    if otwarta: m.d(kol, lathe([[0, 0], [r - .025, 0], [r - .025, .012], [0, .008]][::1], 36, 0), T(0, .86, 0))
    else: m.d('blacha', lathe([[0, 0], [r - .1, 0], [r - .095, .045], [r - .13, .05], [r - .15, .015], [0, .012]], 40, .008), T(0, h - .035, 0))
    for i in range(9):  # zacieki
        a = rng.random() * PI2; l = .06 + .3 * rng.random() ** 2; P = [((r - .05) * math.sin(a), h + .004, (r - .05) * math.cos(a)), ((r + .004) * math.sin(a), h - .005, (r + .004) * math.cos(a)), ((r + .016) * math.sin(a), h - .05, (r + .016) * math.cos(a)), ((r + .006) * math.sin(a + .01), h - .08 - l, (r + .006) * math.cos(a + .01))]; g = przeciagnij(krzywa(P, krok=.05), kolo(1, 7), False, lambda t: .018 + .012 * t if t < .97 else .012); m.d(kol, S(g.v, g.f, None, 80))
    t = np.linspace(0, PI2, 40, endpoint=False); m.d(kol, extr([((r - .045 + .025 * math.sin(a * 5) * math.sin(a * 2 + 1)) * math.cos(a), (r - .045 + .025 * math.sin(a * 5) * math.sin(a * 2 + 1)) * math.sin(a)) for a in t], .008, {'bevel': .002, 'holes': [{'c': [0, 0, r - .088]}]}), R('x', -90), T(0, h + .002, 0)); return m


def szmatka():
    g = tkanina(3.0, 2.6, 48, [kulka(.24, .2, .5, 2).przesun(.3, .16, .1), kulka(.5, .12, .16, 2).przesun(-.5, .1, -.3)], 60, .75, .5, .014, .12, .9, 7); m = Model().d('n_flanela', g); m.d('cream', przeciagnij(np.array(g.rab + g.rab[:1]), kolo(.013, 4), True)); q = srodki(g); g.mf = ['coffee' if a > .73 else 'n_flanela' for a in B.szum(q, 1.6, 5) * .55 + B.szum(q, 6, 2) * .45]; return m


def olowek():
    m = Model(); L = 1.72; n = 48; hx = lambda r: [(lambda a: (min(r * 1.06, r * .92 / max(math.cos(((a + math.pi / 6) % (math.pi / 3)) - math.pi / 6), .1)) * math.cos(a), min(r * 1.06, r * .92 / max(math.cos(((a + math.pi / 6) % (math.pi / 3)) - math.pi / 6), .1)) * math.sin(a)))(i / n * PI2) for i in range(n)]; r = .037
    v = [(x, y, z) for x, y in ((0, .0),) for z in ()]; x0, x1 = .2, 1.5; q = hx(r); st = [x0 + .022 * abs(math.cos(math.atan2(b, a) * 3)) for a, b in q]; V = [(s, a, b) for s, (a, b) in zip(st, q)] + [(x1, a, b) for a, b in q]; g = napraw(B.Siatka(V, [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))])); g = S(g.v, g.f, None, 25); m.d('w_żółty', g)
    m.d('cream', lathe([[.012, .055], [.0405, .225], [0, .225]], 24, 0), R('z', -90)); m.d('carbon', lathe([[0, 0], [.004, .004], [.0125, .057], [0, .06]], 14, .002), R('z', -90)); m.d('brass', lathe([[0, 0], [.04, 0], [.042, .01], [.036, .03], [.042, .05], [.036, .07], [.042, .09], [.036, .11], [.041, .13], [.041, .16], [0, .16]], 20, .004), R('z', -90), T(x1 - .02, 0, 0)); m.d('pink', gnij(lathe([[0, 0], [.036, 0], [.036, .08], [.026, .1], [0, .104]], 18, .01), lambda x, y, z: (x, y - .03 * max(0, y - .05) * 10 * max(0, x) * 8, z)), R('z', -90), T(x1 + .135, 0, 0)); m.d('czern', napis('HB 2', .03, .002), T(1.3, 0, .0345)); return m.m(R('x', 30), T(-L / 2, .037, 0))


def notes():
    m = Model(); rng = np.random.default_rng(4); w, d = 1.15, 1.7; n = 18
    def kart(s, y0, th):  # stos kartek wygięty przy grzbiecie
        x = np.linspace(0, 1, n); top = lambda t: y0 + th * (1 - math.exp(-t * 9)) * (1 - .12 * t) + .06 * math.sin(math.pi * min(1, t * 1.6)) ** 2 * (1 - t); O = [(s * w * (t + .02), .03) for t in x] + [(s * w * (t + .02) - s * .012 * (1 - k / 5) * 0, .03 + (top(t) - .03)) for k, t in enumerate(x[::-1])]; g = extr(O if s > 0 else O[::-1], d - .05, {'bevel': .002, 'crease': .6}); return g, top
    for s, th in ((1, .1), (-1, .16)):
        g, top = kart(s, .03, th); m.d('papier', g)
        for i in range(13):  # linie i odręczne pismo
            z = -d / 2 + .2 + i * .108; m.d('board', S(*(lambda k: (k.v, k.f))(przeciagnij([(s * w * t, top(t - .02) + .0025, z) for t in np.linspace(.1, .97, 9)], [(.0018, 0), (0, .001), (-.0018, 0)])), None, 80))
            if (s < 0 and i < 11) or (s > 0 and i < 6):
                t = .14 + .02 * rng.random(); kon = .6 + .32 * rng.random()
                while t < kon:
                    dl = .05 + .1 * rng.random(); k = int(dl / .008); P = []
                    for j in range(k): u = t + j * .008; P.append((s * w * u if s > 0 else -w * (1.1 - u), 0, z - .015 - .026 * abs(math.sin(j * 1.9 + rng.random())) * (1 + (rng.random() < .15)))); P[-1] = (P[-1][0], top(abs(P[-1][0]) / w - .02) + .005, P[-1][2])
                    if len(P) > 2: m.d('blue', S(*(lambda k: (k.v, k.f))(przeciagnij(P, [(.0035, 0), (0, .0015), (-.0035, 0)])), None, 80))
                    t += dl + .025
    m.d('leather', box(w * 2 + .16, .03, d + .08, .012), T(0, .015, 0)); m.d('w_czerwony', gnij(zageszcz(box(.05, .006, 1.2, .001), .15), lambda x, y, z: (x + .06 * math.sin(z * 2.4), y + (.0 if z < .35 else -.13 * (z - .35)), z)), T(.12, .125, .55)); [m.d('nickel', tor(.075, .01), R('y', 90), R('y', 90), T(0, .075, -d / 2 + .15 + i * .2)) for i in range(8)]; m.d('red', box(.4, .004, .004, .001), R('y', 8), T(-.6, .195, -.33)); return m


def filizanka():
    m = Model(); g = lathe([[0, .06], [.2, .06], [.21, .02], [.235, .02], [.245, .07], [.34, .2], [.4, .4], [.42, .62], [.425, .635], [.41, .64], [.385, .6], [.36, .4], [.3, .22], [.15, .12], [0, .12]], 44, .012); m.d('ceramic', S(g.v, g.f, None, 60), T(0, .06, 0)); g = przeciagnij(krzywa([(.375, .52, 0), (.5, .6, 0), (.61, .53, 0), (.6, .38, 0), (.48, .26, 0), (.345, .24, 0)], krok=.05), [(a * .045, b * .024) for a, b in przekroj(2, 2, 2.2, 12)]); m.d('ceramic', S(g.v, g.f, None, 80), T(0, .06, 0)); m.d('coffee', lathe([[0, 0], [.375, 0], [.38, .008], [.3, .002], [0, .002]][:4] + [[0, .002]], 36, 0), T(0, .56, 0)); m.d('walnut', tor(.366, .009), R('x', 90), T(0, .566, 0))
    g = lathe([[0, .02], [.27, .02], [.28, 0], [.33, 0], [.34, .03], [.62, .09], [.74, .13], [.75, .14], [.735, .15], [.6, .115], [.36, .06], [.3, .05], [0, .05]], 48, .01); m.d('ceramic', S(g.v, g.f, None, 60)); [m.d('w_niebieski', tor(r, .005), R('x', 90), T(0, y, 0)) for r, y in ((.7, .139), (.424, .665))]; m.d('coffee', gnij(kulka(.1, .006, .06, 1), lambda x, y, z: (x, y, z)), T(-.45, .083, .18)); m.d('coffee', gnij(kulka(.02, .13, .006, 1), lambda x, y, z: (x, y, z)), R('x', 14), T(0, .47, .433), R('y', -40))
    y = np.linspace(0, 1, 16); W_ = np.interp(y, [0, .1, .2, .3, .4, .85, .95, 1], [.03, .1, .115, .07, .028, .035, .06, .03]); m.d('nickel', S(*(lambda k: (k.v, k.f))(lina([(-.62 + 1.15 * t, .15 + .06 * math.sin(t * math.pi) - .035 * math.exp(-((t - .15) / .1) ** 2), .5 - .0 * t) for t in y], [[(a * w_, b * .012) for a, b in przekroj(2, 2, 2.4, 10)] for w_ in W_], (0, 1, 0))), None, 60), R('y', 18), T(-.05, .0, .0)); return m


def popielniczka():
    m = Model(); rng = np.random.default_rng(2); n = 48; pr = [(0, .0), (.56, 0), (.6, .03), (.62, .22), (.6, .27), (.5, .275), (.46, .2), (.42, .09), (.0, .075)]; g = lathe(pr, n, .02); w = g.v.copy()
    for i, (x, y, z) in enumerate(w):
        r = math.hypot(x, z); a = math.atan2(z, x)
        if y > .15 and r > .4: k = max(0, math.cos(a * 3 + .5)) ** 24; w[i, 1] = y - .09 * k * min(1, (y - .15) / .08)
        if .55 < r and .03 < y < .25: q = 1 + .025 * math.cos(a * 16); w[i, 0], w[i, 2] = x * q, z * q
    m.d('w_zielony', S(w, g.f, None, 45)); 
    for i in range(17):  # spinacze
        k = [(-.13, .035, 0), (.09, .035, 0), (.125, 0, 0), (.09, -.035, 0), (-.1, -.035, 0), (-.13, -.008, 0), (-.1, .02, 0), (.05, .02, 0), (.075, 0, 0), (.05, -.02, 0), (-.07, -.02, 0)]; g = przeciagnij(krzywa(k, krok=.028), kolo(.0062, 4)); a = rng.random() * PI2; r = .28 * math.sqrt(rng.random()); m.d(['steel', 'steel', 'brass', 'red', 'w_niebieski'][i % 5], S(g.v, g.f, None, 80), R('x', 90 + rng.normal(0, 14)), R('z', rng.normal(0, 10)), R('y', math.degrees(a)), T(r * math.cos(a * 2.3), .1 + .055 * (i / 17) + .02, r * math.sin(a * 2.3)))
    return m


def kabel_zwoj():
    rng = np.random.default_rng(8); m = Model(); P = []; N = 7
    for i in range(N * 14 + 1): a = i / 14 * PI2; k = i / 14; r = .82 + .1 * math.sin(k * 2.7) + .05 * math.sin(a * .37 + 1); P.append((r * math.cos(a) + .05 * math.sin(k * 5), .06 + .075 * (int(k * .999) % 3) + .03 * math.sin(a * 1.3 + k), r * math.sin(a) * .9 + .04 * math.cos(k * 3)))
    x, y, z = P[-1]; P += [(x + .1, .08, z + .35), (x + .35, .05, z + .75), (x + .3, .05, z + 1.1)]; m.d('czern', przewod(P, .042, .075, 8)); e = np.array(P[-1]); d = Vector(P[-1]) - Vector(P[-2]); M = Matrix.Translation(e + [0, .04, 0]) @ Matrix.Rotation(math.atan2(d[0], d[2]), 4, 'Y'); W = Model().d('czern', lathe([[0, 0], [.05, 0], [.06, .1], [.13, .22], [.14, .4], [.12, .44], [0, .44]], 20), R('x', 90)); [W.d('brass', lathe([[0, 0], [.024, 0], [.024, .16], [.016, .185], [0, .19]], 10), R('x', 90), T(s * .062, 0, .43)) for s in (-1, 1)]; m.wez(W, M, T(0, .06, 0))
    for a in (40, 215):
        for k in range(3): c = [(.98 * math.cos(math.radians(a)) + .2 * math.cos(t) * math.cos(math.radians(a)) - .13 * math.cos(math.radians(a)) * 1, .145 + .16 * math.sin(t), (.98 * math.sin(math.radians(a)) + .2 * math.cos(t) * math.sin(math.radians(a)) - .13 * math.sin(math.radians(a))) * .92) for t in np.linspace(0, PI2, 14)]; g = przeciagnij(np.array(c), kolo(.014, 5), True); m.d('rope', S(g.v, g.f, None, 80), T(.03 * k - .03, 0, .02 * k))
    return m


def skrzynka():
    m = Model(); rng = np.random.default_rng(13); w, h, d = 4.6, 2.5, 3.0
    def deska(a, b, c, *M):
        g = otarte(box(a, b, c, .001), 'wood', 'walnut', .02, .5, krok=.3, sk=2, z=rng.random() * 9); s = rng.normal(0, .012, 3); m.d('wood', gnij(g, lambda x, y, z: (x + .02 * math.sin(x * 3 + s[0] * 99) * 0, y + .012 * math.sin(x * 1.7 + s[1] * 200), z + .008 * math.sin(x * 2.3 + s[2] * 200))), *M)
    gw = lambda x, y, z, *M: m.d('iron', kulka(.032, .032, .014, 1), T(x, y, z), *M)
    for i in range(3):
        y = .42 + i * .82
        for s in (-1, 1):
            deska(w, .72, .1, R('z', rng.normal(0, .3)), T(0, y, s * d / 2)); deska(d - .1, .72, .1, R('y', 90), T(s * (w / 2 - .06), y, 0))
            for x in (-w / 2 + .14, w / 2 - .14): [gw(x + rng.normal(0, .02), y + q, s * (d / 2 + .055)) for q in (-.2, .2)]
    for x in (-1, 1):
        for z in (-1, 1): deska(.22, h - .1, .22, T(x * (w / 2 - .24), h / 2, z * (d / 2 - .17)))
    for i in range(4): deska(w - .1, .09, d / 4 - .04, T(0, .09, (i - 1.5) * d / 4))
    for s in (-1, 1): deska(1.6, .2, .16, R('y', 90), T(s * (w / 2 + .05), 1.75, 0)); m.d('iron', extr([(-.35, -.35), (.35, -.35), (-.35, .35)], .02, {'bevel': .004}), R('z', 0 if s < 0 else 90), T(s * (w / 2 - .36), .36, d / 2 + .06)); m.d('iron', extr([(-.35, -.35), (.35, -.35), (-.35, .35)], .02, {'bevel': .004}), R('z', -90 if s < 0 else 180), T(s * (w / 2 - .36), h - .4, d / 2 + .06)); [m.wez(sruba(.035, 'plaska', 'iron'), R('x', 90), T(s * (w / 2 - .15 - q), y, d / 2 + .07)) for q in (0, .3) for y in (.12, h - .16)]
    m.d('czern', napis('PORT 17', .42, .006, '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else None), T(0, 1.24, d / 2 + .052)); m.d('czern', napis('OSTROŻNIE', .17, .006), T(0, .5, d / 2 + .052)); return m


SPIS = {'drobiazg_tacka': (tacka, {'kat': (-.3, .7)}), 'drobiazg_pudelko_srubek': (pudelko, {'kat': (-.4, .6)}), 'drobiazg_puszka_czerwona': (lambda: puszka('red', False), {}), 'drobiazg_puszka_niebieska': (lambda: puszka('w_niebieski', True), {'kat': (.4, .7)}), 'drobiazg_puszka_zolta': (lambda: puszka('w_żółty', False), {}), 'drobiazg_szmatka': (szmatka, {'kat': (-.3, .7)}), 'drobiazg_olowek': (olowek, {'kat': (.3, .7)}), 'drobiazg_notes': (notes, {'kat': (-.3, .8)}), 'drobiazg_filizanka': (filizanka, {'kat': (-.3, .6)}), 'drobiazg_popielniczka': (popielniczka, {'kat': (-.3, .7)}), 'drobiazg_kabel': (kabel_zwoj, {'kat': (-.3, .7)}), 'drobiazg_skrzynka': (skrzynka, {'kat': (-.4, .35)})}
