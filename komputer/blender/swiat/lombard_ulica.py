"""Ulica za oknem: kamienice z neonami, mokry bruk, chodniki, latarnie, kable; fasada lombardu widziana z ulicy (kadr Menu).
Fasada lombardu: z = -27; jezdnia z -40..-92, y = -1.5; kamienice naprzeciwko: z = -104."""
from lombard_wspolne import *
from lombard_pokoj import OKNO_W, OKNO_S, DRZWI
YU = -1.5


def b0(m, mat, w, h, d, x, y, z): m.d(mat, bx(w, h, d, 0, 0).przesun(x, y, z))


def okno_k(m, x, y, w, h, z, los_, detal, rama='s_drewno_ciemne'):
    """Okno cofnięte w murze: tafla, rama, firanki, parapet"""
    q = los_.random(); mat = 's_okno_cieple' if q < .17 else 's_okno_blade' if q < .27 else 's_okno_zimne' if q < .32 else 's_okno_ciemne'; m.d(mat, plane(w, h), (x, y, z - 1.1))
    for s in (-1, 1): b0(m, rama, .3, h, .3, x + s * (w / 2 - .15), y, z - 1.0)
    b0(m, rama, .3, h, .3, x, y, z - 1.0); b0(m, rama, w, .3, .3, x, y + h * .2, z - 1.0)
    if q < .32:
        for s in (-1, 1): b0(m, 's_firana' if q < .27 else 's_kabel', w * los_.uniform(.12, .3), h, .06, x + s * w * .36, y, z - 1.08)
        if los_.random() < .5: b0(m, 's_kabel', w * .3, h * .35, .05, x + los_.uniform(-.2, .2) * w, y - h * .33, z - 1.07)  # sprzęty na parapecie
    b0(m, detal, w + 1.4, .45, 1.1, x, y - h / 2 - .2, z + .35); b0(m, detal, w + 1.6, .7, .6, x, y + h / 2 + .4, z + .1)
    for s in (-1, 1): b0(m, detal, .6, h, .35, x + s * (w / 2 + .35), y, z + .1)


def pietra(m, x0, x1, y0, n, hp, okien, z, mur, detal, los_, w=7.0, h=16.0, balkony=()):
    """Mur z cofniętymi oknami: filary i pasy"""
    W = (x1 - x0) / okien; xs = [x0 + W * (i + .5) for i in range(okien)]; kr = [x0] + [q for x in xs for q in (x - w / 2, x + w / 2)] + [x1]
    for p in range(n):
        y = y0 + p * hp; yo = y + 6 + h / 2; b0(m, mur, x1 - x0, 6, 2, (x0 + x1) / 2, y + 3, z - 1); b0(m, mur, x1 - x0, hp - 6 - h, 2, (x0 + x1) / 2, (y + 6 + h + y + hp) / 2, z - 1)
        for a, b in zip(kr[::2], kr[1::2]): b0(m, mur, b - a, h, 2, (a + b) / 2, yo, z - 1)
        for i, x in enumerate(xs):
            okno_k(m, x, yo, w, h, z, los_, detal)
            if (p, i) in balkony:
                b0(m, detal, w + 4, .6, 4.4, x, y + 5.4, z + 2.2)
                for q in np.linspace(-1, 1, 11): m.d('s_metal_czarny', pret((x + q * (w / 2 + 1.8), y + 5.7, z + 4.2), (x + q * (w / 2 + 1.8), y + 10.4, z + 4.2), .09, 4))
                for s in (-1, 1): m.d('s_metal_czarny', pret((x + s * (w / 2 + 1.8), y + 10.4, z), (x + s * (w / 2 + 1.8), y + 10.4, z + 4.2), .13, 5))
                m.d('s_metal_czarny', pret((x - w / 2 - 1.8, y + 10.4, z + 4.2), (x + w / 2 + 1.8, y + 10.4, z + 4.2), .13, 5))
        b0(m, detal, x1 - x0, .6, .7, (x0 + x1) / 2, y + .3, z + .25)


