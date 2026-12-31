"""Pokój lombardu: podłoga, ściany, boazeria, sufit z rurami, okna, drzwi z dzwonkiem, przepierzenie.
Wnętrze: x -30..30, z -25..25, y 0..28. Ściana z z = -25 wychodzi na ulicę; lewa część (x < -3) to sklep, prawa to warsztat."""
from lombard_wspolne import *

OKNO_W = (9.5, 27, 9.4, 22.6)   # okno warsztatu: x0, x1, y0, y1
OKNO_S = (-13.6, -4.4, 7.2, 22.6)  # witryna sklepu
DRZWI = (-24.6, -16.0, 0, 24.4)


def podloga():
    r = np.random.default_rng(3); m = Model('podloga'); x = -30.0
    m.d('s_guma', Siatka([(-30, -.35, -25.2), (30, -.35, -25.2), (30, -.35, 25), (-30, -.35, 25)], [(0, 3, 2, 1)]))
    while x < 29.9:
        w = min(1.52, 30 - x); z = -25.2 - r.uniform(0, 14)
        while z < 25:
            l = r.uniform(16, 30); a, b = max(z, -25.2), min(z + l, 25); z += l
            if b - a < .5: continue
            m.d('s_deski' if r.random() < .7 else 's_deski_b', bx(w - .045, .3, b - a - .04, .035), (x + w / 2, -.15 + r.normal(0, .012), (a + b) / 2), (r.normal(0, .02), 0, r.normal(0, .22)), os_=2)
            for q in (a + .35, b - .35):
                for e in (-.45, .45): m.d('iron', plane(.09, .09), (x + w / 2 + e, .004, q), (-90, 45, 0))
        x += 1.52


def panel_boazerii(m, x0, x1, y1=10.0, mat='s_boazeria'):
    """Odcinek boazerii w płaszczyźnie xy, lico w +z"""
    w = x1 - x0; c = (x0 + x1) / 2; n = max(1, round(w / 5)); m.d(mat, bx(w, y1 - .3, .12, .01), (c, (y1 - .3) / 2, .06)); m.d(mat, bx(w, 1.5, .4, .1), (c, .75, .2)); m.d(mat, bx(w, .35, .52, .1), (c, 1.6, .2)); m.d(mat, bx(w, .34, .62, .12), (c, y1 - .1, .26)); m.d(mat, bx(w, 1.0, .26, .04), (c, y1 - .8, .13)); m.d(mat, bx(w, .9, .26, .04), (c, 2.1, .13))
    for i in range(n + 1): x = x0 + (w * i / n); x = min(max(x, x0 + .4), x1 - .4); m.d(mat, bx(.8, y1 - 3.6, .25, .04), (x, y1 / 2 + .5, .13))
    for i in range(n):
        a, b = x0 + w * i / n + .8, x0 + w * (i + 1) / n - .8
        if b - a > 1: m.d(mat, bx(b - a, y1 - 4.6, .2, .14), ((a + b) / 2, y1 / 2 + .5, .1))


def sciany():
    a, b, c, d = OKNO_W; e, f, g, h = OKNO_S; i, j, _, k = DRZWI; hole = lambda x0, x1, y0, y1: {'p': [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]}
    m = Model('sciana_ulica'); o = [(-30, 0), (i, 0), (i, k), (j, k), (j, 0), (30, 0), (30, 28), (-30, 28)]; m.d('s_tynk', extr(o, .3, {'bevel': .02, 'holes': [hole(a, b, c, d), hole(e, f, g, h)]}), (0, 0, -25.15))
    for x0, x1, y0, y1 in (OKNO_W, OKNO_S, DRZWI):  # ościeża
        for q, w in (((x0 - .1, (y0 + y1) / 2, -26.1), (.2, y1 - y0, 1.7)), ((x1 + .1, (y0 + y1) / 2, -26.1), (.2, y1 - y0, 1.7)), (((x0 + x1) / 2, y1 + .1, -26.1), (x1 - x0, .2, 1.7))): m.d('s_tynk', bx(*w, .02), q)
    panel_boazerii(m, -30, i - .9); panel_boazerii(m, j + .9, e - .5, 7); panel_boazerii(m, e - .5, f + .5, 7); panel_boazerii(m, -2.4, 30, 7.4)
    for q in m.b[-1:]: pass
    # panele stoją w z = 0, a ściana w z = -25
    for n, (mat, gg, q) in enumerate(m.b):
        if mat == 's_boazeria': m.b[n] = (mat, gg.przesun(0, 0, -25), q)
    m = Model('sciany')
    for q, w in (((-31, 14, 0), (2, 28, 54)), ((31, 14, 0), (2, 28, 54)), ((0, 14, 26), (64, 28, 2))): m.d('s_tynk', bx(*w, .02), q)
    m = Model('boazeria'); panel_boazerii(m, -5, 5)
    for z in (-20, -10, 0, 10, 20): postaw('boazeria', (-30, 0, z), (0, 90, 0)); postaw('boazeria', (30, 0, z), (0, -90, 0))
    for x in (-25, -15, -5, 5, 15, 25): postaw('boazeria', (x, 0, 25), (0, 180, 0))
    for n in ('podloga', 'sciana_ulica', 'sciany'): postaw(n)


