"""Narzędzia mechanika i zegarmistrza. Końcówka w (0,0,0), +y od powierzchni"""
from narzedzia_wspolne import *


# ---------------------------------------------------------------- wkrętaki
def grot_ph(r=.03, dl=.3, mat='steel'):
    """Grot krzyżakowy: cztery żebra przechodzące w pręt, czubek w zerze"""
    n = 64; P, Q = [], []
    for y in [0, .008, .02, .034, .05, .07, .095, .12, .15, .19, .23, dl]:
        Ro = min(r, .011 + y * .62); w = min(1, max(0, (y - .1) / .13)); w = w * w * (3 - 2 * w); web = .006 + .006 * min(1, y / .1) + (r - .012) * w; q = []
        for i in range(n): f = i / n * PI2; c, s = abs(math.cos(f)), abs(math.sin(f)); m = min(c, s); a = min(Ro, web / max(m, 1e-3)); q.append((a * math.cos(f), a * math.sin(f)))
        P.append((0, y, 0)); Q.append(q)
    return Model().d(mat, lina(P, Q, kat=28))


def wkretak_0():
    m = Model(); m.wez(grot_ph(.032, .32)).d('steel', cyl(.032, .56), T(0, .6, 0)).d('steel', fazuj(cyl(.052, .09, None, 6), .008, 2), T(0, .84, 0))
    m.d('steel', lathe([[0, -.03], [.085, -.03], [.09, 0], [.08, .03], [0, .03]]), T(0, .9, 0))
    h = rowkowany([[0, .92], [.082, .92], [.1, .96], [.088, 1.02], [.1, 1.1], [.15, 1.22], [.158, 1.4], [.15, 1.6], [.155, 1.68], [.14, 1.76], [.1, 1.8], [0, 1.805]], 6, .026, 78, .42, 1.1, 1.7)
    h = gnij(h, lambda x, y, z: (x, y, z) if y < 1.7 else (x + .012 * (y - 1.7) * 10 * max(0, z) * 3, y - max(0, x + z - .1) * .22, z)); m.d('w_żółty', h); m.d('czern', lathe([[0, -.012], [.1015, -.012], [.1015, .012], [0, .012]]), T(0, 1.107, 0)); m.d('red', cyl(.062, .012), T(0, 1.806, 0)); m.d('w_żółty', napis('PH 2', .034, .006), R('x', -90), T(0, 1.811, 0)); return m.m(R('y', 20))


def wkretak_1():
    m = Model(); m.wez(grot_ph(.03, .2)).d('steel', fazuj(cyl(.0365, .16, None, 6), .003, 1), T(0, .27, 0)).d('steel', ring(.0335, .02, .02), T(0, .24, 0))
    m.d('chrome', lathe([[.036, 0], [.058, 0], [.062, .012], [.062, .2], [.05, .23], [.045, .5], [0, .5]]), T(0, .3, 0)); m.d('czern', radelko(.066, .1, 26, .009), T(0, .43, 0))
    m.d('chrome', cyl(.045, .3), T(0, .72, 0)); m.d('steel', napis('1/4"', .03, .004), T(0, 0, .0445), R('z', 90), T(0, .72, 0)); m.d('nickel', lathe([[0, 0], [.1, 0], [.125, .03], [.125, .06], [.11, .08], [0, .08]]), T(0, .85, 0))
    m.d('czern', radelko(.135, .11, 34, .012), T(0, .985, 0)); m.d('nickel', ring(.128, .1, .018), T(0, 1.05, 0))
    m.d('w_czerwony', rowkowany([[0, 1.055], [.12, 1.055], [.13, 1.1], [.165, 1.22], [.172, 1.4], [.165, 1.62], [.17, 1.75], [.15, 1.87], [.1, 1.92], [0, 1.925]], 3, .03, 72, .3, 1.15, 1.8))
    for i in range(3):  # gumowe wkładki z poprzecznymi nacięciami
        P = [(0, 1.17 + j * .0255, 0) for j in range(24)]; Q = []
        for j in range(24): r = .168 + .012 * math.sin(j / 23 * math.pi) - (.012 if j % 3 == 0 and 2 < j < 21 else 0); w = .3 * math.sin((j + 1) / 25 * math.pi) ** .4; Q.append([(r * math.sin(a), r * math.cos(a)) for a in np.linspace(-w, w, 9)] + [((r - .05) * math.sin(a), (r - .05) * math.cos(a)) for a in np.linspace(w, -w, 3)])
        g = lina(P, Q, kat=30); m.d('rubber', napraw(g), R('y', 60 + i * 120))
    m.d('czern', lathe([[0, 0], [.12, 0], [.115, .02], [0, .024]]), T(0, 1.91, 0))
    for s in (-1, 1): m.d('white', extr([(-.03, 0), (.01, .022), (.01, .009), (.035, .009), (.035, -.009), (.01, -.009), (.01, -.022)], .006, {'bevel': .001}), Sk(s, 1), T(s * .035, .003, .128), T(0, 1.075, 0))
    return m


