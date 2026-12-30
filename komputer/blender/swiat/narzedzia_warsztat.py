"""Mycie, kwas, piaskarka, pistolet, wanna, ściereczka. Końcówka w (0,0,0), +y od powierzchni, rękojeść w stronę +z (do dłoni)"""
from narzedzia_wspolne import *


# ---------------------------------------------------------------- mycie
def _pory(P, rng, w, n, r):
    """Pory gąbki na ścianach pudła o wymiarach w (dół w y=0)"""
    A = [w[1] * w[2], w[0] * w[2], w[0] * w[1]]; A = np.array(A) / sum(A)
    for _ in range(n):
        k = rng.choice(3, p=A); s = rng.choice((-1, 1)); p = (rng.random(3) - .5) * w; p[k] = s * w[k] / 2; q = r[0] + (r[1] - r[0]) * rng.random() ** 3; p[1] += w[1] / 2; P.tnij(elip(p, (q, q * (.7 + .6 * rng.random()), q)), .006)


def gabka_0():
    rng = np.random.default_rng(5); m = Model(); w = (1.08, .27, .7); P = Pole((-.6, -.03, -.41), (.6, .34, .41), .0125); P.dodaj(pud((0, .135, 0), w, .05)); X, Y, Z = P.siatka_osi(); P.d = (P.d + .035 * np.exp(-(X / .16) ** 2) * np.clip(np.abs(Z) / .35, 0, 1) ** 2).astype('f4'); _pory(P, rng, w, 420, (.012, .045)); P.szum(.006, 9, 1); m.d('cloth', P.siatka(9000))
    Q = Pole((-.6, .24, -.41), (.6, .4, .41), .0125); Q.dodaj(pud((0, .31, 0), (1.09, .075, .71), .025)); X, Y, Z = Q.siatka_osi(); Q.d = (Q.d + .035 * np.exp(-(X / .16) ** 2) * np.clip(np.abs(Z) / .35, 0, 1) ** 2).astype('f4'); Q.szum(.016, 26, 3).szum(.01, 11, 8); m.d('w_zielony', Q.siatka(3600)); f = lambda x, y, z: (x, y + .05 * x * x, z)
    for q in m.b: n = q[1].n; q[1] = gnij(q[1], f); q[1].n = n; q[1].kat = 180
    return m


def gabka_1():
    rng = np.random.default_rng(8); m = Model(); P = Pole((-.72, -.03, -.46), (.72, .56, .46), .0165); P.dodaj(pud((-.33, .26, 0), (.66, .5, .8), .14)).dodaj(pud((.33, .26, 0), (.66, .5, .8), .14), .1); X, Y, Z = P.siatka_osi(); P.d = (P.d + .07 * np.exp(-(X / .13) ** 2)).astype('f4'); _pory(P, rng, (1.3, .5, .8), 520, (.016, .075)); P.szum(.012, 7, 1); m.d('w_żółty', P.siatka(11000)); piana(m, rng, [(-.55, .03, .35), (.5, .03, .38), (.6, .05, -.1), (-.2, .02, .42)], 1500, 24); return m


def piana(m, rng, srod, tri=2600, ile_=60, r=.12, luzem=14):
    """Piana: grona kulek zlane w jedną siatkę i kilka luźnych baniek"""
    C = np.array(srod, float); lo, hi = C.min(0) - r * 2.2, C.max(0) + r * 2.2; lo[1] = max(lo[1], -.03); P = Pole(lo, hi, .014)
    for _ in range(ile_): p = C[rng.integers(len(C))] + rng.normal(0, r * .55, 3); q = r * (.16 + .5 * rng.random() ** 2); p[1] = max(p[1], q * .5); P.dodaj(elip(p, q), .008)
    P.przetnij(((lambda X, Y, Z: -Y + X * 0 + Z * 0), None)); m.d('white', P.siatka(tri))
    for _ in range(luzem): p = C[rng.integers(len(C))] + rng.normal(0, r * .9, 3); q = r * (.08 + .14 * rng.random()); p[1] = max(p[1], q); m.d('glass', kulka(q, n=1), T(*p))


