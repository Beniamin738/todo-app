"""Przygotowanie danych bez Unreala i bez dodatkowych pakietów (Python 3.9+).
  python przygotuj.py
Kopiuje dane/ do Content/Dane, liczy oczekiwane wymiary siatek do Import/kontrola.json.
importuj.py bierze stąd też nazwy zasobów, odczyt i zapis GLB oraz PNG."""
import array, hashlib, json, math, os, random, re, struct, sys, zlib

U = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # komputer/Unreal
DANE, WE, TRESC = os.path.join(os.path.dirname(U), 'dane'), os.path.join(U, 'Import'), os.path.join(U, 'Content')
WERSJA = 4                                                       # zmiana liczy kontrola.json od nowa
_PL = str.maketrans('ąćęłńóśźżĄĆĘŁŃÓŚŹŻ', 'acelnoszzACELNOSZZ')


# ---------- nazwy ----------
def ascii_(s): return re.sub(r'[^A-Za-z0-9_]', '_', s.translate(_PL))
def klucz_materialu(s): return re.sub(r'\.\d{3}$', '', s)        # Blender dopisuje .001 powtórzonym nazwom
def nazwa_siatki(s): s = ascii_(klucz_materialu(s)); return s if s.startswith('SM_') else 'SM_' + s
def katalog_siatki(nazwa, rodzaj, id): return '/Game/Swiat' if rodzaj == 'Swiat' else '/Game/Przedmioty/Wspolne' if nazwa.startswith('SM_mocowanie_') else '/Game/Przedmioty/' + ascii_(id)
def nazwa_instancji(slot, id=''): return f'MI_napis_{ascii_(id)}_{slot}' if slot.startswith('decal') else 'MI_' + slot


# ---------- pliki ----------
def czytaj(p):
    with open(p, 'rb') as f: return f.read()


def zapisz(p, b):
    """Zapis w całości: przerwany nie zostawia połowy pliku. Zwraca, czy treść się zmieniła"""
    b = b.encode('utf8') if isinstance(b, str) else b
    if os.path.exists(p) and os.path.getsize(p) == len(b) and czytaj(p) == b: return False
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + '.tmp', 'wb') as f: f.write(b)
    os.replace(p + '.tmp', p); return True


def suma(p): return hashlib.sha1(czytaj(p)).hexdigest()
def json_z(p, brak=None):
    try: return json.loads(czytaj(p).decode('utf8'))
    except (OSError, ValueError): return brak


# ---------- GLB ----------
def czytaj_glb(p):
    b = czytaj(p)
    if b[:4] != b'glTF' or struct.unpack('<I', b[4:8])[0] != 2: raise ValueError('to nie jest GLB 2: ' + p)
    j, bn, i = None, b'', 12
    while i + 8 <= len(b):
        n, t = struct.unpack('<I4s', b[i:i + 8]); c = b[i + 8:i + 8 + n]; i += 8 + n
        if t == b'JSON': j = json.loads(c.decode('utf8'))
        elif t[:3] == b'BIN': bn = c
    if j is None or i > len(b): raise ValueError('ucięty GLB: ' + p)
    if any('compression' in e or 'quantization' in e for e in j.get('extensionsRequired', [])): raise ValueError('GLB ze ściśniętymi siatkami: ' + p)
    return j, bytearray(bn)


def zapisz_glb(p, j, bn):
    t = json.dumps(j, ensure_ascii=False, separators=(',', ':')).encode('utf8'); t += b' ' * (-len(t) % 4); bn = bytes(bn) + b'\0' * (-len(bn) % 4)
    zapisz(p, b'glTF' + struct.pack('<II', 2, 28 + len(t) + len(bn)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(bn), b'BIN\0') + bn)


