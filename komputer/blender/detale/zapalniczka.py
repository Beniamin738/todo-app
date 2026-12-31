"""Zapalniczka z pozytywką: żłobiony korpus, zawias z ogniwami, perforowany kominek, krzesiwo z radełkiem, wydrążone wieko"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d4_wspolne import *
XZ = O('x', 90)


def _owin(s, obrys):
    """Zawija płaski pas (x = droga, y = wysokość, z = grubość) wokół zamkniętego obrysu [(x, z)]"""
    P = np.array(obrys + [obrys[0]], float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = d[-1]; bm = B._do_bmesh(s)
    for q in d[1:-1]: bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(q - L / 2, 0, 0), plane_no=(1, 0, 0))
    s = B._z_bmesh(bm); t = np.clip(s.v[:, 0] + L / 2, 0, L); N = np.array([(p[1], -p[0]) for p in np.diff(P, axis=0) / np.diff(d)[:, None]]); NN = N + np.roll(N, 1, 0); NN = np.vstack([NN, NN[:1]]); NN /= np.linalg.norm(NN, axis=1)[:, None]
    x, z = np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1]); a, b = np.interp(t, d, NN[:, 0]), np.interp(t, d, NN[:, 1]); return napraw(Siatka(np.stack([x + a * s.v[:, 2], s.v[:, 1], z + b * s.v[:, 2]], 1), s.f))


def _obudowa(P):
    c = P['obudowa']; ks = [q for q in c.b if q[2] == 'extr'][0][1]; c.usun('gold'); c.usun('black'); G = 'gold'
    for s in (-1, 1):  # boki: listwy z żłobieniem
        c.dodaj(G, extr(prost(.99, .08, .036, 6), 2.3, {'bevel': .012}), O('x', 90) @ O('z', 90), T(1.25 * s, -.7))
        for z in (-.36, -.24, -.12, 0, .12, .24, .36): c.dodaj(G, przeciagnij([(1.288 * s, y, z) for y in (-1.74, -.7, .34)], kolo(.013, 8)))
    for y in (-1.88, .46): c.dodaj(G, przeciagnij([(x, y, .47) for x in (-1.21, 0, 1.21)], kolo(.045, 18))); c.dodaj(G, przeciagnij([(x, y + (.075 if y < 0 else -.075), .48) for x in (-1.2, 0, 1.2)], kolo(.014, 10)))
    c.dodaj(G, extr(prost(2.44, .92, .04), .1, {'bevel': .014}), XZ, T(0, .5)); c.dodaj(G, listwa(prost(2.36, .84, .03), [(-.012, -.004), (.012, -.004), (.006, .012), (-.006, .012)]), O('x', -90), T(0, .55))
    R = .5
    for i in range(17):  # żłobki frontu, kończą się przy medalionie
        x = -1.08 + i * .135; r = .017 if i % 2 == 0 else .009; k = [(-1.71, .29)] if abs(x) > R + .02 else [(-1.71, -.7 - math.sqrt(max(0, R * R - x * x))), (-.7 + math.sqrt(max(0, R * R - x * x)), .29)]
        for a, b in k: q = przeciagnij([(x, a, .481), (x, (a + b) / 2, .481), (x, b, .481)], kolo(r, 10)); c.dodaj(G, polacz([q, sph(r).przesun(x, a, .481), sph(r).przesun(x, b, .481)]))
    # medalion: monetowy rant, emaliowane pole z promieniami
    M = (YZ, T(0, -.7, .47)); c.dodaj(G, karby([[.4, 0], [.5, 0], [.5, .05], [.49, .062], [.47, .066], [.455, .06], [.445, .07], [.42, .07], [.405, .058], [.4, .05], [.4, 0]], 72, .008, 0, .05, .99), *M); c.dodaj('black', lathe([[0, 0], [.41, 0], [.41, .046], [.2, .052], [0, .053]]), *M)
    c.dodaj(G, polacz([box(.16 if i % 2 else .1, .006 if i % 2 else .009, .008, .001).przesun(.31 if i % 2 else .345, 0, .05).obroc('z', i / 48 * PI2) for i in range(48)]), T(0, -.7, .47)); c.dodaj(G, ks.przesun(0, 0, -.022))
    gw = [(r * math.cos(a), r * math.sin(a)) for i in range(10) for r, a in [((.034 if i % 2 == 0 else .014), i / 10 * PI2 + math.pi / 2)]]
    for x, y, s in ((.12, .08, 1), (.17, -.05, .7), (.08, -.12, .55)): c.dodaj(G, extr([(p * s, q * s) for p, q in gw], .016, {'bevel': .003}), T(x, -.7 + y, .526))
    # zawias: trzy ogniwa korpusu, spód ze śrubą paliwa
    for z in (-.36, 0, .36): c.dodaj(G, lathe([[0, -.08], [.07, -.08], [.076, -.074], [.076, .074], [.07, .08], [0, .08]]), YZ, T(1.24, .56, z)); c.dodaj(G, box(.14, .05, .15, .012), T(1.19, .52, z))
    dodaj(c, sruba(.11, 25, G), XZ, T(-.5, -1.896)); c.dodaj(G, listwa(okrag(0, 0, .15, 40), [(-.012, 0), (.012, 0), (.006, .012), (-.006, .012)]), XZ, T(-.5, -1.898)); c.dodaj(G, napis('ZORZA', .16, .012, .001), XZ, T(.4, -1.898))


def _kominek(P):
    c = P['kominek']; c.b = []; o = prost(.9, .6, .1, 5)[::-1]; L = sum(math.dist(a, b) for a, b in zip(o, o[1:] + o[:1])); d = [0]
    for a, b in zip(o, o[1:]): d.append(d[-1] + math.dist(a, b))
    def droga(x, z):  # droga na obrysie najbliższa punktowi
        i = min(range(len(o)), key=lambda i: _odl((x, z), o[i], o[(i + 1) % len(o)])); a, b = np.array(o[i]), np.array(o[(i + 1) % len(o)]); t = np.dot(np.array((x, z)) - a, b - a) / np.dot(b - a, b - a); return d[i] + t * math.dist(a, b) - L / 2
    H = []
    for z in (-.3, .3):
        for i in range(4):
            for y in (-.1, .06): H.append({'c': [droga(-.27 + .18 * i, z), y, .052]})
    for z in (-.12, .12):
        for y in (-.1, .06): H.append({'c': [droga(.45, z), y, .045]})
    H = [h for h in H if abs(h['c'][0]) < L / 2 - .06]; c.dodaj('chrome', _owin(extr([(-L / 2, -.25), (L / 2, -.25), (L / 2, .25), (-L / 2, .25)], .026, {'bevel': .003, 'holes': H}), o), T(.45, .78))
    c.dodaj('chrome', listwa(prost(.9, .6, .1, 5), [(-.02, 0), (.016, .004), (.02, .018), (.012, .03), (-.02, .03)]), O('x', -90), T(.45, 1.0)); c.dodaj('chrome', extr(prost(1.0, .7, .1, 5), .025, {'bevel': .006}), XZ, T(.45, .558))
    # knot w tulejce
    c.dodaj('brass', lathe([[.075, -.02], [.12, -.02], [.12, .02], [.095, .035], [.095, .16], [.088, .17], [.075, .17], [.075, -.02]]), T(.45, .57)); c.dodaj('rope', zwoje(.076, .3, 9).obroc('x', .0), T(.45, .8)); c.dodaj('czern', lathe([[0, -.02], [.074, -.02], [.078, .01], [.07, .04], [.045, .052], [.02, .044], [0, .05]]), T(.45, .955))
    # widełki krzesiwa, rurka i kamień
    w = [(-.12, -.42), (.12, -.42), (.12, -.2), (.075, -.07)] + [(.072 * math.cos(a), .072 * math.sin(a)) for a in np.linspace(-.3, math.pi + .3, 14)] + [(-.075, -.07), (-.12, -.2)]
    for s in (-1, 1): c.dodaj('chrome', extr(w, .034, {'bevel': .008}), T(-.22, .98, .154 * s)); c.dodaj('steel', lathe([[0, 0], [.045, 0], [.045, .008], [.034, .02], [0, .024]]).m(O('x', 90 * s)), T(-.22, .98, .17 * s))
    c.dodaj('chrome', box(.24, .1, .3, .015), T(-.22, .6)); c.dodaj('brass', lathe([[.036, -.05], [.058, -.05], [.058, .06], [.05, .07], [.036, .07], [.036, -.05]]), T(-.22, .68)); c.dodaj('iron', lathe([[0, -.06], [.033, -.06], [.033, .1], [.025, .106], [0, .106]]), T(-.22, .672))


def _odl(p, a, b): a, b, p = map(np.array, (a, b, p)); t = np.clip(np.dot(p - a, b - a) / np.dot(b - a, b - a), 0, 1); return np.hypot(*(a + t * (b - a) - p))


def _kolko(P):
    c = P['kolko']; c.b = []; c.dodaj('iron', krata(.192, .13, 26, .022), YZ)
    for s in (-1, 1): c.dodaj('steel', karby([[.03, 0], [.2, 0], [.21, .008], [.21, .05], [.2, .058], [.13, .058], [.115, .042], [.07, .042], [.06, .06], [.03, .06], [.03, 0]], 36, .018, prog=.93, ostre=1), O('x', 90 * s), T(0, 0, .064 * s))
    c.dodaj('steel', cyl(.024, .27), YZ)


def _wieko(P):
    c = P['wieko']; c.b = []; M = O('z', -28.65); G = 'gold'
    c.dodaj(G, box(.055, 1.0, .94, .018), T(.04, .545), M)
    for z in (-.36, -.24, -.12, 0, .12, .24, .36): c.dodaj(G, przeciagnij([(.068, y, z) for y in (.12, .5, .96)], kolo(.013, 8)), M)
    p = [(.055, .06), (.055, 1.05), (-.625, 1.05), (-.625, .86)] + [(-.625 + .52 * math.sin(a), .06 + .8 * math.cos(a)) for a in np.linspace(.12, math.pi / 2, 16)]
    for z in (-.449, .449): c.dodaj(G, extr(p, .04, {'bevel': .009}), T(0, 0, z), M)
    c.dodaj('paint', box(.7, .1, .94, .03), T(-.281, 1.08), M); c.dodaj(G, listwa(prost(.7, .94, .03), [(-.02, -.012), (.004, -.012), (.012, 0), (.004, .012), (-.02, .012)]), XZ, T(-.281, 1.03), M); c.dodaj(G, listwa(prost(.56, .8, .03), [(-.008, -.004), (.008, -.004), (.004, .008), (-.004, .008)]), O('x', -90), T(-.281, 1.13), M)
    # wnętrze: wkładka, gasidło knota, krzywka zawiasu
    c.dodaj('brass', box(.62, .016, .84, .005), T(-.29, 1.026), M); c.dodaj('brass', lathe([[0, 0], [.13, 0], [.13, .09], [.12, .1], [.108, .1], [.1, .03], [0, .03]]), XZ @ O('x', 90), T(-.3, 1.02), M); c.dodaj('czern', cyl(.1, .05), T(-.3, .985), M)
    c.dodaj('brass', box(.012, .9, .84, .004), T(.008, .56), M)
    for z in (-.18, .18): c.dodaj(G, lathe([[0, -.088], [.07, -.088], [.076, -.082], [.076, .082], [.07, .088], [0, .088]]), YZ, T(0, 0, z)); c.dodaj(G, box(.05, .14, .17, .01), T(.04, .08, z), M)
    c.dodaj('steel', cyl(.03, .9), YZ)


def _plecy(P):
    c = P['plecy']; c.b = []; H = [{'c': [0, 0, .045]}] + [{'c': [r * math.cos(i / n * PI2 + f), r * math.sin(i / n * PI2 + f), q]} for r, n, q, f in ((.15, 6, .034, 0), (.29, 12, .036, .26), (.43, 18, .034, 0)) for i in range(n)]
    c.dodaj('paint', extr(prost(2.36, 2.26, .06), .1, {'bevel': .02, 'holes': H})); M = (O('y', 180),)
    c.dodaj('gold', lathe([[.54, 0], [.65, 0], [.65, .012], [.635, .02], [.62, .016], [.605, .03], [.585, .03], [.57, .016], [.555, .02], [.54, .01], [.54, 0]]).m(YZ), T(0, 0, .047), *M)
    c.dodaj('paint', listwa(prost(2.16, 2.06, .1), [(-.02, .045), (.02, .045), (.012, .06), (0, .066), (-.012, .06)]), *M)
    c.dodaj('gold', extr(prost(.62, .15, .03), .016, {'bevel': .004}), T(0, -.83, .054), *M); c.dodaj('black', napis('WALC ZORZY', .06, .008), T(0, -.83, .061), *M)
    for x, y in ((-.27, -.83), (.27, -.83)): dodaj(c, sruba(.018, 30, 'gold'), T(x, y, .061), *M)
    for r in (.2, .36, .5): pass
    c.dodaj('czern', listwa(prost(2.2, 2.1, .06), [(-.02, .045), (.02, .045), (.02, .06), (-.02, .06)]))


def popraw(P):
    with lekko(P, 0.75):
        wkrety(P); _obudowa(P); _kominek(P); _kolko(P); _wieko(P); _plecy(P)
        c = P['plomien']; c.b = []; c.dodaj('glow', lathe([[.13 * math.sin(math.pi * t ** .62) ** .9 * (1 - t * .25) if 0 < t < 1 else 0, -.06 + .9 * t] for t in np.linspace(0, 1, 26)], 32))
        # walec: łożyska i kółko napędowe, żeby nie wisiał
        c = P['dno']
        for x in (-.93, .03): c.dodaj('nickel', extr([(-.07, -.28), (.07, -.28), (.05, -.02)] + [(.05 * math.cos(a), .05 * math.sin(a)) for a in np.linspace(0, math.pi, 9)] + [(-.05, -.02)], .025, {'bevel': .005}).m(O('y', 90)).m(O('x', 90)), T(x, .28, .2))
