"""Radio lampowe: szprosy i tkanina głośnika, skala pod szkłem, żłobione gałki, przezroczyste lampy z elektrodami"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d4_wspolne import *
XZ = O('x', 90); BOK = Matrix(((0, 0, -1, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))


def _skrzynia(P):
    c = P['skrzynia']; c.usun('paint', gdzie=lambda s, r: r[1] < .3); c.usun('walnut'); c.usun('rubber'); c.usun('chrome'); c.usun('brass')
    c.dodaj('paint', extr(prost(3.66, 1.42, .1), .14, {'bevel': .04}), XZ, T(0, -1.24)); c.dodaj('brass', listwa(prost(3.5, 1.3, .06), [(-.02, -.02), (.018, -.02), (.026, -.006), (.018, .012), (-.02, .012)]), XZ, T(0, -1.155))
    c.dodaj('walnut', extr(prost(3.62, 1.38, .1), .07, {'bevel': .028}), XZ, T(0, .955)); c.dodaj('walnut', extr(prost(3.55, 1.32, .08), .035, {'bevel': .012}), XZ, T(0, .905))
    for x in (-1.4, 1.4):
        for z in (-.45, .45): c.dodaj('rubber', lathe([[0, -.06], [.1, -.06], [.115, -.045], [.125, .06], [0, .06]]), T(x, -1.36, z)); c.dodaj('brass', lathe([[.1, 0], [.145, 0], [.145, .015], [.135, .022], [.1, .022]]), T(x, -1.325, z))
    # uchwyt: skórzany chwyt, okucia, stopy z wkrętami
    U = krzywa([(-1.1, .99, 0), (-1.09, 1.2, 0), (-.98, 1.37, 0), (-.7, 1.42, 0), (0, 1.43, 0), (.7, 1.42, 0), (.98, 1.37, 0), (1.09, 1.2, 0), (1.1, .99, 0)], krok=.045); w = np.abs(U[:, 0]) < .74; el = [(.042 * math.cos(a), .042 * math.sin(a)) for a in np.linspace(0, PI2, 18, endpoint=False)]; c.dodaj('chrome', przeciagnij(U, el)); G = U[w]
    c.dodaj('leather', przeciagnij(G, [(x * 1.38, y * 1.75) for x, y in el], skala=lambda t: 1 - .1 * abs(2 * t - 1) ** 6))
    for s in (-1, 1):
        c.dodaj('chrome', lathe([[.03, -.03], [.066, -.03], [.07, 0], [.066, .03], [.03, .03]]).m(S(1, 1, 1.12)), O('z', 90 - 1 * s), T(.76 * s, 1.418)); c.dodaj('chrome', extr(prost(.36, .2, .09), .025, {'bevel': .008}), O('x', -90), T(1.1 * s, .998)); c.dodaj('chrome', lathe([[.04, 0], [.08, 0], [.075, .02], [.055, .05], [.04, .055]]), T(1.1 * s, 1.005))
        for q in (-.125, .125): dodaj(c, sruba(.028, 60 * q * 8), O('x', -90), T(1.1 * s + q, 1.008))
        # boki: szczeliny chłodzące w ramce
        for i in range(6): c.dodaj('black', extr(prost(.62, .04, .02), .016, {'bevel': .003}), O('y', 90 * s), T(1.75 * s, .32 - i * .09, -.05))
        c.dodaj('brass', listwa(prost(.74, .62, .06), [(-.01, -.006), (.01, -.006), (.006, .01), (-.006, .01)]), O('y', 90 * s), T(1.75 * s, .095, -.05))
    for y in (.78, -1.08): c.dodaj('brass', extr(prost(3.3, .05, .024), .04, {'bevel': .014}), T(0, y, .66)); c.dodaj('brass', box(3.3, .012, .02, .003), T(0, y - .045, .652))


def _front(P):
    c = P['glosnik']; c.b = []; f = lambda x, y: .012 * np.cos(np.clip(np.hypot(x, y) / .75, 0, 1) * math.pi) + .012
    c.dodaj('cloth', faktura(1.7, 1.58, 26, 24, f, -.02)); r = prost(1.7, 1.58, .05)
    c.dodaj('brass', listwa(r, [(-.035, -.02), (.04, -.02), (.044, .03), (.03, .058), (.008, .064), (-.006, .05), (-.022, .046), (-.035, .032)])); c.dodaj('brass', listwa(prost(1.6, 1.48, .03), [(-.006, .03), (.008, .03), (.004, .052), (-.004, .052)]))
    p = [(-.03, -.01), (-.018, -.03), (.012, -.032), (.032, -.012), (.03, .008), (.012, .024), (-.018, .02), (-.03, .008)]
    for i in range(9): c.dodaj('walnut', extr(zaokr(p, .008, 2), 1.63, {'bevel': .003}), O('z', 24), BOK, T(0, -.64 + .16 * i, .052))
    for x in (-.41, .41): c.dodaj('brass', box(.02, 1.5, .02, .005), T(x, 0, .085))
    c = P['skala']; c.b = [q for q in c.b if q[0].startswith('decal')]
    c.dodaj('brass', lathe([[.515, -.05], [.61, -.05], [.61, -.02], [.605, .02], [.585, .05], [.565, .062], [.548, .062], [.54, .05], [.532, .056], [.522, .05], [.515, .022], [.515, -.05]], 96), YZ); c.dodaj('cream', lathe([[0, 0], [.53, 0], [.53, .016], [0, .016]], 72), YZ); c.b[0][1] = c.b[0][1].przesun(0, 0, -.007)
    c.dodaj('brass', polacz([lathe([[0, 0], [.012, 0], [.012, .006], [0, .008]], 12).m(YZ).przesun(.49 * math.cos(a), .49 * math.sin(a), .016) for a in np.linspace(0, PI2, 24, endpoint=False)]))
    c.dodaj('glass', lathe([[.525 * t, .068 + .042 * (1 - t * t)] for t in np.linspace(1, 0, 9)], 64, 0), YZ)
    c = P['igla']; c.b = []; c.dodaj('red', extr([(-.013, -.13), (.013, -.13), (.014, .0), (.004, .43), (-.004, .43), (-.014, 0)], .008, {'bevel': .002})); c.dodaj('red', extr(okrag(0, -.13, .03, 20), .008, {'bevel': .002})); c.dodaj('brass', lathe([[0, -.03], [.03, -.03], [.03, -.012], [.055, -.01], [.055, .006], [.04, .018], [.018, .022], [0, .022]]), YZ)
    for id in ('galka1', 'galka2', 'galka3'):
        c = P[id]; r = [q['a'][0] for q in c.d['bryly'] if q['mat'] == 'cream'][0]; c.b = []; n = int(r * 210)
        c.dodaj('brass', lathe([[0, -.015], [r + .04, -.015], [r + .04, 0], [r + .025, .012], [0, .012]]), YZ); c.dodaj('cream', karby([[0, .012], [r + .018, .012], [r + .02, .03], [r - .004, .04], [r - .008, .115], [r - .03, .14], [r * .66, .141], [r * .62, .132], [0, .13]], n, .014, .036, .122, .86), YZ)
        c.dodaj('brass', lathe([[r * .52, .125], [r * .6, .125], [r * .6, .137], [r * .56, .141], [r * .52, .137], [r * .52, .125]]), YZ); c.dodaj('brass', lathe([[0, .12], [r * .3, .12], [r * .28, .142], [0, .146]]), YZ); c.dodaj('red', box(.016, r * .36, .01, .003), T(0, r * .8, .141))
    c = P['antena']; c.b = []; M = O('z', -24.4); c.dodaj('black', lathe([[0, -.04], [.09, -.04], [.09, .01], [.075, .03], [.05, .04], [0, .04]])); c.dodaj('chrome', lathe([[0, 0], [.05, 0], [.05, .05], [.04, .07], [.04, .46], [.045, .465], [.045, .485], [.03, .495], [.028, .5], [.028, .94], [.032, .945], [.032, .96], [.02, .97], [.018, .975], [.018, 1.335], [0, 1.335]], 24, .002), M); c.dodaj('chrome', lathe([[0, 1.32], [.03, 1.33], [.045, 1.355], [.045, 1.385], [.03, 1.41], [0, 1.418]], 24), M); c.dodaj('chrome', cyl(.03, .12), YZ, T(0, .035))


def _tyl(P):
    c = P['tyl']; c.b = []; H = [{'p': prost(.22, .055, .027, 4, x, y)} for y in (.2, .3, .4, .5, .6) for x in np.arange(-4, 5) * .3]; H += [{'p': prost(.22, .055, .027, 4, x, -.45)} for x in np.arange(-4, 1) * .3]; H += [{'c': [1.2, -.7, .07]}]
    c.dodaj('walnut', extr(prost(3.42, 2.02, .05), .07, {'bevel': .012, 'holes': H})); M = (O('y', 180), T(0, 0, -.035))
    c.dodaj('papier', extr(prost(1.1, .42, .015), .006, {'bevel': .001}), T(0, -.12, .002), *M); c.dodaj('czern', polacz([napis('ZORZA 5L', .1, .004).przesun(0, -.0), napis('220 V~  50 Hz  45 W', .042, .004).przesun(0, -.1), napis('PRZED OTWARCIEM WYJĄĆ WTYCZKĘ', .03, .004, gest=1).przesun(0, -.17)]), T(0, -.03, .004), *M); c.dodaj('czern', listwa(prost(1.04, .36, .01), [(-.003, 0), (.003, 0), (.003, .0015), (-.003, .0015)]), T(0, -.12, .005), *M)
    # gniazda anteny i uziemienia
    c.dodaj('bakelit', extr(prost(.62, .22, .04), .03, {'bevel': .006}), T(-.75, -.62, .012), *M)
    for x, t in ((-.92, 'A1'), (-.75, 'A2'), (-.58, 'Z')): c.dodaj('brass', lathe([[.02, 0], [.045, 0], [.045, .012], [.034, .02], [.02, .02], [.02, 0]]).m(YZ), T(x, -.6, .024), *M); c.dodaj('czern', lathe([[0, 0], [.021, 0], [.021, .005], [0, .005]]).m(YZ), T(x, -.6, .026), *M); c.dodaj('pom', napis(t, .04, .003), T(x, -.69, .027), *M)
    # przewód sieciowy w odgiętce
    c.dodaj('rubber', karby([[.045, 0], [.095, 0], [.095, .02], [.075, .03], [.055, .13], [.045, .13]], 16, .006, .03, .12, .5), O('x', -90), T(1.2, -.7, -.03)); L = krzywa([(1.2, -.7, .04), (1.2, -.7, -.12), (1.3, -.76, -.28), (1.45, -.93, -.4), (1.35, -1.09, -.55), (1.0, -1.12, -.61), (.4, -1.12, -.5)], krok=.04); c.dodaj('rubber', przeciagnij(L, [(.042 * math.cos(a) * (1.25 if abs(math.cos(a)) > .3 else 1), .036 * math.sin(a)) for a in np.linspace(0, PI2, 14, endpoint=False)]))


def _helisa(R, r, h, zw, na=12, sz=1.): N = int(zw * na); return przeciagnij([(R * math.cos(i / na * PI2), h * (i / N - .5), R * sz * math.sin(i / na * PI2)) for i in range(N + 1)], kolo(r, 5))


def _lampa(c, typ):
    c.b = []; c.dodaj('bakelit', karby([[.1, -.02], [.13, -.02], [.13, .06], [.136, .066], [.136, .1], [.122, .122], [.1, .122]], 20, .006, -.015, .058, .9))
    c.dodaj('glass', lathe([[.108, .1], [.128, .135], [.14, .175], [.142, .22], [.142, .44], [.137, .495], [.118, .545], [.08, .58], [.04, .597], [.022, .608], [.014, .63], [.006, .645], [0, .646]], 36, .02)); c.dodaj('bakelit', lathe([[0, .1], [.105, .1], [.105, .118], [0, .118]])); c.dodaj('pom', lathe([[0, .115], [.05, .118], [.044, .15], [.02, .165], [0, .166]]).m(S(1.25, 1, .5)))
    # pochłaniacz: srebrny nalot pod szczytem bańki
    c.dodaj('chrome', lathe([[.124, .53], [.115, .543], [.078, .576], [.04, .592], [0, .596]], 28, 0)); c.dodaj('nickel', tor(.03, .005), O('x', 90), T(0, .515)); c.dodaj('nickel', cyl(.004, .05), T(.03, .492))
    for y in (.185, .46): c.dodaj('mika', karby([[0, -.003], [.112, -.003], [.112, .003], [0, .003]], 18, .012, prog=.9, faza=.001), T(0, y))
    if typ == 'prost': A = [(-.05, .042), (.05, .042)]
    else: A = [(0, .066)]
    for x, r in A:  # anoda z żebrami i skrzydełkami, w środku siatki, katoda i żarnik
        h = .24 if typ != 'miesz' else .2; y = .322; e = S(1, 1, .72); c.dodaj('blacha', lathe([[r - .005, -h / 2], [r, -h / 2], *[[r + (.005 if i % 2 else 0), -h / 2 + h * i / 8] for i in range(1, 8)], [r, h / 2], [r - .005, h / 2], [r - .005, -h / 2]], 24, .002), e, T(x, y))
        if typ != 'prost':
            for s in (-1, 1): c.dodaj('blacha', box(.04, h, .006, .0015), T((r + .016) * s, y)); c.dodaj('nickel', cyl(.004, .3), T((r + .032) * s, .322)); c.dodaj('nickel', cyl(.004, .36), T(.034 * s, .32))
            c.dodaj('nickel', _helisa(.036, .0022, .27, 22, 10, .55), T(0, y))
        c.dodaj('pom', cyl(.011, .3), T(x, y)); c.dodaj('glowN', cyl(.0065, .33), T(x, y)); c.dodaj('nickel', cyl(.004, .08), T(x, .15))
    for a in (30, 90, 150, 210, 270, 330): c.dodaj('nickel', cyl(.003, .06), T(.045 * math.cos(math.radians(a)), .16, .02 * math.sin(math.radians(a))))
    for i in range(8): a = i / 8 * PI2; c.dodaj('nickel', lathe([[0, -.05], [.006, -.05], [.011, -.042], [.011, .04], [0, .04]], 10), T(.075 * math.cos(a), -.05, .075 * math.sin(a)))
    if typ == 'miesz': c.dodaj('nickel', lathe([[0, .625], [.035, .625], [.035, .66], [.025, .675], [0, .675]], 20))


def popraw(P):
    with lekko(P, 0.85):
        wkrety(P); _skrzynia(P); _front(P); _tyl(P)
        for k in ('prost', 'miesz', 'detek', 'wyj'): _lampa(P[k], k)
        c = P['pcz']; c.usun('alu'); g = extr(prost(.24, .24, .03, 4), .6, {'bevel': .012}); c.dodaj('alu', g, XZ, T(0, -.01)); c.dodaj('alu', extr(prost(.17, .17, .02), .02, {'bevel': .005}), XZ, T(0, .295))
        c = P['chassis']  # podstawki lamp i nity
        for x in (.6, .28, -.28, -.62): c.dodaj('bakelit', lathe([[.095, 0], [.15, 0], [.15, .02], [.138, .035], [.095, .035], [.095, 0]]), T(x, -.665, .15)); [c.dodaj('brass', lathe([[0, 0], [.02, 0], [.016, .01], [0, .013]], 12), T(x + s * .13, -.7 + .038, .15 + .09)) for s in (-1, 1)]
