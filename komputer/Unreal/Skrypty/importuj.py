"""Import modeli, tekstur i dźwięków z Unreal/Import do nazw z umowy. Uruchamiany w edytorze bez okna:
  UnrealEditor-Cmd.exe DrugieZycie.uproject -run=pythonscript -script=".../Skrypty/importuj.py" -unattended -nosplash
Praca jest wznawialna: gotowe zasoby o tej samej sumie kontrolnej są pomijane, postęp siedzi w Saved/DzImport/stan.json.
Pierwszy wiersz Saved/DzImport/wynik.txt mówi, jak poszło: OK, DALEJ (mało pamięci, uruchom jeszcze raz) albo BRAKI z listą.
Zmienne: DZ_ETAPY (np. tekstury,siatki), DZ_OD_NOWA=1, DZ_PACZKA (ile plików na jedno uruchomienie), DZ_DROGA (glb, glb2, obj)."""
import os, sys
sys.dont_write_bytecode = True
import itertools, json, shutil, time
import unreal
try: _TU = os.path.dirname(os.path.abspath(__file__))
except NameError: _TU = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Skrypty')
if _TU not in sys.path: sys.path.insert(0, _TU)
import przygotuj as P, materialy_ue as M
from materialy_ue import pisz, ustaw, wartosc, wczytaj, E, TEX, KAT

WERSJA = 5                               # zmiana importuje wszystko od nowa
ROB = os.path.join(P.U, 'Saved', 'DzImport')
ETAPY = ('tekstury', 'materialy', 'dzwieki', 'siatki', 'poziom')
ROZMIAR, ROZMIAR_TARCZY = 1024, 2048     # największy bok w grze; tarcze i skale (kwadratowe napisy) ogląda się z bliska
LOD = {'Przedmioty': (.30, .10), 'Swiat': (.25, .22)}   # drugi poziom szczegółów: część trójkątów i wielkość na ekranie
MIN_LOD, PAMIEC_MB = 1200, 1800
Z_DREWNA = 'wood'


class Dalej(RuntimeError): pass


# ---------- stan i pamięć ----------
class Stan:
    def __init__(s):
        s.p = os.path.join(ROB, 'stan.json'); s.d = {} if os.environ.get('DZ_OD_NOWA') else P.json_z(s.p, {}) or {}
        if s.d.get('wersja') != WERSJA or s.d.get('silnik') != silnik(): s.d = {'wersja': WERSJA, 'silnik': silnik(), 'zrodla': {}}
        s.zrobione = 0; s.limit = int(os.environ.get('DZ_PACZKA') or 0)
    def zapisz(s): P.zapisz(s.p, json.dumps(s.d, ensure_ascii=False, indent=1))
    def gotowe(s, k, suma): q = s.d['zrodla'].get(k); return bool(q and q['suma'] == suma and all(E().does_asset_exist(c) for c in q['cele']))
    def wpisz(s, k, suma, cele, **w): s.d['zrodla'][k] = dict(suma=suma, cele=cele, **w); s.zapisz()
    def oddech(s, ile=1):
        """Po każdej paczce: sprzątanie i ewentualnie świeży proces, bo edytor nie oddaje całej pamięci"""
        s.zrobione += ile; smieci(); w = wolna_pamiec()
        if (w is not None and w < PAMIEC_MB) or (s.limit and s.zrobione >= s.limit): raise Dalej(f'po {s.zrobione} plikach wolnej pamięci zostało {w} MB, resztę dokończy następne uruchomienie')


def silnik():
    try: return str(unreal.SystemLibrary.get_engine_version()).split('-')[0]
    except Exception: return '?'
def smieci():
    try: unreal.SystemLibrary.collect_garbage()
    except Exception: pass
def wolna_pamiec():
    """Wolna pamięć w MB razem z plikiem stronicowania, tylko Windows"""
    if os.name != 'nt': return None
    try:
        import ctypes
        class S(ctypes.Structure): _fields_ = [('n', ctypes.c_ulong), ('uzyte', ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ('fiz', 'wolna', 'strony', 'wolne', 'w', 'ww', 'wx')]
        q = S(); q.n = ctypes.sizeof(S); return int(min(q.wolna * 2, q.wolne) >> 20) if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(q)) else None
    except Exception: return None


# ---------- import jednego albo wielu plików ----------
def wykonaj(pary, opcje=None, fabryka=None):
    """pary: [(plik, katalog w grze)] -> lista utworzonych ścieżek dla każdej pary"""
    Z = []
    for plik, kat in pary:
        t = unreal.AssetImportTask(); ustaw(t, wazne=True, filename=plik.replace('\\', '/'), destination_path=kat, automated=True, save=False, replace_existing=True); ustaw(t, async_=False, replace_existing_settings=True)
        if fabryka: ustaw(t, factory=fabryka)
        if opcje: ustaw(t, options=opcje)
        Z.append(t)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(Z); return [[str(x).split('.')[0] for x in (t.get_editor_property('imported_object_paths') or [])] for t in Z]


