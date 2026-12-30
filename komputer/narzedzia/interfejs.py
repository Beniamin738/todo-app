#!/usr/bin/env python3
"""Zasoby interfejsu: fonty TTF, obrazy z art/, ikony i ramki -> komputer/Unreal/Content/Slate.
Wymaga: fonttools brotli pillow numpy resvg_py (pip, najlepiej we własnym venv).
Użycie: python komputer/narzedzia/interfejs.py"""
import io, pathlib, shutil
import numpy as np
import resvg_py
from PIL import Image, ImageFilter
from fontTools import merge
from fontTools.ttLib import TTFont

R = pathlib.Path(__file__).resolve().parents[2]
O = R / 'komputer/Unreal/Content/Slate'; F = O / 'Fonty'; P = O / 'Obrazy'
PL = 'ąćęłńóśźżĄĆĘŁŃÓŚŹŻ„”–…·×–0123456789°%+?'

# ---------- fonty ----------
def fonty():
    F.mkdir(parents=True, exist_ok=True)
    for zr, cel in (('alegreya-sans-latin%s-400', 'AlegreyaSans-Regular'), ('alegreya-sans-latin%s-700', 'AlegreyaSans-Bold'), ('grenze-latin%s-600', 'Grenze-SemiBold'), ('grenze-gotisch-latin%s-600', 'GrenzeGotisch-SemiBold')):
        pliki = []
        for i, czesc in enumerate(('', '-ext')):
            t = TTFont(R / 'fonts' / (zr % czesc + '-normal.woff2')); t.flavor = None
            # Slate nie włącza cech OpenType, więc cyfry równej wysokości trafiają do cmap na stałe
            if i == 0:
                g = t['GSUB'].table; zam = {}
                for r in g.FeatureList.FeatureRecord:
                    if r.FeatureTag == 'lnum':
                        for n in r.Feature.LookupListIndex:
                            for s in g.LookupList.Lookup[n].SubTable: zam.update(s.mapping)
                for tab in t['cmap'].tables:
                    for z in range(48, 58):
                        if z in tab.cmap: tab.cmap[z] = zam.get(tab.cmap[z], tab.cmap[z])
            # Podpowiedzi rastra z dwóch podzbiorów nie dają się połączyć, a przy tych rozmiarach nic nie wnoszą
            for k in ('fpgm', 'prep', 'cvt ', 'STAT'):
                if k in t: del t[k]
            for n in t['glyf'].keys(): t['glyf'][n].removeHinting()
            b = io.BytesIO(); t.save(b); b.seek(0); pliki.append(b)
        t = merge.Merger().merge(pliki); braki = [c for c in PL if ord(c) not in t.getBestCmap()]
        if braki: raise SystemExit(f'{cel}: brak znaków {braki}')
        t.save(F / (cel + '.ttf')); print(cel, len(t.getBestCmap()), 'znaków')
    for a, b in (('alegreya-sans-OFL', 'AlegreyaSans-OFL'), ('grenze-OFL', 'Grenze-OFL'), ('grenze-gotisch-OFL', 'GrenzeGotisch-OFL')): shutil.copy(R / 'fonts' / (a + '.txt'), F / (b + '.txt'))

# ---------- obrazy ----------
def zapisz(im, nazwa):
    P.mkdir(parents=True, exist_ok=True); im.save(P / (nazwa + '.png'), optimize=True)

def obrazy():
    for n in ('kolekcjoner', 'studentka', 'babcia', 'dekorator', 'lowca', 'zero'):
        im = Image.open(R / 'art' / (n + '.webp')).convert('RGBA'); a = np.asarray(im).astype(np.float32); h, w = a.shape[:2]
        # brzegi portretu wtapiają się w tło, jak maska w wersji na telefon
        x = np.linspace(0, 1, w); y = np.linspace(0, 1, h); mx = np.clip(np.minimum(x, 1 - x) / .13, 0, 1); my = np.clip((1 - y) / .16, 0, 1)
        a[..., 3] *= (mx * mx * (3 - 2 * mx))[None, :] * (my * my * (3 - 2 * my))[:, None]
        zapisz(Image.fromarray(a.astype(np.uint8)), n)
    for n in ('targ', 'kartoteka', 'sciana', 'sklep', 'stol', 'slot', 'deski'): zapisz(Image.open(R / 'art' / (n + '.webp')).convert('RGB'), n)
    zapisz(Image.open(R / 'art/ulica.webp').convert('RGB').crop((0, 260, 900, 1460)), 'ulica')
    for n in ('gramofon', 'kot', 'lampki', 'makatka', 'plakat', 'roslina'): zapisz(Image.open(R / 'art' / f'o-{n}.webp').convert('RGBA'), 'o-' + n)

