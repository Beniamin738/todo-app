"""Wentylator stołowy: kosze ze skręconego cienkiego drutu, łopatki ze skrętem, odlewana stopa, żaluzje pokrywy."""
import math
import numpy as np
from mathutils import Matrix, Vector
import bryly as B
from detale.lampa import H, PI2, T, R, na, gl, falisty, radelko, perf, drut, szesc, lzejsze

AZ = lambda g: g.obroc('x', H)
AZb = lambda g: g.obroc('x', -H)


def lopatka(x0=.09, n=18, m=10, th=.02):
    """Łopatka w kierunku +y: szeroki płat, skręt malejący ku końcowi, lekkie wybrzuszenie"""
    rr = [.15, .2, .3, .45, .65, .85, 1.02, 1.16, 1.26, 1.315, 1.33]; hw = [.085, .11, .2, .33, .435, .47, .45, .385, .27, .14, .02]; xs = [0, 0, -.02, -.06, -.095, -.11, -.105, -.09, -.07, -.05, -.04]
    rs = .15 + 1.18 * np.sin(np.linspace(0, H, n)) ** 1.0; v = []
    for s in (1, -1):
        for r in rs:
            w, c = np.interp(r, rr, hw), np.interp(r, rr, xs); a = .62 - .34 * (r - .15) / 1.18
            for t in np.linspace(-1, 1, m + 1):
                q = t * w; z = .06 * w * (1 - t * t) + s * th / 2 * (1 - abs(t) ** 6) ** .5; x = c + q; f = (r - .15) / 1.18
                y = r - .05 * f * t * t * (1 if r > .9 else .3)
                v.append((x * math.cos(a) - z * math.sin(a), y, x * math.sin(a) + z * math.cos(a)))
    N = n * (m + 1); q = lambda s, i, j: s * N + i * (m + 1) + j; f = []
    for i in range(n - 1):
        for j in range(m): f += [(q(0, i, j), q(0, i, j + 1), q(0, i + 1, j + 1), q(0, i + 1, j)), (q(1, i, j), q(1, i + 1, j), q(1, i + 1, j + 1), q(1, i, j + 1))]
    for i in (0, n - 1):
        for j in range(m): f.append((q(0, i, j), q(0, i, j + 1), q(1, i, j + 1), q(1, i, j)))
    from detale.lampa import _scal
    return B.napraw(B._z_bmesh(_scal(B.Siatka(v, f))))


