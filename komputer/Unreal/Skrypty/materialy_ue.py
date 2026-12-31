"""Materiały gry w Unrealu: M_Przedmiot, M_Swiat, M_Napis, M_Szklo, M_Swiecacy, M_Czastka i instancje MI_<klucz>.
Wywołuje go importuj.py, ale działa też sam. Cała logika powierzchni siedzi w kilku węzłach Custom (HLSL niżej), łączeń jest mało.

Parametry wspólne dla M_Przedmiot, M_Szklo, M_Swiecacy, M_Napis:
  Maska          atlas wokseli RGBA, nie sRGB: R brud, G rdza, B stara farba, A nowa farba (1 = pomalowane)
  MaskaWymiar    (NX, NY, NZ, K) w osiach Unreala, czyli (mask.nx, mask.nz, mask.ny, płatów w rzędzie). Zero = bez maski: czyste i pomalowane
  MaskaLo        dolny róg pudełka maski w cm układu części, osie Unreala;  MaskaKomorka: bok woksela w cm
  Atlas ma K*NX na ceil(NZ/K)*NY pikseli, płat nr k (warstwa po Z) stoi w kolumnie k%K i wierszu k/K.
  StaraFarba, NowaFarba          kolory liniowe; farba pojawia się tylko tam, gdzie instancja ma Malowana = 1 (materiał „paint”)
  Podklad, PodkladMetal          goły materiał pod farbą;  Srednia: średnia barwa faktury podkładu (ustawia ją skrypt)
  Kurz, Rdza, Mat, Blysk, Wylom  0..1, zużycie części mechanizmu
  Podswietlenie  świecenie części;  Zakres (skalar) 0: cała część, 1: tylko tam, gdzie został brud, rdza albo stara farba, 2: tylko niepomalowane
M_Szklo, M_Swiecacy, M_Czastka: Kolor, Krycie, Moc (siła świecenia, 1 = biel ekranu przy zwykłej ekspozycji; przelicza ją Naswietlenie). M_Swiat (Moc w nitach): Odcien, SkalaUV, Mokro, Zuzycie, Kolor i Moc."""
import os, sys
sys.dont_write_bytecode = True
import unreal
try: _TU = os.path.dirname(os.path.abspath(__file__))
except NameError: _TU = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Skrypty')
if _TU not in sys.path: sys.path.insert(0, _TU)
import przygotuj as P

WERSJA = 5  # zmiana buduje materiały od nowa
KAT, TEX = '/Game/Materialy', '/Game/Tekstury'
SZKLO = {'glass': .22, 'water': .5, 'window': .8, 'ruby': .92, 'holo': .5}                                             # klucz -> krycie, gdy nie ma Tekstury/materialy.json
SWIECI = {'glow': ('#ff8a1e', .15), 'glowN': ('#ff4d0c', .15), 'glowC': ('#12cfff', .15), 'glowM': ('#ff1f8f', .15), 'holo': ('#12cfff', .15)}  # barwa i moc w spoczynku; w próbie moc podnosi gra
_dziennik = None


# ---------- drobiazgi wspólne dla skryptów edytora ----------
def pisz(t, zle=False):
    (unreal.log_warning if zle else unreal.log)('[DZ] ' + t)
    if _dziennik: _dziennik.write(('! ' if zle else '  ') + t + '\n'); _dziennik.flush()


def E():
    """Biblioteka zasobów: zwykła albo podsystem, gdyby kiedyś ją usunięto"""
    return unreal.EditorAssetLibrary if hasattr(unreal, 'EditorAssetLibrary') else unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)


_brak = set()
def ustaw(o, wazne=False, **w):
    """Ustawia właściwości; nieznane w tej wersji silnika pomija i raz o tym mówi. Zwraca, czy wszystkie przyjęto"""
    ok = True
    for k, v in w.items():
        try: o.set_editor_property(k, v)
        except Exception as e:
            ok = False; z = f'{type(o).__name__}.{k}'
            if wazne: raise RuntimeError(f'nie można ustawić {z}: {e}')
            if z not in _brak: _brak.add(z); pisz(f'ta wersja silnika nie ma ustawienia {z}, pomijam')
    return ok


def wartosc(typ, *nazwy):
    """Pierwsza istniejąca wartość wyliczenia unreal.<typ>"""
    t = getattr(unreal, typ, None)
    for n in nazwy:
        if t is not None and hasattr(t, n): return getattr(t, n)
    return None


def wczytaj(sciezka): return E().load_asset(sciezka) if E().does_asset_exist(sciezka) else None


