# Popiersia klientów: głowy budowane z pól odległości, w centymetrach. Twarz patrzy w stronę -Y.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from lib import *
from skimage.measure import marching_cubes
class F:
    def __init__(s, lo, hi, step):
        s.lo, s.st = np.array(lo, 'f4'), step; ax = [np.arange(a, b, step, dtype='f4') for a, b in zip(lo, hi)]; s.X, s.Y, s.Z = np.meshgrid(*ax, indexing='ij'); s.d = np.full(s.X.shape, 99, 'f4')
    def ell(s, c, r): p = [(q - w) / k for q, w, k in zip((s.X, s.Y, s.Z), c, r)]; l = np.sqrt(p[0] ** 2 + p[1] ** 2 + p[2] ** 2); return (l - 1) * min(r) * (.5 + .5 * np.clip(l, 0, 2) / 1)
    def cap(s, a, b, r1, r2=None):
        r2 = r1 if r2 is None else r2; a, b = np.array(a, 'f4'), np.array(b, 'f4'); ba = b - a; P = (s.X - a[0], s.Y - a[1], s.Z - a[2]); h = np.clip(sum(p * q for p, q in zip(P, ba)) / max(1e-6, (ba @ ba)), 0, 1); return np.sqrt(sum((p - q * h) ** 2 for p, q in zip(P, ba))) - (r1 + (r2 - r1) * h)
    def add(s, d, k=.8): h = np.clip(.5 + .5 * (s.d - d) / k, 0, 1); s.d = s.d * (1 - h) + d * h - k * h * (1 - h); return s
    def cut(s, d, k=.3): h = np.clip(.5 - .5 * (s.d + d) / k, 0, 1); s.d = s.d * (1 - h) - d * h + k * h * (1 - h); return s
    def both(s, f, c, *a, **k):
        for x in (-1, 1): f(x)
        return s
    def out(s, m, sc=.01):
        v, f, _, _ = marching_cubes(s.d, 0, spacing=(s.st,) * 3); v = (v + s.lo) * sc; return mesh(v, f[:, ::-1], m)
def ns(P, f, seed=0):  # gładki szum w 3D
    r = np.random.default_rng(seed).random((32, 32, 32)).astype('f4'); return nd.map_coordinates(r, [(p * f) % 32 for p in P], order=1, mode='wrap') - .5

def head(p, skin):
    g = lambda k, d: p.get(k, d); w, jaw, age = g('w', 1), g('jaw', 1), g('age', 0); f = F((-11, -15, -20), (11, 13, 14), .2); s = (-1, 1)
    f.add(f.ell((0, 1.2, 3.6), (7.4 * w, 9.2, 8)), .1); f.add(f.ell((0, -2.6, -2.6), (6 * w, 6.2, 8.2)), 2)
    for x in s:
        f.add(f.cap((x * 5.6 * w * jaw, 1, -5.2), (x * 1.6, -7, -10.1), 1.7, 1.6), 2.2); f.add(f.ell((x * 4.7 * w, -5.7, -2.5), (2.1, 2, 1.5)), 1.6 - g('cheek', 0) * .5)
        f.add(f.cap((x * 1.3, -8.5, 1.7), (x * 5, -6.8, 1.75), .95 * g('brow', 1), .8), 1.2)
        if g('gaunt', 0): f.cut(f.ell((x * 5.6 * w, -5.6, -6.2), (1.9, 2.3, 2.7)), 2.2 * g('gaunt', 0) + .4)
    f.add(f.ell((0, -7.4, -10), (2.1 * g('chin', 1), 1.8, 1.6)), 1.3)
    f.add(f.ell((0, -7.0, -6.4), (3, 2.2, 2.5)), 1.4)
    for x in s: f.cut(f.ell((x * 3.15, -9.4, .05), (2, 1.75, 1.35)), 1.3); f.add(f.ell((x * 3.15, -7.05, -.05), (1.75, 1.5, 1.4)), .35); f.cut(f.ell((x * 3.2, -8.8, -.1), (1.42, 1.5, .46 * g('eye', 1))), .1); f.cut(f.cap((x * 1.9, -8.75, .62), (x * 4.6, -7.9, .5), .13), .2)
    if age or g('bags', 0):
        for x in s: f.cut(f.cap((x * 2, -8.55, -1.35), (x * 4.2, -7.7, -1.5), .16), .35)
    n = g('nose', 1); nl = g('nlen', 1); f.add(f.cap((0, -8.3, 1.2), (0, -10.3 - .8 * n, -3.3 * nl), .62, .82), .9); f.add(f.ell((0, -10.6 - .85 * n, -3.75 * nl), (1 * g('nw', 1), 1, .85)), .55)
    if g('hook', 0): f.add(f.ell((0, -9.75 - .6 * n, -.9), (.62, .8, 1)), .5)
    for x in s: f.add(f.ell((x * 1.25 * g('nw', 1), -9.6, -4.05 * nl), (.78, 1, .72)), .4); f.cut(f.ell((x * .62 * g('nw', 1), -10.4 - .5 * n, -4.65 * nl), (.36, .55, .4)), .2)
    lp = g('lips', 1); sm = g('smile', 0)
    for x in s:
        f.add(f.cap((0, -9.25, -6.25), (x * 2.3, -8.15, -6.6 + sm), .42 * lp, .16), .3); f.add(f.cap((0, -9.1, -7.2), (x * 1.9, -8.2, -6.95 + sm * .8), .55 * lp, .2), .35); f.cut(f.cap((0, -9.75, -6.68), (x * 2.7, -8.35, -6.78 + sm * 1.2), .13), .16)
        f.cut(f.cap((x * 1.95, -9.4, -4.3), (x * 3.35, -8.1, -7.4), .1 + .16 * age), .5 + .3 * age)
        if age: f.cut(f.cap((x * 2.7, -8.3, -7.6), (x * 3, -7.3, -9.6), .2 * age), .4); f.cut(f.cap((x * 5.1, -6.9, .1), (x * 6.4, -5.4, .7), .12), .3); f.cut(f.cap((x * 5.1, -6.8, -.4), (x * 6.4, -5.2, -.8), .12), .3)
        f.add(f.ell((x * 7.35 * w, .9, -1), (.75, 1.7, 3 * g('ear', 1))), .5); f.cut(f.ell((x * 8.1 * w, .5, -.7), (.6, 1, 1.9)), .3)
    if age:
        for z in (4.6, 5.8, 7): f.cut(f.cap((-3.8, -7.4 + (z - 4.6) * .6, z), (0, -8.35 + (z - 4.6) * .5, z + .25), .12), .35); f.cut(f.cap((3.8, -7.4 + (z - 4.6) * .6, z), (0, -8.35 + (z - 4.6) * .5, z + .25), .12), .35)
    for x in (-.55, .55) if g('frown', 0) else (): f.cut(f.cap((x, -9.6, 1.2), (x * 1.3, -9.2, 3), .16), .35)
    nk = g('neck', 1); f.add(f.cap((0, 1.6, -7), (0, 3, -22), 5 * nk, 5.6 * nk), 1.4); [f.add(f.cap((x * 5.6, 2, -6), (x * 1.6, -2.4, -20), 1), 1.4) for x in s]
    if age: [f.cut(f.cap((x * 1.2, -3.8, -11.5), (x * 1.8, -2.4, -20), .5), .9) for x in s]
    f.d += ns((f.X, f.Y, f.Z), .9, 3) * .1 * (1 + age); o = f.out(skin); d = g('look', (0, 0))
    for x in s:
        ball(.0126, mat(.75, .15), (x * .0315, -.0705, -.0005)); a, b = d; c = Vector((a, -1, b)).normalized(); q = c.to_track_quat('Z', 'Y').to_euler(); at = Vector((x * .0315, -.0705, -.0005)) + c * .0112; lathe([(1e-5, .0018), (.0032, .0014), (.0061, 0)], mat(.05, .1), at, q); ball(.0011, mat(1, .5, 0, 6), at + c * .0016 + Vector((-.002, 0, .0022)))
    return o