def sufit():
    m = Model('sufit'); m.d('s_sufit', bx(64, 1, 54, .02), (0, 28.5, 0))
    for z in (-16.5, -5.5, 5.5, 16.5): m.d('s_drewno_ciemne', bx(60, 1.5, 1.5, .08), (0, 27.25, z))
    m.d('s_drewno_ciemne', bx(60, .8, .35, .1), (0, 27.6, -24.85)); postaw('sufit')
    m = Model('rury')
    def obejma(x, y, z, r, os_='x'): m.d('s_zeliwo', wal(r * 1.25, .5, 14), (x, y, z), (0, 0, 90) if os_ == 'x' else (90, 0, 0) if os_ == 'z' else (0, 0, 0))
    m.d('s_rura', rura([(29.1, 0, -11.5), (29.1, 25.3, -11.5), (29.1, 25.3, -20), (-30, 25.3, -20)], .52, 1.3, 12)); [obejma(x, 25.3, -20, .52) for x in (-26, -14, -3, 8, 19)]; [obejma(29.1, y, -11.5, .52, 'y') for y in (3, 12, 21)]
    m.d('s_metal_czerwony', rura([(28.2, 0, -12.6), (28.2, 24.2, -12.6), (28.2, 24.2, -18.6), (4, 24.2, -18.6), (4, 26.9, -18.6)], .28, .8, 10)); [obejma(x, 24.2, -18.6, .28) for x in (6, 14, 24)]
    m.d('copper', rura([(-29.4, 0, -23.6), (-29.4, 26.2, -23.6), (-2.2, 26.2, -23.6), (-2.2, 24, -23.6), (8, 24, -23.6), (8, 26.2, -23.6), (29.5, 26.2, -23.6)], .13, .5, 8)); m.d('copper', rura([(-29.4, 0, -23.1), (-29.4, 25.8, -23.1), (29.5, 25.8, -23.1)], .13, .5, 8))
    m.d('s_rura', rura([(-20, 26.4, -25), (-20, 26.4, 25)], .8, 1, 14)); [obejma(-20, 26.4, z, .8, 'z') for z in (-19, -8, 3, 14)]
    for at, r in (((14, 24.2, -18.0), (90, 0, 0)), ((29.1, 14, -10.6), (90, 0, 0))):  # zawory
        m.d('s_metal_czerwony', tor(.75, .1), at); [m.d('s_metal_czerwony', pret((0, 0, 0), (.75 * math.cos(a), .75 * math.sin(a), 0), .06, 6), at) for a in (.3, 2.4, 4.5)]; m.d('brass', wal(.2, .9, 10), (at[0], at[1], at[2] - .3), r)
    m.d('s_kabel', rura([(-6, 28, -3), (-6, 26.4, -4), (-2, 26.4, -6), (13, 26.6, -13), (13, 28, -13)], .06, .6, 5)); postaw('rury', cien=False)
    m = Model('zarowka')  # goła żarówka na kablu, początek przy suficie
    m.d('s_kabel', rura([(0, 0, 0), (.04, -3, .03), (0, -5.6, 0)], .055, .5, 6)); m.d('bakelit', lathe([[0, -.1], [.45, -.1], [.45, .1], [.1, .3], [0, .3]], 14), (0, -.25, 0)); m.d('brass', lathe([[0, -7], [.2, -7], [.24, -6.2], [.2, -5.8], [.08, -5.5], [0, -5.5]], 12)); m.d('s_zarowka', lathe([[0, -8.6], [.25, -8.52], [.42, -8.2], [.42, -7.85], [.3, -7.4], [.19, -7.0], [0, -7.0]], 14))
    m.d('s_emalia', B.lathe([[.3, -5.9], [1.0, -6.1], [1.75, -6.9], [1.8, -7.05], [1.74, -7.05], [.95, -6.2], [.3, -6.0]], 20)); postaw('zarowka', (-15, 28, 5.5)); postaw('zarowka', (6, 28, 13), cien=False); postaw('zarowka', (-14, 28, -13), cien=False)


