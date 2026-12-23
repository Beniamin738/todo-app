# Prompt: „Drugie Życie”, wersja 3D

Zbuduj kompletną, grywalną grę mobilną „Drugie Życie”: prowadzę mały sklep, w którym kupuję stare, zepsute przedmioty, rozkręcam je i odnawiam własnymi narzędziami, a potem sprzedaję z zyskiem. Gra ma być relaksująca i satysfakcjonująca. Jeden przedmiot to 3–6 minut, a pracę mogę przerwać w dowolnej chwili. Cały interfejs po polsku.

## Technologia
- Gra w przeglądarce telefonu: HTML, CSS, JavaScript i Three.js (WebGL). Bez backendu i bez płatnych zasobów.
- PWA: da się dodać do ekranu głównego i działa offline, więc wszystkie biblioteki i czcionki leżą w projekcie.
- Orientacja pionowa, obsługa jednym kciukiem, przyciski min. 48 px, uwzględnione wcięcia ekranu.
- Cel: 60 kl./s na średnim telefonie. Gdy telefon nie nadąża, gra sama obniża jakość obrazu.
- Automatyczny zapis w localStorage, także w połowie odnawiania.
- Modele 3D powstają w kodzie, dźwięki przez Web Audio API.

## Główna pętla
1. ZDOBĄDŹ: na pchlim targu są codziennie 4 losowe przedmioty. Widzę cenę i stan z zewnątrz, ale usterki mechanizmu wychodzą dopiero po rozkręceniu.
2. ODNÓW: rozkręcam, czyszczę, naprawiam, składam, maluję i poleruję.
3. SPRZEDAJ: klienci oglądają półki i składają oferty. Mogę przyjąć, odrzucić albo raz się potargować.
4. ROZWIJAJ: kupuję lepsze narzędzia, półki, farby, wystrój i nowe kategorie.

## Przedmioty: złożone modele 3D
- Każdy przedmiot to prawdziwy model 3D z osobnych elementów, minimum 40, razem z wnętrzem: zębatkami, sprężynami, lampami, cewkami, śrubami.
- Mogę go swobodnie obracać i przybliżać.
- Materiały wyglądają jak prawdziwe: metal odbija światło, szkło jest przezroczyste, drewno i guma są matowe.
- 12 przedmiotów w 4 kategoriach:
  - Kuchnia: młynek do kawy, waga kuchenna, toster
  - Dom: lampa naftowa, wentylator, budzik z dzwonkami
  - Technika: lampowe radio, aparat fotograficzny, maszyna do pisania
  - Skarby: zegarek kieszonkowy, pozytywka z baletnicą, blaszany samochodzik na kluczyk
- Każdy ma losowe usterki, historię poprzedniego właściciela i rzadką odmianę (ok. 5%).
- Po naprawie przedmiot naprawdę działa: zegar tyka, radio świeci, baletnica tańczy, toster wyrzuca grzanki.

## Narzędzia
Narzędzia leżą w skrzynce na dole ekranu. Sam biorę właściwe do ręki, a gra podświetla to, które teraz pasuje. Każde jest modelem 3D, który porusza się pod palcem, ma własny ruch, dźwięk i efekt:
- Gąbka: ścieram brud, leci piana.
- Skrobak: zdzieram starą farbę, zwija się w rulon i odpada.
- Szczotka druciana: usuwam rdzę, lecą iskry.
- Śrubokręt: przytrzymuję na śrubie, a ona się wykręca lub wkręca.
- Klucz: odkręcam i dokręcam nakrętki.
- Kombinerki: wyciągam osłony i zepsute części.
- Młotek: wbijam kołki kilkoma stuknięciami.
- Oliwiarka: smaruję mechanizm, aż ruszy.
- Pędzel: maluję na wybrany kolor.
- Polerka: wydobywam połysk.

## Etapy odnawiania
1. Mycie z zewnątrz.
2. Zdzieranie farby i usuwanie rdzy, jeśli są.
3. Rozkręcanie: śruby, nakrętki i osłony w logicznej kolejności. Widać wnętrze.
4. Naprawa: wyciągam zepsute części, dobieram właściwe z pudełka (jest tam też niepasująca) i oliwię mechanizm.
5. Składanie: wkładam osłony i przykręcam śruby.
6. Malowanie, jeśli zdarta była farba, i polerowanie.
7. Uruchomienie i porównanie „przed i po” w 3D z przesuwanym suwakiem.

Zasady:
- Brud, rdza i farba znikają dokładnie tam, gdzie dotknę modelu, a nie po animacji.
- Każdy doczyszczony element błyska i dzwoni. Po 95% całości reszta znika sama.
- Przycisk „Pokaż” obraca model do miejsca, które zostało do zrobienia.
- Nie da się zniszczyć przedmiotu ani przegrać. Dokładność daje 1–3 gwiazdki i wyższą cenę.

## Klienci i ekonomia
- 5 typów klientów z różnymi gustami oraz zamówienia specjalne, np. radio w kolorze czerwonym.
- Album odnowionych przedmiotów z podglądem 3D.
- Start: 100 monet i jeden darmowy przedmiot. Zawsze dostępny jest darmowy przedmiot ze śmietnika.
- Odnowiony przedmiot zawsze przynosi zysk, średnio 60–150% ceny zakupu.
- Pierwsze ulepszenie po pierwszej sprzedaży, pełne odblokowanie w ok. 4–6 godzin.
- Lepsze narzędzia realnie przyspieszają pracę: są szersze, mocniejsze albo szybsze.
- Pod moją nieobecność mogą sprzedać się maks. 3 rzeczy. Po powrocie widzę podsumowanie.
- Bez reklam, mikropłatności, energii i odliczania czasu.

## Wygląd i dźwięk
- Ciepły, przytulny warsztat i sklepik 3D z klientami.
- Dźwięk narzędzia zmienia się z tempem ruchu palca. Do tego cząsteczki i krótkie wibracje, gdzie telefon je obsługuje.
- Dolne menu: Targ, Warsztat, Sklep, Ulepszenia, Album. Bez emoji zamiast grafik.
- Samouczek w trakcie pierwszej naprawy, bez ścian tekstu.
- Ustawienia: dźwięk, wibracje, reset postępu z potwierdzeniem.

## Gotowe, gdy
- Każdy z 12 przedmiotów da się przejść od zakupu do sprzedaży na ekranie 390×844 bez błędów w konsoli.
- Po odświeżeniu postęp zostaje, także w połowie odnawiania.
- Ścieranie i obracanie działają płynnie i nie przewijają strony.
- Gra uruchamia się bez internetu.
