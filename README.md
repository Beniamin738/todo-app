# Drugie Życie

Gra na telefon: kupujesz zniszczone starocie na pchlim targu, zaglądasz do środka, szukasz usterek w mechanizmie, naprawiasz je i sprzedajesz w swoim sklepiku. Świat jest narysowany ołówkiem, a 18 przedmiotów 3D zostaje kolorowych: od zegara wodnego i mechanizmu z Antykithiry, przez młynek i radio, po cyberpunkową dłoń i drona.

Każdy mechanizm ma źródło energii i części, które przekazują ją dalej. „Próba” pokazuje, dokąd energia dochodzi, lupa rozpoznaje usterkę, a każdy z 11 rodzajów usterek naprawia się innym ruchem.

## Uruchomienie

- **Telefon:** otwórz adres gry w przeglądarce, a potem „Udostępnij → Do ekranu początkowego” (iPhone) albo „Dodaj do ekranu głównego” (Android). Po pierwszym uruchomieniu gra działa bez internetu.
- **Komputer:** `node server.cjs` i <http://localhost:8080>.

Po odnowieniu pierwszej rzeczy (na iPhonie od razu) gra sama podpowiada, jak dodać ją do ekranu głównego. Przycisk jest też w ustawieniach.

Nie ma kroku budowania. Postęp zapisuje się w przeglądarce (localStorage).

## Gdzie co jest

| Plik | Zawartość |
| --- | --- |
| `js/models/` | modele 3D i historie przedmiotów |
| `js/data/` | farby i kategorie, klienci, ulepszenia i ceny |
| `js/kit.js` | bryły, materiały oraz ścieranie brudu, rdzy i farby |
| `js/mech.js` | części mechanizmów, zazębianie kół, usterki i przepływ energii |
| `js/models/wnetrza.js` | wnętrza wszystkich przedmiotów |
| `js/gestures.js` | gesty napraw i łamigłówka z obwodem |
| `js/workshop.js` | etapy odnawiania, próba, diagnoza i sterowanie |
| `js/sketch.js` | ołówek: kreskowanie, kontury, papier |
| `js/state.js` | ekonomia i zapis |
| `PROMPT.md` | prompt, według którego powstała gra |

Nowy plik trzeba dopisać do listy w `sw.js`, inaczej nie zadziała offline.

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

Three.js jest na licencji MIT, czcionki Caveat Brush i Patrick Hand na OFL (pliki licencji obok).