# ---------- HLSL ----------
# Tanio dla SM5: trzy próbki faktury, dwie atlasu masek, po jednej z T_szum i T_dz_ziarno. Bez szumu liczonego, bez ddx/ddy i bez rozgałęzień.
# T_szum (kanały równomierne 0..1): R chmury, G plamy, B drobiny, A wżery. T_dz_ziarno: RG dwa pola szumu, BA nachylenie pola R.
# Szum leży na siatce przez dwa skośne rzuty (kierunki 1,1,1 i 1,-1,1): na ścianach prostopadłych do osi nie ma smug ani szwów.
H_UV = """float u1 = (Miejsce.x - Miejsce.y) * 0.7071, v1 = (Miejsce.x + Miejsce.y - 2.0 * Miejsce.z) * 0.4082;
float u2 = (Miejsce.x + Miejsce.y) * 0.7071, v2 = (Miejsce.y - Miejsce.x + 2.0 * Miejsce.z) * 0.4082;
return float4(u1 / Kafel1, v1 / Kafel1, u2 / Kafel2, v2 / Kafel2);"""
_SZ = "float4 N = float4(Szum, SzumA), E = float4(Ziarno, ZiarnoA);\n"
_TW = "float d = smoothstep(0.5, 1.0, W.x), r = smoothstep(0.5, 1.0, W.y), o = smoothstep(0.5, 1.0, W.z), w = W.w;\n"
_KU = "float k = saturate(Kurz * (0.35 + 0.75 * saturate(Gora.z * 0.5 + 0.5)) * (0.55 + 0.45 * N.y + 0.35 * N.z));\n"

# q: (brud, rdza, stara farba, nowa farba). Progi są szerokie: smoothstep(.5, 1, q) to sama warstwa, reszta to zaciek wokół niej. Zero w masce daje dokładnie zero.
H_WARSTWY = _SZ + """float4 A = float4(max(MaskaWymiar, float3(1.0, 1.0, 1.0)), max(1.0, floor(MaskaRzad + 0.5))); float2 R = float2(A.x * A.w, A.y * ceil(A.z / A.w - 0.001));
float3 g = (Miejsce - MaskaLo) / max(MaskaKomorka, 0.0001); float2 xy = clamp(g.xy, float2(0.5, 0.5), A.xy - 0.5);
float z = clamp(g.z - 0.5, 0.0, A.z - 1.0), k = min(floor(z), max(A.z - 2.0, 0.0));
float k2 = min(k + 1.0, A.z - 1.0), w = floor((k + 0.5) / A.w), w2 = floor((k2 + 0.5) / A.w);
float4 m = lerp(Maska.SampleLevel(MaskaSampler, (float2(k - w * A.w, w) * A.xy + xy) / R, 0.0), Maska.SampleLevel(MaskaSampler, (float2(k2 - w2 * A.w, w2) * A.xy + xy) / R, 0.0), z - k);
m = lerp(float4(0.0, 0.0, 0.0, 1.0), m, step(0.5, MaskaWymiar.x));
float3 v = float3(m.r, max(m.g, Rdza) * Metalowa, m.b * Malowana);
float3 n = float3(N.x * 0.25 + N.y * 0.50 + E.x * 0.25, (1.0 - N.x) * 0.20 + N.w * 0.30 + N.y * 0.50, N.y * 0.50 + N.w * 0.50);
float3 q = smoothstep(0.18, 0.62, v * 1.5 - 0.25 + (n - 0.5) * 0.70) * step(0.004, v);
q.z *= 1.0 - 0.95 * smoothstep(0.75, 0.80, n.z);
return float4(q, Malowana * smoothstep(0.15, 0.75, m.a + (N.y * 0.5 + N.z * 0.5 - 0.5) * 1.6 * m.a * (1.0 - m.a)));"""

# Nachylenie w układzie części: grudki brudu i rdzy oraz postrzępione krawędzie farby łapią światło
H_NACHYLENIE = _TW + """float e = 4.0 * max(max(W.x * (1.0 - W.x), W.y * (1.0 - W.y)), max(W.z * (1.0 - W.z), W.w * (1.0 - W.w)));
float s = d * 0.32 + r * 0.50 + o * 0.12 + w * 0.025 + e * 0.35; float2 g = (float2(Ziarno.z, ZiarnoA) - 0.502) * 2.0 * s;
return float3(g.x * 0.7071 - g.y * 0.4082, g.x * 0.7071 + g.y * 0.4082, g.y * 0.8165);"""

H_BARWA = _SZ + _TW + _KU + """float3 c = lerp(Faktura * Odcien, Faktura / max(Srednia, float3(0.01, 0.01, 0.01)) * Podklad, Malowana);
c *= 1.0 + (N.x - 0.5) * 0.06 + (E.y - 0.5) * 0.05;
c = lerp(c, c * 0.60 + float3(0.075, 0.065, 0.050), saturate(Mat) * (0.50 + 0.30 * N.x + 0.15 * N.y) * (1.0 - w));
c = lerp(c, c * float3(0.62, 0.55, 0.50), saturate(Wylom) * smoothstep(0.35, 0.7, N.y * 0.6 + N.z * 0.4));
c = lerp(c, NowaFarba * (1.0 + (N.x - 0.5) * 0.04), w);
c = lerp(c, c * 0.72 + float3(0.050, 0.045, 0.035), saturate(Mat) * w * (0.35 + 0.35 * N.x));
float3 st = lerp(StaraFarba, float3(0.30, 0.26, 0.20), 0.20 + 0.15 * N.y) * (0.68 + 0.22 * N.x + 0.14 * E.x);
st *= 1.0 - 0.45 * (1.0 - smoothstep(0.0, 0.035, abs(E.y * 0.7 + N.y * 0.3 - 0.5))) * smoothstep(0.45, 0.6, N.x);
c = lerp(c, lerp(st, float3(0.44, 0.40, 0.33), 0.6 * saturate(4.0 * o * (1.0 - o))), o);
c *= lerp(float3(1.0, 1.0, 1.0), float3(0.70, 0.52, 0.40), W.y * (1.0 - r) * 0.75);
float rz = N.x * 0.15 + N.y * 0.25 + N.w * 0.35 + E.x * 0.25;
c = lerp(c, lerp(lerp(float3(0.040, 0.014, 0.007), float3(0.205, 0.066, 0.020), smoothstep(0.20, 0.62, rz)), float3(0.430, 0.170, 0.055), smoothstep(0.62, 0.90, rz)), r);
c *= lerp(float3(1.0, 1.0, 1.0), float3(0.62, 0.55, 0.46), W.x * (1.0 - d) * 0.8);
float bz = N.x * 0.25 + N.y * 0.15 + N.z * 0.20 + E.x * 0.20 + E.y * 0.20;
c = lerp(c, lerp(float3(0.052, 0.039, 0.025), float3(0.125, 0.101, 0.069), smoothstep(0.15, 0.85, bz)), d * (0.88 + 0.10 * N.y));
c = lerp(c, float3(0.30, 0.27, 0.225) * (0.85 + 0.30 * N.z), k * 0.85);
return saturate(c * (1.0 + 0.05 * Blysk));"""