def szczotka():
    rng = np.random.default_rng(4); m = Model(); w = lambda t: (.36 + .1 * math.sin(math.pi * min(1, t * 1.15)) - .05 * max(0, t - .7)); x = np.linspace(-1.02, 1.02, 26); PP, Q = [], []
    for q in x: t = (q + 1.02) / 2.04; e = min(1, math.sqrt(max(.02, 1 - (abs(q) / 1.03) ** 6))); PP.append((q, .4 + .035 * math.sin(t * math.pi), 0)); Q.append(przekroj(.17 * (.6 + .4 * e), w(t) * 1.15 * e, 3.4, 28))
    m.d('wood', lina(PP, Q, (0, 0, 1), 50))
    for s in (-1, 1): m.d('walnut', kulka(.012, .004, .012, 1), T(s * .85, .515, 0))
    for i in range(15):
        for j in range(5):
            X = -.84 + i * .12; W_ = w((X + 1.02) / 2.04) * .42; Z = (j - 2) / 2 * W_; m.d('czern', cyl(.03, .006, None, 8), T(X, .318, Z)); c = np.array([X, .33, Z])
            for k in range(5):
                a = k * 1.26 + i; b = c + [.016 * math.cos(a), 0, .016 * math.sin(a)]; e = np.array([X * 1.05 + .035 * math.cos(a) + rng.normal(0, .012), max(0, .012 * rng.random()), Z * 1.22 + .035 * math.sin(a) + rng.normal(0, .012)]); m.d('cream', lathe([[.013, 0], [.012, .6], [.006, 1], [0, 1]], 4, 0), Sk(1, float(np.linalg.norm(e - b)), 1), wzdluz(b, e))
    piana(m, rng, [(-.7, .08, .3), (-.3, .06, .34), (.2, .07, .32), (.65, .08, .28), (-.85, .06, -.05), (.85, .1, 0), (0, .05, -.33)], 3800, 90, .13, 16); return m


def parowa():
    m = Model(); rng = np.random.default_rng(2); m.d('czern', lathe([[.05, .03], [.075, .03], [.09, .1], [.085, .2], [.06, .26], [0, .26]]))
    for i in range(22):  # wianek włosia
        a = i / 22 * PI2; m.d('cream', lathe([[.012, 0], [.011, .7], [.005, 1], [0, 1]], 5, 0), Sk(1, .115, 1), wzdluz((.066 * math.cos(a), .1, .066 * math.sin(a)), (.09 * math.cos(a), 0, .09 * math.sin(a))))
    m.d('brass', lathe([[.012, .06], [.03, .06], [.035, .1], [0, .12]])); m.d('czern', rowkowany([[0, .25], [.085, .25], [.09, .28], [.09, .4], [.07, .43], [0, .43]], 14, .008, 84, .4, .27, .41)); m.d('steel', cyl(.045, .5), T(0, .62, 0)); m.d('czern', lathe([[0, .78], [.075, .78], [.12, .92], [.13, .98], [0, .98]]))
    P = Pole((-.42, .85, -.45), (.42, 2.25, 1.0), .0145); P.dodaj(kaps((0, 1.02, .02), (0, 1.35, .05), .13, .3)).dodaj(elip((0, 1.55, .08), (.36, .55, .38)), .12).dodaj(kaps((0, 1.25, .3), (0, 1.38, .72), .11, .1), .08).dodaj(kaps((0, 1.38, .72), (0, 1.8, .78), .1, .1), .06).dodaj(kaps((0, 1.8, .78), (0, 1.98, .3), .1, .13), .1); rowek(P, lambda X, Y, Z: X, .008, .014); rowek(P, lambda X, Y, Z: Y - 1.18 - .25 * Z, .008, .014)
    g = P.siatka(6500); c = srodki(g); g.mf = ['czern' if q[1] < 1.18 + .25 * q[2] else 'cream' for q in c]; m.d('cream', g); G = nakladka(P, lambda X, Y, Z: np.maximum(np.maximum(.55 - Z, 1.36 - Y), Y - 1.86), .013); Y = P.siatka_osi()[1]; G.d = (G.d + .01 * (np.abs(((Y * 16) % 1) - .5) < .16)).astype('f4'); m.d('rubber', G.siatka(900))
    m.d('red', box(.09, .22, .07, .025), R('x', -8), T(0, 1.56, .665)); m.d('czern', rowkowany([[0, 0], [.13, 0], [.135, .02], [.13, .14], [.1, .17], [0, .17]], 10, .018, 80, .4, .01, .14), R('x', -40), T(0, 1.86, -.24)); m.d('white', napis('PARA', .09, .006), R('y', 90), T(.352, 1.62, .06)); m.d('red', extr([(-.05, -.045), (.05, -.045), (0, .045)], .006, {'bevel': .001}), R('y', 90), T(.35, 1.47, .06)); m.d('rubber', przewod([(0, 1.95, .5), (.02, 2.2, .75), (.15, 2.3, 1.0), (.4, 2.15, 1.25)], .035)); m.d('czern', lathe([[0, 0], [.06, 0], [.05, .16], [0, .16]]), wzdluz((0, 1.9, .47), (.01, 2.1, .65)))
    return m


# ---------------------------------------------------------------- kwas i odrdzewiacze
def _etykieta(m, r, y, h, arc=4.2, a0=-2.1, mat='papier'): w = B.walek(r, h, a0, arc); m.d(mat, S(w.v, w.f, None, 60), T(0, y, 0))


def napis_walec(t, wys, r, gr=.004, szer=None):
    """Napis owinięty na walcu o promieniu r wokół osi y"""
    g = napis(t, wys, gr, None, szer); return gnij(g, lambda x, y, z: ((r + z) * math.sin(x / r), y, (r + z) * math.cos(x / r)))