# ---------- ikony: białe kształty z nacięciami jak w drzeworycie; kolor nadaje gra ----------
S = 'fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round"'
def tnij(*d, w=1.6): return ''.join(f'<path d="{x}" fill="none" stroke="#000" stroke-width="{w}" stroke-linecap="round"/>' for x in d)
RACZKA = lambda x, y: f'<path d="M{x} {y}h9l1.500 3v19l-2 3.500h-8l-2-3.500v-19z" fill="#fff"/>' + tnij(*[f'M{x+k} {y+5}v15' for k in (2, 4.5, 7)], w=1.3)
OBR = lambda k, s: f'<g transform="rotate({k} 32 32)">{s}</g>'
IKONY = {
    # narzędzia
    'wash': '<path d="M9 27c0-6 4-9 10-9h27c6 0 9 4 9 9v13c0 6-3 9-9 9H18c-6 0-9-3-9-8z" fill="#fff"/>' + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.8}" fill="#000"/>' for x, y, r in ((18, 27, 2.6), (28, 24, 1.8), (38, 28, 3), (48, 25, 2), (23, 36, 2), (33, 38, 2.6), (45, 38, 1.8), (16, 42, 1.6))) + tnij('M12 45c6 3 30 3 40 0'),
    'strip': '<path d="M7 19h26l3 3h9v7h-9l-3 3H22l3 20H13l-3-20H7z" fill="#fff"/>' + tnij('M12 23h17', 'M14 36h6', 'M14.500 40h6', 'M15 44h6', 'M22 32c6 0 7 4 5 8') + ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff"/>' for x, y, r in ((49, 25, 1.7), (54, 20, 1.5), (55, 28, 1.8), (59, 24, 1.3), (60, 32, 1.4), (51, 31, 1.3), (60, 16, 1.2))),
    'rust': '<path d="M25 7h14v5h-3v9l12 24c3 7-1 12-7 12H23c-6 0-10-5-7-12l12-24v-9h-3z" fill="#fff"/><path d="M24 36h16l5 10c1.500 4-.5 7-4 7H23c-3.500 0-5.500-3-4-7z" fill="#000"/><path d="M22 43c5-3 8 3 13 1 3-1.200 5-1 7 0l1 3c1 3 0 4-2 4H23c-2 0-3-1-2-4z" fill="#fff"/>' + tnij('M31 14v7', 'M28 47h8'),
    'bath': '<path d="M5 28h54l-5 24H10z" fill="#fff"/><path d="M10 32h44l-1 5c-4-3-7-3-11 0-4 3-7 3-11 0-4-3-7-3-10 0-4 3-7 2-10-.5z" fill="#000"/>' + tnij('M14 45h36', 'M16 48.500h32') + f'<path d="M17 24V13h8M47 24V13h-8" {S} stroke-width="3"/><path d="M27 9h8M31 5v8M28 19h7" {S} stroke-width="2.400" transform="translate(1 0)"/>',
    'paint': '<path d="M24 5h18v13H24z" fill="#fff"/><path d="M12 19h31l5 4h5v6h-6l-4 3H31l4 21H23l-4-18-7-3z" fill="#fff"/>' + tnij('M28 9v6M32 9v6M36 9v6', 'M17 24h20', 'M25 37h6', 'M26 41h6', 'M27 45h6') + ''.join(f'<path d="M56 {y}l5 {d}" {S} stroke-width="2"/>' for y, d in ((22, -3), (26, 0), (30, 3))),
    'lens': f'<circle cx="26" cy="25" r="16" {S} stroke-width="5.500"/><path d="M38 37.500L55 54" {S} stroke-width="9"/><path d="M17 23c1-5 4-7 8-7" {S} stroke-width="2.600"/>' + tnij('M46 43.500l8 8', 'M44 46l8 8'),
    'screw': OBR(45, RACZKA(27.5, 4) + '<path d="M29.500 30h5v3h-1v20l2 3-1.500 5h-4L28.500 56l2-3V33h-1z" fill="#fff"/>'),
    'wrench': OBR(45, '<path d="M24 3v10l4 4h8l4-4V3c6 3 9 8 8 14-1 5-4 8-9 10v25c0 5-3 8-7 8s-7-3-7-8V27c-5-2-8-5-9-10-1-6 2-11 8-14z" fill="#fff"/><circle cx="32" cy="52" r="3" fill="#000"/>' + tnij('M30 31v14', 'M34 31v14')),
    'pliers': '<path d="M22 6c5 1 8 6 9 14l1 5 1-5c1-8 4-13 9-14 1 7-1 14-5 21l-2 5c6 5 11 15 12 26l-6 1c-2-10-6-17-9-20-3 3-7 10-9 20l-6-1c1-11 6-21 12-26l-2-5c-4-7-6-14-5-21z" fill="#fff"/><circle cx="32" cy="29" r="2.600" fill="#000"/>' + tnij('M27 12l3 3', 'M27 16l3.500 3', 'M37 12l-3 3', 'M37 16l-3.500 3', 'M22 50l2-6', 'M42 50l-2-6'),
    'hammer': OBR(40, '<path d="M14 9h24l3 3h6c4 0 6 4 5 9-4-3-7-4-11-3l-3 3H14l-2-2v-8z" fill="#fff"/><path d="M25 22h9l2 33c0 6-13 6-13 0z" fill="#fff"/>' + tnij('M17 12v6', 'M20.500 12v6', 'M28 28l-1 22', 'M31.500 28l1 22')),
    'oil': '<path d="M10 34h26l6 22c.5 2-1 3-3 3H8c-2 0-4-1-3-3z" fill="#fff"/><path d="M18 28h10v5H18zM21 22h4v6h-4z" fill="#fff"/><path d="M27 32L52 7l3 2-20 27z" fill="#fff"/>' + tnij('M11 40h26', 'M9.500 45h29', 'M8.500 50h31', 'M8 54.500h32') + '<path d="M57 16c3 5 4 7 4 9a4 4 0 0 1-8 0c0-2 1-4 4-9z" fill="#fff"/>',
    'lut': OBR(45, RACZKA(27.5, 2) + '<path d="M27 28h10v4H27zM29 33h6v15h-6zM30 49h4l-2 9z" fill="#fff"/>' + tnij('M29 37h6', 'M29 41h6', 'M29 45h6')) + f'<path d="M7 47c-3-4 3-6 0-10M13 41c-3-4 3-6 0-10" {S} stroke-width="2.200" transform="translate(1 -14)"/>',
    'air': '<path d="M24 22c13-3 22 5 22 17S37 59 26 59 7 50 8 39c1-9 7-15 16-17z" fill="#fff" transform="rotate(38 27 40)"/><path d="M39 25l9-10 4 4-10 9z" fill="#fff"/>' + tnij('M15 48c3 4 8 6 13 5', 'M15 43c4 5 9 7 15 6', 'M18 39c4 4 8 6 13 5') + f'<path d="M53 13l5-5M56 17l6-2M50 9l1-6" {S} stroke-width="2.300"/>',
    'magnet': '<path d="M12 6h13v25c0 9 14 9 14 0V6h13v26c0 28-40 28-40 0z" fill="#fff"/><path d="M12 16h13v3H12zM39 16h13v3H39z" fill="#000"/>' + tnij('M17 26v7c0 7 4 13 9 15', 'M47 26v7c0 7-4 13-9 15'),
    'crank': f'<path d="M9 51h25V27h17" {S} stroke-width="6.500"/><path d="M45 14h12v17H45z" fill="#fff"/><circle cx="10" cy="51" r="7" fill="#fff"/><path d="M7 48h6v6H7z" fill="#000"/>' + tnij('M48.500 17v11', 'M53 17v11') + f'<path d="M14 24c2-7 7-11 14-11m0 0l-5-4m5 4l-4 5" {S} stroke-width="2.600"/>',
    'meter': '<path d="M12 8h40l3 3v42l-3 4H12l-3-4V11z" fill="#fff"/><path d="M15 14h34v20H15z" fill="#000"/>' + f'<path d="M20 31c4-10 20-10 24 0M32 32l7-12" {S} stroke-width="2.400"/><circle cx="32" cy="45" r="6.500" fill="#000"/><path d="M32 45l3-4" {S} stroke-width="2.400"/><circle cx="17" cy="51" r="2.200" fill="#000"/><circle cx="47" cy="51" r="2.200" fill="#000"/>',
    'link': '<path d="M5 22h19v20H5zM40 22h19v20H40z" fill="#fff"/>' + f'<path d="M24 27h8M24 37h8" {S} stroke-width="3.600"/><path d="M40 25h-5v4h5zM40 35h-5v4h5z" fill="#fff"/>' + tnij('M9 27h10', 'M9 32h10', 'M9 37h10', 'M45 27h10', 'M45 32h10', 'M45 37h10') + f'<path d="M30 14l2-7M36 15l5-6M27 50l-3 6M34 50l1 7" {S} stroke-width="2.200"/>',
    'file': OBR(45, RACZKA(27.5, 38).replace('v19', 'v16').replace('v15', 'v11') + '<path d="M28 3h8l1 30-3 4h-4l-3-4z" fill="#fff"/>' + tnij(*[f'M28 {y}l8 -4' for y in range(10, 34, 4)], w=1.3)),
    # miejsca i menu
    'targ': f'<g transform="scale(2.286)"><path d="M3 11l2.500-7h17L25 11a3.700 3.700 0 0 1-7.300 0 3.700 3.700 0 0 1-7.400 0A3.700 3.700 0 0 1 3 11z" fill="#fff"/><path d="M5 16v9h18v-9M10.300 25v-6h7.400v6" {S} stroke-width="1.700"/></g>' + tnij('M23 12l-2 12', 'M32 12v12', 'M41 12l2 12'),
    'warsztat': f'<g transform="scale(2.286)"><path d="M17 4a7 7 0 0 0-6.600 9.300L3.500 20a3 3 0 0 0 4.300 4.300l6.900-6.800A7 7 0 0 0 24 9l-4.500 4-4-1-1-4z" fill="#fff"/></g>' + tnij('M14 49l14-14', 'M17 52l13-13'),
    'lombard': f'<g transform="scale(2.286)"><path d="M4 9h20l-1.500 15h-17z" fill="#fff"/><path d="M9.500 12V8a4.500 4.500 0 0 1 9 0v4" {S} stroke-width="1.700"/></g>' + tnij('M22 24v5', 'M42 24v5', 'M16 46h32', 'M17 50h30'),
    'zaplecze': f'<path d="M32 6l18 19H39v22H25V25H14z" fill="#fff"/><path d="M13 56h38" {S} stroke-width="4"/>' + tnij('M30 26v18', 'M34.500 26v18'),
    'kartoteka': f'<g transform="scale(2.286)"><path d="M14 7c-3-2.500-7-2.500-11-2v17c4-.5 8-.5 11 2 3-2.500 7-2.500 11-2V5c-4-.5-8-.5-11 2z" fill="#fff"/></g>' + tnij('M32 17v37', 'M13 20c5-.5 9 0 13 2', 'M13 27c5-.5 9 0 13 2', 'M13 34c5-.5 9 0 13 2', 'M51 20c-5-.5-9 0-13 2', 'M51 27c-5-.5-9 0-13 2', 'M51 34c-5-.5-9 0-13 2'),
    'ustawienia': f'<path d="M9 20h24M47 20h8M9 44h8M31 44h24" {S} stroke-width="5"/><circle cx="40" cy="20" r="6.500" {S} stroke-width="5"/><circle cx="24" cy="44" r="6.500" {S} stroke-width="5"/>',
    'moneta': f'<circle cx="32" cy="32" r="21" {S} stroke-width="9"/>' + tnij('M12 22l5 2', 'M10 31h6', 'M13 41l5-3', 'M52 22l-5 2', 'M54 31h-6', 'M51 41l-5-3', w=2),
    'gwiazda': '<path d="M32 5l8 18 19 2-14.500 13 4 19L32 47.500 15.500 57l4-19L5 25l19-2z" fill="#fff"/>' + tnij('M32 14l-4 11', 'M32 14l4 11', 'M20 50l5-11', 'M44 50l-5-11', w=1.4),
    'gwiazda_pusta': f'<path d="M32 7l7.500 17 18 2-13.500 12 4 18L32 46.500 16 56l4-18L6.500 26l18-2z" {S} stroke-width="3"/>',
    'wstecz': f'<path d="M40 12L20 32l20 20" {S} stroke-width="7"/>', 'dalej': f'<path d="M24 12l20 20-20 20" {S} stroke-width="7"/>',
    'zamknij': f'<path d="M14 15l36 35M50 13L15 51" {S} stroke-width="6.500"/>', 'ptaszek': f'<path d="M11 34l14 15 28-34" {S} stroke-width="8"/>',
    'kropka': '<circle cx="32" cy="32" r="28" fill="#fff"/>', 'pierscien': f'<circle cx="32" cy="32" r="27" {S} stroke-width="6"/>',
    'schemat': f'<path d="M14 14h12v12H14zM40 26h12v12H40zM14 42h12v12H14z" fill="#fff"/><path d="M26 20h20v6M46 38v10H26" {S} stroke-width="3.500"/>',
    'proba': '<path d="M16 8l38 24-38 24z" fill="#fff"/>' + tnij('M21 20l17 11', 'M21 27l12 8', 'M21 34l7 5'),
    'oko': f'<path d="M5 32c14-21 40-21 54 0-14 21-40 21-54 0z" {S} stroke-width="5"/><circle cx="32" cy="32" r="9" fill="#fff"/><circle cx="35" cy="29" r="3" fill="#000"/>',
    'dlon': f'<path d="M20 34V16a3.500 3.500 0 0 1 7 0v12-17a3.500 3.500 0 0 1 7 0v17-13a3.500 3.500 0 0 1 7 0v15-8a3.500 3.500 0 0 1 7 0v19c0 10-6 17-15 17-7 0-11-3-14-8L9 39c-2-4 3-7 6-4z" fill="#fff"/>' + tnij('M27 30v5', 'M34 30v5', 'M41 32v4'),
    'mysz_lewy': f'<path d="M30 6C19 7 14 14 14 24h16z" fill="#fff"/><rect x="14" y="6" width="36" height="52" rx="18" {S} stroke-width="3.500"/><path d="M14 25h36M32 6v19" {S} stroke-width="3"/>',
    'mysz_prawy': f'<path d="M34 6c11 1 16 8 16 18H34z" fill="#fff"/><rect x="14" y="6" width="36" height="52" rx="18" {S} stroke-width="3.500"/><path d="M14 25h36M32 6v19" {S} stroke-width="3"/>',
    'mysz_kolko': f'<rect x="14" y="6" width="36" height="52" rx="18" {S} stroke-width="3.500"/><rect x="28" y="13" width="8" height="15" rx="4" fill="#fff"/><path d="M7 20l-3.500 4M7 20l3.500 4M7 20v24m0 0l-3.500-4M7 44l3.500-4" {S} stroke-width="2.500"/>',
    'mysz_srodek': f'<rect x="14" y="6" width="36" height="52" rx="18" {S} stroke-width="3.500"/><rect x="27" y="12" width="10" height="17" rx="5" fill="#fff"/><path d="M22 42h20m0 0l-4-4m4 4l-4 4M22 42l4-4m-4 4l4 4" {S} stroke-width="2.500"/>',
}
def ikony():
    for n, s in IKONY.items():
        b = resvg_py.svg_to_bytes(svg_string=f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 64 64">{s}</svg>')
        a = np.asarray(Image.open(io.BytesIO(bytes(b))).convert('RGBA')).astype(np.float32) / 255
        # nierówna krawędź dłuta: lekkie przesunięcie i ponowne odcięcie
        al = a[..., 0] * a[..., 3]; rng = np.random.default_rng(sum(map(ord, n))); sz = np.asarray(Image.fromarray(rng.random((44, 44)).astype(np.float32)).resize((512, 512), Image.BICUBIC)); m = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))).astype(np.float32) / 255
        al = np.clip((m - .5 - (sz - .5) * .3) * 9 + .5, 0, 1); w = np.full((512, 512, 4), 255, np.uint8); w[..., 3] = (al * 255).astype(np.uint8)
        zapisz(Image.fromarray(w).resize((128, 128), Image.LANCZOS), 'i_' + n)

