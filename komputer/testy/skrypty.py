"""Testy skryptów edytora bez Unreala: python3 testy/skrypty.py
Skrypty z Unreal/Skrypty chodzą tu na atrapie modułu unreal, która zna tylko nazwy istniejące w wersjach 5.4, 5.5 i 5.6, na prawdziwych plikach z Import/.
HLSL z materialy_ue.py kompiluje się tu jako C++ (clang, wektory ext_vector_type) i liczy na próbkach."""
import json, os, random, re, shutil, subprocess, sys, tempfile, types
sys.dont_write_bytecode = True

# ---------- HLSL jako C++ ----------
HLSL_H = r'''
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <type_traits>
#include <vector>
#include <thread>
#include <string>
typedef unsigned int uint;
typedef float float2 __attribute__((ext_vector_type(2))); typedef float float3 __attribute__((ext_vector_type(3))); typedef float float4 __attribute__((ext_vector_type(4)));
typedef int int2 __attribute__((ext_vector_type(2))); typedef int int3 __attribute__((ext_vector_type(3)));
static inline float2 mk2(float a, float b) { float2 r; r.x = a; r.y = b; return r; }
static inline float3 mk3(float a, float b, float c) { float3 r; r.x = a; r.y = b; r.z = c; return r; }
static inline float3 mk3(float2 a, float c) { return mk3(a.x, a.y, c); }
static inline float4 mk4(float a, float b, float c, float d) { float4 r; r.x = a; r.y = b; r.z = c; r.w = d; return r; }
static inline float4 mk4(float3 a, float d) { return mk4(a.x, a.y, a.z, d); }
static inline int3 mki(int a, int b, int c) { int3 r; r.x = a; r.y = b; r.z = c; return r; }
static inline int3 mki(float3 a) { return mki(int(a.x), int(a.y), int(a.z)); }
#define F1(N, E) static inline float N(float x) { return E; } static inline float2 N(float2 v) { return mk2(N(v.x), N(v.y)); } static inline float3 N(float3 v) { return mk3(N(v.x), N(v.y), N(v.z)); }
F1(hfloor, std::floor(x)) F1(hceil, std::ceil(x)) F1(saturate, x < 0.f ? 0.f : x > 1.f ? 1.f : x) F1(habs, std::fabs(x)) F1(hsqrt, std::sqrt(x))
#define F2(N, E) static inline float N(float a, float b) { return E; } static inline float2 N(float2 a, float2 b) { return mk2(N(a.x, b.x), N(a.y, b.y)); } static inline float3 N(float3 a, float3 b) { return mk3(N(a.x, b.x), N(a.y, b.y), N(a.z, b.z)); } static inline float3 N(float3 a, float b) { return N(a, mk3(b, b, b)); } static inline float3 N(float a, float3 b) { return N(mk3(a, a, a), b); }
F2(hmin, a < b ? a : b) F2(hmax, a > b ? a : b) F2(step, b >= a ? 1.f : 0.f)
static inline float clamp(float x, float a, float b) { return hmin(hmax(x, a), b); } static inline float2 clamp(float2 x, float2 a, float2 b) { return hmin(hmax(x, a), b); } static inline float3 clamp(float3 x, float a, float b) { return hmin(hmax(x, a), b); }
static inline float smoothstep(float a, float b, float x) { x = saturate((x - a) / (b - a)); return x * x * (3.f - 2.f * x); } static inline float3 smoothstep(float a, float b, float3 x) { return mk3(smoothstep(a, b, x.x), smoothstep(a, b, x.y), smoothstep(a, b, x.z)); }
template <class T> static inline T lerp(T a, T b, float t) { return a + (b - a) * t; }
static inline float dot(float3 a, float3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; } static inline float3 normalize(float3 a) { return a / std::sqrt(dot(a, a)); }
struct SamplerState {};
// Atlas próbny z filtrowaniem dwuliniowym i zawijaniem, jak sprzętowe
struct Texture2D
{
	int w = 1, h = 1; std::vector<float> d = std::vector<float>(4, 0.f);
	float4 px(int x, int y) const { x = ((x % w) + w) % w; y = ((y % h) + h) % h; const float* q = &d[size_t(y * w + x) * 4]; return mk4(q[0], q[1], q[2], q[3]); }
	float4 SampleLevel(SamplerState, float2 uv, float) const { float x = uv.x * w - .5f, y = uv.y * h - .5f; int i = int(std::floor(x)), j = int(std::floor(y)); return lerp(lerp(px(i, j), px(i + 1, j), x - i), lerp(px(i, j + 1), px(i + 1, j + 1), x - i), y - j); }
};
#define float2(...) mk2(__VA_ARGS__)
#define float3(...) mk3(__VA_ARGS__)
#define float4(...) mk4(__VA_ARGS__)
#define int3(...) mki(__VA_ARGS__)
#define floor hfloor
#define ceil hceil
#define abs habs
#define sqrt hsqrt
#define min hmin
#define max hmax
'''

HLSL_KONIEC = ''.join(f'#undef {n}\n' for n in 'float2 float3 float4 int3 floor ceil abs sqrt min max'.split())


def hlsl_na_cpp(nazwa, kod, wejscia, ile):
    """wejscia: {nazwa: typ}. Liczby dostają przyrostek f, reszta bez zmian"""
    kod = re.sub(r'(?<![\w.])(\d+\.\d*)(?![\df])', r'\1f', kod); a = []
    for n, t in wejscia.items(): a.append(f'{t} {n}'); a += [f'SamplerState {n}Sampler'] if t == 'const Texture2D&' else []
    kod = kod.replace('Texture2D T,', 'const Texture2D& T,')
    return f'static {"float" if ile == 1 else f"float{ile}"} {nazwa}({", ".join(a)})\n{{\n{kod}\n}}\n'