def _prosto(s): return ''.join(c for c in s.lower() if c.isalnum())
def dopilnuj(cel, sciezki, jedyny=True, klasa=None):
    """Zasób pod nazwą z umowy; gdy import nazwał go inaczej, zmienia nazwę"""
    a = wczytaj(cel); kat, n = cel.rsplit('/', 1)
    if a: return a
    q = _prosto(n); K = [(s, _prosto(s.rsplit('/', 1)[1])) for s in sciezki if s != cel]
    kand = [s for s, x in K if x == q] or [s for s, x in K if x.endswith(q)] or [s for s, x in K if x.startswith(q) and x[len(q):].isdigit()]   # przedrostek od nazwy pliku albo dopisany numer
    if not kand and jedyny: kand = [s for s in sciezki if klasa is None or isinstance(wczytaj(s), klasa)]
    if len(kand) != 1 or not E().does_asset_exist(kand[0]): return None
    ok = E().rename_asset(kand[0], cel) or E().duplicate_asset(kand[0], cel); return wczytaj(cel) if ok else None


def cicho(o, **w):
    """Ustawienia obecne tylko w części wersji silnika"""
    ok = True
    for k, v in w.items():
        try: o.set_editor_property(k, v)
        except Exception: ok = False
    return ok


_zywe = []   # Python musi trzymać potoki, dopóki import się nie skończy
def potok(nazwa_z_pliku, siatki):
    """Ustawienia Interchange: same siatki albo same tekstury, bez zbędnych materiałów i podkatalogów"""
    if not hasattr(unreal, 'InterchangePipelineStackOverride') or not hasattr(unreal, 'InterchangeGenericAssetsPipeline'): return None
    g = unreal.InterchangeGenericAssetsPipeline(); ustaw(g, use_source_name_for_asset=nazwa_z_pliku); z = lambda k: g.get_editor_property(k)
    cicho(g, asset_type_sub_folders=False, scene_name_sub_folder=False)
    m = z('mesh_pipeline'); c = z('common_meshes_properties'); mt = z('material_pipeline'); tx = mt.get_editor_property('texture_pipeline')
    ustaw(m, import_static_meshes=siatki, import_skeletal_meshes=False, build_nanite=False, generate_lightmap_u_vs=False)
    polaczone = cicho(m, combine_static_meshes=False); cicho(m, import_collision=False, collision=False, import_collision_according_to_mesh_name=False)   # w nowszych wersjach część to wyliczenia, domyślne wartości też są dobre
    if not polaczone:
        for t in dir(unreal):
            w = wartosc(t, 'DO_NOT_COMBINE', 'NONE', 'NEVER') if 'Combine' in t and 'Mesh' in t else None
            if w is not None and cicho(m, combine_static_meshes_behavior=w): break
    ustaw(c, force_all_mesh_as_type=wartosc('InterchangeForceMeshType', 'IFMT_STATIC_MESH'), bake_meshes=True, recompute_normals=False, recompute_tangents=True, use_mikk_t_space=True, remove_degenerates=False, import_lods=False, vertex_color_import_option=wartosc('InterchangeVertexColorImportOption', 'IVCIO_IGNORE'))
    ustaw(mt, import_materials=False); ustaw(tx, import_textures=not siatki); ustaw(z('animation_pipeline'), import_animations=False)
    o = unreal.InterchangePipelineStackOverride(); o.add_pipeline(g); _zywe[:] = [g, o]; return o


def paczki(L, n):
    for i in range(0, len(L), n): yield L[i:i + n]


