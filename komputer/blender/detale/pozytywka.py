"""Pozytywka: szkatułka z profilowanymi listwami, wieko z lustrem, baletnica o proporcjach figurki, stalowy grzebień."""
import math
import numpy as np
from mathutils import Matrix, Vector
import bryly as B
from detale.lampa import H, PI2, T, R, na, gl, falisty, drut, lekko

AZ = lambda g: g.obroc('x', H)
AX = lambda g: g.obroc('z', -H)


def listwa(w, d, prof):
    """Prostokątna ramka z listwy ściętej w narożach. prof: zamknięty obrys [wystawanie, wysokość]; leży w xz"""
    v, m = [], len(prof)
    for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1)): v += [(sx * (w / 2 + o), y, sz * (d / 2 + o)) for o, y in prof]
    return B.napraw(B.Siatka(v, [(i * m + j, ((i + 1) % 4) * m + j, ((i + 1) % 4) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(4) for j in range(m)]))


def czlon(pts, rr, n=14, krok=.022):
    """Kończyna figurki: łuk przez pts o promieniach rr [(t, r)]"""
    L = B.krzywa(pts, krok=krok); t, r = zip(*rr); f = lambda x: float(np.interp(x, t, r))
    return B.przeciagnij(L, B.kolo(1, n), skala=f)


def tiul(r1, y0, y1, n, faza, amp, na_=108, nr=5):
    """Warstwa spódniczki: krążek opadający ku brzegowi, z fałdami"""
    a = np.arange(na_) / na_ * PI2; v = []
    for s in (0, 1):
        for i in range(nr + 1):
            t = i / nr; r = .075 + (r1 - .075) * t; w = t ** 1.6 * amp; y = y0 + (y1 - y0) * t ** 1.4 + w * np.sin(n * a + faza) - s * .007; q = r * (1 + .025 * t * np.sin(n * a + faza + 1.2)); v.append(np.stack([q * np.sin(a), y, q * np.cos(a)], 1))
    N = na_; k = nr + 1; f = [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(nr) for j in range(N)]
    f += [tuple(x + k * N for x in q[::-1]) for q in f] + [(nr * N + (j + 1) % N, nr * N + j, (k + nr) * N + j, (k + nr) * N + (j + 1) % N) for j in range(N)]
    return B.napraw(B.Siatka(np.concatenate(v), f))


def esownica(s):
    """Złota wolutowa gałązka na froncie, s: strona"""
    g = []; sp = lambda cx, cy, r0, r1, a0, a1: [[cx + (r0 + (r1 - r0) * t) * math.cos(a0 + (a1 - a0) * t), cy + (r0 + (r1 - r0) * t) * math.sin(a0 + (a1 - a0) * t), 0] for t in np.linspace(0, 1, 18)]
    ks = [(sp(-.02, 0, .012, .15, 9.4, 0) + [[.2, .13, 0], [.33, .17, 0]] + sp(.43, .07, .1, .012, 1.9, -5.5), .02), (sp(.02, -.06, .008, .085, -5, 2.6)[4:] + [[-.16, .1, 0], [-.27, .13, 0]] + sp(-.33, .06, .07, .01, 1.2, 7), .016), ([[.16, .06, 0], [.27, -.02, 0], [.36, -.13, 0], [.47, -.17, 0]], .014), ([[-.12, .06, 0], [-.2, -.02, 0], [-.31, -.08, 0], [-.42, -.1, 0]], .012)]
    for L, r in ks: g.append(B.przeciagnij(B.krzywa(L, krok=.024), B.kolo(1, 6), skala=lambda t, r=r: r * (.35 + .65 * math.sin(math.pi * min(1, max(0, t))) ** .6)))
    for x, y, r in ((-.02, 0, .026), (.43, .07, .024), (-.33, .06, .02), (.47, -.17, .02), (-.42, -.1, .018)): g.append(AZ(B.dome(r, r * .8)))or None; g[-1] = g[-1].przesun(x, y, 0)
    m = B.polacz(g).skaluj(1.05, 1.15, .8); return m.skaluj(-1, 1, 1) if s < 0 else m


@lekko
def popraw(P):
    # --- szkatułka: korpus, cokół i gzyms z listew, intarsja, kolumienki, okucie zamka
    c = P['szkatulka']; c.b = []
    c.dodaj('paint', B.shell(2.9, 1.2, 2.2, .13, 't', .02).przesun(0, -1.15, 0))
    c.dodaj('paint', listwa(2.9, 2.2, [[-.12, -1.85], [.1, -1.85], [.1, -1.79], [.092, -1.78], [.08, -1.775], [.074, -1.755], [.055, -1.735], [.03, -1.722], [.022, -1.71], [.022, -1.695], [.012, -1.685], [-.02, -1.685], [-.12, -1.74]]))
    c.dodaj('paint', B.box(2.75, .06, 2.05, .01).przesun(0, -1.8, 0))
    c.dodaj('paint', listwa(2.9, 2.2, [[-.01, -.7], [.008, -.69], [.012, -.665], [.028, -.65], [.034, -.63], [.034, -.6], [.022, -.59], [.018, -.575], [-.01, -.57]]))
    for sx in (-1, 1):
        for sz in (-1, 1):
            c.dodaj('gold', B.lathe([[0, -1.955], [.08, -1.955], [.105, -1.94], [.128, -1.905], [.12, -1.875], [.085, -1.86], [.085, -1.848], [0, -1.848]], 28, .006).przesun(sx * 1.36, 0, sz * 1.01))
            c.dodaj('gold', B.lathe([[0, -1.7], [.062, -1.7], [.062, -1.665], [.045, -1.655], [.045, -1.64], [.056, -1.625], [.045, -1.61], [.038, -1.6]] + gl([[.036, -1.59], [.05, -1.35], [.044, -1.05], [.034, -.78]], .1) + [[.045, -.77], [.055, -.755], [.045, -.74], [.045, -.725], [.062, -.715], [.062, -.68], [0, -.68]], 20, .003).przesun(sx * 1.45, 0, sz * 1.1))
    ram = lambda w, h, t=.014: AZ(listwa(w, h, [[0, 0], [0, .008], [t, .008], [t, 0]]))
    c.dodaj('gold', ram(2.5, .78).przesun(0, -1.19, 1.096)); c.dodaj('gold', ram(2.5, .78).obroc('y', math.pi).przesun(0, -1.19, -1.096))
    for s in (-1, 1): c.dodaj('gold', ram(1.8, .78).obroc('y', s * H).przesun(s * 1.446, -1.19, 0)); c.dodaj('gold', esownica(s).przesun(s * .66, -1.15, 1.103))
    ob = gl([[0, .23], [.05, .2], [.11, .19], [.13, .13], [.12, .05], [.15, -.03], [.1, -.13], [.04, -.19], [0, -.24]], .03); ob += [[-x, y] for x, y in reversed(ob[1:-1])]
    kl = [(.024 * math.sin(a), .035 + .03 * math.cos(a)) for a in np.linspace(-2.5, 2.5, 13)] + [(.022, -.085), (-.022, -.085)]
    c.dodaj('gold', B.extr(ob, .022, {'bevel': .007, 'holes': [{'p': kl}]}).przesun(0, -1.13, 1.108)); c.dodaj('czern', B.box(.1, .2, .004, .001).przesun(0, -1.14, 1.1025))
    for y in (.155, -.165): c.dodaj('gold', AZ(B.dome(.016, .01)).przesun(0, -1.13 + y, 1.118))
    c.dodaj('gold', AX(B.lathe([[.05, 0], [.17, 0], [.175, .008], [.165, .018], [.14, .014], [.12, .024], [.09, .028], [.09, .05], [.05, .05]], 36, .004)).przesun(1.449, -1.15, 0))
    # --- wieko: płycina, pikowany aksamit, lustro w ramce, zawiasy
    c = P['wieko']; c.b = []; M = R(-.22, 4, 'X'); D = lambda m, g: c.dodaj(m, g, M)
    D('paint', B.box(2.9, 2.1, .13, .02).przesun(0, 1.05, -.005))
    D('paint', AZ(listwa(2.9, 2.1, [[-.02, -.085], [.012, -.08], [.022, -.06], [.022, .06], [.012, .078], [-.13, .085], [-.14, .078], [-.14, .05], [-.02, .05]])).przesun(0, 1.05, 0))
    D('paint', AZ(listwa(1.9, 1.1, [[0, -.066], [.03, -.085], [.07, -.092], [.1, -.082], [.11, -.066]])).przesun(0, 1.05, 0)); D('gold', AZ(listwa(1.72, .92, [[0, -.069], [0, -.076], [.014, -.076], [.014, -.069]])).przesun(0, 1.05, 0))
    nx, ny = 52, 36; X, Yy = np.meshgrid(np.linspace(-1, 1, nx + 1), np.linspace(-1, 1, ny + 1)); e = (1 - np.abs(X) ** 24) * (1 - np.abs(Yy) ** 20); u, w = X * 1.3 * 5.0, Yy * .9 * 5.0; z = .058 + .034 * e * (.35 + .65 * np.abs(np.cos((u + w) * .5) * np.cos((u - w) * .5)) ** .4); v = np.stack([X * 1.3, 1.05 + Yy * .9, z], 2).reshape(-1, 3)
    D('velvet', B.Siatka(v, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]))
    D('chrome', B.box(2.12, 1.42, .03, .003).przesun(0, 1.05, .092))
    D('gold', AZ(listwa(2.06, 1.36, [[0, .1], [0, .112], [.014, .12], [.03, .118], [.045, .13], [.065, .134], [.08, .124], [.09, .1], [.09, .07], [.02, .07]])).przesun(0, 1.05, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): D('gold', AZ(B.lathe([[0, 0], [.07, 0], [.075, .01], [.06, .02], [.045, .016], [.03, .03], [0, .034]], 24, .003)).przesun(sx * 1.075, 1.05 + sy * .725, .125))
        c.dodaj('brass', AX(B.lathe([[0, -.19], [.036, -.19], [.045, -.18], [.045, -.066], [.04, -.062], [.04, -.056], [.045, -.052], [.045, .052], [.04, .056], [.04, .062], [.045, .066], [.045, .18], [.036, .19], [0, .19]], 20, .002)).przesun(sx * .9, .0, .03))
        D('brass', B.box(.34, .16, .012, .003).przesun(sx * .9, .1, .088))
        for x in (-.11, 0, .11): D('steel', AZ(B.dome(.018, .008)).przesun(sx * .9 + x, .13, .094))
    # --- korbka: wygięte ramię, toczona gałka
    c = P['korbka']; c.b = []
    c.dodaj('gold', AX(B.lathe([[0, -.05], [.075, -.05], [.075, -.02], [.058, -.01], [.045, .02], [.045, .27], [.066, .28], [.072, .3], [.072, .36], [.066, .375], [.04, .38], [.034, .395], [0, .4]], 28, .004)))
    c.dodaj('gold', B.przeciagnij(B.krzywa([[.33, 0, 0], [.335, .1, .035], [.335, .24, .045], [.33, .36, .015], [.33, .42, 0]], krok=.04), [(.022 * math.cos(a), .04 * math.sin(a)) for a in np.arange(12) / 12 * PI2]))
    c.dodaj('gold', AX(B.lathe([[0, -.045], [.055, -.045], [.06, -.035], [.06, .03], [.052, .042], [.026, .046], [.026, .1], [0, .1]], 24, .004)).przesun(.33, .42, 0))
    c.dodaj('gold', AX(B.lathe([[0, .07], [.05, .07], [.052, .09], [.04, .1], [0, .1]], 24, .003)).przesun(.33, .42, 0)); c.dodaj('gold', AX(B.dome(.024, .016)).przesun(.695, .42, 0))
    c.dodaj('cream', AX(B.lathe([[.02, .098], [.045, .1], [.052, .108]] + gl([[.05, .115], [.055, .16], [.085, .24], [.092, .3], [.07, .35], [.03, .365]], .03) + [[0, .367]], 32, .003)).przesun(.33, .42, 0))
    # --- płyta z podestem: aksamit w ramce, perełkowy pierścień, lustro
    c = P['pokrywa']; c.b = []
    c.dodaj('velvet', B.box(2.58, .07, 1.88, .02).przesun(0, -.004, 0)); c.dodaj('gold', listwa(2.36, 1.66, [[0, .03], [0, .036], [.007, .042], [.014, .036], [.014, .03]]))
    c.dodaj('gold', B.lathe([[.485, .028], [.63, .028], [.632, .04], [.62, .052], [.6, .056], [.59, .05], [.585, .052], [.57, .074], [.55, .08], [.53, .074], [.515, .06], [.5, .064], [.485, .06], [.485, .028]], 88, .003).przesun(0, 0, .1))
    b = B.sph(.0165); k = 66; c.dodaj('gold', B.polacz([b.przesun(.6, .056, 0).obroc('y', i / k * PI2) for i in range(k)]).przesun(0, 0, .1))
    c.dodaj('chrome', B.lathe([[0, .03], [.5, .03], [.5, .058], [.47, .068], [0, .068]], 72, .002).przesun(0, 0, .1)); c.dodaj('gold', B.lathe([[0, .066], [.075, .066], [.08, .072], [.07, .08], [0, .08]], 28, .003).przesun(0, 0, .1))
    baletnica(P['baletnica'])
    # --- grzebień z jednej płyty: zwężane zęby, ciężarki ołowiane
    c = P['grzebien']; c.usun('nickel'); c.usun('steel', 'box'); c.usun('olow')
    c.dodaj('steel', B.box(1.25, .2, .05, .008).przesun(0, -.15, .002)); c.dodaj('steel', B.box(1.25, .075, .022, .003).przesun(0, -.03, .01))
    for i in range(35):
        x, h = -.578 + i * .034, .25 + i * .003; y1 = .1 + h / 2; y0 = -.02; L = [(x + sx * q, y, .012 + sz * t) for y, q, t in ((y0, .0135, .008), (y1 - .07, .0125, .0065), (y1 - .02, .007, .006), (y1, .005, .005)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        c.dodaj('steel', B.Siatka(L, [(k * 4 + j, k * 4 + (j + 1) % 4, k * 4 + 4 + (j + 1) % 4, k * 4 + 4 + j) for k in range(3) for j in range(4)] + [(3, 2, 1, 0), (12, 13, 14, 15)]).m(Matrix.Identity(4)))
        if i % 2 == 0 and i > 6: c.dodaj('olow', B.box(.024, .05 + i * .002, .03 + i * .0008, .003).przesun(x, .06 + i * .0012, -.012 - i * .0004))
        c.b = [q if q[1] is not None else q for q in c.b]
    for q in c.b: q[1] = B.napraw(q[1]) if q[0] == 'steel' and len(q[1].v) == 16 else q[1]
    # --- skrzydełka regulatora: zaokrąglone blaszki z nitem
    c = P['regul']; c.usun('stmos')
    for s in (-1, 1): c.dodaj('stmos', B.extr(B._lagodnie([(-.05, 0), (.05, 0), (.09, .07), (.075, .15), (-.075, .15), (-.09, .07)], .03), .008, {'bevel': .002}).przesun(0, .022, 0).m(R(0 if s > 0 else math.pi, 4, 'X')).obroc('x', s * .25).przesun(.33, 0, 0))
    c = P['walec']
    for x in (-.5975, .5975): c.dodaj('brass', AX(B.lathe([[.04, -.008], [.1, -.008], [.11, -.002], [.11, .002], [.1, .008], [.04, .008]], 32, .002)).przesun(x, 0, 0))


def baletnica(c):
    c.b = []
    c.dodaj('gold', B.lathe([[0, -.02], [.05, -.02], [.05, .02], [.034, .034], [.028, .05], [.03, .058], [0, .06]], 24, .003))
    # nogi: jedna na poincie, druga w retiré
    c.dodaj('skin', czlon([[0, .13, 0], [.004, .24, -.012], [.008, .38, 0], [.018, .52, .006], [.03, .68, 0]], [(0, .021), (.12, .023), (.36, .041), (.52, .034), (.6, .034), (.85, .05), (1, .055)]))
    c.dodaj('skin', czlon([[-.03, .67, 0], [-.12, .57, .04], [-.215, .455, .07]], [(0, .055), (.3, .052), (.8, .037), (1, .034)])); c.dodaj('skin', czlon([[-.212, .47, .068], [-.205, .437, .07], [-.14, .41, .062], [-.07, .39, .055]], [(0, .03), (.12, .035), (.45, .04), (.8, .026), (1, .021)]))
    c.dodaj('pink', czlon([[0, .052, .002], [0, .09, .004], [0, .15, 0]], [(0, .012), (.12, .0175), (.5, .023), (.8, .0245), (1, .0245)], krok=.012)); c.dodaj('pink', czlon([[-.085, .394, .057], [-.04, .383, .052], [.0, .37, .044]], [(0, .0245), (.3, .024), (.75, .018), (1, .011)], krok=.012))
    for y, a in ((.17, .35), (.195, -.35)): c.dodaj('pink', B.tor(.0245, .004).obroc('x', H + a).przesun(.001, y, -.004))
    # spódniczka: cztery warstwy
    c.dodaj('white', tiul(.6, .735, .605, 17, .4, .02)); c.dodaj('white', tiul(.585, .75, .645, 15, 2, .02)); c.dodaj('pink', tiul(.555, .765, .685, 16, 1, .017)); c.dodaj('pink', tiul(.42, .785, .735, 14, 3, .012))
    # gorset i tułów
    zg = lambda g: g.skaluj(1, 1, .74)
    c.dodaj('pink', zg(B.lathe([[0, .7], [.09, .7]] + gl([[.1, .73], [.088, .775], [.071, .835], [.076, .9], [.094, .96], [.099, 1.0], [.094, 1.025]], .022) + [[.09, 1.032], [0, 1.02]], 32, .003)))
    for s in (-1, 1): c.dodaj('pink', B.sph(.036).skaluj(1.05, .95, .8).przesun(s * .04, .985, .047))
    c.dodaj('skin', zg(B.lathe([[0, 1.0]] + gl([[.092, 1.015], [.096, 1.05], [.085, 1.085], [.05, 1.112], [.032, 1.135], [.03, 1.17], [.031, 1.22]], .02) + [[0, 1.23]], 32, .003).m(T((0, 0, 0)))))
    c.dodaj('gold', zg(B.lathe([[.07, .826], [.0745, .828], [.0755, .836], [.0745, .844], [.07, .846]], 32, .001)))
    for i in range(3): c.dodaj('gold', B.sph(.0055).przesun(0, .88 + i * .04, .061 + i * .008))
    # ręce w koronie nad głową
    for s in (-1, 1):
        c.dodaj('skin', B.sph(.031).przesun(s * .092, 1.068, 0))
        c.dodaj('skin', czlon([[s * .09, 1.07, 0], [s * .185, 1.15, .02], [s * .245, 1.27, .045], [s * .215, 1.4, .065], [s * .14, 1.51, .075]], [(0, .03), (.25, .026), (.48, .021), (.6, .0225), (.95, .0135), (1, .0135)]))
        c.dodaj('skin', B.przeciagnij(B.krzywa([[s * .145, 1.505, .075], [s * .1, 1.55, .078], [s * .055, 1.575, .078], [s * .018, 1.578, .074]], krok=.012), [(.7 * math.cos(a), 1.25 * math.sin(a)) for a in np.arange(10) / 10 * PI2], skala=lambda t: float(np.interp(t, [0, .35, .7, 1], [.0135, .0155, .011, .004]))))
        c.dodaj('skin', czlon([[s * .105, 1.545, .078], [s * .085, 1.545, .094], [s * .066, 1.553, .1]], [(0, .007), (1, .004)], 8, .01))
    # głowa: twarz zwężona ku brodzie, nos, oczy, usta, włosy w koku, diadem
    G = T((0, 1.292, .01)); g = B.sph(1.0); x, y, z = g.v.T.copy(); k = 1 - .27 * np.clip(-y, 0, 1) ** 1.5; g.v = np.stack([x * k * .07, y * .092, z * (1 - .12 * np.clip(-y, 0, 1)) * .08 + .004 * np.clip(-y, 0, 1)], 1); c.dodaj('skin', g, G)
    c.dodaj('skin', B.sph(.011).skaluj(.75, 1.25, 1).przesun(0, -.012, .079), G)
    for s in (-1, 1):
        c.dodaj('white', B.sph(.0125).skaluj(1.15, .62, .5).przesun(s * .026, .006, .0685), G); c.dodaj('hair', B.sph(.0066).skaluj(1, 1, .6).przesun(s * .0255, .0055, .0745), G)
        c.dodaj('hair', drut([[s * .013, .012, .0755], [s * .026, .0165, .0735], [s * .041, .009, .064]], .0018, krok=.01, n=5), G); c.dodaj('hair', drut([[s * .013, .028, .0765], [s * .027, .0335, .072], [s * .042, .027, .062]], .0018, krok=.01, n=5), G)
        c.dodaj('pink', B.sph(.014).skaluj(1, .7, .22).przesun(s * .037, -.022, .0605).m(Matrix.Identity(4)), G); c.dodaj('skin', B.sph(.014).skaluj(.45, 1, .7).przesun(s * .07, -.008, -.002), G)
    c.dodaj('red', B.sph(.0125).skaluj(1.1, .42, .5).przesun(0, -.041, .0705), G)
    h = B.sph(1.0); x, y, z = h.v.T; f = 1 + .012 * np.sin(np.arctan2(x, y) * 26); h.v = np.stack([x * .0765 * f, y * .097 * f, z * .083 * f], 1); c.dodaj('hair', h.przesun(0, .013, -.0165), G)
    c.dodaj('hair', falisty(gl([[.0, -.03], [.03, -.024], [.044, 0], [.034, .025], [0, .034]], .009), 48, lambda a, r, y: .0025 * np.sin(a * 9 + y * 90) if r > .01 else 0 * a), G @ T((0, .098, -.05)) @ R(-.6, 4, 'X')); c.dodaj('pink', B.tor(.035, .006).obroc('x', H), G @ T((0, .078, -.038)) @ R(-.6, 4, 'X'))
    for i in range(-3, 4): a = i * .27; c.dodaj('gold', B.lathe([[0, 0], [.0045, .002], [.0035, .012], [0, .024 - abs(i) * .004]], 8, 0).przesun(.071 * math.sin(a), .056 - .004 * abs(i), .062 * math.cos(a) - .003), G)
    c.dodaj('gold', drut([[.0745 * math.sin(a), .054 - .009 * abs(a), .066 * math.cos(a) - .006] for a in np.linspace(-1.1, 1.1, 9)], .0032, krok=.014, n=6), G)
