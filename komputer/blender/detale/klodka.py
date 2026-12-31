"""Kłódka kolejowa: odlewany korpus z rantami, kabłąk z karbami, zasłonka dziurki, zapadki z prawdziwymi okienkami"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d4_wspolne import *


def _obrys(P, id, i, skala=1): return [(x * skala, y * skala) for x, y, *_ in P[id].d['bryly'][i]['a'][0]]


def _korpus(P):
    c = P['korpus']; c.b = []; o = _obrys(P, 'korpus', 0); c0 = T(0, -.55, 0)
    c.dodaj('mosiadz', extr(o, .12, {'bevel': .035}), T(0, -.55, -.43))
    # jeden odlew: rant tylny, pas środkowy, rant przedni
    p = [(-.01, -.385), (.045, -.375), (.068, -.35), (.068, -.27), (.05, -.245), (.022, -.235), (.012, -.215), (.012, -.115), (.03, -.095), (.05, -.085), (.05, .0), (.03, .01), (.012, .03), (.012, .15), (.022, .172), (.05, .182), (.068, .205), (.068, .3), (.045, .335), (-.01, .347), (-.07, .347), (-.1, .3), (-.13, .28), (-.13, -.385)]
    c.dodaj('mosiadz', listwa(o, p), c0)
    # szew odlewu i nity spinające po bokach
    for y in (.45, -.15, -.75):
        for s in (-1, 1):
            x = {.45: 1.337, -.15: 1.232, -.75: .945}[y]; a = {.45: 4, -.15: 15, -.75: 34}[y]; c.dodaj('bronze', lathe([[0, -.03], [.05, -.03], [.05, .008], [.04, .024], [.02, .032], [0, .034]]), YX, O('z', -a), T(x, y - .55, .09), *([S(-1, 1, 1)] if s < 0 else []))
    # tuleje kabłąka z otworem i rowkiem
    for x in (-.68, .68):
        c.dodaj('bronze', lathe([[.175, -.13], [.235, -.13], [.235, -.03], [.262, -.015], [.262, .02], [.245, .032], [.245, .05], [.262, .062], [.262, .088], [.235, .115], [.19, .12], [.175, .105], [.175, -.13]]), T(x, .721, -.02))
        c.dodaj('czern', lathe([[0, -.06], [.178, -.06], [.178, -.05], [0, -.05]]), T(x, .721, -.02))
    # tył: tabliczka z wypukłym napisem, końce nitów
    r = odsun(o, -.16); c.dodaj('mosiadz', listwa(r, [(-.014, 0), (.014, 0), (.006, .016), (-.006, .016)]).obroc('y', math.pi), T(0, -.55, -.486))
    M = (O('y', 180), T(0, -.55, -.486)); c.dodaj('mosiadz', napis('ZORZA', .24, .024, .003), T(0, .47), *M); c.dodaj('mosiadz', napis('WZÓR 7', .13, .02, .002), T(0, .2), *M)
    c.dodaj('bronze', lathe([[0, 0], [.3, 0], [.3, .012], [.28, .022], [.25, .012], [0, .012]]).m(YZ), T(0, -.28), *M); c.dodaj('mosiadz', _kolo_skrzydla(.15), T(0, -.28, .011), *M)
    for x, y in ((-.98, .95), (.98, .95), (-.82, -.42), (.82, -.42), (0, -1.12)): c.dodaj('iron', lathe([[0, -.02], [.052, -.02], [.052, .01], [.042, .026], [.02, .036], [0, .038]]).m(YZ), T(x, y), *M)


def _kolo_skrzydla(R):
    """Znak kolejowy: koło ze szprychami i dwa skrzydła"""
    g = [lathe([[R * .72, 0], [R, 0], [R, .02], [R * .94, .028], [R * .78, .028], [R * .72, .02], [R * .72, 0]]).m(YZ), lathe([[0, 0], [R * .26, 0], [R * .26, .028], [R * .16, .038], [0, .038]]).m(YZ)]
    for i in range(6): g.append(box(R * .62, R * .12, .018, .004).przesun(R * .48, 0, .009).obroc('z', i / 6 * PI2 + .26))
    for s in (1, -1):
        for i, (l, a) in enumerate(((1.75, 16), (1.45, 3), (1.1, -10))):
            L = R * l; w = R * .17; n = 8; pt = [(R * 1.05, -w * .5)] + [(R * 1.05 + L * t, -w * .5 + L * .06 * t * t - w * .1 * math.sin(math.pi * t)) for t in np.linspace(.1, .9, n)] + [(R * 1.08 + L, w * .1 + L * .06)] + [(R * 1.05 + L * t, w * .5 + L * .07 * t * t) for t in np.linspace(.88, 0, n)]; q = extr(pt, .022, {'bevel': .006}).przesun(0, 0, .01).obroc('z', math.radians(a)); g.append(q if s > 0 else q.m(S(-1, 1, 1)))
    return polacz(g)


def _palak(P):
    c = P['palak']; c.b = []; n = 40; R = .68; r = .165
    L = np.array([(-R, y, 0) for y in np.linspace(-.19, .66, 26)] + [(-R * math.cos(a), .68 + R * math.sin(a), 0) for a in np.linspace(0, math.pi, n)] + [(R, y, 0) for y in np.linspace(.66, -.19, 26)]); m = 32
    # sfazowane końce, karb pod rygiel od środka, przetarcia od łańcucha u góry
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; D = s[-1]; g = przeciagnij(L, kolo(r, m)); v = g.v
    for i, d in enumerate(np.minimum(s, D - s)):
        j = slice(i * m, i * m + m); k = min(1, .84 + max(0, d) / .035 * .16); v[j] = L[i] + (v[j] - L[i]) * k
    y, z = v[:, 1], v[:, 2]; zn = np.sign(v[:, 0]); nog = y < .5; w = np.abs(v[:, 0]) < R - .085; t = np.clip(1 - np.abs(y + .1) / .055, 0, 1) ** .5 * nog * w; v[:, 0] += zn * t * .05
    a = np.arctan2(v[:, 1] - .68, v[:, 0]); g_ = nog == 0; ry = np.hypot(v[:, 0], v[:, 1] - .68); wtl = np.cos(np.clip(np.abs(a - 1.72) / .22, 0, 1) * math.pi / 2) ** 2 * (ry < R - .07) * g_ * .010; v[:, 0] -= np.cos(a) * -wtl; v[:, 1] -= np.sin(a) * -wtl
    c.dodaj('iron', g)
    for x in (-R, R): c.dodaj('steel', lathe([[.16, -.012], [.1685, -.008], [.1685, .008], [.16, .012]]), T(x, .16)); c.dodaj('steel', lathe([[.16, -.012], [.1685, -.008], [.1685, .008], [.16, .012]]), T(x, .2))
    c.dodaj('iron', napis('HARTOWANE', .085, .014, .002), T(0, 0, .160), O('z', 90), T(R, .56))


def _plyta(P):
    c = P['plyta']; o = _obrys(P, 'plyta', 0); dz = [okrag(0, -.42, .078, 20), None]
    c.usun('iron', 'sph'); c.usun('black'); c.usun('mosiadz'); c.usun('bronze')
    # dziurka od klucza na wylot
    a0 = math.asin(.03 / .078); kl = [(.078 * math.sin(a), -.42 + .078 * -math.cos(a)) for a in np.linspace(a0, PI2 - a0, 24)] + [(-.03, -.68), (-.02, -.695), (.02, -.695), (.03, -.68)]
    c.dodaj('mosiadz', extr(o, .14, {'bevel': .035, 'holes': [{'p': kl}]}))
    kl2 = kl
    r = odsun(o, -.165); c.dodaj('bronze', listwa(r, [(-.028, .064), (.028, .064), (.024, .08), (.01, .094), (-.01, .094), (-.024, .08)]))
    r = odsun(o, -.06); c.dodaj('mosiadz', listwa(r, [(-.012, .064), (.012, .064), (.005, .082), (-.005, .082)]))
    # tarcza dziurki z rantem i nitami
    t = [(x, y - .5) for x, y in _obrys(P, 'plyta', 2)]; c.dodaj('bronze', extr(t, .03, {'bevel': .008, 'holes': [{'p': kl2}]}), T(0, 0, .082)); c.dodaj('bronze', listwa(odsun(t, -.026), [(-.012, .094), (.012, .094), (.008, .106), (-.008, .106)]))
    c.dodaj('mosiadz', listwa(kl, [(.016, .094), (.016, .104), (.008, .108), (0, .104), (0, .094)]))
    for x, y in ((-.225, -.23), (.225, -.23), (0, -.845)): c.dodaj('iron', lathe([[0, -.01], [.026, -.01], [.026, .004], [.02, .013], [0, .018]]).m(YZ), T(x, y, .096))
    # zasłonka odchylona w bok, żeby dziurka była widoczna
    p = []
    for a in np.linspace(-60, 240, 22): p.append((.055 * math.cos(math.radians(a)), .055 * math.sin(math.radians(a))))
    for a in np.linspace(165, 375, 22): p.append((.088 * math.cos(math.radians(a)), -.27 + .088 * math.sin(math.radians(a))))
    Z = (O('z', -52), T(0, -.262, 0)); c.dodaj('mosiadz', extr(p, .02, {'bevel': .006}), T(0, 0, .118), *Z); c.dodaj('mosiadz', lathe([[0, 0], [.03, 0], [.026, .008], [.012, .012], [0, .013]]).m(YZ), T(0, -.27, .126), *Z); c.dodaj('iron', lathe([[0, -.03], [.03, -.03], [.03, .006], [.022, .014], [0, .017]]).m(YZ), T(0, -.262, .126))
    # tabliczka z numerem: rant, pole w dole, dwa nity
    c.dodaj('bronze', extr(prost(1.3, .34, .05), .03, {'bevel': .006}), T(0, .5, .08)); c.dodaj('bronze', listwa(prost(1.27, .31, .04), [(-.016, .092), (.012, .092), (.006, .108), (-.01, .108)]), T(0, .5))
    for x in (-.592, .592): c.dodaj('iron', lathe([[0, -.01], [.024, -.01], [.024, .004], [.018, .012], [0, .016]]).m(YZ), T(x, .5, .096))
    c.dodaj('bronze', _kolo_skrzydla(.13), T(0, .06, .068))
    # spód płyty: żebra, które widać po zdjęciu
    c.dodaj('mosiadz', listwa(odsun(o, -.17), [(-.02, -.064), (-.012, -.09), (.012, -.09), (.02, -.064)]))


def _zapadki(P):
    for id, x, yy in (('z0', 1.17, -.03), ('z1', 1.07, -.05), ('z2', .97, -.07)):
        c = P[id]; o = _obrys(P, id, 0); mat = c.b[0][0]; c.usun(mat, 'extr'); c.usun('black'); c.usun('brass'); X = x - .03  # okienko: szczelina na słupek z bramką
        ok = [(x - .13, yy - .025), (X - .025, yy - .025), (X - .025, -.24), (X + .025, -.24), (X + .025, yy - .025), (x + .11, yy - .025), (x + .11, yy + .025), (X + .025, yy + .025), (X - .025, yy + .025), (x - .13, yy + .025)]
        c.dodaj(mat, extr(o, .05, {'bevel': .006, 'holes': [{'c': [0, 0, .052]}, {'p': B._lagodnie(ok, .008)}, {'c': [.36, 0 if id == 'z0' else -.01, .03]}]})); c.dodaj('brass', lathe([[.0505, -.0325], [.085, -.0325], [.085, -.027], [.062, -.024], [.062, .024], [.085, .027], [.085, .0325], [.0505, .0325], [.0505, -.0325]]).m(YZ))


def popraw(P):
    with lekko(P, 1):
        wkrety(P); _korpus(P); _palak(P); _plyta(P); _zapadki(P)
        c = P['tuleja']; c.usun('bronze', 'ring'); c.dodaj('bronze', karby([[.16, -.03], [.24, -.03], [.24, .012], [.225, .03], [.18, .03], [.16, .02], [.16, -.03]], 48, .012, prog=.99, ostre=1).m(YZ))
        c = P['rygiel']; c.usun('steel', gdzie=lambda s, r: r[0] > 1); c.usun('iron')
        c.dodaj('steel', przytnij(box(1.7, .16, .16, .03), 'x', -.66, .66)); 
        for s in (-1, 1):  # ścięte języki ze skosem
            p = [(.6, -.1), (.8, -.1), (.8, .06), (.74, .14), (.6, .14)]; g = extr(p, .14, {'bevel': .012}); c.dodaj('iron', g if s > 0 else g.m(S(-1, 1, 1)))
        for x in (-.42, -.36, -.3, .3, .36, .42): c.dodaj('czern', box(.012, .162, .162, .002), T(x))
        c = P['spr']; c.usun('iron'); c.dodaj('iron', extr(prost(.13, .11, .02), .24, {'bevel': .008}), T(-.34, .09))
        c = P['dno']; c.dodaj('steel', lathe([[.05, -.02], [.09, -.02], [.09, .0], [.075, .012], [.05, .012]]).m(YZ), T(-.72, .3)); c.dodaj('iron', lathe([[.17, -.02], [.27, -.02], [.27, .004], [.255, .014], [.17, .014]]).m(YZ), T(-.06, -.62))
        for x, y in ((-.95, .5), (.95, .5), (.5, -.75), (-.6, -.75)): dodaj(c, sruba(.045, x * 70 + y * 30), T(x, y, -.006))
