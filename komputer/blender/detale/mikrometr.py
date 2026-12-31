"""Mikrometr: kuty kabłąk o przekroju dwuteowym, tuleja i bęben z prawdziwą podziałką, radełkowanie krzyżowe"""
from detale._d5 import *

SR = (-.95, .25)


def wycinek(R, r, a, b, n=48): return luk(*SR, R, a, b, n) + luk(*SR, r, b, a, n)


def popraw(P):
    # Kabłąk
    c = P['kablak']; c.usun(); A, E = math.pi * .985, math.pi * 2.015; w = lambda x0, x1, r, f=.03: lathe([[0, x0], [r - f, x0], [r, x0 + f], [r, x1 - f], [r - f, x1], [0, x1]]).m(OX).przesun(0, .4, 0)
    c.dodaj('iron', odlew([plyta(wycinek(1.30, 1.02, A, E), .15, .01), plyta(wycinek(1.35, 1.225, A, E), .29, .03), plyta(wycinek(1.065, .98, A, E), .25, .02), w(-2.32, -1.93, .215), w(-2.0, -1.90, .165, .01), w(-.01, .42, .25), plyta(zaokr([(-2.31, .18), (-1.93, .18), (-1.93, .55), (-2.31, .55)], .05), .26, .03), plyta(zaokr([(.02, .12), (.40, .12), (.40, .55), (.02, .55)], .05), .30, .03), cyl(.125, .10).m(OZ).przesun(.24, .4, .20)], .021, 5, 15000))
    c.dodaj('chrome', lathe([[0, -2.0], [.125, -2.0], [.13, -1.99], [.13, -1.735], [.122, -1.728], [0, -1.728]]), OX, T(0, .4, 0)); c.dodaj('steel', lathe([[0, -1.73], [.128, -1.73], [.13, -1.722], [.13, -1.645], [.115, -1.63], [0, -1.63]]), OX, T(0, .4, 0)); c.dodaj('steel', wkret(.10, .02), OXL, T(-2.312, .4, 0))
    c.dodaj('chrome', lathe([[.13, -.03], [.20, -.03], [.20, .0], [.17, .015], [.13, .015], [.13, -.03]]), OXL, T(-.01, .4, 0)); ob = [(x - .95, y - .92) for x, y in P['plytka'].d['bryly'][0]['a'][0]]
    c.dodaj('black', plyta(ob, .05, .018), T(0, 0, -.158)); c.dodaj('black', ramka(odsun(ob, -.012), .018, .02, .006), T(0, 0, -.182))
    for s in (-1, 1): c.dodaj('steel', wkret(.055, .025), OZT, T(-.95 + s * .66, -.72, -.182))
    c.dodaj('iron', tekst('KL. 1', .085, .014), RZ(-.62), T(-1.86, -.46, .074)); c.dodaj('iron', tekst('INOX', .075, .014), RZ(.62), T(-.035, -.46, .074))

    c = P['wrzeciono']; c.usun(); c.dodaj('chrome', lathe([[0, -.905], [.122, -.905], [.13, -.895], [.13, .10], [.122, .11], [.122, .125], [.13, .135], [.13, .17], [0, .17]]), OX, T(0, .4, 0)); c.dodaj('steel', lathe([[0, -.99], [.115, -.99], [.13, -.975], [.13, -.91], [.126, -.903], [0, -.903]]), OX, T(0, .4, 0))

    c = P['zacisk']; c.usun(); c.dodaj('brass', lathe([[0, -.07], [.085, -.07], [.085, .0], [.10, .012], [.10, .07], [.09, .08], [0, .08]]), OZ); c.dodaj('brass', radelko(.102, .045, 30, gl=.007), OZ, T(0, 0, .041))
    c.dodaj('brass', ramie_korby([(0, 0), (.005, .10), (.03, .22), (.08, .335)], .078, .056, .05, .075, .058, .034), T(0, 0, .098)); c.dodaj('brass', radelko(.058, .044, 22, gl=.006), OZ, T(.08, .335, .098)); c.dodaj('steel', wkret(.05, .022), OZ, T(0, 0, .122))

    # Okładzina
    c = P['plytka']; ob = c.d['bryly'][0]['a'][0]; c.usun('black'); c.dodaj('black', plyta(ob, .075, .022)); c.dodaj('black', ramka(odsun(ob, -.012), .018, .024, .008), T(0, 0, .034))
    for s in (-1, 1): c.dodaj('black', polacz([box(.012, .17, .016, .004).m(T(0, -1.165, 0)).m(RZ(s * (.655 + i * .035))).przesun(0, 1.17, .040) for i in range(4)]))

    # Bęben: stożek z podziałką co 0,01, radełko, sprzęgiełko
    c = P['beben']; c.usun(); c.dodaj('chrome', lathe([[.335, -.93], [.342, -.948], [.352, -.95], [.430, -.70], [.44, -.68], [.44, -.13], [.428, -.12], [.428, .32], [.44, .33], [.44, .48], [.42, .53], [.36, .545], [.355, .60], [.385, .615], [.385, .87], [.36, .92], [.30, .945], [0, .95], [0, .50], [.36, .50], [.39, -.62], [.335, -.93]], 96, .008), OX)
    c.dodaj('steel', radelko(.455, .43, 74, romb=True, gl=.017), OX, T(.10, 0, 0)); c.dodaj('steel', radelko(.403, .235, 48, gl=.016), OX, T(.742, 0, 0)); al = math.atan2(.078, .25); L = []
    for i in range(50):
        a = i / 50 * PI2; d = .165 if i % 10 == 0 else .135 if i % 5 == 0 else .09; n = np.array([-math.sin(al), math.cos(al) * math.cos(a), math.cos(al) * math.sin(a)]); t = np.array([math.cos(al), math.sin(al) * math.cos(a), math.sin(al) * math.sin(a)]); p0 = np.array([-.95, .352 * math.cos(a), .352 * math.sin(a)]); u = np.cross(t, n); u = np.cross(n, t); L.append(box(.0085, d, .005, .001).m(baza(p0 + t * (.012 + d / 2) + n * .0008, np.cross(t, n), t, n)))
        if i % 5 == 0: X = np.cross(t, n); c.dodaj('black', tekst(str(i), .055, .0035, res=1), baza(p0 + t * .208 + n * -.001, X, t, n))
    c.dodaj('black', polacz(L)); c.dodaj('chrome', polacz([tor(.4405, .007).m(RX(H)).przesun(0, y, 0) for y in (-.60, -.17, .40)]), OX)

    # Tuleja z podziałką
    c = P['skala']; c.usun(); c.dodaj('chrome', lathe([[0, -.25], [.25, -.25], [.26, -.24], [.26, .24], [.25, .25], [0, .25]], 64), OX); kr = [box(.007, .46, .005, .001)]
    for i in range(11): kr.append(box(.105 if i % 5 == 0 else .065, .0065, .005, .001).przesun(-(.105 if i % 5 == 0 else .065) / 2, -.215 + i * .043, 0))
    for i in range(10): kr.append(box(.05, .0065, .005, .001).przesun(.025, -.1935 + i * .043, 0))
    c.dodaj('black', polacz([zawin(g, .2605) for g in kr]), OX)
    for i, t in ((0, '0'), (5, '5'), (10, '10')): c.dodaj('black', zawin(tekst(t, .055, .0035, res=1).m(RZ(H)).przesun(-.143, -.215 + i * .043 - (.02 if i == 10 else 0), 0), .2595), OX)
    c.dodaj('czern', cyl(.022, .004), OZT, T(.15, 0, -.2595)); c.dodaj('black', zawin(tekst('0,01 mm', .04, .0035, res=1).m(RZ(H)).przesun(.13, .06, 0), .2595), OX)

    # Mechanizm
    c = P['nakr']; c.usun('black'); c.usun('brass', 'cyl'); st = lathe([[.13, -.12], [.185, -.12], [.19, -.115], [.235, .10], [.235, .12], [.13, .12], [.13, -.12]], 48, .004); c.dodaj('brass', tnij(st, *[box(.018, .20, .16, .001).przesun(0, -.045, .20).obroc('y', i * 2.094 + .6) for i in range(3)]), OX)
    c = P['pier']; c.usun(); c.dodaj('steel', plyta([(.27 * math.cos(a), .27 * math.sin(a)) for a in np.linspace(0, PI2, 64, endpoint=False)], .1, .012, [(0, 0, .14)] + [(.21 * math.cos(i * PI2 / 6), .21 * math.sin(i * PI2 / 6), .022) for i in range(6)]), RY(H)); c.dodaj('steel', tor(.2705, .006), RY(H))
    c = P['blok']; c.usun(); c.dodaj('brass', lathe([[.15, -.05], [.262, -.05], [.27, -.043], [.27, .043], [.262, .05], [.15, .05], [.15, -.05]], 48, .005), OX); c.dodaj('brass', radelko(.284, .082, 40, gl=.015), OX)
    P['sruba'].dodaj('steel', polacz([lathe([[0, y - .012], [.150, y - .012], [.16, y - .004], [.16, y + .004], [.150, y + .012], [0, y + .012]]) for y in (-.216, .216)]), OX)