def popraw(P):
    lzejsze(P)
    # --- stopa: odlew ze schodkiem, szyjka, siodło silnika z pokrętłem pochylenia, przyciski, kabel z wtyczką
    c = P['podstawa']; c.b = []
    c.dodaj('paint', B.lathe([[0, -1.93], [.95, -1.93], [1.0, -1.9], [1.02, -1.86], [1.012, -1.83]] + gl([[1.0, -1.805], [.96, -1.77], [.88, -1.735], [.72, -1.69], [.55, -1.655], [.43, -1.625]], .05) + [[.415, -1.605], [.385, -1.6]] + gl([[.375, -1.585], [.28, -1.52], [.205, -1.4], [.17, -1.2], [.157, -.98]], .05) + [[.19, -.965], [.195, -.945], [.195, -.915], [.18, -.9], [.15, -.89], [0, -.89]], 96, .008))
    c.dodaj('chrome', B.lathe([[.99, -1.885], [1.028, -1.882], [1.04, -1.868], [1.04, -1.842], [1.028, -1.828], [.99, -1.825]], 112, .005))
    c.dodaj('rubber', B.lathe([[.86, -1.95], [.94, -1.95], [.955, -1.94], [.955, -1.925], [.86, -1.925], [.86, -1.95]], 80, .004))
    sio = [(-.2, -.9), (.2, -.9)] + [(.27 * 1, -.76)] + [(.885 * math.sin(a), .15 - .885 * math.cos(a)) for a in np.linspace(.36, -.36, 15)] + [(-.27, -.76)]
    c.dodaj('paint', B.extr(sio, .3, {'bevel': .03}).przesun(0, 0, -.13))
    c.dodaj('steel', B.cyl(.045, .56).obroc('z', H).przesun(0, -.82, -.13))
    for s in (-1, 1): c.dodaj('chrome', B.lathe([[.04, 0], [.085, 0], [.09, .008], [.085, .018], [.04, .018]]).obroc('z', -s * H).przesun(s * .25, -.82, -.13))
    c.dodaj('black', radelko(.095, .07, 24, .012).obroc('z', -H).przesun(.315, -.82, -.13)); c.dodaj('chrome', B.dome(.05, .018).obroc('z', -H).przesun(.35, -.82, -.13)); c.dodaj('chrome', szesc(.075, .05).obroc('z', H).przesun(-.29, -.82, -.13))
    pl = T((0, -1.655, .62)) @ R(.255, 4, 'X')  # tabliczka przycisków
    c.dodaj('chrome', B.extr(B._lagodnie([(-.42, -.135), (.42, -.135), (.42, .135), (-.42, .135)], .1), .05, {'bevel': .012}).obroc('x', -H), pl)
    for i in range(3):
        x = -.26 + i * .26
        c.dodaj('black', B.lathe([[0, .02], [.105, .02], [.105, .032], [.1, .036], [.088, .036], [.088, .028], [0, .028]], 40, .003).przesun(x, 0, 0), pl)
        c.dodaj('black' if i else 'red', B.lathe([[0, .02], [.082, .02], [.082, .066], [.074, .076]] + gl([[.066, .077], [.04, .07], [0, .066]], .02), 40, .004).przesun(x, 0, 0), pl)
    for s in (-1, 1): c.dodaj('steel', B.lathe([[0, .02], [.026, .02], [.026, .028], [.016, .036], [0, .038]], 20, .002).przesun(s * .392, 0, 0), pl)
    c.dodaj('rubber', B.lathe([[0, 0], [.085, 0], [.085, .03], [.062, .045], [.058, .13], [.048, .16], [.04, .17], [0, .17]], 24), na((0, -1.8, -.9), (0, -.12, -1)))
    c.dodaj('rubber', drut([[0, -1.81, -.98], [.02, -1.84, -1.12], [.22, -1.905, -1.28], [.6, -1.907, -1.33], [1.0, -1.9, -1.27], [1.2, -1.87, -1.14], [1.27, -1.84, -.98]], .04, krok=.05, n=12))
    wt = na((1.285, -1.838, -.98), (.1, 0, 1))
    c.dodaj('bakelit', falisty([[0, -.05], [.045, -.05], [.055, -.04], [.06, .02], [.085, .05], [.108, .08], [.108, .2], [.1, .212], [0, .212]], 96, lambda a, r, y: -.007 * (np.sin(a * 12) > .2) if r > .107 else 0 * a), wt)
    for s in (-1, 1): c.dodaj('brass', B.lathe([[0, .2], [.018, .2], [.018, .36], [.01, .375], [0, .377]], 14, .003).przesun(s * .045, 0, 0), wt)
    # --- obudowa silnika: odlew z żebrami, gniazdo łożyska, olejarka
    c = P['silnik']; c.b = []
    zew = [[.807, -.35], [.87, -.35], [.88, -.342], [.88, .1]] + gl([[.876, .16], [.84, .25], [.76, .315], [.66, .342]], .035) + [[.6, .348], [.3, .36], [.285, .366], [.27, .4], [.2, .41], [.14, .41], [.13, .43], [.1, .43], [.095, .42], [.095, .28]]
    c.dodaj('paint', AZ(B.lathe(zew + [[.81, .28], [.81, -.34], [.807, -.35]], 112, .006)))
    for i in range(18): a = (i + .5) / 18 * PI2; c.dodaj('paint', B.box(.3, .022, .03, .009).przesun(.45, 0, .356).obroc('z', a))
    c.dodaj('chrome', AZ(B.lathe([[.875, -.125], [.9, -.122], [.91, -.112], [.91, -.088], [.9, -.078], [.875, -.075]], 112, .004)))
    c.dodaj('steel', AZ(B.lathe([[0, .3], [.09, .3], [.09, .735], [.08, .75], [0, .75]], 32, .006)))
    c.dodaj('brass', AZ(B.lathe([[.088, .4], [.125, .4], [.125, .438], [.118, .446], [.088, .446]], 32, .004)))
    c.dodaj('brass', B.lathe([[0, 0], [.045, 0], [.045, .03], [.036, .035], [.036, .06], [.03, .072], [0, .076]], 20, .004), na((0, .872, .06), (0, 1, 0)))
    for i in range(3): a = i * PI2 / 3 + H; c.dodaj('steel', AZ(B.lathe([[0, 0], [.036, 0], [.036, .016], [.026, .026], [0, .028]], 20, .003)).przesun(.235 * math.cos(a), .235 * math.sin(a), .4)); c.dodaj('czern', B.box(.056, .01, .008, .002).obroc('z', a * 1.7).przesun(.235 * math.cos(a), .235 * math.sin(a), .426))
    # --- tylny kosz: cienki drut, talerz mocujący na dystansach
    c = P['kosz2']; c.b = []
    c.dodaj('chrome', drut([[1.5 * math.cos(a), 1.5 * math.sin(a), 0] for a in np.arange(24) / 24 * PI2], .03, True, .07, 12))
    c.dodaj('chrome', drut([[.95 * math.cos(a), .95 * math.sin(a), -.032] for a in np.arange(16) / 16 * PI2], .013, True, .08))
    for i in range(36): a = i / 36 * PI2; c.dodaj('chrome', drut([[r * math.cos(a + d), r * math.sin(a + d), z] for r, d, z in ((.42, 0, -.022), (.7, .05, -.03), (1.05, .15, -.028), (1.5, .3, -.004))], .0095, krok=.16, n=5))
    c.dodaj('chrome', AZ(B.lathe([[.2, -.045], [.45, -.045], [.462, -.036], [.462, -.01], [.45, 0], [.4, 0], [.385, -.012], [.25, -.012], [.235, 0], [.21, 0], [.2, -.01], [.2, -.045]], 80, .004)))
    for i in range(4): a = i * H + .4; x, y = .335 * math.cos(a), .335 * math.sin(a); c.dodaj('steel', AZ(B.cyl(.03, .09)).przesun(x, y, -.08)); c.dodaj('steel', AZ(szesc(.05, .024)).przesun(x, y, 0))
    # --- śmigło: tłoczone łopatki na krzyżaku z nitami
    c = P['smiglo']; c.b = []; l = lopatka()
    for i in range(4):
        a = i * H; c.dodaj('brass', l.obroc('z', a)); M = R(a, 4, 'Z') @ R(.58, 4, 'Y').inverted()
        c.dodaj('brass', B.extr(B._lagodnie([(-.07, .1), (.07, .1), (.062, .34), (.04, .46), (-.04, .46), (-.062, .34)], .03), .022, {'bevel': .006}).przesun(0, 0, .024), M)
        for x, y in ((-.028, .3), (.028, .3), (0, .41)): c.dodaj('brass', AZ(B.dome(.016, .011)).przesun(x, y, .034), M)
    c.dodaj('brass', AZ(B.lathe([[0, -.12], [.19, -.12], [.205, -.108], [.21, -.05], [.235, -.03], [.24, -.01], [.24, .05], [.232, .066]] + gl([[.21, .075], [.205, .12], [.18, .2], [.12, .262], [.05, .288]], .03) + [[.042, .29], [.038, .298], [0, .3]], 64, .006)))
    c.dodaj('steel', B.cyl(.026, .02).przesun(0, -.206, -.08))
    # --- przedni kosz: spiralne pręciki, taśmowa obręcz, zatrzaski i emblemat
    c = P['kosz1']; c.b = []
    c.dodaj('chrome', AZ(B.lathe([[1.468, -.488], [1.53, -.488], [1.54, -.48], [1.54, -.42], [1.53, -.41], [1.505, -.41], [1.49, -.42], [1.49, -.47], [1.468, -.478], [1.468, -.488]], 128, .004)))
    for r, z in ((1.15, -.063), (.7, .047)): c.dodaj('chrome', drut([[r * math.cos(a), r * math.sin(a), z] for a in np.arange(20) / 20 * PI2], .014, True, .08))
    for i in range(40):
        a = i / 40 * PI2; c.dodaj('chrome', drut([[r * math.cos(a + d), r * math.sin(a + d), z] for r, d, z in ((.27, 0, .075), (.7, .1, .062), (1.15, .24, -.048), (1.4, .33, -.19), (1.475, .36, -.3), (1.487, .365, -.44))], .0095, krok=.12, n=5))
    c.dodaj('chrome', AZ(B.lathe([[.24, .055], [.315, .055], [.33, .068], [.332, .115], [.322, .135], [.3, .14], [.285, .13], [.24, .13], [.24, .055]], 72, .005)))
    c.dodaj('paint', AZ(B.lathe([[0, .066], [.29, .066], [.29, .128]] + gl([[.28, .134], [.2, .15], [0, .16]], .04), 64, .004)))
    c.dodaj('chrome', AZ(B.lathe([[.178, .14], [.196, .14], [.194, .16], [.187, .163], [.18, .16], [.178, .14]], 56, .003)))
    pl3 = [(.0, .02), (.05, .035), (.105, .075), (.14, .055), (.15, .005), (.125, -.035), (.06, -.03)]
    for i in range(3): c.dodaj('chrome', B.extr(gl(pl3 + [pl3[0]], .02)[:-1], .018, {'bevel': .005}).przesun(0, 0, .157).obroc('z', i * PI2 / 3 + .5))
    c.dodaj('chrome', AZ(B.dome(.032, .022)).przesun(0, 0, .155))
    for i in range(4):
        a = i * H + math.pi / 4; q = B.napraw(B.przeciagnij(B.krzywa([[1.5, -.4, 0], [1.548, -.405, 0], [1.553, -.48, 0], [1.55, -.6, 0], [1.525, -.622, 0], [1.49, -.612, 0]], krok=.03), [(-.007, -.06), (.007, -.06), (.007, .06), (-.007, .06)])); c.dodaj('chrome', AZ(q).obroc('z', a)); c.dodaj('steel', B.dome(.02, .014).obroc('z', -H).przesun(1.553, 0, -.5).obroc('z', a))
    # --- pokrywa: skorupa z prawdziwymi żaluzjami, filtr za nimi
    c = P['tyl']; c.b = []
    kp = B.krzywa([[.83, .118, 0], [.76, .186, 0], [.6, .285, 0], [.42, .34, 0], [.25, .367, 0], [.18, .372, 0]], krok=.012); yr = lambda r: float(np.interp(-r, -kp[:, 0], kp[:, 1]))
    pr = lambda r0, r1, k: [[r, yr(r)] for r in np.linspace(r0, r1, k)]; ra, rb = .64, .27
    wn = lambda L: [[r - .012, y - .035] for r, y in L]
    zw = [[.8, 0], [.85, 0], [.86, .008], [.86, .06], [.85, .075]] + pr(.83, ra, 7)
    c.dodaj('paint', AZb(B.lathe(zw + wn(pr(ra, .82, 6)) + [[.8, .06], [.8, 0]], 96, .005)))
    zw = pr(rb, .19, 4) + [[.178, .385], [.15, .392], [.12, .392], [.11, .38], [.055, .38], [.055, .33], [.17, .33]] + wn(pr(.2, rb, 3)); c.dodaj('paint', AZb(B.lathe(zw + [zw[0]], 72, .005)))
    def zal(u, v, w):
        r = ra + (rb - ra) * v; a = u * PI2; y = yr(r) - w * .035; r -= .012 * w; return (r * math.cos(a), -r * math.sin(a), -y)
    c.dodaj('paint', perf(zal, 28, 1, .33))
    c.dodaj('black', AZb(B.lathe([[.24, .27], [.68, .16], [.68, .15], [.24, .26], [.24, .27]], 48, 0)))
    for r in (ra + .012, rb - .008): y = yr(r); c.dodaj('paint', drut([[r * math.cos(a), r * math.sin(a), -y - .002] for a in np.arange(16) / 16 * PI2], .009, True, .06))
    c.dodaj('brass', AZb(B.lathe([[.052, .3], [.075, .3], [.075, .39], [.052, .39], [.052, .3]], 32, .004)))
    # --- gałka obrotu: bakelit z żłobkami
    c = P['galka']; c.b = []
    c.dodaj('black', AZb(falisty([[0, -.07], [.1, -.07], [.128, -.062], [.132, -.05], [.13, .035], [.12, .05], [.105, .056], [.09, .056], [.085, .05], [0, .05]], 144, lambda a, r, y: -.012 * np.abs(np.sin(a * 9)) ** 3 if r > .115 else 0 * a)))
    c.dodaj('steel', AZ(B.lathe([[0, -.16], [.03, -.16], [.03, -.05], [.05, -.04], [.05, .15], [.042, .16], [0, .16]], 24, .004)))
    # --- stojan: pakiet blach z rowkami, wspornik wału z tuleją
    c = P['stojan']; c.usun('blacha'); c.usun('podklad'); pk = []
    for i in range(7): z = -.005 + i * .02; pk += [[.572, z + .001], [.575, z + .003], [.575, z + .015], [.572, z + .017], [.568, z + .0185]]
    c.dodaj('blacha', AZ(B.lathe([[.505, -.006]] + pk + [[.505, .134], [.505, -.006]], 96, 0)))
    c.dodaj('podklad', AZ(B.lathe([[0, -.055], [.77, -.055], [.782, -.045], [.782, -.02], [.77, -.008], [.7, -.006], [.69, -.014], [.62, -.014], [.61, -.006], [0, -.005]], 80, .004)))
    bk = B._lagodnie([(-.1, -.05), (.1, -.05), (.1, .05), (-.1, .05)], .03)
    c.dodaj('podklad', B.extr(bk, .34, {'bevel': .01}).przesun(-.244, -.29, .16)); c.dodaj('podklad', B.extr(B._lagodnie([(-.16, -.085), (.16, -.085), (.16, .085), (-.16, .085)], .03), .022, {'bevel': .006}).przesun(-.244, -.29, .004))
    c.dodaj('podklad', B.lathe([[.036, -.05], [.09, -.05], [.09, .05], [.036, .05], [.036, -.05]]).przesun(-.244, -.29, .42)); c.dodaj('podklad', B.box(.12, .09, .09, .015).przesun(-.244, -.29, .345))
    for s in (-1, 1): c.dodaj('steel', AZ(B.lathe([[0, 0], [.026, 0], [.026, .014], [.018, .022], [0, .023]], 16, .003)).przesun(-.244 + s * .13, -.29, .015))
    # --- wirnik: wentylatorek i skręcone pręty zostają, gładki pakiet blach
    c = P['wirnik']; c.usun('blacha'); pk = []
    for i in range(8): z = -.064 + i * .0165; pk += [[.265, z], [.268, z + .002], [.268, z + .012], [.265, z + .014], [.261, z + .0152]]
    c.dodaj('blacha', AZ(B.lathe([[0, -.066]] + pk + [[.17, .068], [.16, .06], [.06, .06], [.055, .075], [0, .075]], 72, 0)))