def _polej(m, p=(0, .02, 0)): m.d('water', gnij(kulka(.024), lambda x, y, z: (x * .85, y * (1.7 if y > 0 else 1), z * .85)), T(*p))


def ocet():
    m = Model(); m.d('glass', lathe([[0, 1.98], [.3, 1.98], [.33, 1.95], [.33, .92], [.29, .74], [.15, .52], [.12, .44], [.12, .24], [.135, .22], [.135, .17], [0, .17]][::-1], 40, .03)); m.d('water', lathe([[0, .3], [.1, .3], [.1, .44], [.13, .54], [.27, .75], [.31, .93], [.31, 1.52], [0, 1.52]], 36, .02)); m.d('w_czerwony', rowkowany([[0, .06], [.05, .06], [.14, .09], [.145, .11], [.145, .24], [0, .24]], 30, .006, 90, .5, .1, .24)); m.d('white', lathe([[.012, 0], [.03, 0], [.045, .07], [0, .08]]))
    _etykieta(m, .3325, 1.32, .62); m.m(R('x', 0)); e = Model().d('czern', napis_walec('OCET', .15, .3335)).d('czern', napis_walec('spirytusowy 10%', .055, .3335), T(0, -.14, 0)).d('w_czerwony', napis_walec('500 ml', .05, .3335), T(0, -.24, 0)).d('w_czerwony', S(*(lambda w: (w.v, w.f))(B.walek(.3335, .02, -1.9, 3.8))), T(0, .15, 0)); m.wez(e, R('z', 180), T(0, 1.32, 0)); _polej(m, (0, -.0, 0)); return m.m(T(0, .02, 0), R('z', -24), R('x', 18))


def pedzel():
    rng = np.random.default_rng(6); m = Model()
    for i in range(20):
        for j in range(5):
            for k in range(3):
                x, z = -.17 + i * .0179 + rng.normal(0, .004), (j - 2) * .021 + rng.normal(0, .004); f = 1 - .25 * abs(x) / .17; e = np.array([x * 1.06 + rng.normal(0, .012), rng.random() * .07 + .06 * (1 - f), z * .55 + rng.normal(0, .01)]); b = np.array([x, .5, z]); c = (b + e) / 2 + [x * .12, 0, z * .3]
                m.d('hair' if rng.random() < .75 else 'cloth', S(np.array([b + [-.009, 0, 0], b + [.009, 0, 0], b + [0, 0, .012], c + [-.008, 0, 0], c + [.008, 0, 0], c + [0, 0, .011], e]), [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 6), (4, 5, 6), (5, 3, 6)], None, 70))
    q = lambda w, d: przekroj(w, d, 5, 28); g = lina([(0, y, 0) for y in (.42, .45, .455, .47, .475, .66, .665, .68, .685, .74, .76)], [q(.4 + a, .135 + a) for a in (0, 0, .012, .012, 0, 0, .012, .012, 0, 0, -.02)], (0, 0, 1), 30); g.mf = ['stmos' if a > .62 else 'nickel' for a in B.szum(srodki(g), 14)]; m.d('nickel', g)
    for x in (-.12, .12):
        for s in (-1, 1): m.d('steel', kulka(.014, .014, .006, 1), T(x, .57, s * .069))
    y = np.linspace(.72, 2.1, 22); W_ = np.interp(y, [.72, .85, 1.1, 1.35, 1.7, 1.98, 2.1], [.37, .36, .2, .17, .2, .24, .13]); D = np.interp(y, [.72, 1.2, 1.7, 2.1], [.115, .12, .14, .09]); g = lina([(0, a, 0) for a in y], [przekroj(a, b, 2.6, 28) for a, b in zip(W_, D)], (0, 0, 1), 50); g.mf = ['stmos' if a < .98 + .16 * b else 'wood' for a, b in zip(srodki(g)[:, 1], B.szum(srodki(g), 9))]; m.d('wood', g); m.d('czern', ring(.035, .02, .148), R('x', 90), T(0, 1.99, 0)); m.d('czern', napis('1"', .06, .003), R('z', 90), T(0, 1.55, .066)); _polej(m, (.03, .01, .03)); return m.m(R('x', 14), R('z', -12))