# ---------- tekstury i dźwięki ----------
def _ustaw_teksture(t, rodzaj, plik):
    G, K = lambda *n: wartosc('TextureGroup', *n), lambda *n: wartosc('TextureCompressionSettings', *n); w = {}
    if rodzaj == 'BC': w = dict(srgb=True, compression_settings=K('TC_DEFAULT'), lod_group=G('TEXTUREGROUP_WORLD'))
    elif rodzaj == 'N':
        gl = P.normalna_opengl(plik) if not os.path.basename(plik).startswith('T_dz_') else None
        if gl is False: pisz(f'{os.path.basename(plik)}: zieleń normalnej wygląda na zapis DirectX, zostawiam umowny OpenGL', True)
        w = dict(srgb=False, compression_settings=K('TC_NORMALMAP'), lod_group=G('TEXTUREGROUP_WORLD_NORMAL_MAP'), flip_green_channel=True)   # nasze mają zieleń w górę, silnik chce w dół
    elif rodzaj == 'ORM': w = dict(srgb=False, compression_settings=K('TC_MASKS'), lod_group=G('TEXTUREGROUP_WORLD_SPECULAR'))
    elif rodzaj == 'szum': w = dict(srgb=False, compression_settings=K('TC_VECTOR_DISPLACEMENTMAP'), lod_group=G('TEXTUREGROUP_WORLD_SPECULAR'))
    elif rodzaj == 'napis': w = dict(srgb=True, compression_settings=K('TC_DEFAULT'), lod_group=G('TEXTUREGROUP_WORLD'), power_of_two_mode=wartosc('TexturePowerOfTwoSetting', 'STRETCH_TO_POWER_OF_TWO'), address_x=wartosc('TextureAddress', 'TA_CLAMP'), address_y=wartosc('TextureAddress', 'TA_CLAMP'))
    elif rodzaj == 'ui': w = dict(srgb=True, compression_settings=K('TC_EDITOR_ICON'), lod_group=G('TEXTUREGROUP_UI'))
    b = P.czytaj(plik)[16:24]; x, y = int.from_bytes(b[:4], 'big'), int.from_bytes(b[4:], 'big')
    if rodzaj not in ('ui', 'szum'): w.update(max_texture_size=ROZMIAR_TARCZY if rodzaj == 'napis' and x == y else ROZMIAR, mip_gen_settings=wartosc('TextureMipGenSettings', 'TMGS_FROM_TEXTURE_GROUP'))
    ustaw(t, virtual_texture_streaming=False, **{k: v for k, v in w.items() if v is not None})


def lista_tekstur():
    """[(plik, katalog w grze, nazwa, rodzaj)]; brakujące zastępcze powstają w Saved/DzImport/zastepcze"""
    Z = os.path.join(ROB, 'zastepcze'); q = lambda n: os.path.join(Z, n + '.png'); L = []
    def jeden(n, kolor, kan=3, bok=4):
        if not os.path.exists(q(n)): P.zapisz_png(q(n), bok, bok, bytes(kolor) * (bok * bok), kan)
    jeden('T_dz_biel', (255, 255, 255)); jeden('T_dz_orm', (255, 255, 255)); jeden('T_dz_n', (128, 128, 255)); jeden('T_dz_napis', (255, 255, 255, 255), 4); jeden('T_dz_maska', (0, 0, 0, 255), 4)
    if not os.path.exists(q('T_dz_ziarno')): P.ziarno(q('T_dz_ziarno'))
    zr = P.pliki('Tekstury', '.png'); szum = [f for f in zr if os.path.basename(f) == 'T_szum.png'] or [q('T_szum')]
    if not os.path.exists(szum[0]): P.szum(szum[0])
    L += [(q(n), TEX, n, r) for n, r in (('T_dz_biel', 'BC'), ('T_dz_orm', 'ORM'), ('T_dz_n', 'N'), ('T_dz_napis', 'BC'), ('T_dz_maska', 'szum'), ('T_dz_ziarno', 'szum'))] + [(szum[0], TEX, 'T_szum', 'szum')]
    for f in zr:
        n = P.ascii_(os.path.basename(f)[:-4]); r = n.rsplit('_', 1)[-1]
        if n != 'T_szum': L.append((f, TEX, n if n.startswith('T_') else 'T_' + n, r if r in ('BC', 'N', 'ORM') else 'BC'))
    L += [(f, TEX, f'T_napis_{n}', 'napis') for f, n in M.napisy()]
    for f in P.pliki('UI', '.png'): n = P.ascii_(os.path.basename(f)[:-4]); L.append((f, '/Game/UI', n if n.startswith('T_ui_') else 'T_ui_' + n, 'ui'))
    return L


def _pliki(stan, L, przygotuj, ustawienia, klasa, fabryka, co, ile):
    """Wspólna pętla dla tekstur i dźwięków: L = [(plik, katalog, nazwa, rodzaj)]"""
    bledy = []; S = {q[0]: P.suma(q[0]) for q in L}; robota = [q for q in L if not stan.gotowe(f'{q[1]}/{q[2]}', S[q[0]] + q[3])]
    pisz(f'{co}: {len(L)}, do zrobienia {len(robota)}'); we = os.path.join(ROB, 'wej'); nr = 0
    for Q in paczki(robota, ile):
        shutil.rmtree(we, ignore_errors=True); T = []
        for f, kat, n, r in Q: c = os.path.join(we, n + os.path.splitext(f)[1].lower()); przygotuj(f, c); T.append((c, kat))
        try: W = wykonaj(T, potok(True, False) if klasa is unreal.Texture2D else None)
        except Exception as e: pisz(f'{co}: paczka nie przeszła ({e}), próbuję po jednym', True); W = [[]] * len(Q)
        for (f, kat, n, r), t, w in zip(Q, T, W):
            nr += 1; cel = f'{kat}/{n}'
            try:
                a = dopilnuj(cel, w, True, klasa) if w or not E().does_asset_exist(cel) else None   # istniejący, ale nieodświeżony zasób idzie drugą drogą
                if not a and hasattr(unreal, fabryka): wykonaj([t], None, getattr(unreal, fabryka)()); a = dopilnuj(cel, [])
                if not a: raise RuntimeError('import nic nie utworzył')
                ustawienia(a, r, t[0])
                if not E().save_loaded_asset(a, False): raise RuntimeError('nie zapisano')
                stan.wpisz(cel, S[f] + r, [cel])
            except Exception as e: bledy.append(f'{cel}: {e}'); pisz(f'{cel}: {e}', True)
        pisz(f'{co}: {nr} z {len(robota)}'); shutil.rmtree(we, ignore_errors=True); a = None; stan.oddech(len(Q))
    return bledy


