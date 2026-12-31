# Dla Claude na komputerze, na którym powstaje gra

Projekt powstał w chmurze bez Unreala i bez Windows. Zasady gry i praca przy stole mają testy i je przechodzą. Warstwa Unreala była sprawdzana tylko składniowo, na własnych atrapach nagłówków. Pierwsza kompilacja może więc zatrzymać się na błędach: to normalne, popraw je i buduj dalej. Mów po polsku, prostymi słowami, bez zgadywania płci.

## Kolejność
1. `SPRAWDZ_KOMPUTER.bat`, potem `ZBUDUJ.bat -TylkoSprawdz`. Doradź brakujące instalacje według `CZYTAJ.md` (Unreal 5.6).
2. `ZBUDUJ.bat`. Wznawia od nieudanego kroku, dzienniki leżą w `Unreal/Saved/Budowanie`.
3. Uruchom grę i przejdź: przewodnik, menu, każde miejsce, jedną całą naprawę (rozebranie, mycie, malowanie, próba, usterka, złożenie), sprzedaż, wyjście i ponowne wejście (zapis).
4. Folder `Unreal/Gotowe/Drugie Życie` jest do skopiowania na laptop z GTX 1650. Skrót robi tam `ZROB_SKROT.bat`.

## Najmniej pewne miejsca, od najważniejszego
- **Moduł rdzenia:** `DzCore` ma typ External, a jego pliki .cpp kompiluje moduł gry przez `Rdzen_*.cpp`. Gdy UBT zaprotestuje, najprościej usunąć zależność `DzCore` z `DrugieZycie.Build.cs` i dodać ścieżkę `../DzCore/Public` do `PublicIncludePaths`.
- **Ini:** klucze w `DefaultScalability.ini` muszą istnieć w `BaseScalability.ini` silnika, inaczej pakowanie się przerwie.
- **Import (`Skrypty/importuj.py`):** GLB przez Interchange bez okna, `set_lods`, nazwy miejsc materiałów. Skrypt najpierw robi próbę na dwóch pudełkach i wybiera drogę; wynik w `Saved/DzImport/wynik.txt`.
- **Slate:** `FSlateFontInfo` ze ścieżki do TTF, wczytywanie PNG i TTF ze spakowanej gry, `FSlateRenderTransform` z `FVector2D`, klawisze przed pierwszym kliknięciem w okno.
- **Nazwa karty:** `GRHIAdapterName` albo `GRHIGlobals`. Na laptopie z dwiema kartami ma działać karta NVIDIA; nazwę pokazują Ustawienia gry.

## Obejrzyj po pierwszym uruchomieniu
- Czy przedmiot stoi prosto i ma dobrą skalę (przepis: y w górę, 1 = 10 cm; Unreal: `FVector(x, z, y) * 10`).
- Czy brud i rdza schodzą dokładnie tam, gdzie trafia narzędzie. Przesunięcie oznacza pomylone osie atlasu masek.
- Czy mapy normalnych nie są odwrócone (wypukłe jako wklęsłe): wtedy kanał zielony w ustawieniach tekstur.
- Jasność stołu i pokoju (`ekspozycja` i `dekspozycja` w `dane/swiat.json`), szkło w DirectX 11, odbicia w metalu (SkyLight z `RecaptureSky`).
- Miniatury w interfejsie, narzędzie w dłoni, ostrze na osełce, wanna do odrdzewiania.
- Płynność: `stat unit` w wersji Development. Cel to 60 kl./s w 1080p na GTX 1650 w jakości Średniej.
- Dźwięków i muzyki nikt nie odsłuchał w grze. Głośności są w `Unreal/Import/Dzwieki/spis.json`.

## Testy, które działają bez Unreala
`testy/uruchom_gra.sh`, `testy/uruchom_stol.sh` (clang++ albo g++, na Windows najłatwiej w WSL), `testy/skrypty.py` (Python). Po każdej zmianie w `Unreal/Source/DzCore` puść pierwsze dwa. Wersja na telefon w `js/` jest wzorem zachowania i jej nie zmieniamy.
