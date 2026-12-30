"""Zegarek kieszonkowy: koperta z moletowanym bokiem, giloszowany dekiel, koronka cebulka, wskazówki z oczkiem, łańcuszek z ogniw."""
import math
import numpy as np
from mathutils import Matrix, Vector
import bryly as B
from detale.lampa import H, PI2, T, R, na, gl, falisty, drut, lekko, _scal

AZ = lambda g: g.obroc('x', H)
AZb = lambda g: g.obroc('x', -H)


def wskazowka(l, w, r, y0):
    """Cienka wskazówka z okrągłym oczkiem pod czubkiem; jeden obrys, bez nakładania brył"""
    ys = np.r_[np.linspace(.03, y0 - r, 5), y0 + r * np.sin(np.linspace(-H, H, 15))[1:-1], np.linspace(y0 + r, l, 4)]
    hw = lambda y: max(w * (1 - .55 * y / l) if y < l * .985 else .004, math.sqrt(max(0, r * r - (y - y0) ** 2)))
    p = [[hw(y), y] for y in ys]; t = [[-.02, -.02], [-.016, -.1], [0, -.12], [.016, -.1], [.02, -.02]]
    return B.extr(p + [[-x, y] for x, y in reversed(p)] + t, .016, {'bevel': .004, 'holes': [{'c': [0, y0 + r * .12, r * .66]}]})


def gilosz(r0, r1, zf, nr=22, na_=192, k=24, amp=.0055):
    """Pierścień kopuły z falistym giloszem; kończy się gładko na obu brzegach"""
    v, f = [], []; a = np.arange(na_) / na_ * PI2
    for i in range(nr + 1):
        t = i / nr; r = r0 + (r1 - r0) * t; e = min(1, 6 * t, 6 * (1 - t)); z = zf(r) + e * amp * np.sin(k * a + (1 if i % 4 < 2 else -1) * 1.1) ; v.append(np.stack([r * np.cos(a), r * np.sin(a), -z], 1))
    f = [(i * na_ + j, (i + 1) * na_ + j, (i + 1) * na_ + (j + 1) % na_, i * na_ + (j + 1) % na_) for i in range(nr) for j in range(na_)]
    return B.Siatka(np.concatenate(v), f)


