"""Lada z gablotą i kasą, półki wystawowe na 8 rzeczy, drobiazgi na ladzie."""
from lombard_wspolne import *
from lombard_rupiecie import _tarcza
YL = 10.2


def lada():
    m = Model('lada'); x0, x1, z0, z1 = -29.9, -3.7, 2.6, 8.2; g0, g1 = x0 + .2, -16.0; g = 's_mahon'  # klient stoi od -z
    m.d(g, bx(x1 - x0, 1.0, z1 - z0 - .6, .05), ((x0 + x1) / 2, .5, (z0 + z1) / 2)); m.d(g, bx(g1 - g0, 4.6, z1 - z0 - .3, .06), ((g0 + g1) / 2, 3.2, (z0 + z1) / 2)); w = x1 - g1
    m.d(g, bx(w, 8.6, .5, .05), ((g1 + x1) / 2, 5.3, z0 + .4)); [m.d(g, bx(.5, 8.6, z1 - z0 - .4, .05), (x, 5.3, (z0 + z1) / 2)) for x in (g1 + .25, -9.6, x1 - .25)]; [m.d('s_drewno', bx(w - .6, .3, z1 - z0 - 1, .03), ((g1 + x1) / 2, y, (z0 + z1) / 2)) for y in (1.2, 5.4)]
    for i in range(5): c = g1 + (i + .5) * w / 5; m.d(g, bx(w / 5 - .7, 6.4, .2, .14), (c, 5.4, z0 + .1))
    for i in range(3): c = g0 + (i + .5) * (g1 - g0) / 3; m.d(g, bx((g1 - g0) / 3 - .8, 3.2, .2, .14), (c, 3.2, z0 + .1)); m.d(g, bx((g1 - g0) / 3 - .3, 3.8, .2, .08), (c, 3.2, z1 - .1)); m.d('brass', wal(.16, .3, 10), (c + 1.4, 3.2, z1 + .1), (90, 0, 0))
    m.d('s_mahon', bx(w + .5, .6, z1 - z0 + .5, .12, 2), ((g1 + x1) / 2, YL - .3, (z0 + z1) / 2)); m.d('leather', bx(w - 3, .05, z1 - z0 - 1.6, .02), ((g1 + x1) / 2 - .4, YL + .01, (z0 + z1) / 2))
    c, gw, d = (g0 + g1) / 2, g1 - g0, z1 - z0 - .3; cz = (z0 + z1) / 2  # szkielet gabloty
    for x in (g0 + .12, g1 - .12):
        for z in (cz - d / 2 + .12, cz + d / 2 - .12): m.d('brass', bx(.24, 4.6, .24, .04), (x, 7.8, z))
        m.d('brass', bx(.24, .24, d, .04), (x, YL - .14, cz))
    for z in (cz - d / 2 + .12, cz + d / 2 - .12): m.d('brass', bx(gw, .24, .24, .04), (c, YL - .14, z)); m.d('brass', bx(gw, .2, .2, .04), (c, 5.6, z))
    m.d('velvet', bx(gw - .5, .12, d - .5, .03), (c, 5.58, cz)); m.d('s_szklo', bx(gw - .6, .08, d * .55, .02, 0), (c, 7.9, cz - .9)); postaw('lada')
    m = Model('lada_szklo')
    for z in (cz - d / 2 + .1, cz + d / 2 - .1): m.d('s_szklo', Siatka([(g0 + .2, 5.7, z), (g1 - .2, 5.7, z), (g1 - .2, YL - .2, z), (g0 + .2, YL - .2, z)], [(0, 1, 2, 3)]))
    m.d('s_szklo', Siatka([(g0, YL, cz - d / 2), (g1, YL, cz - d / 2), (g1, YL, cz + d / 2), (g0, YL, cz + d / 2)], [(3, 2, 1, 0)])); postaw('lada_szklo', cien=False)
    m = Model('swiecidelka'); r = np.random.default_rng(21)  # zawartość gabloty: zegarki, pierścionki, medale, aparat, nóż
    for i in range(9):
        x = -28.6 + i * 1.35 + r.uniform(-.2, .2); z = cz + 1.3 + r.uniform(-.4, .4); y = 5.72; k = ['gold', 'steel', 'brass'][i % 3]
        if i % 3 == 0: m.d(k, lathe([[0, 0], [.42, 0], [.46, .08], [.42, .16], [.38, .17], [0, .17]], 18), (x, y, z), (20, 0, 0)); m.d('s_druki', _tarcza(.37), (x, y + .18, z + .06), (-70, 0, 0)); m.d(k, tor(.1, .03), (x, y + .03, z - .6), (90, 0, 0)); m.d(k, tor(.9, .025, 4.2), (x + .5, y + .02, z - .5), (90, 0, 40))
        elif i % 3 == 1: m.d('black', bx(1.0, .45, .8, .08), (x, y + .22, z)); [m.d('gold', tor(.13, .028), (x + s * .25, y + .52, z), (0, 30, 0)) for s in (-1, 1)]; m.d('ruby', B.sph(.06), (x + .25, y + .68, z))
        else: m.d('brass', wal(.36, .06, 14), (x, y + .05, z + .2)); m.d(['w_czerwony', 'w_niebieski', 'w_zielony'][i % 3 + (i > 5) - 2], bx(.4, .03, .8, .01, 0), (x, y + .03, z - .45))
    for i, x in enumerate((-27.4, -24.6, -21.5, -18.4)):
        y, z = 7.95, cz - .9
        if i % 2: m.d('black', bx(1.6, 1.0, .7, .1), (x, y + .5, z)); m.d('chrome', bx(1.62, .25, .72, .05), (x, y + 1.02, z)); m.d('black', wal(.36, .5, 16), (x, y + .48, z + .5), (90, 0, 0)); m.d('window', wal(.26, .02, 14), (x, y + .48, z + .76), (90, 0, 0)); m.d('chrome', tor(.34, .03), (x, y + .48, z + .75))
        else: m.d('s_mahon', bx(2.2, .2, 1.4, .04), (x, y + .1, z)); m.d('steel', extr([(-.9, 0), (.4, -.1), (.9, .05), (.4, .13), (-.9, .1)], .05, {'bevel': .01}), (x, y + .24, z), (-90, 0, 12)); m.d('s_drewno_ciemne', bx(.8, .16, .24, .06), (x - .9, y + .28, z), (0, 12, 0))
    postaw('swiecidelka', cien=False)