def odrdzewiacz():
    m = Model(); rng = np.random.default_rng(6)
    for i in range(60): a, r = rng.random() * PI2, .055 * math.sqrt(rng.random()); b = np.array([r * math.cos(a), .3, r * math.sin(a)]); e = np.array([b[0] * 1.5, .03 * rng.random(), b[2] * 1.5]); m.d('cream', lathe([[.01, 0], [.009, .7], [.003, 1], [0, 1]], 4, 0), Sk(1, float(np.linalg.norm(e - b)), 1), wzdluz(b, e))
    m.d('nickel', lathe([[0, .24], [.075, .24], [.075, .34], [0, .34]])); m.d('white', lathe([[0, .33], [.05, .33], [.06, .45], [.12, .5], [0, .5]])); m.d('w_czerwony', rowkowany([[0, .49], [.17, .49], [.175, .51], [.175, .7], [0, .7]], 30, .007, 90, .5, .5, .69)); P = Pole((-.36, .66, -.26), (.36, 2.05, .26), .013); P.dodaj(pud((0, 1.42, 0), (.62, 1.05, .42), .1)).dodaj(wal((0, .7, 0), (0, 1.0, 0), .14, .02), .14); P.tnij(elip((0, 1.98, 0), (.22, .05, .13)), .03); P.szum(.004, 4, 2); m.d('white', P.siatka(3800))
    e = Model().d('w_żółty', extr(B._lagodnie([(-.27, -.4), (.27, -.4), (.27, .4), (-.27, .4)], .04), .008, {'bevel': .002})).d('czern', extr([(-.27, .1), (.27, .1), (.27, .24), (-.27, .24)], .008, {'bevel': .001}), T(0, 0, .002)).d('w_żółty', napis('ODRDZEWIACZ', .06, .004, None, .5), T(0, .17, .006)).d('czern', napis('MOCNY', .05, .004), T(0, .32, .004)).d('red', extr([(0, -.13), (.13, 0), (0, .13), (-.13, 0)], .006, {'bevel': .001, 'holes': [{'p': [(0, -.1), (.1, 0), (0, .1), (-.1, 0)]}]}), T(-.1, -.1, .005)).d('czern', box(.018, .075, .004, .001), T(-.1, -.085, .006)).d('czern', cyl(.011, .004), R('x', 90), T(-.1, -.145, .006)).d('czern', napis('0,5 l', .05, .004), T(.13, -.1, .005)).d('czern', napis('kwas fosforowy', .034, .004), T(0, -.31, .005))
    m.wez(e, R('z', 180), T(0, 1.42, .211)); _polej(m, (.02, .0, .04)); return m.m(R('x', 16), R('z', -18))


def tryskawka():
    m = Model(); r = .033; m.d('glass', przewod([(0, .03, 0), (.0, .22, 0), (.03, .46, 0), (.2, .62, 0), (.42, .56, 0), (.6, .66, 0), (.66, .95, 0)], .03, .05, 12)); A = T(.66, .9, 0); k = Model(); k.d('rubber', lathe([[0, 0], [.1, 0], [.125, .16], [0, .16]])); k.d('glass', lathe([[0, .1], [.14, .1], [.15, .12], [.13, .15], [.125, .34], [.16, .46], [.42, 1.2], [.43, 1.28], [.38, 1.34], [0, 1.35]], 40, .03)); k.d('lime', lathe([[0, .5], [.16, .5], [.36, 1.08], [.4, 1.2], [.4, 1.28], [.36, 1.32], [0, 1.32]], 36, .02)) if 0 else k.d('water', lathe([[0, .7], [.225, .7], [.395, 1.2], [.4, 1.28], [.36, 1.32], [0, 1.325]], 36, .02))
    f = lambda y: .16 + (y - .46) * .26 / .74 + .003
    for i in range(6): y = .62 + i * .1; k.d('white', S(*(lambda w: (w.v, w.f))(B.walek(f(y), .008, -.2, .4 if i % 2 else .7))), T(0, y, 0))
    k.d('white', napis('250 ml', .07, .004), R('z', 180), R('x', 19.4), T(0, 1.02, f(1.02) + .002), R('y', -25)); k.d('steel', ring(.145, .128, .04), T(0, .3, 0)); k.d('steel', box(.05, .05, .1, .01), T(0, .3, .17)); m.wez(k, R('z', -14), A); _polej(m, (0, .012, 0)); return m.m(R('y', 0), R('x', 12), R('z', -6))


# ---------------------------------------------------------------- pistolety
def _raczka(P, dl=1.05, gr=1.0):
    """Korpus z rękojeścią: oś y, rękojeść w +z"""
    P.dodaj(wal((0, .3, 0), (0, 1.12, 0), .115 * gr, .02)).dodaj(pud((0, .92, .02), (.2 * gr, .36, .26), .05), .06); L = [(0, .93, .1), (0, .97, .35), (0, 1.06, .7), (0, 1.12, dl)]
    for a, b in zip(L, L[1:]): P.dodaj(kaps(a, b, .1 * gr, .098 * gr), .05)
    P.dodaj(kaps((0, 1.0, .2), (0, 1.14, .14), .07, .05), .07); return P


def _spust(m, mat, y=.62, dl=.6):
    q = [(.1, y - .02), (.2, y - .05), (.35, y + .02), (.52, y + .035), (dl + .08, y - .02), (dl + .1, y + .01), (.53, y + .085), (.34, y + .07), (.2, y + .01), (.1, y + .04)]
    for s in (-1, 1): m.d(mat, extr([(-a, b) for a, b in [(.0, y - .04), (.2, y - .05), (.2, y + .01), (0, y + .05)]], .02, {'bevel': .005}), R('y', 90), T(s * .125, 0, 0)); m.wez(sruba(.03, 'plaska', 'nickel'), R('z', -90 * s), T(s * .135, y, .03))
    m.d(mat, extr([(-a, b) for a, b in q], .2, {'bevel': .02}), R('y', 90))


