"""Ozdoby do kupienia. Stojące: środek podstawy w zerze. Wiszące na ścianie: ściana w z=0, przód na +z, środek w zerze"""
from narzedzia_wspolne import *


# ---------------------------------------------------------------- paproć
def _listek(m, k, a, d, n, dl, sz, zag):
    """Listek pierwszego rzędu: od a w kierunku d, normalna n; dwustronny, złożony wzdłuż nerwu"""
    b = np.cross(n, d); t = np.array([0, .3, .68, 1]); w = np.array([.55, 1, .72, 0]) * sz; P = [a + d * dl * q + n * zag * dl * (q - 1.5 * q * q) for q in t]; v = []
    for p, q in zip(P[:3], w[:3]): v += [p - b * q + n * q * .35, p, p + b * q + n * q * .35]
    v.append(P[3]); f = [(0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 7, 6), (4, 5, 8, 7), (6, 7, 9), (7, 8, 9)]; o = [x - n * .006 for x in v]
    m.setdefault(k, []).append((np.array(v + o), f + [tuple(i + 10 for i in reversed(q)) for q in f], np.array([n] * 10 + [-n] * 10)))


def _zbierz(M, G):
    for k, l in G.items():
        v, f, n, c = [], [], [], 0
        for a, b, q in l: v.append(a); f += [tuple(i + c for i in x) for x in b]; n.append(q); c += len(a)
        s = S(np.concatenate(v), f, None, 180); s.n = np.concatenate(n); M.d(k, s)


def paproc():
    rng = np.random.default_rng(21); m = Model(); G = {}
    m.d('clay', lathe([[0, .1], [.92, .1], [.95, .14], [1.06, .16], [1.08, .12], [.98, .02], [.9, 0], [0, 0]][::-1], 44)); g = lathe([[0, .1], [.68, .1], [.72, .13], [.93, 1.28], [1.0, 1.29], [1.02, 1.32], [1.05, 1.62], [1.02, 1.66], [.95, 1.66], [.93, 1.6], [.91, 1.45], [0, 1.45]], 44); m.d('clay', S(g.v, g.f, None, 35))
    z = lathe([[0, .0]] + [[r, .0] for r in (.2, .4, .6, .8, .925)], 30, 0); v = z.v.copy(); v[:, 1] = 1.5 + .13 * B.szum(v, 5) + .05 * B.szum(v, 16) - .05 * np.hypot(v[:, 0], v[:, 2]); q = S(v, z.f, None, 60); m.d('coffee', S(q.v, [x[::-1] for x in q.f] if q.v[q.f[0][1]][0] * q.v[q.f[0][2]][2] - q.v[q.f[0][1]][2] * q.v[q.f[0][2]][0] > 0 else q.f, None, 60))
    for i in range(22): a, r = rng.random() * PI2, .8 * math.sqrt(rng.random()); m.d('coffee', kulka(.03 + .03 * rng.random(), .025, .035, 1), T(r * math.cos(a), 1.56, r * math.sin(a)))
    N = 33
    for i in range(N):
        t = i / N; a = i * 2.39996 + rng.normal(0, .15); mlody = t > .72; dl = (3.1 + .7 * rng.random()) * (.55 if t > .86 else .78 if mlody else 1); wz = (1.0 - .62 * (1 - t) + rng.normal(0, .06)); suchy = i in (2, 7); e = np.array([math.cos(a), 0, math.sin(a)]); st = np.array([.16 * math.cos(a), 1.5, .16 * math.sin(a)]); P = [st]; kat = min(1.45, wz * 1.35); K_ = 22
        for j in range(K_): u = j / K_; q = kat - (1.75 if not mlody else 1.2) * u ** 1.35 - (.5 * u if suchy else 0); P.append(P[-1] + (e * math.cos(q) + np.array([0, math.sin(q), 0])) * dl / K_)
        P = np.array(P); bok = np.array([-e[2], 0, e[0]]); P += np.outer(np.linspace(0, 1, len(P)) ** 2, bok) * rng.normal(0, .3); P[:, 1] = np.maximum(P[:, 1], .12 + .2 * rng.random()); kol = 'n_lisc_suchy' if suchy else 'n_lisc_jasny' if mlody or rng.random() < .16 else 'n_lisc'; L = krzywa(P, krok=.12); T_ = np.gradient(L, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]
        g = przeciagnij(L[::2] if len(L) % 2 else np.vstack([L[::2], L[-1:]]), kolo(1, 4), False, lambda u: .026 - .02 * u); m.d('n_lisc_suchy' if t < .5 else 'n_lisc_jasny', S(g.v, g.f, None, 80)); n0 = len(L); par = 24 if not mlody else 20; s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
        for j in range(par):
            u = .13 + .86 * j / (par - 1); x = u * s_[-1]; p = np.array([np.interp(x, s_, L[:, c]) for c in range(3)]); d = np.array([np.interp(x, s_, T_[:, c]) for c in range(3)]); d /= np.linalg.norm(d); b = np.cross(d, [0, 1, 0]); b = b / (np.linalg.norm(b) + 1e-9); n = np.cross(b, d); w = math.sin(min(1, u * 1.25 + .1) * math.pi * .5) if u < .5 else (1 - ((u - .5) / .52) ** 1.7); w = max(.1, w) * (.56 if not mlody else .42)
            for s in (-1, 1):
                if rng.random() < (.25 if suchy else .02): continue
                q = b * s * .95 + d * (.32 + .5 * u) + n * rng.normal(.02, .1) + np.array([0, -.18 * (1 - t), 0]); q /= np.linalg.norm(q); nn = n - q * (n @ q); nn /= np.linalg.norm(nn); kk = kol if rng.random() > .035 or mlody else 'n_lisc_suchy'; _listek(G, kk, p, q, nn, w * (.9 + .2 * rng.random()), .055 * (.7 + .5 * w), .25 + .15 * rng.random() + (.4 if suchy else 0))
    for i in range(4):  # młode pastorały
        a = i * 1.7 + .4; h = .5 + .25 * rng.random(); c = np.array([.12 * math.cos(a), 1.5, .12 * math.sin(a)]); e = np.array([math.cos(a), 0, math.sin(a)]); P = [c, c + [0, h * .5, 0] + e * .03, c + [0, h, 0] + e * .1] + [c + [0, h, 0] + e * (.1 + .1) + e * (.1 * (1 - k / 16)) * -math.cos(k * .8) + np.array([0, 1, 0]) * (.1 * (1 - k / 16)) * math.sin(k * .8) for k in range(1, 15)]; g = przeciagnij(krzywa(P, krok=.045), kolo(.024, 5)); m.d('n_lisc_jasny', S(g.v, g.f, None, 80))
    _zbierz(m, G); return m