_TYP = {5121: 'B', 5123: 'H', 5125: 'I', 5126: 'f'}; _ILE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
class Dane:
    """Tablica akcesora: czytanie i zapis w miejscu, także z przeplotem"""
    def __init__(s, j, bn, nr):
        a = s.a = j['accessors'][nr]; v = j['bufferViews'][a['bufferView']]; s.bn, s.t, s.k, s.n = bn, _TYP[a['componentType']], _ILE[a['type']], a['count']
        s.o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s.r = array.array(s.t).itemsize * s.k; s.krok = v.get('byteStride') or s.r
    def wez(s):
        q = s.bn[s.o:s.o + s.r * s.n] if s.krok == s.r else b''.join(s.bn[s.o + i * s.krok:s.o + i * s.krok + s.r] for i in range(s.n))
        x = array.array(s.t); x.frombytes(bytes(q)); return x if sys.byteorder == 'little' else (x.byteswap() or x)
    def wpisz(s, x):
        if sys.byteorder != 'little': x = array.array(s.t, x); x.byteswap()
        b = x.tobytes()
        if s.krok == s.r: s.bn[s.o:s.o + len(b)] = b
        else:
            for i in range(s.n): s.bn[s.o + i * s.krok:s.o + i * s.krok + s.r] = b[i * s.r:(i + 1) * s.r]


# Macierze 3x4: trzy wiersze po cztery liczby
ID = ((1., 0., 0., 0.), (0., 1., 0., 0.), (0., 0., 1., 0.))
def razy(A, B): return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(3)) + (A[i][3] if j == 3 else 0.) for j in range(4)) for i in range(3))
def wyzn(A): return A[0][0] * (A[1][1] * A[2][2] - A[1][2] * A[2][1]) - A[0][1] * (A[1][0] * A[2][2] - A[1][2] * A[2][0]) + A[0][2] * (A[1][0] * A[2][1] - A[1][1] * A[2][0])
def jest_id(A): return all(abs(A[i][j] - ID[i][j]) < 1e-6 for i in range(3) for j in range(4))
def macierz_wezla(w):
    if 'matrix' in w: m = w['matrix']; return tuple(tuple(float(m[c * 4 + r]) for c in range(4)) for r in range(3))
    x, y, z, q = w.get('rotation', (0, 0, 0, 1)); s, t = w.get('scale', (1, 1, 1)), w.get('translation', (0, 0, 0))
    R = ((1 - 2 * (y * y + z * z), 2 * (x * y - z * q), 2 * (x * z + y * q)), (2 * (x * y + z * q), 1 - 2 * (x * x + z * z), 2 * (y * z - x * q)), (2 * (x * z - y * q), 2 * (y * z + x * q), 1 - 2 * (x * x + y * y)))
    return tuple(tuple(R[i][k] * s[k] for k in range(3)) + (float(t[i]),) for i in range(3))


def wezly_siatek(j):
    """[(numer siatki, macierz w scenie)], każda siatka raz: ustawia je gra"""
    W, o, byly = j.get('nodes', []), [], set()
    dzieci = {k for w in W for k in w.get('children', [])}; sc = j.get('scenes', [{}])[j.get('scene', 0)].get('nodes') or [i for i in range(len(W)) if i not in dzieci]
    def idz(i, M):
        w = W[i]; M = razy(M, macierz_wezla(w)); m = w.get('mesh')
        if m is not None and m not in byly: byly.add(m); o.append((m, M))
        for k in w.get('children', []): idz(k, M)
    for i in sc: idz(i, ID)
    return o


