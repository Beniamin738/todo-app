# Drugie Życie

Gra na telefon: kupujesz zniszczone starocie na pchlim targu, rozkręcasz je, odnawiasz własnymi narzędziami i sprzedajesz w swoim sklepiku. 12 modeli 3D, każdy z 60–160 elementów i wnętrzem do naprawy.

## Uruchomienie

- **Telefon:** otwórz adres gry w przeglądarce, a potem „Udostępnij → Do ekranu początkowego” (iPhone) albo „Dodaj do ekranu głównego” (Android). Po pierwszym uruchomieniu gra działa bez internetu.
- **Komputer:** `node server.cjs` i <http://localhost:8080>.

Nie ma kroku budowania. Postęp zapisuje się w przeglądarce (localStorage).

## Gdzie co jest

| Plik | Zawartość |
| --- | --- |
| `js/models/` | modele 3D i historie przedmiotów |
| `js/data/` | farby i kategorie, klienci, ulepszenia i ceny |
| `js/kit.js` | bryły, materiały oraz ścieranie brudu, rdzy i farby |
| `js/workshop.js` | etapy odnawiania i sterowanie |
| `js/state.js` | ekonomia i zapis |
| `PROMPT.md` | prompt, według którego powstała gra |

Nowy plik trzeba dopisać do listy w `sw.js`, inaczej nie zadziała offline.

## Testy

```
node tests/economy.mjs        # ceny, zysk, czas pełnego odblokowania
node tests/play.mjs radio     # automatyczny gracz odnawia przedmiot (bez argumentu: wszystkie)
node tests/ui.mjs             # samouczek, zapis, sprzedaż, tryb offline
node tests/ui.mjs small       # różne ekrany (jeden: small 360)
```

Testy `play` i `ui` wymagają globalnie zainstalowanego Playwrighta.

Three.js jest na licencji MIT, czcionki Baloo 2 i Nunito na OFL (pliki licencji obok).
