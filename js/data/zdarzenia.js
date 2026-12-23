// Zdarzenia nocy: paczki od nieznajomych, ślady dawnych właścicieli, podejrzany towar i kolekcje.
export const LETTERS = [
  { in: 'Zrób z tym coś. Ja próbowałem trzydzieści lat.', out: 'Działa. Nie wiem, co teraz robić z wieczorami.' },
  { in: 'Matka kazała wyrzucić. Matki już nie ma. Wysyłam tam, gdzie się nie wyrzuca.', out: 'Stoi w kuchni, dokładnie tam gdzie kiedyś. Przestawiłam wszystko inne.' },
  { in: 'Znalazłem Twój adres w kieszeni kupionego płaszcza. To było w drugiej.', out: 'Dziękuję. Płaszcz też chcesz?' },
  { in: 'Nie pytaj o plamę. To wino. Prawie na pewno.', out: 'Nie ma plamy. Nie ma też wina. Dobrze się składa.' },
  { in: 'Zepsuło się w noc, kiedy wyjechała. Chcę wiedzieć, czy to mój problem, czy mechanizmu.', out: 'A więc mechanizmu. To już coś.' },
  { in: 'Jeśli się nie da, zakop. Byle głęboko.', out: 'Nie sądziłem, że to jeszcze zobaczę. Łopatę oddałem sąsiadowi.' },
  { in: 'Dziadek mówił, że to działa tylko w dobrych rękach. Moje mają dwie lewe strony.', out: 'Dziadek miał rację co do rąk. Pozdrawiamy obaj, on ze zdjęcia.' },
  { in: 'Nie podaję nazwiska. Listonosz jest ciekawski, a ja mam powody.', out: 'Doszło. Listonosz też już wie, ale umie milczeć. Teraz.' },
];
// Trzy ślady: ręka (pod brudem), zapach (po otwarciu), pismo (w mechanizmie). Każda para wskazuje jedną osobę.
export const TRAITS = {
  kolekcjoner: ['lewa', 'fajka', 'atrament'], lowca: ['prawa', 'fajka', 'olowek'], babcia: ['lewa', 'lawenda', 'olowek'],
  dekorator: ['prawa', 'lawenda', 'atrament'], studentka: ['prawa', 'kabel', 'atrament'], zero: ['lewa', 'kabel', 'olowek'],
};
export const MARKS = {
  lewa: ['Rysy przy krawędzi biegną od lewej ręki.', 'lewa ręka'], prawa: ['Lakier starł się od prawej dłoni.', 'prawa ręka'],
  fajka: ['Ze środka czuć tytoniem fajkowym.', 'pali fajkę'], lawenda: ['W środku leży gałązka lawendy.', 'nosi lawendę'], kabel: ['Pachnie przypalonym kablem.', 'pachnie lutowaniem'],
  atrament: ['Między częściami tkwi karteczka pisana zielonym atramentem.', 'zielony atrament'], olowek: ['Ktoś zapisał tu datę ołówkiem.', 'pisze ołówkiem'],
};
export const FOUND = {
  kolekcjoner: 'Szukałem tego u trzech złodziei. Nie przyszło mi do głowy, żeby zapytać kogoś uczciwego.',
  lowca: 'No proszę. Sprzedałem to dwa razy i dwa razy żałowałem.',
  babcia: 'Myślałam, że przepadło razem z mieszkaniem. Proszę usiąść, zrobię herbatę.',
  dekorator: 'Zginęło z teatralnego magazynu. Oskarżyliśmy oświetleniowca. Muszę wykonać telefon.',
  studentka: 'To jest moje! Zastawiłam to na pierwszym roku. Myślałam, że już nigdy.',
  zero: 'Skasowali mi wspomnienie o tej rzeczy. O Tobie nie skasują.',
};
export const HOT = 'Pod spodem jest numer z policyjnej listy. Ktoś tego szuka.';
// Kolekcje: wersje jednej rzeczy albo różne rzeczy
export const COLLECTIONS = [
  { id: 'zamki', name: 'Zamki', of: 'klodka', gold: 260, text: 'Cztery kłódki, cztery powody, żeby coś zamknąć.' },
  { id: 'ognie', name: 'Zapalniczki', of: 'zapalniczka', gold: 260, text: 'Każda gra co innego.' },
  { id: 'wojsko', name: 'Stal', set: ['scyzoryk', 'bagnet', 'katana'], gold: 240, text: 'Trzy ostrza, które przeżyły swoich właścicieli.' },
  { id: 'dziwne', name: 'Dziwne znaleziska', odd: 5, gold: 320, text: 'Rzeczy naprawione, zanim było wiadomo, co to jest.' },
];
export const COLLECT_BONUS = .02;