def kasa():
    m = Model('kasa'); K = 's_metal_czarny'  # przód (klawisze) w +z
    m.d(K, bx(4.4, 1.2, 4.2, .1, 2), (0, .6, 0)); m.d(K, bx(4.0, .8, .1, .05), (0, .6, 2.12)); m.d('brass', bx(1.0, .24, .2, .06), (0, .6, 2.25)); m.d('brass', bx(4.5, .16, 4.3, .05), (0, 1.25, 0))
    pr = [(-1.9, 1.3), (1.7, 1.3), (1.6, 1.8), (.7, 2.5), (.2, 3.2), (-.1, 4.4), (-1.5, 4.4), (-1.9, 3.6)]; m.d(K, extr(pr, 4.0, {'bevel': .12}), r=(0, -90, 0)); [m.d('brass', extr([(a * .92 - .0, (b - 2.8) * .92 + 2.8) for a, b in pr], .06, {'bevel': .02}), (s * 2.02, 0, 0), (0, -90, 0)) for s in (-1, 1)]
    for i in range(7):  # klawisze w czterech rzędach
        for j in range(4): x = -1.35 + i * .45; z = 1.5 - j * .28; y = 1.95 + j * .24; m.d('steel', pret((x, y - .3, z - .1), (x, y + .1, z + .1), .035, 5)); m.d(['cream', 'cream', 'cream', 'w_czerwony'][int(i == 6) * 3], wal(.15, .06, 10), (x, y + .14, z + .12), (35, 0, 0))
    m.d(K, bx(3.6, 1.2, .9, .12, 2), (0, 4.9, -.8)); m.d('s_szklo', bx(3.1, .8, .05, .02, 0), (0, 4.9, -.33)); [m.d('cream', bx(.6, .66, .05, .02, 0), (-1.0 + i * .68, 4.9, -.42)) for i in range(4)]; [m.d('czern', napis(c, .42, .02), (-1.0 + i * .68, 4.9, -.385)) for i, c in enumerate('0750')]
    m.d('brass', bx(3.8, .14, 1.05, .05), (0, 5.55, -.8)); m.d('steel', wal(.12, .9, 8), (2.4, 2.6, .2), (0, 0, 90)); m.d('steel', pret((2.8, 2.6, .2), (2.8, 3.8, 1.0), .09, 8)); m.d('wood', lathe([[0, -.45], [.16, -.4], [.2, 0], [.14, .4], [0, .45]], 12), (3.1, 3.85, 1.03), (0, 0, 90)); postaw('kasa', (-6.6, YL, 5.0), (0, -8, 0))


