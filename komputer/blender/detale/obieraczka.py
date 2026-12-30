"""Obieraczka do jabłek: żeliwny uchwyt stołowy, bęben przekładni, kuta korba, jabłko w połowie obrane"""
from detale._d5 import *


def jablko():
    """Oś wzdłuż y, szypułka na dole. Zwraca skórkę z brzegiem po nożu i miąższ"""
    K = krzywa([(0, -.40, 0), (.05, -.42, 0), (.14, -.50, 0), (.27, -.555, 0), (.42, -.50, 0), (.555, -.35, 0), (.628, -.12, 0), (.632, .08, 0), (.575, .27, 0), (.45, .41, 0), (.30, .49, 0), (.16, .485, 0), (.06, .44, 0), (0, .425, 0)], krok=.004)[:, :2]
    K[:, 0] = np.maximum(K[:, 0], 0); m = len(K) - 1; n = 96

    def punkt(u, a, zm=0.0):
        r, y = (np.interp(u, np.arange(m + 1), K[:, i]) for i in (0, 1)); d = 1 + .016 * math.cos(5 * a) * min(1, abs(y) * 1.6) + .010 * math.sin(2 * a + 1); r = max(0, r - zm) * d; return (r * math.sin(a), y * (1 - zm * .4) + .02 * r * math.cos(a), r * math.cos(a))
    s = int(np.argmax(K[:, 1] > .02)); skok = 32; w = 30; v = []; f = []  # brzeg skórki wspina się o jeden skok na obrót
    for i in range(n + 1):
        a = i / n * PI2; kon = s + skok * i / n
        for j in range(w): u = kon * (j / (w - 1)) ** .8; v.append(punkt(u, a))
        v += [punkt(kon + 1.5, a, .006), punkt(kon + 1, a, .026)]
    k = w + 2; f = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)]
    x = len(v); v += [punkt(s + skok * j / 4, 0, .024) for j in range(5)] + [punkt(s + skok * j / 4, 0) for j in range(5)]; f += [(x + j, x + j + 1, x + 6 + j, x + 5 + j) for j in range(4)]
    skora = Siatka(v, f); v = []; W = 26
    for j in range(W):
        for i in range(n): v.append(punkt((s - 8) + (m - s + 8) * j / (W - 1), i / n * PI2, .02 + .003 * math.sin(j * 1.9)))
    return skora, Siatka(v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(W - 1) for i in range(n)])


