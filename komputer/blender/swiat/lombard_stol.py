"""Stół warsztatowy pod oknem: blat, szuflady, mata, lampa na wysięgniku, imadło, tacka, szklanka, osełka, tablica z narzędziami, drobne rzeczy."""
from lombard_wspolne import *
X0, X1, Z0, Z1, Y = -1.0, 27.6, -24.5, -15.4, 8.0


def uchwyt(m, x, y, z, w=1.5):
    """Muszlowy uchwyt szuflady z mosiądzu, lico w +z"""
    m.d('brass', bx(w + .3, .75, .05, .03), (x, y, z + .02))
    g = pow(lambda u, v: (x + (u - .5) * w * math.sin(max(.25, v * 1.57 + .25)), y + .32 - .55 * v, z + .02 + .42 * math.sin(v * 2.4 + .25) * math.sin(u * math.pi) ** .5), 12, 6); m.d('brass', B.napraw(dwustronna(g)))
    for s in (-1, 1): m.d('brass', wal(.05, .05, 6), (x + s * (w / 2 + .06), y, z + .06), (90, 0, 0))


def szuflada(m, x, y, w, h, z, wysun=0.0, etykieta=None, mat='s_drewno'):
    m.d(mat, bx(w - .12, h - .12, .3, .06), (x, y, z + .15 + wysun)); m.d(mat, bx(w - .7, h - .7, .1, .05), (x, y, z + .33 + wysun)); uchwyt(m, x, y - .05, z + .38 + wysun)
    if etykieta: m.d('brass', bx(1.7, .62, .05, .02), (x, y + h * .3, z + .39 + wysun)); m.d('s_druki', druk(etykieta, 1.5, .44), (x, y + h * .3, z + .425 + wysun))
    if wysun > .3: [m.d(mat, bx(.12, h - .5, wysun + .5, .02), (x + s * (w / 2 - .25), y, z + wysun / 2)) for s in (-1, 1)]; m.d('wood', bx(w - .5, .1, wysun + .4, .01), (x, y - h / 2 + .35, z + wysun / 2))


def stol():
    m = Model('stol'); n = 5; sz = (Z1 - Z0) / n; cx, cz = (X0 + X1) / 2, (Z0 + Z1) / 2
    for i in range(n): m.d('s_blat', bx(X1 - X0 + (.06 if i % 2 else 0), .72, sz - .03, .07, 2), (cx, Y - .36, Z0 + sz * (i + .5)), os_=0)
    for x in (X0 - .1, X1 + .1): m.d('s_blat', bx(.55, .74, Z1 - Z0 + .06, .08, 2), (x, Y - .37, cz), os_=2)  # deski czołowe
    for x in (X0 + 1.2, X0 + 8.4, X1 - 8.4, X1 - 1.2):
        for z in (Z0 + 1, Z1 - .9): m.d('s_drewno', bx(1.1, 7.3, 1.1, .08), (x, 3.65, z))
        m.d('s_drewno', bx(.7, 1.2, Z1 - Z0 - 2.6, .05), (x, 1.2, cz))
    m.d('s_drewno', bx(X1 - X0 - 1.6, 1.3, .35, .05), (cx, 6.6, Z1 - .75)); m.d('s_drewno', bx(X1 - X0 - 1.6, 1.3, .35, .05), (cx, 6.6, Z0 + .8))
    for a, b in ((X0 + .9, X0 + 8.7), (X1 - 8.7, X1 - .9)):  # skrzynie szuflad
        w = b - a; c = (a + b) / 2; m.d('s_drewno', bx(w, 6.0, Z1 - Z0 - 2.4, .04), (c, 4.2, cz - .35))
        for k, (y, h) in enumerate(((6.35, 1.35), (4.8, 1.55), (2.55, 2.75))): szuflada(m, c, y, w - .3, h, Z1 - 1.62 + (.25 if k == 0 else 0), .9 if (k == 1 and a > 5) else 0, ['et0', 'et2', 'et4'][k] if a > 5 else None)
    for k in range(5): m.d('iron', wal(.14, .05, 8), (X0 + 2 + k * 5.9, Y + .01, Z0 + .5))
    postaw('stol'); r = np.random.default_rng(12)
    m = Model('mata'); g = bx(10.4, .1, 6.4, .04, 2); uv = [[(p[0] / 10.4 + .5, -p[2] / 6.4 + .5) for p in g.v[list(f)]] for f in g.f]; m.d('s_skora', g, uv=uv)
    for i in range(80):
        for s in (-1, 1): m.d('s_firana', bx(.085, .02, .022, .006, 0), ((i - 39.5) * .1275, .052, s * 3.05))
    for i in range(48):
        for s in (-1, 1): m.d('s_firana', bx(.022, .02, .085, .006, 0), (s * 5.05, .052, (i - 23.5) * .1275))
    postaw('mata', (15.5, Y + .05, -19.2))


