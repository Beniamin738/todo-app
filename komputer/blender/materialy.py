"""Materiały PBR dla Blendera i wypalanie kafelkowych tekstur do Unreal/Import/Tekstury.
W Blenderze: from materialy import material; material('brass'). Napisy (decal…): ustaw materialy.PRZEDMIOT = '<id>'."""
import glob, json, os
TU = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(TU); TEX = K + '/Unreal/Import/Tekstury'
MAT = json.load(open(K + '/dane/materialy.json')); PRZEDMIOT = None  # id przedmiotu, z którego pochodzą napisy
FARBA = None  # '#rrggbb': kolor lakieru w podglądzie; w grze kolor nadaje M_Przedmiot
SZKLO = {'glass', 'water', 'window', 'ruby', 'holo'}; SWIECI = {'glow': 2.5, 'glowC': 4, 'glowM': 4, 'holo': 1.5}
GOLE = {'glow', 'glowC', 'glowM', 'holo', 'ruby', 'water', 'w_czerwony', 'w_niebieski', 'w_żółty', 'w_zielony'}  # gładkie: bez tekstur, same parametry
KRYCIE = {'glass': .22, 'water': .5, 'window': .8, 'ruby': .92, 'holo': .55}
ascii_ = lambda s: s.translate(str.maketrans('ąćęłńóśźżĄĆĘŁŃÓŚŹŻ', 'acelnoszzACELNOSZZ'))
lin = lambda x: x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4
rgb = lambda c: [lin(int(c[i:i + 2], 16) / 255) for i in (1, 3, 5)]


def _obraz(sc, dane=False):
    import bpy
    im = bpy.data.images.load(sc, check_existing=True)
    if dane: im.colorspace_settings.name = 'Non-Color'
    return im


def _id():
    """Id przedmiotu: ze zmiennej PRZEDMIOT albo z nazw siatek SM_<id>_…"""
    import bpy
    if PRZEDMIOT: return PRZEDMIOT
    for m in reversed(bpy.data.meshes):
        q = m.name.split('_')
        if q[0] == 'SM' and len(q) > 2 and q[1] != 'mocowanie': return q[1]


def _napis(m, b, k):
    nt = m.node_tree; b.inputs['Roughness'].default_value = .5; b.inputs['Base Color'].default_value = (.02, .02, .02, 1)
    p = f'{K}/dane/napisy/{_id()}_{k}.png'
    if not os.path.exists(p): p = next(iter(sorted(glob.glob(f'{K}/dane/napisy/*_{k}.png'))), None)
    if not p: b.inputs['Alpha'].default_value = 0; return
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = _obraz(p); t.extension = 'EXTEND'; nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])


def material(k):
    """Materiał Blendera o nazwie k; bierze wypalone tekstury, a gdy ich nie ma, same parametry"""
    import bpy
    m = bpy.data.materials.get(k)
    if m: return m
    m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs
    if k.startswith('decal'): _napis(m, b, k); return m
    c, met, ro = (MAT.get(k) or ['#cfc4a8', 0, .6])[:3]; kol = [*rgb(FARBA if k == 'paint' and FARBA else c), 1]
    I['Base Color'].default_value = kol; I['Metallic'].default_value = 0 if k in SZKLO else met; I['Roughness'].default_value = ro; I['Alpha'].default_value = KRYCIE.get(k, 1)
    if k in SWIECI: I['Emission Color'].default_value = kol; I['Emission Strength'].default_value = SWIECI[k]
    p = [f'{TEX}/T_{ascii_(k)}_{q}.png' for q in ('BC', 'N', 'ORM')]
    if k in SWIECI or k in GOLE or not all(map(os.path.exists, p)): return m
    def tex(q, dane=False, gdzie=(0, 0)): t = nt.nodes.new('ShaderNodeTexImage'); t.image = _obraz(q, dane); t.location = gdzie; return t.outputs['Color']
    if not (k == 'paint' and FARBA): nt.links.new(tex(p[0], False, (-700, 300)), I['Base Color'])
    z = nt.nodes.new('ShaderNodeSeparateColor'); z.location = (-300, 0); nt.links.new(tex(p[2], True, (-700, 0)), z.inputs[0]); nt.links.new(z.outputs[1], I['Roughness'])
    if k not in SZKLO: nt.links.new(z.outputs[2], I['Metallic'])
    n = nt.nodes.new('ShaderNodeNormalMap'); n.location = (-300, -300); nt.links.new(tex(p[1], True, (-700, -300)), n.inputs['Color']); nt.links.new(n.outputs[0], I['Normal']); return m