def shell(f, w=1, th=.8, line=0, back=1): f.add(f.ell((0, 1.4, 3.8), (7.4 * w + th, 9.2 + th * back, 8 + th)), .1)
def groove(f, freq, amp, seed=1, stretch=(1, 1, .15)): f.d += ns((f.X * stretch[0], f.Y * stretch[1], f.Z * stretch[2]), freq, seed) * amp
def brows(m, th=.5, ang=0, z=2.2, thick=.42):
    f = F((-7, -12, -1), (7, -4, 6), .13)
    for x in (-1, 1): f.add(f.cap((x * 1.2, -9.4, z + ang), (x * 3.2, -8.9, z + .55), thick, thick * .95), .3); f.add(f.cap((x * 3.2, -8.9, z + .55), (x * 5.5, -7.1, z - .05), thick * .9, .12), .3)
    groove(f, 5, .35, 5, (1, .3, .3)); return f.out(m)
def body(m, sh=1, slope=0, step=.55, extra=None):
    f = F((-32, -18, -62), (32, 20, -9), step); f.add(f.ell((0, 3, -42), (18 * sh, 11, 26)), .1)
    for x in (-1, 1): f.add(f.cap((x * 5, 3.5, -17.5), (x * 17.5 * sh, 3, -24 - slope), 5, 5.6), 4); f.add(f.cap((x * 18 * sh, 3, -25 - slope), (x * 22 * sh, -1, -50), 5.6, 5), 3)
    if extra: extra(f)
    # fałdy materiału
    f.d += ns((f.X * .6, f.Y * .6, f.Z * .25 + abs(f.X) * .3), .33, 8) * 1.8; return f.out(m)
def collar(m, r=6.6, h=6, z=-19, tilt=.25, th=.9, gap=3.2, flare=1.3):  # postawiony kołnierz z rozcięciem z przodu
    f = F((-14, -13, z - 4), (14, 14, z + h + 3), .3); ang = np.arctan2(f.X, -(f.Y - 2.6)); R = np.hypot(f.X, f.Y - 2.6); t = np.clip((f.Z - z) / h, 0, 1); top = z + h - gap * np.exp(-(ang / .5) ** 2) * 1.6
    f.d = np.maximum(np.abs(R - (r + t * flare)) - th * .5, np.maximum(f.Z - top, z - 3 - f.Z)); f.d = np.maximum(f.d, .5 * (gap * .35 * (1 + t * 1.4) - np.abs(f.X)) * (f.Y < 0) - 9 * (f.Y >= 0)); return f.out(m)