def lampa():
    m = Model('lampa_warsztatowa'); P = [(8.6, Y, -23.4), (8.0, 14.6, -23.2), (12.2, 17.2, -21.2)]; o = np.array(P); K = 's_metal_zielony'  # zacisk, dwa ramiona, klosz
    m.d('iron', bx(1.3, .35, 1.6, .08), (8.6, Y + .18, -23.6)); m.d('iron', bx(1.1, .3, 1.2, .08), (8.6, Y - 1.0, -23.7)); m.d('iron', bx(.3, 1.4, .8, .06), (8.6, Y - .35, -24.5)); m.d('steel', wal(.14, 1.0, 10), (8.6, Y - 1.4, -23.5)); m.d(K, lathe([[0, .3], [.62, .3], [.62, .5], [.3, .75], [.26, 1.4], [0, 1.4]], 18), (8.6, Y, -23.4))
    for a, b in ((o[0] + (0, 1.2, 0), o[1]), (o[1], o[2])):
        a, b = np.array(a), np.array(b); u = (b - a) / np.linalg.norm(b - a); s = np.cross(u, (0, 0, 1.0)); s /= np.linalg.norm(s)
        for q in (-.17, .17): m.d(K, pret(a + s * q, b + s * q, .085, 8))
        c = a + u * 1.0; d = a + u * 2.9; n = 14; w = np.cross(u, s)  # sprężyna przy przegubie
        P2 = [c + (d - c) * t + (s * math.cos(t * n * PI2) + w * math.sin(t * n * PI2)) * .14 + w * .3 for t in np.linspace(0, 1, n * 8)]; m.d('steel', przeciagnij(np.array(P2), kolo(.03, 5)))
    for p in (o[0] + (0, 1.2, 0), o[1], o[2]): m.d('brass', wal(.3, .56, 14), p, (90, 0, 0)); m.d('steel', wal(.13, .75, 8), p, (90, 0, 0))
    ce = np.array((12.2, 15.2, -20.6)); m.d(K, pret(o[2], ce + (0, .9, 0), .1, 8))
    pr = [[.36, .95], [.42, .5], [.75, .32], [1.25, -.1], [1.62, -.75], [1.7, -.95], [1.66, -.98], [1.56, -.75], [1.2, -.14], [.72, .24], [.36, .42]]; R = (12, 0, -10); m.d(K, lathe(pr, 32), ce, R); m.d('s_emalia_biala', lathe([[1.655, -.985], [1.55, -.76], [1.19, -.16], [.7, .22], [.3, .34], [0, .34]][::1], 32).skaluj(.985), ce, R); m.d('brass', lathe([[0, .9], [.38, .9], [.38, 1.25], [.2, 1.4], [0, 1.4]], 16), ce, R)
    m.d('s_zarowka', lathe([[0, -.72], [.22, -.66], [.36, -.42], [.36, -.2], [.22, .12], [.16, .35], [0, .35]], 16), ce, R)
    m.d('s_kabel', rura([o[0] + (0, .8, -.2), (8.2, 11, -23.9), o[1] + (0, .3, -.4), (10, 16.3, -22.6), o[2] + (0, .2, -.2), ce + (0, 1.3, 0)], .05, .8, 6)); m.d('s_kabel', rura([(8.6, Y + .3, -24.2), (8.4, Y + .1, -24.6), (7.0, Y + .06, -24.4), (5, Y + .06, -24.6), (4, 5, -24.7)], .06, .5, 6)); postaw('lampa_warsztatowa', cien=False)


