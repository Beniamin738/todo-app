"""Kamery, światła, półki, deszcz i ozdoby. Światła: waga 1 = najważniejsze (cień w Niskiej), dalej w kolejności."""
from lombard_wspolne import *


def zbuduj():
    M = MIEJSCA; STOL = [15.5, 9.7, -19.2]; DODATKI.update(stol=dict(pos=STOL, blat=8.06, mata=[10.4, 6.4]), tacka=[22.6, 8.12, -18.4], ekspozycja=-4.4)
    M['Stol'] = dict(pos=[15.5, 14.6, -10.6], cel=STOL, fov=50, spokoj='dol')
    M['Warsztat'] = dict(pos=[4.5, 16.2, -1.5], cel=[14.5, 11.6, -22], fov=58, spokoj='prawo')
    M['Lombard'] = dict(pos=[-12.5, 16.2, 16], cel=[-16.0, 12.4, -20], fov=62, spokoj='prawo')
    M['Zaplecze'] = dict(pos=[4, 15.8, 1], cel=[9, 10.8, 25], fov=60, spokoj='prawo')
    M['Kartoteka'] = dict(pos=[-14.5, 15.6, 7.5], cel=[-23.5, 12.2, 24], fov=54, spokoj='lewo')
    M['Menu'] = dict(pos=[26, 13, -78], cel=[-8, 15, -27], fov=60, spokoj='prawo')
    M['Targ'] = dict(pos=[407, 15.5, 24], cel=[396, 11.5, -8], fov=58, spokoj='prawo')
    # wnętrze
    swiatlo('lampa_stol', (12.2, 14.4, -20.6), '#ffc489', 620, 45, .35, cel=STOL, kat=62, cien=True, waga=1)
    swiatlo('zarowka_lada', (-15, 20, 5.5), '#ffb469', 420, 48, .4, cien=True, waga=2)
    swiatlo('neon_okno', (17, 17, -28.5), '#ff3d92', 520, 60, .8, cien=True, waga=3, miga=.25)