def wiertarka(kol='w_niebieski', pro=False):
    """Wkrętarka: końcówka w zerze, oś wrzeciona pionowo, rękojeść w stronę +z"""
    m = Model(); m.wez(grot_ph(.03, .2)).d('steel', fazuj(cyl(.0365, .3, None, 6), .003, 1), T(0, .33, 0)).d('steel', ring(.034, .02, .025), T(0, .3, 0))
    for i in range(3): m.d('steel', fazuj(box(.03, .1, .05, .006), .003, 1), T(0, .5, .052), R('y', i * 120 + 20))  # szczęki
    k = [[.07, 0], [.095, 0], [.15, .1], [.165, .16], [.17, .2]]; m.d('czern', rowkowany([[0, 0], *k, [.172, .36], [0, .36]], 18, .01, 108, .35, .14, .36), T(0, .47, 0)); m.d('nickel', ring(.174, .1, .02), T(0, .84, 0)); m.d('czern', rowkowany([[0, .85], [.175, .85], [.18, .9], [.18, 1.02], [0, 1.02]], 12, .008, 96, .3, .86, 1.01))
    kr = .245 if pro else .225; m.d('czern' if not pro else 'orange', rowkowany([[0, 1.03], [kr - .02, 1.03], [kr, 1.05], [kr, 1.2], [0, 1.2]], 16, .014, 96, .4, 1.05, 1.19)); m.d('white', extr([(-.02, 0), (.02, 0), (0, .035)], .006, {'bevel': .001}), T(0, 1.21, kr + .003))
    for i in range(16):
        if i % 3 == 0: m.d('white', napis(str(i + 1), .032, .004), T(0, 1.12, kr - .001), R('y', i * 22.5 + 11))
    h = .0125; P = Pole((-.42, 1.15, -.34), (.42, 2.35, 2.05 if pro else 1.85), h); L = 1.9 if pro else 1.75; Z = 1.55 if pro else 1.4
    P.dodaj(wal((0, 1.2, 0), (0, L + .28, 0), kr + .035, .05)).dodaj(kaps((0, L + .18, .02), (0, L + .1, .1), kr, kr - .02), .08)
    os_ = [(0, 1.62, .1), (0, 1.7, .45), (0, 1.74, .85), (0, 1.72, Z - .12)]; P.dodaj(pud((0, 1.42, .24), (.3, .4, .36), .08), .12)
    for a, b, r1, r2 in ((0, 1, .2, .165), (1, 2, .165, .16), (2, 3, .16, .19)): P.dodaj(kaps(os_[a], os_[b], r1, r2), .07)
    P.dodaj(pud((0, 1.68, Z), (.5, .86 if pro else .74, .22), .05), .1); P.dodaj(pud((0, 1.5, .4), (.19, .12, .3), .03), .05)
    for s in (-1, 1):  # szczeliny silnika
        for i in range(5): P.tnij(pud((s * (kr + .03), 1.78 + i * .055, 0), (.08, .024, .24 - abs(i - 2) * .03), .01, R('z', s * 12)), .006)
    P.tnij(elip((.5, 1.62, .55), (.26, .22, .3)), .03).tnij(elip((-.5, 1.62, .55), (.26, .22, .3)), .03); rowek(P, lambda X, Y, Z: X, .007, .014)
    for a in ((1.3, .16), (2.0, .1), (1.64, .5), (1.8, 1.0)): P.tnij(wal((.1, a[0], a[1]), (.5, a[0], a[1]), .036, .004), .004) if 0 else None
    g = P.siatka(9000); c = srodki(g); g.mf = [('czern' if q[1] < 1.235 else kol) for q in c]; m.d(kol, g)
    G = nakladka(P, lambda X, Y, Z: np.maximum(np.maximum(.42 - Z, Z - 1.18), 1.66 - Y - .06 * np.sin(Z * 9)), .014); X, Y, Z_ = G.siatka_osi(); G.d = np.where(np.abs(((Z_ * 15) % 1) - .5) < .16, G.d + .012, G.d).astype('f4'); m.d('rubber', G.siatka(3400))
    if pro: G = nakladka(P, lambda X, Y, Z: np.maximum(L + .1 - Y, -.3 - Z * 0), .016); m.d('rubber', G.siatka(1800))
    m.d('czern', B._z_bmesh(B._do_bmesh(extr([(-.0, 0), (.1, .02), (.13, .12), (.1, .24), (0, .27)], .13, {'bevel': .025}))), R('y', 90), R('z', 180), R('x', 90), T(0, 1.49, .32))  # spust
    m.d('red', box(.5 if pro else .44, .05, .09, .02), T(0, 1.6, .3)); bt = Z + .1; hb = .46 if pro else .3
    A = Pole((-.36, 1.15, bt - .05), (.36, 2.25, bt + hb + .06), .0125); A.dodaj(pud((0, 1.69, bt + hb / 2 + .02), (.54, .92 if pro else .78, hb), .05)); X, Y, Z_ = A.siatka_osi(); A.d = np.where((np.abs(X) > .262) & (np.abs(((Z_ * 9) % 1) - .5) < .22) & (np.abs(Y - 1.69) < .26), A.d + .016, A.d).astype('f4'); m.d('czern', A.siatka(2600))
    for s in (-1, 1): m.d('red', box(.03, .12, .06, .012), T(s * .268, 1.36, bt + .06))
    for i in range(3): m.d('glow' if i < 2 else 'czern', box(.05, .02, .02, .004), T(-.08 + i * .08, 1.69 - (.46 if pro else .39), bt + .1))
    m.d('white', napis('18 V' if pro else '12 V', .07, .004), R('y', 90), R('x', 0), T(.271, 1.72, bt + hb / 2 + .02)); m.d('white', napis('18 V' if pro else '12 V', .07, .004), R('y', -90), T(-.271, 1.72, bt + hb / 2 + .02))
    for y, z in ((1.34, .2), (1.98 if not pro else 2.05, -.13), (1.72, .36), (1.86, 1.16), (1.45, Z)):
        x = P.probka(np.array([[q, y, z] for q in np.linspace(0, .4, 60)])); i = int(np.argmax(x > 0)); q = np.linspace(0, .4, 60)[i]; m.d('czern', lathe([[0, 0], [.04, 0], [.036, .006], [0, .006]]), R('z', -90), T(q - .004, y, z)).wez(sruba(.028, 'imbus', 'nickel', .012), R('z', -90), T(q - .004, y, z))
    if pro: m.d('steel', extr([(0, 0), (.36, 0), (.38, .02), (.38, .1), (.34, .1), (.34, .04), (0, .04)], .1, {'bevel': .006}), R('y', 90), R('x', 90), T(.3, 2.0, Z)).wez(sruba(.03, 'krzyz'), R('z', -90), T(.31, 1.97, Z)); m.d('glow', sph(.022), T(0, 1.24, .28))
    return m


# ---------------------------------------------------------------- klucze
def klucz_0():
    P = Pole((-.2, -.07, -.21), (1.75, .17, .21), .0085); wx = lambda a, b, r, y, s: P.dodaj(pud(((a + b) / 2, y, 0), (b - a, r, s), .02), .05)
    P.dodaj(wal((0, -.005, 0), (0, .1, 0), .15, .025))
    P.dodaj(wiel([(.08, -.055), (.5, -.045), (1.25, -.06), (1.42, -.1), (1.42, .1), (1.25, .06), (.5, .045), (.08, .055)], .062, .018), .05); X, Y, Z = P.siatka_osi()
    m = Model(); Q = Pole((-.2, -.21, -.07), (1.75, .21, .13), .0085)  # obrys w xy, grubość w z; na końcu kładziemy klucz na płask
    Q.dodaj(wal((0, 0, -.045), (0, 0, .055), .152, .025)); Q.dodaj(wiel([(.08, -.06), (.45, -.05), (1.2, -.062), (1.36, -.12), (1.36, .12), (1.2, .062), (.45, .05), (.08, .06)], .058, .02), .06)
    for s in (-1, 1): Q.tnij(pud((.74, 0, s * .046), (.86, .05, .06), .02), .02)
    Q.dodaj(elip((1.46, 0, 0), (.2, .19, .055)), .05); Q.dodaj(wal((1.46, 0, -.04), (1.46, 0, .04), .17, .03), .03)
    Q.tnij(gran((0, 0, -.2), (0, 0, .2), .077, 6, 0)).tnij(gran((0, 0, -.2), (0, 0, .2), .077, 6, math.pi / 6)); Q.tnij(pud((1.6, .04, 0), (.4, .155, .3), .012, R('z', 15)), .004); Q.szum(.0035, 9, 2, 2)
    g = Q.siatka(13000); c = srodki(g); k = Q.krzywizna(c); n_ = B.szum(c, 6) * .7 + B.szum(c, 23) * .3; g.mf = ['steel' if k_ * (a + .3) > 13 or abs(q[2]) > .038 and a > .42 else 'stmos' if a < .27 else 'iron' for q, k_, a in zip(c, k, n_)]; m.d('iron', g)
    m.d('steel', napis('CHROM-WANAD', .034, .008), T(.68, 0, .014)); m.d('steel', napis('14', .05, .008), T(1.12, 0, .024)); m.d('steel', napis('14', .05, .008), R('y', 180), T(.26, 0, -.028)); return m.m(R('x', -90), R('z', 9), T(0, .055, 0))