def _zmien(j, bn, pr, M, napis):
    """Przelicza wierzchołki prymitywu macierzą M; napis: odsuwa naklejkę o 0,2 mm od podłoża"""
    A = pr['attributes']; dp = Dane(j, bn, A['POSITION']); p = dp.wez(); dn = Dane(j, bn, A['NORMAL']) if 'NORMAL' in A else None; n = dn.wez() if dn else None
    if not jest_id(M):
        d = wyzn(M)
        if abs(d) < 1e-12: raise ValueError('zerowa skala siatki')
        (a, b, c, t), (e, f, g, u), (h, i, k, v) = M; x, y, z = p[0::3], p[1::3], p[2::3]
        p[0::3] = array.array('f', [a * X + b * Y + c * Z + t for X, Y, Z in zip(x, y, z)]); p[1::3] = array.array('f', [e * X + f * Y + g * Z + u for X, Y, Z in zip(x, y, z)]); p[2::3] = array.array('f', [h * X + i * Y + k * Z + v for X, Y, Z in zip(x, y, z)])
        if n:  # normalne: macierz dopełnień algebraicznych, znak z wyznacznika
            q = 1. if d > 0 else -1.; C = [[q * (M[(r + 1) % 3][(s + 1) % 3] * M[(r + 2) % 3][(s + 2) % 3] - M[(r + 1) % 3][(s + 2) % 3] * M[(r + 2) % 3][(s + 1) % 3]) for s in range(3)] for r in range(3)]
            for w in range(0, len(n), 3):
                X, Y, Z = n[w], n[w + 1], n[w + 2]; r = [C[s][0] * X + C[s][1] * Y + C[s][2] * Z for s in range(3)]; L = math.sqrt(r[0] ** 2 + r[1] ** 2 + r[2] ** 2) or 1.; n[w], n[w + 1], n[w + 2] = r[0] / L, r[1] / L, r[2] / L
        if d < 0 and 'indices' in pr: di = Dane(j, bn, pr['indices']); I = di.wez(); I[1::3], I[2::3] = I[2::3], I[1::3]; di.wpisz(I)
    if napis and n: p = array.array('f', [a + b * 2e-4 for a, b in zip(p, n)])
    dp.wpisz(p); dp.a['min'] = [min(p[i::3]) for i in range(3)]; dp.a['max'] = [max(p[i::3]) for i in range(3)]
    if n: dn.wpisz(n)


def przygotuj_glb(zr, cel, poprawka=None):
    """Kopia GLB do importu: nazwy z umowy, puste materiały, wtopione przekształcenia węzłów, opcjonalna poprawka osi (macierz w układzie glTF)"""
    j, bn = czytaj_glb(zr); P = poprawka or ID; siatki, wezly = [], []; zrobione = set()
    for nr, M in wezly_siatek(j):
        m = j['meshes'][nr]; M = razy(P, M)
        for pr in m['primitives']:
            if pr.get('mode', 4) != 4: raise ValueError('siatka nie z trójkątów: ' + m.get('name', '?'))
            k = klucz_materialu(j['materials'][pr['material']]['name']) if 'material' in pr else ''; z = k.startswith('decal')
            for a in list(pr['attributes']):
                if a not in ('POSITION', 'NORMAL', 'TANGENT', 'TEXCOORD_0'): del pr['attributes'][a]
            if z or not jest_id(M):
                if pr['attributes']['POSITION'] in zrobione: raise ValueError('wspólne wierzchołki w siatce ' + m.get('name', '?'))
                pr['attributes'].pop('TANGENT', None); _zmien(j, bn, pr, M, z)
            zrobione.add(pr['attributes']['POSITION']); pr.pop('targets', None); pr.pop('extensions', None)
        nz = nazwa_siatki(m.get('name', f'siatka{nr}')); siatki.append({'name': nz, 'primitives': m['primitives']}); wezly.append({'name': nz, 'mesh': len(siatki) - 1})
    if not siatki: raise ValueError('GLB bez siatek: ' + zr)
    o = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'name': 'Scena', 'nodes': list(range(len(wezly)))}], 'nodes': wezly, 'meshes': siatki, 'accessors': j['accessors'], 'bufferViews': j['bufferViews'], 'buffers': [{'byteLength': len(bn)}]}
    if j.get('materials'): o['materials'] = [{'name': ascii_(klucz_materialu(m.get('name', f'material{i}'))), 'pbrMetallicRoughness': {}} for i, m in enumerate(j['materials'])]
    zapisz_glb(cel, o, bn)


# ---------- wymiary do sprawdzenia importu ----------
def do_ue(v): return [round(v[0] * 100, 4), round(v[2] * 100, 4), round(v[1] * 100, 4)]  # glTF (m, y w górę) -> Unreal (cm, z w górę), zgodnie z PLAN.md


