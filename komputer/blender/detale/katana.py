"""Katana: prawdziwy przekrój klingi, linia hamon, oplot ze skrzyżowanej taśmy, stojak trzymający miecz i pochwę"""
import math, random
import numpy as np
import bryly as B
from detale._d2 import *

OY = lambda x: .64 - .05 * (x + 1.75)  # oś rękojeści


def klinga(P):
    p = P['klinga']; O = [b for b in p.d['bryly'] if b['f'] == 'extr'][0]['a'][0]; k = max(range(len(O)), key=lambda i: O[i][0]); g = np.array(O[:k + 1]); d = np.array(O[k:-1][::-1]); xt = O[k][0]; xy = xt - .46
    Sg = lambda x: float(np.interp(x, g[:, 0], g[:, 1])); q = d[d[:, 0] < xy]; cf = np.polyfit(q[:, 0], q[:, 1], 3); De = lambda x: float(np.polyval(cf, x)); gf = np.polyfit(g[g[:, 0] < 2.6][:, 0], g[g[:, 0] < 2.6][:, 1], 3); Sg = lambda x: float(np.polyval(gf, x)); r = random.Random(5); fz = [r.uniform(.8, 1.25) for _ in range(40)]
    xs = np.r_[np.linspace(-.62, xy, 190), xy + (xt - xy) * (1 - (1 - np.linspace(0, 1, 34)[1:]) ** 1.5)]; sek = []
    for x in xs:
        s = Sg(x); q = max(0, (x - xy) / (xt - xy)); w = (Sg(min(x, xy)) - De(min(x, xy))) * (1 - q ** 1.75) ** .74 if q < 1 else .0; w0 = Sg(-.4) - De(-.4); t = .040 * (1 - .22 * (x + .62) / 3.6) * (min(1, w / w0 * 1.08) ** .55); t = max(t, .0006); w = max(w, .001)
        mu = min(.02, w * .1); sh = w * (.36 - .06 * q); z = lambda y: t * (.80 + .2 * (y - mu) / max(1e-6, sh - mu))  # shinogi-ji lekko rozszerza się w dół
        h0, h1 = mu + .016 * w / w0, sh - .012 * w / w0; kon = max(0, min(1, (2.16 - x) / .10)); gl = .017 * math.sqrt(kon) if kon else 0; sr = (h0 + h1) / 2; pol = (h1 - h0) / 2 * (kon ** .5 if kon else .02) ; b = [(0, 0), (mu, t * .80)]
        for a in np.linspace(-1, 1, 9): y = sr + pol * a; b.append((y, z(y) - gl * math.sqrt(max(0, 1 - a * a))))
        b.append((sh, t)); fala = .5 + .30 * (math.sin(x * 11.5 + math.sin(x * 3.1) * 1.3) * .5 + .5) ** 1.6 * fz[int((x + 1) * 4) % 40] + .035 * math.sin(x * 41) * fz[int((x + 1) * 9) % 40]
        vh = min(.86, .93 - fala * .55) if q == 0 else .70 - .25 * q; ji = lambda v: (sh + (w - sh) * v, t * (1 - v) * (1 + .30 * v))
        b += [ji(vh * i / 4) for i in range(1, 4)] + [ji(vh - .035), ji(vh)] + [ji(vh + (1 - vh) * i / 4) for i in range(1, 4)] + [(w, 0)]
        sek.append([(x, s - y, zz) for y, zz in b] + [(x, s - y, -zz) for y, zz in reversed(b[1:-1])])
    n = len(b); m = len(sek[0]); kol = lambda j: j if j < n - 1 else m - 1 - j; hm = n - 5  # od tej kolumny zaczyna się strefa hartowana
    p.b = []
    for mt, g2 in pasy(sek, lambda i, j: 'alu' if kol(j) >= hm else 'chrome' if kol(j) == hm - 1 else 'steel').items(): p.dodaj(mt, g2, nazwa='klinga')


def owal(a, bf, bb, z0=-.04, n=48, k=2.25):
    """Przekrój rękojeści w (y, z); inny promień z przodu i z tyłu"""
    return [(y, z0 + (z * bf if z > 0 else z * bb)) for y, z in elipsa(a, 1, k, n)]


def pol(a, b, k=2.25, n=30):
    """Połowa owalu od +y do -y: (y, z >= 0)"""
    o = []
    for i in range(n + 1): t = PI * i / n; c, s = math.cos(t), math.sin(t); o.append((a * math.copysign(abs(c) ** (2 / k), c), b * abs(s) ** (2 / k)))
    return o


def skorupa(x0, x1, a, b, ai, bi, zn, nx=2):
    """Pół owalnej rury o ściance od (a, b) do (ai, bi). zn: 1 przód, -1 tył. Wzdłuż x"""
    z = pol(a, b); w = pol(ai, bi)[::-1]; prz = z + w; return loft([[(x, y, zn * q) for y, q in prz] for x in np.linspace(x0, x1, nx)])