# x: metaliczność, y: szorstkość, z: okluzja, w: ile powierzchni zasłania osad
H_POWIERZCHNIA = _SZ + _TW + _KU + """float m = lerp(ORM.z * MetalK, PodkladMetal, Malowana), s = saturate(ORM.y * SzorstkoscK) * (1.0 + (E.y - 0.5) * 0.14);
s = lerp(s, max(s, 0.62 + 0.18 * N.y), saturate(Mat) * (0.65 + 0.35 * N.x)); s = lerp(s, 0.75, saturate(Wylom) * 0.5);
s *= 1.0 - 0.28 * Blysk * (1.0 - w);
s = lerp(s, Lakier * (1.0 + (N.x - 0.5) * 0.12) + 0.32 * saturate(Mat) * N.x, w); m *= 1.0 - w;
s = lerp(s, 0.60 + 0.25 * E.x, o); m *= 1.0 - o;
s = lerp(s, 0.80, (W.y * (1.0 - r) + W.x * (1.0 - d)) * 0.5); m *= 1.0 - 0.6 * W.y * (1.0 - r);
float z = max(r, d); s = lerp(s, 0.84 + 0.15 * N.z, z); m *= 1.0 - z;
s = lerp(s, 0.93, k * 0.9); m *= 1.0 - k * 0.8;
return float4(saturate(m), clamp(s, 0.03, 1.0), saturate(ORM.x) * (1.0 - z * 0.35 * (1.0 - E.x)), max(max(z * 0.95, o), max(w, k * 0.55)));"""

H_NORMALNA = """float f = max(max(W.w, smoothstep(0.5, 1.0, W.z)), 0.75 * smoothstep(0.5, 1.0, max(W.x, W.y)));
float3 n = lerp(Faktura, float3(0.0, 0.0, 1.0), f);
return normalize(float3(n.xy - Nachylenie.xy, max(n.z, 0.15)));"""

H_SWIECENIE = """float z = max(max(smoothstep(0.5, 1.0, W.x), smoothstep(0.5, 1.0, W.y)), smoothstep(0.5, 1.0, W.z));
float k = lerp(lerp(1.0, z, saturate(Zakres)), Malowana * (1.0 - W.w) * (1.0 - z), saturate(Zakres - 1.0));
float b = 1.0 - saturate(abs(dot(Oko, Gora)));
return (Podswietlenie * k * (0.35 + 0.65 * b * b) + Kolor * Moc * (1.0 - 0.9 * max(smoothstep(0.5, 1.0, W.x), Zaslona))) * Naswietlenie;"""

H_KRYCIE = """float b = 1.0 - saturate(abs(dot(Oko, Gora))); b = b * b * b;
return saturate(max(lerp(Krycie, max(Krycie, 0.80), b), Zaslona));"""

# Świat: jedna próbka T_szum w dużym kaflu rozbija powtarzanie faktur
H_SWIAT_BARWA = """float3 c = Faktura * Odcien * (1.0 + (Szum.x - 0.5) * 0.18 + (Szum.y - 0.5) * 0.08);
c = lerp(c, c * float3(0.50, 0.44, 0.36), saturate(Zuzycie) * smoothstep(0.62, 0.92, Szum.y * 0.5 + SzumA * 0.2 + Szum.x * 0.3));
return saturate(c * lerp(1.0, 0.55, saturate(Mokro) * (1.0 - MetalK * ORM.z)));"""
H_SWIAT_POW = """float s = saturate(ORM.y * SzorstkoscK) * (1.0 + (Szum.x - 0.5) * 0.12 + (Szum.y - 0.5) * 0.10), kal = saturate(Mokro) * smoothstep(0.35, 0.6, Szum.x * 0.7 + Szum.y * 0.3);
s = lerp(s, max(s, 0.8), saturate(Zuzycie) * 0.4 * Szum.y); s = lerp(s, s * 0.55, saturate(Mokro)); s = lerp(s, 0.05, kal);
return float4(saturate(ORM.z * MetalK), clamp(s, 0.03, 1.0), saturate(ORM.x), kal);"""
H_SWIAT_NORM = "return normalize(float3(Faktura.xy * (1.0 - 0.85 * W.w), max(Faktura.z, 0.1)));"
H_CZASTKA = """float f = saturate(abs(dot(Oko, Gora))); return saturate(Krycie * lerp(1.0, f * f, step(Krycie, 0.95)));"""


