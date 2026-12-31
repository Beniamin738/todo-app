"""Zaplecze (ściana z = 25) i kąt kartoteki (x -30..-14, z 12..25). Przód mebli zwrócony w -z."""
from lombard_wspolne import *
from lombard_rupiecie import _tarcza


def drzwiczki(m, x, y, w, h, z, mat, prawy=True): m.d(mat, bx(w - .1, h - .1, .3, .05), (x, y, z)); m.d(mat, bx(w - 1.1, h - 1.1, .12, .1), (x, y, z + .16)); m.d('brass', wal(.14, .3, 10), (x + (w / 2 - .45) * (1 if prawy else -1), y + h * .2, z + .3), (90, 0, 0))


def meble():
    m = Model('szafka_dolna'); g = 's_drewno_zielone'  # szer. 8, wys. 8.4, przód +z
    m.d(g, bx(8, 7.6, 4.6, .04), (0, 4.3, 0)); m.d('s_drewno_ciemne', bx(7.8, .6, 4.2, .02), (0, .3, 0)); [drzwiczki(m, s * 1.95, 3.3, 3.85, 5.2, 2.4, g, s < 0) for s in (-1, 1)]
    for s in (-1, 1): m.d(g, bx(3.75, 1.7, .3, .05), (s * 1.95, 7.05, 2.4)); m.d('brass', rura([(s * 1.95 - .6, 7.05, 2.5), (s * 1.95 - .6, 7.05, 2.85), (s * 1.95 + .6, 7.05, 2.85), (s * 1.95 + .6, 7.05, 2.5)], .07, .2, 6))
    m = Model('blat_zaplecza'); m.d('s_blat', bx(33.4, .6, 5.4, .1, 2), (0, 8.5, 0)); m.d('s_drewno_ciemne', bx(33.4, 1.2, .3, .05), (0, 9.4, -2.5)); m = Model('szafka_gorna'); m.d(g, bx(8, 6.2, 3, .05), (0, 0, 0)); m.d(g, bx(8.4, .4, 3.4, .1), (0, 3.2, .1))
    for s in (-1, 1):  # szyby w drzwiczkach
        for y in (-2.7, 2.6): m.d(g, bx(3.8, .7, .3, .04), (s * 1.95, y, 1.6))
        for q in (-1, 1): m.d(g, bx(.6, 5.9, .3, .04), (s * 1.95 + q * 1.6, 0, 1.6))
        m.d('s_szklo_rowki', bx(2.6, 4.8, .06, .01, 0), (s * 1.95, 0, 1.6)); m.d('brass', wal(.13, .3, 8), (s * .45, -1.4, 1.85), (90, 0, 0))
    for x in (-3.6, 4.6, 12.8, 21.0): postaw('szafka_dolna', (x, 0, 22.5), (0, 180, 0))
    postaw('blat_zaplecza', (8.7, 0, 22.4), (0, 180, 0)); postaw('szafka_gorna', (20.6, 20, 23.4), (0, 180, 0)); postaw('szafka_gorna', (-2.0, 20, 23.4), (0, 180, 0))
    m = Model('polka_chemii'); m.d('s_drewno_szare', bx(12, .4, 2.4, .06), (0, 0, 0)); [m.d('iron', rura([(x, -1.8, -1.1), (x, -1.8, -1.0), (x, -.25, 1.0)], .09, .3, 6)) for x in (-5, 5)]; postaw('polka_chemii', (9.3, 16.4, 23.7), (0, 180, 0)); r = np.random.default_rng(6)
    for i, (n, x) in enumerate((('butelka', 4.4), ('butelka', 5.6), ('puszka_oleju', 7.2), ('butelka', 8.7), ('sloik', 10.2), ('puszka_kawy', 11.7), ('butelka', 13.0), ('sloik', 14.3))): postaw(n, (x, 16.6, 23.7 + r.uniform(-.2, .2)), (0, 180 + r.uniform(-30, 30), 0), cien=False)