# ---------- atrapa modułu unreal ----------
# Które nazwy istnieją w której wersji silnika (5.4, 5.5, 5.6), wypisane ze stubów Pythona Unreala: {klasa: {wersje: nazwy}}
API = json.loads(r"""{"AssetImportTask":{"":"456","456":"async_ automated destination_path factory filename imported_object_paths options replace_existing replace_existing_settings save"},"AssetRegistryHelpers":{"":"456","456":"get_asset_registry"},
"AssetToolsHelpers":{"":"456","456":"get_asset_tools"},"AutoExposureMethod":{"":"456","456":"AEM_MANUAL"},"BlendMode":{"":"456","456":"BLEND_MASKED BLEND_OPAQUE BLEND_TRANSLUCENT"},
"BodySetup":{"":"456","456":"collision_trace_flag"},"CollisionTraceFlag":{"":"456","456":"CTF_USE_COMPLEX_AS_SIMPLE"},"ComponentMobility":{"":"456","456":"MOVABLE"},"CustomInput":{"":"456","456":"input_name"},
"CustomMaterialOutputType":{"":"456","456":"CMOT_FLOAT1 CMOT_FLOAT3 CMOT_FLOAT4"},"DynamicGlobalIlluminationMethod":{"":"456","456":"NONE"},"EditorActorSubsystem":{"":"456"},
"EditorAssetLibrary":{"":"456","456":"delete_asset delete_directory does_asset_exist does_directory_exist get_metadata_tag load_asset rename_asset save_loaded_asset set_metadata_tag"},
"EditorLevelLibrary":{"":"456","456":"new_level"},"EditorLoadingAndSavingUtils":{"":"456","456":"new_blank_map save_map"},"FBXImportType":{"":"456","456":"FBXIT_STATIC_MESH"},
"FBXNormalImportMethod":{"":"456","456":"FBXNIM_IMPORT_NORMALS"},"FbxFactory":{"":"456"},
"FbxImportUI":{"":"456","456":"automated_import_should_detect_type create_physics_asset import_animations import_as_skeletal import_materials import_mesh import_textures mesh_type_to_import static_mesh_import_data"},
"FbxStaticMeshImportData":{"":"456","456":"auto_generate_collision build_nanite combine_meshes generate_lightmap_u_vs normal_import_method remove_degenerates"},"InterchangeForceMeshType":{"":"456","456":"IFMT_STATIC_MESH"},
"InterchangeGenericAnimationPipeline":{"":"456","456":"import_animations"},
"InterchangeGenericAssetsPipeline":{"":"456","456":"animation_pipeline common_meshes_properties material_pipeline mesh_pipeline use_source_name_for_asset","6":"asset_type_sub_folders scene_name_sub_folder"},
"InterchangeGenericCommonMeshesProperties":{"":"456","456":"bake_meshes force_all_mesh_as_type import_lods recompute_normals recompute_tangents remove_degenerates use_mikk_t_space vertex_color_import_option"},
"InterchangeGenericMaterialPipeline":{"":"456","456":"import_materials texture_pipeline"},
"InterchangeGenericMeshPipeline":{"":"456","456":"build_nanite combine_static_meshes generate_lightmap_u_vs import_collision import_collision_according_to_mesh_name import_skeletal_meshes import_static_meshes","56":"collision"},
"InterchangeGenericTexturePipeline":{"":"456","456":"import_textures"},"InterchangePipelineStackOverride":{"":"456","456":"add_pipeline"},"InterchangeVertexColorImportOption":{"":"456","456":"IVCIO_IGNORE"},
"LevelEditorSubsystem":{"":"456"},"LinearColor":{"":"456"},"Material":{"":"456","456":"blend_mode dither_opacity_mask opacity_mask_clip_value refraction_method translucency_lighting_mode two_sided"},
"MaterialEditingLibrary":{"":"456","456":"clear_all_material_instance_parameters connect_material_expressions connect_material_property create_material_expression get_statistics recompile_material set_material_instance_parent set_material_instance_scalar_parameter_value set_material_instance_texture_parameter_value set_material_instance_vector_parameter_value set_material_usage update_material_instance"},
"MaterialExpressionCameraVectorWS":{"":"456"},"MaterialExpressionComponentMask":{"":"456","456":"a b g r"},"MaterialExpressionCustom":{"":"456","456":"code description inputs output_type show_code"},
"MaterialExpressionMultiply":{"":"456"},"MaterialExpressionScalarParameter":{"":"456","456":"default_value group parameter_name"},"MaterialExpressionTextureCoordinate":{"":"456"},
"MaterialExpressionTextureObjectParameter":{"":"456","456":"parameter_name sampler_type texture"},"MaterialExpressionTextureSampleParameter2D":{"":"456","456":"parameter_name sampler_type texture"},
"MaterialExpressionTransform":{"":"456","456":"transform_source_type transform_type"},"MaterialExpressionTransformPosition":{"":"456","456":"transform_source_type transform_type"},
"MaterialExpressionVectorParameter":{"":"456","456":"default_value group parameter_name"},"MaterialExpressionVertexNormalWS":{"":"456"},"MaterialExpressionWorldPosition":{"":"456"},"MaterialFactoryNew":{"":"456"},
"MaterialInstanceConstant":{"":"456"},"MaterialInstanceConstantFactoryNew":{"":"456"},"MaterialPositionTransformSource":{"":"456","456":"TRANSFORMPOSSOURCE_LOCAL TRANSFORMPOSSOURCE_WORLD"},
"MaterialProperty":{"":"456","456":"MP_AMBIENT_OCCLUSION MP_BASE_COLOR MP_EMISSIVE_COLOR MP_METALLIC MP_NORMAL MP_OPACITY MP_OPACITY_MASK MP_ROUGHNESS"},
"MaterialSamplerType":{"":"456","456":"SAMPLERTYPE_COLOR SAMPLERTYPE_LINEAR_COLOR SAMPLERTYPE_MASKS SAMPLERTYPE_NORMAL"},"MaterialUsage":{"":"456","456":"MATUSAGE_INSTANCED_STATIC_MESHES","6":"MATUSAGE_STATIC_MESH"},
"MaterialVectorCoordTransform":{"":"456","456":"TRANSFORM_TANGENT"},"MaterialVectorCoordTransformSource":{"":"456","456":"TRANSFORMSOURCE_LOCAL"},"MeshNaniteSettings":{"":"456","456":"enabled"},"PlayerStart":{"":"456","456":"tags"},
"PostProcessSettings":{"":"456","456":"auto_exposure_apply_physical_camera_exposure auto_exposure_bias auto_exposure_method bloom_intensity dynamic_global_illumination_method film_grain_intensity lens_flare_intensity motion_blur_amount override_auto_exposure_apply_physical_camera_exposure override_auto_exposure_bias override_auto_exposure_method override_bloom_intensity override_dynamic_global_illumination_method override_film_grain_intensity override_lens_flare_intensity override_motion_blur_amount override_scene_fringe_intensity override_vignette_intensity scene_fringe_intensity vignette_intensity"},
"PostProcessVolume":{"":"456","456":"blend_weight priority settings tags unbound"},"RefractionMode":{"":"456","456":"RM_NONE"},"Rotator":{"":"456"},"SkyLight":{"":"456","456":"light_component tags"},
"SkyLightComponent":{"":"456","456":"cast_shadows cubemap_resolution intensity lower_hemisphere_is_black real_time_capture sky_distance_threshold source_type"},"SkyLightSourceType":{"":"456","456":"SLS_CAPTURED_SCENE"},
"SoundWave":{"":"456","456":"looping"},"StaticMaterial":{"":"456","456":"imported_material_slot_name material_slot_name"},
"StaticMesh":{"":"456","456":"body_setup get_bounding_box light_map_resolution nanite_settings set_material static_materials"},"StaticMeshEditorSubsystem":{"":"456"},
"StaticMeshReductionOptions":{"":"456","456":"auto_compute_lod_screen_size reduction_settings"},"StaticMeshReductionSettings":{"":"456","456":"percent_triangles screen_size"},
"SystemLibrary":{"":"456","456":"collect_garbage get_engine_version"},
"Texture2D":{"":"456","456":"address_x address_y compression_settings flip_green_channel lod_group max_texture_size mip_gen_settings power_of_two_mode srgb virtual_texture_streaming"},"TextureAddress":{"":"456","456":"TA_CLAMP"},
"TextureCompressionSettings":{"":"456","456":"TC_DEFAULT TC_MASKS TC_NORMALMAP TC_VECTOR_DISPLACEMENTMAP"},"TextureFactory":{"":"456"},
"TextureGroup":{"":"456","456":"TEXTUREGROUP_WORLD TEXTUREGROUP_WORLD_NORMAL_MAP TEXTUREGROUP_WORLD_SPECULAR"},"TextureMipGenSettings":{"":"456","456":"TMGS_FROM_TEXTURE_GROUP"},
"TexturePowerOfTwoSetting":{"":"456","456":"STRETCH_TO_POWER_OF_TWO"},"TranslucencyLightingMode":{"":"456","456":"TLM_SURFACE_PER_PIXEL_LIGHTING TLM_VOLUMETRIC_NON_DIRECTIONAL"},"Vector":{"":"456"}}""")