def nasadka(dl=.28, r=.1, mat='chrome', hx=.071):
    """Nasadka: otwór sześciokątny u dołu, dół w zerze"""
    k = [(r * math.cos(i / 48 * PI2), r * math.sin(i / 48 * PI2)) for i in range(48)]; H = []
    for i in range(12): a = i / 12 * PI2; q = hx / math.cos(math.radians(30)) if i % 2 == 0 else hx * 1.035; H.append((q * math.cos(a), q * math.sin(a)))
    m = Model().d(mat, extr(k, dl * .45, {'bevel': .01, 'holes': [{'p': H}]}), R('x', -90), T(0, dl * .225, 0)); m.d('czern', cyl(r * .9, .01), T(0, dl * .4, 0)); m.d(mat, lathe([[0, dl * .44], [r * .995, dl * .44], [r * .995, dl * .55], [r * .9, dl * .62], [r * .9, dl * .95], [r * .84, dl], [0, dl]])); m.d('czern', radelko(r * .905, dl * .2, 30, .006), T(0, dl * .82, 0)); m.d(mat, napis('14', .04, .005), T(0, dl * .5, r * .993)); return m


def grzechotka(lv):
    m = nasadka(.3, .1); y = .3; ch = 'chrome'
    if lv >= 2: m.d(ch, cyl(.05, .56), T(0, .56, 0)).d(ch, lathe([[0, 0], [.075, 0], [.08, .02], [.08, .12], [.05, .16], [0, .16]]), T(0, .28, 0)).d(ch, radelko(.078, .16, 24, .01), T(0, .78, 0)); y = .88
    m.d('steel', box(.075, .1, .075, .008), T(0, y + .03, 0)); m.d('steel', ring(.11, .05, .03), T(0, y + .055, 0))
    L = {1: 1.45, 2: 1.9, 3: 2.5}[lv]; Q = Pole((-.24, -.2, -.02), (.95, .2, .26), .009); Q.dodaj(wal((0, 0, .02), (0, 0, .2), .175, .03)); Q.dodaj(wiel([(0, -.165), (.2, -.12), (.4, -.055), (.8, -.05), (.8, .05), (.4, .055), (.2, .12), (0, .165)], .13, .03, .11), .04); Q.tnij(wal((0, 0, .185), (0, 0, .3), .125, .01), .01)
    g = Q.siatka(7000); up = lambda k: k.m(R('x', -90)).m(T(0, y + .03, 0)) if hasattr(k, 'v') else k
    m.d(ch, g, R('x', -90), T(0, y + .03, 0)); m.d('steel', lathe([[0, 0], [.12, 0], [.115, .012], [0, .014]]), T(0, y + .213, 0)); m.d('czern', ring(.1, .092, .004), T(0, y + .227, 0)); m.d(ch, extr([(-.03, -.03), (.12, -.022), (.13, 0), (.12, .022), (-.03, .03), (-.045, 0)], .035, {'bevel': .01}), R('x', -90), R('y', 28), T(0, y + .24, 0)); m.wez(sruba(.026, 'plaska'), T(0, y + .222, 0))
    for i in range(3): a = i / 3 * PI2 + .5; m.d('czern', cyl(.009, .004), T(.108 * math.cos(a), y + .227, .108 * math.sin(a)))
    oś = lambda k, x: m.d(k[0], k[1], R('z', -90), T(x, y + .14, 0)); oś((ch, lathe([[0, 0], [.052, 0], [.052, .24], [.075, .3], [0, .3]])), .72)
    if lv == 1: oś((ch, radelko(.083, .52, 32, .012)), 1.26); oś((ch, lathe([[0, 0], [.09, 0], [.092, .05], [.07, .09], [.03, .1], [0, .1]])), 1.52); oś((ch, ring(.09, .05, .03)), 1.0)
    elif lv == 2:
        oś(('czern', lathe([[0, 0], [.09, 0], [.115, .06], [.1, .13], [.11, .3], [.12, .55], [.105, .75], [.125, .86], [.11, .93], [0, .95]])), 1.0)
        for i in range(9): oś(('red', tor(.108 + .008 * math.sin(i / 8 * math.pi), .012).obroc('x', math.pi / 2)), 1.24 + i * .055)
        m.d(ch, tor(.05, .012), T(2.0, y + .14, 0))
    else:
        oś((ch, cyl(.075, .62)), 1.32); oś((ch, radelko(.1, .56, 38, .011)), 1.95); oś(('steel', lathe([[0, 0], [.1, 0], [.1, .1], [.085, .12], [0, .12]])), 2.23); oś(('czern', radelko(.092, .09, 30, .01)), 2.4); oś(('czern', cyl(.077, .02)), 1.62)
        for i in range(9): m.d('czern', box(.004, .004, .1 if i % 2 == 0 else .06, .001), T(1.18 + i * .045, y + .2155, 0)); 
        for i in range(5): m.d('czern', napis(str(20 + i * 20), .026, .003), R('x', -90), T(1.18 + i * .09, y + .2105, .042))
        m.d('czern', napis('N·m', .035, .003), R('x', -90), T(1.1, y + .213, 0))
    return m.m(R('z', 5))


# ---------------------------------------------------------------- szczypce i młotek
def szczypce():
    m = Model(); h = .0085
    def pol(z, og):
        P = Pole((-.35, -.02, -.12), (.42, 1.75, .12), h); G = lambda X, Y: .1 + .075 * np.clip((Y - .05) / .3, 0, 1)
        P.dodaj(wiel([(-.008, 0), (-.05, .003), (-.095, .12), (-.14, .3), (-.165, .42), (-.12, .56), (0, .6), (.1, .5), (.06, .4), (-.008, .33)], G, .018)); P.dodaj(wal((0, .46, -.08), (0, .46, .08), .15, .02), .03)
        o = krzywa([(-.02, .5, 0), (.09, .64, 0), (.165, .85, 0), (.215, 1.15, 0), (.2, 1.45, 0), (.17, 1.66, 0)], krok=.05); P2 = Pole(P.lo, P.lo + (np.array(P.nn) - 1) * h, h)
        for i, (a, b) in enumerate(zip(o, o[1:])): t = i / len(o); r = .072 - .02 * t; P2.dodaj(kaps(a, b, r, r - .02 / len(o)), .02)
        P2.d = np.maximum(P2.d, np.abs(P.siatka_osi()[2]) - .055).astype('f4'); 
        P.dodaj((lambda X, Y, Z: P2.d[P._okno((P.lo, P.lo + (np.array(P.nn)) * h), 0)[0]], (P.lo, P.lo + (np.array(P.nn) - 1) * h)), .03)
        P.tnij(pud((0, .46, z * .1), (.5, .32, .2), .01), .008) if z else None  # zakład w przegubie
        for i in range(15): P.tnij(kaps((-.004, .022 + i * .011, -.2), (-.004, .022 + i * .011, .2), .0055))
        P.tnij(elip((.012, .245, 0), (.05, .05, .3))); 
        for i in range(7): a = math.radians(115 + i * 21); P.tnij(kaps((.012 + .05 * math.cos(a), .245 + .05 * math.sin(a), -.2), (.012 + .05 * math.cos(a), .245 + .05 * math.sin(a), .2), .006))
        P.szum(.002, 12, z + 2); g = P.siatka(6500); c = srodki(g); k = P.krzywizna(c); n_ = B.szum(c, 7, z); g.mf = ['steel' if k_ * (a + .4) > 14 or q[1] < .36 or math.hypot(q[0], q[1] - .46) < .14 else 'blued' for q, k_, a in zip(c, k, n_)]
        G2 = Pole(P.lo, P.lo + (np.array(P.nn) - 1) * h, h); G2.d = (P2.d - .034).astype('f4')
        for y, r in ((.86, .05), (.84, .045)): G2.dodaj(elip((.235, y, 0), (.06, .045, .07)), .04)
        X, Y, Z = P.siatka_osi(); G2.d = (np.maximum(G2.d, .8 + .1 * X - Y) + np.where((np.abs((Y * 22) % 1 - .5) < .17) & (Y > .98) & (Y < 1.5), .009, 0)).astype('f4'); return [['steel', g], ['red', G2.siatka(3400)]]
    a = pol(1, 0); b = pol(-1, 0); p = T(0, -.46, 0); q = T(0, .46, 0)
    m.wez(a, p, R('z', -4), q); m.wez(b, R('y', 180), p, R('z', 4), q); 
    for s in (0, 180): m.d('steel', lathe([[0, 0], [.075, 0], [.078, .008], [.06, .03], [.02, .036], [0, .033]]), R('x', 90), T(0, 0, .086), R('y', s), T(0, .46, 0))
    m.d('steel', napis('160', .035, .005), T(0, .6, .083)); return m.m(T(0, -.0, 0), R('z', -10), R('x', 8))