def opis_glb(p):
    j, bn = czytaj_glb(p); S, mats = {}, {}
    for nr, M in wezly_siatek(j):
        m = j['meshes'][nr]; lo, hi, pr_, kol = [1e30] * 3, [-1e30] * 3, [], 0
        for pr in m['primitives']:
            a = j['accessors'][pr['attributes']['POSITION']]; k = 'brak'
            if jest_id(M): x, y = a['min'], a['max']
            else: q = Dane(j, bn, pr['attributes']['POSITION']).wez(); w = [[M[r][0] * q[i] + M[r][1] * q[i + 1] + M[r][2] * q[i + 2] + M[r][3] for i in range(0, len(q), 3)] for r in range(3)]; x, y = [min(t) for t in w], [max(t) for t in w]
            lo = [min(c, d) for c, d in zip(lo, x)]; hi = [max(c, d) for c, d in zip(hi, y)]
            if 'material' in pr: k = ascii_(klucz_materialu(j['materials'][pr['material']]['name']))
            t = j['accessors'][pr['indices']]['count'] // 3 if 'indices' in pr else a['count'] // 3; kol += t; pr_.append(k)
        S[nazwa_siatki(m.get('name', f'siatka{nr}'))] = {'min': do_ue(lo), 'max': do_ue(hi), 'trojkaty': kol, 'materialy': pr_}
    for m in j.get('materials', []):
        q = m.get('pbrMetallicRoughness', {}); e = m.get('emissiveFactor', [0, 0, 0]); sila = m.get('extensions', {}).get('KHR_materials_emissive_strength', {}).get('emissiveStrength', 1); prz = m.get('extensions', {}).get('KHR_materials_transmission', {}).get('transmissionFactor', 0)
        mats[ascii_(klucz_materialu(m.get('name', 'brak')))] = {'kolor': [round(c, 4) for c in q.get('baseColorFactor', [1, 1, 1, 1])], 'metal': round(q.get('metallicFactor', 1), 3), 'szorstkosc': round(q.get('roughnessFactor', 1), 3), 'emisja': [round(c, 4) for c in e], 'sila': round(sila, 3), 'rodzaj': 'swiecacy' if max(e) > 0 else 'szklo' if prz > .3 or m.get('alphaMode') == 'BLEND' else 'swiat'}
    return {'siatki': S, 'materialy': mats}


def pliki(podkatalog, konc):
    d = os.path.join(WE, podkatalog); return [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith(konc) and not f.startswith('.')] if os.path.isdir(d) else []


def kontrola():
    """Import/kontrola.json: min i max każdej siatki w cm, w osiach Unreala, i jej materiały w kolejności prymitywów"""
    p = os.path.join(WE, 'kontrola.json'); st = json_z(p, {}); st = st.get('pliki', {}) if st.get('wersja') == WERSJA else {}; o, zle = {}, []
    for r in ('Przedmioty', 'Swiat'):
        for f in pliki(r, '.glb'):
            k = f'{r}/{os.path.basename(f)}'; s = suma(f)
            if st.get(k, {}).get('suma') == s: o[k] = st[k]; continue
            try: o[k] = {'suma': s, **opis_glb(f)}
            except Exception as e: zle.append(f'{k}: {e}')
    if os.path.isdir(WE): zapisz(p, json.dumps({'wersja': WERSJA, 'uklad': 'Unreal: x w prawo, y do patrzącego, z w górę; cm', 'pliki': o}, ensure_ascii=False, indent=1))
    return o, zle


# ---------- PNG ----------
def zapisz_png(p, w, h, dane, kan=3):
    c = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d)); r = w * kan
    zapisz(p, b'\x89PNG\r\n\x1a\n' + c(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, {1: 0, 3: 2, 4: 6}[kan], 0, 0, 0)) + c(b'IDAT', zlib.compress(b''.join(b'\0' + bytes(dane[y * r:(y + 1) * r]) for y in range(h)), 1)) + c(b'IEND', b''))