def tekstury(stan): return _pliki(stan, lista_tekstur(), P.bez_palety, _ustaw_teksture, unreal.Texture2D, 'TextureFactory', 'tekstury', 12)
def dzwieki(stan):
    opis = P.json_z(os.path.join(P.WE, 'Dzwieki', 'spis.json'), {}) or {}; L = []
    for f in P.pliki('Dzwieki', '.wav'): n = P.ascii_(os.path.basename(f)[:-4]); n = n if n.startswith('S_') else 'S_' + n; q = opis.get(n[2:]) or {}; L.append((f, '/Game/Dzwiek', n, 'petla' if q.get('petla') else 'raz'))
    return _pliki(stan, L, lambda a, b: P.zapisz(b, P.czytaj(a)), lambda a, r, f: ustaw(a, looping=r == 'petla'), unreal.SoundWave, 'SoundFactory', 'dźwięki', 10)


# ---------- osie i skala ----------
C = ((100., 0., 0.), (0., 0., 100.), (0., 100., 0.))                                   # glTF (m) -> Unreal (cm): x, z, y
def _mn(A, B): return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)) for i in range(3))
def _odwrotna(R):
    """Odwrotność obrotu ze skalą"""
    s = sum(x * x for x in R[0]); return tuple(tuple(R[j][i] / s for j in range(3)) for i in range(3))
def pudelko(m):
    b = m.get_bounding_box(); return [[float(getattr(b.get_editor_property(k), o)) for o in 'xyz'] for k in ('min', 'max')]
def zgodne(b, o):
    t = max(.06, .006 * max(q - p for p, q in zip(o['min'], o['max']))); return all(abs(x - y) <= t for x, y in zip(b[0] + b[1], o['min'] + o['max']))


def znajdz_obrot(pary):
    """pary: [(pudełko po imporcie, oczekiwane)]. Macierz R: import = R * oczekiwane, jeden z 48 układów osi ze wspólną skalą, albo None"""
    b, o = max(pary, key=lambda q: sum(y - x for x, y in zip(q[1]['min'], q[1]['max']))); wym = sorted(y - x for x, y in zip(o['min'], o['max'])); s = max(y - x for x, y in zip(*b)) / max(wym[-1], 1e-9)
    if s <= 0: return None
    for os_ in itertools.permutations(range(3)):
        for zn in itertools.product((1., -1.), repeat=3):
            R = tuple(tuple(zn[i] * s if j == os_[i] else 0. for j in range(3)) for i in range(3)); ok = True
            for b, o in pary:
                t = max(.06, .006 * max(y - x for x, y in zip(o['min'], o['max']))) * s
                for i in range(3):
                    a, c = R[i][os_[i]] * o['min'][os_[i]], R[i][os_[i]] * o['max'][os_[i]]
                    if abs(min(a, c) - b[0][i]) > t or abs(max(a, c) - b[1][i]) > t: ok = False; break
                if not ok: break
            if ok: return R
    return None


def poprawka(R): T = _mn(_mn(_odwrotna(C), _odwrotna(R)), C); return tuple(w + (0.,) for w in T)   # przekształcenie wierzchołków GLB przed importem