class Atrapa(types.ModuleType):
    """Zna tylko klasy i pola, które naprawdę są w danej wersji. cfg: jak zachowuje się import"""
    def __init__(s, kat, wersja='4', sprawdz=None, **cfg):
        super().__init__('unreal'); s.wersja, s.kat, s.zasoby, s.dysk, s.dziennik, s.uklad, s.klasy = wersja, kat, {}, set(), [], {}, {}
        s.cfg = dict(R=((1, 0, 0), (0, 1, 0), (0, 0, 1)), nazwy='', sloty='dobre', drogi=('glb', 'glb2', 'obj'), mapa=('LevelEditorSubsystem',)); s.cfg.update(cfg); s.zna = sprawdz or s._zna; s.importy = 0; _buduj(s)
    def _zna(s, k, n=None):
        q = API.get(k)
        if q is None: raise AssertionError(f'klasa {k} spoza tabeli API, dopisz ją')
        if n is None: return s.wersja in q['']
        for w, L in q.items():
            if w and n in L.split(): return s.wersja in w
        raise AssertionError(f'{k}.{n} spoza tabeli API, dopisz ją')
    def __getattr__(s, n):
        if n.startswith('__'): raise AttributeError(n)
        if n not in s.klasy or not s.zna(n): raise AttributeError(f"module 'unreal' has no attribute '{n}'")
        return s.klasy[n]


# Co ma być wyliczeniem, a co zwykłym pojemnikiem na ustawienia
WYL = 'BlendMode MaterialProperty MaterialUsage MaterialSamplerType CustomMaterialOutputType MaterialPositionTransformSource MaterialVectorCoordTransformSource MaterialVectorCoordTransform TranslucencyLightingMode RefractionMode TextureGroup TextureCompressionSettings TextureMipGenSettings TexturePowerOfTwoSetting TextureAddress CollisionTraceFlag InterchangeForceMeshType InterchangeVertexColorImportOption FBXImportType FBXNormalImportMethod ComponentMobility SkyLightSourceType AutoExposureMethod DynamicGlobalIlluminationMethod'.split()
POLA = 'InterchangeGenericMeshPipeline InterchangeGenericCommonMeshesProperties InterchangeGenericMaterialPipeline InterchangeGenericTexturePipeline InterchangeGenericAnimationPipeline FbxStaticMeshImportData StaticMeshReductionOptions StaticMeshReductionSettings StaticMaterial MeshNaniteSettings BodySetup FbxFactory TextureFactory SoundFactory MaterialFactoryNew MaterialInstanceConstantFactoryNew CustomInput PostProcessSettings SkyLightComponent AssetImportTask Material MaterialInstanceConstant SoundWave Texture2D'.split()
WEZLY = 'VertexNormalWS CameraVectorWS TextureCoordinate Multiply ScalarParameter VectorParameter TextureObjectParameter TextureSampleParameter2D Custom ComponentMask WorldPosition TransformPosition Transform'.split()