def _zlacze_powietrza(m, z, y, manometr=False):
    k = Model(); k.d('nickel', fazuj(cyl(.075, .1, None, 6), .008, 2), T(0, .05, 0)).d('brass', cyl(.05, .08), T(0, .12, 0)).d('brass', lathe([[0, .15], [.045, .15], [.045, .2], [.032, .22], [.032, .25], [.045, .28], [.03, .33], [0, .33]]))
    if manometr: k.d('brass', cyl(.035, .16), R('z', 90), T(.1, .06, 0)).d('chrome', lathe([[0, 0], [.13, 0], [.14, .02], [.14, .07], [.125, .08], [.12, .07], [0, .07]]), R('z', -90), T(.17, .06, 0)); t = Model().d('white', cyl(.12, .004), R('x', 90)).d('red', box(.006, .1, .004, .001), T(0, .035, .006), R('z', -40)).d('czern', cyl(.014, .008), R('x', 90), T(0, 0, .004)).d('czern', napis('bar', .035, .003), T(0, -.06, .003)); [t.d('czern', box(.005, .02, .003, .001), T(0, .1, .003), R('z', a)) for a in range(-135, 136, 27)]; k.wez(t, R('y', 90), T(.243, .06, 0)); k.d('glass', cyl(.122, .004), R('z', 90), T(.25, .06, 0))
    m.wez(k, R('x', 85), T(0, y, z))


def lakierniczy(lv):
    m = Model(); kor, met, kub = [('alu', 'brass', 'alu'), ('alu', 'chrome', 'white'), ('steel', 'chrome', 'alu'), ('blue', 'chrome', 'glass')][lv]; k = [.9, .8, 1.15, 1.2][lv]
    m.d(met, lathe([[.02, .06], [.035, .03], [.07, .03], [.105, .05], [.13, .1], [.135, .16], [0, .16]])); m.d('steel', lathe([[.007, .0], [.012, 0], [.026, .05], [0, .06]])); m.d('czern', cyl(.022, .004), T(0, .032, 0))
    for s in (-1, 1): m.d(met, extr([(.055, .05), (.125, .06), (.125, .0), (.1, -.015), (.075, .01)], .075, {'bevel': .012}), Sk(s, 1), T(0, .012, 0)); m.d('czern', cyl(.007, .004, None, 8), R('z', 50 * s), T(s * .082, .004, 0))
    m.d(met, radelko(.142, .12, 30, .011), T(0, .22, 0)); m.d(met, ring(.14, .05, .03), T(0, .3, 0))
    P = Pole((-.2, .28, -.34), (.2, 1.3, 1.2), .0115); _raczka(P, 1.0 if lv else .9)
    if lv: P.dodaj(wal((0, .5, 0), (0, .5, -.24), .075, .01), .04)
    else: P.dodaj(wal((0, .45, 0), (0, .45, .2), .075, .01), .04)
    P.szum(.003 if lv else .006, 9, lv, 2)
    if lv < 2: rowek(P, lambda X, Y, Z: X, .005, .006)
    g = starte(P, P.siatka(4600), kor, 'steel' if lv == 3 else 'iron' if lv == 0 else kor, 16 if lv else 20); m.d(kor, g); _spust(m, met, .6, .55 if lv else .5)
    if lv == 0: rng = np.random.default_rng(3); [m.d('w_zielony', kulka(.012 + .02 * rng.random(), .02 + .03 * rng.random(), .008, 1), R('y', 360 * rng.random()), T(.1 * (rng.random() - .5), .4 + .2 * rng.random(), .11)) for _ in range(9)]
    m.d(met, lathe([[0, 1.1], [.08, 1.1], [.08, 1.14], [.05, 1.15], [0, 1.15]])); m.d(met, radelko(.075, .14, 22, .01), T(0, 1.23, 0)); m.d(met, dome(.072, .03), T(0, 1.3, 0)); m.d(met, radelko(.05, .08, 18, .008), R('z', 90), T(-.17, .98, .05)); m.d(met, cyl(.025, .1), R('z', 90), T(-.12, .98, .05)); _zlacze_powietrza(m, 1.08 if lv else .98, 1.12, lv == 3)
    if lv == 0:  # dawny pistolet: zbiornik podwieszony od spodu
        c = Model(); c.d(kub, gnij(lathe([[0, .74], [.29, .74], [.31, .72], [.31, .12], [.29, .06], [0, .06]][::-1], 44, .03), lambda x, y, z: (x * (1 - .06 * math.exp(-((y - .45) / .14) ** 2) * (z > .1)), y, z - .05 * math.exp(-((y - .45) / .14) ** 2 - (x / .13) ** 2) * (z > 0)))).d('brass', ring(.315, .25, .05), T(0, .1, 0)).d('alu', lathe([[0, 0], [.1, 0], [.12, .03], [.29, .06], [.29, .09], [0, .09]])).d('steel', box(.7, .035, .05, .01), T(0, .0, 0)).d('brass', cyl(.05, .12), T(0, -.03, 0))
        for s in (-1, 1): c.d('steel', box(.02, .16, .05, .008), T(s * .34, .06, 0))
        for i in range(7): a = [.1, .9, 1.5, 2.6, 3.3, 4.4, 5.5][i]; c.d('w_zielony', kulka(.022, .1 + .05 * (i % 3), .008, 1), T(0, .2 + .06 * (i % 3), .311), R('y', math.degrees(a)))
        m.wez(c, R('x', 90), T(0, .45, .24))
    else:
        c = Model(); r = .3 * k; h = .62 * k; pr = [[0, .02], [.07, .02], [.08, .06], [r * .96, .3 * k], [r, .34 * k], [r, h], [0, h]]; c.d(kub, lathe(pr, 40, .02))
        if lv == 3: c.d('orange', lathe([[0, .06], [.07, .08], [r * .9, .31 * k], [r * .95, .36 * k], [r * .95, h * .8], [0, h * .8]], 36, .02)); [c.d('white', S(*(lambda w: (w.v, w.f))(B.walek(r + .002, .006, -.25, .5 if i % 2 else .8))), T(0, .38 * k + i * .05, 0)) for i in range(5)]
        c.d(met if lv == 2 else 'czern', rowkowany([[0, h - .02], [r * 1.04, h - .02], [r * 1.05, h], [r * 1.05, h + .05], [r * .95, h + .075], [0, h + .08]], 32, .008, 100, .5, h - .02, h + .06)).d('czern', cyl(.03, .03), T(.08, h + .09, 0)); c.d('chrome', fazuj(cyl(.085, .06, None, 6), .008, 1), T(0, .0, 0)); c.d('orange' if lv != 2 else 'w_niebieski', kulka(.03, .09, .008, 1), T(.0, .45 * k, r)) ; m.wez(c, R('x', -90), R('x', 14), T(0, .5, -.22))
    if lv == 3: m.d('white', napis('HVLP 1.3', .04, .003), R('y', 90), T(.118, .75, .0)); m.d('red', ring(.121, .08, .02), T(0, .35, 0))
    return m


