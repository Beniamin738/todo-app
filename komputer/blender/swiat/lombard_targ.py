"""Targ pod wiaduktem, 40 m na prawo od lombardu (środek x = 400). Tunel wzdłuż z, wylot na ulicę przy z = -34."""
from lombard_wspolne import *
C = 400


def wiadukt():
    m = Model('wiadukt'); W, S, H = 36.0, 24.0, 24.0; z0, z1 = -34.0, 40.0; n = 18; L = [(W * math.cos(a), S + H * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)]; P = [(W, 0)] + L + [(-W, 0)]; d = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(P, P[1:])])] / 10.4
    v = [(x, y, z) for z in (z0, z1) for x, y in P]; k = len(P); f = [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)]; uv = [[(z0 / 10.4, d[i]), (z0 / 10.4, d[i + 1]), (z1 / 10.4, d[i + 1]), (z1 / 10.4, d[i])] for i in range(k - 1)]; m.d('s_cegla_mokra', Siatka(v, f), uv=uv)
    for z in (z0, z1): m.d('s_beton', extr([(-70, 0), (-W, 0)] + L[::-1] + [(W, 0), (70, 0), (70, 64), (-70, 64)], 2.0, {'bevel': .1}), (0, 0, z - 1 if z < 0 else z + 1))
    for i in range(n): a = (i + .5) / n * math.pi; m.d('s_kamien', bx(3.0, 5.6, 1.2, .15), ((W + 1.4) * math.cos(a), S + (H + 1.4) * math.sin(a), z0 - 2.3), (0, 0, math.degrees(a)))
    m.d('s_kamien', bx(144, 2.4, 5, .2), (0, 57, z0 - 1.5)); [m.d('s_kamien', bx(2.4, 1.6, z1 - z0, .15), (s * (W - .9), S, 3)) for s in (-1, 1)]; [m.d('s_beton', bx(1.2, 3.2, z1 - z0, .1), (s * (W - .5), 1.6, 3)) for s in (-1, 1)]
    m.d('s_rura', rura([(W - 2, 0, -20), (W - 2, 29, -20), (W - 6, 33, -20), (W - 6, 33, 40)], .8, 2, 10)); m.d('s_kabel', lina((-W + 1, 27, -20), (-W + 1, 27, 38), 2, .16, 12, 5)); postaw('wiadukt', (C, 0, 0), cien=False)
    m = Model('targ_bruk'); m.d('s_bruk', pow(lambda u, v: (-90 + u * 180, 0, 45 - v * 150), 3, 3)); postaw('targ_bruk', (C, 0, 0), cien=False)


def stragan():
    m = Model('stragan'); g = 's_drewno_szare'; W, D = 26.0, 9.0  # przód +z
    for i in range(6): m.d(g, bx(W, .35, D / 6 - .06, .04), (0, 8, -D / 2 + (i + .5) * D / 6))
    for x in (-W / 2 + .8, 0, W / 2 - .8): [m.d(g, bx(.7, 7.8, .7, .05), (x, 3.9, z)) for z in (-D / 2 + .7, D / 2 - .9)]; m.d(g, bx(.5, .6, D - 1.5, .04), (x, 2.2, 0))
    [m.d(g, bx(W - .4, 1.1, .3, .04), (0, 7.2, s * (D / 2 - .4))) for s in (-1, 1)]; m.d('s_brezent', dwustronna(pow(lambda u, v: ((u - .5) * (W - .5), 6.9 - v * 5.6, D / 2 - .15 + .16 * math.sin(u * 40) * v), 44, 3)))
    for s in (-1, 1): m.d(g, bx(.6, 25, .6, .05), (s * (W / 2 - .2), 12.5, -D / 2 - .3)); m.d(g, bx(.6, 21.4, .6, .05), (s * (W / 2 - .2), 10.7, D / 2 + 2.2)); m.d(g, bx(.5, .5, D + 3.4, .04), (s * (W / 2 - .2), 23.0, .95), (17.5, 0, 0))
    [m.d(g, bx(W + .8, .5, .5, .04), (0, y, z)) for y, z in ((24.8, -D / 2 - .3), (21.2, D / 2 + 2.2))]
    f = lambda u, v: ((u - .5) * (W + 2.4), 25.2 - 3.9 * v - .75 * math.sin(v * math.pi) * (.6 + .4 * abs(math.sin(u * math.pi * 2))) - .1 * math.sin(u * 18), -D / 2 - .9 + v * (D + 4.2)); a = B.napraw(pow(f, 26, 8)); uv = [[(p[0] / 10, p[2] / 10) for p in a.v[list(q)]] for q in a.f]; m.d('s_plandeka', a, uv=uv); b = a.przesun(0, -.03, 0); m.d('s_plandeka', Siatka(b.v, [q[::-1] for q in b.f]), uv=[u[::-1] for u in uv])
    h = lambda u, v: ((u - .5) * (W + 2.4), 21.3 - .1 * math.sin(u * 18) - v * (1.6 + .55 * abs(math.sin(u * math.pi * 9))), D / 2 + 3.32 + .12 * math.sin(u * 30) * v); e = pow(h, 72, 1); uv = [[(p[0] / 10, p[1] / 10) for p in e.v[list(q)]] for q in e.f]; m.d('s_plandeka', e, uv=uv); m.d('s_plandeka', Siatka(e.v - (0, 0, .03), [q[::-1] for q in e.f]), uv=[u[::-1] for u in uv])
    m.d('s_kabel', rura([(-W / 2, 24, -4), (-6, 21.8, 0), (-6, 20.6, 0)], .06, .8, 5)); m.d('s_kabel', rura([(-6, 21.8, 0), (6, 21.8, 0), (6, 20.6, 0)], .06, .8, 5))
    for x in (-6, 6): m.d('s_emalia', lathe([[.3, 1.0], [.5, .9], [1.6, .1], [1.64, -.05], [1.55, -.02], [.45, .7], [.3, .75]], 18), (x, 19.6, 0)); m.d('s_zarowka', sph(.42), (x, 19.4, 0))


