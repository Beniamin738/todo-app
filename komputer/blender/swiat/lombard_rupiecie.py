"""Regały i rupiecie: powtarzalne rzeczy ustawiane jako instancje (także na targu i w ladzie)."""
from lombard_wspolne import *


def modele():
    m = Model('regal')  # stalowy regał z drewnianymi półkami, szer. 12, gł. 4, przód +z
    for x in (-5.9, 5.9):
        for z in (-1.8, 1.8): m.d('s_metal_szary', bx(.35, 21, .35, .02), (x, 10.5, z))
        for y in (4, 12): m.d('s_metal_szary', pret((x, y, -1.8), (x, y + 6, 1.8), .06, 6))
    for y in (1.2, 6.2, 11.2, 16.0, 20.4): m.d('s_drewno_szare', bx(12.2, .35, 4.1, .05), (0, y, 0)); m.d('s_metal_szary', bx(12, .4, .1, .01, 0), (0, y - .3, 1.95))
    m = Model('karton'); m.d('papier', bx(3.6, 2.6, 2.8, .06), (0, 1.3, 0)); m.d('s_firana', bx(.5, 2.63, 2.83, .06, 0), (0, 1.3, 0)); m.d('papier', bx(1.7, .05, 2.7, .01, 0), (-2.4, 2.8, 0), (0, 0, 28)); m.d('papier', bx(1.7, .05, 2.7, .01, 0), (.92, 2.65, 0), (0, 0, 4)); m.d('s_druki', druk('et4', 1.4, .5), (1.05, 1.5, 1.42))
    m = Model('skrzynka')
    for y in (.45, 1.35, 2.25):
        for z in (-1.35, 1.35): m.d('s_drewno_szare', bx(4.4, .72, .18, .03), (0, y, z))
        for x in (-2.1, 2.1): m.d('s_drewno_szare', bx(.18, .72, 2.6, .03), (x, y, 0))
    for x in (-1.9, 1.9):
        for z in (-1.2, 1.2): m.d('s_drewno_szare', bx(.4, 2.7, .3, .03), (x, 1.35, z))
    m.d('s_drewno_szare', bx(4.2, .15, 2.6, .02), (0, .1, 0)); m.d('s_druki', druk('gwozdzie', 1.5, .7), (0, 1.35, 1.46)); m.d('s_brezent', B.klebek(1.7, .7, .95, .35, 3), (0, 1.9, 0))
    for n, e, k, h in (('puszka_kawy', 'kawa', 'w_czerwony', 1.6), ('puszka_oleju', 'olej', 'w_żółty', 2.1), ('puszka_herbaty', 'herbata', 'w_zielony', 1.3)):
        m = Model(n); R = .62; m.d(k, lathe([[0, 0], [R, 0], [R + .03, .05], [R, .1], [R, h - .1], [R + .03, h - .05], [R, h], [0, h]], 18)); m.d('s_druki', druk_walec(e, R + .008, 1.1, -75, 150), (0, h / 2, 0)); m.d('steel', wal(R * .9, .06, 16), (0, h + .02, 0))
    m = Model('radio_stare')  # ogólne radio lampowe, tyłem do ściany
    m.d('s_mahon', bx(4.4, 3.0, 2.0, .28, 2), (0, 1.6, 0)); m.d('s_drewno_ciemne', bx(4.5, .2, 2.1, .06), (0, .12, 0)); m.d('s_firana', bx(1.9, 1.9, .06, .1), (-1.0, 1.75, 1.0)); [m.d('brass', bx(.06, 1.9, .1, .02, 0), (-1.8 + i * .32, 1.75, 1.03)) for i in range(6)]; m.d('s_druki', druk('skala', 1.7, 1.1), (1.05, 2.15, 1.012)); m.d('brass', bx(1.8, .07, .08, .02, 0), (1.05, 2.72, 1.02)); [m.d('bakelit', wal(.28, .3, 14), (x, 1.05, 1.1), (90, 0, 0)) for x in (.55, 1.55)]; [m.d('brass', bx(.04, .24, .04, .01, 0), (x, 1.15, 1.26)) for x in (.55, 1.55)]
    m = Model('zegar_kominkowy'); m.d('s_drewno_ciemne', extr([(-1.5, 0), (1.5, 0), (1.45, .3), (1.2, .4), (1.2, 1.5)] + [(1.2 * math.cos(a), 1.5 + 1.2 * math.sin(a)) for a in np.linspace(0, math.pi, 13)[1:-1]] + [(-1.2, 1.5), (-1.2, .4), (-1.45, .3)], 1.1, {'bevel': .06}), (0, 0, 0)); m.d('s_druki', _tarcza(.8), (0, 1.5, .57)); m.d('brass', tor(.84, .07), (0, 1.5, .57)); m.d('czern', bx(.05, .55, .02, .01, 0), (.12, 1.72, .59), (0, 0, -25)); m.d('czern', bx(.035, .72, .02, .01, 0), (-.3, 1.62, .6), (0, 0, 68))
    m = Model('zegar_scienny'); m.d('s_metal_czarny', lathe([[0, 0], [1.75, 0], [1.8, .1], [1.75, .4], [1.6, .45], [1.55, .3], [0, .3]], 32), r=(90, 0, 0)); m.d('s_druki', _tarcza(1.55), (0, 0, .31)); m.d('czern', bx(.1, .95, .03, .02, 0), (.32, .3, .34), (0, 0, -48)); m.d('czern', bx(.07, 1.35, .03, .02, 0), (-.62, .12, .36), (0, 0, 80)); m.d('s_szklo', wal(1.56, .02, 24), (0, 0, .43), (90, 0, 0))
    m = Model('ksiazki'); r = np.random.default_rng(7); x = 0
    for i in range(9):
        w, h, d = r.uniform(.28, .6), r.uniform(1.9, 2.7), r.uniform(1.5, 1.9); k = ['w_czerwony', 'leather', 'w_zielony', 'w_niebieski', 'velvet', 'walnut'][r.integers(6)]; a = -14 if i == 8 else 0; m.d(k, bx(w, h, d, .04), (x + w / 2 + (.32 if a else 0), h / 2, 0), (0, 0, -a)); m.d('papier', bx(w * .8, h - .1, d, .01, 0), (x + w / 2 + (.32 if a else 0), h / 2 + .04, -.05), (0, 0, -a)); [m.d('s_zloto', bx(w * .8, .04, .02, .01, 0), (x + w / 2, h * q, d / 2)) for q in (.2, .8) if not a]; x += w + .02
    for i in range(3): m.d(['walnut', 'w_zielony', 'leather'][i], bx(2.4 - i * .2, .4, 1.7, .04), (x + 2.0, .2 + i * .41, 0), (0, 8 * i - 6, 0)); m.d('papier', bx(2.35 - i * .2, .3, 1.66, .01, 0), (x + 2.03, .2 + i * .41, .03), (0, 8 * i - 6, 0))
    m = Model('walizka'); m.d('leather', bx(5.0, 3.4, 1.5, .25, 2), (0, 1.75, 0)); m.d('s_drewno_ciemne', bx(5.06, .12, 1.56, .04, 0), (0, 2.3, 0)); [m.d('brass', bx(.7, .7, .3, .08), (sx * 2.25, y, sz * .65)) for sx in (-1, 1) for y in (.35, 3.15) for sz in (-1, 1)]; m.d('leather', rura([(-.7, 3.4, 0), (-.7, 3.9, 0), (.7, 3.9, 0), (.7, 3.4, 0)], .12, .3, 8)); [m.d('brass', bx(.4, .6, .1, .04), (x, 2.4, .78)) for x in (-1.5, 1.5)]
    m = Model('silnik'); m.d('s_metal_zielony', lathe([[0, -1.5], [.5, -1.5], [.9, -1.3], [1.05, -1.0], [1.05, 1.0], [.9, 1.3], [.5, 1.5], [0, 1.5]], 20), (0, 1.35, 0), (0, 0, 90)); [m.d('s_metal_zielony', bx(1.7, .1, 2.24, .03, 0), (0, 1.35, 0), (a, 0, 0)) for a in range(0, 180, 30)]; m.d('steel', wal(.15, 1.0, 10), (1.9, 1.35, 0), (0, 0, 90)); m.d('s_metal_zielony', bx(1.8, .3, 2.0, .06), (0, .15, 0)); m.d('s_metal_zielony', bx(.9, .6, .8, .08), (0, 2.5, 0)); m.d('copper', B.zwoje(.5, .9, 9, 14), (-2.4, .5, .3), (0, 0, 90))
    m = Model('telewizor'); m.d('s_drewno_ciemne', bx(4.6, 3.8, 2.6, .3, 2), (0, 2.1, 0)); m.d('s_metal_czarny', bx(3.3, 2.8, .12, .3, 2), (-.45, 2.2, 1.3)); m.d('window', pow(lambda u, v: (-.45 + (u - .5) * 2.9, 2.2 + (v - .5) * 2.35, 1.38 + .26 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2)), 10, 8)); [m.d('bakelit', wal(.24, .2, 12), (1.75, y, 1.38), (90, 0, 0)) for y in (3.1, 2.4)]; [m.d('czern', bx(.7, .05, .05, .01, 0), (1.75, .9 + i * .14, 1.32)) for i in range(6)]; [m.d('steel', pret((0, 4, -.4), (s * 1.6, 6.6, -.6), .035, 5)) for s in (-1, 1)]; m.d('bakelit', B.dome(.4, .25), (0, 3.98, -.4))
    m = Model('telefon'); m.d('bakelit', B.fazuj(B.napraw(Siatka([(-1.1, 0, -.9), (1.1, 0, -.9), (1.1, 0, .95), (-1.1, 0, .95), (-.7, 1.1, -.6), (.7, 1.1, -.6), (.7, .75, .2), (-.7, .75, .2)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)])), .15, 2)); m.d('bakelit', przeciagnij(krzywa([(-1.3, 1.25, -.25), (-.9, 1.6, -.25), (0, 1.72, -.25), (.9, 1.6, -.25), (1.3, 1.25, -.25)], krok=.2), kolo(.17, 9))); [m.d('bakelit', B.cyl(.32, .25, .26), (s * 1.3, 1.2, -.25)) for s in (-1, 1)]; m.d('s_emalia_biala', wal(.55, .05, 20), (0, .62, .62), (64, 0, 0)); m.d('brass', ring(.58, .5, .08), (0, .63, .63), (64, 0, 0)); [m.d('czern', wal(.075, .02, 8), (.38 * math.cos(a), .655 + .38 * math.sin(a) * .9, .655 - .38 * math.sin(a) * .42), (64, 0, 0)) for a in np.arange(.3, 5.6, .55)]
    m = Model('szpula'); [m.d('s_drewno_szare', wal(1.1, .15, 18), (0, y, 0)) for y in (.08, 1.4)]; m.d('copper', B.zwoje(.8, 1.15, 12, 18), (0, .74, 0)); m.d('copper', rura([(.8, .8, 0), (1.4, .5, .4), (1.6, .05, .9), (2.4, .04, .7)], .04, .3, 5))
    m = Model('wiadro'); m.d('s_metal_szary', lathe([[0, 0], [.95, 0], [1.3, 2.5], [1.36, 2.55], [1.28, 2.55], [.93, .08], [0, .08]], 20)); m.d('steel', przeciagnij(np.array([(1.32 * math.cos(a), 2.4 - .9 * math.sin(a) * .3, 1.32 * math.sin(a)) for a in np.linspace(0, math.pi, 14)]), kolo(.04, 5)))
    m = Model('butelka'); m.d('s_szklo_brazowe', lathe([[0, 0], [.42, 0], [.45, .06], [.45, 1.5], [.36, 1.85], [.16, 2.05], [.16, 2.4], [.2, 2.42], [.2, 2.55], [0, 2.55]], 16)); m.d('czern', wal(.2, .3, 10), (0, 2.6, 0)); m.d('s_druki', druk_walec('et2', .456, .34, -70, 140), (0, 1.0, 0))
    m = Model('butla'); m.d('s_metal_czerwony', lathe([[0, 0], [1.15, 0], [1.2, .1], [1.2, 9], [1.0, 9.8], [.5, 10.2], [.3, 10.3], [.3, 10.7], [0, 10.7]], 24)); m.d('brass', bx(.5, .7, .5, .08), (0, 11, 0)); m.d('brass', wal(.45, .2, 10), (0, 11.5, 0)); m.d('s_guma', rura([(.3, 11, 0), (1.5, 10.6, .3), (1.6, 4, .6), (1.3, 1.5, 1.4), (2.4, .15, 2.2)], .13, 1, 7)); m.d('brass', wal(.45, .2, 14), (.75, 11.3, .4), (90, 0, 0)); m.d('s_druki', _tarcza(.38), (.75, 11.3, .51))