def popraw(P):
    # Stojak: jeden odlew – uchwyt C o przekroju dwuteowym, stopa i kolumna za bębnem
    c = P['stojak']; c.usun()
    C = zaokr([(-.33, -2.03), (.55, -2.01), (.55, -1.86), (-.06, -1.80), (-.06, -1.07), (1.2, -1.0), (1.2, -.85), (-.33, -.85)], [.2, .07, .07, .1, .1, .06, .05, .08])
    el = lambda y, z, rx, rz, x: [(x + rx * math.cos(a), y, z + rz * math.sin(a)) for a in np.linspace(0, PI2, 24, endpoint=False)]
    kol = przekroje([el(-.96, -.10, .46, .24, .55), el(-.88, -.12, .40, .22, .57), el(-.82, -.20, .30, .17, .60), el(-.76, -.335, .24, .095, .62), el(-.6, -.36, .20, .115, .65), el(-.3, -.37, .17, .125, .70), el(.05, -.37, .16, .13, .74), el(.35, -.36, .16, .12, .75)])
    zeb = plyta([(.57, -.9), (.67, -.9), (.78, .3), (.72, .3)], .24, .02).przesun(0, 0, -.44)
    c.dodaj('paint', odlew([plyta(C, .16, .02), ramka(C, .06, .54, .02), box(1.5, .075, .8, .03).przesun(.45, -.887, 0), box(.95, .05, .56, .02).przesun(.5, -1.065, 0), cyl(.15, .27).przesun(.35, -1.935, 0), cyl(.2, .05).przesun(.35, -1.83, 0), kol, zeb, cyl(.33, .13).m(OZ).przesun(.75, .35, -.30), box(.2, .34, .13, .04).przesun(-.27, -.74, .07), cyl(.135, .14).m(OZ).przesun(-.33, -.56, .075)], .026, 5, 15000, .004))
    c.dodaj('paint', tekst('PATENT 1874', .085, .02).m(RZ(H)).przesun(-.195, -1.42, .076)); c.dodaj('paint', tekst('No 78', .06, .02).przesun(.1, -1.93, .076))
    for x in (.1, .85): c.dodaj('steel', wkret(.055, .03), T(x, -.849, .26))
    c.dodaj('brass', lathe([[0, 0], [.09, 0], [.09, .03], [.05, .04], [.05, .10], [.06, .11], [.06, .13], [0, .15]]), OZT, T(.75, .35, -.36))
    # śruba z motylkiem i wahliwą stopką
    c.dodaj('steel', cyl(.056, .86), T(.35, -1.72, 0)); c.dodaj('steel', thread(.055, .078, .058, .70), RZ(H), T(.35, -1.72, 0))
    c.dodaj('steel', lathe([[0, -1.345], [.09, -1.345], [.115, -1.33], [.115, -1.31], [.19, -1.285], [.2, -1.27], [.2, -1.252], [.185, -1.244], [.15, -1.25], [0, -1.25]]), T(.35, 0, 0))
    ucho = zaokr([(.05, -2.24), (.15, -2.28), (.30, -2.25), (.315, -2.12), (.24, -2.07), (.12, -2.13), (.05, -2.11)], [0, .06, .07, .07, .05, .04, 0]); M = np.diag([-1, 1, 1, 1.])
    c.dodaj('steel', polacz([lathe([[0, -2.27], [.05, -2.27], [.085, -2.24], [.09, -2.12], [.075, -2.075], [0, -2.075]]), plyta(ucho, .055, .018), plyta(ucho, .055, .018).m(M)]), RY(.5), T(.35, 0, 0))

    # Widelec i jabłko
    c = P['widelec']; c.usun(); c.dodaj('steel', lathe([[0, -.68], [.055, -.68], [.07, -.66], [.07, -.19], [.055, -.17], [0, -.17]]), OX); c.dodaj('steel', lathe([[.06, -.50], [.105, -.50], [.105, -.45], [.085, -.44], [.06, -.44]]), OX)
    c.dodaj('iron', lathe([[0, -.655], [.13, -.655], [.16, -.64], [.16, -.61], [.145, -.595], [.11, -.57], [.09, -.53], [.05, -.52], [0, -.52]]), OX)
    grot = przekroje([[(x, w * math.cos(a), .4 * w * math.sin(a)) for a in np.linspace(0, PI2, 12, endpoint=False)] for x, w in ((-.62, .034), (-.80, .032), (-.92, .026), (-1.0, .012), (-1.03, .002))])
    c.dodaj('chrome', wokol(grot.przesun(0, 0, .09).m(T()), 3, 0, os='X')); c.dodaj('steel', wokol(nit(.02, .012).m(OXL).przesun(-.654, 0, .125), 3, 0, .5, 'X'))
    sk, mi = jablko(); c.dodaj('red', sk, OX, T(-1.42, 0, 0)); c.dodaj('cream', mi, OX, T(-1.42, 0, 0)); c.dodaj('wood', rura([(-1.80, 0, 0), (-1.93, .035, .01), (-2.03, .11, .025), (-2.08, .16, .03)], .02, skala=lambda t: .75 + .55 * t ** 3 + .3 * (1 - t) ** 4))

    # Nóż: kute ramię na czopie ze sprężyną, ostrze ze szczeliną po łuku jabłka
    c = P['noz']; c.usun(); L = [(0, 0, 0), (-.22, .10, .10), (-.45, .28, .26), (-.68, .54, .37), (-.86, .80, .415)]
    c.dodaj('iron', przeciagnij(krzywa(L, krok=.04), [(.062 * math.copysign(abs(math.cos(a)) ** .6, math.cos(a)), .030 * math.copysign(abs(math.sin(a)) ** .6, math.sin(a))) for a in np.linspace(0, PI2, 16, endpoint=False)], skala=lambda t: 1.15 - .3 * t))
    c.dodaj('iron', lathe([[.03, -.07], [.115, -.07], [.13, -.055], [.13, .03], [.115, .045], [.03, .045]]), OZ); c.dodaj('brass', cyl(.066, .2), OZ, T(0, 0, .015)); c.dodaj('steel', wkret(.108, .035), OZ, T(0, 0, .11))
    c.dodaj('steel', B.coil(.088, .0125, .055, 3), OZ, T(0, 0, .077)); c.dodaj('steel', rura([(.088, 0, .05), (.10, .08, .05), (-.02, .13, .06), (-.13, .115, .075)], .0125, n=8))
    c.dodaj('iron', box(.075, .27, .055, .015), RX(.06), T(-.875, .885, .425))
    ost = zawin(plyta(prost(.24, .33, .03), .014, .004, [prost(.05, .25, .02, .02)]), .64); c.dodaj('chrome', ost, OX, T(-1.03, .90, -.24)); c.dodaj('chrome', zawin(plyta(prost(.03, .24, .008), .008, .002), .625), OX, RX(.055), T(-1.03, .90, -.24))
    for y in (.80, .965): c.dodaj('brass', wkret(.032, .02), OZ, T(-.875, y, .449))

    # Bęben przekładni: toczony odlew z kołnierzem, żebrami z tyłu i panewką osi widelca
    c = P['puszka']; c.usun(); M = (OZ, T(.75, .35, 0))
    c.dodaj('paint', lathe([[0, -.23], [.96, -.23], [1.05, -.205], [1.085, -.14], [1.085, .05], [1.10, .075], [1.12, .09], [1.12, .215], [1.105, .245], [1.08, .255], [1.045, .255], [1.02, .24], [1.02, -.131], [0, -.131]], faza=.02), *M)
    c.dodaj('paint', tor(1.087, .014), T(.75, .35, -.09)); c.dodaj('steel', wokol(nit(.026, .018).m(OZ), 16, 1.077, .196, 'Z'), T(.75, .35, .253))
    c.dodaj('paint', wokol(plyta(zaokr([(.30, -.035), (.93, -.02), (.93, .02), (.30, .035)], .01, 2), .07, .015).przesun(0, 0, -.25), 7, 0, .35, 'Z'), T(.75, .35, 0))
    c.dodaj('paint', lathe([[.075, -.12], [.13, -.12], [.145, -.10], [.145, -.02], [.19, .03], [.19, .10], [.075, .10], [.075, -.12]]), OX, T(-.36, .35, 0)); c.dodaj('brass', lathe([[0, 0], [.028, 0], [.028, .03], [.045, .035], [.045, .07], [.03, .085], [0, .085]]), T(-.42, .485, 0))

    # Pokrywa: profil z rowkami, podkładki pod wkręty, złocone obwódki
    c = P['dekiel']; c.usun('paint'); c.usun('gold'); c.dodaj('paint', lathe([[0, -.05], [.975, -.05], [1.0, -.035], [1.0, .03], [.985, .046], [.955, .046], [.94, .018], [.805, .018], [.79, .05], [0, .05]], faza=.012), OZ); katy = [H + i * 2.094 for i in range(3)]
    c.dodaj('paint', polacz([cyl(.092, .07).m(OZ).przesun(.87 * math.cos(a), .87 * math.sin(a), .013) for a in katy])); z = plyta(prost(.09, .034, .016, n=4), .036, .012)
    c.dodaj('paint', polacz([z.przesun(.872, 0, .022).obroc('z', a) for a in np.linspace(0, PI2, 60, endpoint=False) if min(abs((a - k + math.pi) % PI2 - math.pi) for k in katy) > .13]))
    c.dodaj('gold', polacz([tor(.72, .02).przesun(0, 0, .05), tor(.765, .009).przesun(0, 0, .05)])); c.dodaj('gold', lathe([[.24, .045], [.345, .045], [.345, .058], [.325, .076], [.29, .068], [.265, .078], [.24, .066], [.24, .045]]), OZ); c.dodaj('gold', wokol(nit(.012, .01, 10).m(OZ), 40, .372, 0, 'Z'), T(0, 0, .05))
    c.dodaj('paint', lathe([[.066, .04], [.235, .04], [.235, .055], [.17, .075], [.14, .105], [.066, .105], [.066, .04]]), OZ)

    # Korba
    c = P['korba']; c.usun(); c.dodaj('steel', ramie_korby([(0, 0), (.16, -.20), (.33, -.55), (.42, -.95)], .15, .10, .15, .17, .11, .075), T(0, 0, .035)); c.dodaj('steel', lathe([[0, -.22], [.05, -.22], [.06, -.21], [.06, -.03], [0, -.03]]), OZ)
    c.dodaj('steel', lathe([[0, .1], [.07, .1], [.07, .125], [.045, .135], [.045, .20], [.062, .205], [.062, .23], [0, .23]]), OZ, T(.42, -.95, 0)); dodaj(c, raczka(.45, .13), OZ, T(.42, -.95, .235)); c.dodaj('steel', wkret(.05, .03), OZT, T(.42, -.95, -.036))

    # Dno mechanizmu: wytłoczony numer
    P['dno'].dodaj('podklad', tekst('No 1874', .10, .012), T(.70, .13, -.003)); P['dno'].dodaj('podklad', polacz([tor(.965, .012), tor(.60, .008)]), T(0, 0, -.003))
