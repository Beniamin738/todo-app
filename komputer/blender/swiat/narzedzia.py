"""Narzędzia do ręki, ozdoby i drobiazgi -> Unreal/Import/Swiat/SM_narzedzie_*.glb, SM_ozdoba_*.glb, SM_drobiazg_*.glb.
narzedzia/bl.sh swiat/narzedzia.py [--podglad KATALOG] [--rozmiar 420] [--probki 24] [--kat y,x] [--zbliz k] [--cel x,y,z] [--bez-eksportu] wzorzec…
wzorzec: początek nazwy, np. narzedzie_wash albo ozdoba. Punkt (0,0,0) narzędzia to końcówka robocza, +y wskazuje od powierzchni."""
import argparse, os, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import narzedzia_wspolne as W


def spis():
    """nazwa bez SM_ -> (funkcja, ustawienia zdjęcia)"""
    o = {}
    for m in ('narzedzia_reczne', 'narzedzia_warsztat', 'narzedzia_ozdoby', 'narzedzia_drobiazgi'):
        if os.path.exists(f'{W.TU}/{m}.py'): o.update(__import__(m).SPIS)
    return o


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('co', nargs='*', default=['']); a.add_argument('--podglad'); a.add_argument('--rozmiar', type=int, default=420); a.add_argument('--probki', type=int, default=24); a.add_argument('--kat'); a.add_argument('--zbliz', type=float); a.add_argument('--cel'); a.add_argument('--przyrostek', default=''); a.add_argument('--lista', action='store_true'); a.add_argument('--rozbior', action='store_true', help='najcięższe bryły'); a = a.parse_args(); L = spis()
    if a.lista: print('\n'.join(L)); sys.exit()
    for n, (f, u) in L.items():
        if not any(n == c.rstrip('$') if c.endswith('$') else n.startswith(c) for c in a.co): continue
        t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True)
        try: mo = f(); ob, tri, b = W.zapisz('SM_' + n, mo)
        except Exception: print('BŁĄD', n); traceback.print_exc(); continue
        d = [round(q * 100, 1) for q in ob.dimensions]; print(f'{n}: {tri} trójkątów, {b / 1e6:.2f} MB, {d[0]}x{d[1]}x{d[2]} cm, {",".join(m.name for m in ob.data.materials)}, {time.time() - t:.0f} s', flush=True)
        if a.rozbior: print('   ', '; '.join(f'{k} {sum(len(q) - 2 for q in g.f)}' for k, g in sorted(mo.b, key=lambda q: -sum(len(w) - 2 for w in q[1].f))[:9]), flush=True)
        if a.podglad:
            u = dict(u); 
            if a.kat: u['kat'] = tuple(map(float, a.kat.split(',')))
            if a.zbliz: u['zblizenie'] = a.zbliz
            if a.cel: u['cel'] = tuple(map(float, a.cel.split(',')))
            W.zdjecie(ob, f'{a.podglad}/{n}{a.przyrostek}.png', rozmiar=a.rozmiar, probki=a.probki, **u)