# ---------- ramki 9-polowe i cienie ----------
def szum(w, h, k, z):
    r = np.random.default_rng(z).random((max(2, h // k + 2), max(2, w // k + 2))).astype(np.float32); return np.asarray(Image.fromarray(r).resize((w, h), Image.BICUBIC))
def biel(al, nazwa, w, h):
    o = np.full((*al.shape, 4), 255, np.uint8); o[..., 3] = (np.clip(al, 0, 1) * 255).astype(np.uint8); zapisz(Image.fromarray(o).resize((w, h), Image.LANCZOS), nazwa)
def ramki():
    Z = 3
    def pudelko(w, h, brzeg, gr, z, wnetrze=0.):
        W, H = w * Z, h * Z; y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y)); n = (szum(W, H, 26 * Z, z) - .5) * brzeg * Z * 1.7 + (szum(W, H, 5 * Z, z + 1) - .5) * brzeg * Z * .55
        zew = np.clip(d - brzeg * Z + n, 0, 1)
        if not gr: return zew
        g = gr * Z * (1 + (szum(W, H, 40 * Z, z + 2) - .5) * .9); wew = np.clip(d - brzeg * Z + n * .6 - g, 0, 1); return np.maximum(zew - wew, wew * wnetrze)
    biel(pudelko(512, 96, 1.6, 0, 3), 'blok', 512, 96)
    biel(pudelko(512, 96, 1.4, 1.9, 7), 'obrys', 512, 96)
    biel(pudelko(128, 128, 1.5, 0, 21), 'blok_maly', 128, 128)
    biel(pudelko(128, 128, 1.3, 1.9, 25), 'obrys_maly', 128, 128)
    biel(pudelko(1024, 768, 1.5, 1.5, 31), 'ramka', 1024, 768)
    # kreska działowa: grubsza pośrodku, urwana na końcach
    W, H = 1024 * Z, 8 * Z; y, x = np.mgrid[0:H, 0:W].astype(np.float32); gr = 1.1 * Z * (.55 + .9 * szum(W, 2, 30 * Z, 5)[0]) * np.clip(np.minimum(x[0], W - x[0]) / (60 * Z), .25, 1); biel(np.clip(gr[None, :] - np.abs(y - H / 2 + (szum(W, 2, 90 * Z, 6)[0] - .5) * 2 * Z) + .5, 0, 1), 'kreska', 1024, 8)
    # cienie pod tekst: czerń gaśnie w dół; odwrócone robi gra odbiciem pędzla
    for nazwa, poziom in (('cien_gora', 0), ('cien_dol', 1), ('cien_lewo', 2), ('cien_prawo', 3)):
        k = np.linspace(1, 0, 256); k = k * k * (3 - 2 * k); m = np.repeat(k[:, None], 8, 1); m = {0: m, 1: m[::-1], 2: m.T, 3: m.T[:, ::-1]}[poziom]; o = np.zeros((*m.shape, 4), np.uint8); o[..., :3] = (13, 12, 13); o[..., 3] = (m * 255).astype(np.uint8); zapisz(Image.fromarray(o), nazwa)
    y, x = np.mgrid[-1:1:256j, -1:1:256j]; r = np.clip(1 - np.hypot(x, y), 0, 1); biel(r * r * (3 - 2 * r), 'blask', 256, 256)

if __name__ == '__main__':
    fonty(); obrazy(); ikony(); ramki(); print(sum(f.stat().st_size for f in O.rglob('*') if f.is_file()) // 1024, 'kB')
