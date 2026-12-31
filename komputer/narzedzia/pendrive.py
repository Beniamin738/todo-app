"""Składa jeden plik ZIP z projektem na pendrive. Użycie: python3 pendrive.py KATALOG_WYJŚCIOWY
W środku: folder DrugieZycie z komputer/ (gra na komputer), js/ i art/ (wzór zachowania dla poprawek) oraz ZACZNIJ_TUTAJ.txt."""
import os, sys, zipfile
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); wy = os.path.abspath(sys.argv[1]); os.makedirs(wy, exist_ok=True)
POMIN = {'__pycache__', 'Saved', 'Intermediate', 'Binaries', 'DerivedDataCache', 'Gotowe', '.git', '.vs', 'node_modules'}
TEKST = """DRUGIE ŻYCIE: jak zbudować grę na tym komputerze

1. Skopiuj cały folder DrugieZycie z pendrive'a na dysk, na przykład do C:\\Gry\\DrugieZycie.
   Nie buduj z pendrive'a, nie wkładaj do OneDrive ani na Pulpit. Potrzeba około 120 GB wolnego miejsca.
2. Zainstaluj Unreal Engine 5.6 przez Epic Games Launcher. Co zaznaczyć: komputer\\CZYTAJ.md.
3. Zainstaluj aplikację Claude na Windows, zaloguj się na to samo konto, otwórz zakładkę Code,
   wybierz Local i wskaż folder C:\\Gry\\DrugieZycie.
4. Wklej polecenie:

   Przeczytaj komputer/PIERWSZE_BUDOWANIE.md, komputer/PLAN.md i komputer/CZYTAJ.md. Sprawdź, czy mam wszystko, czego trzeba,
   i powiedz, co doinstalować. Potem uruchom komputer/ZBUDUJ.bat, poprawiaj błędy, aż gra się zbuduje i uruchomi,
   i pokaż mi, jak wygląda. Odpowiadaj po polsku.

Bez Claude: kliknij dwa razy komputer\\ZBUDUJ.bat i postępuj według komunikatów.
Na końcu skopiuj folder z gotową grą na laptop i kliknij w nim ZROB_SKROT.bat.
"""
plik = os.path.join(wy, 'DrugieZycie-na-pendrive.zip'); ile = 0
with zipfile.ZipFile(plik + '.nowy', 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    z.writestr('DrugieZycie/ZACZNIJ_TUTAJ.txt', ('\ufeff' + TEKST.replace('\n', '\r\n')).encode('utf-8'))
    for kat in ('komputer', 'js', 'art', 'fonts'):
        for d, pod, pliki in os.walk(os.path.join(R, kat)):
            pod[:] = sorted(p for p in pod if p not in POMIN)
            for f in sorted(pliki):
                p = os.path.join(d, f)
                if f.endswith(('.nowy', '.pyc')) or os.path.islink(p): continue
                a = 'DrugieZycie/' + os.path.relpath(p, R).replace(os.sep, '/'); ile += 1
                if len(a) > 150: print('Długa ścieżka:', a)
                z.write(p, a, zipfile.ZIP_STORED if f.endswith(('.png', '.webp', '.ttf')) else zipfile.ZIP_DEFLATED)
os.replace(plik + '.nowy', plik)
with zipfile.ZipFile(plik) as z: zle = z.testzip()
print(plik, ile, 'plików', round(os.path.getsize(plik) / 1e6), 'MB', 'USZKODZONY: ' + zle if zle else 'sprawdzony')
