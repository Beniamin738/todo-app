# „Drugie Życie” na komputer: wspólny plan

Gra na telefon leży w katalogu głównym (`js/`, `css/`, `art/`, `PROMPT.md`) i **jest wzorem zachowania**. Nie zmieniamy w niej niczego. Wszystko nowe leży w `komputer/`.

## Czego nie da się tu zrobić
Tu nie ma Unreal Engine (wymaga konta Epic). Kod warstwy Unreala nie będzie tu skompilowany, więc piszemy go zachowawczo: tylko znane, stabilne API z UE 5.4–5.7, bez zgadywania nazw. Niepewne API sprawdzaj w wyszukiwarce albo wybierz prostsze. Rdzeń (`DzCore`) kompilujemy i testujemy tutaj.
Budowanie gry i skrót na pulpicie robi u gracza `ZBUDUJ.bat` (Windows, zainstalowany Unreal 5.4+ i Visual Studio z C++).

## Układ
| Miejsce | Co |
|---|---|
| `dane/przepisy/*.json`, `dane/gra.json`, `dane/materialy.json`, `dane/napisy/*.png` | dane wyciągnięte z wersji na telefon przez `narzedzia/przepisy.cjs`; nie edytuj ręcznie |
| `dane/powierzchnie/*.dzs` | punkty próbne powierzchni, tworzy je `blender/przedmiot.py` |
| `blender/bryly.py`, `blender/przedmiot.py` | biblioteka brył i budowanie przedmiotów |
| `blender/detale/<id>.py` | dopracowanie jednego przedmiotu: `def popraw(P)` |
| `blender/materialy.py` | materiały PBR i wypalanie tekstur do `Unreal/Import/Tekstury` |
| `blender/swiat/` | warsztat, ulica, narzędzia, ozdoby → `Unreal/Import/Swiat/*.glb` |
| `Unreal/Import/` | gotowe GLB, PNG, WAV: wejście dla importu |
| `Unreal/Source/DzCore` | rdzeń w czystym C++20, bez nagłówków Unreala (poza `Private/DzCoreModule.cpp`) |
| `Unreal/Source/DrugieZycie` | warstwa Unreala |
| `Unreal/Skrypty/` | import w edytorze (Python) |
| `testy/` | testy rdzenia, kompilowane `clang++ -std=c++20 -Wall -Wextra` |

## Jednostki i osie
Przepis: x w prawo, y w górę, z do patrzącego, prawoskrętnie, 1 = 10 cm. GLB ma metry i y w górę. W Unrealu `FVector(x, z, y) * 10` (cm); obrót `FQuat(-x, -z, -y, w)`. Jedna funkcja `DzToUE` w `DzPrzelicz.h`, nigdzie indziej.
Siatki przedmiotów są w układzie własnej części (początek w `at`), bez przekształceń: pozycję i obrót nadaje gra z `Bench::part()`.

## Nazwy zasobów w Unrealu
`/Game/Przedmioty/<id>/SM_<id>_<część>`, wspólne `SM_mocowanie_screw|nut|peg` w `/Game/Przedmioty/Wspolne`, `/Game/Swiat/SM_<nazwa>`, `/Game/Materialy/M_Przedmiot`, `M_Swiat`, `M_Napis`, `M_Szklo`, `M_Swiecacy`, instancje `MI_<klucz materiału>`, tekstury `/Game/Tekstury/T_<klucz>_BC|_N|_ORM`, napisy `T_napis_<id>_decal<klucz>`, dźwięki `/Game/Dzwiek/S_<nazwa>`, obrazy interfejsu `/Game/UI/T_ui_<nazwa>`. Polskie znaki w nazwach zamieniamy na ascii (`w_żółty` → `w_zolty`). Miejsca materiałów w siatkach mają nazwy kluczy z `materialy.json`, a napisy `decal<klucz>`.
`M_Przedmiot` ma parametry: `Maska` (Texture2D, atlas wokseli RGBA), `MaskaWymiar` (wektor nx, ny, nz, liczba płatów w rzędzie), `MaskaLo` (wektor, cm w układzie części, w kolejności osi Unreala), `MaskaKomorka` (cm), `StaraFarba`, `NowaFarba` (kolor), `Kurz`, `Rdza`, `Mat`, `Blysk` (skalary 0..1), `Podswietlenie` (kolor).

## Zasady gry na komputerze
- Widok z pierwszej osoby przy stole w nocnym lombardzie, za oknem deszcz i neony. Wszystko realistyczne. Portrety klientów i ilustracje targu zostają drzeworytami z `art/`.
- Mysz: lewy przycisk pracuje narzędziem, prawy obraca przedmiot, kółko przybliża, środkowy przesuwa widok. Klawisze 1–9 wybierają narzędzie, Spacja odkłada, H to „Pokaż”, T „Próba”, Tab schemat, Esc menu.
- Gra nie prowadzi za rękę: podpowiedzi tylko po „Pokaż”. Teksty krótkie, po polsku, noir, dla dorosłych, bez pochwał.
- Interfejs: czerń i kość (`#0d0c0d`, `#e9e0cd`), akcent bursztyn `#ffb231`, zieleń `#6fdc8c`, czerwień `#ff6a57`, błękit `#74b2ff`; nagłówki Grenze, tekst Alegreya Sans.
- Bez prawdziwych marek, bez cudzych zasobów.