def _buduj(u):
    import przygotuj as P
    class Ob:
        def __init__(s, **w): object.__setattr__(s, 'p', {}); [s.set_editor_property(k, v) for k, v in w.items()]
        def set_editor_property(s, k, v):
            if not u.zna(type(s).__name__, k): raise Exception(f'{type(s).__name__}: Failed to find property {k}')
            if v is None: raise TypeError(f'{type(s).__name__}.{k}: None')
            if isinstance(v, str) and '�' in v: raise TypeError('zły tekst')
            s.p[k] = v
        def get_editor_property(s, k):
            if not u.zna(type(s).__name__, k): raise Exception(f'{type(s).__name__}: Failed to find property {k}')
            return s.p.get(k)
        def __getattr__(s, k):
            if k.startswith('__') or k in ('p', 'sciezka'): raise AttributeError(k)
            if not u.zna(type(s).__name__, k): raise AttributeError(k)
            return s.p.get(k)
        def nowy(s): return type(s)()
    def klasa(f): u.klasy[f.__name__] = f; return f
    def met(nazwa_klasy, **M):
        """Klasa z metodami statycznymi; każda sprawdzana w tabeli przy dostępie"""
        class Mt(type):
            def __getattribute__(c, n):
                if n in M:
                    if not u.zna(nazwa_klasy, n): raise AttributeError(n)
                    return M[n]
                if n.startswith('__'): return type.__getattribute__(c, n)
                if u.zna(nazwa_klasy, n): raise AssertionError(f'{nazwa_klasy}.{n}: atrapa tego nie ma')
                raise AttributeError(n)
        u.klasy[nazwa_klasy] = Mt(nazwa_klasy, (), {'__slots__': ()})
    for n in WYL:
        class We(type):
            def __getattribute__(c, k):
                if k.startswith('__'): return type.__getattribute__(c, k)
                if not u.zna(type.__getattribute__(c, '__name__'), k): raise AttributeError(k)
                return (type.__getattribute__(c, '__name__'), k)
        u.klasy[n] = We(n, (), {})
    for n in POLA + ['MaterialExpression' + w for w in WEZLY]: u.klasy[n] = type(n, (Ob,), {})
    K = u.klasy
    u.log = lambda t: u.dziennik.append((0, t)); u.log_warning = lambda t: u.dziennik.append((1, t)); Z = u.zasoby
    @klasa
    class LinearColor:
        def __init__(s, *a): s.v = tuple(map(float, a)); assert len(a) == 4
    @klasa
    class Vector:
        def __init__(s, x=0., y=0., z=0.): s.x, s.y, s.z = x, y, z
        def get_editor_property(s, k): return getattr(s, k)
    @klasa
    class Rotator:
        def __init__(s, roll=0., pitch=0., yaw=0.): s.v = (roll, pitch, yaw)
    class Pudlo:
        def __init__(s, a, b): s.a = {'min': Vector(*a), 'max': Vector(*b)}
        def get_editor_property(s, k): return s.a[k]
    @klasa
    class StaticMesh(Ob):
        def __init__(s): super().__init__(); s.p.update(nanite_settings=K['MeshNaniteSettings'](enabled=False), body_setup=K['BodySetup'](), static_materials=[]); s.lod = 1; s.mat = {}
        def get_bounding_box(s): assert u.zna('StaticMesh', 'get_bounding_box'); return Pudlo(*s.pud)
        def set_material(s, i, m): assert u.zna('StaticMesh', 'set_material') and i < len(s.p['static_materials']); s.mat[i] = m
    def zapisz_zasob(s, a): Z[s] = a; a.sciezka = s; return a
    # Import: czyta prawdziwe pliki
    def pudlo_siatki(j, bn, m, skala):
        X = [P.Dane(j, bn, pr['attributes']['POSITION']).wez() for pr in m['primitives']]; lo = [min(min(x[i::3]) for x in X) for i in range(3)]; hi = [max(max(x[i::3]) for x in X) for i in range(3)]; return obrot(lo, hi)
    def obrot(lo, hi):
        a, b = [lo[0] * 100, lo[2] * 100, lo[1] * 100], [hi[0] * 100, hi[2] * 100, hi[1] * 100]; R = u.cfg['R']; q = [[sum(R[i][k] * v[k] for k in range(3)) for i in range(3)] for v in (a, b)]; return [min(x) for x in zip(*q)], [max(x) for x in zip(*q)]
    def siatka(sc, sloty, pud):
        m = StaticMesh(); m.pud = pud; q = {'dobre': lambda i, n: n, 'puste': lambda i, n: f'Slot{i}', 'dopisek': lambda i, n: n + '.001'}[u.cfg['sloty']]
        m.p['static_materials'] = [K['StaticMaterial'](material_slot_name=q(i, n), imported_material_slot_name=q(i, n)) for i, n in enumerate(sloty)]; return zapisz_zasob(sc, m)
    def jedno(t):
        f, kat, o = t.p['filename'], t.p['destination_path'], t.p.get('options'); u.importy += 1; n = os.path.basename(f).rsplit('.', 1)[0]; r = []
        assert t.p.get('async_') is False and t.p['automated'] and os.path.exists(f)
        if f.endswith('.glb'):
            if ('glb' if o else 'glb2') not in u.cfg['drogi']: return []
            j, bn = P.czytaj_glb(f); pre = '' if o else n + '_'
            if u.cfg['nazwy']: pre = u.cfg['nazwy']
            for m in j['meshes']: r.append(siatka(f'{kat}/{pre}{m["name"]}', list(dict.fromkeys(j['materials'][q['material']]['name'] for q in m['primitives'] if 'material' in q)) or ['brak'], pudlo_siatki(j, bn, m, 100)))
            if not o: r += [zapisz_zasob(f'{kat}/{q["name"]}', K['Material']()) for q in j['materials']]
        elif f.endswith('.obj'):
            if 'obj' not in u.cfg['drogi'] or type(t.p.get('factory')).__name__ != 'FbxFactory': return []
            v, mt = [], []
            for w in open(f):
                if w.startswith('v '): v.append([float(x) for x in w.split()[1:]])
                elif w.startswith('usemtl '): mt.append(w.split()[1])
            r.append(siatka(f'{kat}/{n}', list(dict.fromkeys(mt)), obrot([min(q) for q in zip(*v)], [max(q) for q in zip(*v)])))
        elif f.endswith('.png'):
            assert P.czytaj(f)[25] != 3, 'paleta trafiła do importu'
            if not u.cfg.get('tekstury', 1) and not t.p.get('factory'): return []
            r.append(zapisz_zasob(f'{kat}/{n}', K['Texture2D']()))
        elif f.endswith('.wav'): r.append(zapisz_zasob(f'{kat}/{n}', K['SoundWave']()))
        return [x.sciezka for x in r]
    class Narzedzia:
        def import_asset_tasks(s, L):
            for t in L: t.p['imported_object_paths'] = [x + '.' + x.rsplit('/', 1)[1] for x in jedno(t)]
        def create_asset(s, n, kat, kl, fab): return zapisz_zasob(f'{kat}/{n}', kl())
    met('AssetToolsHelpers', get_asset_tools=lambda: Narzedzia())
    def zapis(a, *_): u.dysk.add(a.sciezka); return True
    def zmien(a, b):
        if a not in Z or b in Z: return False
        zapisz_zasob(b, Z.pop(a)); u.dysk.discard(a); u.dysk.add(b); return True
    def usun(a): u.dysk.discard(a); return Z.pop(a, None) is not None
    znaki = {}
    met('EditorAssetLibrary', does_asset_exist=lambda s: s in Z, load_asset=lambda s: Z.get(s), save_loaded_asset=zapis, save_asset=lambda s, *_: s in Z, rename_asset=zmien, duplicate_asset=lambda a, b: None, delete_asset=usun,
        does_directory_exist=lambda k: any(s.startswith(k + '/') for s in Z), delete_directory=lambda k: [usun(s) for s in list(Z) if s.startswith(k + '/')] and True, set_metadata_tag=lambda o, k, v: znaki.__setitem__((o.sciezka, k), v), get_metadata_tag=lambda o, k: znaki.get((o.sciezka, k), ''))
    met('SystemLibrary', collect_garbage=lambda: None, get_engine_version=lambda: f'5.{u.wersja}.1-123+++UE5'); met('Paths', project_dir=lambda: u.kat, convert_relative_path_to_full=lambda p: p)
    class Rejestr: scan_paths_synchronous = staticmethod(lambda p, f: None)
    met('AssetRegistryHelpers', get_asset_registry=lambda: Rejestr)
    class Redukcja:
        def set_lods(s, m, o): L = o.p['reduction_settings']; assert L[0].p['percent_triangles'] == 1 and len(L) == 2; m.lod = len(L); m.red = L; return len(L)
    K['StaticMeshEditorSubsystem'] = Redukcja
    # Interchange
    @klasa
    class InterchangeGenericAssetsPipeline(Ob):
        def __init__(s):
            super().__init__(); mt = K['InterchangeGenericMaterialPipeline'](); mt.p['texture_pipeline'] = K['InterchangeGenericTexturePipeline']()
            s.p.update(mesh_pipeline=K['InterchangeGenericMeshPipeline'](), common_meshes_properties=K['InterchangeGenericCommonMeshesProperties'](), material_pipeline=mt, animation_pipeline=K['InterchangeGenericAnimationPipeline']())
    @klasa
    class InterchangePipelineStackOverride:
        def add_pipeline(s, p): assert u.zna('InterchangePipelineStackOverride', 'add_pipeline')
    @klasa
    class FbxImportUI(Ob):
        def __init__(s): super().__init__(); s.p['static_mesh_import_data'] = K['FbxStaticMeshImportData']()
    # Materiały: węzły i łączenia ze sprawdzaniem nazw wejść
    WY = {'TextureSampleParameter2D': ['RGB', 'R', 'G', 'B', 'A'], 'VectorParameter': ['', 'R', 'G', 'B', 'A']}
    def wejscia(e):
        n = type(e).__name__[18:]
        return {'Custom': [c.p['input_name'] for c in e.p.get('inputs', [])], 'Multiply': ['A', 'B'], 'TextureSampleParameter2D': ['UVs', 'Coordinates', '']}.get(n, ['', 'Input'] if n in ('ComponentMask', 'Transform', 'TransformPosition') else [])
    def polacz(z, wy, do, we):
        n = type(z).__name__[18:]
        if (wy and wy not in WY.get(n, [])) or we not in wejscia(do): return False
        do.we[we] = (z, wy); return True
    def wezel(m, k, x, y): e = k(); e.we = {}; m.wezly.append(e); return e
    K['Material'].wezly = property(lambda s: s.__dict__.setdefault('_w', [])); K['Material'].wyj = property(lambda s: s.__dict__.setdefault('_wy', {}))
    def par(rodz):
        def f(i, n, v):
            m = i.rodzic; ma = {e.p['parameter_name']: e for e in m.wezly if 'parameter_name' in e.p and rodz in type(e).__name__}
            if n not in ma: return False
            i.par[n] = v; return True
        return f
    def rodzic(i, m): i.rodzic = m; i.par = {}
    met('MaterialEditingLibrary', delete_all_material_expressions=lambda m: m.wezly.clear(), create_material_expression=wezel, connect_material_expressions=polacz, connect_material_property=lambda z, wy, p: u_material(z, wy, p), set_material_usage=lambda m, q: m.__dict__.setdefault('uz', []).append(q[1]), recompile_material=lambda m: None,
        get_statistics=lambda m: None, set_material_instance_parent=rodzic, clear_all_material_instance_parameters=lambda i: None, set_material_instance_texture_parameter_value=par('Texture'), set_material_instance_scalar_parameter_value=par('Scalar'), set_material_instance_vector_parameter_value=par('Vector'), update_material_instance=lambda i: None)
    def u_material(z, wy, p):
        m = next(m for m in Z.values() if type(m).__name__ == 'Material' and z in m.wezly); n = type(z).__name__[18:]
        if wy and wy not in WY.get(n, []): return False
        m.wyj[p[1]] = z; return True
    # Poziom
    aktorzy = u.aktorzy = []
    class Aktor(Ob):
        def set_actor_label(s, n): s.p['etykieta'] = n
    for n in ('PlayerStart', 'SkyLight', 'PostProcessVolume'): K[n] = type(n, (Aktor,), {})
    K['SkyLightComponent'].set_mobility = lambda s, v: s.p.__setitem__('mobility', v)
    def aktor(k, v, r):
        a = k(); a.miejsce = v; n = type(a).__name__; aktorzy.append(a)
        if n == 'SkyLight': a.p['light_component'] = K['SkyLightComponent']()
        if n == 'PostProcessVolume': a.p['settings'] = K['PostProcessSettings']()
        return a
    def plik(): os.makedirs(os.path.join(P.TRESC, 'Mapy'), exist_ok=True); open(os.path.join(P.TRESC, 'Mapy', 'Lombard.umap'), 'w').close(); return True
    def nowy(sc):
        aktorzy.clear()
        if u.cfg['mapa'][0] != 'LevelEditorSubsystem': raise Exception('nie działa bez okna')
        zapisz_zasob(sc, Ob()); return True
    class LES: new_level = staticmethod(nowy); save_current_level = staticmethod(lambda: plik())
    class EAS: spawn_actor_from_class = staticmethod(lambda k, v, r: aktor(k, v, r))
    K['LevelEditorSubsystem'], K['EditorActorSubsystem'] = LES, EAS
    met('EditorLevelLibrary', new_level=nowy, save_current_level=plik, spawn_actor_from_class=aktor); met('EditorLoadingAndSavingUtils', new_blank_map=lambda q: aktorzy.clear() or 1, save_map=lambda w, sc: bool(zapisz_zasob(sc, Ob())) and plik())
    u.get_editor_subsystem = lambda k: k()