def imadlo():
    m = Model('imadlo'); K = 's_metal_zielony'  # oś z = kierunek szczęk do patrzącego
    m.d(K, lathe([[0, 0], [1.25, 0], [1.3, .1], [1.3, .3], [1.05, .45], [.8, .8], [0, .8]], 24)); [m.d('steel', wal(.16, .2, 6), (1.02 * math.cos(a), .42, 1.02 * math.sin(a))) for a in (.8, 2.3, 3.9, 5.5)]
    m.d(K, extr([(-1.3, .8), (1.0, .8), (1.15, 1.5), (.5, 1.9), (.5, 2.9), (-.35, 2.9), (-.5, 2.2), (-1.7, 1.9), (-1.7, 1.5)], 1.3, {'bevel': .1}), r=(0, -90, 0)); m.d(K, bx(1.5, .9, 1.2, .1, 2), (0, 2.5, .15)); m.d('steel', bx(1.7, .55, .16, .03), (0, 2.72, .82))
    m.d(K, bx(.75, .72, 3.2, .08, 2), (0, 1.65, 1.6)); m.d(K, bx(1.4, 1.75, .8, .12, 2), (0, 2.1, 1.7)); m.d('steel', bx(1.7, .55, .16, .03), (0, 2.72, 1.22))
    m.d('steel', wal(.2, 2.2, 12), (0, 1.2, 3.0), (90, 0, 0)); m.d('steel', B.thread(.2, .26, .12, 1.0), (0, 1.2, 2.6), (0, 90, 0)); m.d('steel', wal(.36, .5, 14), (0, 1.2, 4.0), (90, 0, 0)); m.d('steel', pret((-1.5, 1.75, 4.0), (1.3, .6, 4.0), .1, 8)); [m.d('steel', sph(.17), p) for p in ((-1.5, 1.75, 4.0), (1.3, .6, 4.0))]
    m.d('iron', bx(1.5, .3, .9, .06), (0, 2.75, -.9)); postaw('imadlo', (25.0, Y, -18.4), (0, 0, 0), ozdoba='imadlo')


