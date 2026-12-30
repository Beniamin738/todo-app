"""Budzik z dzwonkami: tłoczona koperta, schodkowa ramka z wypukłym szkłem, dzwonki z rantem, wskazówki z masą świecącą."""
import math
import numpy as np
from mathutils import Matrix, Vector
import bryly as B
from detale.lampa import H, PI2, T, R, na, gl, falisty, radelko, drut, szesc, lekko

AZ = lambda g: g.obroc('x', H)
AZb = lambda g: g.obroc('x', -H)


def wskazowka(l, w, th=.022):
    """Wskazówka z okienkiem na masę świecącą: (obrys, masa)"""
    L = gl([[.022, .06], [.02, l * .3], [w * .75, l * .42], [w, l * .56], [w * .72, l * .74], [.02, l * .9], [.007, l]], .03); L += [[-x, y] for x, y in reversed(L)]
    t = [[-.02, -.05], [-.03, -.12], [-.022, -.18], [.022, -.18], [.03, -.12], [.02, -.05]]
    ok = gl([[0, l * .4], [w * .55, l * .46], [w * .72, l * .56], [w * .5, l * .7], [0, l * .83], [-w * .5, l * .7], [-w * .72, l * .56], [-w * .55, l * .46], [0, l * .4]], .025)[:-1]
    return B.extr(L + t, th, {'bevel': .005, 'holes': [{'p': ok}]}), B.extr(ok, th * .55, {'bevel': .003})


