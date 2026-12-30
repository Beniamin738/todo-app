"""Lampa naftowa: tłoczony zbiornik, galeryjka z łapkami, klosz z prawdziwą grubością szkła, palnik ze szczeliną."""
import math
import numpy as np
from mathutils import Matrix, Vector
import bryly as B

H, PI2 = math.pi / 2, math.pi * 2
T, R = Matrix.Translation, Matrix.Rotation


def na(p, n):
    """Macierz: oś y bryły ustawiona wzdłuż n w punkcie p"""
    return T(p) @ Vector((0, 1, 0)).rotation_difference(Vector(n)).to_matrix().to_4x4()


def gl(pts, krok=.03):
    """Gładki profil [r, y] przez podane punkty"""
    return [q[:2].tolist() for q in B.krzywa([[*p, 0] for p in pts], krok=krok)]


def falisty(P, n, fn):
    """Bryła obrotowa o promieniu zmienianym przez fn(kąt, r, y): radełko, żłobki, falbanki"""
    v, f, m = [], [], len(P); a = np.arange(n) / n * PI2
    for r, y in P: q = np.maximum(r + (fn(a, r, y) if r > 1e-4 else 0), 0); v.append(np.stack([q * np.sin(a), np.full(n, y), q * np.cos(a)], 1))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    g = B.Siatka(np.concatenate(v), f); g = B._z_bmesh(_scal(g)); return g


def _scal(g):
    import bmesh
    bm = B._do_bmesh(g); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); return bm


def radelko(r, h, n=48, gl_=.012, faza=.02):
    """Radełkowany walec wzdłuż y, wyśrodkowany"""
    P = [[0, -h / 2], [r - faza - gl_, -h / 2], [r - gl_, -h / 2 + faza * .6], [r, -h / 2 + faza * 1.4], [r, h / 2 - faza * 1.4], [r - gl_, h / 2 - faza * .6], [r - faza - gl_, h / 2], [0, h / 2]]
    return falisty(P, n * 4, lambda a, r_, y: -gl_ * (abs(((a * n / PI2) % 1) - .5) * 2) ** .8 if r_ > r - 1e-6 else 0 * a)


def pasek(P, w, th=.02):
    """Blaszka prowadzona po P w płaszczyźnie xy; szerokość w wzdłuż z"""
    b = th * .3; h, z = th / 2, w / 2; q = [(-h, -z + b), (-h, z - b), (-h + b, z), (h - b, z), (h, z - b), (h, -z + b), (h - b, -z), (-h + b, -z)]
    return B.napraw(B.przeciagnij(B.krzywa(P, krok=.04), q))


def perf(fn, nu, nv, dz=.3, zam=True):
    """Blacha z prawdziwymi otworami. fn(u, v, w): u, v w 0..1 po blasze, w 0..1 w głąb"""
    k = 12; sq = []
    for i in range(k): t = i / k * PI2 + math.pi / 4; c, s = math.cos(t), math.sin(t); m = max(abs(c), abs(s)); sq.append((.5 + c / m / 2, .5 + s / m / 2, .5 + c * dz, .5 + s * dz))
    v, f = [], []
    for i in range(nu):
        for j in range(nv):
            n = len(v)
            for w in (0, 1): v += [fn((i + a) / nu, (j + b) / nv, w) for a, b, _, _ in sq] + [fn((i + a) / nu, (j + b) / nv, w) for _, _, a, b in sq]
            for e in range(k):
                e2 = (e + 1) % k; f += [(n + e, n + e2, n + k + e2, n + k + e), (n + 2 * k + e2, n + 2 * k + e, n + 3 * k + e, n + 3 * k + e2), (n + k + e, n + k + e2, n + 3 * k + e2, n + 3 * k + e)]
    return B.napraw(B._z_bmesh(_scal(B.Siatka(v, f))))


def drut(pts, r, zam=False, krok=.05, n=8):
    return B.przeciagnij(B.krzywa(pts, zam, krok), B.kolo(r, n), zam)