def drobne():
    m = Model('tacka')  # emaliowana miseczka na części
    m.d('s_emalia_biala', lathe([[0, .0], [1.15, .0], [1.45, .1], [1.72, .42], [1.8, .46], [1.8, .5], [1.7, .49], [1.42, .18], [1.12, .08], [0, .08]], 36)); m.d('w_niebieski', tor(1.79, .035).obroc('x', math.pi / 2), (0, .48, 0)); postaw('tacka', (22.6, Y, -18.4))
    m = Model('szklanka'); m.d('s_szklo', lathe([[0, 0], [.36, 0], [.38, .06], [.45, 1.35], [.43, 1.35], [.36, .16], [0, .14]], 20)); m.d('s_woda', lathe([[0, .15], [.355, .17], [.415, 1.0], [0, 1.0]], 20)); m.d('s_drewno_ciemne', lathe([[0, -.1], [.62, -.1], [.64, -.05], [.6, -.005], [0, -.005]], 20)); postaw('szklanka', (21.9, Y + .1, -21.9), cien=False)
    m = Model('oselka'); m.d('s_drewno', bx(3.0, .5, 1.3, .08), (0, .25, 0)); m.d('stone', bx(2.2, .35, .85, .03), (0, .62, 0)); m.d('clay', bx(2.2, .16, .85, .02), (0, .46, 0)); [m.d('s_drewno', bx(.3, .3, 1.3, .06), (s * 1.3, .6, 0)) for s in (-1, 1)]; postaw('oselka', (6.0, Y, -17.2), (0, 14, 0))
    m = Model('organizer')  # szafka z małymi szufladkami
    m.d('s_metal_szary', bx(5.4, 3.6, 2.0, .06), (0, 1.8, 0))
    for i in range(6):
        for j in range(4): x, y = (i - 2.5) * .86, .5 + j * .86; m.d('s_szklo_brazowe' if (i * 7 + j * 3) % 5 else 'cream', bx(.76, .74, .12, .03), (x, y, 1.02)); m.d('black', bx(.26, .1, .12, .02, 0), (x, y - .08, 1.12)); m.d('s_druki', druk(f'et{(i + j) % 5}', .56, .16), (x, y + .2, 1.085))
    postaw('organizer', (2.6, Y, -23.3), (0, 6, 0))
    m = Model('sloik'); m.d('s_szklo', lathe([[0, 0], [.52, 0], [.56, .08], [.56, 1.1], [.42, 1.3], [.42, 1.45], [.39, 1.45], [.39, 1.28], [.52, 1.08], [.52, .1], [0, .08]], 16)); m.d('iron', wal(.45, .22, 16), (0, 1.5, 0)); r = np.random.default_rng(5)
    for _ in range(16): m.d('steel' if r.random() < .6 else 'brass', bx(.1, .1, .42, .02, 0), (*(r.uniform(-.3, .3, 1)), .16 + r.uniform(0, .6), r.uniform(-.3, .3)), tuple(r.uniform(0, 180, 3)))
    for p in ((6.9, Y, -23.6), (6.0, Y, -22.4), (23.6, Y, -23.4)): postaw('sloik', p, (0, 40 * p[0], 0), cien=False)
    m = Model('kubek_pedzli'); m.d('s_metal_kremowy', lathe([[0, 0], [.55, 0], [.58, .05], [.58, 1.3], [.62, 1.35], [.55, 1.35], [.54, .1], [0, .08]], 18))
    for i in range(7): a = i * .9; x, z = .28 * math.cos(a), .28 * math.sin(a); d = np.array((x * 1.5, 2.6 + .2 * (i % 3), z * 1.5)); m.d(['wood', 'red', 'black', 'steel', 's_drewno_ciemne'][i % 5], pret((x * .6, .1, z * .6), d, .07, 7)); m.d(['hair', 'cream', 'hair', 'steel', 'hair'][i % 5], lathe([[0, 0], [.09, 0], [.13, .25], [.04, .6], [0, .62]], 8), d)
    postaw('kubek_pedzli', (8.0, Y, -21.0))
    m = Model('zeszyt'); m.d('leather', bx(3.0, .08, 2.1, .02), (0, .04, 0)); m.d('papier', bx(2.8, .16, 1.95, .02), (0, .15, 0)); m.d('s_druki', druk('kartka', 1.36, 1.9), (-.7, .235, 0), (-90, 0, 0)); m.d('s_druki', druk('rysunek', 1.36, 1.9), (.7, .235, 0), (-90, 0, 0)); m.d('w_żółty', wal(.055, 1.6, 6), (.9, .3, .3), (0, 0, 78)); m.d('wood', wal(.0, .16, 6, .055), (1.75, .47, .3), (0, 0, 78)); postaw('zeszyt', (7.8, Y, -18.4), (0, 22, 0))
    B.JAKOSC = .3; m = Model('czesci_zegara'); r = np.random.default_rng(9)
    for i, (t, x, z) in enumerate(((28, 0, 0), (20, .9, .5), (32, -1.1, .45), (14, .3, .95))): m.d('brass' if i % 3 else 'steel', cog(t, .03 + .004 * (i % 2), .04, {'spokes': 5 if t > 24 else 0, 'hole': .04}), (x, .03 + .01 * i, z), (-90, 0, 0))
    m.d('steel', B.spiral(.12, .55, .05, 3), (1.7, .06, -.4)); [m.d('steel', bx(.06, .05, .5, .01, 0), (r.uniform(-1.6, 1.8), .03, r.uniform(-1.2, 1.2)), (0, r.uniform(0, 180), 0)) for _ in range(6)]; B.JAKOSC = .55; postaw('czesci_zegara', (19.9, Y + .01, -23.0), cien=False)
    m = Model('kubek'); m.d('s_emalia_biala', lathe([[0, 0], [.42, 0], [.46, .05], [.46, .98], [.43, .98], [.42, .1], [0, .08]], 20)); m.d('coffee', wal(.42, .03, 16), (0, .75, 0)); m.d('s_emalia_biala', tor(.27, .06, math.pi).obroc('z', -math.pi / 2), (.43, .5, 0)); postaw('kubek', (9.2, Y, -16.9), (0, -35, 0))
    m = Model('stojak_lutownicy'); m.d('iron', bx(1.6, .2, 1.0, .05), (0, .1, 0)); m.d('steel', B.coil(.24, .035, 1.7, 8), (-.1, 1.0, 0), (0, 0, 40)); m.d('w_czerwony', wal(.17, 1.5, 10), (.95, 1.95, 0), (0, 0, -50)); m.d('steel', wal(.1, 1.0, 8), (.1, 1.2, 0), (0, 0, -50)); m.d('s_kabel', rura([(1.5, 2.4, 0), (2.3, 2.6, .1), (2.6, .3, .4), (3.2, .06, .2)], .06, .5, 6)); m.d('wata', bx(.6, .25, .6, .08), (-.4, .3, .1)); postaw('stojak_lutownicy', (4.6, Y, -20.3), (0, 25, 0))