def _png(p, wierszy=None):
    """(szerokość, wysokość, typ koloru, wiersze surowe z filtrem, paleta) albo None dla rzadkich odmian"""
    b = czytaj(p); i, I, pal = 8, [], None
    if b[:8] != b'\x89PNG\r\n\x1a\n': return None
    while i < len(b):
        n, t = struct.unpack('>I4s', b[i:i + 8]); d = b[i + 8:i + 8 + n]; i += 12 + n
        if t == b'IHDR': w, h, gl, ct, _, _, prz = struct.unpack('>IIBBBBB', d)
        elif t == b'PLTE': pal = d
        elif t == b'tRNS' and ct == 3: return None
        elif t == b'IDAT': I.append(d)
    if (gl != 8 and ct != 3) or prz or ct not in (0, 2, 3, 6): return None
    r = 1 + (w * gl + 7) // 8 * {0: 1, 2: 3, 3: 1, 6: 4}[ct]; h2 = min(h, wierszy or h); z = zlib.decompressobj().decompress(b''.join(I), r * h2); W = [z[y * r:(y + 1) * r] for y in range(h2)]
    if gl != 8: n = 8 // gl; T = [bytes((b >> (8 - gl * (k + 1))) & ((1 << gl) - 1) for k in range(n)) for b in range(256)]; W = [b'\0' + b''.join(T[b] for b in x)[:w] for x in _odfiltruj(W, 1)]   # mała paleta: kilka pikseli w bajcie
    return w, h, ct, W, pal