# ---------- przebiegi ----------
TU = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(TU); ile_ok = 0
def sprawdz(w, opis):
    global ile_ok
    if not w: raise AssertionError(opis)
    ile_ok += 1


def scena(kat, przedmioty=('mlynek',), narzedzia=('SM_narzedzie_hammer', 'SM_narzedzie_pliers')):
    """Mały projekt próbny: skrypty i pliki wejściowe jako dowiązania"""
    U = os.path.join(kat, 'komputer', 'Unreal'); we = os.path.join(U, 'Import'); shutil.rmtree(kat, ignore_errors=True)
    for d in ('Przedmioty', 'Swiat', 'Tekstury', 'Dzwieki'): os.makedirs(os.path.join(we, d))
    os.symlink(os.path.join(K, 'Unreal', 'Skrypty'), os.path.join(U, 'Skrypty')); os.makedirs(os.path.join(U, 'Config')); open(os.path.join(U, 'Config', 'DefaultEngine.ini'), 'w').write('[/Script/Engine.Engine]\nbX=1\n')
    dane = os.path.join(kat, 'komputer', 'dane'); shutil.copytree(os.path.join(K, 'dane'), dane, ignore=shutil.ignore_patterns('napisy')); os.makedirs(os.path.join(dane, 'napisy')); I = os.path.join(K, 'Unreal', 'Import')
    for f in sorted(os.listdir(os.path.join(K, 'dane', 'napisy')))[:3]: os.symlink(os.path.join(K, 'dane', 'napisy', f), os.path.join(dane, 'napisy', f))
    for n in przedmioty: shutil.copy(os.path.join(I, 'Przedmioty', n + '.glb'), os.path.join(we, 'Przedmioty'))
    for n in narzedzia: shutil.copy(os.path.join(I, 'Swiat', n + '.glb'), os.path.join(we, 'Swiat'))
    for n in ('steel', 'wood', 'glass', 'glow', 's_metal', 'czern'):
        for r in ('BC', 'N', 'ORM'): f = os.path.join(I, 'Tekstury', f'T_{n}_{r}.png'); os.path.exists(f) and os.symlink(f, os.path.join(we, 'Tekstury', f'T_{n}_{r}.png'))
    for f in ('Tekstury/materialy.json', 'Swiat/materialy_swiata.json'): os.path.exists(os.path.join(I, f)) and os.symlink(os.path.join(I, f), os.path.join(we, f))
    import wave
    for n in ('dzwonek', 'deszcz'):
        with wave.open(os.path.join(we, 'Dzwieki', f'S_{n}.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(b'\0\0' * 80)
    json.dump({'deszcz': {'petla': True}}, open(os.path.join(we, 'Dzwieki', 'spis.json'), 'w')); return U


def uruchom(U, u, etapy=None, sr=None):
    """Świeże moduły jak w nowym procesie edytora; zwraca moduł importuj albo wyjątek"""
    for n in ('przygotuj', 'materialy_ue', 'importuj', 'poziom'): sys.modules.pop(n, None)
    sys.path[:] = [p for p in sys.path if not p.endswith('Skrypty')]; sys.path.insert(0, os.path.join(U, 'Skrypty')); sys.modules['unreal'] = u; stare = dict(os.environ); os.environ.update(sr or {})
    try: import importuj; importuj.main(etapy); return importuj
    except Exception as e: return e
    finally: os.environ.clear(); os.environ.update(stare)


def atrapa(U, wersja='4', **cfg):
    for n in ('przygotuj',): sys.modules.pop(n, None)
    sys.path[:] = [p for p in sys.path if not p.endswith('Skrypty')]; sys.path.insert(0, os.path.join(U, 'Skrypty')); return Atrapa(U, wersja, SPRAWDZ and SPRAWDZ(wersja), **cfg)
SPRAWDZ = None


def wynik_txt(U): return open(os.path.join(U, 'Saved', 'DzImport', 'wynik.txt'), encoding='utf8').read().split('\n')
def sprawdz_siatki(I, u):
    P = sys.modules['przygotuj']; k, _ = P.kontrola(); mi = set()
    for f, q in k.items():
        rodz, n0 = f.split('/', 1)
        for n, o in q['siatki'].items():
            m = u.zasoby.get(f'{P.katalog_siatki(n, rodz, n0[:-4])}/{n}'); sprawdz(m is not None, 'nie ma ' + n); sprawdz(m.sciezka in u.dysk, 'niezapisane ' + n); sprawdz(I.zgodne(m.pud, o), f'{n}: wymiary {m.pud}, miało być {o}')
            sprawdz(not m.p['nanite_settings'].p['enabled'] and m.lod == (2 if o['trojkaty'] >= I.MIN_LOD else 1), n + ': poziomy szczegółów'); S = m.p['static_materials']; chce = list(dict.fromkeys(o['materialy'])); sprawdz([s.p['material_slot_name'] for s in S] == chce, f'{n}: sloty {[s.p["material_slot_name"] for s in S]}')
            for i, s in enumerate(chce): a = m.mat[i].sciezka.rsplit('/', 1)[1]; mi.add(a); sprawdz(a == ('MI_paint_wood' if s == 'paint' and n.startswith('SM_mlynek') else P.nazwa_instancji(s, n0[:-4])) or (s == 'fix' and a == 'MI_steel'), f'{n}: {s} ma {a}')
            if rodz == 'Przedmioty': sprawdz(m.p['body_setup'].p['collision_trace_flag'][1] == 'CTF_USE_COMPLEX_AS_SIMPLE', n + ': kolizja')
    smiec = [s for s in u.zasoby if s.startswith(('/Game/DzProba', '/Game/Przedmioty', '/Game/Swiat')) and type(u.zasoby[s]).__name__ != 'StaticMesh']; sprawdz(not smiec, f'zostały śmieci {smiec}'); return mi


def test_import(rob):
    U = scena(os.path.join(rob, 'p'))
    for w in '456':   # pełny przebieg w każdej wersji
        shutil.rmtree(os.path.join(U, 'Saved'), ignore_errors=True); shutil.rmtree(os.path.join(U, 'Content'), ignore_errors=True); u = atrapa(U, w); I = uruchom(U, u); sprawdz(not isinstance(I, Exception), f'5.{w}: {I!r}\n' + '\n'.join(t for z, t in u.dziennik if z)[:3000]); sprawdz(wynik_txt(U)[0] == 'OK', 'wynik'); mi = sprawdz_siatki(I, u); sprawdz('MI_paint_wood' in mi, 'drewno pod farbą')
        zle = [t for z, t in u.dziennik if z and 'brak źródła' not in t and 'nie ma MI_fix' not in t and 'materiałów' not in t]; sprawdz(not zle, f'5.{w}: ostrzeżenia {zle[:6]}'); T = u.zasoby
        sprawdz(T['/Game/Tekstury/T_steel_N'].p['flip_green_channel'] is True and T['/Game/Tekstury/T_steel_N'].p['srgb'] is False and T['/Game/Tekstury/T_steel_BC'].p['srgb'] is True, 'ustawienia tekstur'); sprawdz(T['/Game/Tekstury/T_steel_ORM'].p['compression_settings'][1] == 'TC_MASKS' and T['/Game/Tekstury/T_szum'].p['compression_settings'][1] == 'TC_VECTOR_DISPLACEMENTMAP', 'kompresja')
        sprawdz(all(t.p['max_texture_size'] <= 2048 for s, t in T.items() if s.startswith('/Game/Tekstury/') and 'max_texture_size' in t.p), 'rozmiar'); sprawdz(T['/Game/Dzwiek/S_deszcz'].p['looping'] is True and T['/Game/Dzwiek/S_dzwonek'].p['looping'] is False, 'pętle')
        for n in ('M_Przedmiot', 'M_Szklo', 'M_Swiecacy', 'M_Napis', 'M_Swiat', 'M_Czastka'): sprawdz('MATUSAGE_INSTANCED_STATIC_MESHES' in T['/Game/Materialy/' + n].uz and 'MATUSAGE_NANITE' not in T['/Game/Materialy/' + n].uz, n)
        sprawdz(T['/Game/Materialy/MI_deszcz'].rodzic is T['/Game/Materialy/M_Czastka'], 'deszcz'); A = {type(a).__name__: a for a in u.aktorzy}; sprawdz(set(A) == {'PlayerStart', 'SkyLight', 'PostProcessVolume'} and A['PostProcessVolume'].p['unbound'] and A['SkyLight'].p['light_component'].p['sky_distance_threshold'] < 100, 'poziom')
        ini = open(os.path.join(U, 'Config', 'DefaultEngine.ini')).read(); sprawdz(ini.count('GameDefaultMap=/Game/Mapy/Lombard') == 1 and '[/Script/Engine.Engine]\nbX=1' in ini, ini)
        ile = u.importy; I = uruchom(U, u); sprawdz(not isinstance(I, Exception) and u.importy == ile, 'drugi przebieg nic nie importuje')
    graf = u
    # zmieniony i usunięty plik źródłowy
    f = os.path.join(U, 'Import', 'Swiat', 'SM_narzedzie_pliers.glb'); g = os.path.join(U, 'Import', 'Przedmioty', 'mlynek.glb'); j, bn = I.P.czytaj_glb(g); j['asset']['generator'] = 'zmiana'; I.P.zapisz_glb(g, j, bn); os.remove(f); ile = u.importy
    I = uruchom(U, u); sprawdz(not isinstance(I, Exception) and u.importy == ile + 1 and '/Game/Swiat/SM_narzedzie_pliers' not in u.zasoby, f'zmiany źródeł: {I!r}, {u.importy - ile}')
    # inne zachowania importera
    U = scena(os.path.join(rob, 'q')); lustro = ((0, -1, 0), (1, 0, 0), (0, 0, 1))
    for opis, cfg in {'obrót': dict(R=lustro), 'skala i odbicie': dict(R=((.01, 0, 0), (0, -.01, 0), (0, 0, .01))), 'y w górę': dict(R=((1, 0, 0), (0, 0, 1), (0, 1, 0))), 'obj': dict(drogi=('obj',), R=((1, 0, 0), (0, 0, -1), (0, 1, 0))), 'bez potoku': dict(drogi=('glb2',)), 'puste sloty': dict(sloty='puste'), 'dopiski': dict(sloty='dopisek', nazwy='glTF_'), 'tekstury starą drogą': dict(tekstury=0), 'poziom inaczej': dict(mapa=('czysta',))}.items():
        shutil.rmtree(os.path.join(U, 'Saved'), ignore_errors=True); shutil.rmtree(os.path.join(U, 'Content'), ignore_errors=True); u = atrapa(U, '5', **cfg)
        if opis == 'poziom inaczej': I = uruchom(U, u, ('poziom',)); sprawdz('/Game/Mapy/Lombard' in u.zasoby and not isinstance(I, Exception), f'{opis}: {I!r}'); continue
        I = uruchom(U, u); sprawdz(not isinstance(I, Exception), f'{opis}: {I!r}\n' + '\n'.join(t for z, t in u.dziennik if z)[:2000]); sprawdz_siatki(I, u)
        if opis != 'puste sloty': sprawdz(json.load(open(os.path.join(U, 'Content', 'Dane', 'kontrola.json')))['zgodne'], opis)
    shutil.rmtree(os.path.join(U, 'Saved')); u = atrapa(U, '4', drogi=()); I = uruchom(U, u, ('siatki',)); sprawdz(isinstance(I, RuntimeError) and wynik_txt(U)[0] == 'BRAKI', 'brak działającej drogi ma dać błąd')
    shutil.rmtree(os.path.join(U, 'Saved')); u = atrapa(U, '6'); raz = 0   # mało pamięci: praca w kawałkach
    while raz < 40:
        raz += 1; I = uruchom(U, u, None, {'DZ_PACZKA': '15'})
        if not isinstance(I, Exception): break
        sprawdz(type(I).__name__ == 'Dalej' and wynik_txt(U)[0] == 'DALEJ', f'{I!r}')
    sprawdz(1 < raz < 10 and wynik_txt(U)[0] == 'OK', f'kawałki: {raz}'); sprawdz_siatki(I, u); return graf


def test_pliki(rob):
    import przygotuj as P
    k, zle = P.kontrola(); sprawdz(not zle, str(zle)); f = os.path.join(rob, 'x.png')
    P.zapisz_png(f, 3, 2, bytes(range(18))); sprawdz(P._png(f)[:3] == (3, 2, 2), 'png'); I = os.path.join(K, 'Unreal', 'Import'); T = os.path.join(I, 'Tekstury'); zla = []
    for q in sorted(os.listdir(T)) if os.path.isdir(T) else ():
        if q.endswith('_N.png') and P.normalna_opengl(os.path.join(T, q)) is False: zla.append(q)
    print('  normalne wyglądające na DirectX:', zla or 'żadna')
    # prawdziwe GLB: nazwy z umowy, każda siatka mieści się w opisie po przepisaniu
    for r in ('Przedmioty', 'Swiat'):
        d = os.path.join(I, r); L = [q for q in sorted(os.listdir(d)) if q.endswith('.glb')] if os.path.isdir(d) else []
        for q in L:
            o = P.opis_glb(os.path.join(d, q)); id = P.ascii_(q[:-4]); zle = [n for n in o['siatki'] if not (n.startswith(('SM_' + id + '_', 'SM_mocowanie_')) if r == 'Przedmioty' else n.startswith('SM_'))]; sprawdz(not zle, f'{q}: nazwy siatek {zle[:4]}'); sprawdz(all(v == v and abs(v) < 1e5 for s in o['siatki'].values() for v in s['min'] + s['max']), q)
        print(f'  {r}: {len(L)} plików GLB')
    d = os.path.join(K, 'dane', 'przepisy'); braki = [q[:-5] for q in sorted(os.listdir(d)) if not os.path.exists(os.path.join(I, 'Przedmioty', q[:-5] + '.glb'))]; print('  przepisy bez GLB:', len(braki), 'z', len(os.listdir(d)))


# ---------- HLSL ----------
def test_hlsl(u, rob):
    """Kompiluje każdy węzeł Custom z typami wejść wziętymi z prawdziwych łączeń grafu, potem liczy próbki"""
    cc = shutil.which('clang++')
    if not cc: print('  bez clang++, pomijam HLSL'); return
    def typ(z, wy):
        n = type(z).__name__[18:]
        if n == 'ScalarParameter' or wy in 'RGBA' and len(wy) == 1: return 'float'
        if n == 'Custom': return {'1': 'float', '2': 'float2', '3': 'float3', '4': 'float4'}[z.p['output_type'][1][-1]]
        if n == 'ComponentMask': k = sum(bool(z.p[c]) for c in 'rgba'); return 'float' if k == 1 else f'float{k}'
        return {'TextureObjectParameter': 'const Texture2D&', 'TextureCoordinate': 'float2'}.get(n, 'float3')
    fn = ''; prob = {}
    for n, m in sorted(u.zasoby.items()):
        if type(m).__name__ != 'Material': continue
        q = n.rsplit('/', 1)[1]; ile = sum(type(e).__name__.endswith('TextureSampleParameter2D') for e in m.wezly); prob[q] = ile + 2 * sum('SampleLevel' in e.p.get('code', '') for e in m.wezly)
        for e in m.wezly:
            if type(e).__name__ != 'MaterialExpressionCustom': continue
            we = {c.p['input_name']: typ(*e.we[c.p['input_name']]) for c in e.p['inputs']}; kod = e.p['code']; sprawdz(all(re.search(rf'\b{w}\b', kod) for w in we), f'{q}: zbędne wejście w {e.p["description"]}: {[w for w in we if not re.search(rf"{chr(92)}b{w}{chr(92)}b", kod)]}')
            sprawdz('ddx' not in kod and 'if (' not in kod, 'drogi HLSL'); fn += hlsl_na_cpp(q + '_' + e.p['description'].replace(' ', '_'), kod, we, int(e.p['output_type'][1][-1]))
    print('  próbek tekstur na piksel:', prob); sprawdz(prob['M_Przedmiot'] <= 7 and prob['M_Swiat'] <= 4, 'za dużo próbek')
    M = sys.modules['materialy_ue']; sam = M.H_WARSTWY[:M.H_WARSTWY.index('float3 v = ')] + 'return m;'; N = {'Szum': 'float3', 'SzumA': 'float', 'Ziarno': 'float3', 'ZiarnoA': 'float'}
    fn += hlsl_na_cpp('SamaMaska', sam, {'Miejsce': 'float3', **N, 'Maska': 'const Texture2D&', 'MaskaWymiar': 'float3', 'MaskaRzad': 'float', 'MaskaLo': 'float3', 'MaskaKomorka': 'float', 'Rdza': 'float', 'Metalowa': 'float', 'Malowana': 'float'}, 4)
    gl = r"""
static float L(float a = 0, float b = 1) { return a + (b - a) * (std::rand() / float(RAND_MAX)); }
static int zle = 0; static void S(bool w, const char* o) { if (!w && ++zle < 12) printf("ZLE %s\n", o); }
static bool wz(float x, float a = 0, float b = 1) { return x >= a - 1e-5f && x <= b + 1e-5f; }
int main()
{
	SamplerState s; const int nx = 10, ny = 7, nz = 9, K = 4; Texture2D t; t.w = K * nx; t.h = ((nz + K - 1) / K) * ny; t.d.assign(size_t(t.w) * t.h * 4, 0.f); Texture2D puste;
	for (int k = 0; k < nz; k++) for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) { float* q = &t.d[size_t(((k / K) * ny + j) * t.w + (k % K) * nx + i) * 4]; q[0] = i / 10.f; q[1] = j / 10.f; q[2] = k / 10.f; q[3] = 1; }
	for (int n = 0; n < 20000; n++)
	{
		float3 p = mk3(L(-1, 6), L(-1, 5), L(-1, 6)), lo = mk3(.3f, .2f, .1f), sz = mk3(L(), L(), L()), zi = mk3(L(), L(), L()); float kom = .5f, sa = L(), za = L();
		float4 m = SamaMaska(p, sz, sa, zi, za, t, s, mk3(nx, ny, nz), K, lo, kom, 0, 1, 1); float3 g = (p - lo) / kom - .5f;
		S(std::fabs(m.x - hmin(hmax(g.x, 0.f), nx - 1.f) / 10) < 2e-3f && std::fabs(m.y - hmin(hmax(g.y, 0.f), ny - 1.f) / 10) < 2e-3f && std::fabs(m.z - hmin(hmax(g.z, 0.f), nz - 1.f) / 10) < 2e-3f, "atlas masek");
		float mal = n & 1, met = (n >> 1) & 1; float4 c = M_Przedmiot_Warstwy(p, sz, sa, zi, za, puste, s, mk3(0, 0, 0), 0, lo, 1, 0, met, 0); S(c.x == 0 && c.y == 0 && c.z == 0 && c.w == 0, "czyste bez farby");
		c = M_Przedmiot_Warstwy(p, sz, sa, zi, za, puste, s, mk3(0, 0, 0), 0, lo, 1, 0, met, 1); S(c.x == 0 && c.y == 0 && c.z == 0 && c.w > .999f, "czyste z farba");
		Texture2D jed; float br = L(), rd = L(), sf = L(), nf = L(); jed.d = {br, rd, sf, nf}; float4 q = M_Przedmiot_Warstwy(p, sz, sa, zi, za, jed, s, mk3(1, 1, 1), 1, lo, 1, 0, met, mal); S(wz(q.x) && wz(q.y) && wz(q.z) && wz(q.w), "zakres warstw"); if (!met) S(q.y == 0, "rdza na nierdzewnym"); if (!mal) S(q.z == 0 && q.w == 0, "farba na niemalowanym");
		jed.d = {1, 1, 1, 0}; q = M_Przedmiot_Warstwy(p, sz, sa, zi, za, jed, s, mk3(1, 1, 1), 1, lo, 1, 0, 1, 1); S(q.x > .99f && q.y > .99f, "pelny brud"); q = M_Przedmiot_Warstwy(p, sz, sa, zi, za, jed, s, mk3(1, 1, 1), 1, lo, 1, 0, 1, 1);
		float4 zero = mk4(0, 0, 0, 0); float3 fak = mk3(L(), L(), L()), jeden = mk3(1, 1, 1), gora = mk3(0, 0, 1);
		float3 b = M_Przedmiot_Barwa(gora, zero, sz, sa, zi, za, 0, 0, 0, 0, 0, fak, jeden, jeden, jeden, jeden, jeden); S(std::fabs(b.x - fak.x) <= .06f * fak.x + 1e-5f && std::fabs(b.y - fak.y) <= .06f * fak.y + 1e-5f, "czysta barwa");
		float3 orm = mk3(L(), L(), L()); float4 w = M_Przedmiot_Powierzchnia(gora, zero, sz, sa, zi, za, 0, 0, 0, 0, 0, orm, .24f, 1, 1, .85f); S(std::fabs(w.x - orm.z) < 1e-5f && std::fabs(w.y - hmax(orm.y, .03f)) < .08f && w.w == 0 && std::fabs(w.z - orm.x) < 1e-5f, "czysta powierzchnia");
		float3 h = M_Przedmiot_Nachylenie(zero, zi, za); S(h.x == 0 && h.y == 0 && h.z == 0, "czyste nachylenie");
		q = mk4(L(), L(), L(), L()); b = M_Przedmiot_Barwa(gora, q, sz, sa, zi, za, mal, L(), L(), L(), L(), fak, jeden, fak, orm, fak, orm); w = M_Przedmiot_Powierzchnia(gora, q, sz, sa, zi, za, mal, L(), L(), L(), L(), orm, .24f, 1, 1, .85f);
		S(wz(b.x) && wz(b.y) && wz(b.z) && wz(w.x) && wz(w.y, .03f) && wz(w.z) && wz(w.w), "zakres barwy"); float3 no = M_Przedmiot_Normalna(normalize(mk3(L(-1, 1), L(-1, 1), 1)), q, mk3(L(-.7, .7), L(-.7, .7), 0)); S(no.z > .05f && std::fabs(dot(no, no) - 1) < 1e-3f, "normalna");
		b = M_Swiat_Barwa(sz, sa, fak, jeden, orm, 1, 0, 0); S(std::fabs(b.x - fak.x) <= .14f * fak.x + 1e-5f, "barwa swiata"); w = M_Swiat_Powierzchnia(sz, orm, L(), L(0, 1.5f), L(), L()); S(wz(w.x) && wz(w.y, .03f) && wz(w.z) && wz(w.w), "zakres swiata");
		float kr = M_Szklo_Krycie(L(), gora, normalize(mk3(L(-1, 1), L(-1, 1), L(-1, 1) + 1e-3f)), L()); S(wz(kr), "krycie");
	}
	printf(zle ? "bledow %d\n" : "dobrze\n", zle); return zle != 0;
}
"""
    f = os.path.join(rob, 'h.cpp'); open(f, 'w').write(HLSL_H + fn + HLSL_KONIEC + gl); r = subprocess.run([cc, '-std=c++20', '-O1', '-Wno-everything', '-Werror=uninitialized', f, '-o', f[:-4]], capture_output=True, text=True); sprawdz(r.returncode == 0, 'HLSL się nie kompiluje:\n' + r.stderr[:3000]); r = subprocess.run([f[:-4]], capture_output=True, text=True); sprawdz(r.returncode == 0, r.stdout)


def main():
    rob = tempfile.mkdtemp(prefix='dz-skrypty-')
    try:
        print('import na atrapie'); u = test_import(rob); print('węzły HLSL'); test_hlsl(u, rob); print('pliki'); sys.path.insert(0, os.path.join(K, 'Unreal', 'Skrypty')); sys.modules.pop('przygotuj', None); test_pliki(rob); print(f'dobrze, sprawdzeń: {ile_ok}')
    finally: shutil.rmtree(rob, ignore_errors=True)


if __name__ == '__main__': main()