def lekko(popraw):
    """Dekorator popraw(P): na czas budowy rzadsze podziały tam, gdzie ich nie widać (budżet trójkątów); zazębienia bez zmian"""
    st = {n: getattr(B, n) for n in ('ile', 'zarys', 'spiral', 'zwoje', '_zaokraglij_profil')}

    def ile(R, k=1.0): return int(max(8, min(128, round((6 + 48 * math.sqrt(max(R, 0))) * k * B.JAKOSC / 2) * 2)))

    def profil(p, r=.012):  # drobne fazy jako jedna ścięta krawędź, większe łuki po staremu
        if r > .0085: return st['_zaokraglij_profil'](p, r)
        p = [np.array(q[:2], float) for q in p]; p = [q for i, q in enumerate(p) if not i or np.hypot(*(q - p[i - 1])) > 1e-6]; o = [p[0]]
        for a, b, c in zip(p, p[1:], p[2:]):
            u, w = a - b, c - b; lu, lw = np.hypot(*u), np.hypot(*w); d = min(r, lu * .3, lw * .3)
            if math.acos(max(-1, min(1, float(np.dot(u, w) / (lu * lw))))) > math.radians(130) or d < .0012: o.append(b)
            else: o += [b + u / lu * d, b + w / lw * d]
        return o + [p[-1]]

    def zarys(t, m, esc=0, fine=1):
        p, ri, rp = st['zarys'](t, m, esc, fine)
        if esc: return p, ri, rp
        n = t * fine; L = len(p) // n; h = L // 2; k = sorted({0, 1, (h + 1) // 2, h - 1}); k += [L - 1 - i for i in reversed(k)]
        return [p[i * L + j] for i in range(n) for j in k], ri, rp

    def spiral(R0, R1, r, turns):
        N = int(turns * 40); th = min(r * .45, (R1 - R0) / turns * .2); h = r * 1.5; b = th * .5; q = [(-th, -h), (-th, h - b), (0, h), (th, h - b), (th, -h)]; v = []
        for i in range(N + 1): a = i / N * turns * PI2; r_ = R0 + (R1 - R0) * i / N; v += [((r_ + x) * math.cos(a), y, (r_ + x) * math.sin(a)) for x, y in q]
        return B.Siatka(v, [(i * 5 + j, i * 5 + (j + 1) % 5, i * 5 + 5 + (j + 1) % 5, i * 5 + 5 + j) for i in range(N) for j in range(5)] + [(4, 3, 2, 1, 0), tuple(range(N * 5, N * 5 + 5))])

    def zwoje(r, h, n, seg=None):
        n = max(1, int(round(n))); w = h / n / 2; k = 14; N = n * k; P = [((r - w) * math.cos(t), -h / 2 + w + (h - 2 * w) * i / N, (r - w) * math.sin(t)) for i in range(N + 1) for t in [i / k * PI2]]
        return B.polacz([B.przeciagnij(P, B.kolo(w * 1.02, 6)), B.cyl(max(.002, r - w), h * .995)])

    def w(P):
        for n, f in dict(ile=ile, zarys=zarys, spiral=spiral, zwoje=zwoje, _zaokraglij_profil=profil).items(): setattr(B, n, f)
        try:
            for c in P.c.values():
                for k, q in zip(c.b, c.d.get('bryly', [])):
                    if q['f'] not in ('mesh', 'extr', 'box') and not q['f'].startswith('T.'): k[1] = B.z_przepisu(q['f'], q['a']).m(np.array(q['m']).reshape(4, 4).T)
            popraw(P)
        finally:
            for n, f in st.items(): setattr(B, n, f)
    return w


def szesc(r, h):
    """Nakrętka sześciokątna wzdłuż y ze ściętymi narożami"""
    P = [[r * .5, -h / 2], [r * .84, -h / 2], [r, -h / 2 + r * .1], [r, h / 2 - r * .1], [r * .84, h / 2], [r * .5, h / 2]]; n = 36
    return falisty(P, n, lambda a, r_, y: (np.minimum(r_, r * .866 / np.cos((a + math.pi / 6) % (math.pi / 3) - math.pi / 6)) - r_) if r_ > r * .8 else 0 * a)


