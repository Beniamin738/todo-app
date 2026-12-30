# Drugie Życie na komputer

Nocny lombard, stół, lampa i zepsute rzeczy. Ta sama gra co na telefon, tylko w Unreal Engine 5, z widokiem znad stołu.

**Uczciwie:** nie ma tu gotowego pliku exe. Gra zbuduje się na Twoim komputerze. Kod, który łączy grę z Unrealem, nie był jeszcze ani razu kompilowany w prawdziwym Unrealu, bo powstał na maszynie bez niego. Zasady gry są sprawdzone testami, ale pierwsze budowanie może się zatrzymać na błędzie. Wtedy przydaje się dziennik, o tym niżej.

Budować można na jednym komputerze, a grać na drugim. Na tym drugim nie potrzeba Unreala ani Visual Studio.

## Czego potrzeba
| | do budowania | do grania |
|---|---|---|
| System | Windows 10 (2004) albo 11, 64 bity | tak samo |
| Pamięć | 16 GB, od biedy 8 | 8 GB |
| Grafika | dowolna z DirectX 11 | cel: GTX 1650, jakość Średnia, 60 klatek. Na zintegrowanej Niska, około 30 |
| Wolny dysk | około 100 GB | kilka GB |

Klatki to cel, nie pomiar: gra jeszcze nie działała na prawdziwym komputerze. Miejsce to też szacunek: Unreal 60 GB, Visual Studio 15 GB, gra z plikami roboczymi 20 GB. Najmniejsza instalacja, opisana niżej, zajmuje wyraźnie mniej.

**SPRAWDZ_KOMPUTER.bat** powie, czy komputer nadaje się do budowania. Nie potrzebuje Unreala, niczego nie zmienia, a wynik zapisuje obok w `MOJ_KOMPUTER.txt`, bez nazwy użytkownika i komputera.

## Co zainstalować do budowania (raz, wszystko darmowe)
Najpierw rozpakuj grę do krótkiego folderu, na przykład `C:\Gry\DrugieZycie`. Nie do OneDrive i nie do Program Files.

1. **Unreal Engine.** Załóż konto na epicgames.com, zainstaluj Epic Games Launcher i zaloguj się. W nim: Unreal Engine, Library, plus obok „Engine Versions”, wybierz **5.6**, Install. Działać powinny wersje od 5.4 do 5.7.
   Przed instalacją kliknij **Options** i odznacz to, czego gra nie potrzebuje: Starter Content, Templates and Feature Packs, Engine Source, Editor symbols for debugging i wszystkie dodatkowe platformy (Android, iOS, Linux i inne). Bez tego Unreal potrafi zająć ponad 100 GB. To samo okno działa też później: Library, strzałka przy wersji, Options.
2. **Kompilator C++ Microsoftu.** Najprościej: Visual Studio 2022 Community z visualstudio.microsoft.com, w instalatorze zestaw „Programowanie aplikacji klasycznych w C++” (Desktop development with C++).
   Mniejsza wersja, same narzędzia bez programu Visual Studio. Wklej do wiersza poleceń jedną linię:
   ```
   winget install Microsoft.VisualStudio.2022.BuildTools --override "--passive --wait --add Microsoft.VisualStudio.Workload.VCTools --add Microsoft.VisualStudio.Component.VC.Tools.x86.x64 --add Microsoft.VisualStudio.Component.Windows11SDK.22621 --add Microsoft.Net.Component.4.8.SDK"
   ```

## Budowanie
Kliknij dwa razy **ZBUDUJ.bat**. Skrypt sprawdzi komputer, powie, jeśli czegoś brakuje, a potem zrobi resztę: skompiluje grę, wczyta modele, złoży paczkę i położy na pulpicie skrót **Drugie Życie**.

Pierwszy raz może potrwać kilka godzin. Nie zamykaj okna i wyłącz usypianie. Jeśli coś przerwie pracę, uruchom ZBUDUJ.bat jeszcze raz, ruszy od nieudanego kroku. Na końcu skrypt zapyta, czy usunąć pliki robocze. Bez Twojej zgody zostają.

Skrypt nie prosi o prawa administratora i nie zmienia ustawień systemu. Poza folderem gry zostawia skrót, a sam Unreal trzyma swoje pliki w `%LOCALAPPDATA%\UnrealEngine`.

Chcesz pogrzebać w projekcie? **URUCHOM_W_EDYTORZE.bat** przygotuje go i otworzy w edytorze Unreala.

## Przeniesienie na inny komputer
1. Skopiuj cały folder `Unreal\Gotowe\Drugie Życie`. ZBUDUJ.bat na końcu pokazuje jego położenie i rozmiar. Może być pendrive, dysk sieciowy albo zip.
2. Na drugim komputerze połóż go na dysku, na przykład w `C:\Gry`, i kliknij w nim dwa razy **ZROB_SKROT.bat**. Pojawi się skrót na pulpicie.
3. Jeśli brakuje bibliotek Visual C++, ZROB_SKROT.bat to powie i wskaże dołączony instalator.

Windows może ostrzec przed nieznanym programem: „Więcej informacji”, potem „Uruchom mimo to”. Gra zbudowana na prywatnym komputerze nie ma podpisu.

## Laptop z dwiema kartami graficznymi
Gra sama wybiera mocniejszą. Którą, widać w Ustawieniach gry, wiersz „Karta graficzna”. W zbudowanej grze nie ma dziennika, w edytorze ten sam wiersz jest w `Unreal\Saved\Logs\DrugieZycie.log`.

Jeśli widać tam układ zintegrowany, uruchom ZROB_SKROT.bat i odpowiedz T na pytanie o wysoką wydajność. To samo ręcznie: Ustawienia, System, Ekran, Grafika, dodaj aplikację klasyczną, wskaż `DrugieZycie\Binaries\Win64\DrugieZycie-Win64-Shipping.exe` w folderze gry, Opcje, Wysoka wydajność. Cofnięcie: w tym samym miejscu „Pozwól systemowi Windows zdecydować”. I podłącz zasilacz, na baterii laptop zwalnia.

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
- **Skończyło się miejsce.** Opróżnij Kosz i Pliki tymczasowe (Ustawienia, System, Pamięć), odznacz zbędne części Unreala i uruchom ponownie. Zrobione kroki nie przepadają.
- **Gra się nie uruchamia.** Zaktualizuj sterownik karty graficznej i uruchom ZROB_SKROT.bat, sprawdzi biblioteki.
- **Gra zacina.** Zmniejsz jakość albo skalę obrazu w ustawieniach gry.
- **Sprawdzenie wszystkiego przed budowaniem, razem z programami:** `ZBUDUJ.bat -TylkoSprawdz`.

## Usuwanie
1. Usuń skrót z pulpitu i folder gry.
2. Zapisy leżą osobno, w `%LOCALAPPDATA%\DrugieZycie`. Usuń, jeśli nie chcesz do nich wracać.
3. Jeśli ustawiałeś kartę graficzną dla gry, usuń ten wpis w Ustawienia, System, Ekran, Grafika.
4. Unreala odinstalujesz w Epic Games Launcher, a Visual Studio w ustawieniach Windows.