def rama(m, x0, x1, y0, y1, z, szer=.55, gl=.7, slupki=(), belki=(), mat='s_drewno_zielone', sl=.28):
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    for x in (x0 + szer / 2, x1 - szer / 2): m.d(mat, bx(szer, h, gl, .06), (x, cy, z))
    for y in (y0 + szer / 2, y1 - szer / 2): m.d(mat, bx(w - 2 * szer, szer, gl, .06), (cx, y, z))
    for x in slupki: m.d(mat, bx(sl, h - 2 * szer, gl * .7, .06), (x, cy, z))
    for y in belki: m.d(mat, bx(w - 2 * szer, sl, gl * .7, .06), (cx, y, z))


def okna():
    a, b, c, d = OKNO_W; m = Model('okno_warsztat'); rama(m, a, b, c, d, -26.3, .6, .8, [a + (b - a) * k / 3 for k in (1, 2)], [c + (d - c) * .68], 's_metal_czarny', .3)
    m.d('s_drewno_ciemne', bx(b - a + 1.4, .4, 2.6, .1), ((a + b) / 2, c - .1, -25.1)); m.d('s_drewno_ciemne', bx(b - a + 1.0, .7, .3, .08), ((a + b) / 2, c - .65, -24.85))
    for x in (a - .5, b + .5): m.d('s_drewno_ciemne', bx(1, d - c + 1.2, .35, .08), (x, (c + d) / 2 + .4, -24.85))
    m.d('s_drewno_ciemne', bx(b - a + 2.4, 1.1, .45, .1), ((a + b) / 2, d + .55, -24.8)); m.d('brass', rura([(18.6, 13, -25.8), (18.6, 13, -25.5), (18.6, 14.2, -25.5)], .09, .2, 8)); postaw('okno_warsztat')
    m = Model('szyba_warsztat'); m.d('s_szyba', Siatka([(a + .5, c + .5, 0), (b - .5, c + .5, 0), (b - .5, d - .5, 0), (a + .5, d - .5, 0)], [(0, 1, 2, 3)]), (0, 0, -26.45)); postaw('szyba_warsztat', cien=False)
    a, b, c, d = OKNO_S; m = Model('witryna'); rama(m, a, b, c, d, -26.3, .55, .8, [], [d - 3.4], 's_drewno_zielone', .35); m.d('s_drewno_ciemne', bx(b - a + 1, .4, 4.2, .1), ((a + b) / 2, c - .1, -24.4))
    for x in (a - .45, b + .45): m.d('s_drewno_ciemne', bx(.9, d - c + 1, .35, .08), (x, (c + d) / 2 + .3, -24.85))
    m.d('s_drewno_ciemne', bx(b - a + 2.2, 1.1, .45, .1), ((a + b) / 2, d + .5, -24.8)); m.d('s_zloto', napis('LOMBARD', 1.05, .02), ((a + b) / 2, d - 1.9, -26.52), (0, 180, 0)); m.d('s_zloto', napis('skup · naprawa · zastaw', .5, .02), ((a + b) / 2, c + 1.5, -26.52), (0, 180, 0))
    m.d('brass', pret((a + .5, c + 6.4, -25.5), (b - .5, c + 6.4, -25.5), .07)); r = np.random.default_rng(4)  # krótka zasłonka na mosiężnym pręcie
    m.d('s_firana', B.napraw(dwustronna(pow(lambda u, v: (a + .7 + u * 2.4, c + 6.3 - v * 5.6, -25.5 + .16 * math.sin(u * 34) + .05 * math.sin(v * 5 + u * 9)), 40, 6)))); postaw('witryna')
    m = Model('szyba_witryna'); m.d('s_szyba', Siatka([(a + .5, c + .5, 0), (b - .5, c + .5, 0), (b - .5, d - .5, 0), (a + .5, d - .5, 0)], [(0, 1, 2, 3)]), (0, 0, -26.4)); postaw('szyba_witryna', cien=False)
    m = Model('grzejnik')
    for i in range(13):
        x = (i - 6) * .62; m.d('s_metal_kremowy', bx(.42, 4.6, 1.0, .18, 2), (x, 3.1, 0)); m.d('s_metal_kremowy', wal(.26, .64, 8), (x, 1.2, 0), (0, 0, 90)); m.d('s_metal_kremowy', wal(.26, .64, 8), (x, 5, 0), (0, 0, 90))
    for x in (-3.4, 3.4): m.d('s_metal_kremowy', bx(.4, 1, 1, .1), (x, .5, 0))
    m.d('s_metal_kremowy', rura([(4, 1.2, 0), (4.8, 1.2, 0), (4.8, -.1, 0)], .16, .4, 8)); m.d('s_guma', wal(.35, .7, 8), (4.8, 1.2, 0), (0, 0, 90)); postaw('grzejnik', (-9.5, 0, -23.6))