@lekko
def popraw(P):
    # --- zbiornik: blacha tłoczona, zawinięta stopa, dwa żebra, gładkie ramię
    c = P['zbiornik']; c.b = []
    prof = [[0, -1.93], [1.06, -1.93], [1.09, -1.95], [1.15, -1.95], [1.185, -1.93], [1.2, -1.895], [1.19, -1.86], [1.165, -1.84]] + gl([[1.15, -1.83], [1.07, -1.765], [1.045, -1.72], [1.055, -1.67], [1.09, -1.625]], .045) + [[1.095, -1.6], [1.12, -1.585], [1.12, -1.555], [1.1, -1.54]] + gl([[1.105, -1.5], [1.112, -1.4], [1.108, -1.3], [1.095, -1.2], [1.06, -1.12], [1.0, -1.06], [.965, -1.035]], .06) + [[.955, -1.02], [.955, -.965], [.945, -.95], [.915, -.945], [.89, -.95], [.88, -.965], [.88, -1.1], [0, -1.1]]
    c.dodaj('paint', B.lathe(prof, 80, .005))
    for y, r, w in ((-1.72, 1.052, .05), (-1.35, 1.112, .036)):  # opaski: płaskie taśmy z zagiętym brzegiem i zapinką
        c.dodaj('brass', B.lathe([[r - .01, y - w], [r + .014, y - w], [r + .024, y - w * .6], [r + .017, y - w * .35], [r + .017, y + w * .35], [r + .024, y + w * .6], [r + .014, y + w], [r - .01, y + w]], 72, .002))
        for s in (-1, 1): c.dodaj('brass', B.dome(.018, .012), na((s * .07, y, -math.sqrt((r + .017) ** 2 - .07 ** 2) + .002), (s * .07, 0, -1)))
        c.dodaj('brass', B.box(.22, w * 1.5, .012, .004), T((0, y, -r - .02)))
    c.dodaj('paint', pasek([[1.105, -1.5, 0], [1.117, -1.4, 0], [1.112, -1.3, 0], [1.1, -1.2, 0], [1.065, -1.12, 0], [1.0, -1.062, 0]], .1, .016), R(H, 4, 'Y'))  # zakładka szwu
    # oś i pokrętło knota: łożysko na ramieniu, sztyft, radełkowana gałka
    k = R(-math.pi / 4, 4, 'Y')  # x bryły -> kierunek wałka (x, +z)
    D = lambda g: g.m(k)
    c.dodaj('brass', D(B.przeciagnij(B.krzywa([[.975, -1.05, 0], [1.0, -.98, 0], [1.0, -.88, 0]]), [(-.012, -.055), (.012, -.055), (.012, .055), (-.012, .055)])))
    c.dodaj('brass', D(B.lathe([[.034, -.02], [.07, -.02], [.07, .02], [.034, .02], [.034, -.02]]).obroc('z', -H).przesun(1.0, -.81, 0)))
    c.dodaj('steel', D(B.cyl(.028, .3).obroc('z', -H).przesun(1.08, -.81, 0)))
    c.dodaj('brass', D(radelko(.165, .06, 40, .012).obroc('z', -H).przesun(1.17, -.81, 0)))
    c.dodaj('brass', D(B.lathe([[0, -.02], [.105, -.02], [.105, 0], [.09, .008], [.05, .002], [.045, .022], [.03, .03], [0, .032]]).obroc('z', -H).przesun(1.21, -.81, 0)))
    for z in (-.035, .035): c.dodaj('brass', D(B.dome(.016, .012).m(na((1.0, -1.02, z), (.8, .6, 0)))))
    # --- pałąk: rurki powietrza, tuleje, druciana osłona klosza
    c = P['palak']; c.b = []
    for s in (-1, 1):
        L = B.krzywa([[s * 1.03, -1.5, 0], [s * 1.2, -1.42, 0], [s * 1.37, -1.12, 0], [s * 1.4, -.4, 0], [s * 1.375, .35, 0], [s * 1.2, 1.02, 0], [s * .9, 1.35, 0], [s * .5, 1.42, 0]], krok=.1)
        c.dodaj('steel', B.przeciagnij(L, B.kolo(.062, 14)))
        d = (L[1] - L[0]) / np.linalg.norm(L[1] - L[0]); c.dodaj('steel', B.lathe([[.06, -.03], [.125, -.03], [.125, -.012], [.09, 0], [.078, .06], [.084, .07], [.084, .085], [.06, .09]]), na(L[1] - d * .02, d))
        d = (L[-2] - L[-1]) / np.linalg.norm(L[-2] - L[-1]); c.dodaj('steel', B.lathe([[.06, -.05], [.085, -.03], [.085, .03], [.078, .05], [.078, .1], [.06, .11]]), na(L[-1] + d * .09, d))
        for i in (.16, .84): j = int(len(L) * i); d = L[j + 1] - L[j]; c.dodaj('steel', B.lathe([[.06, -.03], [.071, -.02], [.071, .02], [.06, .03]]), na(L[j], d / np.linalg.norm(d)))
        for a in (-.6, .6): c.dodaj('brass', B.dome(.017, .012), na((s * 1.115, -1.5 + .1 * math.sin(a * 2.2), .1 * math.cos(a * 2.2)), (s, 0, 0)))
    c.dodaj('steel', B.lathe([[.455, 1.385], [.535, 1.385], [.545, 1.4], [.545, 1.44], [.535, 1.455], [.455, 1.455], [.445, 1.44], [.445, 1.4], [.455, 1.385]], 96, .008))
    for y, r in ((-.3, .815), (.42, .74)):  # dwie obręcze z drutu i ramiona do rurek
        c.dodaj('steel', drut([[r * math.cos(a), y, r * math.sin(a)] for a in np.arange(16) / 16 * PI2], .016, True, .07))
        for s in (-1, 1):
            c.dodaj('steel', drut([[s * (r - .02), y, .1], [s * (r + .16), y, .04], [s * 1.36, y, .035]], .014)); c.dodaj('steel', drut([[s * (r - .02), y, -.1], [s * (r + .16), y, -.04], [s * 1.36, y, -.035]], .014))
            c.dodaj('steel', B.cyl(.074, .05).przesun(s * (1.4 if y < 0 else 1.368), y, 0))
    for a in range(4): a = a * H + math.pi / 4; c.dodaj('steel', drut([[.83 * math.cos(a), -.32, .83 * math.sin(a)], [.835 * math.cos(a), .05, .835 * math.sin(a)], [.755 * math.cos(a), .44, .755 * math.sin(a)]], .014))
    # --- uchwyt: drut z oczkami na nitach, toczona drewniana rączka
    c = P['raczka']; c.b = []
    c.dodaj('steel', B.przeciagnij(B.krzywa([[-.53, .07, 0], [-.6, .3, 0], [-.55, .6, 0], [-.36, .82, 0], [-.2, .87, 0], [0, .885, 0], [.2, .87, 0], [.36, .82, 0], [.55, .6, 0], [.6, .3, 0], [.53, .07, 0]], krok=.08), B.kolo(.034, 12)))
    for s in (-1, 1):
        c.dodaj('steel', B.lathe([[.036, -.026], [.078, -.026], [.084, -.016], [.084, .016], [.078, .026], [.036, .026], [.036, -.026]]).obroc('z', H).przesun(s * .53, 0, 0))
        c.dodaj('brass', B.lathe([[0, -.09], [.036, -.09], [.036, .034], [.066, .034], [.062, .052], [.04, .066], [0, .07]]).obroc('z', -s * H).przesun(s * .53, 0, 0))
        c.dodaj('brass', B.lathe([[.034, -.02], [.062, -.02], [.066, 0], [.062, .02], [.034, .02]]), na((s * .285, .848, 0), (1, -s * .3, 0)))
    w = lambda t: .055 + .036 * math.sin(math.pi * min(1, max(0, .12 + t * .76))) - (.009 if abs(abs(t - .5) - .36) < .025 else 0)
    c.dodaj('wood', B.przeciagnij(B.krzywa([[-.27, .853, 0], [0, .885, 0], [.27, .853, 0]], krok=.012), B.kolo(1, 20), skala=w))
    # --- daszek: tłoczony kołnierz, wieniec z otworami, kopułka
    c = P['daszek']; c.b = []; t = .02
    ze = [[.42, .012], [.42, 0], [.6, 0], [.622, .008], [.628, .024], [.618, .038], [.6, .046], [.56, .098], [.5, .172], [.462, .215], [.44, .228], [.33, .242]]
    we = [[.33, .222], [.43, .208], [.448, .198], [.486, .155], [.544, .083], [.585, .03], [.575, .018], [.42, .012]]
    c.dodaj('brass', B.lathe(ze + we + [ze[0]], 80, .006))
    fn = lambda u, v, w: ((.325 - w * t) * math.cos(-u * PI2), .24 + v * .15, (.325 - w * t) * math.sin(-u * PI2))
    c.dodaj('brass', perf(fn, 18, 1, .3))
    for y in (.238, .392): c.dodaj('brass', B.tor(.325, .014).obroc('x', H).przesun(0, y, 0))
    c.dodaj('brass', B.lathe([[0, .37], [.3, .37], [.345, .378], [.36, .39], [.358, .402], [.34, .408]] + gl([[.3, .418], [.2, .452], [.1, .474], [.055, .479]]) + [[.05, .485], [.05, .492], [.03, .499], [0, .5]], 64, .005))
    c.dodaj('black', B.cyl(.29, .01).przesun(0, .24, 0))
    # --- klosz: dmuchane szkło o stałej grubości, zgrubiałe brzegi
    c = P['klosz']; c.b = []
    o = B.krzywa([[.447, -.735, 0], [.462, -.68, 0], [.53, -.55, 0], [.635, -.33, 0], [.695, -.08, 0], [.685, .14, 0], [.6, .4, 0], [.47, .62, 0], [.385, .8, 0], [.355, 1.0, 0], [.345, 1.28, 0]], krok=.075)[:, :2]; tt = np.gradient(o, axis=0); tt /= np.linalg.norm(tt, axis=1)[:, None]; nn = np.stack([-tt[:, 1], tt[:, 0]], 1); g = np.full(len(o), .024); g[0] = g[-1] = .03; i = o + nn * g[:, None]
    c.dodaj('glass', B.lathe([[.43, -.75], [.44, -.748]] + o.tolist() + [[.343, 1.295], [.33, 1.3], [.318, 1.295]] + i[::-1].tolist() + [[.42, -.745], [.43, -.75]], 64, .004))
    c.dodaj('brass', B.lathe([[.425, -.785], [.47, -.785], [.478, -.775], [.478, -.735], [.472, -.735], [.468, -.765], [.425, -.765], [.425, -.785]], 96, .004))
    # --- kołnierz: płyta z zawiniętym rantem, talerzyk pod klosz, sprężynujące łapki
    c = P['kolnierz']; c.b = []
    c.dodaj('brass', B.lathe([[.5, .115], [.56, .115], [.6, .1], [.68, .05], [.72, .034], [.93, .034], [.965, .03], [.975, .015], [.985, .02], [.983, .036], [.965, .05], [.72, .05], [.69, .062], [.61, .114], [.565, .13], [.5, .13], [.495, .122], [.5, .115]], 80, .005))
    # rant z wycięciem na wałek
    a0, a1 = math.pi / 4 + .13, math.pi / 4 + PI2 - .13; L = np.array([[.975 * math.cos(a), -.012, .975 * math.sin(a)] for a in np.linspace(a0, a1, 112)]); c.dodaj('brass', B.napraw(B.przeciagnij(L, [(-.008, -.036), (.008, -.036), (.008, .036), (-.008, .036)])))
    lap = pasek([[.84, .048, 0], [.8, .056, 0], [.782, .09, 0], [.775, .16, 0], [.755, .2, 0], [.75, .22, 0], [.765, .24, 0]], .12, .014)
    for j in range(16): a = (j + .5) / 16 * PI2; c.dodaj('brass', lap.obroc('y', a)); c.dodaj('brass', B.dome(.017, .012).przesun(.83, .053, 0).obroc('y', a))
    for j in range(8): a = (j + .25) / 8 * PI2; c.dodaj('brass', pasek([[.545, .122, 0], [.51, .128, 0], [.5, .15, 0], [.505, .2, 0], [.52, .215, 0]], .07, .012).obroc('y', a))
    # --- dno: zbiorniczek palnika, łożyska wałka na słupkach
    c = P['dno']; c.b = []
    c.dodaj('brass', B.lathe([[0, -.095], [.86, -.095], [.866, -.08], [.866, -.05], [.855, -.04], [.84, -.05], [.35, -.05], [.33, -.044], [.3, -.044], [.28, -.05], [.12, -.05], [.1, -.045], [0, -.045]], 96, .005).obroc('x', H))
    q = math.sqrt(.5); sub = Matrix(((q, q, 0, 0), (-q, q, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    for sx in (-.265, .265):
        hole = B.extr([(-.06, -.165), (.06, -.165), (.06, -.13), (.05, -.05), (.05, .0), (.035, .036), (0, .05), (-.035, .036), (-.05, 0), (-.05, -.05), (-.06, -.13)], .022, {'bevel': .004, 'holes': [{'c': [0, 0, .031]}]})
        c.dodaj('brass', hole.obroc('x', H).obroc('z', H).przesun(sx, -.1, .12).m(sub)); c.dodaj('brass', B.box(.07, .13, .014, .004).przesun(sx * 1.13, -.1, -.04).m(sub))
        for y in (-.045, -.155): c.dodaj('steel', B.dome(.015, .011).obroc('x', H).przesun(sx * 1.17, y, -.034).m(sub))
    # --- sito: blacha z prawdziwymi otworami i gniazda sprężyny
    c = P['sito']; c.b = []
    ot = [{'c': [0, 0, .36]}] + [{'c': [.7 * math.cos(i * PI2 / 26), .7 * math.sin(i * PI2 / 26), .026]} for i in range(26)] + [{'c': [.585 * math.cos((i + .5) * PI2 / 26), .585 * math.sin((i + .5) * PI2 / 26), .021]} for i in range(26)] + [{'c': [.48 * math.cos(i * PI2 / 26), .48 * math.sin(i * PI2 / 26), .017]} for i in range(26)]
    c.dodaj('steel', B.extr([(.8 * math.cos(a), .8 * math.sin(a)) for a in np.arange(96) / 96 * PI2], .022, {'bevel': 0, 'holes': ot}).przesun(.2, -.2, 0))
    c.dodaj('steel', B.tor(.785, .014).przesun(.2, -.2, .012)); c.dodaj('steel', B.tor(.372, .012).przesun(.2, -.2, .01))
    for s in (-1, 1):
        L = [[s * .235, 0, .011], [s * .2, 0, .014], [s * .192, 0, .05], [s * .192, 0, .15]]; g = B.przeciagnij(B.krzywa([[x, z, 0] for x, _, z in L]), [(-.006, -.05), (.006, -.05), (.006, .05), (-.006, .05)]); c.dodaj('steel', B.napraw(g).obroc('x', H).przesun(-.04, .42, 0))
        c.dodaj('steel', B.cyl(.026, .05).obroc('z', H).przesun(-.04 + s * .17, .42, .08))
    # --- wałek z gwiazdkami: ostre kolce, zatoczenia
    c = P['walek']; c.b = []
    c.dodaj('steel', B.lathe([[0, -.65], [.02, -.65], [.029, -.64], [.029, -.12], [.026, -.115], [.026, -.09], [.029, -.085], [.029, .56], [.022, .565], [.022, .605], [.015, .612], [0, .612]], 24, .003).obroc('z', -H))
    gw = [(r * math.cos(a), r * math.sin(a)) for i in range(9) for a, r in ((i / 9 * PI2 - .24, .056), (i / 9 * PI2 - .1, .062), (i / 9 * PI2 - .012, .105), (i / 9 * PI2 + .012, .105), (i / 9 * PI2 + .1, .062), (i / 9 * PI2 + .24, .056))]
    for x in (-.56, -.28): c.dodaj('steel', B.extr(gw, .014, {'bevel': .003, 'holes': [{'c': [0, 0, .028]}]}).obroc('y', H).przesun(x, 0, 0)); c.dodaj('steel', B.lathe([[.028, -.032], [.044, -.032], [.048, -.028], [.048, .028], [.044, .032], [.028, .032]], None, .004).obroc('z', -H).przesun(x, 0, 0))
    for x, r in ((.1, .07), (.44, .09)): c.dodaj('brass', B.lathe([[.028, -.024], [r * .8, -.024], [r, -.014], [r, .014], [r * .8, .024], [.028, .024]], None, .004).obroc('z', -H).przesun(x, 0, 0))
    c.dodaj('steel', B.cyl(.008, .17).przesun(.1, 0, 0))
    # --- blaszka dociskowa: jedna stopa, trzy wygięte języczki
    c = P['docisk']; c.b = []
    zg = lambda pts, w, th: B.napraw(B.przeciagnij(B.krzywa([[y, z, 0] for y, z in pts]), [(-th / 2, -w / 2), (th / 2, -w / 2), (th / 2, w / 2), (-th / 2, w / 2)])).m(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    c.dodaj('steel', zg([(.13, -.158), (.02, -.158), (-.015, -.15), (-.03, -.12), (-.032, -.02), (-.034, .06)], .42, .012))
    for x in (-.14, 0, .14): c.dodaj('blued', zg([(-.026, -.04), (-.036, .06), (-.058, .1), (-.066, .125), (-.055, .15), (-.03, .165)], .085, .008).przesun(x, 0, 0)); c.dodaj('brass', B.dome(.014, .01), na((x, -.024, -.03), (0, 1, 0)))
    for x in (-.15, .15): c.dodaj('steel', B.lathe([[.034, 0], [.034, .012], [.026, .02], [0, .022]]).obroc('x', H).przesun(x, .085, -.153)); c.dodaj('czern', B.box(.056, .008, .008, .002).przesun(x, .085, -.133))
    # --- knot: tkana taśma, zwęglony brzeg
    c = P['knot']; c.b = []
    def tkanina(z0, z1, nz, w=.205, od=0):
        nx = 32; v, f = [], []
        for s in (1, -1):
            for j in range(nz + 1):
                for i in range(nx + 1):
                    x = -1 + 2 * i / nx; z = z0 + (z1 - z0) * j / nz; e = max(0, 1 - max(0, abs(x) - .93) / .07) ** .5; k = i // 2 + j // 2
                    v.append((x * w, s * ((.017 + od) * e + .0045 * abs(math.sin(i * H + .3)) * (1 if (k + j // 2) % 2 else .35) * e), z))
        N = (nx + 1) * (nz + 1); q = lambda s, j, i: s * N + j * (nx + 1) + i
        for j in range(nz):
            for i in range(nx): f += [(q(0, j, i), q(0, j + 1, i), q(0, j + 1, i + 1), q(0, j, i + 1)), (q(1, j, i), q(1, j, i + 1), q(1, j + 1, i + 1), q(1, j + 1, i))]
        for j in (0, nz):
            for i in range(nx): f.append((q(0, j, i), q(0, j, i + 1), q(1, j, i + 1), q(1, j, i)))
        return B.napraw(B._z_bmesh(_scal(B.Siatka(v, f))))
    g = tkanina(-.32, .31, 30); c.dodaj('cloth', g)
    g = tkanina(.3, .36, 3, .2, -.001); m = g.v[:, 2] > .355; g.v[m, 2] += (B.szum(g.v[m] * 30) - .6) * .03; c.dodaj('czern', g)
    for x in (-.185, .185): c.dodaj('rope', B.box(.009, .05, .6, .003).przesun(x, 0, -.01))
    # --- pochewka: jedna spłaszczona rurka z kołnierzykiem i nóżkami
    c = P['pochewka']; c.b = []
    st = lambda a, b, r: B._lagodnie([(-a, -b), (a, -b), (a, b), (-a, b)], r)
    c.dodaj('brass', B.extr(st(.25, .058, .03), .24, {'bevel': .004, 'holes': [{'p': st(.236, .044, .02)}]}))
    for z in (-.108, .1): c.dodaj('brass', B.extr(st(.265, .073, .04), .018, {'bevel': .006, 'holes': [{'p': st(.24, .048, .02)}]}).przesun(0, 0, z))
    for s in (-1, 1):
        c.dodaj('brass', B.box(.012, .05, .33, .003).przesun(s * .262, .015, -.28)); c.dodaj('brass', B.box(.07, .05, .012, .003).przesun(s * .29, .015, -.448)); c.dodaj('steel', B.dome(.014, .01).obroc('x', H).przesun(s * .3, .015, -.442))
        c.dodaj('brass', B.box(.34, .006, .014, .003).przesun(0, s * .0605, 0))
    # --- kołpak: kopułka przechodząca w szczelinę, rant z otworami, nóżki
    c = P['palnik']; c.b = []; N = 64; K = 9; v, f = [], []
    def ksz(t, d):  # t 0 brzeg, 1 szczelina
        a = np.arange(N) / N * PI2; r = .3 - d; k1 = np.stack([r * np.cos(a), r * np.sin(a)], 1); L, w = .15, .034 + d * .3
        e = np.stack([np.sign(np.cos(a)) * L * np.abs(np.cos(a)) ** .7 + w * np.cos(a), w * np.sin(a)], 1); k = t ** 1.15; q = k1 * (1 - k) + e * k; z = .085 * math.sin(t * H) ** .9 + (.012 * max(0, t - .85) / .15) - d
        return np.concatenate([q, np.full((N, 1), z)], 1)
    war = [ksz(i / K, 0) for i in range(K + 1)] + [ksz(i / K, .014) for i in range(K, -1, -1)]; v = np.concatenate(war); M = len(war); f = [(i * N + j, i * N + (j + 1) % N, ((i + 1) % M) * N + (j + 1) % N, ((i + 1) % M) * N + j) for i in range(M) for j in range(N)]
    c.dodaj('brass', B.napraw(B.Siatka(v, f)))
    c.dodaj('brass', perf(lambda u, v, w: ((.302 - w * .012) * math.cos(u * PI2), (.302 - w * .012) * math.sin(u * PI2), -.1 + v * .1), 24, 1, .27))
    c.dodaj('brass', B.tor(.304, .013).przesun(0, 0, -.1)); c.dodaj('brass', B.tor(.303, .009).przesun(0, 0, 0))
    for a in (.78, 2.36, 3.92, 5.5):
        g = B.napraw(B.przeciagnij(B.krzywa([[.312, -.06, 0], [.314, -.3, 0], [.314, -.6, 0], [.33, -.628, 0], [.355, -.632, 0]]), [(-.006, -.02), (.006, -.02), (.006, .02), (-.006, .02)])).obroc('x', H); c.dodaj('brass', g.obroc('z', a)); c.dodaj('steel', B.dome(.012, .009).obroc('z', -H).przesun(.32, 0, -.075).obroc('z', a))
    # --- rurki powietrza: gładki łuk pod talerzykiem, nakrętki w osi rurki
    for id, s in (('rurL', 1), ('rurP', -1)):
        c = P[id]; c.b = []; L = B.krzywa([[s * -.085, 0, -.215], [s * -.075, 0, -.12], [s * -.02, 0, -.055], [s * .1, -.008, -.045], [s * .285, -.02, -.045]], krok=.025)
        c.dodaj('steel', B.przeciagnij(L, B.kolo(.056, 20)))
        for j, e in ((0, 1), (-1, -1)):
            d = (L[1] - L[0]) if j == 0 else (L[-2] - L[-1]); d = d / np.linalg.norm(d); c.dodaj('brass', szesc(.088, .06), na(L[j] + d * .055, d)); c.dodaj('brass', B.lathe([[.05, -.012], [.092, -.012], [.096, 0], [.092, .012], [.05, .012]]), na(L[j] + d * .012, d)); c.dodaj('brass', B.lathe([[.05, 0], [.074, 0], [.066, .03], [.056, .038]]), na(L[j] + d * .085, d))
        j = len(L) // 2; d = L[j + 1] - L[j]; c.dodaj('brass', B.lathe([[.05, -.022], [.066, -.022], [.07, -.01], [.07, .01], [.066, .022], [.05, .022]]), na(L[j], d / np.linalg.norm(d)))
    # --- korek z radełkiem
    c = P['korek']; c.b = []
    c.dodaj('brass', falisty([[0, -.02], [.16, -.02], [.168, -.012], [.168, .055], [.16, .066], [.135, .078], [.06, .082], [.05, .088], [.045, .102], [0, .106]], 192, lambda a, r, y: -.008 * (abs(((a * 48 / PI2) % 1) - .5) * 2) if r > .165 else 0 * a).obroc('x', H))
    c.dodaj('copper', B.lathe([[.12, -.044], [.186, -.044], [.19, -.036], [.19, -.028], [.186, -.02], [.12, -.02]]).obroc('x', H)); c.dodaj('brass', B.lathe([[.1, -.07], [.215, -.07], [.215, -.052], [.2, -.044], [.1, -.044]]).obroc('x', H))
    for i in range(3): a = i * PI2 / 3; c.dodaj('steel', B.dome(.012, .008).obroc('x', H).przesun(.2 * math.cos(a), .2 * math.sin(a), -.05))
    # --- płomień: płaski listek w osi knota
    c = P['plomien']; c.b = []
    c.dodaj('glow', B.lathe(gl([[0, -.12], [.075, -.08], [.12, .02], [.128, .11], [.088, .22], [.04, .34], [.013, .42], [0, .48]], .02), 32, 0).skaluj(1, 1, .42).obroc('y', -math.pi / 4))
