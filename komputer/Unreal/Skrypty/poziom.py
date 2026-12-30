"""Pusty poziom /Game/Mapy/Lombard: scenę składa w grze ADzLombard. Tu tylko start gracza, światło nieba i obróbka obrazu.
Ponowne uruchomienie niczego nie psuje: poziom w dobrej wersji zostaje."""
import os, sys
sys.dont_write_bytecode = True
import unreal
try: _TU = os.path.dirname(os.path.abspath(__file__))
except NameError: _TU = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Skrypty')
if _TU not in sys.path: sys.path.insert(0, _TU)
import przygotuj as P
from materialy_ue import pisz, ustaw, wartosc, E

WERSJA, MAPA = 2, '/Game/Mapy/Lombard'
ZNAK = os.path.join(P.U, 'Saved', 'DzImport', 'poziom.txt')


def _nowy():
    """Kilka dróg do pustego poziomu, bo bez okna nie każda działa w każdej wersji"""
    def podsystem(): return unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).new_level(MAPA)
    def stara(): return unreal.EditorLevelLibrary.new_level(MAPA)
    def czysta(): w = unreal.EditorLoadingAndSavingUtils.new_blank_map(False); return bool(w) and unreal.EditorLoadingAndSavingUtils.save_map(w, MAPA)
    for f in (podsystem, stara, czysta):
        try:
            if f() is not False and E().does_asset_exist(MAPA): return
            pisz(f'poziom: droga „{f.__name__}” nic nie dała', True)
        except Exception as e: pisz(f'poziom: droga „{f.__name__}” nie działa: {e}', True)
    raise RuntimeError('nie udało się utworzyć poziomu ' + MAPA)


def _postaw(klasa, nazwa, poz, obrot=(0, 0, 0)):
    a = (poz, obrot); v = unreal.Vector(*map(float, a[0])); r = unreal.Rotator(roll=float(a[1][0]), pitch=float(a[1][1]), yaw=float(a[1][2]))
    s = unreal.get_editor_subsystem(unreal.EditorActorSubsystem) if hasattr(unreal, 'EditorActorSubsystem') else unreal.EditorLevelLibrary
    o = s.spawn_actor_from_class(klasa, v, r)
    if not o: raise RuntimeError(f'nie powstał {klasa.__name__}')
    ustaw(o, tags=[nazwa])
    try: o.set_actor_label(nazwa)
    except Exception: pass
    return o


def _punkty():
    """(środek pokoju, miejsce startu) z dane/swiat.json w cm Unreala; przepis: x w prawo, y w górę, z do patrzącego, 1 = 10 cm"""
    m = ((P.json_z(os.path.join(P.DANE, 'swiat.json'), {}) or {}).get('miejsca') or {}); L = [q.get('pos') for q in (m.values() if isinstance(m, dict) else m) if isinstance(q, dict) and isinstance(q.get('pos'), list)]
    if not L: return (0, 60, 150), (0, 150, 160)
    sr = [sum(q[i] for q in L) / len(L) for i in range(3)]; return (sr[0] * 10, sr[2] * 10, max(120, sr[1] * 10)), (L[0][0] * 10, L[0][2] * 10, L[0][1] * 10)


def _obraz(v):
    """Tylko tanie rzeczy. Kamera gry ma własne ustawienia i one wygrywają, to jest zabezpieczenie"""
    s = v.get_editor_property('settings')
    for k, w in dict(auto_exposure_method=wartosc('AutoExposureMethod', 'AEM_MANUAL'), auto_exposure_bias=0., auto_exposure_apply_physical_camera_exposure=False, vignette_intensity=.45, film_grain_intensity=.1, motion_blur_amount=0., lens_flare_intensity=0., bloom_intensity=.4, scene_fringe_intensity=0.,
                     dynamic_global_illumination_method=wartosc('DynamicGlobalIlluminationMethod', 'NONE')).items():
        if w is not None: ustaw(s, **{'override_' + k: True, k: w})
    ustaw(v, wazne=True, settings=s, unbound=True); ustaw(v, priority=0., blend_weight=1.)


def _niebo(a):
    """Ruchome, bez Lumen: raz przechwytuje ułożony pokój (robi to gra, RecaptureSky). Próg odległości musi być mały, inaczej widzi tylko to, co dalej niż 1,5 km"""
    c = a.get_editor_property('light_component')
    try: c.set_mobility(unreal.ComponentMobility.MOVABLE)
    except Exception: ustaw(c, mobility=unreal.ComponentMobility.MOVABLE)
    ustaw(c, source_type=wartosc('SkyLightSourceType', 'SLS_CAPTURED_SCENE'), sky_distance_threshold=20., real_time_capture=False, lower_hemisphere_is_black=False, cast_shadows=False, cubemap_resolution=128, intensity=1.)


def ustaw_domyslny():
    """Mapa startowa w DefaultEngine.ini: dopisuje tylko wtedy, gdy jej tam nie ma"""
    p = os.path.join(P.U, 'Config', 'DefaultEngine.ini'); s = P.czytaj(p).decode('utf8') if os.path.exists(p) else ''; brak = [k for k in ('GameDefaultMap', 'EditorStartupMap') if f'\n{k}={MAPA}' not in '\n' + s.replace('\r', '')]
    if not brak: return False
    n = '[/Script/EngineSettings.GameMapsSettings]'; w = [q for q in s.splitlines() if not any(q.startswith(k + '=') for k in brak)]; i = w.index(n) + 1 if n in w else len(w) + 1
    if n not in w: w += [n]
    P.zapisz(p, '\n'.join(w[:i] + [f'{k}={MAPA}.Lombard' for k in brak] + w[i:]) + '\n'); pisz('mapa startowa dopisana do DefaultEngine.ini'); return True


def zbuduj(od_nowa=False):
    ustaw_domyslny(); srodek, start = _punkty(); opis = f'{WERSJA} {srodek} {start}'
    if E().does_asset_exist(MAPA) and not od_nowa and os.path.exists(ZNAK) and P.czytaj(ZNAK).decode('utf8') == opis: pisz('poziom: już gotowy'); return False
    if E().does_asset_exist(MAPA) and not E().delete_asset(MAPA): pisz('poziom: starego nie dało się usunąć, nadpisuję', True)
    _nowy(); _postaw(unreal.PlayerStart, 'DzStart', start, (0, 0, -90)); _obraz(_postaw(unreal.PostProcessVolume, 'DzObraz', (0, 0, 0))); _niebo(_postaw(unreal.SkyLight, 'DzNiebo', srodek))
    ok = False
    for f in (lambda: unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(), lambda: unreal.EditorLevelLibrary.save_current_level(), lambda: E().save_asset(MAPA, False)):
        try: ok = bool(f())
        except Exception as e: pisz(f'poziom: zapis: {e}', True)
        if ok: break
    if not ok or not os.path.exists(os.path.join(P.TRESC, 'Mapy', 'Lombard.umap')): raise RuntimeError('nie zapisano poziomu ' + MAPA)
    P.zapisz(ZNAK, opis); pisz('poziom: gotowy ' + MAPA); return True


if __name__ != 'poziom': zbuduj()