# ---------- siatki ----------
def glb_na_obj(glb, kat):
    """Droga zapasowa: każda siatka jako osobny OBJ dla klasycznego importera"""
    j, bn = P.czytaj_glb(glb); o = []; os.makedirs(kat, exist_ok=True)
    for m in j['meshes']:
        W, baza = [f'mtllib {m["name"]}.mtl', f'o {m["name"]}'], 1; mats = []
        for pr in m['primitives']:
            A = pr['attributes']; p = P.Dane(j, bn, A['POSITION']).wez(); n = P.Dane(j, bn, A['NORMAL']).wez() if 'NORMAL' in A else None; u = P.Dane(j, bn, A['TEXCOORD_0']).wez() if 'TEXCOORD_0' in A else None; ile = len(p) // 3; I = P.Dane(j, bn, pr['indices']).wez() if 'indices' in pr else range(ile)
            W += ['v %.7g %.7g %.7g' % tuple(p[i:i + 3]) for i in range(0, len(p), 3)]; W += ['vt %.6g %.6g' % (u[i], 1 - u[i + 1]) for i in range(0, 2 * ile, 2)] if u else ['vt 0 0'] * ile
            W += ['vn %.5g %.5g %.5g' % tuple(n[i:i + 3]) for i in range(0, len(p), 3)] if n else ['vn 0 0 1'] * ile; k = j['materials'][pr['material']]['name'] if 'material' in pr else 'brak'; mats.append(k); W.append('usemtl ' + k)
            W += ['f ' + ' '.join('%d/%d/%d' % ((I[t + q] + baza,) * 3) for q in range(3)) for t in range(0, len(I), 3)]; baza += ile
        f = os.path.join(kat, m['name'] + '.obj'); P.zapisz(f, '\n'.join(W) + '\n'); P.zapisz(f[:-4] + '.mtl', ''.join(f'newmtl {k}\nKd 1 1 1\n' for k in dict.fromkeys(mats))); o.append(f)
    return o


def importuj_glb(glb, kat, droga):
    """Zwraca utworzone ścieżki"""
    if droga == 'obj':
        u = unreal.FbxImportUI(); ustaw(u, import_mesh=True, import_as_skeletal=False, import_animations=False, import_materials=False, import_textures=False, create_physics_asset=False, automated_import_should_detect_type=False, mesh_type_to_import=wartosc('FBXImportType', 'FBXIT_STATIC_MESH')); d = u.get_editor_property('static_mesh_import_data')
        ustaw(d, combine_meshes=True, auto_generate_collision=False, generate_lightmap_u_vs=False, build_nanite=False, remove_degenerates=False, normal_import_method=wartosc('FBXNormalImportMethod', 'FBXNIM_IMPORT_NORMALS')); t = os.path.join(ROB, 'obj'); shutil.rmtree(t, ignore_errors=True)
        try: return [x for q in wykonaj([(f, kat) for f in glb_na_obj(glb, t)], u, unreal.FbxFactory()) for x in q]
        finally: shutil.rmtree(t, ignore_errors=True)
    return wykonaj([(glb, kat)], potok(False, True) if droga == 'glb' else None)[0]


def _proba(p):
    """Dwa niesymetryczne pudełka: po nich widać osie, skalę, nazwy i kolejność materiałów"""
    import struct
    j = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0, 1]}], 'nodes': [], 'meshes': [], 'materials': [{'name': 'proba_a'}, {'name': 'proba_b'}], 'accessors': [], 'bufferViews': [], 'buffers': []}; bn = b''; opis = {}
    def dodaj(d, typ, rodzaj, ile, **w):
        nonlocal bn; j['bufferViews'].append({'buffer': 0, 'byteOffset': len(bn), 'byteLength': len(d)}); bn += d + b'\0' * (-len(d) % 4); j['accessors'].append(dict(bufferView=len(j['bufferViews']) - 1, componentType=typ, type=rodzaj, count=ile, **w)); return len(j['accessors']) - 1
    for nr, (n, lo, hi) in enumerate((('SM_dz_proba_1', (.10, .30, .20), (.12, .41, .25)), ('SM_dz_proba_2', (-.07, .02, -.31), (.02, .05, -.24)))):
        pr = []
        for mat, sciany in enumerate((((0, 0), (0, 1), (1, 0), (1, 1), (2, 0)), ((2, 1),))):
            v, nn, uv, ix = [], [], [], []
            for o, k in sciany:
                a, b = [(1, 2), (2, 0), (0, 1)][o]; ro = [(0, 0), (1, 0), (1, 1), (0, 1)]; baza = len(v)
                for s, t in ro if k else ro[::-1]: q = [0, 0, 0]; q[o] = (lo, hi)[k][o]; q[a] = (lo, hi)[s][a]; q[b] = (lo, hi)[t][b]; v.append(q); nn.append([(1. if k else -1.) if i == o else 0. for i in range(3)]); uv.append((s, t))
                ix += [baza, baza + 1, baza + 2, baza, baza + 2, baza + 3]
            pl = lambda X: b''.join(struct.pack(f'<{len(q)}f', *q) for q in X); A = {'POSITION': dodaj(pl(v), 5126, 'VEC3', len(v), min=[min(q[i] for q in v) for i in range(3)], max=[max(q[i] for q in v) for i in range(3)]), 'NORMAL': dodaj(pl(nn), 5126, 'VEC3', len(v)), 'TEXCOORD_0': dodaj(pl(uv), 5126, 'VEC2', len(v))}
            pr.append({'attributes': A, 'indices': dodaj(struct.pack(f'<{len(ix)}H', *ix), 5123, 'SCALAR', len(ix)), 'material': mat})
        j['meshes'].append({'name': n, 'primitives': pr}); j['nodes'].append({'name': n, 'mesh': nr}); opis[n] = {'min': P.do_ue(lo), 'max': P.do_ue(hi), 'materialy': ['proba_a', 'proba_b']}
    P.zapisz_glb(p, {**j, 'buffers': [{'byteLength': len(bn)}]}, bn); return opis


