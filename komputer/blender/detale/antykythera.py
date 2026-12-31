"""Mechanizm z Antykithiry: dębowa skrzynka na palce, brązowa płyta z tarczami, spirala Saros, korba"""
from detale.mlynek import *


def popraw(P):
    popraw_wkrety(P)
    c = P['skrzynia']; c.b = []
    # Cztery deski na palce i dno, okucia z nitami
    c.dodaj('oak', skrzynka(2.62, .95, 3.22, .14, 5, faza=.007), DO_Z)
    for x in (-.79, 0, .79): c.dodaj('oak', box(.785, 2.96, .05, .008), T(x, 0, -.42))
    c.dodaj('oak', rama(2.62, .97, [(.11, -1.78), (.135, -1.77), (.14, -1.74), (.135, -1.7), (.11, -1.685), (.1, -1.67), (.06, -1.655), (.04, -1.63), (0, -1.62), (-.2, -1.62)], .02, 3, .007))
    for s in (-1, 1):
        for y in (-1.2, 1.2):
            c.dodaj('patina', box(.022, .13, .955, .006), T(s * 1.319, y, 0)); c.dodaj('patina', box(.24, .13, .02, .006), T(s * 1.2, y, -.483))
            for z in (-.38, -.13, .13, .38): c.dodaj('bronze', nit(.03, .018), KIER['x' if s > 0 else '-x'], T(s * 1.329, y, z))
            c.dodaj('bronze', nit(.028, .016), KIER['-z'], T(s * 1.14, y, -.492))
        for z in (-.2, .2): c.dodaj('bronze', nit(.026, .014), KIER['x' if s > 0 else '-x'], T(s * 1.31, 0, z))
    c.dodaj('bronze', lathe([[.07, 0], [.2, 0], [.2, .012], [.185, .02], [.13, .024], [.12, .035], [.07, .035], [.07, 0]]), KIER['-x'], T(-1.31, .94, 0))

    # Korba na czworokącie z toczonym uchwytem
    c = P['korba']; c.b = []; X = R('z', PI / 2)  # y -> -x
    c.dodaj('patina', lathe([[0, -.04], [.15, -.04], [.16, -.03], [.16, .02], [.145, .035], [.11, .05], [.09, .06], [0, .06]]), X); c.dodaj('bronze', cyl(.05, .24), X, T(-.12, 0, 0))
    c.dodaj('bronze', extr([(-.05, -.09), (.05, -.09), (.066, -.05), (.066, .05), (.045, .12), (.038, .34), (.055, .39), (.055, .45), (.03, .49), (-.03, .49), (-.055, .45), (-.055, .39), (-.038, .34), (-.045, .12), (-.066, .05), (-.066, -.05)], .055, {'bevel': .01, 'crease': .6}), R('y', PI / 2), T(-.235, 0, 0))
    c.dodaj('bronze', lathe([[0, 0], [.045, 0], [.045, .02], [.03, .035], [0, .036]], 4, faza=0), X, T(-.262, 0, 0)); c.dodaj('bronze', cyl(.022, .36), X, T(-.4, .42, 0))
    c.dodaj('oak', lathe([[.022, .275], [.062, .275], [.068, .29], [.055, .315], [.058, .36], [.074, .43], [.072, .5], [.055, .535], [.022, .54], [.022, .275]]), X, T(0, .42, 0)); c.dodaj('bronze', nit(.034, .02), X, T(-.56, .42, 0))

    # Płyta: grawerowana ramka, pierścienie zodiaku i kalendarza, dwie dolne tarcze
    c = P['plyta']; dec = [b for b in c.b if b[0].startswith('decal')]; c.b = dec; z = .04
    r1 = [bruzda(ramka_pkt(w, h, 0, z=z), .007) for w, h in ((2.38, 2.98), (2.33, 2.93))] 
    c.dodaj('bronze', wytnij(rama(2.5, 3.1, [(-.01, -.04), (0, -.03), (0, .03), (-.01, .04), (-.3, .04)], .015, 2, 0).m(DO_Z), *r1))
    c.dodaj('stone', lathe([[.3, .036], [1.0, .036], [1.0, .068], [.985, .07], [.3, .07], [.3, .036]], 90), DO_Z, T(0, .42, 0))
    c.dodaj('gold', lathe([[.985, .036], [1.07, .036], [1.07, .05], [1.055, .062], [1.045, .066], [1.04, .092], [1.025, .102], [1.005, .1], [.992, .086], [.985, .07], [.985, .036]], 96), DO_Z, T(0, .42, 0))
    n = 60; k = cyl(.006, .004, seg=8)
    for i in range(n): a = i / n * PI2; c.dodaj('czern', k, DO_Z, T(1.056 * math.cos(a), .42 + 1.056 * math.sin(a), .061))
    for i in range(12): a = (i + .5) / 12 * PI2; abs(math.cos(a)) < .9 and c.dodaj('bronze', nit(.018, .012), DO_Z, T(1.1 * math.cos(a), .42 + 1.1 * math.sin(a), .04))
    for x, R_, k2 in ((-.55, .52, 0), (.68, .4, 1)):
        c.dodaj('brass', lathe([[0, .03], [R_ - .01, .03], [R_ - .01, .047], [0, .047]], 64), DO_Z, T(x, -.98, 0))
        c.dodaj('patina', lathe([[R_ - .03, .036], [R_ + .035, .036], [R_ + .035, .052], [R_ + .02, .066], [R_, .072], [R_ - .015, .066], [R_ - .03, .05], [R_ - .03, .036]], 72), DO_Z, T(x, -.98, 0))
        if k2:
            c.dodaj('patina', lathe([[.235, .044], [.255, .044], [.255, .056], [.235, .056], [.235, .044]], 48), DO_Z, T(x, -.98, 0))
            for i in range(4): a = i * PI / 2 + PI / 4; c.dodaj('patina', box(.13, .01, .012, .003), T(.31, 0, .05), R('z', a), T(x, -.98, 0))
            for i in range(24): a = i / 24 * PI2; c.dodaj('czern', box(.028 if i % 6 else .05, .006, .004, .0001), T(.35, 0, .048), R('z', a), T(x, -.98, 0))
            for i in range(16): a = i / 16 * PI2; c.dodaj('czern', box(.03, .006, .004, .0001), T(.2, 0, .048), R('z', a), T(x, -.98, 0))
        c.dodaj('gold', extr([(-.014, -.08), (.014, -.08), (.01, R_ * .55), (.026, R_ * .6), (0, R_ * .82), (-.026, R_ * .6), (-.01, R_ * .55)], .01, {'bevel': .003, 'crease': .6}), R('z', 2.3 if k2 else -.9), T(x, -.98, .068)); c.dodaj('bronze', lathe([[0, .045], [.045, .045], [.045, .062], [.035, .08], [.018, .088], [0, .09]]), DO_Z, T(x, -.98, 0))
    # Wskazówki: Słońce z tarczką, Księżyc z półkulą
    c = P['reka1']; c.b = []; a, b = math.atan2(.48, .88), math.atan2(-.93, .36)
    w = lambda L, s: extr([(-.012 * s, -.05), (-.03 * s, -.14), (-.016 * s, -.2), (.016 * s, -.2), (.03 * s, -.14), (.012 * s, -.05), (.013 * s, L - .3), (.045 * s, L - .25), (.02 * s, L - .18), (.004, L), (-.004, L), (-.02 * s, L - .18), (-.045 * s, L - .25), (-.013 * s, L - .3)], .016, {'bevel': .005, 'crease': .6})
    c.dodaj('gold', w(.84, 1.3), R('z', a)); c.dodaj('chrome', w(.62, 1.3), R('z', b), T(0, 0, .04))
    S = [(r * math.sin(i / 24 * PI2), r * math.cos(i / 24 * PI2)) for i in range(24) for r in [.095 if i % 2 == 0 else .06]]
    c.dodaj('gold', extr(S, .014, {'bevel': .004}), T(-.29, .53, .012)); c.dodaj('gold', nit(.05, .035), DO_Z, T(-.29, .53, .018))
    ks = sph(.062); c.dodaj('chrome', lathe([[.052, -.012], [.078, -.012], [.082, 0], [.078, .012], [.052, .012], [.052, -.012]]), DO_Z, T(.34, .13, .055)); c.dodaj('black', dolna(ks, 1), T(.34, .13, .06)); c.dodaj('nickel', dolna(ks, -1), T(.34, .13, .06))
    c.dodaj('bronze', lathe([[0, -.03], [.09, -.03], [.1, -.02], [.1, .055], [.085, .068], [.06, .072], [0, .072]]), DO_Z)

    # Wnętrze
    c = P['rama']; c.usun('stbraz')
    c.dodaj('stbraz', belka(2.3, 2.9, .05, [(x, y, .05) for x, y in ((-.92, .5), (.9, -.95), (.98, .1), (-.95, -.6), (.75, 1.25), (-.45, .95))] + [(-.292, .148, .12), (.4, -.44, .07), (.615, .44, .07)], .01, .06), T(0, 0, -.08))
    for y in (-1.39, 1.39): c.dodaj('stbraz', box(1.9, .03, .03, .01), T(0, y, -.045))
    for x in (-1.1, 1.1): c.dodaj('stbraz', box(.03, 2.5, .03, .01), T(x, 0, -.045))
    galka(P, 'igrzyska', .22, 0, n=60); galka(P, 'kalend', .24, 0, n=64)


def dolna(s, z):
    """Połowa kuli (z=1: x>0, z=-1: x<0) jako osobna bryła"""
    return wytnij(s, box(.2, .2, .2, .0001).przesun(-z * .1, 0, 0))
