"""Waga kuchenna: tłoczona obudowa, zegar w chromowanym kołnierzu, mosiężna misa, mechanizm sprężynowy z zębatką"""
from detale.mlynek import *


def popraw(P):
    popraw_wkrety(P)
    # Obudowa: jeden garnek z tłoczonej blachy z zawiniętą krawędzią, profilowana podstawa, listwy w rowkach
    c = P['obudowa']; c.b = []
    g = rama(2.3, 2.1, [(-.12, .53), (-.12, -.575), (-.075, -.575), (-.07, -.56), (-.045, -.56), (-.04, -.575), (0, -.575), (0, .56), (-.012, .605), (-.04, .636), (-.085, .65), (-.12, .65)], .13, 6, .006).m(DO_Z).przesun(0, -.6, 0)
    ry = [(-1.18, 1.0), (-1.27, 1.0), (-1.36, 1.0)]; g = wytnij(g, *[box(.05, .056, 1.0, .0001).przesun(s * 1.15, y, .02) for s in (-1, 1) for y, _ in ry], cyl(.87, .3).m(DO_Z).przesun(0, -.6, .6), cyl(.4, .4).przesun(0, .4, 0)); c.dodaj('paint', g)
    for s in (-1, 1):
        for y, l in ry: c.dodaj('chrome', box(.044, .038, l - .03, .012), T(s * 1.147, y, .02))
        c.dodaj('paint', bruzda(ramka_pkt(.78, .98, .1), .013), R('y', PI / 2), T(s * 1.15, -.5, .02))
    c.dodaj('paint', rama(2.3, 1.3, [(.13, -1.78), (.18, -1.775), (.2, -1.755), (.2, -1.7), (.185, -1.685), (.165, -1.68), (.15, -1.665), (.07, -1.635), (.03, -1.6), (.005, -1.59), (-.2, -1.59)], .16, 5, .006))
    c.dodaj('chrome', rama(2.3, 1.3, [(.17, -1.795), (.19, -1.79), (.19, -1.775), (.1, -1.775), (.1, -1.795), (.17, -1.795)], .16, 5, 0))
    N = lathe([[0, -1.91], [.05, -1.91], [.055, -1.9], [.12, -1.905], [.15, -1.895], [.152, -1.86], [.165, -1.83], [.175, -1.79], [0, -1.79]], 28)
    for x in (-1.1, 1.1):
        for z in (-.6, .6): c.dodaj('rubber', N, T(x, 0, z)); c.dodaj('steel', nit(.04, .02), R('x', PI), T(x, -1.903, z))
    c.dodaj('chrome', lathe([[.13, .53], [.42, .43], [.5, .442], [.505, .455], [.49, .468], [.45, .475], [.4, .52], [.33, .59], [.26, .625], [.21, .632], [.2, .642], [.16, .642], [.15, .63], [.13, .53]]))
    for i in range(4): wkret(c, .465 * math.cos(i * PI / 2 + PI / 4), .452, .465 * math.sin(i * PI / 2 + PI / 4), .026, 'y', i, 'chrome', 'soczewka')
    c.dodaj('brass', tabliczka(.5, .11, .012, .025), T(0, -1.7, .85)); [c.dodaj('brass', box(l, .01, .008, .002), T(0, y, .862)) for l, y in ((.3, -1.688), (.2, -1.712))]

    # Tarcza: miska z podziałką w stopniowanym kołnierzu
    c = P['tarcza']; c.usun('chrome'); c.usun('cream')
    c.dodaj('cream', lathe([[0, -.04], [.86, -.04], [.875, -.03], [.875, .06], [.865, .06], [.855, .035], [.84, .025], [0, .025]]), DO_Z)
    c.dodaj('chrome', lathe([[.868, -.005], [1.0, -.012], [1.0, .012], [.985, .024], [.975, .026], [.97, .05], [.945, .085], [.915, .1], [.89, .098], [.876, .085], [.868, .06], [.868, -.005]]), DO_Z)
    c.dodaj('brass', lathe([[.03, .02], [.1, .02], [.1, .034], [.08, .04], [.03, .04], [.03, .02]]), DO_Z)
    # Wskazówka z przeciwwagą
    c = P['wskazowka']; c.b = []
    c.dodaj('red', extr([(-.02, -.12), (-.05, -.2), (-.052, -.25), (-.03, -.285), (.03, -.285), (.052, -.25), (.05, -.2), (.02, -.12), (.034, -.05), (.05, 0), (.034, .05), (.016, .3), (.03, .42), (.012, .53), (.0045, .7), (-.0045, .7), (-.012, .53), (-.03, .42), (-.016, .3), (-.034, .05), (-.05, 0), (-.034, -.05)], .014, {'bevel': .004, 'crease': .5}))
    c.dodaj('brass', lathe([[0, -.04], [.034, -.04], [.034, -.012], [.075, -.01], [.08, -.002], [.078, .012], [.06, .02], [.042, .028], [0, .03]]), DO_Z); wkret(c, 0, 0, .028, .026, 'z', .9, 'brass')
    c = P['szybka']; c.b = []
    c.dodaj('glass', powloka([[.862, 0], [.862, .012], [.83, .042], [.75, .066], [.6, .088], [.4, .106], [.2, .116], [0, .12]], .016), DO_Z, T(0, -.6, .74))
    # Misa: cienka toczona blacha z zawiniętym brzegiem na chromowanym talerzyku
    c = P['misa']; c.b = []
    pr = [[0, .24], [.2, .241], [.5, .248], [.62, .262], [.8, .315], [1.0, .41], [1.16, .515], [1.3, .66], [1.4, .8], [1.45, .862], [1.468, .88]]
    c.dodaj('brass', powloka(pr, .026)); c.dodaj('brass', tor(1.478, .026), R('x', PI / 2), T(0, .886, 0))
    for r, y in ((.5, .274), (.56, .28)): c.dodaj('brass', tor(r, .007), R('x', PI / 2), T(0, y, 0))
    c.dodaj('chrome', lathe([[0, -.1], [.085, -.1], [.1, -.085], [.1, .08], [.108, .1], [.13, .105], [.13, .135], [.11, .14], [.12, .16], [.2, .19], [.42, .215], [.46, .225], [.46, .243], [0, .243]]))
    for i in range(4): c.dodaj('brass', nit(.035, .014), T(.33, .266, 0), R('y', i * PI / 2 + .4))
    # Tylna klapa: tłoczona pokrywa z zawiniętym rantem, skrzela, ucho do wieszania i tabliczka
    c = P['tyl']; c.b = []; z = R('x', -PI / 2)
    c.dodaj('paint', rama(2.3, 2.1, [(-.13, .008), (-.115, 0), (-.115, -.042), (0, -.042), (0, .012), (-.01, .03), (-.03, .04), (-.34, .04), (-.355, .052), (-.385, .052), (-.4, .04), (-.6, .04)], .13, 6, .005), z)
    for i in range(6): zaluzja(c, 'paint', 0, -.44 + i * .13, -.04, 1.1, .075, .05, True)
    c.dodaj('chrome', lathe([[.075, .03], [.15, .03], [.15, .045], [.135, .06], [.1, .062], [.08, .05], [.075, .03]]), z, T(0, .66, 0)); c.dodaj('czern', cyl(.08, .006), z, T(0, .66, -.042))
    c.dodaj('brass', tabliczka(.52, .2, .012, .03), R('y', PI), T(0, -.72, -.04)); [c.dodaj('brass', box(l, .012, .008, .002), T(0, -.72 + y, -.053)) for l, y in ((.34, .045), (.4, .01), (.24, -.03))]
    for x in (-.215, .215): c.dodaj('steel', nit(.014, .01), z, T(x, -.72, -.05))

    # Mechanizm: belki z otworami, blachy z przetłoczeniami
    c = P['wysc']; c.b = []; c.dodaj('podklad', rama(2.05, 1.85, [(0, -.62), (0, .525), (-.016, .525), (-.016, -.62), (0, -.62)], .1, 4, 0), DO_Z)
    c = P['rama']; c.usun('podklad'); c.usun('blacha')
    c.dodaj('podklad', belka(1.96, 1.76, .05, [(x, y, .05) for x in (-.62, .62) for y in (-.52, .1)] + [(0, .02, .2), (.62, -.21, .035), (-.62, -.21, .035)], .012, .06), T(0, 0, -.08))
    for x in (-.9, .9): c.dodaj('podklad', box(.05, 1.6, .05, .015), T(x, 0, -.045))
    for y in (.6, -.66): c.dodaj('podklad', box(1.36, .05, .03, .012), T(0, y, -.05))
    c.dodaj('podklad', tor(.24, .015), T(0, .02, -.055))
    for y in (-.31, -.69):
        c.dodaj('blacha', belka(.17, .2, .03, (), .008, .03), T(-.86, y, -.03)); c.dodaj('blacha', lathe([[.036, -.02], [.075, -.02], [.07, .05], [.055, .1], [.055, .15], [.036, .15], [.036, -.02]]), DO_Z, T(-.86, y, 0))
        for d in (-.07, .07): wkret(c, -.86 + d * .6, y + d, -.015, .02, 'z', d * 9)
    for x in (-.6, .6): c.dodaj('blacha', box(.3, .035, .2, .008), T(x, .8, .04)); c.dodaj('blacha', belka(.3, .1, .03, (), .007, .02), T(x, .82, .135)); c.dodaj('blacha', belka(.3, .13, .025, (), .006, .02), T(x, .8, -.045)); c.dodaj('steel', cyl(.03, .05), T(x, .765, .06))
    c = P['slupek']; c.usun('blacha')
    c.dodaj('blacha', belka(1.46, .11, .05, [(x, 0, .026) for x in (-.4, -.13, .22, .35, .48)]), T(.05, 0, 0)); c.dodaj('blacha', box(1.4, .014, .085, .004), T(.05, .055, .004)); c.dodaj('blacha', box(1.4, .014, .085, .004), T(.05, -.055, .004))
    c.dodaj('blacha', belka(.11, .78, .05, [(0, y, .024) for y in (-.05, .08, .21)]), T(.05, .4, -.02)); c.dodaj('blacha', belka(.11, .84, .05, [(0, y, .024) for y in (.02, .15, -.12, -.25)]), T(-.25, -.42, -.02))
    for x in (-.55, .65): c.dodaj('steel', ring(.075, .03, .014).m(DO_Z), T(x, 0, .045))
    c = P['listwa']; c.dodaj('steel', belka(.1, .07, .04, (), .006, .015), T(.06, .3, 0)); wkret(c, .06, .3, .02, .022, 'z', .8)
    galka(P, 'zero', .15, 0)
    c = P['odboj']; c.usun('brass', 'cyl'); c.dodaj('brass', lathe([[.03, -.03], [.088, -.03], [.1, -.02], [.1, .02], [.088, .03], [.03, .03], [.03, -.03]], 6, faza=.004), DO_X, T(-.12, 0, 0)); c.dodaj('brass', tor(.0855, .006), R('y', PI / 2), T(.1, 0, 0)); c.dodaj('brass', tor(.0855, .006), R('y', PI / 2), T(.02, 0, 0))