def drzwi():
    a, b, _, d = DRZWI; m = Model('drzwi'); Z = -26.2; g = 's_drewno_zielone'
    for x in (a + .3, b - .3): m.d(g, bx(.6, d, 1.2, .08), (x, d / 2, Z))
    m.d(g, bx(b - a, .6, 1.2, .08), ((a + b) / 2, d - .3, Z)); m.d(g, bx(b - a, .5, 1.2, .08), ((a + b) / 2, 20.6, Z))
    for x in (a - .45, b + .45): m.d('s_drewno_ciemne', bx(.9, d + .9, .35, .08), (x, (d + .9) / 2, -24.85))
    m.d('s_drewno_ciemne', bx(b - a + 2.2, 1.1, .45, .1), ((a + b) / 2, d + .5, -24.8)); x0, x1 = a + .65, b - .65; c = (x0 + x1) / 2; w = x1 - x0
    for x in (x0 + .6, x1 - .6): m.d(g, bx(1.2, 20, .5, .06), (x, 10.2, Z + .1))
    for y, h in ((1.1, 1.8), (8.2, 1.4), (19.6, 1.2)): m.d(g, bx(w - 2.4, h, .5, .06), (c, y, Z + .1))
    m.d(g, bx(w - 2.3, 5.6, .3, .2), (c, 4.7, Z + .1)); m.d(g, bx(.3, 10, .3, .05), (c, 14, Z + .1)); m.d(g, bx(w - 2.4, .3, .3, .05), (c, 14, Z + .1))
    for x in (x0 + .5,):  # klamka z szyldem i zamek
        m.d('brass', bx(.6, 2.8, .1, .04), (x, 10.6, Z + .42)); m.d('brass', rura([(x, 11, Z + .4), (x, 11, Z + .95), (x + 1.3, 11, Z + .95)], .13, .3, 8)); m.d('czern', wal(.09, .05, 8), (x, 9.9, Z + .47), (90, 0, 0)); m.d('iron', bx(1, 1.6, .5, .05), (x + .15, 13.6, Z + .6)); m.d('brass', wal(.3, .3, 10), (x + .15, 13.6, Z + .95), (90, 0, 0))
    for y in (3, 10, 17.5): m.d('iron', wal(.16, 1.3, 8), (x1 + .05, y, Z + .4))
    m.d('brass', bx(2.2, .55, .08, .04), (c, 8.2, Z + .4)); m.d('iron', bx(w, .15, 1.1, .03), (c, .02, Z)); m.d('s_guma', bx(8, .16, 4.6, .06), (c, .08, -21.8)); [m.d('s_guma', bx(7.4, .1, .16, .03), (c, .19, -23.8 + k * .5)) for k in range(9)]
    m.d('s_druki', druk('znak_zamkniete', 3.0, 1.5), (c, 16.7, Z + .5)); m.d('czern', bx(3.1, 1.6, .06, .02, 0), (c, 16.7, Z + .46)); m.d('rope', pret((c - 1.4, 17.4, Z + .5), (c, 18.7, Z + .42), .03, 5)); m.d('rope', pret((c + 1.4, 17.4, Z + .5), (c, 18.7, Z + .42), .03, 5)); m.d('s_druki', druk('znak_otwarte', 3.0, 1.5), (c, 16.7, Z + .42), (0, 180, 0)); postaw('drzwi')
    m = Model('szyba_drzwi'); m.d('s_szyba', Siatka([(x0 + 1.1, 8.8, 0), (x1 - 1.1, 8.8, 0), (x1 - 1.1, 19.1, 0), (x0 + 1.1, 19.1, 0)], [(0, 1, 2, 3)]), (0, 0, Z)); m.d('s_szyba', Siatka([(a + .5, 20.8, 0), (b - .5, 20.8, 0), (b - .5, d - .5, 0), (a + .5, d - .5, 0)], [(0, 1, 2, 3)]), (0, 0, Z)); postaw('szyba_drzwi', cien=False)
    m = Model('dzwonek')  # na sprężystej taśmie nad drzwiami
    m.d('brass', rura([(0, 0, -.9), (0, 0, .2), (0, .7, .9), (0, .5, 1.7), (0, -.1, 1.9)], .07, .5, 8)); m.d('brass', bx(.8, 1.2, .1, .04), (0, 0, -.95)); m.d('brass', lathe([[.68, -1.5], [.74, -1.45], [.55, -1.0], [.42, -.5], [.3, -.2], [0, -.1], [0, -.2], [.25, -.28], [.36, -.55], [.48, -1.0], [.62, -1.42], [.68, -1.5]], 20), (0, 0, 1.9)); m.d('iron', sph(.14), (0, -1.45, 1.9)); m.d('iron', pret((0, -.3, 1.9), (0, -1.4, 1.9), .03, 5)); postaw('dzwonek', (-20.2, 22.6, -24.9))