@lekko
def popraw(P):
    Y = -.35; o = T((0, Y, 0))
    # --- koperta: ranty, wrąb ramki, moletowany pas, zawias, szyjka
    c = P['koperta']; c.b = []
    c.dodaj('gold', AZ(B.lathe([[0, .16], [1.42, .16], [1.42, -.3], [1.505, -.3], [1.522, -.288], [1.526, -.21]] + gl([[1.53, -.2], [1.565, -.17], [1.588, -.125]], .03) + [[1.592, -.1], [1.578, -.095], [1.578, .125], [1.592, .13], [1.59, .15], [1.572, .182], [1.55, .19], [1.546, .2], [1.556, .21]] + gl([[1.558, .235], [1.54, .29], [1.49, .35], [1.42, .392], [1.38, .4]], .04) + [[1.362, .396], [1.352, .38], [1.346, .33], [1.34, .2], [0, .2]], 112, .004)), o)
    c.dodaj('gold', AZ(falisty([[1.57, -.088], [1.59, -.084], [1.602, -.074], [1.602, .104], [1.59, .114], [1.57, .118]], 480, lambda a, r, y: -.014 * np.abs(np.sin(a * 60)) if r > 1.6 else 0 * a)), o)
    for i, y in enumerate((-.13, 0, .13)): c.dodaj('gold', B.lathe([[0, -.06], [.034, -.06], [.04, -.052], [.04, .052], [.034, .06], [0, .06]], 16, .003).przesun(-1.535, Y + y, -.262))
    c.dodaj('steel', B.cyl(.012, .4).przesun(-1.535, Y, -.262))
    c.dodaj('gold', B.lathe([[.1, 1.19], [.27, 1.19], [.262, 1.225], [.225, 1.245], [.2, 1.26], [.19, 1.3], [.19, 1.38], [.21, 1.388], [.21, 1.402], [.1, 1.406]], 40, .005))
    for s in (-1, 1): c.dodaj('gold', B.lathe([[0, 0], [.066, 0], [.066, .036], [.056, .046], [0, .05]], 24, .003), na((s * .175, 1.325, 0), (s, 0, 0))); c.dodaj('czern', B.box(.006, .09, .014, .001).przesun(s * .224, 1.325, 0))
    # --- koronka cebulka
    c = P['koronka']; c.b = []
    c.dodaj('gold', falisty([[0, -.115], [.12, -.115], [.18, -.11], [.225, -.09], [.25, -.05], [.258, 0], [.25, .05], [.222, .1], [.175, .14], [.12, .166], [.114, .176], [.09, .186]] + [[.05, .2], [0, .205]], 144, lambda a, r, y: -.022 * np.abs(np.sin(a * 12)) ** 1.5 * min(1, max(0, (r - .12) / .07))))
    # --- uszko i łańcuszek z przeplatanych ogniw
    c = P['ucho']; c.b = []
    st = [[-.2, -.375, 0], [-.27, -.33, 0], [-.335, -.18, 0], [-.375, .02, 0], [-.35, .2, 0], [-.24, .345, 0], [0, .405, 0], [.24, .345, 0], [.35, .2, 0], [.375, .02, 0], [.335, -.18, 0], [.27, -.33, 0], [.2, -.375, 0]]
    c.dodaj('gold', B.przeciagnij(B.krzywa(st, krok=.05), B.kolo(1, 16), skala=lambda t: .036 + .018 * math.sin(math.pi * t)))
    og = [[x + s * .058, y] for s, x, y in ()]
    k = [[.062 * math.cos(a) + (.05 if math.cos(a) > 0 else -.05), .062 * math.sin(a), 0] for a in np.linspace(.13, PI2 - .13, 14)]; og = drut(k, .021, True, .034, 8)
    x = .4; n = 0
    while x < 1.6:
        s = x - .4; y = .2 - .16 * math.sin(s * 2.8); a = math.atan(-.16 * 2.8 * math.cos(s * 2.8)) * .9; c.dodaj('gold', og.obroc('x', (H if n % 2 else 0) + .25).obroc('z', a).przesun(x, y, .02)); x += .148 * math.cos(a); n += 1
    e = T((x + .035, .2 - .16 * math.sin((x - .4) * 2.8), .02)); c.dodaj('gold', drut([[.075 * math.cos(a), .075 * math.sin(a), 0] for a in np.linspace(.4, PI2 - .1, 14)], .02, False, .035, 8), e); c.dodaj('gold', B.sph(.026), e @ T((.07, .02, 0)))
    # --- tarcza: emalia z fazą, złote punkty, tulejka
    c = P['tarcza']; c.b = [q for q in c.b if q[0].startswith('decal')]
    c.dodaj('cream', AZ(B.lathe([[0, -.02], [1.32, -.02], [1.325, -.012], [1.32, .008], [1.295, .02], [0, .02]], 96, .003)))
    for i in range(12): a = i * PI2 / 12; c.dodaj('gold', AZ(B.lathe([[.017, 0], [.013, .009], [0, .012]], 12, 0)).przesun(1.262 * math.sin(a), 1.262 * math.cos(a), .0245))
    c.dodaj('gold', AZ(B.lathe([[0, .02], [.05, .02], [.05, .036], [0, .036]], 24, .003))); c.dodaj('gold', AZ(B.lathe([[0, .02], [.03, .02], [.03, .03], [0, .03]], 16, .002)).przesun(0, -.51, 0))
    for id, l, w, r, y0, a in (('godzinowa', .66, .028, .068, .47, 1.0), ('minutowa', 1.04, .025, .06, .8, -1.05)):
        c = P[id]; c.b = []; c.dodaj('blue', wskazowka(l, w, r, y0), R(a, 4, 'Z')); c.dodaj('blue', AZ(B.lathe([[.016, -.009], [.055, -.009], [.055, .009], [.045, .014], [.016, .014]], 28, .003)))
        if id == 'minutowa': c.dodaj('gold', AZ(B.lathe([[0, -.04], [.026, -.04], [.026, .02], [.036, .022], [.034, .032], [.016, .038], [0, .039]], 24, .003)))
    c = P['sekundnik']; c.b = []
    c.dodaj('red', B.extr([(-.009, -.02), (-.012, -.075), (.012, -.075), (.009, -.02), (.008, .03), (.0035, .2), (-.0035, .2), (-.008, .03)], .009, {'bevel': .002})); c.dodaj('gold', AZ(B.lathe([[0, -.014], [.018, -.014], [.026, -.006], [.026, .008], [.018, .014], [0, .015]], 18, .002)))
    # --- szkło: cienka skorupa z szeroką fazą
    c = P['szybka']; c.b = []; z = B.krzywa([[1.24, .088, 0], [1.1, .116, 0], [.7, .158, 0], [.35, .175, 0], [0, .18, 0]], krok=.1)[:, :2]
    c.dodaj('glass', AZ(B.lathe([[1.29, .0], [1.342, .0], [1.342, .03]] + z.tolist() + [[r * .985, y - .022] for r, y in z[::-1]] + [[1.29, 0]], 88, .003)), T((0, Y, .32)))
    # --- dekiel: skorupa z giloszem i gładką rozetą z gwiazdą
    c = P['dekiel']; c.b = []
    kp = B.krzywa([[1.44, .082, 0], [1.3, .112, 0], [1.1, .146, 0], [.85, .172, 0], [.6, .188, 0], [.3, .198, 0], [0, .2, 0]], krok=.03); zf = lambda r: float(np.interp(-r, -kp[:, 0], kp[:, 1]))
    pr = lambda a, b, n: [[r, zf(r)] for r in np.linspace(a, b, n)]
    c.dodaj('gold', AZb(B.lathe([[1.37, 0], [1.5, 0], [1.51, .01], [1.508, .03], [1.485, .05], [1.462, .056], [1.452, .066]] + pr(1.44, 1.19, 5) + [[1.182, zf(1.182) + .012], [1.165, zf(1.165) + .014], [1.15, zf(1.15) + .01], [1.145, zf(1.145)]], 104, .003)))
    c.dodaj('gold', gilosz(.5, 1.145, zf))
    c.dodaj('gold', AZb(B.lathe([[.5, zf(.5)], [.495, zf(.5) + .012], [.478, zf(.48) + .014], [.462, zf(.46) + .01], [.455, zf(.45)]] + pr(.45, 0, 4), 64, .003)))
    c.dodaj('gold', AZb(B.lathe([[1.37, 0]] + [[r - .01, max(.0, zf(r) - .034)] for r in np.linspace(1.36, 0.01, 12)] + [[0, .166]], 64, 0)).m(Matrix.Identity(4)))
    c.b[-1][1].f = [q[::-1] for q in c.b[-1][1].f]
    v = [(0, 0, -zf(0) - .03)]; f = []  # gwiazda ośmioramienna o ściętych ścianach
    for i in range(16): a = i / 16 * PI2 + H; r = .13 if i % 2 else (.39 if i % 4 == 0 else .25); v.append((r * math.cos(a), r * math.sin(a), -zf(r) - .002 - (.006 if i % 2 else 0)))
    f = [(0, (i + 1) % 16 + 1, i + 1) for i in range(16)]; g = B.Siatka(v, f, None, 5); c.dodaj('gold', g)
