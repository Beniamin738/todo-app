# Drugie Życie

Gra na telefon: prowadzisz nocny lombard z warsztatem na zapleczu. Kupujesz zepsute rzeczy na nocnym targu albo przyjmujesz je od ludzi, rozkładasz je na części, każdą czyścisz i malujesz osobno, naprawiasz mechanizm, składasz i sprzedajesz. Praca przy stole wygląda realistycznie, a lombard i targ są czarno-białym drzeworytem. Do naprawy jest 30 przedmiotów 3D: od zegara wodnego i mechanizmu z Antykithiry, przez katanę i kłódkę bez klucza, po cyberpunkową dłoń i drona.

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
| `js/efekty.js` | światło i materiały przy stole: szum, mapy normalnych i szorstkości, okluzja, miękki cień, prześwitywanie, odbicie, kaustyki, obrys oraz stopnie jakości |
| `js/mech.js` | części mechanizmów, zazębianie kół, usterki i przepływ energii |
| `js/models/wnetrza.js` | wnętrza wszystkich przedmiotów |
| `js/gestures.js` | gesty napraw i łamigłówka z obwodem |
| `js/stanowiska.js` | kąpiel z prądem, ostrzenie i próby w akcji |
| `js/film.js` | film z renowacji |
| `js/workshop.js` | etapy odnawiania, próba, diagnoza i sterowanie |
| `js/stol.js` | części na stole: zdejmowanie, praca nad jedną w ręku, składanie |
| `js/czesci.js` | podział każdego przedmiotu na części i kolejność ich zdejmowania |
| `js/pokoj.js` | blat, mata, okno z deszczem, miseczka na śruby, szklanka i akwarium |
| `js/sketch.js` | styl narzędzi, kontury i znaki rysowane na scenie |
| `js/state.js` | ekonomia, zlecenia i zapis |
| `js/tools3d.js` | modele narzędzi, osobne dla każdego poziomu |
| `js/data/przewodnik.js` | przewodnik na start: strony i opisy |
| `art/` | gotowe ilustracje miejsc, postaci i ozdób oraz zdjęcia do przewodnika (`p-*.webp`) i tło stołu (`r-*.webp`) |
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
ART_OUT=/tmp/art python grafika/pokoj.py blat       # tło stołu: blat, mata albo sciana
```

Neon, żarówki i zdjęcia do przewodnika robi przeglądarka (Playwright). Po zmianie wyglądu ekranów zdjęcia trzeba zrobić od nowa:

```
node grafika/swiatla.cjs                 # neon i sznur żarówek
node server.cjs                          # w drugim oknie
node grafika/przewodnik.cjs              # zdjęcia i położenie numerków
```

Gotyckie napisy na szyldach wymagają pliku TTF wskazanego w zmiennej `ART_FONT`.

## Testy

```
node tests/mesh.mjs           # czy koła, ślimaki i listwy się zazębiają i nie zderzają
node tests/economy.mjs        # ceny, zysk, usterki, stary zapis, czas pełnego odblokowania
node tests/play.mjs radio     # automatyczny gracz odnawia przedmiot (bez argumentu: wszystkie)
node tests/play.mjs faults radio   # każda możliwa usterka każdej części
node tests/ui.mjs praca       # rozbieranie, zapis w połowie pracy, diagnoza
node tests/ui.mjs handel      # sprzedaż, zlecenia, tryb offline
node tests/ui.mjs zakupy      # przewodnik na start i to, czy każdy zakup widać
node tests/ui.mjs nowe        # śledztwo, paczki, kolekcje, film
node tests/ui.mjs small       # różne ekrany (jeden: small 360)
```

Testy `play` i `ui` wymagają globalnie zainstalowanego Playwrighta.

Three.js jest na licencji MIT, czcionki Grenze, Grenze Gotisch i Alegreya Sans na OFL (pliki licencji obok).