def wanna():
    m = Model('wanna_odrdzewiania'); W, H, D = 8.2, 4.4, 4.0  # akwarium z roztworem, elektrody, zasilacz
    for x in (-W / 2, W / 2):
        for z in (-D / 2, D / 2): m.d('s_metal_czarny', bx(.22, H + .2, .22, .03), (x, H / 2, z))
        for y in (.1, H): m.d('s_metal_czarny', bx(.24, .24, D, .03), (x, y, 0))
    for z in (-D / 2, D / 2):
        for y in (.1, H): m.d('s_metal_czarny', bx(W, .24, .24, .03), (0, y, z))
        m.d('s_szklo', Siatka([(-W / 2 + .1, .2, z), (W / 2 - .1, .2, z), (W / 2 - .1, H - .1, z), (-W / 2 + .1, H - .1, z)], [(0, 1, 2, 3)]))
    for x in (-W / 2, W / 2): m.d('s_szklo', Siatka([(x, .2, D / 2 - .1), (x, .2, -D / 2 + .1), (x, H - .1, -D / 2 + .1), (x, H - .1, D / 2 - .1)], [(0, 1, 2, 3)]))
    m.d('s_kapiel', bx(W - .3, 3.2, D - .3, .02, 0), (0, 1.85, 0)); m.d('s_drewno_szare', bx(.5, .3, D + 1.2, .05), (-2.6, H + .25, 0)); m.d('s_drewno_szare', bx(.5, .3, D + 1.2, .05), (2.6, H + .25, 0))
    for x, k in ((-2.6, 'copper'), (2.6, 'copper')): m.d(k, bx(.08, 3.6, 2.4, .02, 0), (x, 2.6, 0)); m.d('copper', pret((x, 4.2, 0), (x, 5.0, 0), .07, 6))
    m.d('s_drewno_szare', wal(.12, 6.4, 8), (0, H + .45, 0), (0, 0, 90)); m.d('iron', cog(16, .15, .2, {'spokes': 0, 'hole': .3}), (.2, 2.2, 0), (0, 25, 0)); m.d('steel', pret((.2, 3.4, 0), (.2, 4.8, 0), .03, 5)); m.d('iron', rura([(-1.4, 1.2, .6), (-.9, 2.8, .4), (-1.0, 3.6, 0)], .14, .5, 7)); m.d('steel', pret((-1.0, 3.6, 0), (-1.0, 4.8, 0), .03, 5)); r = np.random.default_rng(3)
    ico = lambda q: B.lathe([[0, -q], [q, 0], [0, q]], 6)
    for _ in range(30): x = r.choice([-2.45, 2.45, .2]) + r.normal(0, .3); m.d('s_szklo', ico(r.uniform(.03, .07)), (x, r.uniform(.5, 3.4), r.normal(0, .7)))
    postaw('wanna_odrdzewiania', (7.6, 8.8, 22.6), (0, 180, 0), cien=False)
    m = Model('zasilacz'); m.d('s_metal_szary', bx(3.0, 2.6, 2.2, .1), (0, 1.35, 0)); m.d('s_druki', druk('skala', 1.5, .95), (-.55, 1.8, 1.115)); m.d('czern', bx(.03, .7, .02, 0, 0), (-.4, 1.85, 1.125), (0, 0, -30)); m.d('bakelit', wal(.3, .3, 12), (.9, 1.9, 1.2), (90, 0, 0)); m.d('s_kontrolka', wal(.1, .08, 8), (.9, .75, 1.14), (90, 0, 0)); [m.d(k, wal(.13, .3, 8), (x, .6, 1.2), (90, 0, 0)) for x, k in ((-1.0, 'w_czerwony'), (-.4, 'black'))]
    m.d('w_czerwony', rura([(-1.0, .6, 1.3), (-1.0, .5, 1.9), (-2.6, .2, 2.0), (-3.6, 3.0, 1.2), (-4.1, 5.0, 0)], .07, .8, 6)); m.d('s_kabel', rura([(-.4, .6, 1.3), (-.4, .4, 2.2), (-3.0, .1, 2.4), (-6, 2.0, 2.9), (-9.3, 5.0, 0)], .07, .8, 6)); postaw('zasilacz', (14.2, 8.8, 23.0), (0, 180, 0)) if False else postaw('zasilacz', (.9, 8.8, 22.8), (0, 180, 0))