# ---------- budowanie grafu ----------
class Graf:
    """Cienka warstwa na MaterialEditingLibrary: każde łączenie jest sprawdzane"""
    def __init__(s, nazwa):
        s.L = unreal.MaterialEditingLibrary; s.nazwa = nazwa; p = f'{KAT}/{nazwa}'; s.y = {}; s.par = {}; s.m = wczytaj(p)
        if s.m: s.L.delete_all_material_expressions(s.m)
        else: s.m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nazwa, KAT, unreal.Material, unreal.MaterialFactoryNew())
        if not s.m: raise RuntimeError('nie można utworzyć materiału ' + nazwa)

    def wezel(s, klasa, kol, **w):
        k = getattr(unreal, 'MaterialExpression' + klasa, None)
        if k is None: raise RuntimeError(f'brak węzła {klasa} w tej wersji silnika')
        y = s.y.get(kol, -600); s.y[kol] = y + (420 if klasa == 'Custom' else 260 if 'Texture' in klasa else 160)
        e = s.L.create_material_expression(s.m, k, kol * 420 - 2200, y)
        if e is None: raise RuntimeError(f'{s.nazwa}: nie powstał węzeł {klasa}')
        ustaw(e, wazne=True, **w); return e

    def lacz(s, z, wy, do, we):
        if not s.L.connect_material_expressions(z, wy, do, we): raise RuntimeError(f'{s.nazwa}: nie łączy się {type(z).__name__}.{wy or "0"} z {type(do).__name__}.{we or "0"}')

    def wyjscie(s, z, wy, co):
        if not s.L.connect_material_property(z, wy, getattr(unreal.MaterialProperty, co)): raise RuntimeError(f'{s.nazwa}: nie łączy się wyjście {co}')

    # Parametry: ten sam nazwany węzeł służy wszystkim odbiorcom
    def skalar(s, n, v=0.): return s.par.get(n) or s._par(n, s.wezel('ScalarParameter', 0, parameter_name=n, default_value=float(v)))
    def wektor(s, n, v=(0, 0, 0, 0)): return s.par.get(n) or s._par(n, s.wezel('VectorParameter', 0, parameter_name=n, default_value=unreal.LinearColor(*map(float, v))))
    def _par(s, n, e): ustaw(e, group='Zużycie' if n in ('Kurz', 'Rdza', 'Mat', 'Blysk', 'Wylom') else 'Maska' if n.startswith('Maska') else 'Powierzchnia'); s.par[n] = e; return e

    def tekstura(s, n, domyslna, probnik, uv=None, obiekt=False):
        t = wczytaj(f'{TEX}/{domyslna}')
        if not t: raise RuntimeError('brak tekstury zastępczej ' + domyslna)
        e = s.wezel('TextureObjectParameter' if obiekt else 'TextureSampleParameter2D', 1, parameter_name=n, texture=t)
        ustaw(e, wazne=True, sampler_type=getattr(unreal.MaterialSamplerType, 'SAMPLERTYPE_' + probnik))
        if uv and not any(s.L.connect_material_expressions(uv, '', e, w) for w in ('UVs', 'Coordinates', '')): raise RuntimeError(f'{s.nazwa}: nie łączy się UV tekstury {n}')
        return e

    def custom(s, opis, kod, ile, kol, wejscia):
        """wejscia: {nazwa: węzeł albo (węzeł, wyjście)}"""
        L = []
        for n in wejscia: c = unreal.CustomInput(); ustaw(c, wazne=True, input_name=n); L.append(c)
        e = s.wezel('Custom', kol, code=kod, description=opis, output_type=getattr(unreal.CustomMaterialOutputType, f'CMOT_FLOAT{ile}'), inputs=L)
        ustaw(e, show_code=False)
        for n, z in wejscia.items(): z = z if isinstance(z, tuple) else (z, ''); s.lacz(z[0], z[1], e, n)
        return e

    def czesc(s, z, kan, kol):
        e = s.wezel('ComponentMask', kol, r='r' in kan, g='g' in kan, b='b' in kan, a='a' in kan); s.lacz(z, '', e, ''); return e

    def lokalnie(s):
        """Pozycja piksela w układzie siatki, w cm"""
        w = s.wezel('WorldPosition', 0); t = s.wezel('TransformPosition', 1, transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD, transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL); s.lacz(w, '', t, ''); return t

    def koniec(s, uzycia=('INSTANCED_STATIC_MESHES',)):
        for u in ('STATIC_MESH',) + tuple(uzycia):
            q = wartosc('MaterialUsage', 'MATUSAGE_' + u)
            if q is not None: s.L.set_material_usage(s.m, q)
        s.L.recompile_material(s.m); zapamietaj(s.m, 'dz_wersja', wydanie())
        try: n = s.L.get_statistics(s.m).get_editor_property('num_pixel_shader_instructions')
        except Exception: n = 0
        if not E().save_loaded_asset(s.m, False): raise RuntimeError('nie zapisano materiału ' + s.nazwa)
        pisz(f'materiał {s.nazwa}: gotowy' + (f', {n} instrukcji' if n else '')); return s.m