def mlotek():
    m = Model(); P = Pole((-.2, -.02, -.2), (.2, 1.08, .2), .0085); P.dodaj(wal((0, 0, 0), (0, .2, 0), .135, .022)).dodaj(wal((0, .16, 0), (0, .36, 0), .1, .01, .085), .05).dodaj(pud((0, .46, 0), (.23, .27, .25), .035, R('y', 0)), .05).dodaj(wal((0, .55, 0), (0, .8, 0), .085, .01, .08), .06).dodaj(elip((0, .9, 0), (.12, .115, .12)), .04)
    P.tnij(elip((-.02, .46, 0), (.4, .098, .064))); P.tnij(elip((.11, .02, .1), (.03, .02, .03)), .01).tnij(elip((-.13, .01, .05), (.02, .02, .03)), .01).szum(.004, 8, 3, 2)
    g = P.siatka(9000); c = srodki(g); k = P.krzywizna(c); n_ = B.szum(c, 7) * .6 + B.szum(c, 21) * .4; g.mf = ['steel' if q[1] < .035 + a * .03 or q[1] > .86 + a * .08 or k_ * (a + .3) > 11 else 'stmos' if a < .25 else 'iron' for q, k_, a in zip(c, k, n_)]; m.d('iron', g); m.d('steel', napis('300 g', .05, .008), T(0, .46, .121))
    x = np.linspace(-.135, 2.45, 40); prof = lambda t: (.19, .12) if t < .16 else None; Q, PP = [], []
    for q in x:
        t = (q + .135) / 2.585; w = np.interp(t, [0, .05, .12, .3, .5, .68, .85, .95, 1], [.185, .19, .2, .15, .16, .21, .225, .23, .19]); d = np.interp(t, [0, .05, .12, .3, .5, .68, .85, .95, 1], [.118, .122, .135, .115, .125, .15, .155, .155, .12]); Q.append(przekroj(d, w, 2.3, 32)); PP.append((q, .46 + .05 * math.sin(max(0, t - .35) * 4.6) - .02 * t, 0))
    g = lina(PP, Q, (0, 1, 0), 45); m.d('wood', g); m.d('steel', box(.012, .13, .035, .004), T(-.137, .46, 0)).d('walnut', box(.006, .16, .018, .002), T(-.135, .46, 0)).d('wood', sph(.02), T(-9, 0, 0)) if 0 else m.d('steel', box(.014, .12, .03, .004), T(-.138, .46, 0))
    m.d('plotno', lathe([[0, -.13], [.09, -.13], [.093, -.1], [.093, .1], [.09, .13], [0, .13]]).skaluj(1.16, 1, .84), R('z', 90), T(.33, .462, 0)) if 0 else None
    for i in range(9): m.d('plotno', gnij(tor(.1, .012), lambda X, Y, Z: (X * 1.12, Y * .78, Z)), R('z', 90), R('y', 90), T(.2 + i * .021, .46, 0))  # owijka przy głowicy
    return m.m(R('z', 7))