def _tarcza(R):
    g = tarcza(R); k = .97
    from lombard_wspolne import _pole
    return Siatka(g.v, g.f, [_pole('tarcza', [((u - .5) * k + .5, (v - .5) * k + .5) for u, v in q]) for q in g.uv])


POLKI = [  # (półka regału, x, siatka, obrót)
    (0, -4.0, 'wiadro', 0), (0, -.6, 'silnik', 20), (0, 3.4, 'skrzynka', 4), (1, -3.6, 'telewizor', 8), (1, .6, 'puszka_oleju', 10), (1, 2.0, 'puszka_kawy', -20), (1, 4.2, 'szpula', 40), (2, -3.9, 'karton', -6), (2, .4, 'radio_stare', 6), (2, 3.8, 'zegar_kominkowy', -12), (3, -5.4, 'ksiazki', 0), (3, 1.9, 'puszka_herbaty', 30), (3, 4.2, 'telefon', -18), (4, -2.6, 'walizka', 3), (4, 2.9, 'karton', 12)]
WYS = [1.38, 6.38, 11.38, 16.18, 20.58]


def zbuduj():
    modele(); r = np.random.default_rng(3)
    for k, (x0, z0, ry, zam) in enumerate(((28.0, 1.5, -90, 0), (28.0, 14.5, -90, 1))):  # dwa regały przy ścianie x = 30
        postaw('regal', (x0, 0, z0), (0, ry, 0)); a = math.radians(ry)
        for p, x, n, o in POLKI:
            if zam: x = -x - (4 if n == 'ksiazki' else 0); p = (p + 2) % 4 if n not in ('walizka', 'telewizor') else p
            if zam and n in ('karton', 'zegar_kominkowy', 'telewizor'): continue
            postaw(n, (x0 + x * math.cos(a), WYS[p], z0 - x * math.sin(a)), (0, ry + o, 0), cien=False)
    postaw('zegar_scienny', (0, 0, 0)) if False else None