def zapamietaj(o, k, v):
    try: E().set_metadata_tag(o, k, v)
    except Exception: pass
def pamieta(o, k):
    try: return str(E().get_metadata_tag(o, k))
    except Exception: return ''


def naswietlenie():
    """Moc = 1 ma na ekranie świecić jak biel: odwrotność ręcznej ekspozycji z dane/swiat.json. Świat ma emisję w nitach i tego nie używa"""
    e = (P.json_z(os.path.join(P.DANE, 'swiat.json'), {}) or {}).get('ekspozycja'); return round(2. ** -(e if isinstance(e, (int, float)) else -4.4), 3)
def wydanie(): return f'{WERSJA}/{naswietlenie()}'


def _blend(m, n): ustaw(m, wazne=True, blend_mode=getattr(unreal.BlendMode, 'BLEND_' + n))


def _szum(g, x, k1, k2=None):
    """Próbki szumu do węzłów Custom: {'Szum': …, 'SzumA': …, 'Ziarno': …, 'ZiarnoA': …}; kafle w cm"""
    u = g.custom('Rzut szumu', H_UV, 4, 1, {'Miejsce': x, 'Kafel1': g.skalar('KafelSzumu', k1), 'Kafel2': g.skalar('KafelZiarna', k2 or 5)}); o = {}
    for n, t, k in (('Szum', 'T_szum', 'rg'),) + ((('Ziarno', 'T_dz_ziarno', 'ba'),) if k2 else ()): z = g.tekstura(n, t, 'LINEAR_COLOR', g.czesc(u, k, 1)); o[n] = (z, 'RGB'); o[n + 'A'] = (z, 'A')
    return o


def przedmiotowy(nazwa):
    """Wspólny graf rzeczy na stole; rodzaj zmienia krycie i świecenie"""
    g = Graf(nazwa); m = g.m; szklo, napis, swieci = nazwa == 'M_Szklo', nazwa == 'M_Napis', nazwa == 'M_Swiecacy'
    _blend(m, 'TRANSLUCENT' if szklo else 'MASKED' if napis else 'OPAQUE')
    if szklo: ustaw(m, translucency_lighting_mode=wartosc('TranslucencyLightingMode', 'TLM_SURFACE_PER_PIXEL_LIGHTING', 'TLM_SURFACE'), refraction_method=wartosc('RefractionMode', 'RM_NONE'))
    if napis: ustaw(m, two_sided=True, dither_opacity_mask=True, opacity_mask_clip_value=.3333)
    x = g.lokalnie(); gora = g.wezel('VertexNormalWS', 0); oko = g.wezel('CameraVectorWS', 0); N = _szum(g, x, 14, 4.3)
    uv = g.wezel('TextureCoordinate', 0)
    if not napis: sk = g.wezel('Multiply', 1); g.lacz(uv, '', sk, 'A'); g.lacz(g.skalar('SkalaUV', 1), '', sk, 'B'); uv = sk
    bc = g.tekstura('Napis', 'T_dz_napis', 'COLOR') if napis else g.tekstura('Faktura', 'T_dz_biel', 'COLOR', uv)
    if napis: orm = g.wektor('ORM', (1, .5, 0, 0)); nor = g.wektor('Plasko', (0, 0, 1, 0))
    else: orm, nor = g.tekstura('FakturaORM', 'T_dz_orm', 'MASKS', uv), g.tekstura('FakturaN', 'T_dz_n', 'NORMAL', uv)
    wym = g.wektor('MaskaWymiar'); mal = g.skalar('Malowana', 0)
    W = g.custom('Warstwy', H_WARSTWY, 4, 2, {'Miejsce': x, **N, 'Maska': g.tekstura('Maska', 'T_dz_maska', 'LINEAR_COLOR', obiekt=True), 'MaskaWymiar': wym, 'MaskaRzad': (wym, 'A'), 'MaskaLo': g.wektor('MaskaLo'), 'MaskaKomorka': g.skalar('MaskaKomorka', 1), 'Rdza': g.skalar('Rdza'), 'Metalowa': g.skalar('Metalowa', 0), 'Malowana': mal})
    kurz, mat, wyl, bl = (g.skalar(n) for n in ('Kurz', 'Mat', 'Wylom', 'Blysk')); wsp = {'Gora': gora, 'W': W, **N, 'Malowana': mal, 'Kurz': kurz, 'Mat': mat, 'Wylom': wyl, 'Blysk': bl}
    pow_ = g.custom('Powierzchnia', H_POWIERZCHNIA, 4, 3, {**wsp, 'ORM': orm, 'Lakier': g.skalar('Lakier', .24), 'MetalK': g.skalar('MetalK', 1), 'SzorstkoscK': g.skalar('SzorstkoscK', 1), 'PodkladMetal': g.skalar('PodkladMetal', .85)})
    barwa = g.custom('Barwa', H_BARWA, 3, 3, {**wsp, 'Faktura': bc, 'Odcien': g.wektor('Odcien', (1, 1, 1, 1)), 'Srednia': g.wektor('Srednia', (1, 1, 1, 1)), 'Podklad': g.wektor('Podklad', (.397, .429, .445, 1)), 'StaraFarba': g.wektor('StaraFarba', (.18, .15, .11, 1)), 'NowaFarba': g.wektor('NowaFarba', (.5, .5, .5, 1))})
    nach = g.custom('Nachylenie', H_NACHYLENIE, 3, 3, {'W': W, 'Ziarno': N['Ziarno'], 'ZiarnoA': N['ZiarnoA']}); tr = g.wezel('Transform', 3, transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_TANGENT); g.lacz(nach, '', tr, '')
    norm = g.custom('Normalna', H_NORMALNA, 3, 4, {'Faktura': nor, 'W': W, 'Nachylenie': tr}); zas = g.czesc(pow_, 'a', 4) if szklo or swieci else g.skalar('Zaslona', 0); pod = g.wektor('Podswietlenie')
    swi = g.custom('Swiecenie', H_SWIECENIE, 3, 4, {'Podswietlenie': pod, 'Zakres': g.skalar('Zakres', 0), 'W': W, 'Malowana': mal, 'Oko': oko, 'Gora': gora, 'Kolor': g.wektor('Kolor', (0, 0, 0, 1) if not swieci else (1, .5, .15, 1)), 'Moc': g.skalar('Moc', 0 if not swieci else 1), 'Zaslona': zas, 'Naswietlenie': g.skalar('Naswietlenie', naswietlenie())})
    g.wyjscie(barwa, '', 'MP_BASE_COLOR'); g.wyjscie(norm, '', 'MP_NORMAL'); g.wyjscie(swi, '', 'MP_EMISSIVE_COLOR')
    for k, co in (('r', 'MP_METALLIC'), ('g', 'MP_ROUGHNESS'), ('b', 'MP_AMBIENT_OCCLUSION')): g.wyjscie(g.czesc(pow_, k, 4), '', co)
    if napis: g.wyjscie(bc, 'A', 'MP_OPACITY_MASK')
    if szklo: g.wyjscie(g.custom('Krycie', H_KRYCIE, 1, 5, {'Krycie': g.skalar('Krycie', .22), 'Oko': oko, 'Gora': gora, 'Zaslona': zas}), '', 'MP_OPACITY')
    return g.koniec()