def wybierz_droge(stan):
    """Próba na dwóch pudełkach: która droga importu działa i jak ustawia osie. Wynik zostaje w stanie"""
    q = stan.d.get('droga')
    if q: return q['nazwa'], q['R'] and tuple(map(tuple, q['R']))
    p = os.path.join(ROB, 'proba', 'dz_proba.glb'); kat = '/Game/DzProba'; wymus = os.environ.get('DZ_DROGA'); opis = _proba(p); ost = ''
    for droga in ([wymus] if wymus else ['glb', 'glb2', 'obj']):
        R = None; ok = False
        try:
            for raz in range(2):
                if E().does_directory_exist(kat): E().delete_directory(kat)
                k2 = f'{kat}/{droga}{raz}'; g = p
                if R: g = p[:-4] + '_p.glb'; P.przygotuj_glb(p, g, poprawka(R))
                w = importuj_glb(g, k2, droga); S = {n: dopilnuj(f'{k2}/{n}', w, False, unreal.StaticMesh) for n in opis}; brak = [n for n, m in S.items() if not isinstance(m, unreal.StaticMesh)]
                if brak: raise RuntimeError(f'po imporcie są {w}, nie ma {brak}')
                pary = [(pudelko(S[n]), o) for n, o in opis.items()]
                if all(zgodne(*q) for q in pary): ok = True; break
                if raz: raise RuntimeError(f'poprawka osi nie pomogła, pudełka {[q[0] for q in pary]}')
                R = znajdz_obrot(pary)
                if not R: raise RuntimeError(f'nieznany układ osi, pudełka {[q[0] for q in pary]}')
                pisz(f'import „{droga}” obraca albo skaluje siatki, poprawiam pliki przed importem: {R}')
        except Exception as e: ost = str(e); pisz(f'droga importu „{droga}” odpada: {e}', True)
        S = pary = None; smieci()
        if ok: break
    try: E().delete_directory(kat)
    except Exception: pass
    if not ok: raise RuntimeError('żaden sposób importu modeli nie działa: ' + ost)
    stan.d['droga'] = {'nazwa': droga, 'R': R}; stan.zapisz(); pisz(f'droga importu modeli: {droga}, osie {"poprawione" if R else "zgodne"}'); return droga, R


def _materialy(m, o, id, drewno, uwagi):
    """Miejsca materiałów: nazwy kluczy z GLB i instancje MI_*"""
    S = list(m.get_editor_property('static_materials')); chce = list(dict.fromkeys(o['materialy'])); nazwy = []
    for s in S:
        n = P.ascii_(P.klucz_materialu(str(s.get_editor_property('material_slot_name')))); i = P.ascii_(P.klucz_materialu(str(s.get_editor_property('imported_material_slot_name'))))
        nazwy.append(n if n in chce else i if i in chce else next((c for c in chce if 'MI_' + c == n or 'M_' + c == n), None))
    if None in nazwy or len(set(nazwy)) < len(chce):
        q = chce if len(S) == len(chce) else o['materialy'] if len(S) == len(o['materialy']) else None
        if not q: raise RuntimeError(f'miejsca materiałów {[str(s.get_editor_property("material_slot_name")) for s in S]} nie pasują do {chce}')
        nazwy = list(q); uwagi.append('nazwy materiałów odtworzone z kolejności')
    if any(str(s.get_editor_property('material_slot_name')) != n for s, n in zip(S, nazwy)):
        for s, n in zip(S, nazwy): ustaw(s, material_slot_name=n)
        ustaw(m, wazne=True, static_materials=S)
    for i, k in enumerate(nazwy):
        n = 'MI_paint_wood' if k == 'paint' and drewno else P.nazwa_instancji(k, id); a = wczytaj(f'{KAT}/{n}')
        if not a: uwagi.append('nie ma ' + n); a = wczytaj(f'{KAT}/MI_steel') or wczytaj(f'{KAT}/M_Przedmiot')
        if a: m.set_material(i, a)