# ---------------------------------------------------------------- neon „Skup”
def makatka():
    m = Model(); r = .052; Z = .62
    L = {'S': ([(1.0, 1.52), (.86, 1.75), (.5, 1.86), (.14, 1.72), (.06, 1.4), (.24, 1.12), (.6, .92), (.88, .66), (.84, .28), (.5, .05), (.14, .12), (-.02, .4)], 0),
         'k': ([(0, 1.86), (.0, 1.2), (.0, .5), (.02, .06), (.06, .3), (.24, .56), (.52, .86), (.7, 1.06), (.72, 1.16), (.6, 1.12), (.4, .86), (.34, .66), (.46, .5), (.62, .2), (.78, .05), (.98, .1)], 1.32),
         'u': ([(0, 1.1), (0, .7), (.02, .3), (.2, .06), (.48, .1), (.68, .4), (.72, .8), (.72, 1.1), (.73, 1.12), (.74, .8), (.75, .3), (.88, .07), (1.06, .14)], 2.52),
         'p': ([(0, 1.1), (0, .4), (0, -.3), (0, -.72), (.02, -.74), (.06, -.4), (.05, .3), (.06, .72), (.24, 1.02), (.56, 1.1), (.84, .86), (.88, .5), (.68, .14), (.38, .04), (.16, .16)], 3.8)}
    x0, y0 = -2.36, -.62; konce = []
    for k, (P, dx) in L.items():
        q = [(x + dx + x0, y + y0, Z) for x, y in P]; a, b = np.array(q[0]), np.array(q[-1]); da, db = a - np.array(q[1]), b - np.array(q[-2]); da, db = da / np.linalg.norm(da), db / np.linalg.norm(db)
        pp = [a + da * .1 + [0, 0, -.34], a + da * .11 + [0, 0, -.12], *map(np.array, q), b + db * .11 + [0, 0, -.12], b + db * .1 + [0, 0, -.34]]; C = krzywa(pp, krok=.085); g = przeciagnij(C, kolo(r, 9)); g = S(g.v, g.f, None, 80); g.mf = ['czern' if z < Z - .1 else 'glowM' for z in srodki(g)[:, 2]]; m.d('glowM', g); konce += [pp[0], pp[-1]]
        for i in (len(q) // 4, len(q) * 2 // 3):  # szklane podpórki z drucianą opaską
            p = np.array(q[i]); m.d('glass', cyl(.03, .5, None, 8), R('x', 90), T(p[0], p[1], Z - .3)); m.d('glass', lathe([[.0, 0], [.07, 0], [.07, .03], [.03, .06], [0, .06]], 12), R('x', 90), T(p[0], p[1], .05)); m.d('copper', pierscien(r + .006, .007), R('y', 90), T(*p))
    for p in konce: m.d('czern', lathe([[0, -.02], [.075, -.02], [.075, .2], [.055, .26], [0, .26]], 14), R('x', -90), R('y', 180), T(p[0], p[1], Z - .5)); m.d('nickel', cyl(.03, .05, None, 10), R('x', 90), T(p[0], p[1], Z - .2))
    # obwódka z niebieskiej rurki
    w, h, c = 3.05, 1.55, .35; O = [(-w + .5, -h), (0, -h), (w - c, -h)] + luk((w - c, -h + c), c, -90, 0, 4)[1:] + [(w, 0), (w, h - c)] + luk((w - c, h - c), c, 0, 90, 4)[1:] + [(0, h), (-w + c, h)] + luk((-w + c, h - c), c, 90, 180, 4)[1:] + [(-w, 0), (-w, -h + c)] + luk((-w + c, -h + c), c, 180, 235, 3)[1:]; P = [(O[0][0], O[0][1], Z - .4)] + [(x, y, Z - .08) for x, y in O] + [(O[-1][0] + .02, O[-1][1], Z - .4)]; g = przeciagnij(krzywa(P, krok=.13), kolo(.042, 8)); g = S(g.v, g.f, None, 80); g.mf = ['czern' if z < Z - .17 else 'glowC' for z in srodki(g)[:, 2]]; m.d('glowC', g)
    for x, y in ((-1.4, h), (1.4, h), (-1.2, -h), (1.4, -h), (w, .1), (-w, .3)): m.d('glass', cyl(.026, .42, None, 8), R('x', 90), T(x, y, Z - .32)); m.d('copper', pierscien(.048, .006), R('y', 90) if abs(y) > 1 else R('x', 90), T(x, y, Z - .08))
    # stelaż: spawany kątownik i poprzeczki
    pr = [(-.05, -.05), (.05, -.05), (.05, .05), (-.05, .05)]
    for y in (-h, h): m.d('czern', otarte(box(2 * w + .3, .12, .1, .001), 'czern', 'iron', .012, .16, z=y), T(0, y, .06))
    for x in (-w - .1, w + .1): m.d('czern', otarte(box(.1, 2 * h + .12, .1, .001), 'czern', 'iron', .012, .16, z=x), T(x, 0, .06))
    for y in (-.75, 0, .75): m.d('czern', box(2 * w + .2, .07, .05, .01), T(0, y, .035))
    for x in (-w - .05, w + .05):
        for y in (-h, h): m.d('iron', spaw([(x - .06, y - .05 * np.sign(y), .115), (x + .06, y - .05 * np.sign(y), .115)], .02, .9))
    # transformator, przewody wysokiego napięcia i zasilanie
    t = Model().d('blacha', otarte(box(1.5, .5, .42, .001), 'blacha', 'stmos', .02, .2)).d('czern', box(1.62, .06, .36, .012), T(0, -.27, 0)); 
    for i in range(9): t.d('czern', box(.05, .3, .012, .003), T(-.4 + i * .1, .02, .213))
    for x in (-.68, .68):
        for y in (-.17, .17): t.wez(sruba(.035, 'krzyz'), R('x', 90), T(x, y, .21))
        t.d('ceramic', lathe([[0, 0], [.07, 0], [.075, .03], [.05, .05], [.07, .08], [.05, .1], [.06, .13], [.03, .16], [0, .16]], 16), R('z', -90 * np.sign(x)), T(x + .07 * np.sign(x), .06, .05))
    t.d('w_żółty', extr([(-.1, -.08), (.1, -.08), (0, .1)], .008, {'bevel': .001}), T(.54, .02, .213)).d('czern', extr([(-.015, .055), (.02, .055), (.005, .01), (.025, .01), (-.015, -.055), (-.002, -.005), (-.025, -.005)], .006, {'bevel': .001}), T(.54, .0, .22)).d('papier', box(.24, .2, .006, .001), T(-.54, .02, .213)).d('czern', napis('5 kV', .06, .003), T(-.54, .06, .217)).d('czern', napis('30 mA', .04, .003), T(-.54, -.02, .217)); m.wez(t, T(0, -h + .36, .24)); Y = -h + .42
    q = sorted(konce, key=lambda p: p[0]); a, b = q[0], q[-1]; m.d('red', przewod([(-.9, Y, .28), (-1.3, Y + .02, .2), (a[0] + .3, a[1] - .5, .12), (a[0], a[1], .13)], .028, .12, 7)); m.d('red', przewod([(.9, Y, .28), (1.4, Y - .05, .2), (b[0] + .5, b[1] - .3, .12), (b[0], b[1], .13)], .028, .12, 7))
    for i in range(1, len(q) - 2, 2): c, d = q[i], q[i + 1]; m.d('czern', przewod([(c[0], c[1], .13), ((c[0] + d[0]) / 2, (c[1] + d[1]) / 2 - .16, .1), (d[0], d[1], .13)], .024, .1, 7))
    m.d('rubber', przewod([(-.5, -h + .1, .2), (-.6, -h - .3, .2), (-.35, -h - .8, .12), (-.5, -h - 1.4, .05), (-.45, -h - 2.0, .05)], .035, .12, 8)); m.d('czern', box(.16, .3, .1, .03), T(-.36, -h - .82, .13)); m.d('red', box(.07, .1, .03, .01), R('x', 8), T(-.36, -h - .8, .185))
    for x in (-2.2, 2.2):  # łańcuszki
        for i in range(8): g = gnij(pierscien(.05, .012, 10), lambda X, Y_, Z_: (X * .75, Y_ * 1.5, Z_)); m.d('nickel', g, R('y', 90 * (i % 2)), T(x, h + .13 + i * .115, .06))
    return m


# ---------------------------------------------------------------- sznur żarówek
def lampki():
    m = Model(); X = np.linspace(-12, 12, 5); y = lambda x: -(1.55 + .25 * math.sin(x * 1.3)) * (1 - ((x - (X[int(min(3, (x + 12) // 6))] + 3)) / 3) ** 2); xs = np.linspace(-12, 12, 170); P = np.array([(x, y(x), .35 + .04 * math.sin(x * 2.1)) for x in xs])
    for s in (0, math.pi): Q = P + np.array([[0, .026 * math.cos(i * 1.1 + s), .026 * math.sin(i * 1.1 + s)] for i in range(len(P))]); g = przeciagnij(Q, kolo(.026, 5)); m.d('rubber', S(g.v, g.f, None, 80))
    for x in X: m.d('brass', przewod([(x, .16, 0), (x, .16, .24), (x, .08, .4), (x, -.05, .42), (x, -.07, .32), (x, .0, .27)], .022, .05, 7)); m.d('brass', lathe([[0, 0], [.08, 0], [.07, .02], [0, .03]], 14), R('x', 90), T(x, .16, 0))
    zar = lathe([[.1, .0], [.115, -.06], [.17, -.18], [.24, -.33], [.262, -.45], [.24, -.58], [.16, -.68], [.05, -.72], [0, -.725]][::-1], 22, .05); zar = S(zar.v, zar.f, None, 80); opr = Model().d('bakelit', lathe([[0, .3], [.07, .3], [.1, .26], [.145, .22], [.15, .02], [.16, 0], [.16, -.05], [0, -.05]][::-1], 18, .012)).d('brass', lathe([[0, .012], [.125, .012], [.125, -.075], [.115, -.09], [0, -.09]][::-1], 16)).d('bakelit', pierscien(.151, .009, 18), R('x', 90), T(0, .13, 0)); drut = [(-.05, -.2, 0)] + [(.1 * math.sin(i * math.pi / 4 + .3) * (1 if i % 2 else .82), -.5 if i % 2 else -.24, .1 * math.cos(i * math.pi / 4 + .3) * (1 if i % 2 else .82)) for i in range(1, 9)] + [(.05, -.2, 0)]
    for i in range(12):
        x = -11 + i * 2; h = y(x) - .05; zla = i == 7; k = Model().wez(opr, T(0, .02, 0)).d('glass', zar, T(0, -.06, 0)).d('glass', lathe([[0, -.06], [.035, -.06], [.02, -.18], [.028, -.2], [0, -.21]][::-1], 10), T(0, 0, 0))
        if zla: k.d('carbon', przewod(drut[:4], .006, .06, 4)).d('carbon', przewod(drut[-3:], .006, .06, 4)); g = S(zar.v * [.985, 1, .985], [f for f, c in zip(zar.f, srodki(zar)) if c[1] > -.24 + .12 * B.szum(c[None], 8)[0]], None, 80); k.d('carbon', g, T(0, -.055, 0)); k.d('carbon', S(g.v * [.97, 1, .97], [f[::-1] for f in g.f], None, 80), T(0, -.055, 0))
        else: k.d('glow', przewod(drut, .0085, .05, 5)); [k.d('nickel', cyl(.005, .16, None, 5), T(s * .05, -.14, 0)) for s in (-1, 1)]
        m.wez(k, R('z', 5 * math.sin(i * 2.7)), R('x', 6 * math.cos(i * 1.9)), T(x, h - .28, .35))
    m.d('czern', box(.22, .36, .16, .05), T(12.0, -.35, .2)); m.d('rubber', przewod([(12, 0, .35), (12.05, -.2, .25), (12, -.4, .2)], .03)); m.d('rubber', przewod([(12, -.5, .2), (12.1, -1.2, .1), (11.95, -2.2, .06), (12.0, -3.2, .06)], .032, .15, 6)); return m


# ---------------------------------------------------------------- plakat w ramie
def plakat():
    m = Model(); w, h = 2.4, 3.2; pr = [(0, 0), (.36, 0), (.36, .12), (.33, .2), (.26, .235), (.19, .2), (.15, .16), (.08, .15), (.04, .19), (0, .19)]; pr = B._lagodnie(pr, .02)  # profil listwy: x na zewnątrz, y do przodu
    A = [(-w, -h), (w, -h), (w, h), (-w, h)]; n = len(pr)
    for i in range(4):
        a, b = np.array(A[i], float), np.array(A[(i + 1) % 4], float); sa, sb = np.sign(a), np.sign(b); v = [(*(a + sa * (x - .06)), y) for x, y in pr] + [(*(b + sb * (x - .06)), y) for x, y in pr]; f = [(j, j + n, (j + 1) % n + n, (j + 1) % n) for j in range(n)] + [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]; g = napraw(Siatka_(v, f)); m.d('walnut', S(g.v, g.f, None, 28))
        z = napraw(Siatka_([(*(a + sa * (x - .06)), y) for x, y in ((-.02, .1), (.05, .1), (.05, .2), (.02, .205), (-.02, .19))] + [(*(b + sb * (x - .06)), y) for x, y in ((-.02, .1), (.05, .1), (.05, .2), (.02, .205), (-.02, .19))], [(j, j + 5, (j + 1) % 5 + 5, (j + 1) % 5) for j in range(5)] + [tuple(range(5)), tuple(reversed(range(5, 10)))])); m.d('gold', S(z.v, z.f, None, 28))
    N, M_ = 12, 16; v, uv = [], []
    for j in range(M_ + 1):
        for i in range(N + 1): x, y = (i / N * 2 - 1) * (w - .04), (j / M_ * 2 - 1) * (h - .04); v.append((x, y, .07 + .018 * math.sin(x * 1.7 + y * .8) * math.sin(y * 1.1))); uv.append((i / N, j / M_))
    f = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(M_) for i in range(N)]; m.d('plakat', S(v, f, [tuple(uv[k] for k in q) for q in f], 80)); m.d('oak', box(2 * w + .3, 2 * h + .3, .03, .005), T(0, 0, .02))
    m.d('steel', przewod([(-1.6, h * .8, .02), (-.7, h + .5, .03), (0, h + .95, .05), (.7, h + .5, .03), (1.6, h * .8, .02)], .012, .2, 5)); m.d('iron', lathe([[0, -.02], [.02, -.02], [.02, .1], [.055, .11], [.05, .13], [0, .135]], 12), R('x', 90), T(0, h + .97, 0)); return m


def Siatka_(v, f): return B.Siatka(v, f)


# ---------------------------------------------------------------- gramofon z tubą
def gramofon():
    m = Model(); W_ = 3.7; H = 1.45; g = Model()
    m.d('oak', box(W_ - .3, H - .5, W_ - .3, .02), T(0, H / 2 + .05, 0)); 
    def listwa(y, pr, r0):
        v, n = [], len(pr)
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v += [(sx * (r0 + x), y + q, sz * (r0 + x)) for x, q in pr]
        f = [(i * n + j, ((i + 1) % 4) * n + j, ((i + 1) % 4) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(4) for j in range(n)]; s = napraw(B.Siatka(v, f)); return S(s.v, s.f, None, 28)
    m.d('walnut', listwa(.0, B._lagodnie([(-.2, .06), (.2, .06), (.2, .16), (.15, .2), (.14, .26), (.08, .3), (.03, .38), (-.2, .38)], .025), W_ / 2 - .15)); m.d('walnut', listwa(H - .42, B._lagodnie([(-.2, .0), (.02, .0), (.06, .06), (.06, .1), (.13, .16), (.14, .24), (.17, .28), (.17, .36), (.12, .4), (-.2, .4)], .025), W_ / 2 - .15)); m.d('oak', box(W_ - .12, .1, W_ - .12, .02), T(0, H - .03, 0))
    for sx in (-1, 1):
        for sz in (-1, 1): m.d('walnut', lathe([[0, 0], [.16, 0], [.2, .04], [.17, .1], [0, .1]], 18), T(sx * 1.6, 0, sz * 1.6)); m.d('walnut', lathe([[0, .36], [.1, .36], [.12, .4], [.09, .46], [.1, .7], [.09, .94], [.12, 1.0], [.1, 1.04], [0, 1.04]], 14), T(sx * (W_ / 2 - .16), 0, sz * (W_ / 2 - .16)))
    for a in (0, 90, 270): m.d('walnut', extr([(-1.35, -.24), (1.35, -.24), (1.35, .24), (-1.35, .24)], .05, {'bevel': .02, 'holes': [{'p': [(-1.27, -.16), (1.27, -.16), (1.27, .16), (-1.27, .16)]}]}), T(0, .7, W_ / 2 - .15), R('y', a))
    m.d('brass', extr(B._lagodnie([(-.5, -.12), (.5, -.12), (.56, 0), (.5, .12), (-.5, .12), (-.56, 0)], .03), .02, {'bevel': .005}), T(0, .7, W_ / 2 - .14)); m.d('czern', napis('ORFEON', .11, .005), T(0, .7, W_ / 2 - .131)); y = H + .02
    # talerz, płyta, etykieta
    m.d('nickel', lathe([[0, 0], [1.42, 0], [1.46, .02], [1.46, .1], [1.44, .12], [0, .12]], 56), T(-.05, y + .05, .1)); m.d('w_zielony', lathe([[0, 0], [1.4, 0], [1.4, .015], [0, .015]], 40, 0), T(-.05, y + .17, .1)); pr = [[0, 0], [1.33, 0], [1.345, .008], [1.33, .02]]; k = 22
    for i in range(k): q = 1.29 - i * .036 - (.02 if i % 9 == 8 else 0); pr += [[q, .017], [q - .018, .0105]]
    pr += [[.47, .018], [.46, .02], [0, .02]]; g = lathe(pr, 64, 0); m.d('czern', S(g.v, g.f, None, 8), T(-.05, y + .186, .1)); m.d('red', lathe([[0, .02], [.44, .02], [.44, .024], [0, .025]], 32, 0), T(-.05, y + .186, .1)); e = Model().d('gold', napis('TANGO', .11, .002), T(0, .2, 0)).d('gold', napis('78 obr.', .06, .002), T(0, -.2, 0)).d('gold', extr([(math.cos(t) * .41, math.sin(t) * .41) for t in np.linspace(0, PI2, 32, endpoint=False)], .002, {'bevel': .0005, 'holes': [{'c': [0, 0, .4]}]})); m.wez(e, R('x', -90), R('y', 35), T(-.05, y + .2125, .1)); m.d('nickel', lathe([[0, 0], [.04, 0], [.04, .1], [.02, .14], [0, .145]], 12), T(-.05, y + .19, .1))
    # ramię z tubą: słupek z tyłu po prawej, przegub, łabędzia szyja, membrana nad płytą
    sx, sz = 1.25, -1.35; m.d('nickel', lathe([[0, 0], [.3, 0], [.32, .03], [.2, .08], [.15, .16], [.14, .5], [.19, .54], [.19, .64], [0, .64]], 28), T(sx, y, sz)); g = przeciagnij(krzywa([(sx, y + .55, sz), (sx, y + .85, sz), (sx - .03, y + 1.0, sz + .22), (sx - .12, y + 1.0, sz + .7), (sx - .25, y + .92, sz + 1.2), (sx - .32, y + .7, sz + 1.55), (sx - .34, y + .5, sz + 1.66)], krok=.08), kolo(1, 16), False, lambda t: .13 - .045 * t); m.d('nickel', S(g.v, g.f, None, 60))
    b = Model().d('nickel', lathe([[0, -.07], [.27, -.07], [.3, -.05], [.3, .05], [.27, .07], [.24, .06], [.23, .035], [0, .035]], 36)).d('mika', cyl(.23, .01), T(0, .04, 0)).d('brass', cyl(.05, .03), T(0, .055, 0)).d('steel', przewod([(0, .075, 0), (0, .09, -.15), (0, .07, -.3), (0, .03, -.4)], .014, .05, 6)).d('nickel', cyl(.03, .12), R('x', 90), T(0, .03, -.38)).d('steel', lathe([[0, 0], [.008, .02], [.012, .16], [0, .16]], 8), R('x', 90), T(0, .02, -.56)).d('nickel', cyl(.085, .16), T(0, -.13, 0))
    for i in range(3): b.wez(sruba(.025, 'plaska', 'brass'), T(.265, .058, 0), R('y', i * 120 + 60))
    m.wez(b, R('x', 72), R('z', 0), R('y', 25), T(sx - .32, y + .57, sz + 1.72))
    # tuba: klapy jak płatki, zawinięty brzeg
    C = krzywa([(sx, y + .62, sz), (sx + .03, y + 1.3, sz - .3), (sx + .02, y + 2.1, sz - .45), (sx - .1, y + 2.9, sz - .2), (sx - .35, y + 3.5, sz + .45), (sx - .62, y + 3.95, sz + 1.25), (sx - .75, y + 4.12, sz + 1.65)], krok=.17); n = len(C); Dg = np.gradient(C, axis=0); Dg /= np.linalg.norm(Dg, axis=1)[:, None]; K_ = 80; w = 8; v = []; up = np.array([0, 0, 1.0]); 
    for wew in (0, 1):
        for i in range(n):
            t = i / (n - 1); d = Dg[i]; q = up - d * (up @ d); q /= np.linalg.norm(q); p = np.cross(d, q); r0 = .15 + .32 * t ** 1.4 + 1.55 * max(0, (t - .42) / .58) ** 2.6
            for j in range(K_): a = j / K_ * PI2; c = abs(math.sin(a * w / 2)); pl = 1 + max(0, t - .25) * (.13 * c - .06); cof = -.16 * max(0, (t - .86) / .14) * (1 - c) ** 2; rr = r0 * pl - (.022 if wew else 0); v.append(C[i] + (p * math.cos(a) + q * math.sin(a)) * rr + d * cof)
    f = []
    for i in range(n - 1):
        for j in range(K_): k = (j + 1) % K_; f.append((i * K_ + j, i * K_ + k, (i + 1) * K_ + k, (i + 1) * K_ + j)); o = n * K_; f.append((o + i * K_ + j, o + (i + 1) * K_ + j, o + (i + 1) * K_ + k, o + i * K_ + k))
    e0 = (n - 1) * K_; f += [(e0 + j, e0 + (j + 1) % K_, e0 + n * K_ + (j + 1) % K_, e0 + n * K_ + j) for j in range(K_)]; vv = np.array(v); s = S(vv, f, None, 26); s.mf = ['brass'] * len(f); m.d('brass', s); br = vv[e0:e0 + K_]; g = przeciagnij(np.vstack([br, br[:1]]), kolo(.034, 7), True); m.d('brass', S(g.v, g.f, None, 80))
    for j in range(w):  # szwy między płatkami od zewnątrz
        q = [vv[i * K_ + j * K_ // w] for i in range(n // 3, n)]; g = przeciagnij(np.array(q), kolo(.016, 5)); m.d('copper', S(g.v, g.f, None, 80))
    i = n // 3; m.d('nickel', lathe([[0, -.06], [.31, -.06], [.33, -.03], [.33, .03], [.31, .06], [0, .06]], 28).skaluj(.72, 1, .72), wzdluz(C[1], C[2])); m.d('nickel', przewod([(1.3, y - .1, -W_ / 2 + .02), (1.32, y + .9, -W_ / 2 - .12), tuple(C[4] + [0, 0, -.2])], .05, .1, 8))
    # korba i hamulec
    m.d('nickel', lathe([[0, 0], [.16, 0], [.16, .03], [.09, .06], [.09, .12], [0, .12]], 20), R('z', -90), T(W_ / 2 - .15, .72, .5)); m.d('steel', przewod([(W_ / 2 - .1, .72, .5), (W_ / 2 + .5, .72, .5), (W_ / 2 + .62, .68, .5), (W_ / 2 + .66, .4, .5), (W_ / 2 + .68, .05, .5), (W_ / 2 + .8, -.05 + .1, .5), (W_ / 2 + 1.0, .06, .5)], .05, .06, 9)); m.d('walnut', lathe([[0, 0], [.09, 0], [.13, .12], [.14, .3], [.1, .46], [0, .5]], 18), R('z', -90), T(W_ / 2 + .92, .06, .5)); m.d('nickel', box(.5, .03, .1, .01), R('y', -30), T(1.35, y + .16, 1.35)); m.d('nickel', cyl(.05, .16), T(1.5, y + .08, 1.45)); m.d('ceramic', lathe([[0, 0], [.05, 0], [.07, .05], [0, .1]], 14), T(1.16, y + .16, 1.24)); return m.m(T(0, .1, 0))


# ---------------------------------------------------------------- kot
def kot():
    rng = np.random.default_rng(9); h = .0215; P = Pole((-2.05, -.06, -1.75), (2.0, 1.75, 1.85), h); kr = lambda st, r, y: np.array([r * math.cos(math.radians(st)), y, r * math.sin(math.radians(st))]); F = []  # F: (punkt a, punkt b, kierunek włosa, nazwa)
    def d(p, k, a, b, kier, n): P.dodaj(p, k); F.append((np.array(a, float), np.array(b, float), np.array(kier, float), n))
    G = [(158, .82, .58, .50), (190, .80, .66, .60), (225, .76, .72, .66), (262, .72, .73, .70), (300, .74, .70, .70), (338, .78, .66, .70), (12, .78, .58, .66)]  # kłąb, grzbiet, zad: kąt, promień łuku, y, grubość
    Q = [kr(a, r, y) for a, r, y, _ in G]
    for i in range(len(Q) - 1): d(kaps(Q[i], Q[i + 1], G[i][3], G[i + 1][3]), .12, Q[i], Q[i + 1], Q[i + 1] - Q[i], 'tulow')
    P.dodaj(elip((.05, .34, .3), (.75, .36, .62)), .2); F.append((np.array([-.4, .3, .3]), np.array([.5, .3, .3]), np.array([.3, -.5, .8]), 'brzuch'))
    M1 = Matrix.Rotation(math.radians(-25), 4, 'Y'); d(elip((1.02, .52, .55), (.56, .52, .66), M1), .1, (1.05, .6, .2), (1.0, .4, .9), (.0, -.35, .9), 'udo'); d(kaps((1.12, .2, .98), (.35, .15, 1.28), .17, .13), .07, (1.12, .2, .98), (.35, .15, 1.28), (-1, -.05, .3), 'stopa'); P.dodaj(elip((.24, .14, 1.3), (.2, .13, .15)), .05)
    d(elip((-.98, .52, .42), (.44, .46, .5)), .14, (-.95, .7, .1), (-1.0, .3, .8), (-.1, -.7, .5), 'bark'); d(kaps((-1.1, .2, .85), (-.55, .13, 1.32), .17, .13), .08, (-1.1, .2, .85), (-.55, .13, 1.32), (.7, -.1, .6), 'stopa'); P.dodaj(elip((-.4, .13, 1.38), (.2, .125, .15)), .05)
    for c, a in (((.24, .14, 1.3), -1), ((-.4, .13, 1.38), 1)):
        for j in (-1, 0, 1): P.tnij(kaps((c[0] + a * .12, .1, c[2] + j * .055 + .02), (c[0] + a * .24, .2, c[2] + j * .055 + .02), .012), .02)
    # głowa: kierunek pyska f, góra u, bok s
    c = np.array([-.62, .60, .92]); f = np.array([.80, -.34, .50]); f /= np.linalg.norm(f); u = np.array([.10, .94, .22]); u -= f * (u @ f); u /= np.linalg.norm(u); s = np.cross(f, u); lok = lambda a, b, e: c + f * a + u * b + s * e; Mg = Matrix(((f[0], u[0], s[0], 0), (f[1], u[1], s[1], 0), (f[2], u[2], s[2], 0), (0, 0, 0, 1)))
    d(kaps(Q[0], lok(-.12, 0, 0), .46, .36), .12, Q[0], lok(-.15, 0, 0), Q[0] - c, 'szyja'); d(elip(lok(0, .03, 0), (.43, .37, .41), Mg), .08, lok(-.2, .1, 0), lok(.2, .1, 0), -f, 'glowa'); P.dodaj(elip(lok(.27, -.10, 0), (.2, .15, .2), Mg), .09); P.dodaj(elip(lok(.38, -.12, .075), (.1, .085, .095), Mg), .03).dodaj(elip(lok(.38, -.12, -.075), (.1, .085, .095), Mg), .03).dodaj(elip(lok(.33, -.2, 0), (.09, .05, .09), Mg), .04); P.dodaj(kaps(lok(.2, .08, 0), lok(.43, -.05, 0), .075, .05), .06)  # nos
    for q in (-1, 1): P.dodaj(elip(lok(.1, -.09, q * .24), (.2, .17, .14), Mg), .07); P.tnij(elip(lok(.33, .055, q * .185), (.09, .05, .085), Mg), .05); P.dodaj(elip(lok(.285, .05, q * .185), (.075, .062, .085), Mg), .025)  # policzki, oczodoły, powieki
    for q in (-1, 1):  # uszy: spłaszczony stożek z zagłębieniem
        a, b = lok(-.06, .27, q * .23), lok(-.12, .64, q * .33); E = b - a; os_ = E / np.linalg.norm(E); pp = f * .85 + s * q * .5; pp -= os_ * (pp @ os_); pp /= np.linalg.norm(pp); bb = np.cross(os_, pp); Me = Matrix(((bb[0], os_[0], pp[0], 0), (bb[1], os_[1], pp[1], 0), (bb[2], os_[2], pp[2], 0), (0, 0, 0, 1)))
        def ucho(X, Y, Z, a=a, os_=os_, pp=pp, bb=bb, L=float(np.linalg.norm(E))): x, y, z = X - a[0], Y - a[1], Z - a[2]; t = x * os_[0] + y * os_[1] + z * os_[2]; w = x * bb[0] + y * bb[1] + z * bb[2]; g = x * pp[0] + y * pp[1] + z * pp[2]; r = .215 * np.sqrt(np.clip(1 - t / L, 0, 1.6)); k = g + .55 * (w * w / .2) - .02; return np.maximum(np.maximum(np.abs(w) - r, np.abs(k) - .026), -t - .12) * .8
        P.dodaj((ucho, (a - .4, b + .3)), .035); F.append((a, b, E, 'ucho'))
    # ogon owinięty do przodu, koniec przy nosie
    O = krzywa([kr(8, 1.2, .36), kr(28, 1.55, .2), kr(50, 1.68, .15), kr(72, 1.66, .14), kr(94, 1.62, .14), kr(114, 1.62, .15), kr(128, 1.62, .17)], krok=.16)
    for i, (a, b) in enumerate(zip(O, O[1:])): t = i / len(O); P.dodaj(kaps(a, b, .165 - .05 * t, .165 - .05 * (t + 1 / len(O))), .03); F.append((a, b, b - a, 'ogon'))
    X, Y, Z = P.siatka_osi(); P.d = (P.d + 0).astype('f4'); P.przetnij(((lambda X, Y, Z: -Y + .012 + X * 0 + Z * 0), None), .05); P.szum(.012, 3.2, 2); g = P.siatka(8200); sr = srodki(g)
    A_, B_, D_, nz = np.array([q[0] for q in F]), np.array([q[1] for q in F]), np.array([q[2] / np.linalg.norm(q[2]) for q in F]), [q[3] for q in F]
    grub = np.array([.55 if n in ('tulow', 'szyja') else .5 if n == 'udo' else .42 if n == 'brzuch' else .45 if n == 'bark' else .4 if n == 'glowa' else .15 if n != 'ucho' else .06 for n in nz])
    def pole(p):  # najbliższa część, kierunek włosa, pozycja wzdłuż ciała
        q = B_ - A_; L = (q * q).sum(1); t = np.clip(((p[:, None] - A_) * q).sum(2) / L, 0, 1); dd = np.linalg.norm(p[:, None] - A_ - t[..., None] * q, axis=2) - grub; w = np.exp(-(dd - dd.min(1)[:, None]) * 16); w /= w.sum(1)[:, None]; return dd.argmin(1), (w[..., None] * D_).sum(1)
    def barwa(p, n, los):
        i, _ = pole(p); o = []; gl = np.array([nz[k] == 'glowa' for k in i]); a = np.degrees(np.arctan2(p[:, 2], p[:, 0])) % 360; e = p - c; lf, lu, ls = e @ f, e @ u, e @ s; sz = B.szum(p, 2.6) - .5; s2 = B.szum(p, 9) - .5
        for k in range(len(p)):
            z = nz[i[k]]; ciem = 0
            if z == 'brzuch': o.append('n_siersc_jasna' if los[k] < .6 else 'n_siersc'); continue
            if z == 'glowa':
                if lf[k] > .3 and lu[k] < .0 or lu[k] < -.2: o.append('n_siersc_biala' if los[k] < .75 else 'n_siersc_jasna'); continue
                ciem = (lu[k] > .12 and math.cos(ls[k] * 34 + sz[k]) > .35) or (abs(ls[k]) > .22 and abs(lu[k] - .02 - .3 * (abs(ls[k]) - .2)) < .035)
                if abs(abs(ls[k]) - .185) < .13 and .1 < lu[k] < .17 and lf[k] > .15: o.append('n_siersc_jasna'); continue
            elif z == 'ogon': ciem = math.sin(i[k] * 2.1 + a[k] * .12) > .35 or a[k] > 117 and a[k] < 160
            elif z in ('tulow', 'szyja', 'bark', 'udo'):
                ciem = math.sin(math.radians(a[k]) * (17 if z != 'udo' else 13) + 3.2 * sz[k] + p[k, 1] * 1.6) > .42 + .5 * s2[k] or (p[k, 1] > 1.12 + .1 * s2[k] and z == 'tulow')
                if p[k, 1] < .26 and z != 'udo': o.append('n_siersc_jasna' if los[k] < .7 else 'n_siersc_biala'); continue
            elif z == 'stopa' and p[k, 0] < .35 and p[k, 0] > -.62: o.append('n_siersc_biala' if los[k] < .8 else 'n_siersc_jasna'); continue
            elif z == 'ucho': o.append('n_siersc' if los[k] < .8 else 'n_siersc_ciemna'); continue
            o.append(('n_siersc_ciemna' if los[k] < .72 else 'n_siersc') if ciem else ('n_siersc' if los[k] < .74 else 'n_siersc_jasna' if los[k] < .93 else 'n_siersc_ciemna'))
        return o
    g.mf = [{'n_siersc_jasna': 'n_siersc'}.get(q, q) for q in barwa(sr, None, np.zeros(len(sr)))]; ng = P.normalne(sr)
    for q in (-1, 1):  # wnętrze uszu
        a, b = lok(-.06, .27, q * .23), lok(-.12, .64, q * .33); x = sr - a; os_ = (b - a) / np.linalg.norm(b - a); pp = f * .85 + s * q * .5; pp -= os_ * (pp @ os_); pp /= np.linalg.norm(pp); t = x @ os_; w = np.linalg.norm(x - np.outer(t, os_), axis=1)
        for k in np.nonzero((t > .02) & (t < .4) & (w < .2) & (ng @ pp > .55))[0]: g.mf[k] = 'n_nos'
    m = Model().d('n_siersc', g)
    # sierść: pojedyncze kosmyki po powierzchni, normalne wzięte z ciała
    a, b, e = (g.v[np.array([q[i] for q in g.f])] for i in range(3)); ar = np.linalg.norm(np.cross(b - a, e - a), axis=1) / 2; ucho_ = np.array([q == 'n_nos' for q in g.mf]); ar[(sr[:, 1] < .03) | ucho_] = 0; N = 29500; i = rng.choice(len(ar), N, p=ar / ar.sum()); r1, r2 = np.sqrt(rng.random(N))[:, None], rng.random(N)[:, None]; p = a[i] * (1 - r1) + b[i] * r1 * (1 - r2) + e[i] * r1 * r2; n = P.normalne(p); ii, k = pole(p); k = k + rng.normal(0, .16, (N, 3)) + [0, -.12, 0]; k -= n * (k * n).sum(1)[:, None]; k /= np.linalg.norm(k, axis=1)[:, None]; bok = np.cross(n, k)
    cz = np.array([nz[q] for q in ii]); dl = np.select([cz == 'glowa', cz == 'ucho', cz == 'stopa', cz == 'ogon'], [.085, .06, .075, .15], .15) * (.75 + .5 * rng.random(N)); pysk = (p - c) @ f > .3; dl = np.where((cz == 'glowa') & pysk, .045, dl); sz_ = np.where(dl < .1, .011, .0155) * (.8 + .4 * rng.random(N)); od = np.select([cz == 'ogon'], [.42], .26) + rng.normal(0, .07, N); los = rng.random(N); mk = np.array(barwa(p, n, los)); p0 = p - n * .006
    V = np.stack([p0 - bok * sz_[:, None], p0 + bok * sz_[:, None], p0 + k * dl[:, None] + n * (dl * od)[:, None]], 1); NN = np.stack([n, n, n * .9 + k * .25], 1); NN /= np.linalg.norm(NN, axis=2)[..., None]; pop = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); zle = (pop * n).sum(1) < 0
    for q in np.unique(mk):
        j = np.nonzero(mk == q)[0]; w = S(V[j].reshape(-1, 3), [(3 * t, 3 * t + 2, 3 * t + 1) if zle[x] else (3 * t, 3 * t + 1, 3 * t + 2) for t, x in enumerate(j)], None, 180); w.n = NN[j].reshape(-1, 3); m.d(str(q), w)
    # oczy zamknięte, nos, pyszczek, wąsy
    na = lambda q: q - P.normalne(q[None])[0] * P.probka(q[None])[0]
    for q in (-1, 1):
        L = [na(lok(.36 - .05 * abs(t), .035 - .03 * math.cos(t * 1.5), q * (.185 + .085 * t))) + f * .012 + u * .004 for t in np.linspace(-1, 1, 9)]; m.d('czern', S(*(lambda z: (z.v, z.f))(przeciagnij(krzywa(L, krok=.022), kolo(1, 5), False, lambda t: .003 + .0085 * math.sin(math.pi * t))), None, 80))
        L = [na(lok(.5, -.10, q * .004)), na(lok(.5, -.15, q * .012)), na(lok(.48, -.185, q * .05)), na(lok(.44, -.18, q * .1))]; m.d('n_siersc_ciemna', S(*(lambda z: (z.v, z.f))(przeciagnij(krzywa([x + f * .008 for x in L], krok=.03), kolo(.0055, 4))), None, 80))
        for j in range(6): a = na(lok(.42, -.12 - .02 * (j % 3), q * (.1 + .02 * (j % 2)))); e = a + s * q * (.5 + .08 * j) + f * (.12 - .1 * (j % 3)) + u * (.12 - .07 * j); e[1] = max(e[1], .05); m.d('white', S(*(lambda z: (z.v, z.f))(przeciagnij(krzywa([a, (a + e) / 2 + u * .05, e], krok=.12), kolo(1, 3), False, lambda t: .0042 - .0036 * t)), None, 180))
    nos = na(lok(.52, -.055, 0)); ns = gnij(kulka(1, n=2), lambda x, y, z: (x * .035, y * .036, z * (.05 + .022 * y))); m.d('n_nos', S(ns.v, ns.f, None, 180), Matrix.Translation(nos) @ Mg); return m


SPIS = {'ozdoba_roslina': (paproc, {'kat': (-.4, .3)}), 'ozdoba_makatka': (makatka, {'kat': (-.35, .12), 'podloga': False, 'tlo': .25, 'sila': .6}), 'ozdoba_lampki': (lampki, {'kat': (-.2, .05), 'podloga': False, 'tlo': .2, 'sila': .5}), 'ozdoba_plakat': (plakat, {'kat': (-.3, .05), 'podloga': False}), 'ozdoba_gramofon': (gramofon, {'kat': (-.5, .3)}), 'ozdoba_kot': (kot, {'kat': (.35, .5)})}