def oplot(x0, x1, a, b, zn, n=10, kr=27):
    """Skrzyżowana taśma na połowie owalu. Zwraca siatkę; środki okien między skrzyżowaniami"""
    p = (x1 - x0) / n; o = []; H = pol(a, b, n=40); H = np.array(H); d = np.r_[0, np.cumsum(np.hypot(*np.diff(H, axis=0).T))]; L = d[-1]; T_ = np.gradient(H, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; N = np.stack([-T_[:, 1], T_[:, 0]], 1); N *= np.where(np.sum(N * H, 1) < 0, -1, 1)[:, None]
    at = lambda s: (np.array([np.interp(s, d, H[:, 0]), np.interp(s, d, H[:, 1])]), np.array([np.interp(s, d, N[:, 0]), np.interp(s, d, N[:, 1])]))
    gr, sz = .010, .039  # pół szerokości, grubość
    for k in range(n + 1):
        for kier in (1, -1):
            xc = x0 + k * p; sek = []; gora = (k + (kier > 0)) % 2
            for i in range(kr):
                u = i / (kr - 1) * 2 - 1; s = (u + 1) / 2 * L; x = xc + kier * u * p / 2; q, nn = at(s); sciek = math.exp(-(u / .20) ** 2); szer = sz * (1 - .34 * sciek); gg = gr * (1 + .75 * sciek); h = .002 + (.019 * sciek + .013 * abs(u) ** 6 if gora else 0) + .002 * sciek
                dx = np.array([kier * p / 2, L / 2]); dx /= np.hypot(*dx); w = np.array([dx[1], -dx[0]])  # w poprzek taśmy: (x, s)
                M = 9; g1 = [((j / (M - 1) * 2 - 1), gg * (1 + .10 * (1 if j % 2 else -1)) * (1 - .35 * abs(j / (M - 1) * 2 - 1) ** 4)) for j in range(M)]; prz = [(c, e) for c, e in g1] + [(1, 0), (-1, 0)]; r = []
                for c, e in prz:
                    q2, n2 = at(min(L, max(0, s + w[1] * c * szer))); r.append((min(x1 + .004, max(x0 - .004, x + w[0] * c * szer)), q2[0] + n2[0] * (h + e), zn * max(0.0, q2[1] + n2[1] * (h + e))))
                sek.append(r)
            o.append(loft(sek))
    return B.polacz(o)


def ziarna(pts, rmin, rmax, r):
    """Perełki skóry płaszczki: (punkt, normalna) -> niskie kopułki"""
    v, f = [], []
    for p, n in pts:
        p, n = np.array(p, float), np.array(n, float); n /= np.linalg.norm(n); a = np.cross(n, (1, 0, 0) if abs(n[0]) < .9 else (0, 1, 0)); a /= np.linalg.norm(a); b = np.cross(n, a); R0 = r.uniform(rmin, rmax); k = len(v); m = 6
        for rr, h in ((1, -.1), (.72, .55)): v += [p + (a * math.cos(j / m * 2 * PI) + b * math.sin(j / m * 2 * PI)) * R0 * rr + n * R0 * h for j in range(m)]
        v.append(p + n * R0 * .88)
        for i in range(1): f += [(k + i * m + j, k + i * m + (j + 1) % m, k + i * m + m + (j + 1) % m, k + i * m + m + j) for j in range(m)]
        f += [(k + m + j, k + m + (j + 1) % m, k + 2 * m) for j in range(m)]
    return B.Siatka(v, f, None, 80)


def kwiat(R0, n=12, h=.03):
    """Chryzantema: płatki wokół guzka, oś z"""
    pl = polkula(1, 1, 8, 2).skaluj(R0 * .36, R0 * math.sin(PI / n) * .9, h * .62); return B.polacz([pl.przesun(R0 * .62, 0, 0).obroc('z', i / n * 2 * PI) for i in range(n)] + [pl.skaluj(.8).przesun(R0 * .42, 0, h * .45).obroc('z', (i + .5) / n * 2 * PI) for i in range(n)] + [kulka(R0 * .22, 10, 6).skaluj(1, 1, .8).przesun(0, 0, h * .80)])


def lisc(l, w, h):
    """Listek menuki z nerwem"""
    s = []
    for i in range(11): u = i / 10; ww = w * math.sin(PI * min(1, u ** .75)) ** .8 + .001; hh = h * math.sin(PI * u) ** .5 + .001; s.append([((u - .5) * l, y * ww, hh * z) for y, z in ((-1, 0), (-.7, .55), (-.12, 1), (0, .72), (.12, 1), (.7, .55), (1, 0))])
    return loft(s)


def rekojesc(P):
    r = random.Random(3); A, BF, BB = .243, .196, .168; po = R('z', -math.atan(.05)); p = P['tsuka']; p.b = []; X0, X1 = -.95, .955
    p.dodaj('cream', skorupa(X0, .87, A, BF, A - .012, BF - .012, 1), T(0, 0, -.10), po); p.dodaj('walnut', skorupa(X0 + .002, .868, A - .011, BF - .011, A - .034, BF - .040, 1), T(0, 0, -.1005), po)
    p.dodaj('w_niebieski', oplot(X0 + .02, .855, A, BF, 1), T(0, 0, -.10), po)
    p.dodaj('iron', skorupa(.868, X1, A + .024, BF + .024, A - .03, BF - .03, 1, 2), T(0, 0, -.10), po)
    for x in (.872, X1 - .006): p.dodaj('gold', B.przeciagnij([(x, y, z) for y, z in pol(A + .024, BF + .024)], B.kolo(.007, 8)), T(0, 0, -.10), po)
    for i, (x, y) in enumerate(((.905, .1), (.92, -.02), (.9, -.12))): p.dodaj('gold', kwiat(.026, 8, .018), R('x', -y * 2.2), T(x, y, BF - .10 + .021 - abs(y) * .16), po)
    # skóra płaszczki widoczna w oknach oplotu
    def skora(zn, bb, okna):
        o = []; H = np.array(pol(A, bb, n=60)); pr = (.855 - X0 - .02) / 10
        for k in range(10):
            xc = X0 + .02 + (k + .5) * pr
            for _ in range(130 if zn > 0 else 75):
                u, s = r.uniform(-1, 1), r.uniform(-1, 1)
                if abs(u) + abs(s) > .86: continue
                i = 30 + int(s * 26); y, z = H[i]; t = H[min(60, i + 1)] - H[i - 1]; o.append(((xc + u * .055, y, zn * z), (0, -t[1], zn * t[0]) if (-t[1] * y + t[0] * z) > 0 else (0, t[1], -zn * t[0])))
        return ziarna(o, .0055, .0095, r)
    p.dodaj('white', skora(1, BF, 10), T(0, 0, -.10), po)
    # menuki: gałązka w oknie oplotu
    m = B.polacz([lisc(.13, .024, .02).obroc('z', a).przesun(x, y, z) for a, x, y, z in ((.1, 0, 0, .012), (.75, .055, .03, .008), (-.6, .06, -.028, .008), (2.6, -.055, .026, .006), (-2.7, -.05, -.03, .006))] + [kulka(.012, 8, 6).przesun(.02 + .02 * i, .012 * (-1) ** i, .020) for i in range(3)])
    p.dodaj('gold', m, S(1.15, 1.15, .8), T(.272, 0, BF - .10 - .002), po)
    # tył rękojeści: połówka z gniazdem trzpienia
    p = P['rdzen']; p.b = []; M = [T(-1.75, .64, 0)]; Z = -.045
    drewno = loft([[(x, y, -q) for y, q in pol(A - .011, BB - .011)] for x in (X0 + .002, .868)]).przesun(0, 0, Z)
    kan = B.extr(prost(1.80, .442, .05), .06, {'bevel': .004}).przesun(-.03, 0, Z); trz = B.extr(prost(1.56, .235, .09), .10, {'bevel': .004}).przesun(-.06, 0, Z)
    p.dodaj('walnut', wytnij(wytnij(drewno, kan), trz, faza=.004, seg=1), po, *M)
    p.dodaj('cream', skorupa(X0, .87, A, BB, A - .012, BB - .012, -1).przesun(0, 0, Z), po, *M); p.dodaj('w_niebieski', oplot(X0 + .02, .855, A, BB, -1, kr=21).przesun(0, 0, Z), po, *M); p.dodaj('white', skora(-1, BB, 10).przesun(0, 0, Z), po, *M)
    p.dodaj('iron', skorupa(.868, X1, A + .024, BB + .024, A - .03, BB - .03, -1).przesun(0, 0, Z), po, *M)
    for x in (.872, X1 - .006): p.dodaj('gold', B.przeciagnij([(x, y, -z) for y, z in pol(A + .024, BB + .024)], B.kolo(.007, 8)).przesun(0, 0, Z), po, *M)
    # kashira: kuty kapturek z oczkami i węzłem taśmy
    sek = []
    for x, k in ((0, .985), (.004, 1), (-.03, 1.02), (-.07, 1.025), (-.11, 1.0), (-.145, .94), (-.17, .83), (-.183, .68), (-.188, .4), (-.19, .05)): sek.append([(x, y * k, -.02 + (z + .02) * k) for y, z in owal(A + .026, .205, .2, -.02, 56)])
    M2 = T(-2.705, OY(-2.705), 0); p.dodaj('iron', loft(sek), po, M2)
    for zz, zn in ((.183, 1), (-.219, -1)):
        p.dodaj('gold', B.lathe([[.030, -.012], [.047, -.008], [.050, .004], [.042, .014], [.032, .010], [.030, -.012]]).m(R('x', zn * PI / 2)), T(-.088, 0, zz), po, M2); p.dodaj('czern', B.cyl(.031, .02).m(NAZ), T(-.088, 0, zz - zn * .008), po, M2)
        for s in (1, -1): p.dodaj('gold', lisc(.085, .014, .010), *( [R('y', PI)] if zn < 0 else []), R('z', s * .9 + (PI if zn < 0 else 0)), T(-.09, s * .105, zz - zn * .017), po, M2)
    p.dodaj('gold', B.przeciagnij([(-.008, y * 1.012, -.02 + (z + .02) * 1.012) for y, z in owal(A + .026, .205, .2, -.02, 60)] + [(-.008, (A + .026) * 1.012, -.02)], B.kolo(.007, 8), True), po, M2)


def tsuba(P):
    p = P['tsuba']; p.b = []; n = 112; ob = [(r * math.cos(a), r * math.sin(a)) for i in range(n) for a in [i / n * 2 * PI] for r in [.468 * (1 - .055 * (abs(math.cos(2 * a + PI / 2)) ** 7))]]  # mokko: cztery płaty
    luk = lambda a0, a1, r0, r1: B._lagodnie([(r0 * math.cos(a0 + (a1 - a0) * i / 12), r0 * math.sin(a0 + (a1 - a0) * i / 12)) for i in range(13)] + [(r1 * math.cos(a1 - (a1 - a0) * i / 12), r1 * math.sin(a1 - (a1 - a0) * i / 12)) for i in range(13)], .03)
    h = [{'p': luk(a - .52, a + .52, .30, .385)} for a in (PI / 4, 3 * PI / 4, 5 * PI / 4, 7 * PI / 4)]  # ażur; oś x lokalna = z, y = y
    for s in (1, -1): h.append({'p': [(s * (.165 + .055 * math.cos(t)), .115 * math.sin(t)) for t in np.linspace(0, 2 * PI, 25)[:-1]]})
    h.append({'p': prost(.075, .30, .02)}); OB = R('y', PI / 2); M = T(-.7, .552, 0); g = B.extr(ob, .062, {'bevel': .012, 'holes': h}); p.dodaj('iron', g, OB, M)
    p.dodaj('iron', B.przeciagnij([(x * 1.0, y * 1.0, 0) for x, y in ob + ob[:1]], [(a * .7, b) for a, b in elipsa(.036, .050, 2.6, 14)], True), OB, M)
    p.dodaj('gold', B.przeciagnij([(x * 1.073, y * 1.073, 0) for x, y in ob + ob[:1]], [(a, b) for a, b in elipsa(.006, .016, 2.4, 8)], True), OB, M)
    for zn in (1, -1):
        se = [(z, y) for y, z in elipsa(.215, .118, 2.3, 60)]; p.dodaj('copper', B.extr(se, .014, {'bevel': .004, 'holes': [{'p': prost(.078, .30, .02)}]}).przesun(0, 0, zn * .040), OB, M)
        for a in range(4): q = a * PI / 2; x, y = .405 * math.cos(q), .405 * math.sin(q); p.dodaj('gold', kwiat(.040, 10, .016), *([R('y', PI)] if zn < 0 else []), T(x, y, zn * .030), OB, M)
        for a in range(8): q = (a + .5) * PI / 4 + (.13 if a % 2 else -.13); p.dodaj('gold', lisc(.055, .010, .008), *([R('y', PI)] if zn < 0 else []), R('z', q + PI / 2 + (.5 if a % 2 else -.5)), T(.425 * math.cos(q), .425 * math.sin(q), zn * .029), OB, M)


def stojak(P):
    p = P['stojak']; p.b = []; podst = lambda w, d, r: prost(w, d, r)
    for y, h, w, d in ((-1.40, .075, 4.2, 1.0), (-1.335, .06, 4.10, .90), (-1.295, .035, 4.04, .84)): p.dodaj('black', B.extr(prost(w, d, .05), h, {'bevel': .016}).m(NAZ), T(0, y, 0))
    p.dodaj('gold', B.przeciagnij([(x, 0, z) for x, z in prost(4.115, .915, .055)] + [(4.115 / 2, 0, .915 / 2 - .055)], B.kolo(.007, 8), True), T(0, -1.303, 0))
    for x in (-1.9, 1.9):
        for z in (-.36, .36): p.dodaj('black', B.lathe([[0, 0], [.07, 0], [.085, .02], [.075, .045], [0, .045]]), T(x, -1.475, z))
    for x, g in ((-1.55, .350), (1.55, .437)):
        dol = -.747 if x < 0 else -.752  # kolebka pochwy
        ob = [(-.42, -1.28), (.40, -1.28), (.43, -1.22), (.40, -1.12), (.31, -1.02), (.30, -.90), (.345, -.80), (.40, -.69), (.425, -.60), (.405, -.565), (.37, -.575), (.33, -.65), (.26, -.725), (.18, dol), (.12, dol - .004), (.06, dol), (-.02, -.72), (-.075, -.64), (-.10, -.50), (-.085, -.30), (-.03, -.12), (.06, .00), (.17, .10), (.225, .20), (.245, .30), (.235, g + .055), (.205, g + .07), (.175, g + .035), (.125, g + .008), (.04, g), (-.04, g), (-.12, g + .02), (-.175, g + .07), (-.215, g + .10), (-.25, g + .08), (-.275, .20), (-.32, .0), (-.35, -.30), (-.36, -.70), (-.375, -1.0), (-.42, -1.15), (-.45, -1.22)]
        c = B.krzywa([(a, b, 0) for a, b in ob], True, .03)[:-1]; dz = [{'p': [(a, b) for a, b, _ in B.krzywa([(q, w, 0) for q, w in l], True, .03)[:-1]]} for l in ([(-.26, -.62), (-.19, -.70), (-.16, -.86), (-.20, -1.02), (-.28, -1.0), (-.285, -.8)], [(-.2, -.02), (-.15, .10), (-.05, .19), (-.10, .26), (-.18, .22), (-.23, .1)])]
        p.dodaj('black', B.extr([(a, b) for a, b, _ in c], .13, {'bevel': .02, 'holes': dz}), R('y', -PI / 2), T(x, 0, 0))
        p.dodaj('velvet', B.extr([(.16, g + .032), (.125, g + .013), (.04, g + .004), (-.04, g + .004), (-.12, g + .024), (-.12, g + .012), (-.04, g - .008), (.04, g - .008), (.125, g)][::-1], .10, {'bevel': .002}), R('y', -PI / 2), T(x, 0, 0))
        p.dodaj('gold', B.extr(prost(.17, .055, .012), .02, {'bevel': .004}), T(x, -1.225, .425)); p.dodaj('gold', B.extr(prost(.19, .92, .03), .014, {'bevel': .004, 'holes': [{'p': prost(.12, .80, .02)}]}).m(NAZ), T(x, -1.275, -.01))
        for z in (-.43, .41): p.dodaj('gold', nit(.02), R('x', -PI / 2), T(x, -1.27, z))
    p.dodaj('black', B.extr(prost(3.0, .15, .02), .055, {'bevel': .012}), T(0, -.86, -.30))
    for x in (-.5, .5): p.dodaj('black', B.extr([(a, b) for a, b in odsun([(q[0], q[1]) for q in B.krzywa([(-.62, .10, 0), (-.3, .055, 0), (0, .075, 0), (.3, .055, 0), (.62, .10, 0), (.62, .0, 0), (0, -.02, 0), (-.62, 0, 0)], True, .03)], 0)], .035, {'bevel': .008}), T(x * 1.42, -.98, -.30))
    p.dodaj('gold', kwiat(.075, 16, .03), T(0, -.86, -.273))


def pochwa(P):
    p = P['saya']; p.b = []; cy = lambda x: -.5985 + .0 if False else float(np.interp(x, *np.array([[-2.4, -.4472], [-1.72, -.531248], [-1.04, -.587552], [-.36, -.616112], [.32, -.616928], [1, -.59], [1.68, -.535328], [2.36, -.452912]]).T)); xs = np.linspace(-2.36, 2.36, 60); cf = np.polyfit([-2.4, -1.72, -1.04, -.36, .32, 1, 1.68, 2.36], [-.4472, -.531248, -.587552, -.616112, -.616928, -.59, -.535328, -.452912], 4); cy = lambda x: float(np.polyval(cf, x)); prz = lambda x, k=1.0, a=.178, b=.128: [(x, cy(x) + y * k, .12 + z * k) for y, z in elipsa(a, b, 2.2, 44)]
    kon = [(2.36, 1), (2.42, 1), (2.47, .985), (2.505, .93), (2.525, .82), (2.533, .6), (2.536, .3), (2.537, .02)]
    zw = lambda x: 1 - .05 * (x + 2.4) / 4.8; p.dodaj('black', loft([prz(x, zw(x)) for x in np.r_[np.linspace(-2.33, 2.36, 36)]], (0, 0))); p.dodaj('black', loft([prz(x, zw(x) * k) for x, k in kon], (0, 1)))
    kol = lambda x0, x1, k: loft([prz(x0, k * .97), prz(x0 + .004, k), prz(x1 - .004, k), prz(x1, k * .97)])
    p.dodaj('gold', kol(-2.345, -2.30, 1.055)); p.dodaj('gold', kol(2.27, 2.30, .985)); p.dodaj('gold', kol(-.99, -.965, 1.035)); p.dodaj('gold', kol(-1.56, -1.535, 1.045))
    # gardziel z rogu, z otworem na klingę
    g = loft([prz(-2.435, .96), prz(-2.428, 1.02), prz(-2.345, 1.045), prz(-2.32, 1.0)]); ot = loft([[(x, cy(-2.4) + y, .12 + z) for y, z in ((.150, 0), (.135, .036), (.03, .046), (-.150, 0), (.03, -.046), (.135, -.036))] for x in (-2.5, -2.335)]); p.dodaj('czern', wytnij(g, ot, faza=.004, seg=1))
    # kurigata i taśma sageo
    xk = -1.30; ku = B.extr([(a, b) for a, b, _ in B.krzywa([(-.13, 0, 0), (-.085, .07, 0), (0, .10, 0), (.085, .07, 0), (.13, 0, 0), (.09, -.03, 0), (-.09, -.03, 0)], True, .02)[:-1]], .10, {'bevel': .018, 'holes': [{'p': elipsa(.052, .026, 2.4, 20, 0) and [(a, b + .042) for a, b in elipsa(.052, .026, 2.4, 20)]}]}).m(R('x', PI / 2)); p.dodaj('black', ku, T(xk, cy(xk) + .0, .245))
    p.dodaj('gold', B.przeciagnij([(a, b + .042, 0) for a, b in elipsa(.054, .028, 2.4, 24)] + [(.054, .042, 0)], B.kolo(.007, 8), True).m(R('x', PI / 2)), T(xk, cy(xk) - .049, .245)); p.dodaj('gold', B.przeciagnij([(a, b + .042, 0) for a, b in elipsa(.054, .028, 2.4, 24)] + [(.054, .042, 0)], B.kolo(.007, 8), True).m(R('x', PI / 2)), T(xk, cy(xk) + .049, .245))
    tas = lambda pts: B.polacz([B.przeciagnij(B.krzywa(pts, False, .022), [(a, b * (1 + .16 * (i % 2))) for i, (a, b) in enumerate(elipsa(.034, .013, 2.6, 18))])])
    obw = lambda x, k0, k1, ph=0, nk=26, dx=.0: [(x + dx * i / nk, cy(x) + (.178 + k0) * math.cos(a), .12 + (.128 + k0) * math.sin(a)) for i in range(nk + 1) for a in [ph + (k1 - ph) * i / nk]]
    for j, x in enumerate((-1.14, -1.065)): p.dodaj('w_czerwony', loft([[(x + c, cy(x) + (.176 + h) * math.cos(a), .12 + (.126 + h) * math.sin(a)) for c, h in ((-.033, 0), (-.032, .010), (-.02, .016), (-.007, .013), (.007, .016), (.02, .013), (.032, .010), (.033, 0))] for i in range(41) for a in [i / 40 * 2 * PI]], (0, 0)))
    yk = cy(-1.2)
    p.dodaj('w_czerwony', B.przeciagnij(B.krzywa([(-1.30, yk + .13, .29), (-1.302, yk + .05, .287), (-1.30, yk - .05, .287), (-1.285, yk - .115, .30), (-1.22, yk - .13, .285), (-1.16, yk - .10, .27), (-1.12, yk - .02, .275)], False, .02), elipsa(.022, .014, 2.6, 12))); p.dodaj('w_czerwony', B.przeciagnij(B.krzywa([(-1.30, yk + .13, .29), (-1.27, yk + .155, .275), (-1.2, yk + .14, .25), (-1.14, yk + .06, .27), (-1.105, yk + .0, .278)], False, .02), elipsa(.022, .014, 2.6, 12)))
    # węzeł i wiszące końce z frędzlami
    p.dodaj('w_czerwony', B.klebek(.06, .05, .032, .16, 4), T(-1.10, yk - .015, .285))
    for k, (dx, kon2) in enumerate(((-.03, -1.10), (.05, -1.03))):
        pt = [(-1.10, yk - .02, .295), (-1.10 + dx * .7, yk - .10, .315), (-1.10 + dx * 1.5, yk - .25, .30), (-1.10 + dx * 1.3, kon2 + .06, .295), (-1.10 + dx * 1.5, kon2, .295)]; L = B.krzywa(pt, False, .012); w = B.przeciagnij(L, elipsa(.024, .009, 2.6, 12), skala=lambda t: 1 + .07 * math.sin(t * 150)); p.dodaj('w_czerwony', w); x, y, z = pt[-1]; p.dodaj('gold', B.lathe([[.012, -.022], [.026, -.02], [.027, .02], [.014, .022]]), T(x, y - .005, z))
        rr = random.Random(k)
        for i in range(11): a = i / 11 * 2 * PI; q = .013 * (1 if i % 2 else .55); p.dodaj('w_czerwony', rur([(x + q * math.cos(a), y - .015, z + q * math.sin(a)), (x + 1.4 * q * math.cos(a), y - .07, z + 1.4 * q * math.sin(a)), (x + 1.7 * q * math.cos(a) + rr.uniform(-.006, .006), y - .125 - rr.uniform(0, .012), z + 1.7 * q * math.sin(a))], .0042, .03))


def wnetrze(P):
    r = random.Random(8)
    # trzpień: kuta stal z patyną, skośne ślady pilnika, wybity podpis, otwór na kołek
    p = P['nakago']; p.b = []; ob = [(-.725, .0), (-.715, -.045), (-.68, -.078), (-.60, -.090), (1.02, -.118), (1.10, -.135), (1.10, .088), (1.02, .085), (-.55, .092), (-.66, .078), (-.71, .045)]
    ob = [(a, b) for a, b in ob]; p.dodaj('stbraz', B.extr(B._lagodnie(ob, .03), .062, {'bevel': .009, 'holes': [{'c': [.28, .01, .058]}, {'c': [-.47, 0, .03]}]}))
    p.dodaj('steel', loft([[(x, y0 + y, z) for y, z in ((h, 0), (h - .015, t), (h * .3, t * 1.1), (-h, 0), (h * .3, -t * 1.1), (h - .015, -t))] for x, y0, h, t in ((1.06, -.024, .114, .028), (1.10, -.026, .122, .030), (1.29, -.050, .125, .030))]))
    il = B.polacz([B.box(.0045, .17, .004, .001).obroc('z', -.55).przesun(-.60 + i * .0225, -.004 - .000 * i, z) for i in range(73) for z in (.0305, -.0305) if abs(-.60 + i * .0225 - .28) > .115 and not (-.40 < -.60 + i * .0225 < .16)]); p.dodaj('stbraz', il)
    znaki = [[(-.5, .8, .5, .8), (0, 1, 0, -.9), (-.8, .2, .8, .2), (-.6, -.3, .6, -.3), (0, .2, -.7, -1), (0, .2, .7, -1)], [(-.8, .8, .8, .8), (-.7, .8, -.7, -.9), (.7, .8, .7, -.9), (-.7, 0, .7, 0), (-.7, -.8, .7, -.8), (0, .8, 0, -.8)], [(-.2, 1, -.8, .1), (-.5, .4, -.5, -1), (0, .7, .9, .7), (.4, .7, .4, -.9), (0, 0, .85, 0), (0, -.9, .9, -.9)], [(-.8, .7, .8, .7), (0, 1, 0, .3), (-.5, .3, .5, .3), (-.5, .3, -.6, -.9), (.5, .3, .7, -.9), (-.3, -.2, .3, -.2), (-.3, -.6, .3, -.6)], [(-.7, .8, .1, .5), (-.3, .6, -.6, -.9), (.2, .9, .2, -.4)]]
    for i, zn in enumerate(znaki):
        for x0, y0, x1, y1 in zn:
            a, b = np.array([x0, y0]) * .036, np.array([x1, y1]) * .036; d = b - a; l = np.hypot(*d); q = B.Siatka([(-l / 2, 0, 0), (-l / 2 + .006, .0045, 0), (l / 2, .0018, 0), (l / 2, -.0018, 0), (-l / 2 + .006, -.0045, 0)], [(4, 3, 2, 1, 0)]).obroc('z', math.atan2(d[1], d[0])).przesun((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0); p.dodaj('czern', q, R('z', PI / 2), T(-.34 + i * .115, 0, .0315))
    # habaki: klin z rowkami "kocich pazurów"
    p = P['habaki']; p.b = []; prz = lambda x, k, t: [(x, y * k - .015, z * t) for y, z in ((.176, 0), (.166, .5), (.155, .78), (.03, 1), (-.10, .72), (-.158, .34), (-.172, .10), (-.172, -.10), (-.158, -.34), (-.10, -.72), (.03, -1), (.155, -.78), (.166, -.5))]
    p.dodaj('gold', wytnij(loft([prz(-.10, 1, .080), prz(.085, .96, .063), prz(.098, .94, .056), prz(.10, .92, .05)]), loft([[(x, .5 * 0 + y - .012, z) for y, z in ((.150, 0), (.135, .034), (.04, .042), (-.150, 0), (.04, -.042), (.135, -.034))] for x in (-.2, .2)]), faza=.004, seg=1))
    for zn in (1, -1): p.dodaj('gold', B.polacz([B.box(.0055, .135, .006, .002).obroc('z', -.62).przesun(-.065 + i * .0135, .050, 0) for i in range(10)]), R('x', -.0), R('y', .092), T(0, 0, .072), *([R('y', PI)] if zn < 0 else [])); 
    p.dodaj('gold', B.przeciagnij([(-.096, y, z) for _, y, z in prz(0, 1.01, .081) + prz(0, 1.01, .081)[:1]], B.kolo(.006, 6), True))
    # seppa: owalne podkładki z karbowanym brzegiem
    p = P['seppa']; p.b = []; n = 96
    for x, mt, k in ((-.045, 'copper', 1), (0, 'gold', .965), (.045, 'copper', 1)): e = [(z * q, y * q) for i, (y, z) in enumerate(elipsa(.22, .11, 2.3, n)) for q in [k * (1 - .018 * (i % 2))]]; p.dodaj(mt, B.extr(e, .02, {'bevel': .004, 'holes': [{'p': prost(.078, .27, .02)}]}), R('y', PI / 2), T(x, 0, 0))
    # fuchi: owalny kołnierz z denkiem i szczeliną na trzpień
    p = P['fuchi']; p.b = []; e = [(z, y) for y, z in elipsa(.21, .12, 2.4, 64)]; w = [(z, y) for y, z in elipsa(.188, .100, 2.4, 40)]
    p.dodaj('iron', B.extr(e, .16, {'bevel': .012, 'holes': [{'p': w}]}), R('y', PI / 2)); p.dodaj('copper', B.extr([(z, y) for y, z in elipsa(.190, .102, 2.4, 40)], .014, {'bevel': .002, 'holes': [{'p': prost(.085, .24, .02)}]}), R('y', PI / 2), T(.066, 0, 0))
    for x in (-.07, .07): p.dodaj('gold', B.przeciagnij([(x, y * 1.01, z * 1.01) for z, y in e + e[:1]], B.kolo(.006, 6), True))
    for y, k in ((-.10, .024), (.02, .032), (.12, .022)): p.dodaj('gold', kwiat(k, 9, .016), T(0, y, .119 - abs(y) * .10 * (1 if abs(y) > .05 else 0)))
    for y, x, a in ((-.045, .02, 1.1), (.075, -.025, 2.0), (-.02, -.045, .4)): p.dodaj('gold', lisc(.06, .009, .008), R('z', a), T(x, y, .1185))
    # kołek z bambusa: włókna i gładkie, zeszlifowane końce
    p = P['mekugi']; p.usun('rope'); n = 40; s = []
    for z, r0 in ((-.13, .044), (-.126, .049), (.122, .0585), (.13, .052)): s.append([(r0 * q * math.cos(a), r0 * q * math.sin(a), z) for j in range(n) for a in [j / n * 2 * PI] for q in [1 - .035 * (j % 2) - .03 * (j % 5 == 0)]])
    p.dodaj('rope', loft(s)); p.dodaj('oak', B.polacz([B.cyl(.0032, .003, None, 6).m(NAZ).przesun(.043 * math.sqrt(u) * math.cos(i * 2.4), .043 * math.sqrt(u) * math.sin(i * 2.4), .1308) for i in range(38) for u in [(i + .5) / 38]]))
    # próbka skóry płaszczki
    p = P['same']; p.b = []; p.dodaj('cream', loft([[(x, y * (1 - .04 * abs(math.sin(x * 9))), z - .02 + .010 * math.cos(y / .06 * 1.2) + .012 * (x / .25) ** 2) for y, z in prost(.12, .034, .012, 3)] for x in np.linspace(-.25, .25, 26)])); o = []
    while len(o) < 330:
        x, y = r.uniform(-.24, .24), r.uniform(-.05, .05); q = .010 if abs(y) < .016 and r.random() < .5 else .0062
        if all((x - a) ** 2 + (y - b) ** 2 > ((q + c) * .92) ** 2 for a, b, c in o): o.append((x, y, q))
        elif r.random() < .02: break
    for q in (.010, .0062): p.dodaj('white', ziarna([((x, y, -.003 + .010 * math.cos(y / .06 * 1.2) + .012 * (x / .25) ** 2), (0, y * 3, 1)) for x, y, c in o if c == q], q * .92, q * 1.05, r))
    # menuki: chryzantema na trzpieniu
    p = P['menuki']; p.usun('gold'); p.usun('czern'); p.dodaj('gold', kwiat(.088, 16, .045), T(0, 0, .085)); p.dodaj('gold', B.lathe([[.0, 0], [.074, 0], [.08, .006], [.074, .014], [0, .014]]).m(NAZ), T(0, 0, .076))
    # wewnętrzny kapturek
    p = P['kashira']; p.b = []; s = [[(x, y * k, z * k) for y, z in elipsa(.18, .10, 2.4, 52)] for x, k in ((.07, .97), (.066, 1), (-.02, 1), (-.05, .96), (-.064, .86), (-.07, .7))]; p.dodaj('iron', wytnij(loft(s), loft([[(x, y, z) for y, z in elipsa(.158, .080, 2.4, 40)] for x in (-.035, .2)]), faza=.003, seg=1)); p.dodaj('gold', B.przeciagnij([(.060, y * 1.012, z * 1.012) for y, z in elipsa(.18, .10, 2.4, 60)] + [(.060, .18 * 1.012, 0)], B.kolo(.006, 6), True))
    p.dodaj('gold', B.lathe([[.026, -.012], [.05, -.008], [.054, .004], [.044, .014], [.030, .010], [.026, -.012]]).m(NAZ), T(0, 0, .098)); p.dodaj('czern', B.cyl(.028, .01).m(NAZ), T(0, 0, .098))
    for s in (1, -1): p.dodaj('gold', lisc(.08, .012, .010), R('z', s * .5 + PI / 2), T(0, s * .10, .0925 if True else 0), )
    # rząd bambusowych szpilek na dnie
    p = P['gniazdo']; n = [q[1].v.mean(0) for q in p.b]; p.b = []
    for q in n: p.dodaj('rope', polkula(.016, .010), T(q[0], q[1] * 1.02, -.026))


def popraw(P): klinga(P); rekojesc(P); tsuba(P); stojak(P); pochwa(P); wnetrze(P)