def swiatowy(nazwa='M_Swiat'):
    g = Graf(nazwa); _blend(g.m, 'OPAQUE'); x = g.lokalnie(); uv = g.wezel('TextureCoordinate', 0); sk = g.wezel('Multiply', 1); g.lacz(uv, '', sk, 'A'); g.lacz(g.skalar('SkalaUV', 1), '', sk, 'B')
    bc, orm, nor = g.tekstura('Faktura', 'T_dz_biel', 'COLOR', sk), g.tekstura('FakturaORM', 'T_dz_orm', 'MASKS', sk), g.tekstura('FakturaN', 'T_dz_n', 'NORMAL', sk)
    N = _szum(g, x, 170); mok, zuz, mk = g.skalar('Mokro'), g.skalar('Zuzycie', .3), g.skalar('MetalK', 1)
    W = g.custom('Powierzchnia', H_SWIAT_POW, 4, 2, {'Szum': N['Szum'], 'ORM': orm, 'MetalK': mk, 'SzorstkoscK': g.skalar('SzorstkoscK', 1), 'Mokro': mok, 'Zuzycie': zuz})
    g.wyjscie(g.custom('Barwa', H_SWIAT_BARWA, 3, 2, {**N, 'Faktura': bc, 'Odcien': g.wektor('Odcien', (1, 1, 1, 1)), 'ORM': orm, 'MetalK': mk, 'Mokro': mok, 'Zuzycie': zuz}), '', 'MP_BASE_COLOR')
    g.wyjscie(g.custom('Normalna', H_SWIAT_NORM, 3, 3, {'Faktura': nor, 'W': W}), '', 'MP_NORMAL')
    for k, co in (('r', 'MP_METALLIC'), ('g', 'MP_ROUGHNESS'), ('b', 'MP_AMBIENT_OCCLUSION')): g.wyjscie(g.czesc(W, k, 3), '', co)
    e = g.wezel('Multiply', 2); g.lacz(g.wektor('Kolor', (0, 0, 0, 1)), '', e, 'A'); g.lacz(g.skalar('Moc', 0), '', e, 'B'); g.wyjscie(e, '', 'MP_EMISSIVE_COLOR')
    return g.koniec()


def czastka(nazwa='M_Czastka'):
    g = Graf(nazwa); _blend(g.m, 'TRANSLUCENT'); ustaw(g.m, translucency_lighting_mode=wartosc('TranslucencyLightingMode', 'TLM_VOLUMETRIC_NON_DIRECTIONAL'), refraction_method=wartosc('RefractionMode', 'RM_NONE'))
    k = g.wektor('Kolor', (.5, .5, .5, 1)); e = g.wezel('Multiply', 2); g.lacz(k, '', e, 'A'); g.lacz(g.skalar('Moc', 0), '', e, 'B'); e2 = g.wezel('Multiply', 3); g.lacz(e, '', e2, 'A'); g.lacz(g.skalar('Naswietlenie', naswietlenie()), '', e2, 'B'); r = g.skalar('Szorstkosc', .5)
    g.wyjscie(k, '', 'MP_BASE_COLOR'); g.wyjscie(e2, '', 'MP_EMISSIVE_COLOR'); g.wyjscie(r, '', 'MP_ROUGHNESS')
    g.wyjscie(g.custom('Krycie', H_CZASTKA, 1, 2, {'Krycie': g.skalar('Krycie', .3), 'Oko': g.wezel('CameraVectorWS', 0), 'Gora': g.wezel('VertexNormalWS', 0)}), '', 'MP_OPACITY')
    return g.koniec()