def reszta():
    m = Model('szlifierka')  # szlifierka stołowa z dwoma kamieniami
    m.d('s_metal_zielony', bx(3.0, .4, 2.0, .1), (0, .2, 0)); m.d('s_metal_zielony', bx(1.1, 1.2, 1.1, .15), (0, .9, 0)); m.d('s_metal_zielony', lathe([[0, -1.1], [.7, -1.1], [.9, -.8], [.9, .8], [.7, 1.1], [0, 1.1]], 20), (0, 2.1, 0), (0, 0, 90)); m.d('steel', wal(.12, 5.2, 8), (0, 2.1, 0), (0, 0, 90))
    for s, k in ((-1, 'stone'), (1, 'clay')): m.d(k, wal(1.25, .5, 28), (s * 2.1, 2.1, 0), (0, 0, 90)); m.d('steel', wal(.4, .6, 14), (s * 2.1, 2.1, 0), (0, 0, 90)); m.d('s_metal_zielony', przeciagnij(np.array([(s * 2.1, 2.1 + 1.42 * math.sin(a), 1.42 * math.cos(a)) for a in np.linspace(1.0, 4.2, 14)]), [(-.4, -.06), (.4, -.06), (.4, .06), (-.4, .06)])); m.d('steel', bx(.9, .1, .7, .02), (s * 2.1, 1.6, 1.55)); m.d('s_szklo', bx(.9, .04, .9, .01, 0), (s * 2.1, 3.5, 1.3), (40, 0, 0))
    postaw('szlifierka', (22.6, 8.8, 22.4), (0, 172, 0))
    m = Model('zlew'); m.d('s_emalia_biala', extr([(-2.6, -1.8), (2.6, -1.8), (2.6, 1.8), (-2.6, 1.8)], .3, {'bevel': .08, 'holes': [{'p': [(-2.2, -1.4), (2.2, -1.4), (2.2, 1.0), (-2.2, 1.0)]}]}), (0, 0, 0), (-90, 0, 0)); m.d('s_emalia_biala', B.shell(4.6, 1.8, 2.6, .12, 't', .1), (0, -.95, .2)); m.d('brass', rura([(0, 0, -1.4), (0, 2.8, -1.4), (0, 2.8, .1), (0, 2.1, .1)], .15, .7, 10)); [m.d('brass', wal(.12, .8, 8), (s * .8, .4, -1.4)) for s in (-1, 1)]; [m.d(k, bx(.8, .14, .14, .05), (s * .8, .85, -1.4)) for s, k in ((-1, 'cream'), (1, 'cream'))]; postaw('zlew', (16.5, 8.95, 22.4), (0, 180, 0))
    m = Model('wozek_narzedziowy'); K = 's_metal_czerwony'; m.d(K, bx(6.4, 7.2, 4.2, .08), (0, 5, 0)); m.d('s_guma', bx(6.5, .15, 4.3, .05), (0, 8.68, 0))
    for i, h in enumerate((.9, .9, 1.2, 1.5, 1.9)): y = 8.2 - sum((.9, .9, 1.2, 1.5, 1.9)[:i]) - h / 2; m.d(K, bx(6.0, h - .1, .2, .04), (0, y, 2.15 + (.8 if i == 1 else 0))); m.d('chrome', bx(5.6, .16, .16, .05), (0, y + h * .25, 2.32 + (.8 if i == 1 else 0)))
    m.d(K, bx(5.8, .7, .9, .02, 0), (0, 6.8, 2.4)); [m.d('s_guma', wal(.6, .4, 14), (x, .6, z), (0, 0, 90)) for x in (-2.7, 2.7) for z in (-1.6, 1.6)]; m.d('chrome', rura([(3.2, 7.6, -1.5), (4.0, 8.2, -1.5), (4.0, 8.2, 1.5), (3.2, 7.6, 1.5)], .12, .3, 8)); postaw('wozek_narzedziowy', (-10.6, 0, 21.6), (0, 168, 0))
    m = Model('plaszcz')  # płaszcz i kapelusz na wieszaku
    m.d('s_drewno_ciemne', bx(5, .8, .25, .06), (0, 0, .1)); [m.d('brass', rura([(x, 0, .2), (x, 0, .8), (x, .3, 1.0)], .07, .2, 6)) for x in (-1.6, 0, 1.6)]
    f = lambda u, v: ((u - .5) * (1.2 + 2.6 * min(1, v * 2.2) + .5 * v), -.2 - 9.8 * v, .35 + .5 * math.sin(math.pi * u) * (.6 + .6 * v) + .16 * math.sin(u * 26) * v + .1 * math.sin(u * 11 + v * 5)); m.d('plotno', dwustronna(pow(f, 26, 14)), (-1.3, .1, .1)); [m.d('plotno', przeciagnij(krzywa([(s * 1.4, -1.6, .7), (s * 1.75, -3.5, .8), (s * 1.6, -6.0, 1.0)], krok=.5), kolo(.42, 9), skala=lambda t: 1 - .25 * t), (-1.3, 0, .1)) for s in (-1, 1)]
    m.d('hair', lathe([[0, 1.0], [.5, 1.05], [.75, .9], [.85, .12], [1.5, .1], [1.56, .02], [1.5, .0], [.8, 0]], 24).skaluj(1, 1, .85), (1.7, .0, 1.3), (62, 0, 8)); m.d('velvet', ring(.86, .8, .22).skaluj(1, 1, .85), (1.7, .1, 1.5), (62, 0, 8)); postaw('plaszcz', (28.9 - .1, 17.4, 21.6), (0, -90, 0))


