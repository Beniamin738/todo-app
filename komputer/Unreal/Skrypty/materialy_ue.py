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
M_Szklo, M_Swiecacy, M_Czastka: Kolor, Krycie, Moc (siła świecenia). M_Swiat: Odcien, SkalaUV, Mokro, Zuzycie, Kolor i Moc."""
import os, sys
sys.dont_write_bytecode = True
import unreal
try: _TU = os.path.dirname(os.path.abspath(__file__))
except NameError: _TU = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Skrypty')
if _TU not in sys.path: sys.path.insert(0, _TU)
import przygotuj as P

WERSJA = 3  # zmiana buduje materiały od nowa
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
# Funkcje w strukturze, bo ciało węzła Custom trafia do środka funkcji. Bez ddx/ddy: w Nanite liczy to shader obliczeniowy.
WSPOLNE = """
struct FDz
{
	float3 Los(int3 i)
	{
		uint n = uint(i.x) * 1597334673u ^ uint(i.y) * 3812015801u ^ uint(i.z) * 2798796415u;
		n = (n ^ (n >> 15u)) * 2246822519u; n = (n ^ (n >> 13u)) * 3266489917u; n = n ^ (n >> 16u);
		return float3(float(n & 1023u), float((n >> 10u) & 1023u), float((n >> 20u) & 1023u)) / 1023.0;
	}
	float3 Szum(float3 p)
	{
		float3 f = floor(p); int3 i = int3(f); f = p - f; f = f * f * (3.0 - 2.0 * f);
		float3 a = lerp(lerp(Los(i), Los(i + int3(1, 0, 0)), f.x), lerp(Los(i + int3(0, 1, 0)), Los(i + int3(1, 1, 0)), f.x), f.y);
		float3 b = lerp(lerp(Los(i + int3(0, 0, 1)), Los(i + int3(1, 0, 1)), f.x), lerp(Los(i + int3(0, 1, 1)), Los(i + int3(1, 1, 1)), f.x), f.y);
		return lerp(a, b, f.z);
	}
	// Pasma: plamy co 3 cm, zacieki co 8 mm, drobiny co 2 mm, ziarno poniżej milimetra
	float3 A(float3 p) { return Szum(p * 0.33 + float3(11.3, 5.1, 7.7)); }
	float3 B(float3 p) { return Szum(p * 1.21 + float3(3.7, 19.2, 1.4)); }
	float3 C(float3 p) { return Szum(p * 4.70 + float3(27.1, 8.8, 14.9)); }
	float3 D(float3 p) { return Szum(p * 15.3 + float3(5.9, 33.4, 21.6)); }
	float Twardy(float q) { return smoothstep(0.5, 1.0, q); }
"""
MASKA = """
	float4 Plat(Texture2D T, SamplerState S, float2 xy, float k, float4 W, float2 R)
	{
		float w = floor((k + 0.5) / W.w);
		return T.SampleLevel(S, (float2(k - w * W.w, w) * W.xy + xy) / R, 0.0);
	}
	float4 Maska(Texture2D T, SamplerState S, float3 p, float4 W, float3 lo, float kom)
	{
		float4 m = float4(0.0, 0.0, 0.0, 1.0);
		if (W.x > 0.5)
		{
			W.w = max(1.0, floor(W.w + 0.5)); float2 R = float2(W.x * W.w, W.y * ceil(W.z / W.w - 0.001));
			float3 g = (p - lo) / max(kom, 0.0001); float2 xy = clamp(g.xy, float2(0.5, 0.5), W.xy - 0.5);
			float z = clamp(g.z - 0.5, 0.0, W.z - 1.0), k = min(floor(z), max(W.z - 2.0, 0.0));
			m = lerp(Plat(T, S, xy, k, W, R), Plat(T, S, xy, min(k + 1.0, W.z - 1.0), W, R), z - k);
		}
		return m;
	}
	// Szerokie progi 0..1: Twardy(q) to sama warstwa, reszta to zaciek wokół niej. Zero w masce daje dokładnie zero.
	float4 Warstwy(float4 m, float Rdza, float Metalowa, float Malowana, float3 a, float3 b, float3 c)
	{
		float3 v = float3(m.r, max(m.g, Rdza) * Metalowa, m.b * Malowana), n = a * 0.20 + b * 0.45 + c * 0.35;
		float3 q = smoothstep(0.18, 0.62, v * 1.5 - 0.25 + (n - 0.5) * 0.85) * step(0.004, v);
		q.z *= 1.0 - 0.95 * smoothstep(0.60, 0.65, a.z * 0.40 + b.y * 0.25 + c.x * 0.35);
		return float4(q, Malowana * smoothstep(0.15, 0.75, m.a + (b.x * 0.4 + c.z * 0.6 - 0.5) * 1.6 * m.a * (1.0 - m.a)));
	}
	float Wysokosc(float4 q, float3 b, float3 c)
	{
		float o = Twardy(q.z), r = Twardy(q.y), d = Twardy(q.x);
		return q.w * 0.35 + o * (0.75 + 0.25 * c.x) + r * (0.25 + 0.75 * c.y + 0.3 * b.y) + d * (0.15 + 0.8 * c.x + 0.45 * b.x);
	}
"""
KONIEC = "};\nFDz Dz;\n"
_M = ['Miejsce', 'Maska', 'MaskaWymiar', 'MaskaRzad', 'MaskaLo', 'MaskaKomorka', 'Rdza', 'Metalowa', 'Malowana']
_CZYT = "float3 a = Dz.A(Miejsce), b = Dz.B(Miejsce), c = Dz.C(Miejsce);\n"

# q: (brud, rdza, stara farba, nowa farba)
H_WARSTWY = WSPOLNE + MASKA + KONIEC + _CZYT + "return Dz.Warstwy(Dz.Maska(Maska, MaskaSampler, Miejsce, float4(MaskaWymiar, MaskaRzad), MaskaLo, MaskaKomorka), Rdza, Metalowa, Malowana, a, b, c);"

# Nachylenie warstw w układzie części: krawędź farby i grudki brudu łapią światło
H_NACHYLENIE = WSPOLNE + MASKA + KONIEC + """float4 W = float4(MaskaWymiar, MaskaRzad); float3 g = float3(0.0, 0.0, 0.0); float h[4]; float ile = 0.0;
for (int i = 0; i < 4; i++)
{
	h[i] = 0.0;
	if (i == 0 || ile > 0.0)
	{
		float3 p = Miejsce + float3(i == 1 ? 0.035 : 0.0, i == 2 ? 0.035 : 0.0, i == 3 ? 0.035 : 0.0); float3 a = Dz.A(p), b = Dz.B(p), c = Dz.C(p);
		float4 q = Dz.Warstwy(Dz.Maska(Maska, MaskaSampler, p, W, MaskaLo, MaskaKomorka), Rdza, Metalowa, Malowana, a, b, c);
		h[i] = Dz.Wysokosc(q, b, c); if (i == 0) ile = max(max(q.x, q.y), max(q.z, q.w * (1.0 - q.w)));
	}
}
if (ile > 0.0) g = float3(h[1] - h[0], h[2] - h[0], h[3] - h[0]) * (0.022 / 0.035);
return clamp(g, -0.7, 0.7);"""

H_KURZ = """float up = saturate(Gora.z * 0.5 + 0.5), k = saturate(Kurz * (0.35 + 0.75 * up) * (0.45 + 1.1 * (b.z * 0.5 + c.y * 0.5)));
"""
H_BARWA = WSPOLNE + KONIEC + _CZYT + H_KURZ + """float3 e = Dz.D(Miejsce); float d = Dz.Twardy(W.x), r = Dz.Twardy(W.y), o = Dz.Twardy(W.z), w = W.w;
float3 k0 = lerp(Faktura * Odcien, Faktura / max(Srednia, float3(0.01, 0.01, 0.01)) * Podklad, Malowana);
k0 *= 1.0 + (a.y - 0.5) * 0.10 + (b.z - 0.5) * 0.04;
k0 = lerp(k0, k0 * 0.60 + float3(0.075, 0.065, 0.050), saturate(Mat) * (0.50 + 0.45 * a.z) * (1.0 - w));
k0 = lerp(k0, k0 * float3(0.62, 0.55, 0.50), saturate(Wylom) * smoothstep(0.35, 0.7, b.x * 0.6 + c.x * 0.4));
k0 = lerp(k0, NowaFarba * (1.0 + (a.x - 0.5) * 0.05), w);
k0 = lerp(k0, k0 * 0.72 + float3(0.05, 0.045, 0.035), saturate(Mat) * w * (0.35 + 0.5 * a.z));
float3 st = lerp(StaraFarba, float3(0.30, 0.26, 0.20), 0.20 + 0.15 * b.y) * (0.58 + 0.50 * a.x);
st *= 1.0 - 0.45 * (1.0 - smoothstep(0.0, 0.05, abs(b.z * 0.6 + c.z * 0.4 - 0.5))) * smoothstep(0.45, 0.6, a.y);
st = lerp(st, float3(0.44, 0.40, 0.33), 0.75 * saturate(4.0 * o * (1.0 - o)));
k0 = lerp(k0, st, o);
k0 *= lerp(float3(1.0, 1.0, 1.0), float3(0.70, 0.52, 0.40), W.y * (1.0 - r) * 0.75);
float rz = saturate((a.y * 0.25 + b.y * 0.35 + c.y * 0.30 + e.y * 0.25 - 0.575) * 2.2 + 0.42);
float3 rd = lerp(float3(0.040, 0.014, 0.007), float3(0.205, 0.066, 0.020), smoothstep(0.0, 0.62, rz)); rd = lerp(rd, float3(0.430, 0.170, 0.055), smoothstep(0.62, 1.0, rz));
k0 = lerp(k0, rd, r);
k0 *= lerp(float3(1.0, 1.0, 1.0), float3(0.62, 0.55, 0.46), W.x * (1.0 - d) * 0.8);
float bz = saturate((a.x * 0.35 + b.z * 0.25 + c.y * 0.22 + e.z * 0.33 - 0.575) * 1.5 + 0.40);
k0 = lerp(k0, lerp(float3(0.030, 0.021, 0.013), float3(0.150, 0.122, 0.083), bz) * (0.80 + 0.40 * a.y), d * (0.86 + 0.12 * smoothstep(0.3, 0.7, b.y)));
k0 = lerp(k0, float3(0.30, 0.27, 0.225) * (0.8 + 0.4 * c.x), k * 0.85);
return saturate(k0 * (1.0 + 0.05 * Blysk));"""

# x: metaliczność, y: szorstkość, z: okluzja, w: ile powierzchni zasłania osad
H_POWIERZCHNIA = WSPOLNE + KONIEC + _CZYT + H_KURZ + """float d = Dz.Twardy(W.x), r = Dz.Twardy(W.y), o = Dz.Twardy(W.z), w = W.w;
float m = lerp(ORM.z * MetalK, PodkladMetal, Malowana), s = saturate(ORM.y * SzorstkoscK) * (1.0 + (a.y - 0.5) * 0.16);
s = lerp(s, max(s, 0.62 + 0.20 * b.y), saturate(Mat) * (0.65 + 0.35 * a.z)); s = lerp(s, 0.75, saturate(Wylom) * 0.5);
s *= 1.0 - 0.28 * Blysk * (1.0 - w);
s = lerp(s, saturate(LakierORM.y) * (1.0 + (a.x - 0.5) * 0.12) + 0.32 * saturate(Mat) * a.z, w); m *= 1.0 - w;
s = lerp(s, 0.60 + 0.25 * c.y, o); m *= 1.0 - o;
s = lerp(s, 0.80, (W.y * (1.0 - r) + W.x * (1.0 - d)) * 0.5); m *= 1.0 - 0.6 * W.y * (1.0 - r);
float z = max(r, d); s = lerp(s, 0.84 + 0.15 * c.x, z); m *= 1.0 - z;
s = lerp(s, 0.93, k * 0.9); m *= 1.0 - k * 0.8;
return float4(saturate(m), clamp(s, 0.03, 1.0), saturate(ORM.x) * (1.0 - z * 0.35 * (1.0 - c.x)), max(max(z * 0.95, o), max(w, k * 0.55)));"""

H_NORMALNA = """float r = smoothstep(0.5, 1.0, max(W.x, W.y)), f = max(W.w, smoothstep(0.5, 1.0, W.z));
float3 n = lerp(Faktura, Lakier, f); n = lerp(n, float3(0.0, 0.0, 1.0), r * 0.75);
return normalize(float3(n.xy - Nachylenie.xy, max(n.z, 0.15)));"""

H_SWIECENIE = """float z = max(max(smoothstep(0.5, 1.0, W.x), smoothstep(0.5, 1.0, W.y)), smoothstep(0.5, 1.0, W.z));
float k = Zakres < 1.0 ? lerp(1.0, z, saturate(Zakres)) : lerp(z, Malowana * (1.0 - W.w) * (1.0 - z), saturate(Zakres - 1.0));
float b = 1.0 - saturate(abs(dot(normalize(Oko), normalize(Gora))));
return Podswietlenie * k * (0.35 + 0.65 * b * b) + Kolor * Moc * (1.0 - 0.9 * max(smoothstep(0.5, 1.0, W.x), Zaslona));"""

H_KRYCIE = """float b = 1.0 - saturate(abs(dot(normalize(Oko), normalize(Gora)))); b = b * b * b;
return saturate(max(lerp(Krycie, max(Krycie, 0.80), b), Zaslona));"""

H_SWIAT_BARWA = WSPOLNE + KONIEC + """float3 a = Dz.Szum(Miejsce * 0.021 + 3.1), b = Dz.Szum(Miejsce * 0.093 + 7.7), c = Dz.C(Miejsce * 0.2);
float3 k = Faktura * Odcien * (1.0 + (a.x - 0.5) * 0.22 + (b.y - 0.5) * 0.10);
k = lerp(k, k * float3(0.50, 0.44, 0.36), saturate(Zuzycie) * smoothstep(0.45, 0.75, a.y * 0.5 + b.x * 0.35 + c.z * 0.15));
return saturate(k * lerp(1.0, 0.55, saturate(Mokro) * (1.0 - MetalK * ORM.z)));"""
H_SWIAT_POW = WSPOLNE + KONIEC + """float3 a = Dz.Szum(Miejsce * 0.021 + 3.1), b = Dz.Szum(Miejsce * 0.093 + 7.7);
float s = saturate(ORM.y * SzorstkoscK) * (1.0 + (a.z - 0.5) * 0.20 + (b.z - 0.5) * 0.10), kal = saturate(Mokro) * smoothstep(0.35, 0.6, a.x * 0.6 + b.x * 0.4);
s = lerp(s, max(s, 0.8), saturate(Zuzycie) * 0.5 * a.y); s = lerp(s, s * 0.55, saturate(Mokro)); s = lerp(s, 0.05, kal);
return float4(saturate(ORM.z * MetalK), clamp(s, 0.03, 1.0), saturate(ORM.x), kal);"""
H_SWIAT_NORM = "return normalize(float3(Faktura.xy * (1.0 - 0.85 * W.w), max(Faktura.z, 0.1)));"
H_CZASTKA = """float f = saturate(abs(dot(normalize(Oko), normalize(Gora)))); return saturate(Krycie * lerp(1.0, f * f, step(Krycie, 0.95)));"""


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

    def koniec(s, uzycia=('INSTANCED_STATIC_MESHES', 'NANITE')):
        for u in ('STATIC_MESH',) + tuple(uzycia):
            q = wartosc('MaterialUsage', 'MATUSAGE_' + u)
            if q is not None: s.L.set_material_usage(s.m, q)
        s.L.recompile_material(s.m); zapamietaj(s.m, 'dz_wersja', str(WERSJA))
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


def _blend(m, n): ustaw(m, wazne=True, blend_mode=getattr(unreal.BlendMode, 'BLEND_' + n))


def przedmiotowy(nazwa):
    """Wspólny graf rzeczy na stole; rodzaj zmienia krycie i świecenie"""
    g = Graf(nazwa); m = g.m; szklo, napis, swieci = nazwa == 'M_Szklo', nazwa == 'M_Napis', nazwa == 'M_Swiecacy'
    _blend(m, 'TRANSLUCENT' if szklo else 'MASKED' if napis else 'OPAQUE')
    if szklo: ustaw(m, translucency_lighting_mode=wartosc('TranslucencyLightingMode', 'TLM_SURFACE_PER_PIXEL_LIGHTING', 'TLM_SURFACE'), allow_front_layer_translucency=True, refraction_method=wartosc('RefractionMode', 'RM_NONE'))
    if napis: ustaw(m, two_sided=True, dither_opacity_mask=True, opacity_mask_clip_value=.3333)
    x = g.lokalnie(); gora = g.wezel('VertexNormalWS', 0); oko = g.wezel('CameraVectorWS', 0)
    uv = g.wezel('TextureCoordinate', 0)
    if not napis: sk = g.wezel('Multiply', 1); g.lacz(uv, '', sk, 'A'); g.lacz(g.skalar('SkalaUV', 1), '', sk, 'B'); uv = sk
    bc = g.tekstura('Napis', 'T_dz_napis', 'COLOR') if napis else g.tekstura('Faktura', 'T_dz_biel', 'COLOR', uv)
    if napis: orm = lak = g.wektor('ORM', (1, .5, 0, 0)); nor = lnor = g.wektor('Plasko', (0, 0, 1, 0))
    else: orm, nor = g.tekstura('FakturaORM', 'T_dz_orm', 'MASKS', uv), g.tekstura('FakturaN', 'T_dz_n', 'NORMAL', uv); lak, lnor = (g.tekstura('LakierORM', 'T_dz_lakier', 'MASKS', uv), g.tekstura('LakierN', 'T_dz_n', 'NORMAL', uv)) if nazwa == 'M_Przedmiot' else (orm, nor)
    wym = g.wektor('MaskaWymiar'); mal = g.skalar('Malowana', 0)
    M = {'Miejsce': x, 'Maska': g.tekstura('Maska', 'T_dz_maska', 'LINEAR_COLOR', obiekt=True), 'MaskaWymiar': wym, 'MaskaRzad': (wym, 'A'), 'MaskaLo': g.wektor('MaskaLo'), 'MaskaKomorka': g.skalar('MaskaKomorka', 1), 'Rdza': g.skalar('Rdza'), 'Metalowa': g.skalar('Metalowa', 0), 'Malowana': mal}
    W = g.custom('Warstwy', H_WARSTWY, 4, 2, M); kurz, mat, wyl, bl = (g.skalar(n) for n in ('Kurz', 'Mat', 'Wylom', 'Blysk'))
    pow_ = g.custom('Powierzchnia', H_POWIERZCHNIA, 4, 3, {'Miejsce': x, 'Gora': gora, 'W': W, 'ORM': orm, 'LakierORM': lak, 'MetalK': g.skalar('MetalK', 1), 'SzorstkoscK': g.skalar('SzorstkoscK', 1), 'PodkladMetal': g.skalar('PodkladMetal', .85), 'Malowana': mal, 'Kurz': kurz, 'Mat': mat, 'Wylom': wyl, 'Blysk': bl})
    barwa = g.custom('Barwa', H_BARWA, 3, 3, {'Miejsce': x, 'Gora': gora, 'W': W, 'Faktura': bc, 'Odcien': g.wektor('Odcien', (1, 1, 1, 1)), 'Srednia': g.wektor('Srednia', (1, 1, 1, 1)), 'Podklad': g.wektor('Podklad', (.397, .429, .445, 1)), 'Malowana': mal, 'StaraFarba': g.wektor('StaraFarba', (.18, .15, .11, 1)), 'NowaFarba': g.wektor('NowaFarba', (.5, .5, .5, 1)), 'Kurz': kurz, 'Mat': mat, 'Wylom': wyl, 'Blysk': bl})
    nach = g.custom('Nachylenie', H_NACHYLENIE, 3, 2, M); tr = g.wezel('Transform', 3, transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_TANGENT); g.lacz(nach, '', tr, '')
    norm = g.custom('Normalna', H_NORMALNA, 3, 4, {'Faktura': nor, 'Lakier': lnor, 'W': W, 'Nachylenie': tr}); zas = g.czesc(pow_, 'a', 4) if szklo or swieci else g.skalar('Zaslona', 0); pod = g.wektor('Podswietlenie')
    swi = g.custom('Swiecenie', H_SWIECENIE, 3, 4, {'Podswietlenie': pod, 'Zakres': g.skalar('Zakres', 0), 'W': W, 'Malowana': mal, 'Oko': oko, 'Gora': gora, 'Kolor': g.wektor('Kolor', (0, 0, 0, 1) if not swieci else (1, .5, .15, 1)), 'Moc': g.skalar('Moc', 0 if not swieci else 1), 'Zaslona': zas})
    g.wyjscie(barwa, '', 'MP_BASE_COLOR'); g.wyjscie(norm, '', 'MP_NORMAL'); g.wyjscie(swi, '', 'MP_EMISSIVE_COLOR')
    for k, co in (('r', 'MP_METALLIC'), ('g', 'MP_ROUGHNESS'), ('b', 'MP_AMBIENT_OCCLUSION')): g.wyjscie(g.czesc(pow_, k, 4), '', co)
    if napis: g.wyjscie(bc, 'A', 'MP_OPACITY_MASK')
    if szklo: g.wyjscie(g.custom('Krycie', H_KRYCIE, 1, 5, {'Krycie': g.skalar('Krycie', .22), 'Oko': oko, 'Gora': gora, 'Zaslona': zas}), '', 'MP_OPACITY')
    return g.koniec(('INSTANCED_STATIC_MESHES',) if szklo else ('INSTANCED_STATIC_MESHES', 'NANITE'))


def swiatowy(nazwa='M_Swiat'):
    g = Graf(nazwa); _blend(g.m, 'OPAQUE'); x = g.lokalnie(); uv = g.wezel('TextureCoordinate', 0); sk = g.wezel('Multiply', 1); g.lacz(uv, '', sk, 'A'); g.lacz(g.skalar('SkalaUV', 1), '', sk, 'B')
    bc, orm, nor = g.tekstura('Faktura', 'T_dz_biel', 'COLOR', sk), g.tekstura('FakturaORM', 'T_dz_orm', 'MASKS', sk), g.tekstura('FakturaN', 'T_dz_n', 'NORMAL', sk)
    mok, zuz, mk = g.skalar('Mokro'), g.skalar('Zuzycie', .35), g.skalar('MetalK', 1)
    W = g.custom('Powierzchnia', H_SWIAT_POW, 4, 2, {'Miejsce': x, 'ORM': orm, 'MetalK': mk, 'SzorstkoscK': g.skalar('SzorstkoscK', 1), 'Mokro': mok, 'Zuzycie': zuz})
    g.wyjscie(g.custom('Barwa', H_SWIAT_BARWA, 3, 2, {'Miejsce': x, 'Faktura': bc, 'Odcien': g.wektor('Odcien', (1, 1, 1, 1)), 'ORM': orm, 'MetalK': mk, 'Mokro': mok, 'Zuzycie': zuz}), '', 'MP_BASE_COLOR')
    g.wyjscie(g.custom('Normalna', H_SWIAT_NORM, 3, 3, {'Faktura': nor, 'W': W}), '', 'MP_NORMAL')
    for k, co in (('r', 'MP_METALLIC'), ('g', 'MP_ROUGHNESS'), ('b', 'MP_AMBIENT_OCCLUSION')): g.wyjscie(g.czesc(W, k, 3), '', co)
    e = g.wezel('Multiply', 2); g.lacz(g.wektor('Kolor', (0, 0, 0, 1)), '', e, 'A'); g.lacz(g.skalar('Moc', 0), '', e, 'B'); e2 = g.wezel('Multiply', 3); g.lacz(e, '', e2, 'A'); g.lacz(bc, 'RGB', e2, 'B'); g.wyjscie(e2, '', 'MP_EMISSIVE_COLOR')
    return g.koniec()


def czastka(nazwa='M_Czastka'):
    g = Graf(nazwa); _blend(g.m, 'TRANSLUCENT'); ustaw(g.m, translucency_lighting_mode=wartosc('TranslucencyLightingMode', 'TLM_VOLUMETRIC_NON_DIRECTIONAL'), refraction_method=wartosc('RefractionMode', 'RM_NONE'))
    k = g.wektor('Kolor', (.5, .5, .5, 1)); e = g.wezel('Multiply', 2); g.lacz(k, '', e, 'A'); g.lacz(g.skalar('Moc', 0), '', e, 'B'); r = g.skalar('Szorstkosc', .5)
    g.wyjscie(k, '', 'MP_BASE_COLOR'); g.wyjscie(e, '', 'MP_EMISSIVE_COLOR'); g.wyjscie(r, '', 'MP_ROUGHNESS')
    g.wyjscie(g.custom('Krycie', H_CZASTKA, 1, 2, {'Krycie': g.skalar('Krycie', .3), 'Oko': g.wezel('CameraVectorWS', 0), 'Gora': g.wezel('VertexNormalWS', 0)}), '', 'MP_OPACITY')
    return g.koniec(('INSTANCED_STATIC_MESHES',))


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
        t = tekstury(z); sr = lin(T.get(z, {}).get('kolor', MAT.get(z, ['#808080'])[0])) if 'Faktura' in t else [1, 1, 1]; t.update({p: x for p, x in tekstury('paint', ('', 'LakierN', 'LakierORM')).items() if p})
        O[n] = ('M_Przedmiot', t, {'Metalowa': float(z == 'steel'), 'Malowana': 1., 'PodkladMetal': met, 'MetalK': met, 'SzorstkoscK': 1. if 'FakturaORM' in t else .5 if z == 'steel' else .75}, {'Srednia': sr, 'Podklad': lin(pod)})
    # Świat: klucze spoza materialy.json, opis bierzemy z GLB
    for f, q in K.items():
        if not f.startswith('Swiat/'): continue
        for k, m in q.get('materialy', {}).items():
            if 'MI_' + k in O or k == 'brak' or k.startswith('decal'): continue
            t, s, v = zwykly(k, m['kolor'][:3], m['metal'], m['szorstkosc'], False); s.pop('Metalowa'); s.pop('Malowana'); v['Odcien'] = m['kolor'][:3]; r = m['rodzaj']; rodzic = 'M_Swiat'
            if r == 'swiecacy': rodzic = 'M_Swiecacy'; v['Kolor'] = m['emisja']; s['Moc'] = float(m['sila'])
            elif r == 'szklo': rodzic = 'M_Szklo'; s['Krycie'] = min(1., max(.05, m['kolor'][3] if m['kolor'][3] < 1 else .2))
            O['MI_' + k] = (rodzic, t, s, v)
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
        if m and not od_nowa and pamieta(m, 'dz_wersja') == str(WERSJA): continue
        try: f(n); nowe.add(n)
        except Exception as e: bledy.append(f'{n}: {e}'); pisz(f'materiał {n}: {e}', True)
    ile = 0
    for n, q in przepisy_instancji().items():
        try: ile += instancja(n, *q)
        except Exception as e: bledy.append(f'{n}: {e}'); pisz(f'{n}: {e}', True)
    if _watpliwe: pisz(f'instancje z nieprzyjętymi parametrami ({len(_watpliwe)}), np. {_watpliwe[0]}', True)
    pisz(f'materiały: zbudowane od nowa {len(nowe)}, instancji zmienionych {ile}'); return bledy


if __name__ == '__main__':
    b = zbuduj(True)
    if b: raise RuntimeError('DZ: materiały z błędami: ' + '; '.join(b))