@lekko
def popraw(P):
    Y = -.3
    # --- koperta: bęben z zawiniętymi brzegami, chromowana ramka, toczone nóżki, uchwyt, szczelina młoteczka
    c = P['koperta']; c.b = []; o = T((0, Y, 0))
    c.dodaj('paint', AZ(B.lathe([[0, .42], [1.26, .42], [1.26, -.49], [1.268, -.5], [1.335, -.5], [1.35, -.49], [1.35, -.36], [1.344, -.352], [1.344, -.342], [1.35, -.334], [1.35, .33], [1.344, .338], [1.344, .348], [1.35, .356], [1.35, .47], [1.34, .48], [0, .48]], 104, .006)), o)
    c.dodaj('chrome', AZ(B.lathe([[1.24, .5], [1.24, .565], [1.228, .575], [1.228, .592], [1.24, .604], [1.265, .61]] + gl([[1.29, .608], [1.35, .592], [1.4, .56], [1.426, .51]], .03) + [[1.43, .485], [1.424, .455], [1.41, .44], [1.385, .436], [1.378, .425], [1.34, .42], [1.34, .5], [1.24, .5]], 128, .004)), o)
    c.dodaj('chrome', AZ(B.lathe([[1.34, -.472], [1.375, -.468], [1.402, -.452], [1.41, -.425], [1.402, -.398], [1.375, -.382], [1.34, -.378]], 112, .004)), o)
    for s in (-1, 1):
        a, b = Vector((s * .72, -1.31, 0)), Vector((s * 1.06, -1.88, .15)); d = b - a; L = d.length
        c.dodaj('chrome', B.lathe([[0, -.02], [.13, -.02], [.135, .02], [.135, .07], [.12, .085], [.095, .09], [.088, .11]] + gl([[.085, .14], [.066, .3], [.058, L * .68]], .06) + [[.075, L * .7], [.078, L * .72], [.075, L * .74], [.06, L * .76]] + gl([[.066, L * .785], [.115, L * .87], [.13, L * .97], [.12, L * 1.08], [.08, L * 1.15]], .035) + [[0, L * 1.165]], 32, .004), na(a, d))
    L = [[-.62, .98, 0], [-.635, 1.3, 0], [-.6, 1.68, 0], [-.42, 1.96, 0], [0, 2.075, 0], [.42, 1.96, 0], [.6, 1.68, 0], [.635, 1.3, 0], [.62, .98, 0]]
    c.dodaj('chrome', B.przeciagnij(B.krzywa(L, krok=.07), B.kolo(1, 14), skala=lambda t: .034 + .021 * math.exp(-((t - .5) / .13) ** 4)))
    for s in (-1, 1):
        c.dodaj('chrome', B.lathe([[.03, -.14], [.1, -.14], [.1, -.07], [.09, -.06], [.06, -.055], [.06, .02], [.052, .032], [.03, .036]], 28, .005).przesun(s * .622, 1.02, 0))
        c.dodaj('chrome', B.lathe([[.03, -.018], [.058, -.014], [.058, .014], [.03, .018]], 24, .004), na((s * .33, 2.0, 0), (1, -s * .42, 0)))
    pl = T((0, Y, 0)); luk = [(1.362 * math.sin(a), 1.362 * math.cos(a)) for a in np.linspace(-.2, .2, 9)] + [(1.33 * math.sin(a), 1.33 * math.cos(a)) for a in np.linspace(.2, -.2, 9)]
    c.dodaj('chrome', B.extr(luk, .17, {'bevel': .004}), pl)
    luk = [(1.366 * math.sin(a), 1.366 * math.cos(a)) for a in np.linspace(-.13, .13, 9)] + [(1.34 * math.sin(a), 1.34 * math.cos(a)) for a in np.linspace(.13, -.13, 9)]; c.dodaj('czern', B.extr(luk, .07, {'bevel': .001}), pl)
    for s in (-1, 1): c.dodaj('steel', B.dome(.022, .014), na((1.36 * math.sin(s * .166), Y + 1.36 * math.cos(s * .166), 0), (s * .166, 1, 0)))
    # --- dzwonki: czasza z grubym rantem, gwintowany trzpień, nakrętka kołpakowa
    for id, s in (('dzwon1', -1), ('dzwon2', 1)):
        c = P[id]; c.b = []; M = R(-s * .5, 4, 'Z')
        z = B.krzywa([[.553, .035, 0], [.54, .1, 0], [.49, .21, 0], [.39, .32, 0], [.25, .392, 0], [.11, .418, 0], [.055, .42, 0]], krok=.045)[:, :2]; w = [[r * .955 - .004, y - .026] for r, y in z]
        c.dodaj('brass', B.lathe([[.532, .0], [.556, .0], [.566, .012], [.564, .03]] + z.tolist() + [[.045, .42], [.045, .39]] + w[::-1] + [[.524, .012], [.532, 0]], 72, .003), M)
        c.dodaj('steel', B.lathe([[0, -.24], [.05, -.24], [.05, .3], [.075, .305], [.075, .385], [.045, .39], [.045, .44], [0, .44]], 24, .004), M)
        c.dodaj('steel', B.lathe([[.04, .418], [.115, .418], [.12, .424], [.115, .434], [.04, .438]], 32, .003), M)
        c.dodaj('brass', falisty([[0, .434], [.072, .434], [.078, .442], [.078, .478], [.066, .488]] + gl([[.062, .492], [.056, .53], [.036, .56], [0, .57]], .02), 36, lambda a, r, y: np.minimum(r, .0675 / np.cos((a + math.pi / 6) % (math.pi / 3) - math.pi / 6)) - r if r > .069 else 0 * a), M)
    # --- młoteczek: cienki pręt, główka z fazami
    c = P['mlotek']; c.b = []
    c.dodaj('steel', B.lathe([[0, 0], [.022, 0], [.022, .5], [.036, .515], [.036, .6], [0, .6]], 16, .004))
    c.dodaj('steel', B.lathe([[0, -.15], [.075, -.15], [.1, -.135], [.108, -.11], [.108, -.07], [.082, -.05], [.078, 0], [.082, .05], [.108, .07], [.108, .11], [.1, .135], [.075, .15], [0, .15]], 36, .008).obroc('z', -H).przesun(0, .62, 0))
    c.dodaj('brass', B.dome(.034, .026).przesun(0, .694, 0))
    # --- tarcza: tłoczony brzeg, punkty godzin, wskazówka budzenia
    c = P['tarcza']; c.b = [q for q in c.b if q[0].startswith('decal')]
    c.dodaj('cream', AZ(B.lathe([[0, -.02], [1.245, -.02], [1.25, -.012], [1.25, .03], [1.238, .04], [1.222, .04], [1.212, .026], [0, .026]], 96, .003)))
    for i in range(12): a = i * PI2 / 12; c.dodaj('steel', AZ(B.lathe([[.024, 0], [.022, .008], [.012, .014], [0, .015]], 14, 0)).przesun(1.18 * math.sin(a), 1.18 * math.cos(a), .026))
    c.dodaj('copper', B.extr([(-.014, -.1), (.014, -.1), (.012, .3), (.034, .33), (0, .46), (-.034, .33), (-.012, .3)], .008, {'bevel': .002}).przesun(0, 0, .036), R(-2.6, 4, 'Z')); c.dodaj('brass', AZ(B.lathe([[0, .026], [.055, .026], [.055, .044], [0, .044]], 28, .002)))
    for id, l, w, a in (('godzinowa', .62, .085, 1.0), ('minutowa', .98, .066, -1.05)):
        c = P[id]; c.b = []; g, m = wskazowka(l, w); M = R(a, 4, 'Z'); c.dodaj('black', g, M); c.dodaj('pom', m, M)
        c.dodaj('black', AZ(B.lathe([[.02, -.013], [.062, -.013], [.062, .011], [.05, .017], [.02, .017]], 28, .003)))
        if id == 'minutowa': c.dodaj('brass', AZ(B.lathe([[0, -.02], [.034, -.02], [.034, .03], [.046, .032], [.046, .044], [.03, .052], [0, .054]], 24, .003)))
    # --- szkło: wypukła skorupa z fazą na brzegu
    c = P['szybka']; c.b = []; z = B.krzywa([[1.205, .055, 0], [1.1, .098, 0], [.85, .148, 0], [.5, .184, 0], [0, .2, 0]], krok=.09)[:, :2]
    c.dodaj('glass', AZ(B.lathe([[1.205, .005], [1.234, .005], [1.234, .035]] + z.tolist() + [[r * .985, y - .024] for r, y in z[::-1]] + [[1.205, .005]], 80, .003)), T((0, Y, .56)))
    # --- dekiel: przetłoczenia, prawdziwe otwory, pokrętła nastawcze
    c = P['tyl']; c.b = []
    ot = [{'c': [-.3 + i * .15, -.65, .045]} for i in range(5)] + [{'c': [-.225 + i * .15, -.77, .032]} for i in range(4)]
    sz = lambda a0, a1, r0, r1: [(r1 * math.cos(a), r1 * math.sin(a)) for a in np.linspace(a0, a1, 9)] + [(r0 * math.cos(a), r0 * math.sin(a)) for a in np.linspace(a1, a0, 9)]
    ot += [{'p': B._lagodnie(sz(H - .42, H + .42, .66, .72), .02)}]
    c.dodaj('chrome', B.extr([(1.255 * math.cos(a), 1.255 * math.sin(a)) for a in np.arange(96) / 96 * PI2], .05, {'bevel': .008, 'holes': ot}))
    for r, w in ((1.2, .02), (.93, .028), (.885, .012)): c.dodaj('chrome', AZb(B.lathe([[r - w, .02], [r - w * .5, .036], [r, .04], [r + w * .5, .036], [r + w, .02]], 80, 0)))
    c.dodaj('black', AZ(B.lathe([[0, .03], [.85, .03], [.85, .034], [0, .034]], 48, 0)))
    c.dodaj('steel', B.box(.03, .16, .014, .004).przesun(.12, .69, -.03).obroc('z', -.02)); c.dodaj('brass', AZb(B.lathe([[0, .02], [.03, .02], [.03, .04], [0, .046]], 16, .003)).przesun(.12, .69, 0))
    for x, y, r in ((.36, .24, .115), (.36, -.24, .1)):
        c.dodaj('brass', AZb(B.lathe([[.03, .02], [r * .75, .02], [r * .75, .034], [.03, .038]], 28, .003)).przesun(x, y, 0)); c.dodaj('steel', AZb(B.cyl(.028, .14)).przesun(x, y, -.09))
        c.dodaj('brass', AZb(radelko(r, .06, 28, .01)).przesun(x, y, -.15)); c.dodaj('brass', AZb(B.lathe([[0, 0], [r * .62, 0], [r * .55, .01], [r * .2, .006], [0, .006]], 24, .003)).przesun(x, y, -.178))
        L = [[(r + .06) * math.cos(a), (r + .06) * math.sin(a), 0] for a in np.linspace(.5, 2.4, 8)]; c.dodaj('czern', drut(L, .008, krok=.05, n=6).skaluj(1, 1, .5).przesun(x, y, -.0255)); c.dodaj('czern', B.extr([(0, .035), (-.03, -.02), (.03, -.02)], .006, {'bevel': .001}).obroc('z', 2.4).przesun(x + L[-1][0], y + L[-1][1], -.0265))
    # --- kluczyk motylkowy z jednej blachy
    c = P['klucz']; c.b = []
    c.dodaj('brass', AZ(B.lathe([[0, -.15], [.046, -.15], [.05, -.142], [.05, -.02], [.066, -.01], [.066, .05], [.05, .06], [.05, .2], [0, .2]], 28, .004)))
    ob = gl([[.0, .06], [.05, .075], [.12, .135], [.2, .15], [.285, .11], [.32, .02], [.3, -.07], [.23, -.125], [.13, -.12], [.05, -.072], [0, -.06]], .035); ob = ob[:-1] + [[-x, y] for x, y in reversed(ob)][:-1]
    dz = [[.2, .085], [.255, .05], [.262, -.005], [.225, -.055], [.165, -.06], [.125, -.02], [.13, .045], [.2, .085]]
    c.dodaj('brass', B.extr(ob, .055, {'bevel': .016, 'holes': [{'p': gl([[s * x, y] for x, y in dz], .025)[:-1]} for s in (-1, 1)]}).przesun(0, 0, -.115))