def kartoteka():
    m = Model('kartoteka'); g = 's_drewno'; W, H, D = 11.2, 12.0, 4.6; m.d(g, bx(W, H - 1.2, D, .06), (0, H / 2 + .4, 0)); m.d(g, bx(W + .5, .5, D + .6, .12, 2), (0, H + .05, 0)); m.d(g, bx(W + .3, 1.1, D + .2, .08), (0, .55, 0)); nx, ny = 5, 7; w, h = (W - .5) / nx, (H - 2) / ny
    for i in range(nx):
        for j in range(ny):
            x, y = (i - (nx - 1) / 2) * w, 1.55 + (j + .5) * h; o = 2.7 if (i, j) == (2, 4) else .35 if (i, j) in ((0, 2), (4, 5)) else 0; z = D / 2 + o
            m.d(g, bx(w - .16, h - .16, .24, .05), (x, y, z + .08)); m.d('brass', bx(1.25, .5, .06, .02), (x, y + .24, z + .21)); m.d('s_druki', druk(f'et{(i * 3 + j) % 5}', 1.05, .32), (x, y + .24, z + .246)); m.d('brass', rura([(x - .22, y - .22, z + .2), (x - .2, y - .36, z + .42), (x + .2, y - .36, z + .42), (x + .22, y - .22, z + .2)], .045, .1, 5))
            if o > 1:
                [m.d(g, bx(.12, h - .5, o, .02, 0), (x + s * (w / 2 - .2), y - .1, z - o / 2)) for s in (-1, 1)]; m.d(g, bx(w - .4, .1, o, .02, 0), (x, y - h / 2 + .25, z - o / 2))
                for k in range(17): m.d('papier' if k % 5 else 'w_czerwony', bx(w - .55, h - .5 + (.22 if k % 5 == 0 else (k * 7 % 3) * .05), .05, 0, 0), (x, y + .05, z - .25 - k * .145), (-8, 0, 0))
    postaw('kartoteka', (-22.6, 0, 22.5), (0, 180, 0))
    m = Model('szafa_akt'); K = 's_metal_zielony'; m.d(K, bx(4.6, 13, 6, .08), (0, 6.5, 0))
    for j in range(4): m.d(K, bx(4.3, 2.95, .2, .05), (0, 1.8 + j * 3.1, 3.05)); m.d('chrome', bx(1.5, .3, .3, .08), (0, 2.3 + j * 3.1, 3.25)); m.d('s_druki', druk(f'et{j}', 1.3, .4), (0, 2.9 + j * 3.1, 3.16))
    for z in (20.2, 15.4): postaw('szafa_akt', (-26.9, 0, z), (0, 90, 0))
    m = Model('tablica_sledcza'); W, H = 12, 7.6; m.d('cloth', bx(W, H, .2, .02), (0, 0, .1)); [m.d('s_drewno_ciemne', bx(W + .5, .45, .4, .08), (0, s * H / 2, .2)) for s in (-1, 1)]; [m.d('s_drewno_ciemne', bx(.45, H + .5, .4, .08), (s * W / 2, 0, .2)) for s in (-1, 1)]; r = np.random.default_rng(17)
    P = [('plan', .2, .4, 3.4, 3.4, -2), ('foto1', -4.4, 1.9, 1.7, 1.7, 5), ('foto2', -4.6, -1.0, 1.6, 1.6, -6), ('foto2', 4.3, 2.0, 1.6, 1.6, 4), ('gazeta', 4.2, -.9, 2.4, 2.4, -5), ('zaginal', -2.4, .7, 1.7, 1.7, 3), ('kartka', -2.5, -1.9, 1.5, 1.9, -4), ('rysunek', 2.6, 2.4, 1.4, 1.4, -7), ('kartka', 2.3, -2.5, 1.2, 1.4, 6), ('foto1', -.6, -2.6, 1.2, 1.2, -3)]; pin = []
    for n, x, y, w, h, a in P: m.d('s_druki', druk(n, w, h), (x, y, .215 + r.uniform(0, .02)), (r.uniform(-1.5, 1.5), 0, a)); p = (x, y + h * .42, .3); pin.append(p); m.d('w_czerwony', sph(.09), p)
    for a, b in ((1, 5), (5, 0), (0, 3), (3, 4), (0, 9), (9, 6), (2, 5), (7, 3), (0, 8)): m.d('s_czerwona_nic', pret(pin[a], pin[b], .022, 4))
    postaw('tablica_sledcza', (-22.6, 18.6, 24.85), (0, 180, 0)); postaw('ksiazki', (-19.4, 12.35, 23.0), (0, 180, 0), cien=False); postaw('telefon', (-26.4, 12.35, 22.6), (0, 200, 0), cien=False); postaw('karton', (-26.9, 13.0, 15.6), (0, 84, 0), cien=False); postaw('zegar_scienny', (-29.9, 20.5, 17.5), (0, 90, 0), cien=False); postaw('karton', (-15.4, 0, 22.8), (0, 170, 0)); postaw('skrzynka', (-15.4, 2.75, 22.8), (0, 188, 0))
    m = Model('kinkiet'); m.d('brass', lathe([[0, 0], [.6, 0], [.55, .15], [.2, .25], [0, .25]], 18), r=(90, 0, 0)); m.d('brass', rura([(0, 0, .2), (0, 0, 1.4), (0, 1.0, 2.2), (0, .5, 2.9)], .09, .8, 8)); m.d('s_emalia', lathe([[.2, .3], [.5, .22], [1.1, -.35], [1.15, -.5], [1.1, -.5], [.5, .1], [.2, .2]], 22), (0, .4, 2.9)); m.d('s_zarowka', B.sph(.3), (0, .05, 2.9)); postaw('kinkiet', (-22.6, 23.4, 24.9), (0, 180, 0), cien=False); postaw('kinkiet', (9.3, 21.4, 24.9), (0, 180, 0), cien=False)


def zbuduj(): meble(); wanna(); reszta(); kartoteka()
