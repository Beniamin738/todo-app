# Drugie Życie na komputer

Nocny lombard, stół, lampa i zepsute rzeczy. Ta sama gra co na telefon, tylko w Unreal Engine 5, z widokiem znad stołu.

**Uczciwie:** nie ma tu gotowego pliku exe. Gra zbuduje się na Twoim komputerze. Kod, który łączy grę z Unrealem, nie był jeszcze ani razu kompilowany w prawdziwym Unrealu, bo powstał na maszynie bez niego. Zasady gry są sprawdzone testami, ale pierwsze budowanie może się zatrzymać na błędzie. Wtedy przydaje się dziennik, o tym niżej.

## Czego potrzebujesz
- Windows 10 albo 11 (64 bity), 16 GB pamięci (lepiej 32), karta graficzna z DirectX 12, na przykład GeForce RTX 2060 albo Radeon RX 6600.
- Około 120 GB na dysku: Unreal 50 do 60 GB, Visual Studio 10 do 20 GB, sama gra z plikami roboczymi około 20 GB, reszta to zapas. Gotowa gra to ułamek tego.
- Rozpakowana gra w krótkim folderze, na przykład `C:\Gry\DrugieZycie`. Nie w OneDrive i nie w Program Files.

## Co zainstalować (raz, wszystko darmowe)
1. **Unreal Engine.** Załóż konto na epicgames.com, zainstaluj Epic Games Launcher i zaloguj się. W nim: Unreal Engine, Library, plus obok „Engine Versions”, wybierz **5.6**, Install. Działać powinny wersje od 5.4 do 5.7.
2. **Visual Studio 2022 Community** z visualstudio.microsoft.com. W instalatorze zaznacz dwa zestawy: programowanie aplikacji klasycznych w C++ (Desktop development with C++) i tworzenie gier w C++ (Game development with C++).
   Zamiast klikać, możesz wkleić do wiersza poleceń:
   ```
   winget install Microsoft.VisualStudio.2022.Community --override "--passive --wait --add Microsoft.VisualStudio.Workload.NativeDesktop --add Microsoft.VisualStudio.Workload.NativeGame --includeRecommended"
   ```

## Budowanie
Kliknij dwa razy **ZBUDUJ.bat**. Skrypt sprawdzi komputer, powie, jeśli czegoś brakuje, a potem zrobi resztę: skompiluje grę, wczyta modele, złoży paczkę i położy na pulpicie skrót **Drugie Życie**.

Pierwszy raz trwa od jednej do trzech godzin, zależnie od procesora. Nie zamykaj okna i wyłącz usypianie. Jeśli coś przerwie pracę, uruchom ZBUDUJ.bat jeszcze raz, ruszy od nieudanego kroku. Gdy masz już gotową grę, kolejne budowanie po zmianach trwa kilka do kilkunastu minut.

Skrypt nie prosi o prawa administratora i niczego nie zmienia w systemie. Poza folderem gry zostawia tylko skrót, a sam Unreal trzyma swoją pamięć podręczną w `%LOCALAPPDATA%\UnrealEngine`.

Chcesz pogrzebać w projekcie? **URUCHOM_W_EDYTORZE.bat** przygotuje go i otworzy w edytorze Unreala.

## Sterowanie
| | |
|---|---|
| lewy przycisk myszy | praca narzędziem |
| prawy przycisk | obracanie przedmiotu |
| kółko | przybliżanie |
| środkowy przycisk | przesuwanie widoku |
| 1 do 9 | wybór narzędzia |
| Spacja | odłożenie narzędzia |
| H | Pokaż |
| T | Próba |
| Tab | schemat |
| Esc | menu |
| Alt+Enter | okno albo pełny ekran |

## Gdy coś nie działa
- **Budowanie stanęło.** Okno pokazuje ostatnie ważne wiersze i radę. Całe dzienniki leżą w `Unreal\Saved\Budowanie`. Zgłaszając błąd, dołącz ten folder.
- **Błędy `error C…` przy kompilacji.** To nie Twoja wina, tylko niezgodność kodu z wersją Unreala. Spróbuj z 5.6. Gdy masz kilka wersji: `ZBUDUJ.bat -Unreal "C:\Program Files\Epic Games\UE_5.6"`.
- **Zabrakło pamięci.** Zamknij przeglądarkę i inne programy, uruchom ponownie.
- **Dziwne błędy po zmianie wersji Unreala.** Usuń foldery `Binaries`, `Intermediate` i `Saved` w folderze `Unreal`, potem `ZBUDUJ.bat -OdNowa`.
- **Gra się nie uruchamia.** Zaktualizuj sterowniki karty. Można też spróbować DirectX 11: we Właściwościach skrótu dopisz na końcu pola Element docelowy ` -dx11`. Obraz będzie uboższy.
- **Gra zacina.** Otwórz w Notatniku `%LOCALAPPDATA%\DrugieZycie\Saved\Config\Windows\GameUserSettings.ini` i zmniejsz liczby przy `sg.` (3 to pełna jakość, 0 najniższa), zacznij od `sg.GlobalIlluminationQuality` i `sg.ShadowQuality`. Usunięcie tego pliku przywraca ustawienia początkowe.
- **Sprawdzenie samego komputera:** `ZBUDUJ.bat -TylkoSprawdz`.

## Usuwanie
1. Usuń skrót z pulpitu i folder gry.
2. Zapisy leżą osobno, w `%LOCALAPPDATA%\DrugieZycie`. Usuń, jeśli nie chcesz do nich wracać.
3. Unreala odinstalujesz w Epic Games Launcher, a Visual Studio w ustawieniach Windows.
