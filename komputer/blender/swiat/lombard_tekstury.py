"""Tekstury świata (numpy, scipy, Pillow; bez Blendera): python lombard_tekstury.py [nazwa…]
Wynik: Unreal/Import/Tekstury/T_s_<nazwa>_BC|_N|_ORM.png. Kafelkowe, chyba że napisano inaczej.
Mapy normalnych jak w materialy.py: OpenGL (zieleń w górę), import do Unreala odwraca zielony kanał, ORM: R okluzja, G szorstkość, B metaliczność."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
from scipy.spatial import cKDTree
K = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TEX = K + '/Unreal/Import/Tekstury'
CZCIONKI = os.environ.get('DZ_CZCIONKI', K + '/../fonts')


def szum(n, skala, ziarno, spad=1.8, asp=(1, 1), dol=0.0):
    """Kafelkowy szum z widma. skala: liczba cech na kafel (najgrubszych), asp: rozciągnięcie (x, y)"""
    nx, ny = n if isinstance(n, tuple) else (n, n); r = np.random.default_rng(ziarno); f = np.fft.rfft2(r.standard_normal((ny, nx)))
    kx = np.fft.rfftfreq(nx, 1 / nx) * asp[0]; ky = np.fft.fftfreq(ny, 1 / ny)[:, None] * asp[1] * nx / ny; k = np.hypot(kx, ky)
    w = np.where(k < skala, (k / skala) ** 2, (np.maximum(k, 1e-6) / skala) ** -spad); w[k == 0] = 0
    if dol: w *= np.exp(-(k / dol) ** 2)
    a = np.fft.irfft2(f * w, (ny, nx)); return (a - a.mean()) / (a.std() + 1e-9)


def g01(a, lo=-2, hi=2): return np.clip((a - lo) / (hi - lo), 0, 1)
def krok(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): t = t[..., None] if np.ndim(t) == 2 else t; return np.asarray(a) * (1 - t) + np.asarray(b) * t
def kol(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def komorki(n, pkt, ziarno):
    """Kafelkowy Woronoj: odległość do pierwszego i drugiego punktu oraz numer komórki"""
    nx, ny = n; r = np.random.default_rng(ziarno); p = r.random((pkt, 2)) * (nx, ny); q = np.concatenate([p + (i * nx, j * ny) for i in (-1, 0, 1) for j in (-1, 0, 1)])
    y, x = np.mgrid[0:ny, 0:nx]; d, i = cKDTree(q).query(np.stack([x.ravel(), y.ravel()], 1), k=2); return d[:, 0].reshape(ny, nx), d[:, 1].reshape(ny, nx), (i[:, 0] % pkt).reshape(ny, nx)


def normalna(h, sila):
    """h w pikselach wysokości"""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * sila; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * sila
    n = np.stack([-dx, dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n * .5 + .5  # OpenGL: zieleń = +v w górę


def mniej(a, k):
    """Uśrednia k x k pikseli"""
    return a if a is None or k == 1 else a.reshape(a.shape[0] // k, k, a.shape[1] // k, k, *a.shape[2:]).mean((1, 3))


MNIEJ = {'bruk': (2, 2), 'skora': (2, 2), 'blat': (1, 1), 'tynk': (1, 2), 'deski': (1, 2), 'drewno': (1, 2), 'druki': (1, 1), 'szyba': (1, 1)}  # dzielnik BC i N; reszta 512 px


def zapisz(nazwa, bc=None, h=None, sila=1, ro=None, met=None, ao=None, kw=5):
    os.makedirs(TEX, exist_ok=True); o = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); p = f'{TEX}/T_s_{nazwa}'; kb, kn = MNIEJ.get(nazwa, (2, 2))
    if bc is not None: o(np.round(np.clip(mniej(bc, kb), 0, 1) * 64) / 64).save(p + '_BC.png', optimize=True)
    if h is not None: q = normalna(mniej(nd.gaussian_filter(h, .55 * kn, mode='wrap'), kn) / kn, sila * 1.25); o(np.round((q - .5) * 255 / kw) * kw / 255 + 128 / 255).save(p + '_N.png', optimize=True)
    if ro is not None: z = np.zeros_like(ro); q = mniej(np.stack([ao if ao is not None else z + 1, ro, met if met is not None else z], -1), kb * 2 if kb * ro.shape[0] < 2048 and nazwa not in ('skora', 'bruk') else kb); o(np.round(q * 32) / 32).save(p + '_ORM.png', optimize=True)
    print(nazwa, *(f'{os.path.getsize(p + s) / 1e6:.2f}' for s in ('_BC.png', '_N.png', '_ORM.png') if os.path.exists(p + s)), 'MB', flush=True)


def rysy(n, ile, ziarno, dl=(20, 160), kat=None, gr=1):
    """Kafelkowe zadrapania 0..1"""
    r = np.random.default_rng(ziarno); im = Image.new('L', (n[0] * 3, n[1] * 3)); d = ImageDraw.Draw(im)
    for _ in range(ile):
        x, y = r.random(2) * n + n; a = r.random() * 6.28 if kat is None else r.normal(*kat); l = r.uniform(*dl); c = r.normal(0, .15); w = int(r.integers(40, 255)); P = [(x + l * t * np.cos(a + c * t), y + l * t * np.sin(a + c * t)) for t in np.linspace(0, 1, 8)]
        for i in (-1, 0, 1):
            for j in (-1, 0, 1): d.line([(u + i * n[0], v + j * n[1]) for u, v in P], fill=w, width=gr)
    return nd.gaussian_filter(np.asarray(im)[n[1]:2 * n[1], n[0]:2 * n[0]] / 255, .6, mode='wrap')


def drewno_h(n, ziarno, sloje=7, falowanie=1.0):
    """Rysunek słojów wzdłuż x. Zwraca (słoje 0..1, pory 0..1, włókna)"""
    ny = n[1]; y = np.arange(ny)[:, None] / ny; w = szum(n, 1.6, ziarno, 2.6, (2.4, 1.0), 12) * .022 * falowanie + szum(n, 5, ziarno + 1, 2.0, (5, 1), 60) * .006
    f = (y + w) * sloje; a = f + .23 * np.sin(6.283 * (f + .3)) + .12 * np.sin(12.566 * f + 2); a = a - np.floor(a); s = krok(0, .75, a) * (1 - krok(.8, 1, a))
    wl = szum(n, 90, ziarno + 2, 1.0, (22, 1)); return s, krok(.9, 2.6, szum(n, 60, ziarno + 3, .7, (26, 1))), wl


def t_drewno():
    """Stara ciemna dębina, 1 kafel = 100 cm, włókna wzdłuż U. Odcień nadaje kolor materiału"""
    n = (1024, 1024); s, p, w = drewno_h(n, 11, 17); m = szum(n, 3, 5, 1.6, (2, 1)); c = mix(kol('#8a5c38'), kol('#5a341c'), g01(s * 1.3 - .7 + .28 * w + .2 * m, -1, 1)); c = mix(c, kol('#2a160b'), p * .75); c = c * (1 + .06 * m + .05 * w)[..., None]
    r = rysy(n, 260, 6, (15, 220), (0, .5)); c = mix(c, kol('#a9805a'), r * .22); h = -p * 1.4 - r * .8 + w * .22 + s * .35; ro = np.clip(.46 + .1 * p + .07 * m + .05 * w + .14 * r, .2, 1); zapisz('drewno', c, h, 1.1, ro, ao=1 - .35 * p)


def t_blat():
    """Blat warsztatowy: gruba sosna i lata pracy. 1 kafel = 100 cm w U, 50 cm w V, włókna wzdłuż U"""
    n = (1024, 512); s, p, w = drewno_h(n, 31, 10, .8); m = szum(n, 3, 35, 1.7); c = mix(kol('#93633a'), kol('#66401f'), g01(s * 1.2 - .6 + .3 * w, -1, 1)); c = mix(c, kol('#23130a'), p * .7); c *= (1 + .09 * m)[..., None]
    br = krok(.3, 2.2, szum(n, 4, 36, 1.5)); c = mix(c, kol('#2b1a10'), br * .62); r = np.random.default_rng(8); im = Image.new('L', n); d = ImageDraw.Draw(im); im2 = Image.new('L', n); d2 = ImageDraw.Draw(im2); im3 = Image.new('L', n); d3 = ImageDraw.Draw(im3)
    for _ in range(3):  # ślady szklanek
        x, y, R = r.integers(60, 960), r.integers(60, 450), r.integers(34, 48); a = r.integers(0, 360); d.arc((x - R, y - R, x + R, y + R), int(a), int(a + r.integers(150, 350)), fill=int(r.integers(90, 200)), width=int(r.integers(2, 6)))
    for _ in range(7):  # przypalenia lutownicą i plamy oleju
        x, y, R = r.integers(30, 990), r.integers(30, 480), r.integers(3, 9); d2.ellipse((x - R, y - R * .7, x + R * r.uniform(1, 4), y + R * .7), fill=255)
    for _ in range(9): x, y, R = r.integers(70, 950), r.integers(70, 440), r.integers(10, 60); d3.ellipse((x - R, y - R * .8, x + R, y + R * .8), fill=int(r.integers(60, 220)))
    k = nd.gaussian_filter(np.asarray(im) / 255, 1.3); b = nd.gaussian_filter(np.asarray(im2) / 255, 2.2); o = nd.gaussian_filter(np.asarray(im3) / 255, 7) * g01(szum(n, 20, 3), -2, 1.2); q = rysy(n, 240, 37, (10, 170)); q2 = rysy(n, 32, 38, (30, 330), (0, 1), 2)
    c = mix(c, kol('#24140b'), k * .7); c = mix(c, kol('#0b0705'), b * .92); c = mix(c, kol('#1c110a'), o * .7); c = mix(c, kol('#b88d5e'), q * .3); c = mix(c, kol('#1d120b'), q2 * .55)
    ro = np.clip(.52 + .1 * p + .05 * w - .2 * o - .1 * br + .15 * q, .2, 1); zapisz('blat', c, -p * 1.5 - q * 1.1 - q2 * 2 - b * 1.5 + w * .25 + s * .5, 1.2, ro, ao=1 - .3 * p - .3 * b)


def t_deski():
    """Podłoga: jak drewno, ale wydeptana i przykurzona. 1 kafel = 100 cm"""
    n = (1024, 1024); s, p, w = drewno_h(n, 61, 15, 1.2); m = szum(n, 3, 65, 1.6); c = mix(kol('#6b4a31'), kol('#43291a'), g01(s * 1.3 - .7 + .35 * w, -1, 1)); c = mix(c, kol('#1b100a'), p * .8); br = krok(-.2, 2, szum(n, 5, 66, 1.4)); c = mix(c, kol('#1f1510'), br * .5); q = rysy(n, 420, 67, (10, 240), (0, .7)); c = mix(c, kol('#8f7252'), q * .33)
    zapisz('deski', c, -p * 1.8 - q * 1.2 + w * .3 + s * .6, 1.2, np.clip(.42 + .12 * p + .16 * br + .06 * m + .2 * q, .16, 1), ao=1 - .4 * p)


def t_tynk():
    """Stary malowany tynk z pęknięciami i zaciekami. 1 kafel = 200 cm"""
    n = (1024, 1024); m = szum(n, 3, 71, 1.7); g = szum(n, 40, 72, 1.2); d = szum(n, 9, 73, 1.5); d1, d2, _ = komorki(n, 26, 74); j = szum(n, 8, 75, 1.6); d1 = nd.map_coordinates(d2 - d1, np.mgrid[0:1024, 0:1024] + np.stack([szum(n, 10, 76, 1.4), szum(n, 10, 77, 1.4)]) * 9, order=1, mode='wrap'); pek = (1 - krok(.3, 2.6, d1)) * krok(.1, .9, j)
    odp = krok(1.75, 1.92, d + .2 * g + .4 * m); c = mix(kol('#6f6a58'), kol('#4e4d43'), g01(m + .25 * d)); c *= (1 + .035 * g)[..., None]; c = mix(c, kol('#777060'), odp); c = mix(c, kol('#2a2620'), pek * .8); brud = krok(.2, 2.3, szum(n, 4, 78, 1.6, (.8, .3))); c = mix(c, kol('#3a3225'), brud * .55)
    h = g * .35 + m * 1.2 - odp * 2.6 - pek * 3 + d * .3; zapisz('tynk', c, h, .9, np.clip(.78 + .08 * odp - .13 * brud + .03 * g, 0, 1), ao=1 - .5 * pek)


def t_cegla():
    """Mur z cegły, 1 kafel = 104 x 104 cm: 4 cegły na rząd, 16 rzędów"""
    N = 1024; n = (N, N); y, x = np.mgrid[0:N, 0:N].astype(float); x += szum(n, 14, 81, 1.4) * 1.2; y += szum(n, 14, 82, 1.4) * 1.0; W, H = N / 4, N / 16; rz = np.floor(y / H); xx = x + (rz % 2) * W / 2; i = np.floor(xx / W) % 4; u, v = xx % W, y % H; e = np.minimum(np.minimum(u, W - u), np.minimum(v, H - v)); ceg = krok(3.0, 7.5, e + .8 * szum(n, 60, 83, 1.2)); los = np.random.default_rng(84).random((16, 4, 3))[(rz % 16).astype(int), i.astype(int)]
    g = szum(n, 50, 85, 1.0); m = szum(n, 6, 86, 1.5); c = mix(kol('#6d3626'), kol('#3f211b'), los[..., 0]); c = mix(c, kol('#7d5a45'), (los[..., 1] > .86) * .6); c *= (1 + .09 * g + .06 * m)[..., None]; c = mix(kol('#5b554b') * (1 + .08 * g)[..., None], c, ceg); sadza = krok(-.3, 2.2, szum(n, 3, 87, 1.6, (1.6, .8))); c = mix(c, kol('#1a1614'), sadza * .6)
    h = ceg * (3 + los[..., 2] * 1.6) + g * .5 * ceg + m * .5; zapisz('cegla', c, h, .9, np.clip(.8 - .1 * sadza + .06 * (1 - ceg), 0, 1), ao=.55 + .45 * ceg)


def t_beton():
    """Beton i brudny tynk zewnętrzny, 1 kafel = 200 cm"""
    n = (1024, 1024); m = szum(n, 3, 91, 1.6); g = szum(n, 50, 92, 1.0); d = szum(n, 12, 93, 1.4); d1, d2, _ = komorki(n, 14, 94); pek = (1 - krok(.2, 1.8, d2 - d1 + 1.2 * d)) * krok(.3, 1.2, szum(n, 7, 95)); por = krok(2.0, 3.0, szum(n, 120, 96, .8)); zac = krok(.1, 2.2, szum(n, 9, 97, 1.4, (1, .14)))
    c = mix(kol('#6c6a65'), kol('#484744'), g01(m + .3 * d)); c *= (1 + .05 * g)[..., None]; c = mix(c, kol('#1f1d1b'), zac * .6); c = mix(c, kol('#141210'), np.maximum(pek, por) * .8); zapisz('beton', c, g * .4 + d * .8 + m - por * 2.4 - pek * 3, .9, np.clip(.74 - .22 * zac + .04 * g, .2, 1), ao=1 - .5 * np.maximum(pek, por))


def t_bruk():
    """Mokry bruk, 1 kafel = 300 cm. Kamienie w rzędach, kałuże w obniżeniach"""
    N = 2048; n = (N, N); y, x = np.mgrid[0:N, 0:N].astype(np.float32); RZ = 24; H = N / RZ;  dx, dy = szum(n, 26, 101, 1.6), szum(n, 26, 102, 1.6); x += dx * 3; y += dy * 3 + szum(n, 3, 110, 2) * 5; rz = np.floor(y / H).astype(int) % RZ; r = np.random.default_rng(103)
    los = r.random((RZ, 24, 3)); e = np.zeros((N, N), np.float32); nr = np.zeros((N, N), int)
    for k in range(RZ):
        a = np.r_[0, np.cumsum(r.uniform(.72, 1.35, 16))]; a = a / a[-1] * N + r.random() * N; M = rz == k; xx = (x[M] - a[0]) % N + a[0]; i = np.clip(np.searchsorted(a, xx) - 1, 0, 15); e[M] = np.minimum(xx - a[i], a[i + 1] - xx); nr[M] = i
    v = y % H; ev = np.minimum(v, H - v); R = 15.; qx, qy = np.maximum(R - e, 0), np.maximum(R - ev, 0); s = R - np.hypot(qx, qy); kam = krok(2.5, 13, s + dx * 1.2); wyp = np.clip(np.minimum(e, ev) / (H / 2), 0, 1) ** .55; L = los[rz, nr]; g = szum(n, 90, 104, 1.1); m = szum(n, 3, 105, 1.8); d = szum(n, 16, 106, 1.5)
    h = kam * (7 + 3.5 * L[..., 0]) + kam * wyp * 7 + d * .8 * kam + g * .35; wys = h / 18 + m * .22; woda = krok(.22, .02, wys); woda = np.maximum(woda, krok(.75, 1.6, -m + .3 * (1 - wys)) * krok(1.05, .75, wys)); woda = np.clip(woda, 0, 1)
    c = mix(kol('#46464a'), kol('#2d2d31'), L[..., 1]); c = mix(c, kol('#54473d'), (L[..., 2] > .82) * .6); c *= (1 + .09 * g + .08 * d)[..., None]; c = mix(kol('#1a1815') * (1 + .15 * g)[..., None], c, kam); c = mix(c * .62, kol('#0d0e10'), woda * .8)
    h2 = np.maximum(h, 0) * (1 - woda) + woda * 6.2; ro = np.clip(.34 + .05 * g + .18 * (1 - kam) - .13 * wyp * kam + .06 * m, .16, .8) * (1 - woda) + .035 * woda; zapisz('bruk', c, nd.gaussian_filter(h2, .7, mode='wrap'), .85, ro, ao=np.clip(.45 + .55 * kam + woda * .4, 0, 1))


def t_metal():
    """Malowana blacha: odpryski, rdza na brzegach odprysków, zadrapania. 1 kafel = 80 cm, farba biaława (kolor z materiału)"""
    n = (1024, 1024); d = szum(n, 9, 111, 1.4); g = szum(n, 70, 112, 1.0); m = szum(n, 3, 113, 1.6); a = d + .35 * g + .3 * m; od = krok(1.95, 2.02, a); rd = krok(1.35, 2.0, a) * (1 - od * .5); q = rysy(n, 380, 114, (8, 90)); c = mix(kol('#c9c6bd'), kol('#98948a'), g01(m + .3 * d)); c = mix(c, kol('#7a4a2c'), rd * .75); c = mix(c, kol('#3b2a22') * (1 + .2 * g)[..., None], od); c = mix(c, kol('#5e5a54'), q * .5)
    zapisz('metal', c, -od * 2.2 + g * .16 - q * .8 + od * g * .7, .9, np.clip(.42 + .05 * m + .4 * np.maximum(od, rd * .6) + .12 * q, .1, 1), met=np.clip(q * .4, 0, 1), ao=1 - .25 * od)


def t_plandeka():
    """Brezent w pasy, splot i zabrudzenia. 1 kafel = 100 cm"""
    n = (1024, 1024); y, x = np.mgrid[0:1024, 0:1024]; sp = np.sin(x * 6.283 / 6.4) * np.sin(y * 6.283 / 6.4); m = szum(n, 3, 121, 1.6); g = szum(n, 60, 122, 1.0); pas = ((x / 1024 * 5) % 1); pas = krok(.02, .035, pas) * (1 - krok(.5, .515, pas)); c = mix(kol('#a59a80'), kol('#6b1f1a'), pas); br = krok(-.2, 2.2, m + .25 * g); c = mix(c, kol('#2a231b'), br * .6); c *= (1 + .06 * sp + .05 * g)[..., None]
    zapisz('plandeka', c, sp * .7 + g * .4 + m * 2, .7, np.clip(.62 - .22 * br, .2, 1))


def t_szyba():
    """Krople i strugi deszczu na szybie, 1 kafel = 80 cm. Bez BC; szorstkość 0,05 szkło, wyżej zaparowanie"""
    N = 1024; r = np.random.default_rng(131); h = np.zeros((N, N))
    def kropla(x, y, R, w=1.0, ry=1.0):
        k = int(R * max(1, ry) + 2); X = np.arange(int(x) - k, int(x) + k + 1); Y = np.arange(int(y) - k, int(y) + k + 1); d = 1 - ((X[None] - x) / R) ** 2 - ((Y[:, None] - y) / (R * ry)) ** 2; q = np.sqrt(np.maximum(d, 0)) * R * w; ix = np.ix_(Y % N, X % N); h[ix] = np.maximum(h[ix], q)
    for _ in range(5200): kropla(*(r.random(2) * N), r.uniform(.9, 2.6), .7)
    for _ in range(900): kropla(*(r.random(2) * N), r.uniform(2.6, 5.5), .7, r.uniform(1, 1.25))
    for _ in range(46):  # strugi
        x, y, l = r.random() * N, r.random() * N, r.uniform(60, 520); R = r.uniform(3.5, 6.5); kropla(x, y, R * 1.3, .8, 1.35); q = x
        for t in np.arange(0, l, 1.6):
            q += r.normal(0, .28) + .25 * np.sin(t / 23 + x)
            if r.random() < .8 - .35 * t / l: kropla(q, y - t, R * (.62 - .4 * t / l), .55, 1.3)
    h = nd.gaussian_filter(h, .7, mode='wrap'); w = krok(.05, .6, h); para = g01(szum((N, N), 5, 132, 1.7), -1, 3); zapisz('szyba', None, h, 1.0, np.clip(.05 + .16 * para * (1 - w) - .03 * w, .02, 1))


def t_skora():
    """Skórzana mata na stół: jedna sztuka 104 x 64 cm, UV 0..1 (nie kafel)"""
    n = (2048, 1264); d1, d2, i = komorki(n, 26000, 141); zi = krok(0, 4.2, d2 - d1); m = szum(n, 3, 142, 1.6); g = szum(n, 160, 143, .8); d = szum(n, 14, 144, 1.4); y, x = np.mgrid[0:n[1], 0:n[0]]; kr = np.minimum(np.minimum(x, n[0] - x), np.minimum(y, n[1] - y)) / 100.; sr = np.exp(-(((x - n[0] * .5) / (n[0] * .26)) ** 2 + ((y - n[1] * .55) / (n[1] * .3)) ** 2))
    q = rysy(n, 420, 145, (12, 200)); q2 = rysy(n, 26, 146, (80, 420), None, 3); c = mix(kol('#5b3220'), kol('#3a1d12'), g01(m + .35 * d - sr * 1.2)); c = mix(c, kol('#7a4a30'), sr * .35 * g01(d)); r = np.random.default_rng(9); im = Image.new('L', n); dr = ImageDraw.Draw(im)
    for _ in range(12): X, Y, R = r.integers(0, n[0]), r.integers(0, n[1]), r.integers(14, 70); dr.ellipse((X - R, Y - R * .8, X + R, Y + R * .8), fill=int(r.integers(60, 200)))
    X, Y, R = 1640, 330, 78; dr.arc((X - R, Y - R, X + R, Y + R), 20, 320, fill=170, width=7); pl = nd.gaussian_filter(np.asarray(im) / 255, 5) * g01(szum(n, 24, 5), -2.4, 1)
    c = mix(c, kol('#1c0e09'), pl * .65); c *= (.86 + .14 * zi + .04 * g)[..., None]; c = mix(c, kol('#9a6a48'), q * .3); c = mix(c, kol('#1e100a'), q2 * .6); c = mix(c, kol('#24120b'), krok(.75, .0, kr) * .6)
    zapisz('skora', c, zi * 1.1 + d * .5 + m * 2 - q * .8 - q2 * 2.4 + g * .12, .8, np.clip(.5 - .13 * sr + .1 * (1 - zi) + .05 * d - .16 * pl + .1 * q, .15, 1), ao=.8 + .2 * zi)


def _font(nazwa, r):
    p = f'{CZCIONKI}/{nazwa}'
    return ImageFont.truetype(p, r) if os.path.exists(p) else ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', r)


def t_druki():
    """Atlas 4 x 4 (2048 px): plakaty, kartki, zdjęcia, etykiety, tarcze. Pola opisuje DRUKI w lombard_wspolne.py"""
    S = 512; im = Image.new('RGB', (2048, 2048), '#8c7f66'); d = ImageDraw.Draw(im); G, A, F = 'grenze.ttf', 'alegreya.ttf', 'gotisch.ttf'; r = np.random.default_rng(151)
    def pole(i, tlo): x, y = i % 4 * S, i // 4 * S; d.rectangle((x, y, x + S - 1, y + S - 1), fill=tlo); return x, y
    def t(x, y, s, f, z, c, a='mm'): d.text((x, y), s, font=_font(f, z), fill=c, anchor=a)
    def linie(x, y, w, n, c, odst=20):
        for k in range(n): d.line((x, y + k * odst, x + w * r.uniform(.55, 1), y + k * odst), fill=c, width=3)
    def twarz(x, y, k, c, tlo):
        d.ellipse((x - 60 * k, y - 88 * k, x + 60 * k, y + 70 * k), fill=c); d.rectangle((x - 28 * k, y + 50 * k, x + 28 * k, y + 110 * k), fill=c); d.polygon([(x - 130 * k, y + 190 * k), (x - 90 * k, y + 105 * k), (x + 90 * k, y + 105 * k), (x + 130 * k, y + 190 * k)], fill=c); d.polygon([(x + 5 * k, y - 88 * k), (x + 62 * k, y - 50 * k), (x + 62 * k, y + 60 * k), (x + 12 * k, y + 70 * k)], fill=tlo); d.ellipse((x - 105 * k, y - 62 * k, x + 105 * k, y - 36 * k), fill=c); d.rectangle((x - 56 * k, y - 120 * k, x + 56 * k, y - 50 * k), fill=c)
    x, y = pole(0, '#c9b98f'); d.rectangle((x + 18, y + 18, x + 494, y + 494), outline='#1b1612', width=6); t(x + 256, y + 90, 'ZAGINĄŁ', G, 96, '#7c1a16'); twarz(x + 256, y + 260, .75, '#2a231c', '#c9b98f'); t(x + 256, y + 452, 'widziany nocą', A, 40, '#1b1612')
    x, y = pole(1, '#1a2430'); [d.ellipse((x + 256 - q, y + 200 - q, x + 256 + q, y + 200 + q), outline='#d9a441', width=5) for q in range(30, 196, 26)]; d.rectangle((x + 60, y + 140, x + 452, y + 262), fill='#1a2430'); t(x + 256, y + 200, 'JAZZ', G, 150, '#e8d9b4'); t(x + 256, y + 415, 'co czwartek', A, 52, '#d9a441'); t(x + 256, y + 465, 'do ostatniego gościa', A, 40, '#e8d9b4')
    x, y = pole(2, '#8d1f1b'); t(x + 256, y + 120, 'SKUP', G, 170, '#efe3c4'); t(x + 256, y + 260, 'zegarów, radiów', A, 56, '#efe3c4'); t(x + 256, y + 325, 'i rzeczy z historią', A, 48, '#efe3c4'); t(x + 256, y + 430, 'CZYNNE NOCĄ', G, 70, '#1b1210')
    x, y = pole(3, '#d8cdb0'); t(x + 256, y + 60, 'KURIER NOCNY', F, 70, '#1d1a17'); d.line((x + 20, y + 105, x + 492, y + 105), fill='#1d1a17', width=4); t(x + 256, y + 145, 'Most znowu zamknięty', G, 48, '#1d1a17'); [linie(x + 24 + q * 160, y + 190, 140, 15, '#6e675a', 20) for q in range(3)]; d.rectangle((x + 184, y + 190, x + 332, y + 330), fill='#4a453d')
    x, y = pole(4, '#dccfae'); linie(x + 110, y + 70, 380, 20, '#4b5d86', 21); d.line((x + 90, y, x + 90, y + 511), fill='#a5453a', width=3)
    x, y = pole(5, '#e0d6bd'); [d.line((x + q, y, x + q, y + 511), fill='#a9bccb', width=1) for q in range(0, 512, 16)]; [d.line((x, y + q, x + 511, y + q), fill='#a9bccb', width=1) for q in range(0, 512, 16)]
    for q, R in ((190, 120), (380, 70)): d.ellipse((x + q - R, y + 230 - R, x + q + R, y + 230 + R), outline='#2b2b30', width=4); [d.line((x + q, y + 230, x + q + R * np.cos(a), y + 230 + R * np.sin(a)), fill='#2b2b30', width=2) for a in np.arange(0, 6.28, .785)]
    t(x + 256, y + 440, 'przekładnia 1 : 12', A, 44, '#7c1a16')
    for k, (c, e) in enumerate((('#8a7a62', '#1c1712'), ('#6f7378', '#15171a'))): x, y = pole(6 + k, '#ddd3bd'); d.rectangle((x + 34, y + 34, x + 478, y + 430), fill=c); twarz(x + 256, y + 230, 1.0, e, c); d.rectangle((x + 34, y + 431, x + 478, y + 511), fill='#ddd3bd')
    x, y = pole(8, '#d9caa0'); t(x + 256, y + 120, 'NAPRAWA', G, 104, '#1b1612'); d.line((x + 60, y + 190, x + 452, y + 190), fill='#1b1612', width=5); t(x + 256, y + 270, 'Płacisz, gdy działa.', A, 54, '#1b1612'); t(x + 256, y + 350, 'Nie pytam, skąd.', A, 54, '#1b1612'); t(x + 256, y + 440, 'Reklamacji brak', A, 38, '#7c1a16')
    x, y = pole(9, '#e6dcc0'); d.ellipse((x + 6, y + 6, x + 506, y + 506), fill='#ece3c8', outline='#2a2118', width=8); R = 196; [t(x + 256 + R * np.sin(k * np.pi / 6), y + 256 - R * np.cos(k * np.pi / 6), str(k or 12), G, 60, '#1b1612') for k in range(12)]; [d.line((x + 256 + 242 * np.sin(k * np.pi / 30), y + 256 - 242 * np.cos(k * np.pi / 30), x + 256 + 230 * np.sin(k * np.pi / 30), y + 256 - 230 * np.cos(k * np.pi / 30)), fill='#1b1612', width=3) for k in range(60)]; t(x + 256, y + 340, 'nocna zmiana', A, 30, '#1b1612')
    x, y = pole(10, '#23201c')  # skala przyrządu
    d.rounded_rectangle((x + 20, y + 120, x + 492, y + 392), 20, fill='#d8b36a'); [d.line((x + 50 + k * 10.3, y + 250, x + 50 + k * 10.3, y + (190 if k % 5 == 0 else 220)), fill='#1b1612', width=3) for k in range(41)]; [t(x + 50 + k * 51.5, y + 165, str(k * 10), A, 32, '#1b1612') for k in range(9)]; d.line((x + 40, y + 310, x + 472, y + 310), fill='#7c1a16', width=6); t(x + 256, y + 350, 'MILIAMPERY', A, 36, '#1b1612')
    x, y = pole(11, '#141312'); X = x  # grzbiety książek
    while X < x + 512:
        w = int(r.integers(26, 62)); c = ['#4d1c18', '#22334a', '#31402c', '#5d4526', '#2d2430', '#6b6250', '#1f1c1a'][r.integers(7)]; z = min(X + w - 3, x + 511); d.rectangle((X, y, z, y + 511), fill=c); [d.rectangle((X, y + q, z, y + q + 5), fill='#b08d4c') for q in (60, 80, 400, 440)]
        if z > X + 14 and r.random() < .5: d.rectangle((X + 5, y + 150, z - 5, y + 300), fill='#a8946a')
        X += w
    for k, (s, c, e) in enumerate((('KAWA', '#5b2a1a', '#e8d9b4'), ('GWOŹDZIE', '#c9b98f', '#1b1612'), ('HERBATA', '#24432f', '#e8d9b4'), ('OLEJ 40', '#c99a2e', '#1b1612'))): x, y = k % 2 * 256, 3 * S + k // 2 * 256; d.rectangle((x, y, x + 255, y + 255), fill=c); d.rectangle((x + 10, y + 70, x + 245, y + 186), outline=e, width=4); t(x + 128, y + 128, s, G, 46 if len(s) > 7 else 62, e)
    x, y = pole(13, '#cdbf9c')  # plan miasta
    for _ in range(26): a, b = r.integers(0, 512, 2); d.line((x + a, y, x + int(np.clip(a + r.integers(-200, 200), 0, 511)), y + 511), fill='#6b5a44', width=int(r.integers(2, 7))); d.line((x, y + b, x + 511, y + int(np.clip(b + r.integers(-120, 120), 0, 511))), fill='#6b5a44', width=int(r.integers(2, 7)))
    d.line([(x, y + 330), (x + 160, y + 290), (x + 330, y + 360), (x + 511, y + 300)], fill='#5f7f92', width=36); d.ellipse((x + 300, y + 140, x + 350, y + 190), outline='#a51c16', width=8)
    x, y = pole(14, '#e9e0c8'); [d.rectangle((x + 20, y + 18 + k * 98, x + 492, y + 104 + k * 98), outline='#8b7f68', width=2) or t(x + 40, y + 60 + k * 98, s, A, 42, '#2a2620', 'lm') for k, s in enumerate(('Zegary A–K', 'Zegary L–Z', 'Radia', 'Zabawki', 'Bez właściciela'))]
    x, y = pole(15, '#0d0c0d'); t(x + 256, y + 90, 'OTWARTE', G, 104, '#ffb231'); t(x + 256, y + 185, 'od zmierzchu', A, 48, '#e9e0cd'); t(x + 256, y + 340, 'ZAMKNIĘTE', G, 88, '#ff6a57'); t(x + 256, y + 430, 'gdy świta', A, 48, '#e9e0cd')
    a = np.asarray(im) / 255.; n = (2048, 2048); m = szum(n, 9, 152, 1.9); g = 0; br = krok(.1, 2.4, m); a = a * (1 + .03 * g + .04 * m)[..., None]; a = mix(a, kol('#3a2c1a'), br * .35); zapisz('druki', a)


if __name__ == '__main__':
    w = sys.argv[1:] or [k[2:] for k in list(globals()) if k.startswith('t_')]
    for k in w: globals()['t_' + k]()