# ---------------------------------------------------------------- oliwiarka, lutownica, gruszka
def oliwiarka():
    m = Model(); m.d('copper', lathe([[0, 0], [.36, 0], [.375, .012], [.375, .035], [.355, .05], [.35, .09], [.31, .3], [.22, .52], [.13, .64], [.11, .68], [0, .68]], None, .02)); m.d('copper', tor(.366, .014), R('x', 90), T(0, .045, 0)); m.d('brass', lathe([[0, .0], [.3, 0], [.26, -.02], [.1, -.03], [0, -.03]]))
    for a in (20, 200): m.d('olow', spaw([(.352, .08, 0), (.32, .27, 0), (.225, .51, 0), (.14, .63, 0)], .013, .7), R('y', a)) if a == 200 else None
    m.d('brass', radelko(.125, .12, 34, .01), T(0, .72, 0)); m.d('brass', lathe([[0, .66], [.135, .66], [.135, .675], [0, .675]])); m.d('brass', lathe([[0, .78], [.11, .78], [.09, .82], [.05, .86], [.042, .9], [0, .9]]))
    P = krzywa([(0, .86, 0), (0, 1.1, 0), (0, 1.38, 0), (.05, 1.6, 0), (.2, 1.78, 0), (.36, 1.9, 0)], krok=.035); n = len(P); g = przeciagnij(P, kolo(1, 16), False, lambda t: .037 - .021 * t); m.d('brass', S(g.v, g.f, None, 50)); k = P[-1]; d = P[-1] - P[-2]; d /= np.linalg.norm(d)
    m.d('steel', lathe([[0, -.09], [.024, -.09], [.026, -.02], [.013, .02], [.0075, .03], [0, .03]]), wzdluz(k, k + d)); tip = k + d * .03
    m.d('brass', lathe([[0, -.02], [.03, -.02], [.034, 0], [.03, .02], [0, .02]]), wzdluz(P[n // 3], P[n // 3 + 1]))
    m.d('copper', przeciagnij(krzywa([(-.33, .16, 0), (-.5, .2, 0), (-.56, .38, 0), (-.46, .56, 0), (-.2, .55, 0)], krok=.04), [(q[0] * .05, q[1] * .014) for q in przekroj(2, 2, 3, 14)])) ; 
    m.d('bakelit', sph(.03), T(-9, 0, 0)) if 0 else None; m.d('czern', napis('OLEJ', .09, .003), T(0, .0, 0), R('x', -22), T(0, .28, .318)); m.d('coffee', gnij(sph(.016), lambda x, y, z: (x, y * (1.5 if y > 0 else 1), z)), R('z', 0), T(*(tip + d * .012)))
    return m.m(T(*-tip), R('z', -118), T(0, .012, 0), R('y', 25))


def lutownica():
    m = Model(); g = lathe([[0, 0], [.012, .004], [.034, .1], [.038, .16], [.038, .42], [0, .42]]); g = gnij(zageszcz(g, .03), lambda x, y, z: (x, y, z) if y > .13 else (x, y, z * (.28 + .72 * (y / .13)))); g.kat = 45; c = srodki(g); g.mf = ['olow' if q[1] < .05 + .03 * a else 'copper' if q[1] < .16 + .05 * a else 'stmos' for q, a in zip(c, B.szum(c, 12))]; m.d('copper', g); m.d('olow', gnij(sph(.022), lambda x, y, z: (x * 1.1, y * .8, z * .7)), T(.004, .02, .006))
    m.d('steel', lathe([[.035, .36], [.055, .36], [.06, .37], [.06, .86], [.05, .88], [0, .88]])); 
    for j in range(2):
        for i in range(8): m.d('czern', cyl(.011, .004, None, 14), R('x', 90), T(0, .68 + j * .07, .0605), R('y', i * 45 + j * 22))
    m.wez(sruba(.018, 'plaska', 'brass'), R('x', 90), T(0, .43, .058)); m.d('steel', lathe([[0, .87], [.07, .87], [.11, .9], [.135, .9], [.14, .908], [.135, .916], [.06, .92], [0, .92]]))
    m.d('blue', rowkowany([[0, .92], [.07, .92], [.12, .96], [.125, 1.0], [.09, 1.06], [.1, 1.2], [.115, 1.5], [.105, 1.8], [.085, 1.95], [.06, 2.0], [0, 2.0]], 8, .01, 64, .3, 1.12, 1.8)); 
    for i in range(5): m.d('rubber', tor(.093 + .002 * i, .012), R('x', 90), T(0, 1.07 + i * .028, 0))
    m.d('white', napis('60 W', .05, .003), R('z', 90), T(0, 1.5, .115)); m.d('rubber', lathe([[0, 2.0], [.045, 2.0], [.042, 2.05], *[q for i in range(5) for q in ([.044, 2.06 + i * .035], [.032, 2.075 + i * .035])], [.026, 2.26], [0, 2.26]], None, .004)); m.d('rubber', tube([(0, 2.2, 0), (.01, 2.42, 0), (.12, 2.62, .05), (.36, 2.68, .16), (.6, 2.5, .3)], .024)); return m.m(R('z', -24), R('x', 10))


def gruszka():
    m = Model(); m.d('czern', lathe([[.012, .0], [.026, 0], [.03, .02], [.042, .42], [.07, .5], [.07, .56], [0, .56]])); m.d('w_czerwony', lathe([[0, .52], [.085, .52], [.095, .56], [.09, .62], [.12, .68], [.23, .78], [.32, .93], [.345, 1.1], [.32, 1.28], [.24, 1.43], [.13, 1.5], [.1, 1.53], [0, 1.53]], 64, .03)) if 0 else None
    P = Pole((-.42, .48, -.42), (.42, 1.62, .42), .013); P.dodaj(elip((0, 1.06, 0), (.34, .46, .34))).dodaj(wal((0, .52, 0), (0, .75, 0), .09, .02, .12), .08).dodaj(wal((0, 1.45, 0), (0, 1.56, 0), .11, .03), .05)
    X, Y, Z = P.siatka_osi(); P.d = (P.d - .007 * np.exp(-(X / .007) ** 2)).astype('f4'); P.tnij(elip((.0, 1.1, .47), (.2, .26, .19)), .12); 
    for i in range(3): P.dodaj(wal((0, .56 + i * .035, 0), (0, .57 + i * .035, 0), .118, .006), .008)
    m.d('w_czerwony', P.siatka(7000)); m.d('w_czerwony', napis('Nr 6', .06, .01), R('x', -30), T(0, 1.36, .222)); m.d('brass', lathe([[0, 1.55], [.06, 1.55], [.06, 1.575], [.045, 1.585], [.03, 1.585], [.026, 1.57], [0, 1.57]])); return m.m(T(0, .06, 0), R('z', -16), R('x', 14))


# ---------------------------------------------------------------- magnes, korbka, pilnik, miernik, złącze
def magnes():
    m = Model(); P = Pole((-.42, -.02, -.14), (.42, .86, .14), .009); O = [(-.36, 0), (-.36, .42)] + luk((0, .42), .36, 180, 0, 20)[1:] + [(.36, 0), (.15, 0), (.15, .42)] + luk((0, .42), .15, 0, 180, 14)[1:] + [(-.15, 0)]; P.dodaj(wiel(O, .2, .014)); P.szum(.0025, 10, 1, 2); g = P.siatka(9000); c = srodki(g); k = P.krzywizna(c); a = B.szum(c, 6, 4) * .6 + B.szum(c, 24, 2) * .4; g.mf = ['steel' if q[1] < .13 + (n_ - .5) * .012 else 'iron' if k_ * (n_ + .15) > 22 or n_ > .8 else 'red' for q, k_, n_ in zip(c, k, a)]; m.d('red', g)
    for s, t in ((-1, 'N'), (1, 'S')): m.d('white', napis(t, .12, .006), T(s * .255, .27, .098))
    rng = np.random.default_rng(3)
    for i in range(130):  # opiłki
        s = rng.choice((-1, 1)); x, z = s * (.255 + rng.normal(0, .062)), rng.normal(0, .06); a = np.array([np.clip(x, *sorted((s * .15, s * .36))), .003, np.clip(z, -.1, .1)]); b = a + np.array([(a[0] - s * .255) * .5 - s * .02, -.03 - .05 * rng.random(), a[2] * .5]) + rng.normal(0, .012, 3); m.d('iron', lathe([[0, 0], [.0055, .1], [.004, .6], [0, 1]], 5), Sk(1, float(np.linalg.norm(b - a)), 1), wzdluz(a, b))
    return m.m(T(0, .07, 0), R('x', 12), R('z', -7))


def korbka():
    m = Model(); k = [(.075 * math.cos(i / 40 * PI2), .075 * math.sin(i / 40 * PI2)) for i in range(40)]; q = .036; m.d('iron', extr(k, .22, {'bevel': .012, 'holes': [{'p': [(q, q), (-q, q), (-q, -q), (q, -q)]}]}), R('x', -90), T(0, .11, 0)); m.d('czern', cyl(.06, .01), T(0, .2, 0)); m.d('iron', lathe([[0, .21], [.074, .21], [.05, .27], [.046, .5], [.05, .72], [.062, .76], [0, .76]])); m.d('brass', lathe([[0, .3], [.06, .3], [.065, .33], [.06, .36], [0, .36]]))
    P = Pole((-.16, -.2, -.07), (1.0, .2, .08), .009); o = krzywa([(0, 0, 0), (.2, .03, 0), (.45, -.02, 0), (.68, -.05, 0), (.85, 0, 0)], krok=.05)
    for a, b in zip(o, o[1:]): P.dodaj(kaps(a, b, .058), .02)
    P.d = np.maximum(P.d, np.abs(P.siatka_osi()[2]) - .032).astype('f4'); P.dodaj(wal((0, 0, -.05), (0, 0, .055), .11, .02), .04).dodaj(wal((.85, 0, -.045), (.85, 0, .045), .085, .018), .04).szum(.0025, 11, 1); g = P.siatka(6000); c = srodki(g); kk = P.krzywizna(c); a = B.szum(c, 7); g.mf = ['steel' if x * (n_ + .3) > 12 else 'iron' for x, n_ in zip(kk, a)]; m.d('iron', g, R('x', -90), T(0, .8, 0)); m.d('steel', dome(.04, .03), T(0, .85, 0))
    m.d('steel', cyl(.03, .7), T(.85, 1.12, 0)); m.d('steel', lathe([[0, 0], [.06, 0], [.06, .015], [0, .015]]), T(.85, .845, 0)); m.d('wood', lathe([[0, 0], [.08, 0], [.088, .02], [.075, .06], [.095, .16], [.115, .3], [.11, .4], [.075, .5], [.05, .53], [0, .53]]), T(.85, .865, 0)); m.d('walnut', ring(.0885, .06, .012), T(.85, .89, 0)); m.d('steel', dome(.036, .025), T(.85, 1.395, 0)); m.d('brass', ring(.05, .02, .012), T(.85, 1.397, 0)); return m


def pilnik():
    m = Model(); L = 1.45; W = lambda t: np.interp(t, [0, .25, .7, 1], [.075, .11, .125, .125]); G = lambda t: np.interp(t, [0, .3, 1], [.02, .034, .036]); y = np.linspace(0, 1, 14); g = lina([(0, q * L, 0) for q in y], [przekroj(W(q) * 2, G(q) * 2, 14, 24) for q in y], (0, 0, 1), 30); m.d('iron', g); r = []
    for s in (1, -1):
        for i in range(72):  # nacięcia: ukośne grzbiety po obu stronach
            t = (i + 1.5) / 75 * .93; w, h = float(W(t)) * .95, float(G(t)); c = t * L; k = math.tan(math.radians(25 * s)) * w; e = .0085; A, Bq = (-w, c - k, h - .002), (w, c + k, h - .002)
            v = [(A[0], A[1] - e, A[2]), (A[0], A[1] + e, A[2]), (A[0], A[1] + e * .5, A[2] + .009), (Bq[0], Bq[1] - e, Bq[2]), (Bq[0], Bq[1] + e, Bq[2]), (Bq[0], Bq[1] + e * .5, Bq[2] + .009)]; q = S(v, [(0, 2, 5, 3), (2, 1, 4, 5), (0, 1, 2), (3, 5, 4)], None, 10); r.append(q if s > 0 else q.obroc('y', math.pi))
    c = polacz(r); m.d('steel', S(c.v, c.f, None, 10)); m.d('iron', lina([(0, L, 0), (0, L + .05, 0), (0, L + .12, 0), (0, L + .3, 0)], [przekroj(.25, .07, 12, 24), przekroj(.24, .07, 8, 24), przekroj(.1, .06, 4, 24), przekroj(.06, .05, 4, 24)], (0, 0, 1), 30)); m.d('iron', napis('2', .06, .006), T(0, L - .04, .034))
    m.d('brass', lathe([[0, 0], [.074, 0], [.082, .01], [.082, .12], [.078, .13], [0, .13]]), T(0, L + .13, 0)); m.d('brass', tor(.081, .005), R('x', 90), T(0, L + .22, 0)); m.d('wood', lathe([[0, 0], [.078, 0], [.09, .04], [.115, .18], [.15, .4], [.155, .55], [.14, .7], [.1, .79], [.05, .82], [0, .825]]), T(0, L + .25, 0)); 
    for q in (.52, .55): m.d('walnut', tor(.1545, .004), R('x', 90), T(0, L + .25 + q, 0))
    return m.m(R('y', 20), R('z', -38), T(0, .02, 0))


def miernik():
    m = Model(); g = otarte(box(.95, 1.4, .34, .001), 'bakelit', 'stbraz', .035, .0); m.d('bakelit', g); c = Model()
    c.d('bakelit', extr([(-.42, -.02), (.42, -.02), (.42, .62), (-.42, .62)], .04, {'bevel': .012, 'holes': [{'p': [(-.37, .04), (.37, .04), (.37, .57), (-.37, .57)]}]}), T(0, 0, .185)); c.d('papier', box(.75, .54, .01, .001), T(0, .305, .172)); o = (0, .06)
    for r, n, l in ((.4, 40, .035), (.33, 30, .026)):
        c.d('czern' if r > .35 else 'red', przeciagnij([(o[0] + r * math.sin(a), o[1] + r * math.cos(a), .178) for a in np.linspace(-.86, .86, 30)], [(.002, 0), (0, .002), (-.002, 0), (0, -.002)]))
        for i in range(n + 1): a = -.86 + 1.72 * i / n; q = l * (1.7 if i % 5 == 0 else 1); c.d('czern' if r > .35 else 'red', box(.0042 if i % 5 == 0 else .0028, q, .002, .0005), T(0, r + q / 2, 0), R('z', -math.degrees(a)), T(o[0], o[1], .178))
    for i in range(6): a = -.86 + 1.72 * i / 5; c.d('czern', napis(str(i * 50), .032, .002), T(0, .285, 0), R('z', -math.degrees(a)), T(o[0], o[1], .177))
    c.d('czern', napis('V  Ω  mA', .05, .002), T(0, .2, .177)); c.d('red', box(.005, .4, .003, .001), T(0, .2, 0), R('z', 33), T(o[0], o[1], .19)); c.d('czern', cyl(.03, .03), R('x', 90), T(o[0], o[1], .19)); c.d('glass', box(.76, .55, .008, .002), T(0, .305, .2)); m.wez(c)
    K_ = Model().d('czern', rowkowany([[0, 0], [.16, 0], [.155, .05], [.14, .09], [0, .09]], 20, .008, 100, .4, .0, .085), R('x', 90), T(0, -.3, .17)).d('czern', box(.26, .055, .05, .015), R('z', 35), T(0, -.3, .27)).d('white', box(.07, .012, .006, .001), R('z', 35), T(.078, -.246, .295)); m.wez(K_)
    for i, t in enumerate(('500', '250', '50', '10', 'OFF', 'x1', 'x10', 'x1k', '10', '100')): a = math.radians(126 - i * 36 + 18); m.d('cream', napis(t, .032, .003), T(.245 * math.cos(a), -.3 + .215 * math.sin(a), .169)); m.d('cream', cyl(.006, .003, None, 10), R('x', 90), T(.178 * math.cos(a), -.3 + .178 * math.sin(a), .17))
    for x, k in ((-.36, 'czern'), (.36, 'red')): m.d('nickel', ring(.045, .022, .03), R('x', 90), T(x, -.6, .18)).d(k, lathe([[0, 0], [.04, 0], [.045, .02], [.045, .16], [.03, .2], [.018, .26], [0, .26]]), R('x', 90), T(x, -.6, .185))
    m.d('cream', napis('+', .05, .003), T(.27, -.6, .17)).d('cream', napis('–', .05, .003), T(-.27, -.6, .17))
    for x in (-.42, .42):
        for y in (-.64, .64): m.wez(sruba(.026, 'plaska', 'brass', .012), R('x', 90), T(x, y, .169))
    m.m(R('x', -8), T(.1, 1.75, -.25)); 
    for x, k, d in ((0, 'red', (-.12, 1, .22)), (.34, 'czern', (.42, 1, .3))):
        d = Vector(d).normalized(); M = wzdluz((x, 0, 0), Vector((x, 0, 0)) + d); m.d('nickel', lathe([[0, 0], [.004, .008], [.012, .05], [.012, .2], [0, .2]]), M); m.d(k, lathe([[0, .17], [.02, .17], [.034, .21], [.034, .23], [.06, .25], [.06, .27], [.036, .29], *[q for i in range(6) for q in ([.04, .33 + i * .045], [.034, .35 + i * .045])], [.038, .62], [.036, .9], [.02, 1.0], [0, 1.0]]), M); e = np.array(M @ Vector((0, .98, 0))); q = np.array(Vector((.1 + (.36 if x else -.36) * (1 if x else -1) * (1), 1.12, .22))); q[0] = .1 + (-.36 if x else .36); f = np.array(M @ Vector((0, 1.2, 0))); m.d(k, tube([tuple(e), tuple(f), (f[0] + (.25 if x else -.25), f[1] + .12, f[2] + .2), ((q[0] + f[0]) / 2, .98, .62), (q[0], q[1] + .04, .56), (q[0], q[1] + .03, .3)], .018))
    return m


def zlacze():
    m = Model(); trap = lambda w, h, s: [(-w / 2 + s, -h / 2), (w / 2 - s, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; fl = lambda P: B._lagodnie(P, .03)
    O = fl(trap(.39, .125, .03)); I = fl(trap(.372, .107, .028)); m.d('nickel', extr(O, .11, {'bevel': .004, 'holes': [{'p': I}]}), R('x', -90), T(0, .055, 0)); m.d('czern', extr(I, .05, {'bevel': .002}), R('x', -90), T(0, .08, 0))
    for j, n in ((0, 8), (1, 7)):
        for i in range(n): x = (i - (n - 1) / 2) * .042; m.d('gold', lathe([[0, .015], [.006, .02], [.009, .034], [.009, .1], [0, .1]], 12), T(x, 0, -.022 + .045 * (1 - j)))
    m.d('nickel', fazuj(box(.78, .02, .24, .001), .004, 1), T(0, .115, 0)); P = Pole((-.42, .1, -.2), (.42, .85, .2), .011); P.dodaj(wiel([(-.38, .12), (.38, .12), (.38, .42), (.3, .5), (.13, .6), (.1, .76), (-.1, .76), (-.13, .6), (-.3, .5), (-.38, .42)], .27, .03)); rowek(P, lambda X, Y, Z: Z, .007, .014)
    for s in (-1, 1): P.tnij(pud((s * .35, .28, 0), (.12, .2, .5), .02), .01)
    for i in range(6):
        for s in (-1, 1): P.tnij(kaps((-.2, .3 + i * .03, s * .143), (.2, .3 + i * .03, s * .143), .009), .004)
    m.d('cream', P.siatka(6500))
    for s in (-1, 1): m.d('nickel', cyl(.022, .3), T(s * .335, .16, 0)).d('nickel', thread(.016, .024, .012, .1), R('z', 90), T(s * .335, .04, 0)).d('nickel', radelko(.05, .13, 20, .008), T(s * .335, .28, 0)).wez(sruba(.045, 'plaska', 'nickel', .02), T(s * .335, .345, 0))
    for s in (-1, 1): m.wez(sruba(.03, 'krzyz', 'steel'), R('x', 90), T(s * .19, .52, .134))
    m.d('czern', lathe([[0, .72], [.085, .72], [.085, .76], *[q for i in range(5) for q in ([.078 - i * .004, .78 + i * .045], [.06 - i * .003, .8 + i * .045])], [.05, 1.02], [0, 1.02]], None, .005)); m.d('rubber', tube([(0, .98, 0), (.0, 1.25, 0), (.1, 1.55, .03), (.4, 1.72, .12), (.75, 1.6, .25), (.95, 1.3, .3)], .042)); return m.m(R('x', 8), R('z', -5))


thread = B.thread


# ---------------------------------------------------------------- lupy i okulary
def soczewka(r, h=.05): return lathe([[r * q, -h / 2 * (1 - q * q)] for q in np.linspace(0, 1, 9)] + [[r * q, h / 2 * (1 - q * q)] for q in np.linspace(1, 0, 9)][1:], 56, 0)


def lupa_0():
    m = Model(); r = .42; m.d('glass', soczewka(r - .01, .07)); m.d('brass', lathe([[r - .03, -.045], [r + .02, -.05], [r + .035, -.03], [r + .035, .03], [r + .02, .05], [r - .03, .045], [r - .015, .02], [r - .015, -.02], [r - .03, -.045]], 80)); m.d('brass', radelko(r + .032, .035, 110, .005)); h = Model()
    h.d('brass', lathe([[0, 0], [.03, 0], [.045, .03], [.03, .06], [.028, .16], [.05, .2], [.062, .24], [.062, .36], [0, .36]])).d('brass', tor(.063, .008), R('x', 90), T(0, .26, 0)).d('brass', tor(.063, .008), R('x', 90), T(0, .33, 0)); h.d('walnut', lathe([[0, .35], [.058, .35], [.07, .42], [.1, .62], [.112, .85], [.098, 1.08], [.075, 1.2], [.08, 1.25], [.07, 1.31], [.04, 1.34], [0, 1.345]])); h.d('brass', lathe([[0, 1.34], [.025, 1.34], [.02, 1.36], [0, 1.365]])); m.wez(h, R('z', -90), T(r + .02, 0, 0)); m.wez(sruba(.018, 'plaska', 'brass'), R('z', -90), T(r + .032, 0, 0), R('y', 90)); return m.m(R('z', 24), R('x', 10), T(0, .62, 0), R('y', -35))


def okulary():
    m = Model()
    for s in (-1, 1):
        O = [(s * .33 + .27 * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)), .235 * math.copysign(abs(math.sin(a)) ** .8, math.sin(a))) for a in np.linspace(0, PI2, 40, endpoint=False)]; I = [((x - s * .33) * .88 + s * .33, y * .88) for x, y in O]; m.d('bakelit', extr(O, .055, {'bevel': .018, 'holes': [{'p': I}], 'crease': 1})); m.d('glass', extr([((x - s * .33) * 1.02 + s * .33, y * 1.02) for x, y in I], .02, {'bevel': .004}))
        m.d('gold', ring(.012, .005, .012), R('x', 90), T(s * .57, .12, .03)); m.wez(sruba(.01, 'plaska', 'gold'), T(s * .575, .155, -.03)); m.d('bakelit', box(.07, .07, .09, .02), T(s * .59, .12, -.03)); P = krzywa([(s * .605, .12, -.05), (s * .625, .12, -.4), (s * .62, .11, -.85), (s * .6, .04, -1.1), (s * .57, -.12, -1.3)], krok=.05); m.d('bakelit', lina(P, [przekroj(.032, q, 3, 20) for q in np.interp(np.linspace(0, 1, len(P)), [0, .6, 1], [.075, .055, .075])], (0, 1, 0), 60)); m.d('silikon', elip_s(.03, .06, .018), R('y', s * -35), T(s * .085, -.04, -.06)); m.d('gold', tube([(s * .1, .02, -.01), (s * .1, 0, -.05), (s * .088, -.03, -.055)], .006)); m.d('gold', box(.03, .03, .003, .004), T(s * .555, .12, .0285))
    m.d('bakelit', tube([(-.1, .06, 0), (-.05, .1, .008), (0, .112, .01), (.05, .1, .008), (.1, .06, 0)], .026)); return m.m(R('x', -90), T(0, .62, 0), R('x', 12))


def elip_s(a, b, c): return sph(1.0).skaluj(a, b, c)


def lupa_naglowna():
    m = Model(); O = [(-.42, -.13), (-.36, -.17), (-.1, -.17), (0, -.12), (.1, -.17), (.36, -.17), (.42, -.13), (.42, .13), (.36, .17), (-.36, .17), (-.42, .13)]; O = B._lagodnie(O, .06); I = [(x * .86, y * .74) for x, y in O]; f = lambda x, y, z: (x, y, z - .55 * x * x); m.d('czern', gnij(zageszcz(extr(O, .06, {'bevel': .012, 'holes': [{'p': I}], 'crease': 1}), .08), f)); g = zageszcz(extr([(x * 1.04, y * 1.04) for x, y in I], .024, {'bevel': .004}), .08); m.d('glass', gnij(g, f))
    # daszek i obejma
    w = krzywa([(.66 * math.sin(a), 0, .74 * math.cos(a) - .78) for a in np.linspace(-2.5, 2.5, 26)], krok=.05); n = len(w); m.d('czern', lina(w, [przekroj(.035, .24, 6, 24)] * n, (0, 1, 0), 45), R('x', -8), T(0, .42, 0)); m.d('rubber', lina(w * [.955, 1, .955] + [0, 0, -.035], [przekroj(.03, .2, 3, 20)] * n, (0, 1, 0), 60), R('x', -8), T(0, .42, 0))
    m.d('rubber', lina(krzywa([(.66 * math.sin(a), 0, .74 * math.cos(a) - .78) for a in np.linspace(2.45, 3.83, 12)], krok=.05), [przekroj(.02, .14, 8, 20)] * len(krzywa([(.66 * math.sin(a), 0, .74 * math.cos(a) - .78) for a in np.linspace(2.45, 3.83, 12)], krok=.05)), (0, 1, 0), 40), R('x', -8), T(0, .42, 0))
    for s in (-1, 1): m.d('czern', extr(B._lagodnie([(-.05, -.02), (.05, -.02), (.06, .44), (-.06, .44)], .04), .03, {'bevel': .008}), R('y', 90), R('x', -14), T(s * .43, .02, -.12)); m.d('czern', rowkowany([[0, 0], [.09, 0], [.085, .05], [0, .055]], 14, .008, 84, .4, 0, .05), R('z', -90 * s), T(s * .68 if 0 else s * .455, .4, -.26)); m.wez(sruba(.025, 'krzyz', 'nickel'), R('z', -90 * s), T(s * .5, .4, -.26))
    m.d('czern', box(.2, .1, .12, .025), T(0, .3, .02)); m.d('nickel', lathe([[0, 0], [.04, 0], [.045, .05], [.038, .05], [.03, .02], [0, .015]]), R('x', 165), T(0, .29, .1)); m.d('glow', dome(.026, .02), R('x', 165), T(0, .27, .105)); return m.m(R('x', -78), T(0, .55, 0))


def lupa_3():
    m = Model(); r = .5; m.d('glass', soczewka(r - .01, .09)); m.d('chrome', lathe([[r - .02, -.05], [r + .1, -.05], [r + .115, -.035], [r + .115, .035], [r + .1, .055], [r - .02, .055], [r - .012, 0], [r - .02, -.05]], 88)); m.d('czern', ring(r + .1, r + .005, .012), T(0, -.052, 0))
    for i in range(20): m.d('glow', dome(.018, .012), R('x', 180), T(r + .052, -.055, 0), R('y', i * 18))
    m.d('glass', soczewka(.17, .06), T(-.36, .13, .0) if 0 else T(-.74, .03, 0)); m.d('chrome', lathe([[.16, -.03], [.2, -.03], [.205, 0], [.2, .03], [.16, .03], [.168, 0], [.16, -.03]], 48), T(-.74, .03, 0)); h = Model()
    h.d('chrome', lathe([[0, 0], [.06, 0], [.07, .03], [.05, .07], [.045, .22], [.09, .26], [.1, .28], [0, .28]])); h.d('blued', rowkowany([[0, .28], [.095, .28], [.11, .33], [.12, .6], [.125, .9], [.115, 1.15], [.09, 1.28], [0, 1.28]], 10, .01, 80, .35, .36, 1.12)); h.d('chrome', ring(.115, .06, .025), T(0, .34, 0)); h.d('chrome', lathe([[0, 1.27], [.095, 1.27], [.1, 1.3], [.085, 1.36], [0, 1.37]])); h.d('czern', radelko(.092, .05, 28, .008), T(0, 1.32, 0)); h.d('red', box(.05, .14, .03, .01), T(0, .5, .11)); m.wez(h, R('z', -90), T(r + .1, 0, 0)); return m.m(R('z', 24), R('x', 10), T(0, .72, 0), R('y', -35))


SPIS = {'narzedzie_screw': (wkretak_0, {}), **{f'narzedzie_screw_{i}': (f, {'kat': (-.6, .25)}) for i, f in enumerate((wkretak_0, wkretak_1, wiertarka, lambda: wiertarka('w_żółty', True)))}, 'narzedzie_power': (wiertarka, {'kat': (1.2, .2)}),
        'narzedzie_wrench': (klucz_0, {}), 'narzedzie_wrench_0': (klucz_0, {'kat': (-.3, .7)}), **{f'narzedzie_wrench_{i}': ((lambda i=i: grzechotka(i)), {'kat': (-.35, .5)}) for i in (1, 2, 3)},
        'narzedzie_pliers': (szczypce, {'kat': (-.3, .2)}), 'narzedzie_hammer': (mlotek, {'kat': (-.4, .35)}), 'narzedzie_oil': (oliwiarka, {'kat': (-.2, .25)}), 'narzedzie_lut': (lutownica, {'kat': (-.2, .25)}), 'narzedzie_air': (gruszka, {'kat': (-.2, .25)}), 'narzedzie_magnet': (magnes, {'kat': (-.4, .25)}), 'narzedzie_crank': (korbka, {'kat': (-.4, .45)}), 'narzedzie_file': (pilnik, {'kat': (-.2, .3)}), 'narzedzie_meter': (miernik, {'kat': (-.3, .15)}), 'narzedzie_link': (zlacze, {'kat': (-.4, -.0)}),
        'narzedzie_lens': (lupa_0, {'kat': (-.4, .6)}), **{f'narzedzie_lens_{i}': (f, {'kat': (-.4, .6)}) for i, f in enumerate((lupa_0, okulary, lupa_naglowna, lupa_3))}}