MATERIALY = {'M_Przedmiot': przedmiotowy, 'M_Szklo': przedmiotowy, 'M_Swiecacy': przedmiotowy, 'M_Napis': przedmiotowy, 'M_Swiat': swiatowy, 'M_Czastka': czastka}


# ---------- instancje ----------
def lin(c): return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))]


def zestaw(klucz):
    """Nazwa zestawu tekstur: własny albo najdłuższy początek nazwy (s_drewno_ciemne -> s_drewno)"""
    q = klucz.split('_')
    for i in range(len(q), 0, -1):
        n = '_'.join(q[:i])
        if any(E().does_asset_exist(f'{TEX}/T_{n}_{r}') for r in ('BC', 'N', 'ORM')): return n
    return None


def przepisy_instancji():
    """{nazwa instancji: (rodzic, tekstury, skalary, wektory)} – sama logika, bez tworzenia zasobów"""
    MAT = P.json_z(os.path.join(P.DANE, 'materialy.json')) or P.json_z(os.path.join(P.TRESC, 'Dane', 'materialy.json')) or {}; T = P.json_z(os.path.join(P.WE, 'Tekstury', 'materialy.json'), {}) or {}
    K = (P.json_z(os.path.join(P.WE, 'kontrola.json'), {}) or {}).get('pliki', {}); O = {}
    def tekstury(z, para=('Faktura', 'FakturaN', 'FakturaORM')): return {p: f'T_{z}_{r}' for p, r in zip(para, ('BC', 'N', 'ORM')) if z and E().does_asset_exist(f'{TEX}/T_{z}_{r}')}
    def zwykly(k, kol, met, szor, metalowy):
        z = zestaw(k); t = tekstury(z); s = {'Metalowa': float(metalowy), 'Malowana': 0.}; v = {}
        if 'Faktura' not in t: v['Odcien'] = kol
        if 'FakturaORM' not in t: s.update(MetalK=met, SzorstkoscK=szor)
        return t, s, v
    for klucz, m in MAT.items():
        k = P.ascii_(klucz); o = T.get(klucz, {}); kol, met, szor = lin(m[0]), float(m[1]), float(m[2]); met4 = len(m) > 3 and bool(m[3]); t, s, v = zwykly(k, kol, met, szor, met4)
        rodzaj = o.get('rodzaj') or ('swiecacy' if k in SWIECI and k not in SZKLO else 'szklo' if k in SZKLO else 'przedmiot')
        if k in SZKLO: rodzaj = 'szklo'
        if k in SWIECI: b, moc = SWIECI[k]; v['Kolor'] = lin(b); s['Moc'] = moc
        elif rodzaj == 'swiecacy': v['Kolor'] = kol; s['Moc'] = .15
        if rodzaj == 'szklo': s['Krycie'] = float(SZKLO.get(k, o.get('krycie', .3)))
        O['MI_' + k] = ({'szklo': 'M_Szklo', 'swiecacy': 'M_Swiecacy'}.get(rodzaj, 'M_Przedmiot'), t, s, v)
    # Farba: pod lakierem goła stal albo drewno; importuj.py wybiera wariant według przepisu
    for n, z, pod, met in (('MI_paint', 'steel', '#a9afb2', .85), ('MI_paint_wood', 'wood', '#8d6541', 0.)):
        t = tekstury(z); sr = lin(T.get(z, {}).get('kolor', MAT.get(z, ['#808080'])[0])) if 'Faktura' in t else [1, 1, 1]; 
        O[n] = ('M_Przedmiot', t, {'Metalowa': float(z == 'steel'), 'Malowana': 1., 'PodkladMetal': met, 'MetalK': met, 'SzorstkoscK': 1. if 'FakturaORM' in t else .5 if z == 'steel' else .75}, {'Srednia': sr, 'Podklad': lin(pod)})
    # Świat: klucze spoza materialy.json. Opis z Import/Swiat/materialy_swiata.json, w drugiej kolejności z GLB. UV siatek mają już skalę kafla.
    S = P.json_z(os.path.join(P.WE, 'Swiat', 'materialy_swiata.json'), {}) or {}; G = {k: m for f, q in K.items() if f.startswith('Swiat/') for k, m in q.get('materialy', {}).items()}
    for k in sorted({P.ascii_(k) for k in S if not k.startswith('_')} | set(G)):
        if 'MI_' + k in O or k == 'brak' or k.startswith('decal'): continue
        d, m = S.get(k), G.get(k); s = {}
        if d:
            kol, met, szor, kr, em, nit, szklo = lin(d['kolor']), float(d['metalicznosc']), float(d['szorstkosc']), float(d['krycie']), lin(d.get('emisja') or d['kolor']), float(d.get('emisja_nit') or 0), d.get('szklo') or d['krycie'] < 1; nt = d.get('tekstury') or {}
            t = {p: nt[r] for p, r in (('Faktura', 'BC'), ('FakturaN', 'N'), ('FakturaORM', 'ORM')) if r in nt and E().does_asset_exist(f'{TEX}/{nt[r]}')}
            if 'FakturaORM' in t and not met: met = 1.  # metaliczność daje wtedy sama faktura
        else:
            z = zestaw(k); t = tekstury(z); wlasny = z == k and 'Faktura' in t; kol, met, szor, kr, em, nit, szklo = m['kolor'][:3], m['metal'], m['szorstkosc'], m['kolor'][3], m['emisja'], m['sila'] if m['rodzaj'] == 'swiecacy' else 0, m['rodzaj'] == 'szklo'
            if wlasny: kol = [1., 1., 1.]; met = szor = 1.   # faktura klucza ma już swoją barwę
        s.update(MetalK=float(met), SzorstkoscK=float(szor)); v = {'Odcien': kol}; rodzic = 'M_Swiat'
        if nit: v['Kolor'] = em; s['Moc'] = float(nit)
        if szklo: rodzic = 'M_Szklo'; s['Krycie'] = min(1., max(.04, kr if kr < 1 else .2))
        if k == 's_deszcz': rodzic, t, s, v = 'M_Czastka', {}, {'Krycie': kr, 'Moc': .015, 'Szorstkosc': .1}, {'Kolor': kol}
        O['MI_' + k] = (rodzic, t, s, v)
    O['MI_deszcz'] = ('M_Czastka', {}, {'Krycie': .16, 'Moc': .015, 'Szorstkosc': .1}, {'Kolor': lin('#a9bccb')})
    # Napisy
    for d, id in napisy(): O[f'MI_napis_{id}'] = ('M_Napis', {'Napis': f'T_napis_{id}'}, {}, {})
    return O