def kamienice():
    for nazwa, W, okien, mur, detal, z0, balk in (('kamienica_a', 66, 5, 's_fasada_a', 's_kamien', 41, {(0, 1), (0, 3), (1, 2)}), ('kamienica_b', 54, 4, 's_cegla_mokra', 's_kamien', 43, ()), ('kamienica_c', 60, 4, 's_fasada_b', 's_fasada_a', 47, {(1, 0), (1, 3)})):
        m = Model(nazwa); r = np.random.default_rng(z0); a, b = -W / 2, W / 2; pietra(m, a, b, 32, 3, 29, okien, 0, mur, detal, r, balkony=balk); top = 32 + 87
        b0(m, detal, W + 1.6, 1.6, 2.6, 0, top + .8, .4); b0(m, mur, W, 5, 1.6, 0, top + 4, -1); [b0(m, detal, .9, 1.4, 1.4, a + (i + .5) * W / 14, top - .6, .7) for i in range(14)]
        for s in (-1, 1): b0(m, mur, 1.5, top + 6, 26, s * (W / 2 - .75), (top + 6) / 2, -14)
        b0(m, 's_kabel', W - 3, top, 1, 0, top / 2, -5); n = 3; w = W / n  # parter: wystawy i brama
        for i in range(n + 1): b0(m, detal, 3.4, 30, 2.4, min(max(a + i * w, a + 1.7), b - 1.7), 15, -.8)
        b0(m, detal, W, 2.6, 2.6, 0, 30.8, -.6)
        for i in range(n):
            c = a + (i + .5) * w; iw = w - 3.6; mat = ['s_witryna', 's_okno_ciemne', 's_witryna_zimna'][i] if nazwa != 'kamienica_b' else ['s_okno_ciemne', 's_witryna', 's_okno_ciemne'][i]
            if i == 1 and nazwa == 'kamienica_a':  # brama
                b0(m, 's_drewno_ciemne', iw, 27, .6, c, 13.5, -1.6); [b0(m, 's_drewno_ciemne', iw / 2 - 1.2, 11, .5, c + s * iw / 4, y, -1.3) for s in (-1, 1) for y in (6.5, 19.5)]; b0(m, 's_metal_czarny', .5, 27, .8, c, 13.5, -1.2); continue
            b0(m, 's_drewno_zielone' if i % 2 else 's_mahon', iw, 5, .8, c, 2.5, -1.2); m.d(mat, plane(iw, 17), (c, 13.5, -1.6)); b0(m, 's_drewno_zielone' if i % 2 else 's_mahon', iw, 5.4, .9, c, 24.8, -1.1)
            [b0(m, 's_metal_czarny', .35, 17, .4, c + k * iw / 4, 13.5, -1.4) for k in (-2, -1, 0, 1, 2)]
            if mat == 's_okno_ciemne': [b0(m, 's_metal_szary', iw, .25, .3, c, 6 + k * 1.2, -1.2) for k in range(13)]  # żaluzja
            else:  # półki, towar i zasłona jako ciemne sylwetki
                [b0(m, 's_kabel', iw, .3, .1, c, y, -1.52) for y in (9.5, 14.2)]; b0(m, 's_firana', iw * .22, 17, .1, c - iw * .39, 13.5, -1.54); b0(m, 's_mahon', iw, 3.4, .1, c, 20.6, -1.53)
                for y in (9.6, 14.3, 5.2):
                    for _ in range(5): h = r.uniform(1.2, 3.6); b0(m, ['s_kabel', 's_metal_czarny', 's_mahon'][r.integers(3)], r.uniform(.7, 2.4), h, .12, c + r.uniform(-.24, .46) * iw, y + h / 2, -1.5)
            if i != 1: m.d('s_plandeka', B.napraw(dwustronna(pow(lambda u, v, c=c, iw=iw: (c + (u - .5) * iw, 22.5 - v * 3.6 - .25 * math.sin(u * math.pi) * v, .2 + v * 5.5), 6, 2))))
        for s in (-1, 1): m.d('s_metal_czarny', rura([(s * (W / 2 - 1.4), top - 1, .8), (s * (W / 2 - 1.4), 1.5, .8), (s * (W / 2 - 1.4), .5, 2)], .45, 1, 7))
    for n, x in (('b', -128), ('c', -70), ('a', -6), ('b', 55), ('c', 113), ('a', 177)): postaw('kamienica_' + n, (x, YU + .9, -104), cien=False)
    for n, x in (('c', 64), ('b', 122), ('b', -61), ('a', -122)): postaw('kamienica_' + n, (x, YU + .9, -27), (0, 180, 0), cien=False)
    postaw('kamienica_c', (-175, YU, -66), (0, 90, 0), cien=False); postaw('kamienica_a', (215, YU, -66), (0, -90, 0), cien=False)