def _odfiltruj(W, bpp):
    o, pop = [], bytearray(len(W[0]) - 1)
    for q in W:
        f, x = q[0], bytearray(q[1:]); n = len(x)
        if f == 1:
            for i in range(bpp, n): x[i] = (x[i] + x[i - bpp]) & 255
        elif f == 2: x = bytearray((a + b) & 255 for a, b in zip(x, pop))
        elif f == 3:
            for i in range(n): x[i] = (x[i] + ((x[i - bpp] if i >= bpp else 0) + pop[i]) // 2) & 255
        elif f == 4:
            for i in range(n):
                a, b, c = (x[i - bpp], pop[i], pop[i - bpp]) if i >= bpp else (0, pop[i], 0); pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c); x[i] = (x[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        o.append(x); pop = x
    return o


def bez_palety(zr, cel):
    """Kopia PNG; obraz z paletą rozpisuje na RGB, żeby nie zależeć od importera"""
    q = _png(zr) if czytaj(zr)[25] == 3 else None
    if not q or not q[4]: return zapisz(cel, czytaj(zr))
    w, h, _, W, pal = q; pal = pal.ljust(768, b'\0')
    if any(x[0] for x in W): W = [b'\0' + bytes(x) for x in _odfiltruj(W, 1)]
    T = [bytes(pal[k::3]) for k in range(3)]; o = bytearray(w * h * 3)
    for y, x in enumerate(W):
        L = bytearray(w * 3)
        for k in range(3): L[k::3] = x[1:].translate(T[k])
        o[y * w * 3:(y + 1) * w * 3] = L
    zapisz_png(cel, w, h, o)


def normalna_opengl(p, wierszy=48):
    """Pole nachyleń z jednej wysokości jest bezwirowe tylko przy dobrym znaku zieleni. True: zieleń w górę (OpenGL), False: w dół (DirectX), None: nie wiadomo"""
    q = _png(p, wierszy)
    if not q or q[2] not in (2, 3, 6): return None
    w, _, ct, W, pal = q; b = {2: 3, 3: 1, 6: 4}[ct]; W = _odfiltruj(W, b) if any(x[0] for x in W) else [x[1:] for x in W]; n = min(w, 512)
    if ct == 3: nx, ny = [[pal[3 * i] for i in r[:n]] for r in W], [[pal[3 * i + 1] for i in r[:n]] for r in W]
    else: nx, ny = [list(r[0:n * b:b]) for r in W], [list(r[1:n * b:b]) for r in W]
    gl = dx = 0
    for y in range(len(W) - 1):
        for x in range(n - 1): a = nx[y + 1][x] - nx[y][x] + nx[y + 1][x + 1] - nx[y][x + 1]; c = ny[y][x + 1] - ny[y][x] + ny[y + 1][x + 1] - ny[y + 1][x]; gl += (a + c) ** 2; dx += (a - c) ** 2
    return True if gl * 1.3 < dx else False if dx * 1.3 < gl else None


# ---------- szum ----------
def _pole(n, okresy, los):
    """Kafelkowy szum wartości n x n: [(liczba komórek, waga)], wynik jako płaska lista"""
    o = [0.] * (n * n)
    for m, w in okresy:
        S = [[los.random() for _ in range(m)] for _ in range(m)]; T = []
        for i in range(n): x = i * m / n; k = int(x); f = x - k; T.append((k, (k + 1) % m, f * f * (3 - 2 * f)))
        for y, (a, b, f) in enumerate(T):
            W = [p + (q - p) * f for p, q in zip(S[a], S[b])]; r = y * n
            for x, (c, d, g) in enumerate(T): o[r + x] += w * (W[c] + (W[d] - W[c]) * g)
    return o


def _rowno(q):
    """Każda wartość 0..1 tak samo częsta: próg t pokrywa 1 - t powierzchni"""
    o = [0.] * len(q)
    for i, k in enumerate(sorted(range(len(q)), key=q.__getitem__)): o[k] = i / (len(q) - 1)
    return o


def ziarno(p, n=256):
    """T_dz_ziarno: R drobny szum, G szum średni, B i A nachylenie pola R (128 = płasko)"""
    los = random.Random(7); f = _pole(n, ((14, .5), (29, .33), (61, .17)), los); g = _rowno(_pole(n, ((4, .5), (9, .3), (19, .2)), los)); r = _rowno(f)
    dx = [f[y * n + (x + 1) % n] - f[y * n + x - (1 if x else 1 - n)] for y in range(n) for x in range(n)]; dy = [f[(y + 1) % n * n + x] - f[(y - 1) % n * n + x] for y in range(n) for x in range(n)]
    s = 127 / (2.6 * math.sqrt(sum(a * a + b * b for a, b in zip(dx, dy)) / len(dx) / 2)); t = lambda v: max(1, min(255, round(128 + v * s)))
    zapisz_png(p, n, n, bytes(v for q in zip(r, g, dx, dy) for v in (round(q[0] * 255), round(q[1] * 255), t(q[2]), t(q[3]))), 4)


def szum(p, n=256):
    """Zastępczy T_szum o tym samym układzie kanałów co z blender/materialy.py"""
    los = random.Random(11); K = [_rowno(_pole(n, q, los)) for q in (((2, .55), (4, .28), (8, .17)), ((6, .4), (12, .26), (25, .19), (50, .15)), ((62, .7), (120, .3)), ((22, .8), (44, .2)))]
    zapisz_png(p, n, n, bytes(round(v * 255) for q in zip(*K) for v in q), 4)


# ---------- dane do gry ----------
def kopiuj():
    """dane/**/*.json|dzs -> Content/Dane. Napisy idą jako tekstury, interfejs sam zapisuje Content/Slate"""
    n = zm = 0; cel = os.path.join(TRESC, 'Dane'); ma = {'kontrola.json'}
    if not os.path.isdir(DANE): return 0, 0
    for d, dd, ff in os.walk(DANE):
        dd[:] = [x for x in dd if x != 'napisy' and not x.startswith('.')]
        for f in ff:
            if f.endswith(('.json', '.dzs')): r = os.path.relpath(os.path.join(d, f), DANE); ma.add(r.replace(os.sep, '/')); n += 1; zm += zapisz(os.path.join(cel, r), czytaj(os.path.join(d, f)))
    s = os.path.join(WE, 'Dzwieki', 'spis.json')
    if os.path.exists(s): ma.add('dzwieki.json'); n += 1; zm += zapisz(os.path.join(cel, 'dzwieki.json'), czytaj(s))
    for d, _, ff in os.walk(cel):
        for f in ff:
            if f.endswith(('.json', '.dzs')) and os.path.relpath(os.path.join(d, f), cel).replace(os.sep, '/') not in ma: os.remove(os.path.join(d, f))
    return n, zm


def main(pisz=print):
    n, zm = kopiuj(); o, zle = kontrola()
    pisz(f'Dane gry: {n} plików, zmienionych {zm}.' if n else 'BRAK katalogu dane/ obok Unreal/: gra nie będzie miała przepisów.')
    pisz(f'Siatki do importu: {sum(len(q["siatki"]) for q in o.values())} w {len(o)} plikach GLB.')
    for z in zle: pisz('BŁĄD w pliku ' + z)
    return bool(n and not zle)


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(0 if main() else 1)
