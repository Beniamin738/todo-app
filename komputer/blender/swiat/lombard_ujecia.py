"""Kamery, światła, półki, deszcz i ozdoby. Światła: waga 1 = najważniejsze (cień w Niskiej), dalej w kolejności."""
from lombard_wspolne import *


def zbuduj():
    M = MIEJSCA; STOL = [15.5, 9.7, -19.2]; DODATKI.update(stol=dict(pos=STOL, blat=8.1, mata=[10.4, 6.4]), tacka=[22.8, 8.1, -18.2], ekspozycja=-4.4)
    M['Stol'] = dict(pos=[15.5, 12.5, -9.6], cel=STOL, fov=50, dekspozycja=.5, spokoj='dol')
    M['Warsztat'] = dict(pos=[4.5, 16.2, -1.5], cel=[14.5, 11.6, -22], fov=58, dekspozycja=.5, spokoj='prawo')
    M['Lombard'] = dict(pos=[-13.5, 17.2, 17.5], cel=[-16.5, 12.2, -20], fov=62, spokoj='prawo')
    M['Zaplecze'] = dict(pos=[3.5, 15.4, -4], cel=[7.5, 12, 25], fov=60, spokoj='prawo')
    M['Kartoteka'] = dict(pos=[-11, 16, 3.5], cel=[-20.2, 13, 24], fov=64, spokoj='lewo')
    M['Menu'] = dict(pos=[27, 9.5, -92], cel=[3, 12.5, -27], fov=68, spokoj='lewo')
    M['Targ'] = dict(pos=[409, 15, 31], cel=[399, 12.8, -8], fov=62, spokoj='prawo')
    L = lambda *a, **k: swiatlo(*a, **{'promien': .4, **k}); BL, RO, BU, CI = '#5f86c8', '#ff3d92', '#ff9d3a', '#ffb469'
    # wnętrze: najpierw światła z cieniem
    L('lampa_stol', (12.2, 14.4, -20.6), '#ffc489', 640, 45, cel=STOL, kat=62, cien=True, waga=1)
    L('zarowka_lada', (-15, 19.9, 5.5), CI, 620, 60, cien=True, waga=2); L('neon_okno', (19, 19, -29), RO, 420, 70, cel=(12, 6, -4), kat=62, cien=True, waga=3, miga=.2, promien=1)
    L('kinkiet_kartoteka', (-22.6, 23.2, 21.6), CI, 420, 42, cel=(-22.6, 10, 23.4), kat=68, cien=True, waga=4); L('kinkiet_zaplecze', (9.3, 21.2, 21.6), CI, 460, 45, cel=(9.3, 8, 22.6), kat=70, cien=True, waga=4); L('latarnia_okno', (-9, 26, -31), BL, 700, 70, cel=(-14, 4, -4), kat=55, cien=True, waga=5, promien=1)
    L('lampka_lada', (-10.8, 13.2, 4.0), '#ffd08c', 120, 16, waga=6); L('zarowka_warsztat', (6, 20, 13), CI, 260, 50, waga=6); L('zarowka_sklep', (-14, 20, -13), CI, 330, 45, waga=6)
    for i, z in enumerate((-18.1, -11, -3.9)): L(f'polka_{i}', (-26.6, 19.6, z), '#ffc27d', 60, 14, waga=7); L(f'polka_dol_{i}', (-26.6, 14.7, z), '#ffc27d', 45, 12, waga=7)
    L('kapiel', (7.6, 11, 21.8), '#ff7a2a', 45, 14, waga=8)
    # blade wypełnienie zamiast odbitego światła
    for n, p, k, s in (('warsztat', (6, 17, -8), '#8c7f8f', 510), ('tablica', (4, 17, -17), '#c9925c', 208), ('regal', (20, 16, 2), '#6f7fa8', 442), ('sklep', (-15, 15, -12), '#8d84a0', 442), ('lada', (-16, 17, 14), '#a08070', 225), ('zaplecze', (6, 13, 9), '#8c8ba0', 800), ('kartoteka', (-20, 14, 13), '#8f8496', 306)): L('wypelnienie_' + n, p, k, s, 60, promien=4, waga=9)
    # ulica
    L('szyld', (-14.4, 26, -33), BU, 3200, 70, waga=10, promien=1, miga=.12); L('okno_na_chodnik', (18, 14, -30), CI, 500, 40, waga=10); L('drzwi_na_chodnik', (-14, 13, -31), CI, 420, 40, waga=10)
    for i, p in enumerate(((37, 40, -44), (-46, 40, -44), (-14, 40, -88), (62, 40, -88))): L(f'latarnia_{i}', p, '#ffb469', 9000, 80, waga=11, promien=1)
    for i, (p, k, s) in enumerate((((-2, 33, -96), '#5aa8ff', 2600), ((32, 24, -97), '#ff3a2c', 2400), ((52, 50, -92), RO, 2600), ((-34, 23, -97), '#3dffa0', 1700), ((-52, 52, -92), RO, 2200), ((-39, 30, -35), RO, 1500), ((-50, 25, -58), BL, 6500), ((24, 26, -66), BL, 7000))): L(f'ulica_{i}', p, k, s, 80, waga=12, promien=1.5, miga=.15 if i in (1, 5) else 0)
    # targ
    L('stragan', (393, 18.6, -6), CI, 2200, 45, cien=True, waga=5); L('stragan_2', (398.8, 18.6, -8), CI, 1700, 40, waga=9); L('stragan_b', (421, 18.6, -19), '#ffa65a', 1700, 38, waga=10); L('stragan_c', (376, 18.6, -25), '#ffa65a', 1500, 38, waga=10)
    L('targ_wylot', (402, 26, -52), '#5a8cff', 7500, 80, waga=11, promien=2); L('targ_neon', (418, 24, -78), '#ff3a5c', 3600, 80, waga=11, promien=2); L('targ_przod', (414, 20, 24), '#7d8fc0', 2600, 70, waga=11, promien=4); L('targ_girlanda', (400, 27, 6), '#ffb469', 2200, 70, waga=11, promien=2)
    DODATKI['deszcz'] = [dict(pos=[17, 16, -40], rozmiar=[60, 34, 22]), dict(pos=[8, 18, -66], rozmiar=[90, 50, 40]), dict(pos=[-14, 16, -34], rozmiar=[36, 34, 14]), dict(pos=[400, 26, -46], rozmiar=[80, 56, 18])]
    # kupowane ozdoby (siatki z narzedzia.py)
    for n, p, r in (('roslina', (24.6, 9.5, -24.6), (0, 20, 0)), ('makatka', (-9, 16.4, -25.6), (0, 180, 0)), ('lampki', (-16.2, 24.6, -3.5), (0, 0, 0)), ('plakat', (29.7, 17.4, -17.5), (0, -90, 0)), ('gramofon', (-25.6, 10.25, 5.6), (0, 150, 0)), ('kot', (25.6, 8.1, -22.3), (0, -35, 0))): postaw('ozdoba_' + n, p, r, ozdoba=n)
    L('makatka', (-9, 16.4, -23), RO, 160, 30, ozdoba='makatka', miga=.3, waga=8); L('lampki', (-16, 22.4, -3.5), CI, 220, 40, ozdoba='lampki', waga=8)
    for n, p, r in (('tacka', (22.8, 8, -18.2), 12), ('filizanka', (9.1, 8, -17.0), -35), ('szmatka', (24.6, 8, -22.7), 20), ('olowek', (12.0, 8.1, -22.2), 24)): postaw('drobiazg_' + n, p, (0, r, 0), cien=n != 'olowek')
    postaw('drobiazg_popielniczka', (-25.0, 12.32, 22.0), cien=False); postaw('drobiazg_kabel', (3.0, 8.8, 21.4), (0, 40, 0), cien=False); postaw('drobiazg_puszka_zolta', (19.7, 8.8, 23.8), cien=False)