def fasada():
    """Budowana przodem do +z, w odbiciu; ustawienie obraca ją do ulicy"""
    m = Model('fasada_lombardu'); r = np.random.default_rng(77); a, b, c, d = OKNO_W; e, f, g, h = OKNO_S; i, j, _, k = DRZWI; hole = lambda x0, x1, y0, y1: {'p': [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]}; mur = 's_cegla_mokra'; zi = 's_drewno_zielone'
    m.d(mur, extr([(-33, -1.5), (-j, -1.5), (-j, k), (-i, k), (-i, -1.5), (33, -1.5), (33, 32), (-33, 32)], .6, {'bevel': .02, 'holes': [hole(-b, -a, c, d), hole(-f, -e, g, h)]}), (0, 0, -.3))
    pietra(m, -33, 33, 32, 3, 29, 5, 0, mur, 's_kamien', r, balkony={(0, 0), (0, 3)}); b0(m, 's_kamien', 68, 1.6, 2.6, 0, 119.8, .4); b0(m, mur, 66, 4, 1.6, 0, 122, -1)
    x0, x1 = -f - 1.6, -i + 1.6; cx = (x0 + x1) / 2; sr = (-j - e) / 2  # drewniana oprawa sklepu
    m.d(zi, bx(x1 - x0 + 3, 4.6, 1.1, .1), (cx, 27.3, .5)); m.d(zi, bx(x1 - x0 + 4, .7, 2.0, .12), (cx, 29.9, .9)); m.d(zi, bx(x1 - x0 + 3.4, .4, 1.5, .1), (cx, 24.9, .7))
    for x in (x0 - .4, sr if sr > x0 else (-e + -j) / 2, x1 + .4): m.d(zi, bx(1.5, 26, .9, .1), (x, 11.5, .4)); m.d(zi, bx(1.9, 2.6, 1.2, .1), (x, -.1, .5)); m.d(zi, bx(1.0, 17, .3, .08), (x, 12.5, .85))
    m.d(zi, bx(f - e + .6, g + 1.0, .7, .08), (-(e + f) / 2, (g - 1.5) / 2 - .1, .3)); [m.d(zi, bx(3.8, 5.2, .3, .12), (-(e + f) / 2 + s * 2.3, 3, .6)) for s in (-1, 1)]; m.d('s_kamien', bx(f - e + 1.4, .5, 1.5, .08), (-(e + f) / 2, g - .2, .6)); m.d('s_kamien', bx(j - i + 3, 1.0, 4.4, .1), (-(i + j) / 2, -1.0, 1.6))
    m.d('s_kamien', bx(b - a + 2, .6, 1.4, .08), (-(a + b) / 2, c - .35, .5)); m.d('s_kamien', bx(b - a + 2, 1.4, .6, .08), (-(a + b) / 2, d + .7, .2))
    for q in (-31.8, 1.2): m.d('s_metal_czarny', rura([(q, 118, .8), (q, .6, .8), (q, -.4, 2.0)], .45, 1, 8)); [m.d('s_metal_czarny', wal(.62, .5, 8), (q, y, .8)) for y in (8, 30, 60)]
    m.d('s_druki', druk('jazz', 3.2, 4.2), (-3.0, 11.6, .06), (0, 0, 2)); m.d('s_druki', druk('zaginal', 2.6, 3.2), (-6.4, 13.5, .06), (0, 0, -3)); m.d('s_druki', druk('naprawa', 3.0, 3.8), (28.6, 13, .06)); postaw('fasada_lombardu', (0, 0, -27.0), (0, 180, 0))