# ---------------------------------------------------------------- wypalanie tekstur (numpy + PIL, bez bpy)
# Wszystko liczymy na torusie, więc kafelki nie mają szwów. 1 kafel = 20 cm siatki. u w prawo, v w górę (wiersz 0 = v 1).
# T_*_N: normalna w konwencji OpenGL (zielony = +v w górę); import do Unreala odwraca zielony kanał.
# T_*_ORM: R okluzja, G szorstkość, B metaliczność (liniowo). T_*_BC: sRGB.
def wypal(klucze=None, cel=TEX):
    import zlib
    import numpy as np
    from PIL import Image, ImageDraw
    os.makedirs(cel, exist_ok=True); PI = np.pi
    sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    L = lambda c: np.array(rgb(c), np.float32)
    mix = lambda a, b, t: a + (b - a) * (t[..., None] if np.ndim(t) == 2 else t)
    srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - .055)

    class Kafel:
        """Generatory faktur dla jednego materiału: n – bok w pikselach, ziarno losu zależy od klucza"""
        def __init__(s, k, n): s.n = n; s.R = np.random.default_rng(zlib.crc32(k.encode())); a = (np.arange(n) + .5) / n; s.u, s.v = np.meshgrid(a, 1 - a); s.fx = np.fft.rfftfreq(n, 1 / n)[None]; s.fy = np.fft.fftfreq(n, 1 / n)[:, None]
        def _filtr(s, w): w = np.array(w); w[0, 0] = 0; z = np.fft.irfft2(np.fft.rfft2(s.R.standard_normal((s.n, s.n))) * w, (s.n, s.n)); return (z / z.std()).astype(np.float32)
        def szum(s, f, szer=.5, ax=1, ay=1): F = np.hypot(s.fx * ax, s.fy * ay) + 1e-9; return s._filtr(np.exp(-np.log(F / f) ** 2 / (2 * szer ** 2)))  # pasmo wokół f okresów na kafel
        def chmury(s, f=2, b=1.7, ax=1, ay=1, gora=1e9): F = np.hypot(s.fx * ax, s.fy * ay) + 1e-9; return s._filtr(np.where(F >= f * .99, F, 1e9) ** -b * np.exp(-(F / gora) ** 2))
        def rozmyj(s, h, r): F = np.hypot(s.fx, s.fy) / s.n; return np.fft.irfft2(np.fft.rfft2(h) * np.exp(-2 * (PI * F * r) ** 2), h.shape).astype(np.float32)
        def probka(s, h, u, v):  # odczyt dwuliniowy z zawijaniem
            x = u * s.n - .5; y = (1 - v) * s.n - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x - i, y - j; n = s.n; g = lambda J, I: h[J % n, I % n]
            return (g(j, i) * (1 - a) + g(j, i + 1) * a) * (1 - b) + (g(j + 1, i) * (1 - a) + g(j + 1, i + 1) * a) * b
        def komorki(s, f, du=0, dv=0, roz=.9):  # Worley: odległość do 1. i 2. punktu (w komórkach), losowa liczba komórki
            P = s.R.random((f, f, 2)); C = s.R.random((f, f)); x, y = (s.u + du) * f, (s.v + dv) * f; i, j = np.floor(x).astype(int), np.floor(y).astype(int); d1 = np.full(x.shape, 9.); d2 = d1.copy(); c = np.zeros(x.shape)
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    q = P[(j + b) % f, (i + a) % f]; d = np.hypot(i + a + .5 + (q[..., 0] - .5) * roz - x, j + b + .5 + (q[..., 1] - .5) * roz - y); w = d < d1; d2 = np.where(w, d1, np.minimum(d2, d)); c = np.where(w, C[(j + b) % f, (i + a) % f], c); d1 = np.minimum(d1, d)
            return d1.astype(np.float32), d2.astype(np.float32), c.astype(np.float32)
        def kreski(s, ile, dl, gr=1., kat=None, roz=PI, luk=.0, jas=(60, 255), S=2):  # rysy i włókna; dl w częściach kafla, gr w pikselach
            n = s.n * S; im = Image.new('L', (n, n)); d = ImageDraw.Draw(im); R = s.R
            for _ in range(ile):
                x, y = R.random(2); a = (kat or 0) + R.uniform(-roz, roz); l = dl * R.uniform(.35, 1.4); z = R.normal(0, luk) if luk else 0; p = [(x, y)]; m = 8 if luk else 1
                for _ in range(m): a += z / m; x += l / m * np.cos(a); y += l / m * np.sin(a); p.append((x, y))
                g = int(R.uniform(*jas)); X = [q[0] for q in p]; Y = [q[1] for q in p]
                for ox in range(-int(np.floor(max(X))), 1 - int(np.floor(min(X)))):
                    for oy in range(-int(np.floor(max(Y))), 1 - int(np.floor(min(Y)))): d.line([((a_ + ox) * n, (b_ + oy) * n) for a_, b_ in p], fill=g, width=max(1, round(gr * S * R.uniform(.6, 1.3))))
            return np.asarray(im.resize((s.n, s.n), Image.BOX), np.float32) / 255
        def odciski(s, ile, r=.045):  # tłuste odciski palców: tylko do szorstkości
            o = np.zeros((s.n, s.n), np.float32); w = s.chmury(3, 1.6)
            for _ in range(ile):
                x, y, a = s.R.random(3); a *= 2 * PI; dx, dy = (s.u - x + .5) % 1 - .5, (s.v - y + .5) % 1 - .5; p, q = (dx * np.cos(a) + dy * np.sin(a)) / r, (-dx * np.sin(a) + dy * np.cos(a)) / r / .72
                e = np.hypot(p, q); d = np.hypot(p * 1.1, q + .25 + .25 * p * p) + .05 * w; o = np.maximum(o, sm(1, .55, e + .12 * w) * (.35 + .65 * sm(-.2, .5, np.sin(d * 34))) * s.R.uniform(.5, 1))
            return o
        def nachylenie(s, h, rms=None, mm=None):  # gradient (u, v); rms – średnie nachylenie, mm – wysokość jednostki w milimetrach
            gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; gy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / 2; k = rms / np.sqrt((gx ** 2 + gy ** 2).mean()) if rms else mm * s.n / 200; return np.stack([gx * k, gy * k], -1)

    def zapisz(nazwa, a, krok=1, barw=256):
        """krok – skok poziomów (liczba albo trójka) liczony od 128, barw – najwyżej tyle barw w palecie"""
        a = np.clip(np.round((a - 128) / np.array(krok)) * np.array(krok) + 128, 0, 255).astype(np.uint8); a[a >= 252] = 255; im = Image.fromarray(a, 'RGB'); z = a.astype(np.uint32); c, inv = np.unique(z[..., 0] << 16 | z[..., 1] << 8 | z[..., 2], return_inverse=True)
        if len(c) <= min(barw, 256): p = Image.fromarray(inv.reshape(a.shape[:2]).astype(np.uint8), 'P'); p.putpalette(np.stack([c >> 16, c >> 8 & 255, c & 255], -1).astype(np.uint8).ravel().tolist()); im = p  # paleta bez straty
        elif barw <= 256: im = im.quantize(barw, Image.Quantize.MEDIANCUT, kmeans=1, dither=Image.Dither.NONE)
        im.save(f'{cel}/.{nazwa}', 'PNG', optimize=True); os.replace(f'{cel}/.{nazwa}', f'{cel}/{nazwa}')  # podmiana w całości: inni mogą właśnie czytać

    # Każdy przepis zwraca: bc (liniowo), r, m, g (lista nachyleń), ao
    def metal(T, kol, r, m=1., szcz=.012, drob=.01, nalot=.25, cnal=None, rys=140, pal=2, ziarno=0, fala=.004):
        """szcz – szczotkowanie wzdłuż u, drob – drobna faktura bezkierunkowa, nalot – ściemnienie, rys – mikrorysy, pal – odciski"""
        c = L(kol); cn = L(cnal) if cnal else c * np.array([.62, .55, .48]); a, b = T.chmury(1, 2.2), T.chmury(5, 1.6); t = sm(-1.5, 3, a * .8 + b * .35) * nalot
        sz = T.szum(150, .6, ax=26) + .7 * T.szum(60, .5, ax=16); dr = T.szum(T.n * .22, .35); R1 = T.kreski(rys, .07, .55, luk=.5); R2 = T.kreski(max(rys // 9, 1), .13, .9, luk=.25); R_ = np.maximum(R1 * .6, R2)
        bc = mix(c, cn, t) * (1 + .035 * np.tanh(sz / 2) * min(szcz / .012, 2) + .02 * dr * (drob > .012) + .012 * b)[..., None] * (1 + .10 * R_)[..., None]
        ro = r * (1 + .035 * b + .07 * np.tanh(sz / 2) * min(szcz / .012, 1.5)) + .14 * t + .07 * R_ + (.07 * T.odciski(pal) if pal else 0)
        g = [T.nachylenie(sz, szcz), T.nachylenie(dr, drob), T.nachylenie(T.chmury(4, 2.2), fala), T.nachylenie(R_, mm=-.012)]
        if ziarno: g.append(T.nachylenie(T.szum(ziarno, .5) + .5 * T.szum(ziarno * 2, .4), .035))
        return dict(bc=bc, r=ro, m=m, g=g, ao=1.)

    def perlaz(T):
        """Perłowanie: rzędy nakładających się kółek, każde ze współśrodkowymi rysami, stąd skrzące klepsydry w świetle"""
        nx, ny = 20, 24; n = T.n; x, y = T.u * nx, T.v * ny; j0 = np.floor(y).astype(int); RR = .70; tab = T.szum(n * .30, .45)[:, :64]; tab = np.concatenate([tab, tab[:, :1]], 1); los = T.R.random((ny, nx, 3))
        sx, sy, odl, ton = (np.zeros((n, n)) for _ in range(4))
        for dj in (-1, 0, 1, 2):
            j = j0 + dj; pz = (j % 2) * .5; i0 = np.floor(x - pz).astype(int)
            for di in (-1, 0, 1, 2):
                i = i0 + di; q = los[j % ny, i % nx]; ex = (x - (i + .5 + pz + (q[..., 0] - .5) * .05)) / nx * 20; ey = (y - (j + .5 + (q[..., 1] - .5) * .05)) / ny * 20; d = np.hypot(ex, ey); w = d < RR
                t = np.clip(d / RR, 0, 1) * 20; k = np.floor(t).astype(int); wiersz = (j % ny) * nx + i % nx; f = t - k; z = tab[wiersz, k] * (1 - f) + tab[wiersz, k + 1] * f
                a = (.030 * z + .010 * np.sin(d / RR * PI)) * sm(0, .22, d / RR); e = np.maximum(d, .04); sx = np.where(w, ex / e * a, sx); sy = np.where(w, ey / e * a, sy); odl = np.where(w, d / RR, odl); ton = np.where(w, q[..., 2] + .35 * z, ton)
        b = T.chmury(3, 1.5); brzeg = sm(.86, 1, odl); bc = L('#cdc6b4') * (1 + .05 * (ton - .5) - .10 * brzeg + .015 * b)[..., None]; R_ = T.kreski(70, .05, .5, luk=.4)
        return dict(bc=mix(bc, L('#a58f68'), .10 * sm(0, 2.5, b)), r=.22 + .03 * (ton - .5) + .05 * brzeg + .02 * b + .05 * R_, m=1., g=[-np.stack([sx, sy], -1), T.nachylenie(R_, mm=-.01)], ao=1 - .15 * brzeg)

    def odlew(T, kol, r, m, wys=.10, jasne=None, f=110, nal=.3):
        """Odlew z formy piaskowej: ziarno, dołki, grzbiety przetarte dłonią"""
        a, b = T.szum(f, .5), T.szum(f * 2.3, .4); h = a + .45 * b - .8 * sm(1.4, 2.8, T.szum(f * .7, .3)) * 2; w = T.chmury(2, 1.5); c = L(kol); hh = h / h.std()
        bc = c * (1 + .16 * np.tanh(hh * .7) + .08 * w)[..., None]; bc = mix(bc, c * np.array([1.0, .72, .5]), nal * sm(.4, 2.2, T.chmury(4, 1.4)))
        prz = sm(.7, 2.2, hh + .5 * w); bc = mix(bc, L(jasne) if jasne else c * 1.7, .5 * prz)
        return dict(bc=bc, r=r + .06 * w * .5 - .12 * prz + .07 * sm(0, -2, hh), m=m, g=[T.nachylenie(h, wys), T.nachylenie(T.chmury(3, 2), .012)], ao=1 - .35 * sm(0, -2.5, hh))

    def sniedz(T, met, tlen, r1, r2, ile, m2, wys=.05, szcz=.01):
        """Metal pod plamami tlenku: ile 0..1 to udział nalotu"""
        w = .75 * T.chmury(2, 1.9) + .45 * T.szum(34, .8); f = T.szum(120, .6); w = w + .3 * f; prog = np.quantile(w, 1 - ile); t = .18 + .82 * sm(prog - 1.5, prog + 1.3, w); b = T.chmury(8, 1.2); R_ = T.kreski(160, .06, .6, luk=.5)
        t = t * (1 - .5 * R_); bc = mix(L(met) * (1 + .05 * b)[..., None], L(tlen) * (1 + .20 * b + .10 * f)[..., None], t)
        return dict(bc=bc, r=r1 + (r2 - r1) * t + .03 * b + .05 * R_, m=1 + (m2 - 1) * t, g=[T.nachylenie(T.szum(150, .6, ax=26), szcz), T.nachylenie(t * (1 + .5 * f), wys), T.nachylenie(R_, mm=-.015)], ao=1 - .06 * t)

    def drewno(T, kol, r, sloje, fala, pory, dlpor, jasne, ciemne, promienie=0, pol=.0):
        """Deska: pole słojów z falą układa się w rzazy stycznych słojów, pory gęstsze w drewnie wczesnym"""
        w = T.chmury(1, 2.6, ax=3.2, ay=1, gora=26); w2 = T.szum(5, .5, ax=5); fi = sloje * T.v + fala * w + .22 * w2 + .05 * T.szum(60, .5, ax=14); i = np.floor(fi).astype(int); x = fi - i; los = T.R.random((sloje, 3)); q = los[i % sloje]; q2 = los[(i + 1) % sloje]
        late = sm(.25, .97, x) ** (1.2 + q[..., 0]) * (.55 + .65 * q[..., 1]); late *= 1 - sm(.965, 1, x); fib = T.szum(210, .55, ax=34); fib2 = T.szum(70, .5, ax=22); pas = T.chmury(2, 1.4, ax=7)
        P = T.szum(T.n * .21, .33, ax=dlpor); wcz = 1 - sm(.0, .42, x); gest = .25 + .75 * wcz if promienie or pory > 1 else 1.; prog = 2.35 - .95 * pory * gest * .75; por = sm(prog, prog + .5, P) * (.6 + .4 * sm(-1, 1, T.szum(90, .4, ax=6)))
        t = np.clip(.42 + .40 * late + .07 * fib + .09 * fib2 + .10 * pas + .10 * (q[..., 2] - .5), 0, 1.3); bc = mix(L(jasne), L(ciemne), np.clip(t, 0, 1))
        if promienie: pr = sm(2.2, 2.9, T.szum(60, .35, ax=5)); bc = mix(bc, L(ciemne) * .6, .5 * pr * promienie)
        bc = bc * (1 - .62 * por)[..., None]; bc = bc * (L(kol) / bc.mean((0, 1))) ** .85; R_ = T.kreski(60, .08, .6, luk=.4)
        return dict(bc=bc, r=r + .20 * por + .04 * fib - .05 * late + .02 * pas + .06 * R_ + .05 * T.odciski(2) * (r < .5), m=0., g=[T.nachylenie(por, mm=-.11 * (1 - pol)), T.nachylenie(fib, .022 * (1 - pol)), T.nachylenie(late, mm=.05 * (1 - pol)), T.nachylenie(R_, mm=-.012)], ao=1 - .45 * por)

    def tworzywo(T, kol, r, skorka=.006, wtr=0., rys=90, pal=2, drob=.004, m=0., czyste=.02):
        """Tworzywo, emalia, lakier: ledwo widoczna skórka pomarańczy, mikrorysy i odciski w szorstkości"""
        b = T.chmury(2, 1.5); R_ = np.maximum(.55 * T.kreski(rys, .05, .5, luk=.6), T.kreski(max(rys // 12, 1), .1, .8, luk=.3)); c = L(kol); w = T.szum(9, .7, ax=2.2)
        bc = c * (1 + czyste * b + wtr * w + .05 * R_)[..., None]
        return dict(bc=bc, r=r * (1 + .05 * b) + .09 * R_ + .10 * T.odciski(pal), m=m, g=[T.nachylenie(T.szum(55, .5), skorka), T.nachylenie(T.szum(T.n * .2, .4), drob), T.nachylenie(R_, mm=-.008)], ao=1.)

    def bakelit(T):
        w = T.chmury(2, 1.9); w2 = T.chmury(3, 1.7); z = np.sin(3.2 * w + 1.4 * w2); d = tworzywo(T, '#2e1a12', .26, .007, rys=130, pal=3); ps = sm(1.6, 2.6, T.szum(130, .5)); bc = mix(L('#28150e'), L('#3f2315'), sm(-.6, 1.2, z + .3 * T.szum(20, .7)) * .8); d['bc'] = mix(bc, L('#7a4a2a'), .35 * ps); return d

    def splot(T, fu, fv, skos=False):
        x, y = T.u * fu, T.v * fv; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = np.sqrt(np.clip(1 - (2 * (x - i) - 1) ** 2, 0, 1)), np.sqrt(np.clip(1 - (2 * (y - j) - 1) ** 2, 0, 1))
        s = np.cos(PI / 2 * (x + y) - PI / 4) * 1.5 if skos else np.cos(PI * (x - .5 - i)) * np.cos(PI * (y - .5 - j)) * np.where((i + j) % 2, 1, -1)
        o, w = a * (.55 + .45 * np.clip(s, -1, 1)), b * (.55 - .45 * np.clip(s, -1, 1)); return np.maximum(o, w), o > w, i, j

    def tkanina(T, kol, r, f, roz=.12, wys=.30, wl=.12):
        du, dv = T.chmury(3, 2) * .0016, T.chmury(3, 2) * .0016; u, v = T.u, T.v; T.u, T.v = u + du, v + dv; h, os_, i, j = splot(T, f, f); T.u, T.v = u, v; p1, p2 = T.R.normal(0, 1, f), T.R.normal(0, 1, f); nit = np.where(os_, p1[i % f], p2[j % f]); w = T.szum(T.n * .2, .5)
        bc = L(kol) * np.clip((.55 + .62 * h) * (1 + roz * nit + wl * w * .6 + .05 * T.chmury(2, 1.5)), .1, 2.5)[..., None]; bc *= L(kol) / bc.mean((0, 1))
        return dict(bc=bc, r=r + .02 * w, m=0., g=[T.nachylenie(h, wys), T.nachylenie(w, .10)], ao=.45 + .55 * sm(.05, .8, h))

    def aksamit(T):
        w = T.chmury(1, 2.4); f = T.szum(T.n * .24, .35); s = sm(-2, 2.2, w); bc = L('#4f1826') * (.72 + .55 * s + .18 * f)[..., None]; return dict(bc=bc, r=.9 + .04 * f, m=0., g=[T.nachylenie(f, .24), T.nachylenie(w, .05)], ao=.88 + .06 * np.clip(f, -2, 2))

    def skora(T, kol, r, f=62, wys=.16):
        du, dv = T.szum(9, .6) * .005, T.szum(9, .6) * .005; a1, a2, c = T.komorki(f, du, dv); b1, b2, _ = T.komorki(int(f * 2.3), du, dv); h = .7 * sm(0, .42, a2 - a1) + .22 * sm(0, .4, b2 - b1) + .10 * (c - .5); fal = T.szum(7, .4, ax=.6, ay=1.6); z = sm(1.0, 2.1, -np.abs(fal) * 9 + 2.4) * sm(-.2, 1.2, T.chmury(2, 1.6)); h -= .35 * z; w = T.chmury(2, 1.5); prz = sm(.6, 1, h) * sm(.0, 2.2, w)
        bc = L(kol) * (.74 + .34 * h + .06 * w + .03 * (c - .5))[..., None]; bc = mix(bc, L(kol) * np.array([2.0, 1.6, 1.4]), .28 * prz)
        return dict(bc=bc, r=r + .05 - .17 * sm(.4, 1, h) - .08 * prz, m=0., g=[T.nachylenie(h, wys), T.nachylenie(T.szum(T.n * .2, .4), .03)], ao=.62 + .38 * sm(0, .7, h))

    def guma(T, r=.80):
        f = T.szum(T.n * .2, .4); w = T.chmury(2, 1.4); R_ = T.kreski(110, .05, .8, luk=.4); pyl = sm(.6, 2.6, w + .4 * T.szum(40, .6)); bc = mix(L('#2a2829') * (1 + .08 * f)[..., None], L('#55504a'), .16 * pyl + .12 * R_); return dict(bc=bc, r=r + .05 * pyl - .05 * sm(0, 2, -w), m=0., g=[T.nachylenie(f, .055), T.nachylenie(R_, mm=-.02)], ao=1.)

    def papier(T):
        a, b = T.kreski(1500, .02, .6, luk=1.6), T.kreski(1500, .02, .6, luk=1.6); w = T.chmury(2, 1.4); f = T.szum(90, .7); pl = sm(1.5, 2.6, T.szum(26, .6)) * sm(0, 1.5, T.chmury(2, 1.6)); bc = L('#b59b6a') * (1 + .07 * w + .04 * f - .13 * a + .10 * b)[..., None]; bc = mix(bc, L('#7d5526'), .35 * pl); return dict(bc=bc, r=.75 + .04 * f - .08 * pl, m=0., g=[T.nachylenie(a - b + .4 * f, .05)], ao=1.)

    def pcb(T):
        """Płytka: soldermaska nad ścieżkami, przelotki z cyną, przez środek prześwituje włókno szklane"""
        S = 2048 // T.n; n = T.n * S; N = 80; im = Image.new('L', (n, n)); d = ImageDraw.Draw(im); K_ = n / N; zaj = np.zeros((N, N), bool); R = T.R; vi = []; KIER = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
        for _ in range(620):
            x, y = R.integers(0, N, 2)
            if zaj[y, x]: continue
            k = R.integers(0, 4) * 2; pt = [(x, y)]; zaj[y, x] = True; gr = 5 if R.random() < .86 else 11
            for _ in range(R.integers(4, 30)):
                if R.random() < .2: k = (k + R.choice([-1, 1])) % 8
                X, Y = pt[-1][0] + KIER[k][0], pt[-1][1] + KIER[k][1]
                if zaj[Y % N, X % N]: break
                zaj[Y % N, X % N] = True; pt.append((X, Y))
            if len(pt) < 4: continue
            for ox in (-1, 0, 1):
                for oy in (-1, 0, 1): d.line([((a + .5 + ox * N) * K_, (b + .5 + oy * N) * K_) for a, b in pt], fill=255, width=gr, joint='curve')
            vi += [(pt[0][0] % N, pt[0][1] % N), (pt[-1][0] % N, pt[-1][1] % N)]
        v1, v2 = Image.new('L', (n, n)), Image.new('L', (n, n)); d1, d2 = ImageDraw.Draw(v1), ImageDraw.Draw(v2)
        for a, b in vi: c = ((a + .5) * K_, (b + .5) * K_); d.circle(c, 9, fill=255); d1.circle(c, 7.5, fill=255); d2.circle(c, 3.4, fill=255)
        t, p, o = (np.asarray(q.resize((T.n, T.n), Image.BOX), np.float32) / 255 for q in (im, v1, v2)); t = T.rozmyj(t, .7); w = T.chmury(2, 1.5); spl = splot(T, 160, 160)[0]
        bc = mix(L('#0f2f23') * (1 + .10 * (spl - .6))[..., None], L('#23604a'), t * .85) * (1 + .05 * w)[..., None]; bc = mix(bc, L('#b9b6ac'), p); bc = mix(bc, L('#0c0d0c'), o)
        return dict(bc=bc, r=.34 + .03 * w + .02 * p + .08 * T.odciski(2), m=np.clip(p - o, 0, 1), g=[T.nachylenie(t, mm=.10), T.nachylenie(o, mm=-.2), T.nachylenie(T.szum(60, .5), .008)], ao=1 - .6 * o)

    def wegiel(T):
        f = 56; h, os_, i, j = splot(T, f, f, True); x, y = T.u * f % 1 - .5, T.v * f % 1 - .5; wl = np.where(os_, T.szum(200, .4, ay=26), T.szum(200, .4, ax=26)); g = np.stack([np.where(os_, x, 0), np.where(os_, 0, y)], -1) * .34; bc = L('#1b1c20') * (np.where(os_, 1.25, .8) + .16 * wl)[..., None]
        return dict(bc=bc, r=.33 + .03 * wl + .10 * T.odciski(2), m=.35, g=[g, T.nachylenie(wl, .05)], ao=.8 + .2 * sm(.1, .7, h))

    def mika(T):
        c = np.zeros((T.n, T.n), np.float32); g = []
        for f in (4, 7, 11): d = T.szum(6, .6) * .018; a1, a2, q = T.komorki(f, d, T.szum(6, .6) * .018); c += (q - .5); g.append(T.nachylenie(T.rozmyj(q, 1.2), mm=.06))
        w = T.chmury(3, 1.5); bc = mix(L('#8a6d3c'), L('#c9ae78'), np.clip(.5 + .20 * c + .08 * w, 0, 1)); pk = sm(2.2, 3, T.szum(60, .5)); return dict(bc=mix(bc, L('#4b3417'), .7 * pk), r=.24 + .06 * np.abs(c) + .03 * w, m=.1, g=g + [T.nachylenie(T.szum(20, .6), .02)], ao=1.)

    def kamien(T):
        w, b = T.chmury(2, 1.5), T.chmury(6, 1.1); f = T.szum(230, .5); du = T.szum(4, .6) * .03; a1, a2, q = T.komorki(5, du, T.szum(4, .6) * .03); zy = sm(.05, .0, a2 - a1 + .02 * f) * sm(.0, 1.2, T.chmury(2, 1.6)); do = sm(1.7, 2.8, T.szum(70, .7)); bc = L('#c9bda4') * (1 + .09 * w + .07 * b + .05 * f)[..., None]; bc = mix(bc, L('#94805c'), .45 * zy + .4 * do); bc = mix(bc, L('#e6dfce'), .5 * sm(1.6, 2.6, T.szum(110, .6)))
        return dict(bc=bc, r=.82 + .04 * f - .06 * sm(0, 2, w), m=0., g=[T.nachylenie(f + b, .055), T.nachylenie(do, mm=-.25), T.nachylenie(zy, mm=-.05)], ao=1 - .4 * do)

    def glina(T):
        w = T.chmury(2, 1.6); tok = T.szum(24, .7, ax=9); f = T.szum(220, .5); zi = sm(2., 2.8, T.szum(150, .4)); bc = L('#6a3a2a') * (1 + .10 * w + .02 * tok + .06 * f)[..., None]; bc = mix(bc, L('#b08a6a'), .5 * zi); bc = mix(bc, L('#a98c78'), .22 * sm(.8, 2.4, w)); return dict(bc=bc, r=.78 + .03 * f, m=0., g=[T.nachylenie(tok, .018), T.nachylenie(f, .06)], ao=1.)

    def chleb(T):
        d = T.szum(8, .6) * .01; a1, a2, c = T.komorki(76, d, -d); b1, b2, e = T.komorki(34, d, d); po = np.maximum(sm(.36, .12, a1) * (c > .35), sm(.40, .16, b1) * (e > .62)); w = T.chmury(2, 1.5); f = T.szum(150, .7); bc = mix(L('#bd8c55'), L('#74451f'), sm(-.8, 1.8, w + .2 * f)); bc = mix(bc, L('#dcc096'), .5 * po); return dict(bc=bc * (1 - .35 * po * sm(.2, 1, po))[..., None], r=.9, m=0., g=[T.nachylenie(T.rozmyj(po, 1.2), mm=-.55), T.nachylenie(f, .12)], ao=1 - .55 * po)

    def kawa(T):
        d = T.szum(30, .5) * .003; a1, a2, c = T.komorki(70, d, d); b1, b2, e = T.komorki(120, d, -d); h = np.maximum((1 - a1) * (.6 + .6 * c), (1 - b1) * (.5 + .6 * e)); bc = mix(L('#1f100a'), L('#5a3520'), sm(.4, 1.1, h) * (.5 + .5 * c)); return dict(bc=bc, r=.88 - .15 * sm(.8, 1.1, h), m=0., g=[T.nachylenie(h, .55)], ao=.35 + .65 * sm(.35, .9, h))

    def wata(T):
        z = [T.kreski(900, .09, 1.1, luk=2.6, S=1) for _ in range(4)]; h = sum(z) + .6 * T.chmury(3, 1.5); h = h / h.std(); bc = L('#cfc6b2') * (1 + .10 * np.clip(h, -2, 2))[..., None]; return dict(bc=bc, r=1., m=0., g=[T.nachylenie(h, .11), T.nachylenie(T.szum(11, .6), .16)], ao=.75 + .1 * np.clip(h, -2, 2))

    def lina(T, kol='#c8a870'):
        k = 26; f = k * (T.u + T.v) + .03 * T.szum(8, .5); x = f % 1; h = np.sqrt(np.clip(1 - (2 * x - 1) ** 2, 0, 1)); q = T.kreski(5200, .045, .7, kat=PI * .25 + .25, roz=.22, luk=.2); bc = L(kol) * (.45 + .6 * h + .5 * (q - .35) + .05 * T.chmury(3, 1.4))[..., None]; return dict(bc=bc, r=.93, m=0., g=[T.nachylenie(h, .5), T.nachylenie(q, .22)], ao=.3 + .7 * sm(0, .7, h))

    def wlosy(T): a, b = T.szum(170, .5, ay=30), T.szum(40, .6, ay=14); return dict(bc=L('#4d2c1e') * (1 + .22 * a * .6 + .22 * b)[..., None], r=.48 + .05 * a, m=0., g=[T.nachylenie(a + b, .28)], ao=.85 + .07 * np.clip(b, -2, 2))

    def szklo(T, kol, r=.05): R_ = T.kreski(50, .06, .5, luk=.4); w = T.chmury(2, 1.7); return dict(bc=L(kol) * np.ones((T.n, T.n, 1)), r=r + .05 * R_ + .17 * T.odciski(3) + .02 * sm(.5, 2.4, w), m=0., g=[T.nachylenie(T.chmury(2, 2.4), .003), T.nachylenie(R_, mm=-.006)], ao=1.)

    def lakier(T):  # paint: barwę daje gra, więc kolor zostaje biały
        d = tworzywo(T, '#ffffff', .32, .010, rys=110, pal=3, m=.0); d['bc'] = np.ones((T.n, T.n, 3)); return d

    G, P, D, S2 = 1024, 512, 256, 64  # boki tekstur
    c0 = lambda k: MAT[k][0]
    PRZ = {  # klucz: (bok, przepis[, mały bok koloru])
        'steel': (G, lambda T: metal(T, '#bcbfc0', .28, szcz=.013, nalot=.16, cnal='#8d8a84', rys=170)),
        'chrome': (P, lambda T: metal(T, '#d6d9db', .085, szcz=0.0008, drob=.0015, nalot=.03, rys=70, pal=4, fala=.0015)),
        'nickel': (G, lambda T: metal(T, '#cbc4b4', .24, szcz=.006, drob=.007, nalot=.22, cnal='#a89d86', rys=150, pal=3)),
        'perlaz': (G, perlaz),
        'brass': (G, lambda T: metal(T, '#d3bb80', .26, szcz=.022, nalot=.34, cnal='#94733f', rys=150)),
        'gold': (P, lambda T: metal(T, '#ecc87c', .18, szcz=.004, drob=.006, nalot=.16, cnal='#c0924a', rys=80)),
        'copper': (G, lambda T: metal(T, '#d99c7c', .28, szcz=.012, nalot=.42, cnal='#7a4028', rys=140)),
        'bronze': (P, lambda T: metal(T, '#b08e60', .36, szcz=.008, drob=.02, nalot=.55, cnal='#6a4e30', ziarno=105)),
        'blued': (G, lambda T: niebieska(T)),
        'alu': (P, lambda T: metal(T, '#d3d6da', .32, szcz=.004, drob=.026, nalot=.10, cnal='#a3a6aa', rys=110)),
        'blacha': (P, lambda T: metal(T, '#a2a5a4', .37, szcz=.010, drob=.015, nalot=.40, cnal='#6f6e69', rys=260, fala=.012)),
        'olow': (D, lambda T: sniedz(T, '#8e9096', '#5e6064', .42, .62, .6, .6, .03)),
        'glowN': (D, lambda T: metal(T, '#8b8071', .38, m=.9, szcz=.01, drob=.02, nalot=.5, cnal='#5a4a44', rys=40, pal=0)),
        'iron': (G, lambda T: odlew(T, '#626260', .47, .9, .085, jasne='#a9a9a6')),
        'stmos': (G, lambda T: sniedz(T, '#b89a62', '#5c4828', .32, .50, .45, .6, .03, .02)),
        'mosiadz': (P, lambda T: sniedz(T, '#c7a562', '#74572b', .38, .62, .55, .2, .04, .014)),
        'stbraz': (P, lambda T: odlew(T, '#54432a', .48, .85, .06, jasne='#9a7844', f=105)),
        'patina': (P, lambda T: sniedz(T, '#7d6238', '#5b8574', .45, .74, .66, .05, .09, .004)),
        'drut': (D, lambda T: metal(T, '#8a4020', .26, m=.75, szcz=.003, drob=.006, nalot=.25, cnal='#55220f', rys=30, pal=0)),
        'oak': (G, lambda T: drewno(T, '#4a2f1e', .56, 17, 3.2, 1.35, 13, '#8a6240', '#3f2513', promienie=1)),
        'walnut': (G, lambda T: drewno(T, '#452718', .40, 11, 3.6, .95, 10, '#7a4d30', '#29150c', pol=.45)),
        'wood': (G, lambda T: drewno(T, '#6d3f25', .46, 13, 2.6, .62, 6, '#96603a', '#57301a', pol=.35)),
        'bakelit': (G, bakelit), 'paint': (G, lakier, S2), 'pcb': (G, pcb), 'carbon': (G, wegiel), 'leather': (P, lambda T: skora(T, '#3f342f', .64, 84, .13)),
        'plotno': (P, lambda T: tkanina(T, '#232021', .92, 96)), 'cloth': (P, lambda T: tkanina(T, '#c9a366', .95, 48, .16, .42, .2)), 'velvet': (P, aksamit), 'rope': (P, lina), 'hair': (D, wlosy), 'wata': (P, wata),
        'rubber': (P, guma), 'papier': (P, papier), 'mika': (P, mika), 'stone': (P, kamien), 'clay': (P, glina), 'bread': (P, chleb), 'coffee': (P, kawa),
        'podklad': (D, lambda T: odlew(T, '#54544c', .76, 0., .05, jasne='#62625a', f=100, nal=.1)),
        'skin': (D, lambda T: tworzywo(T, c0('skin'), .42, .008, pal=0, rys=20)), 'silikon': (D, lambda T: tworzywo(T, c0('silikon'), .30, .006, rys=15, pal=1)), 'pom': (D, lambda T: tworzywo(T, c0('pom'), .42, .006, rys=60, drob=.012), S2),
        'sciezka': (D, lambda T: tworzywo(T, c0('sciezka'), .36, .008, rys=20, pal=0, m=.15)), 'czern': (D, lambda T: tworzywo(T, c0('czern'), .38, .010, drob=.02), S2), 'black': (D, lambda T: tworzywo(T, c0('black'), .22, .007, rys=110, pal=3), S2),
        'pink': (D, lambda T: tkanina(T, c0('pink'), .62, 64, .05, .16, .05)), 'ceramic': (D, lambda T: tworzywo(T, c0('ceramic'), .16, .006, rys=20, drob=.001, czyste=.03), S2), 'board': (D, lambda T: tworzywo(T, c0('board'), .6, .02), S2),
        'glass': (D, lambda T: szklo(T, '#dff2f5'), S2), 'window': (D, lambda T: szklo(T, '#23384a', .07), S2),
    }
    for k, sk in (('cream', .012), ('white', .006), ('red', .006), ('plast', .006), ('blue', .006), ('orange', .008), ('lime', .008), ('neon', .008)): PRZ[k] = (D, lambda T, k=k, sk=sk: tworzywo(T, c0(k), {'red': .27, 'blue': .26, 'white': .36, 'cream': .38}.get(k, MAT[k][2]), sk, m=.35 if k == 'blue' else 0.), S2)

    def niebieska(T):
        """Stal odpuszczana na niebiesko: barwa tlenku pływa od granatu do fioletu, w rysach widać stal"""
        d = metal(T, '#3a5aa0', .22, szcz=.008, nalot=0, rys=150, pal=2); a, b = T.chmury(1, 2.0), T.chmury(2, 1.7); bc = d['bc'] * (L('#3a5aa0') / d['bc'].mean((0, 1))); bc = mix(bc, L('#5a4790'), .55 * sm(.3, 2, a)); bc = mix(bc, L('#3a7fae'), .45 * sm(.4, 2.2, b)); R_ = T.kreski(60, .06, .6, luk=.4); d['bc'] = mix(bc, L('#8f949b'), .30 * R_); return d

    p = f'{cel}/materialy.json'; J = json.load(open(p)) if klucze and os.path.exists(p) else {}
    for k in MAT:
        if klucze and k not in klucze: continue
        if k in GOLE:  # same parametry: kolor, metaliczność i szorstkość z dane/materialy.json
            J[k] = dict(bc=None, n=None, orm=None, rodzaj='swiecacy' if k in SWIECI else 'szklo' if k in SZKLO else 'przedmiot', emisja=SWIECI.get(k, 0), krycie=KRYCIE.get(k, 1), kolor=MAT[k][0]); [os.remove(q) for q in glob.glob(f'{cel}/T_{ascii_(k)}_*.png')]; continue
        bok, f, *maly = PRZ[k]; T = Kafel(k, bok); d = f(T); a = ascii_(k); n = T.n; pl = lambda x: np.broadcast_to(np.asarray(x, np.float32), (n, n))
        bc = np.broadcast_to(d['bc'], (n, n, 3)).astype(np.float32); sr = np.clip(bc.mean((0, 1)), 0, 1)
        if maly: q = maly[0]; bc = bc.reshape(q, n // q, q, n // q, 3).mean((1, 3))
        s = sum(d['g']); N = np.stack([-s[..., 0], -s[..., 1], np.ones((n, n))], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); orm = np.stack([pl(d['ao']), np.clip(pl(d['r']), .03, 1), pl(d['m'])], -1)
        gl = float(pl(d['r']).mean()) < .34 or n <= 256; kn = float(np.clip(np.round(np.sqrt((N[..., :2] ** 2).mean()) * 127 / 3.2), 1, 6))  # skok normalnej zależny od siły faktury; niebieski i tak odtwarza BC5
        zapisz(f'T_{a}_BC.png', srgb(np.clip(bc, 0, 1)) * 255, 1 if gl else 2, 256 if gl else 128); zapisz(f'T_{a}_N.png', np.round(N * 127) + 128, (kn, kn, 16), 999); zapisz(f'T_{a}_ORM.png', orm * 255, (16, 2 if gl else 5, 10), 256)
        J[k] = dict(bc=f'T_{a}_BC.png', n=f'T_{a}_N.png', orm=f'T_{a}_ORM.png', rodzaj='swiecacy' if k in SWIECI else 'szklo' if k in SZKLO else 'przedmiot', emisja=SWIECI.get(k, 0), krycie=KRYCIE.get(k, 1), kolor='#' + ''.join('%02x' % round(float(x) * 255) for x in srgb(sr)))
        print(k, bok, sum(os.path.getsize(f'{cel}/T_{a}_{q}.png') for q in ('BC', 'N', 'ORM')) // 1024, 'kB', flush=True)
    if not klucze or 'szum' in klucze:  # wspólny szum dla brudu i rdzy; każdy kanał wyrównany do 0..1, więc próg t daje pokrycie 1 - t
        T = Kafel('szum', 256); d = T.szum(9, .5) * .012; a1, a2, c = T.komorki(22, d, -d); wyr = lambda h: (np.argsort(np.argsort((h + T.szum(80, .3) * 1e-3 * h.std()).ravel())).reshape(h.shape) + .5) / h.size
        q = np.stack([wyr(T.chmury(2, 1.7)), wyr(T.chmury(6, 1.2, gora=70)), wyr(T.szum(62, .4)), wyr(sm(.75, .05, a1) * (.35 + .65 * c) + .10 * T.szum(40, .5))], -1); Image.fromarray(np.round(q * 255).astype(np.uint8), 'RGBA').save(f'{cel}/T_szum.png', optimize=True)
    J = {k: J[k] for k in MAT if k in J}; J['_szum'] = dict(plik='T_szum.png', srgb=False, bok=256, rozklad='każdy kanał równomierny 0..1, kafelkowy: maska = step(t, kanał) pokrywa 1 - t powierzchni', R='duże chmury (2 na kafel): gdzie w ogóle leży brud', G='plamy średnie (od 6 na kafel): poszarpany brzeg nalotu i rdzy', B='drobne ziarno (ok. 62 na kafel): kurz, chropowatość', A='wżery i grudki (komórki 22 na kafel, jasny środek): purchle rdzy, odpryski')
    for q in sorted(glob.glob(K + '/dane/napisy/*.png')): x = os.path.basename(q)[:-4]; J['napis_' + x] = dict(bc=f'../../../dane/napisy/{x}.png', n=None, orm=None, rodzaj='napis', emisja=0, krycie=1, kolor='#ffffff')
    json.dump(J, open(p + '.tmp', 'w'), indent=1, ensure_ascii=False); os.replace(p + '.tmp', p)


if __name__ == '__main__':  # python materialy.py [klucz…]
    import sys
    wypal(sys.argv[1:] or None)