def tablica():
    """Drewniana tablica z obrysami i narzędziami, lico w +z, środek w (0, 0, 0)"""
    m = Model('tablica_narzedzi'); W, H = 9.8, 12.2; m.d('s_drewno_szare', bx(W, H, .25, .04), (0, 0, .12)); [m.d('s_drewno_ciemne', bx(W + .4, .5, .4, .06), (0, s * H / 2, .2)) for s in (-1, 1)]; [m.d('s_drewno_ciemne', bx(.5, H + .4, .4, .06), (s * W / 2, 0, .2)) for s in (-1, 1)]; Z = .42
    def hak(x, y): m.d('iron', rura([(x, y, .2), (x, y, .62), (x, y + .16, .66)], .035, .08, 5))
    for i in range(6):  # klucze płaskie od największego
        L = 3.4 - i * .33; k = L / 3.4; x = -4.1 + i * .82; y = 4.9 - L / 2; o = [(-.16 * k, -L / 2 + .3 * k), (.16 * k, -L / 2 + .3 * k), (.15 * k, L / 2 - .5 * k), (.42 * k, L / 2 - .1 * k), (.3 * k, L / 2 + .3 * k), (.16 * k, L / 2 + .3 * k), (.17 * k, L / 2 - .02 * k), (-.17 * k, L / 2 - .02 * k), (-.16 * k, L / 2 + .3 * k), (-.3 * k, L / 2 + .3 * k), (-.42 * k, L / 2 - .1 * k), (-.15 * k, L / 2 - .5 * k)]
        m.d('steel', extr(o, .1, {'bevel': .02}), (x, y, Z)); m.d('steel', ring(.36 * k, .2 * k, .12).obroc('x', math.pi / 2), (x, y - L / 2, Z)); hak(x, y + L / 2 - .5)
    for x, k in ((1.4, 1.0), (2.8, .78)):  # młotki
        m.d('wood', lathe([[0, -1.8], [.17, -1.75], [.2, -1.2], [.13, 0], [.11, 1.3], [0, 1.3]], 10).skaluj(1, 1, .7), (x, 3.0, Z), sk=k); m.d('s_zeliwo', bx(1.5, .42, .42, .07), (x, 3.0 + 1.35 * k, Z), sk=k); m.d('steel', wal(.27, .16, 12), (x + .82 * k, 3.0 + 1.35 * k, Z), (0, 0, 90), sk=k); hak(x - .22, 3.9); hak(x + .22, 3.9)
    m.d('steel', extr([(-2.4, -.15), (2.2, -.7), (2.3, .35), (-2.4, .12)], .035, {'bevel': .008}), (-2.0, -.2, Z), (0, 0, 3)); m.d('wood', extr([(-.2, -.9), (.55, -.75), (.8, .1), (.5, .75), (-.25, .6)], .3, {'bevel': .08, 'holes': [{'p': [(.1, -.45), (.4, -.4), (.5, .1), (.3, .35), (.05, .3)]}]}), (.7, -.35, Z), (0, 0, 3)); hak(-3.6, 0); hak(.75, .1)  # piła
    for x, k in ((3.4, 1.0), (4.25, .8)):  # kombinerki
        for s in (-1, 1): m.d(['w_czerwony', 'black'][int(k < 1)], rura([(x + s * .03, -.6 * k, Z), (x + s * .28 * k, -1.1 * k, Z), (x + s * .22 * k, -2.3 * k, Z)], .1 * k, .3, 7)); m.d('iron', extr([(0, -.7), (.16, -.6), (.2, -.1), (.1, .6), (0, .6)], .16, {'bevel': .03}).skaluj(s * k, k, 1), (x + s * .012, 0, Z))
        m.d('steel', wal(.14 * k, .24, 10), (x, -.45 * k, Z), (90, 0, 0)); hak(x, .7 * k)
    m.d('s_drewno_ciemne', bx(8.6, .3, .9, .05), (0, -3.2, .6))
    for i in range(12):  # wkrętaki, dłuta i pilniki w listwie
        x = -3.9 + i * .71; k = .8 + .35 * ((i * 7) % 5) / 5; m.d(['w_czerwony', 'wood', 'w_żółty', 'wood', 'black', 'w_zielony'][i % 6], lathe([[0, .1], [.12, .1], [.17, .3], [.2, .8], [.16, 1.2], [0, 1.28]], 10), (x, -3.1, .62), sk=(1, k, 1)); m.d('steel', wal(.05 if i % 3 else .08, 1.5 * k, 7), (x, -3.3 - .72 * k, .62))
    m.d('steel', tor(.55, .05), (-3.9, -5.2, Z)); m.d('brass', pret((-3.9, -4.65, Z), (-3.9, -4.3, Z), .06, 6)); m.d('steel', ring(.7, .56, .05).obroc('x', math.pi / 2), (4.1, -5.2, Z)); m.d('rope', tor(.8, .07), (2.2, -5.2, Z + .05)); m.d('rope', tor(.72, .07), (2.25, -5.15, Z + .15)); hak(2.2, -4.5); m.d('s_druki', druk('rysunek', 1.9, 1.9), (-.9, -5.0, .27), (0, 0, 4))
    postaw('tablica_narzedzi', (3.2, 16.9, -24.85))


def zbuduj():
    stol(); lampa(); imadlo(); drobne(); tablica()