def napisy():
    d = os.path.join(P.DANE, 'napisy'); return [(os.path.join(d, f), P.ascii_(f[:-4])) for f in sorted(os.listdir(d)) if f.endswith('.png')] if os.path.isdir(d) else []


def instancja(nazwa, rodzic, tex, skal, wek):
    L = unreal.MaterialEditingLibrary; p = f'{KAT}/{nazwa}'; opis = repr((WERSJA, rodzic, sorted(tex.items()), sorted(skal.items()), sorted((k, [round(x, 4) for x in v]) for k, v in wek.items()))); i = wczytaj(p)
    if i and pamieta(i, 'dz_opis') == opis: return False
    if not i: i = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nazwa, KAT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    if not i: raise RuntimeError('nie powstała instancja ' + nazwa)
    m = wczytaj(f'{KAT}/{rodzic}')
    if not m: raise RuntimeError('brak materiału ' + rodzic)
    L.set_material_instance_parent(i, m); L.clear_all_material_instance_parameters(i); zle = []
    for k, v in tex.items():
        t = wczytaj(f'{TEX}/{v}')
        if not t or not L.set_material_instance_texture_parameter_value(i, k, t): zle.append(f'{k}={v}')
    for k, v in skal.items():
        if not L.set_material_instance_scalar_parameter_value(i, k, float(v)): zle.append(k)
    for k, v in wek.items():
        if not L.set_material_instance_vector_parameter_value(i, k, unreal.LinearColor(*[float(x) for x in v[:3]], 1.)): zle.append(k)
    L.update_material_instance(i); zapamietaj(i, 'dz_opis', opis)
    # W części wersji silnika te funkcje zwracają fałsz mimo powodzenia, więc to tylko ostrzeżenie
    if zle: _watpliwe.append(nazwa + ': ' + ', '.join(zle))
    if not E().save_loaded_asset(i, False): raise RuntimeError('nie zapisano instancji ' + nazwa)
    return True


_watpliwe = []
def zbuduj(od_nowa=False):
    """Zwraca listę błędów. Tekstury zastępcze T_dz_* muszą już być w projekcie (robi je importuj.py)"""
    bledy = []; nowe = set()
    for n, f in MATERIALY.items():
        m = wczytaj(f'{KAT}/{n}')
        if m and not od_nowa and pamieta(m, 'dz_wersja') == wydanie(): continue
        try: f(n); nowe.add(n)
        except Exception as e: bledy.append(f'{n}: {e}'); pisz(f'materiał {n}: {e}', True)
    ile = 0
    for n, q in przepisy_instancji().items():
        try: ile += instancja(n, *q)
        except Exception as e: bledy.append(f'{n}: {e}'); pisz(f'{n}: {e}', True)
    if _watpliwe: pisz(f'instancje z nieprzyjętymi parametrami ({len(_watpliwe)}), np. {_watpliwe[0]}', True)
    pisz(f'materiały: zbudowane od nowa {len(nowe)}, instancji zmienionych {ile}'); return bledy


if __name__ != 'materialy_ue':   # uruchomione osobno: najpierw tekstury, bo instancje ich potrzebują
    import importuj; importuj.main(('tekstury', 'materialy'))
