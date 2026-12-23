# Drugie Życie

Gra na telefon: prowadzisz nocny lombard z warsztatem na zapleczu. Kupujesz zepsute rzeczy na nocnym targu albo przyjmujesz je od ludzi, szukasz usterek w mechanizmie, naprawiasz i sprzedajesz. Świat jest czarno-białym drzeworytem, a kolor ma tylko 30 przedmiotów 3D: od zegara wodnego i mechanizmu z Antykithiry, przez katanę i kłódkę bez klucza, po cyberpunkową dłoń i drona.

Każdy mechanizm ma źródło energii i części, które przekazują ją dalej. „Próba” pokazuje, dokąd energia dochodzi, lupa rozpoznaje usterkę, a każdy z 12 rodzajów usterek naprawia się innym ruchem.

## Uruchomienie

- **Telefon:** otwórz adres gry w przeglądarce, a potem „Udostępnij → Do ekranu początkowego” (iPhone) albo „Dodaj do ekranu głównego” (Android). Po pierwszym uruchomieniu gra działa bez internetu.
- **Komputer:** `node server.cjs` i <http://localhost:8080>.

Po odnowieniu pierwszej rzeczy (na iPhonie od razu) gra sama podpowiada, jak dodać ją do ekranu głównego. Przycisk jest też w ustawieniach.

Nie ma kroku budowania. Postęp zapisuje się w przeglądarce (localStorage).

## Gdzie co jest

| Plik | Zawartość |
| --- | --- |
| `js/models/` | modele 3D przedmiotów |
| `js/data/` | kategorie i farby, historie przedmiotów, klienci i ich zlecenia, ulepszenia |
| `js/kit.js` | bryły, materiały oraz ścieranie brudu, rdzy i farby |
| `js/mech.js` | części mechanizmów, zazębianie kół, usterki i przepływ energii |
| `js/models/wnetrza.js` | wnętrza wszystkich przedmiotów |
| `js/gestures.js` | gesty napraw i łamigłówka z obwodem |
| `js/stanowiska.js` | kąpiel z prądem, ostrzenie i próby w akcji |
| `js/film.js` | film z renowacji |
| `js/workshop.js` | etapy odnawiania, próba, diagnoza i sterowanie |
| `js/sketch.js` | styl narzędzi, kontury i znaki rysowane na scenie |
| `js/state.js` | ekonomia, zlecenia i zapis |
| `art/` | gotowe ilustracje miejsc, postaci i ozdób |
| `grafika/` | skrypty, które tworzą te ilustracje (Python i Blender, niepotrzebne do gry) |
| `PROMPT.md` | prompt, według którego powstała gra |

Nowy plik trzeba dopisać do listy w `sw.js`, inaczej nie zadziała offline.

## Ilustracje

Sceny i popiersia powstają w Blenderze, a `grafika/lib.py` zamienia render w drzeworyt. Kreski biegną zgodnie z kształtem, a ich grubość zależy od światła.

```
pip install bpy==5.3.1 scipy scikit-image pillow OpenImageIO   # Python 3.13
ART_OUT=/tmp/art python grafika/people.py            # postacie
ART_OUT=/tmp/art python grafika/scenes.py            # miejsca (jedno: scenes.py targ)
ART_OUT=/tmp/art python grafika/scenes.py post       # samo rycie na gotowych renderach
ART_OUT=/tmp/art python grafika/scenes.py ozdoby     # nakładki do lombardu i ich położenie
```

Gotyckie napisy na szyldach wymagają pliku TTF wskazanego w zmiennej `ART_FONT`.

## Testy

```
node tests/mesh.mjs           # czy koła się zazębiają i nie zderzają
node tests/economy.mjs        # ceny, zysk, usterki, stary zapis, czas pełnego odblokowania
node tests/play.mjs radio     # automatyczny gracz odnawia przedmiot (bez argumentu: wszystkie)
node tests/play.mjs faults radio   # każda możliwa usterka każdej części
node tests/ui.mjs             # samouczek, zapis, sprzedaż, tryb offline
node tests/ui.mjs small       # różne ekrany (jeden: small 360)
```

Testy `play` i `ui` wymagają globalnie zainstalowanego Playwrighta.

Three.js jest na licencji MIT, czcionki Grenze, Grenze Gotisch i Alegreya Sans na OFL (pliki licencji obok).