def na_ladzie():
    m = Model('lampka_lada')  # biurowa lampka z zielonym kloszem, łańcuszek
    m.d('brass', lathe([[0, 0], [.95, 0], [1.0, .08], [.9, .2], [.35, .35], [.16, .6], [.12, 1.6], [.2, 1.8], [.12, 2.0], [.12, 3.2], [0, 3.2]], 22)); m.d('brass', rura([(0, 3.1, 0), (0, 3.6, 0), (0, 3.6, .3)], .1, .3, 8)); n = 16
    sk = lambda R: pow(lambda u, v: ((v - .5) * 3.0, 3.25 + R * math.sin(u * math.pi) * .75, .3 + R * math.cos(u * math.pi)), n, 1); m.d('s_szklo_zielone', B.napraw(sk(.75))); m.d('s_emalia_biala', sk(.71)); [m.d('brass', ring(.2, .05, .06), (s * 1.5, 3.5, .3), (0, 0, 90)) for s in (-1, 1)]; m.d('s_zarowka', wal(.13, 1.8, 10), (0, 3.42, .3), (0, 0, 90)); m.d('brass', pret((.8, 3.3, .55), (.8, 2.4, .56), .02, 4)); m.d('brass', sph(.06), (.8, 2.38, .56)); postaw('lampka_lada', (-10.9, YL, 3.6), (0, 10, 0), cien=False)
    m = Model('ksiega'); r = np.random.default_rng(2)
    for s in (-1, 1): m.d('papier', B.napraw(pow(lambda u, v, s=s: (s * u * 2.0, .12 + .22 * math.sin(min(1, u * 1.15) * math.pi) ** .6 * (1 - .4 * u), (v - .5) * 2.8), 8, 1)) if False else bx(2.0, .24, 2.8, .06), (s * 1.02, .18, 0), (0, 0, s * -2)); m.d('s_druki', druk('kartka', 1.85, 2.6), (s * 1.02, .315, 0), (-90, 0, 0))
    m.d('leather', bx(4.4, .06, 3.0, .02), (0, .03, 0)); m.d('black', lathe([[0, 0], [.03, .02], [.08, .5], [.09, 1.3], [.05, 1.6], [0, 1.62]], 8), (.5, .4, .9), (0, 30, 80)); postaw('ksiega', (-12.0, YL, 6.4), (0, 6, 0))
    m = Model('dzwonek_lada'); m.d('s_drewno_ciemne', wal(.75, .2, 20), (0, .1, 0)); m.d('brass', B.dome(.62, .5), (0, .3, 0)); m.d('brass', wal(.06, .3, 8), (0, .9, 0)); m.d('brass', wal(.14, .06, 10), (0, 1.05, 0)); postaw('dzwonek_lada', (-14.4, YL, 3.8))
    m = Model('szpikulec'); m.d('iron', wal(.55, .12, 16), (0, .06, 0)); m.d('steel', pret((0, .1, 0), (0, 2.2, 0), .03, 5)); [m.d('s_druki', druk('kartka', 1.0, .7), (0, .3 + i * .09, 0), (-90 + (i % 3 - 1) * 5, 0, i * 37)) for i in range(7)]; postaw('szpikulec', (-15.2, YL, 6.9), cien=False)


def polki():
    m = Model('polki_wystawowe'); g = 's_mahon'; L = 19.0  # wzdłuż x (na ścianie: wzdłuż z), głębokość 3.8, przód +z
    m.d(g, bx(L, 15.2, .25, .03), (0, 17.6, .12)); H = (10.6, 15.6, 20.6, 25.0)
    for y in H: m.d(g, bx(L + (.7 if y in (H[0], H[-1]) else 0), .42, 3.9, .1, 2), (0, y, 1.95)); m.d('brass', bx(L, .08, .06, .02, 0), (0, y - .12, 3.92))
    for i in range(5): x = (i - 2) * L / 4; m.d(g, bx(.4, 14.4, 3.7, .06), (x * .98, 17.8, 1.85)); m.d(g, extr([(0, 0), (3.2, 0), (2.8, -.5), (.6, -2.2), (0, -2.6)], .4, {'bevel': .06}), (x * .98, 10.4, .1), (0, -90, 0))
    m.d(g, bx(L + 1.2, .8, 4.3, .16, 2), (0, 25.4, 2.1))
    for i in range(4):
        x = (i - 1.5) * L / 4
        for y in (H[1], H[2], H[3]): m.d('brass', wal(.14, 2.6, 10), (x, y - .42, 3.3), (0, 0, 90)); m.d('s_zarowka', bx(2.3, .06, .12, .02, 0), (x, y - .56, 3.3))
    postaw('polki_wystawowe', (-29.9, 0, -11.0), (0, 90, 0)); P = []
    for y in (H[1], H[0]):
        for i in range(4): P.append(dict(pos=[-27.7, round(y + .22, 2), round(-11.0 + (i - 1.5) * L / 4 * .98, 2)], rot=[0, round(math.sin(math.radians(36)), 4), 0, round(math.cos(math.radians(36)), 4)], promien=1.75))
    DODATKI['polki'] = P; ry = 90
    for n, z, o in (('radio_stare', -18.2, 4), ('ksiazki', -11.8, 0), ('zegar_kominkowy', -8.6, 10), ('puszka_herbaty', -5.4, 0), ('telefon', -3.6, -8)): postaw(n, (-27.9, H[2] + .22, z), (0, ry + o, 0), cien=False)


def zbuduj(): lada(); kasa(); na_ladzie(); polki()