## Zasady dla agentów
- Pracuj tylko w plikach z własnego przydziału. Potrzebujesz zmiany gdzie indziej: opisz ją w raporcie końcowym.
- Nie rób commitów ani push. Nie uruchamiaj własnych agentów. Nie zatrzymuj cudzych procesów.
- Maszyna ma 4 rdzenie dla wszystkich. Każde uruchomienie Blendera przez `narzedzia/bl.sh plik.py …` (kolejka na dwa miejsca, sama ustawia ścieżkę). Podglądy najwyżej 700 px, do katalogu roboczego podanego w zadaniu, nie do repozytorium. Polecenie ma trwać do minuty lub dwóch; dłuższe dziel.
- Oglądaj własne rendery i poprawiaj, aż przedmiot wygląda jak fotografia prawdziwej rzeczy, a nie jak model z klocków.
- Nie wysyłaj na zewnątrz danych gracza ani nazwy projektu. W kodzie i komentarzach nie wpisuj nazwy modelu AI.
- Komentarze krótko i po polsku. Raport końcowy do 15 zdań: co zrobione, co sprawdzone i jak, czego nie sprawdzono.

## Umowa warstwy Unreala (moduł `DrugieZycie`)
Właściciel pliku pisze **najpierw nagłówek** dokładnie według tej umowy, potem resztę. Inni włączają te nagłówki i nie zgadują niczego ponad nie; brakującą funkcję zgłoś w raporcie.
```cpp
// DzPrzelicz.h (szkielet): FVector DzToUE(dz::Vec3), FQuat DzToUE(dz::Quat), dz::Vec3 DzFromUE(FVector), FTransform DzToUE(const dz::Xform&), FString DzS(const std::string&), std::string DzS(const FString&), FString DzAscii(const FString&) // ż -> z
// DzGra.h (szkielet)
UENUM() enum class EDzMiejsce : uint8 { Menu, Warsztat, Targ, Lombard, Zaplecze, Kartoteka, Stol };
DECLARE_MULTICAST_DELEGATE(FDzZmiana);
UCLASS() class UDzGra : public UGameInstanceSubsystem { public:
  dz::GameData Dane; TUniquePtr<dz::Game> Gra; TUniquePtr<dz::Bench> Stol; TMap<FString, dz::SurfaceData> Powierzchnie;
  UPROPERTY() TObjectPtr<ADzPrzedmiot> Przedmiot;            // rzecz na stole
  FDzZmiana Zmiana;                                            // coś się zmieniło, interfejs ma się odświeżyć
  bool Gotowe() const; FString BladDanych() const;
  EDzMiejsce Miejsce() const; void IdzDo(EDzMiejsce);          // przejazd kamery i zmiana ekranu
  void ZacznijPrace(int32 Uid); void SkonczPrace(); void Zapisz(); bool JestZapis() const; void NowaGra();
  void Dzwiek(const FString& Nazwa, float Glosnosc = 1.f, float Wysokosc = 1.f); void Petla(const FString& Nazwa, float Glosnosc); // Petla: 0 wycisza
  dz::Json& Ustawienia();                                      // S.set
  FString Info; double InfoCzas; };                            // ostatni komunikat (lupa, znalezisko)
// DzPrzedmiot.h (przedmiot)
UCLASS() class ADzPrzedmiot : public AActor { public:
  void Zbuduj(const dz::ItemDef&, const dz::Json& Inst, bool bZMechanizmem); void Podlacz(dz::Bench*, const dz::SurfaceData*);
  void Odswiez(float Dt);                                      // pozycje, widoczność, maski, błyski z Bench::part()
  bool CzescPod(const FHitResult&, FString& Id) const; bool PunktNaCzesci(const FHitResult&, dz::Vec3& P, dz::Vec3& N) const;
  void UstawObrot(FVector2D YX); void UstawKolor(int32 Farba); FVector SrodekSwiata() const; float PromienCm() const; };
// DzMiniatury.h (przedmiot): UTexture* UDzMiniatury::Daj(const dz::Json& Inst, UWorld*)  – obraz gotowej albo zepsutej rzeczy, zapamiętywany
// DzNarzedzie.h (przedmiot): ADzNarzedzie : AActor { void Wybierz(const FString& Id); void Prowadz(const FVector& Punkt, const FVector& Normalna, bool bPracuje, float Dt); } // model narzędzia w dłoni i cząstki
// DzInterfejs.h (interfejs): TSharedRef<SWidget> DzUtworzInterfejs(UDzGra*);  cały interfejs w Slate, bez zasobów UMG
// DzGracz.h (szkielet): ADzGracz : APlayerController – mysz, klawisze, przekazywanie do Bench; ADzOko : APawn – kamera i miejsca w lombardzie
// DzLombard.h (szkielet): ADzLombard : AActor – ustawia siatki /Game/Swiat, światła, deszcz i ozdoby z danych Dane/swiat.json
```
Pliki czytane w grze leżą w `Unreal/Content/Dane` (json, dzs) i `Unreal/Content/Slate` (ttf, png); wchodzą do paczki przez `DirectoriesToAlwaysStageAsUFS`. Kopiuje je `Unreal/Skrypty/przygotuj.py` (bez Unreala) z `dane/` i `Import/`.
`dane/swiat.json` pisze agent od warsztatu: lista `{siatka, pos, rot, skala, ozdoba?}` w układzie przepisu (1 = 10 cm), `swiatla`, `miejsca` (kamera dla każdego EDzMiejsce: `pos`, `cel`, `fov`), `stol` (środek przedmiotu na stole), `tacka`, `polki`.