def neony():
    def szyld(nazwa, tekst, h, mat, pion=False, ramka=None):
        m = Model('neon_' + nazwa); g = neon(tekst, h, pion=pion); lo, hi = g.v.min(0), g.v.max(0); w, H = hi[0] - lo[0], hi[1] - lo[1]; m.d(mat, g, (0, 0, .75))
        if ramka: q = [(-w / 2 - 1, -H / 2 - 1, .7), (w / 2 + 1, -H / 2 - 1, .7), (w / 2 + 1, H / 2 + 1, .7), (-w / 2 - 1, H / 2 + 1, .7)]; [m.d(ramka, pret(q[n], q[(n + 1) % 4], h * .035, 6)) for n in range(4)]
        m.d('s_metal_czarny', bx(w + 2.6, H + 2.6, .5, .1)); [m.d('s_metal_czarny', pret((s * w * .4, 0, -.2), (s * w * .4, 0, -1.6), .15, 5)) for s in (-1, 1)]
    szyld('lombard', 'LOMBARD', 3.2, 's_neon_bursztyn'); postaw('neon_lombard', (-14.4, 27.4, -28.7), (0, 180, 0), cien=False)
    szyld('bar', 'BAR', 6, 's_neon_czerwony', False, 's_neon_blekit'); szyld('hotel', 'HOTEL', 5, 's_neon_rozowy', True); szyld('kino', 'KINO MGŁA', 5, 's_neon_blekit', False, 's_neon_rozowy'); szyld('bilard', 'BILARD', 4, 's_neon_zielony'); szyld('zegary', 'ZEGARY', 3.6, 's_neon_rozowy', True); szyld('noc', 'NOC', 4.5, 's_neon_bursztyn')
    for n, p, ry in (('kino', (-2, 36, -102.4), 0), ('bar', (32, 26, -102.4), 0), ('hotel', (52, 56, -98), 65), ('bilard', (-34, 24, -102.4), 0), ('noc', (74, 24, -102.4), 0), ('noc', (13, 12.5, -101.6), 0), ('bilard', (30, 9.5, -101.6), 0), ('hotel', (-52, 60, -98), -65), ('zegary', (-39, 36, -31.5), 90), ('bar', (74, 26, -28.4), 180), ('zegary', (20, 30, -99), 70)): postaw('neon_' + n, p, (0, ry, 0), cien=False)