def przepierzenie():
    m = Model('przepierzenie'); g = 's_boazeria'; z0, z1 = -24.8, -2.0  # w płaszczyźnie x = -3
    for z in (z0 + .5, -13.4, z1 - .5): m.d(g, bx(1.1, 28 if z > -3 else 23.4, 1.1, .1), (-3, 14 if z > -3 else 11.7, z))
    m.d(g, bx(.9, 1, z1 - z0, .1), (-3, 23.2, (z0 + z1) / 2)); m.d(g, bx(1.0, .6, z1 - z0, .1), (-3, 10, (z0 + z1) / 2)); m.d(g, bx(.5, 9.6, z1 - z0, .03), (-3, 4.9, (z0 + z1) / 2)); m.d(g, bx(.9, 1.4, z1 - z0, .1), (-3, .7, (z0 + z1) / 2))
    for a, b in ((z0 + 1, -13.9), (-12.8, z1 - 1)):
        c = (a + b) / 2
        for k in range(1, 3): m.d(g, bx(.35, 12.4, .35, .05), (-3, 16.4, a + (b - a) * k / 3))
        m.d(g, bx(.35, .35, b - a, .05), (-3, 19, c))
        for s in (-1, 1):
            for k in range(3): q = a + (b - a) * (k + .5) / 3; m.d(g, bx((b - a) / 3 - .9, 6.6, .12, .1), (-3 + s * .28, 5.6, q), (0, 90, 0))
    postaw('przepierzenie'); m = Model('szyby_przepierzenia')
    for a, b in ((z0 + 1, -13.9), (-12.8, z1 - 1)): n = 90; m.d('s_szklo_rowki', pow(lambda u, v, a=a, b=b: (-3 + .035 * math.sin(u * n / 2 * PI2 / 2), 10.3 + v * 12.4, a + u * (b - a)), n * 2, 1))
    postaw('szyby_przepierzenia', cien=False)


def zbuduj():
    podloga(); sciany(); sufit(); okna(); drzwi(); przepierzenie()