def piaskarka(lv):
    m = Model(); kor = ['iron', 'alu', 'alu', 'blued'][lv]; dysza = ['steel', 'ceramic', 'ceramic', 'ceramic'][lv]
    if lv < 2: m.d(dysza, lathe([[.025, 0], [.045, 0], [.055, .02], [.06, .22], [0, .22]]))
    else: m.d('steel', lathe([[.05, .0], [.17, 0], [.175, .02], [.08, .2], [0, .2]])); m.d('czern', cyl(.1, .004), T(0, .03, 0)); m.d(dysza, lathe([[.03, .01], [.06, .01], [.06, .12], [0, .12]]))
    m.d('steel', fazuj(cyl(.1, .12, None, 6), .01, 2), T(0, .26, 0)); m.d('steel', radelko(.115, .08, 24, .012), T(0, .35, 0))
    P = Pole((-.24, .32, -.34), (.24, 1.35, 1.2), .0125); _raczka(P, 1.02, 1.12); P.dodaj(wal((0, .6, 0), (0, .6, -.26), .1, .012) if lv else wal((0, .6, 0), (0, .52, .26), .085, .012), .05)
    for y in (.45, .5, .55): P.dodaj(wal((0, y - .01, 0), (0, y + .01, 0), .14, .006), .008)
    P.szum(.007, 13, lv, 2); m.d(kor, starte(P, P.siatka(4600), kor, 'steel' if lv != 1 else 'alu', 15)); _spust(m, 'steel' if lv else 'stmos', .68, .55); m.d('steel', fazuj(cyl(.085, .1, None, 6), .008, 1), T(0, 1.17, 0)); m.d('steel', cyl(.03, .1), T(0, 1.24, 0))
    if lv: G = nakladka(P, lambda X, Y, Z: np.maximum(.42 - Z, Z - .92), .012); Z = P.siatka_osi()[2]; G.d = (G.d + .01 * (np.abs(((Z * 17) % 1) - .5) < .17)).astype('f4'); m.d('rubber', G.siatka(1100))
    _zlacze_powietrza(m, 1.1, 1.125, lv == 3); m.d('rubber', przewod([(0, 1.14, 1.3), (.0, 1.17, 1.6), (.12, 1.05, 1.9), (.35, .8, 2.1)], .05, .09, 10))
    if lv == 0: m.d('czern', przewod([(0, .5, .3), (0, .47, .5), (-.1, .4, .8), (-.3, .2, 1.1), (-.45, -.0, 1.25)], .065, .08, 12)); m.d('steel', lathe([[0, -.03], [.08, -.03], [.08, .03], [0, .03]]), R('x', 95), T(0, .485, .4)); m.d('steel', box(.05, .06, .05, .008), T(.09, .49, .4))
    else:
        k = [0, .85, 1.1, 1.2][lv]; r = .34 * k; h = .7 * k; km = [0, 'steel', 'red', 'czern'][lv]; c = Model().d('steel', radelko(.105, .07, 22, .01), T(0, .03, 0)); g = lathe([[0, .06], [.09, .06], [.1, .1], [r * .97, .36 * k], [r, .4 * k], [r, h], [0, h]], 40, .02); g = S(g.v, g.f, None, 35); 
        if lv == 2: q = srodki(g); g.mf = ['iron' if a > .7 else 'red' for a in B.szum(q, 9) * .6 + B.szum(q, 30) * .4]
        c.d(km, g).d('czern' if lv != 3 else 'w_żółty', rowkowany([[0, h - .03], [r * 1.05, h - .03], [r * 1.06, h], [r * 1.06, h + .07], [r * .9, h + .1], [0, h + .1]], 24, .012, 96, .5, h - .03, h + .06)); c.d('cream', napis_walec('PIASEK', .09 * k, r + .001), R('z', 180), T(0, h * .76, 0), R('y', 90)); c.d('cream', napis_walec('PIASEK', .09 * k, r + .001), R('z', 180), T(0, h * .76, 0), R('y', -90))
        if lv != 1: [c.d('steel', ring(r + .012, r - .01, .035), T(0, y, 0)) for y in (h * .56, h * .92)[:lv - 1]]
        m.wez(c, R('x', -90), R('x', 12), T(0, .6, -.25))
    return m