TOWAR = [('radio_stare', -10.4, -1.5, 14), ('zegar_kominkowy', -6.2, -2.2, -8), ('walizka', 1.0, -2.8, 6), ('telefon', -3.0, 1.6, -20), ('ksiazki', -9.6, 2.4, 0), ('silnik', 6.8, -1.6, 34), ('puszka_kawy', 4.8, 2.6, 0), ('puszka_oleju', 9.6, 2.2, 0), ('szpula', 10.4, -1.8, 0), ('drobiazg_skrzynka', 1.6, 1.9, -9), ('butelka', 8.0, 2.4, 0)]


def zbuduj():
    wiadukt(); stragan()
    for k, (x, z, ry, ile_) in enumerate(((-7, -7, 6, 11), (22, -20, -52, 6), (-25, -26, 60, 5))):
        a = math.radians(ry); postaw('stragan', (C + x, 0, z), (0, ry, 0), cien=k == 0)
        for n, u, v, o in TOWAR[:ile_] if k == 0 else [TOWAR[(j * 3 + k) % 9] for j in range(ile_)]: postaw(n, (C + x + u * math.cos(a) + v * math.sin(a), 8.18, z - u * math.sin(a) + v * math.cos(a)), (0, ry + o, 0), cien=False)
    for n, x, y, z, o, sk in (('skrzynka', 13, 0, 1.5, 12, 1.3), ('skrzynka', 13.6, 3.5, 1.3, -10, 1.3), ('karton', 18, 0, 3.0, 25, 1.2), ('wiadro', 9.4, 0, 4.2, 0, 1.2), ('skrzynka', -23, 0, 4, 40, 1.4), ('telewizor', -23.2, 3.8, 4, 48, 1), ('smietnik', -30, 0, -10, 20, 1), ('smietnik', 31, 0, 8, 80, 1)): postaw(n, (C + x, y, z), (0, o, 0), sk, cien=False)
    m = Model('girlanda'); P = [np.array(q, float) for q in ((-35, 31, 0), (-12, 28, -4), (12, 31, 0), (35, 28, -6))]  # sznur żarówek pod sklepieniem
    for a, b in zip(P, P[1:]):
        m.d('s_kabel', lina(a, b, 3, .07, 14, 5))
        for t in np.linspace(.08, .92, 7): p = a + (b - a) * t; p[1] -= 12 * t * (1 - t); m.d('bakelit', wal(.14, .4, 7), p - (0, .25, 0)); m.d('s_zarowka', lathe([[0, -.62], [.25, -.4], [.2, -.05], [0, 0]], 8), p - (0, .42, 0))
    postaw('girlanda', (C, 0, -2), cien=False); postaw('girlanda', (C, 1, -24), (0, 180, 0), cien=False)
    for n, x in (('a', -50), ('b', 12), ('c', 70)): postaw('kamienica_' + n, (C + x, -.6, -92), cien=False)
    for n, x, y in (('kino', 6, 34), ('bilard', -24, 25), ('bar', 26, 25)): postaw('neon_' + n, (C + x, y, -90.4), cien=False)
    postaw('neon_hotel', (C - 14, 52, -87), (0, -50, 0), cien=False); postaw('latarnia', (C + 22, 0, -70), cien=False)