def _dopracuj(m, rodzaj, tr):
    q = m.get_editor_property('nanite_settings')
    if q.get_editor_property('enabled'): ustaw(q, enabled=False); ustaw(m, nanite_settings=q)
    ustaw(m, light_map_resolution=4)
    if rodzaj == 'Przedmioty':   # trafianie narzędziem w siatkę: ten sam kształt, który widać
        b = m.get_editor_property('body_setup')
        if b: ustaw(b, wazne=True, collision_trace_flag=unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        else: raise RuntimeError('siatka bez ustawień kolizji')
    if tr < MIN_LOD: return
    ile, ekran = LOD[rodzaj]; O = getattr(unreal, 'StaticMeshReductionOptions', None) or getattr(unreal, 'EditorScriptingMeshReductionOptions'); U = getattr(unreal, 'StaticMeshReductionSettings', None) or getattr(unreal, 'EditorScriptingMeshReductionSettings')
    L = []
    for a, b in ((1., 1.), (ile, ekran)): u = U(); ustaw(u, wazne=True, percent_triangles=a, screen_size=b); L.append(u)
    o = O(); ustaw(o, wazne=True, auto_compute_lod_screen_size=False, reduction_settings=L); s = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem) if hasattr(unreal, 'StaticMeshEditorSubsystem') else None
    if (s or unreal.EditorStaticMeshLibrary).set_lods(m, o) < 2: raise RuntimeError('nie powstał drugi poziom szczegółów')


def siatki(stan):
    K, zle = P.kontrola(); bledy = [f'zły plik {z}' for z in zle]; L = sorted(K.items(), key=lambda q: (q[0].startswith('Swiat'), q[0])); nr = 0
    robota = [k for k, q in L if not stan.gotowe(k, q['suma'])]; pisz(f'modele: {len(L)} plików, do zrobienia {len(robota)}')
    if not robota: return bledy
    droga, R = wybierz_droge(stan)
    for k, q in L:
        if k not in robota: continue
        rodzaj, f = k.split('/', 1); id = f[:-4]; we = os.path.join(ROB, 'wej'); kat = '/Game/Swiat' if rodzaj == 'Swiat' else '/Game/Przedmioty/' + P.ascii_(id); cele, uwagi, krzywe = [], {}, {}; nr += 1; t0 = time.time(); g = os.path.join(we, id + '.glb')
        try:
            shutil.rmtree(we, ignore_errors=True); P.przygotuj_glb(os.path.join(P.WE, rodzaj, f), g, poprawka(R) if R else None); w = importuj_glb(g, kat, droga)
            if not w and droga != 'obj': pisz(f'{k}: import nic nie zwrócił, próbuję klasyczną drogą', True); w = []
            d = (P.json_z(os.path.join(P.DANE, 'przepisy', id + '.json'), {}) or {}).get('def') or {}; drewno = d.get('raw') == Z_DREWNA; ile = {}
            for n, o in q['siatki'].items():
                m = dopilnuj(f'{kat}/{n}', w, len(q['siatki']) == 1, unreal.StaticMesh); cel = f'{P.katalog_siatki(n, rodzaj, id)}/{n}'; u = []
                if not isinstance(m, unreal.StaticMesh): raise RuntimeError(f'nie powstała siatka {n}, są: {w[:6]}')
                if cel != f'{kat}/{n}':   # wspólne mocowania leżą osobno
                    if E().does_asset_exist(cel): E().delete_asset(cel)
                    m = None; E().rename_asset(f'{kat}/{n}', cel); m = wczytaj(cel)
                    if not m: raise RuntimeError(f'nie przeniesiono {n}')
                b = pudelko(m)
                if not zgodne(b, o): krzywe[n] = {'min': b[0], 'max': b[1]}; u.append('wymiary inne niż w pliku')
                _materialy(m, o, id, drewno, u); tr = o['trojkaty']
                try: _dopracuj(m, rodzaj, tr)
                except Exception as e: u.append(str(e))
                if not E().save_loaded_asset(m, False): raise RuntimeError('nie zapisano ' + n)
                cele.append(cel); m = None
                if u: uwagi[n] = u
            for x in w:   # materiały i tekstury dołożone przez import
                if x not in cele and E().does_asset_exist(x) and not isinstance(wczytaj(x), unreal.StaticMesh): E().delete_asset(x)
            stan.wpisz(k, q['suma'], cele, uwagi=uwagi, krzywe=krzywe); pisz(f'{nr} z {len(robota)}: {k}, siatek {len(cele)}, {time.time() - t0:.0f} s')
            for n, u in list(uwagi.items())[:4]: pisz(f'  {n}: ' + '; '.join(dict.fromkeys(u)), True)
        except Exception as e: bledy.append(f'{k}: {e}'); pisz(f'{k}: {e}', True)
        shutil.rmtree(we, ignore_errors=True); m = None; stan.oddech()
    return bledy


def zapisz_kontrole(stan):
    """Content/Dane/kontrola.json: siatki, których import nie ustawił jak trzeba, dla kodu gry i do zgłoszenia"""
    o = {n: b for q in stan.d['zrodla'].values() for n, b in q.get('krzywe', {}).items()}; P.zapisz(os.path.join(P.TRESC, 'Dane', 'kontrola.json'), json.dumps({'zgodne': not o, 'krzywe': o}, ensure_ascii=False, indent=1)); return o