# ---------------------------------------------------------------- wanna do elektrolizy
def _krokodylek(kol):
    """Zacisk szczękowy: szczęki w zerze, kabel w górę"""
    m = Model()
    for s in (-1, 1): m.d('nickel', extr([(-.0, 0), (.02, -.01), (.045, .02), (.05, .2), (.03, .34), (.012, .3), (.012, .1)], .06, {'bevel': .006}), Sk(s, 1), T(s * .012, 0, 0)); [m.d('nickel', extr([(0, 0), (.02, .008), (0, .016)], .05, {'bevel': .001}), Sk(-s, 1), T(s * .022, .01 + i * .022, 0)) for i in range(4)]
    m.d('steel', cyl(.03, .09), R('x', 90), T(0, .2, 0)); g = lathe([[0, .2], [.055, .2], [.07, .26], [.065, .42], [.04, .56], [.025, .62], [0, .62]]); m.d(kol, S(g.v, g.f, None, 40), Sk(1.15, 1, .8)); return m


def wanna():
    m = Model(); W_, H, D, t = 3.4, 2.1, 2.2, .06; gl = lambda a, b, c, p: m.d('glass', box(a, b, c, .006), T(*p))
    gl(W_, H, t, (0, H / 2 + .1, D / 2)); gl(W_, H, t, (0, H / 2 + .1, -D / 2)); [gl(t, H, D - t, (s * (W_ / 2 - t / 2), H / 2 + .1, 0)) for s in (-1, 1)]; m.d('ceramic', box(W_ + .02, .09, D + .1, .03), T(0, .085, 0))  # dno: płyta emaliowana
    for x in (-1, 1):
        for z in (-1, 1): m.d('silikon', cyl(.028, H, None, 8), T(x * (W_ / 2 - .075), H / 2 + .1, z * (D / 2 - .045))); m.d('rubber', lathe([[0, 0], [.13, 0], [.12, .05], [0, .05]]), T(x * 1.5, 0, z * .9))
    for z in (-1, 1): m.d('silikon', box(W_ - .1, .035, .035, .012), T(0, .14, z * (D / 2 - .045))); m.d('silikon', box(.035, .035, D - .1, .012), T(z * (W_ / 2 - .075), .14, 0))
    y = H + .1  # stalowa ramka na górze
    for z in (-1, 1): m.d('blacha', otarte(box(W_ + .1, .11, .11, .001), 'blacha', 'stmos', .012, .3), T(0, y, z * D / 2)); m.d('blacha', box(.11, .11, D - .1, .012), T(z * (W_ / 2 - t / 2), y, 0))
    for x in (-1, 1):
        for z in (-1, 1): m.wez(sruba(.045, 'krzyz', 'brass'), R('x', 90 * z), T(x * 1.6, y, z * (D / 2 + .055)))
    for s in (-1, 1):  # szyny i elektrody
        X = s * 1.36; m.d('brass', cyl(.045, D + .3), R('x', 90), T(X, y + .1, 0)); [m.d('brass', kulka(.075), T(X, y + .1, z * (D / 2 + .17))) for z in (-1, 1)]; g = zageszcz(box(.05, 1.45, 1.35, .012), .16); g = gnij(g, lambda x, a, z: (x + .012 * math.sin(z * 7 + a * 5), a, z)); q = srodki(g); n = B.szum(q, 5, s) * .6 + B.szum(q, 17) * .4; g.mf = ['iron' if b[1] > .5 + a * .1 else ('stmos' if s > 0 else 'carbon') if a > (.42 if s > 0 else .3) else 'iron' for b, a in zip(q, n)]; m.d('iron', g, T(X, 1.32, 0))
        for z in (-.4, .4): m.d('brass', extr([(-.07, 0), (.07, 0), (.07, .3), (.045, .36), (-.045, .36), (-.07, .3)], .035, {'bevel': .006, 'holes': [{'c': [0, .26, .046]}]}), T(X, y - .16, z)); m.wez(sruba(.04, 'szesc', 'nickel'), R('z', -90 * s), T(X + s * .035, 1.96, z) )
        kol = 'red' if s > 0 else 'czern'; A = R('z', -38 * s); m.wez(_krokodylek(kol), Sk(1.25), A, T(X, y + .1, .72)); e = A @ Vector((0, .75, 0)); e = (X + e[0], y + .1 + e[1], .72); m.d(kol, przewod([e, (e[0] + s * .2, e[1] + .08, .76), (s * 2.12, y - .3, .86), (s * 2.1, .9, 1.0), (s * 1.95, .12, 1.1), (s * 1.55, .05, 1.4), (s * .9, .05, 1.5)], .042, .11, 9))
        m.d('cream', box(.36, .2, .012, .003), T(s * 1.2, 1.88, D / 2 + .036)); m.d('red' if s > 0 else 'czern', napis('+' if s > 0 else '–', .17, .004), T(s * 1.2, 1.88, D / 2 + .042))
    m.d('papier', box(1.0, .34, .008, .002), R('z', -1.5), T(0, .42, D / 2 + .035)); m.d('czern', napis('SODA · 12 V · 2 A', .1, .004), R('z', -1.5), T(0, .42, D / 2 + .039)); return m