def jezdnia():
    m = Model('bruk'); [m.d('s_bruk', pow(lambda u, v, i=i: (i * 60 - 30 + u * 60, .7 * math.sin(v * math.pi), -40 - v * 52), 1, 10)) for i in range(-3, 4)]; postaw('bruk', (0, YU, 0), cien=False)
    for n in range(len(m.b)): q = m.b[n][2]; v = q['v0']; q['uv'] = [[(p[0] / 30, -p[2] / 30) for p in v[list(f)]] for f in m.b[n][1].f]
    m = Model('chodnik'); r = np.random.default_rng(5)  # odcinek 60 x 13, krawężnik od strony -z
    for i in range(6):
        for j in range(2): m.d('s_chodnik', bx(9.9, .8, 5.7, .1), (-25 + i * 10, .4 + r.normal(0, .03), 6.2 - j * 5.8 - 3.2 + .3), (r.normal(0, .15), 0, r.normal(0, .15)))
        m.d('s_kamien', bx(9.9, 1.2, 1.5, .15, 2), (-25 + i * 10, .35, -6.1))
    for x in (-120, -60, 0, 60, 120): postaw('chodnik', (x, YU, -33.2), cien=False); postaw('chodnik', (x, YU, -98.6), (0, 180, 0), cien=False)
    m = Model('latarnia'); K = 's_metal_czarny'; m.d(K, lathe([[0, 0], [1.4, 0], [1.4, .8], [1.0, 1.4], [.9, 4], [.55, 5], [.42, 6], [.36, 38], [0, 38]], 12)); m.d(K, rura([(0, 37, 0), (0, 44, 0), (0, 46, 3.5), (0, 44.5, 6)], .28, 4, 8)); m.d('s_emalia', lathe([[.4, 1.4], [.9, 1.2], [2.3, 0], [2.35, -.25], [2.2, -.2], [.8, 1.0], [.4, 1.1]], 18), (0, 43.2, 6)); m.d('s_latarnia', lathe([[0, -.7], [.7, -.5], [1.0, .2], [.7, .9], [0, 1.0]], 14), (0, 43.0, 6)); m.d(K, bx(.3, .3, 3, .05), (0, 36, 1.2)); [m.d(K, tor(.62, .12).obroc('x', math.pi / 2), (0, y, 0)) for y in (8, 20, 37)]
    for x, z, ry in ((37, -37.6, 180), (-46, -37.6, 180), (-14, -94, 0), (62, -94, 0)): postaw('latarnia', (x, YU + .7, z), (0, ry, 0), cien=False)
    m = Model('kable')
    for a, b, zw in (((-40, 56, -28), (-20, 60, -104), 5), ((-38, 57, -28), (30, 62, -104), 7), ((12, 58, -28), (40, 60, -104), 6), ((14, 57, -28), (-30, 55, -104), 8), ((-90, 62, -28), (-60, 58, -104), 6), ((50, 60, -28), (90, 58, -104), 6)): m.d('s_kabel', lina(a, b, zw, .14, 16, 4)); m.d('s_kabel', lina((a[0] + .8, a[1] + .4, a[2]), (b[0] + 2, b[1], b[2]), zw * 1.2, .1, 16, 4))
    m.d('s_kabel', lina((-46, 34, -37.6), (37, 34, -37.6), 5, .12, 24, 4)); postaw('kable', cien=False)
    m = Model('smietnik'); m.d('s_metal_szary', lathe([[0, 0], [2.0, 0], [2.4, 7], [2.45, 7.1], [0, 7.1]], 16)); [m.d('s_metal_szary', wal(2.05 + y * .057, .2, 16), (0, y, 0)) for y in (1, 3.4, 5.8)]; m.d('s_metal_szary', lathe([[2.6, 0], [2.65, .3], [1.6, .9], [0, 1.1]], 16), (.3, 7.0, .1), (4, 0, -5)); m.d('steel', rura([(-.6, 8.0, 0), (-.6, 8.6, 0), (.8, 8.5, 0), (.8, 7.9, 0)], .12, .3, 6)); postaw('smietnik', (4.6, YU + .8, -30.4), cien=False); postaw('smietnik', (33.4, YU + .8, -30.6), (0, 70, 0), cien=False)
    postaw('skrzynka', (-.4, YU + .8, -30), (0, 190, 0), 1.2, cien=False); postaw('karton', (-.2, YU + 4.0, -30.1), (0, 170, 0), 1.15, cien=False)
    m = Model('studzienka'); m.d('s_zeliwo', wal(3.0, .1, 24)); [m.d('s_zeliwo', bx(math.sqrt(max(.1, 8 - x * x)) * 2, .14, .3, .03, 0), (0, .02, x)) for x in np.arange(-2.4, 2.5, .6)]; postaw('studzienka', (4, YU + .62, -62), cien=False)


def bokeh():
    """Sznury żarówek nisko naprzeciwko okna: przy stole widać je jako rozmyte krążki"""
    for x, y, z, ry in ((22, -14, -97, 0), (8, -19, -100, 180), (-60, -12, -98, 0)): postaw('girlanda', (x, y, z), (0, ry, 0), cien=False)


def zbuduj(): bokeh(); kamienice(); fasada(); neony(); jezdnia()