def usun_stare(stan):
    """Zasoby, których plik źródłowy zniknął z Import"""
    K = P.kontrola()[0]; T = {f'{k}/{n}' for _, k, n, _ in lista_tekstur()}; D = {P.ascii_(os.path.basename(f)[:-4]) for f in P.pliki('Dzwieki', '.wav')}
    for k in list(stan.d['zrodla']):
        zyje = k in K if not k.startswith('/Game/') else k.rsplit('/', 1)[1] in D if k.startswith('/Game/Dzwiek/') else k in T
        if zyje: continue
        for c in stan.d['zrodla'].pop(k)['cele']:
            if E().does_asset_exist(c): E().delete_asset(c)
        stan.zapisz(); pisz('usunięte, bo nie ma już źródła: ' + k)


def braki():
    """(konieczne, pozostałe). Konieczne to to, co dało się zrobić z plików w Import, a czego nie ma w projekcie"""
    e = E().does_asset_exist; A = [f'{KAT}/{n}' for n in M.MATERIALY] + [f'{KAT}/{n}' for n in ('MI_paint', 'MI_paint_wood', 'MI_steel')] + [f'{k}/{n}' for _, k, n, _ in lista_tekstur()]; K = P.kontrola()[0]
    A += [f'{P.katalog_siatki(n, *(lambda r, f: (r, f[:-4]))(*k.split("/", 1)))}/{n}' for k, q in K.items() for n in q['siatki']]
    A += [f'/Game/Dzwiek/{n if n.startswith("S_") else "S_" + n}' for n in (P.ascii_(os.path.basename(f)[:-4]) for f in P.pliki('Dzwieki', '.wav'))]; A = [a for a in dict.fromkeys(A) if not e(a)]; B = []
    d = os.path.join(P.DANE, 'przepisy'); ids = [f[:-5] for f in sorted(os.listdir(d)) if f.endswith('.json')] if os.path.isdir(d) else []
    B += [f'nie ma pliku Import/Przedmioty/{i}.glb' for i in ids if f'Przedmioty/{i}.glb' not in K]; W = {n for q in K.values() for n in q['siatki']}
    if ids and not any(k.startswith('Przedmioty/') for k in K): A.append('ani jednego przedmiotu w Import/Przedmioty')
    B += [f'nie ma siatki SM_mocowanie_{x} w żadnym GLB' for x in ('screw', 'nut', 'peg') if f'SM_mocowanie_{x}' not in W]
    if not P.pliki('Dzwieki', '.wav'): B.append('nie ma dźwięków w Import/Dzwieki')
    return A, B


def wynik(stan_, tresc): P.zapisz(os.path.join(ROB, 'wynik.txt'), stan_ + '\n' + '\n'.join(tresc) + '\n')


def main(etapy=None):
    etapy = etapy or tuple(x.strip() for x in (os.environ.get('DZ_ETAPY') or '').split(',') if x.strip()) or ETAPY; os.makedirs(ROB, exist_ok=True); wynik('PRZERWANE', ['skrypt nie doszedł do końca']); t0 = time.time()
    M._dziennik = open(os.path.join(ROB, 'dziennik.txt'), 'a', encoding='utf8'); pisz(f'=== import: silnik {silnik()}, etapy {", ".join(etapy)}, wolnej pamięci {wolna_pamiec()} MB'); stan = Stan(); bledy = []
    try: unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
    except Exception as e: pisz(f'rejestr zasobów: {e}', True)
    try:
        P.main(pisz)
        if 'tekstury' in etapy: bledy += tekstury(stan)
        if 'materialy' in etapy: bledy += M.zbuduj(bool(os.environ.get('DZ_OD_NOWA')))
        if 'dzwieki' in etapy: bledy += dzwieki(stan)
        if 'siatki' in etapy: bledy += siatki(stan); usun_stare(stan)
        krzywe = zapisz_kontrole(stan)
        if 'poziom' in etapy: import poziom; poziom.zbuduj()
    except Dalej as e: wynik('DALEJ', [str(e)]); pisz('DALEJ: ' + str(e)); raise
    except Exception as e: wynik('BRAKI', [str(e)] + bledy); pisz('PRZERWANE: ' + str(e), True); raise
    A, B = braki() if 'siatki' in etapy else ([], [])
    for x in B: pisz('brak źródła: ' + x, True)
    if krzywe: pisz(f'siatki z innymi wymiarami niż w pliku: {len(krzywe)}, np. {list(krzywe)[:3]}, lista w Content/Dane/kontrola.json', True)
    for x in A[:60]: pisz('BRAKUJE ' + x, True)
    if A or bledy: wynik('BRAKI', A + bledy); raise RuntimeError(f'DZ: import niepełny, brakuje {len(A)}, błędów {len(bledy)}: ' + '; '.join((bledy + A)[:5]))
    wynik('OK', B); pisz(f'gotowe w {time.time() - t0:.0f} s'); return True


if __name__ != 'importuj': main()