def sciereczka():
    N, M_ = 88, 30; pr = np.array([[0, 0], [.25, .0], [.38, .03], [.41, .14], [.33, .3], [.2, .46], [.15, .56], [.18, .66], [.33, .82], [.47, .93], [.56, .97]]); L = krzywa(np.c_[pr, np.zeros(len(pr))], krok=.045); n = len(L); v = []
    for wew in (0, 1):
        for i, (r, y, _) in enumerate(L):
            t = i / (n - 1); a = np.arange(N) / N * PI2; am = .015 + .1 * max(0, t - .22) ** 1.1; f = np.sin(a * 9 + 1.5 * np.sin(a * 2 + 1)) * .7 + np.sin(a * 15 + 2 * t) * .3; q = r * (1 + 1.6 * am * f) + (.02 * np.sin(a * 3 + 1)) * t - wew * .012 * (1 if r > .05 else 0); h = y + wew * .012 + t ** 3 * (.09 * np.sin(a * 4) + .07 * np.sin(a * 2 + 2)) + .012 * np.sin(a * 5 + r * 14) * (r > .05) * (t < .5) * (1 - (t < .16)); v += [(float(x), float(b), float(z)) for x, b, z in zip(q * np.sin(a), np.broadcast_to(h, a.shape), q * np.cos(a))]
    f = []
    for i in range(n - 1):
        for j in range(N): k = (j + 1) % N; f.append((i * N + j, (i + 1) * N + j, (i + 1) * N + k, i * N + k)); o = n * N; f.append((o + i * N + j, o + i * N + k, o + (i + 1) * N + k, o + (i + 1) * N + j))
    b = (n - 1) * N; f += [(b + j, n * N + b + j, n * N + b + (j + 1) % N, b + (j + 1) % N) for j in range(N)]; g = S(v, [q[::-1] for q in f], None, 80); m = Model().d('cloth', g); e = np.array(v[b:b + N]); m.d('w_czerwony', przeciagnij(np.vstack([e * .985, e[:1] * .985]), kolo(.009, 5), True)); return m.m(R('z', -8))


_z = {'kat': (-.6, .3)}; _p = {'kat': (.7, .35)}
SPIS = {'narzedzie_wash': (gabka_0, _z), **{f'narzedzie_wash_{i}': (f, k) for i, (f, k) in enumerate(((gabka_0, _z), (gabka_1, _z), (szczotka, _z), (parowa, _p)))},
        'narzedzie_rust': (pedzel, _z), **{f'narzedzie_rust_{i}': (f, {'kat': (-.2, .15)}) for i, f in enumerate((ocet, pedzel, odrdzewiacz, tryskawka))},
        'narzedzie_strip': (lambda: piaskarka(1), _p), **{f'narzedzie_strip_{i}': ((lambda i=i: piaskarka(i)), _p) for i in range(4)},
        'narzedzie_paint': (lambda: lakierniczy(1), _p), **{f'narzedzie_paint_{i}': ((lambda i=i: lakierniczy(i)), _p) for i in range(4)},
        'narzedzie_bath': (wanna, {'kat': (-.35, .4)}), 'narzedzie_polish': (sciereczka, _z)}
