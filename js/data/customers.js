// Klienci. base – ile płacą względem wyceny, haggle – szansa udanego targowania, stay – szansa, że po odmowie zostaną.
// bonus(inst, item) – dodatek, gdy rzecz trafia w gust. story – zlecenia opowiadające historię, po kolei. jobs – zwykłe zlecenia.
export const CUSTOMERS = [
  {
    id: 'kolekcjoner', name: 'Kolekcjoner', hint: 'Dopłaca za starożytności, skarby i 3 gwiazdki', base: .94, pat: 0.12, haggle: .5, stay: .75,
    bonus: (i, d) => (d.cat === 'skarby' || d.cat === 'antyk' ? .12 : 0) + (i.rare ? .15 : 0) + (i.stars === 3 ? .06 : 0),
    lines: ['Proszę nie zawijać. I proszę nie wystawiać rachunku.', 'Mam puste miejsce w gablocie. Od dawna wiem, czyje.', 'Ładna robota. Prawie nie widać, że ktoś przez to płakał.', 'Szukałem tego dłużej, niż wypada przyznać.'],
    jobs: ['Dyskretnie i dokładnie. W tej kolejności.', 'Poprzedni rzemieślnik zadawał pytania. Dlatego jest poprzedni.'],
    story: [
      { type: 'klepsydra', in: 'Kupiłem ją na aukcji. Dom aukcyjny spłonął dzień później. Zbieg okoliczności.', out: 'Słyszy się wodę i od razu chce się mówić krócej. Znakomicie.' },
      { type: 'foliot', in: 'Wieża, z której pochodzi, nadal stoi. Zegara brakuje w niej od tygodnia. Proszę nie czytać gazet.', out: 'Równiutko. W mieście podobno nikt jeszcze nie zauważył, że ratusz milczy.' },
      { type: 'zegarek', in: 'Zatrzymałem go celowo, trzynaście lat temu. Zdaje się, że może już ruszyć.', out: 'Chodzi. Dziwne uczucie, znowu dokądś się spóźniać.' },
      { type: 'antykythera', in: 'Ostatni eksponat. Potem zamykam kolekcję i otwieram okna.', out: 'Pokazuje zaćmienie w przyszłym roku. Pierwszy raz od dawna mam coś w kalendarzu.' },
    ],
  },
  {
    id: 'studentka', name: 'Iga', hint: 'Bierze technikę i neony, ale liczy każdy grosz', base: .86, pat: -0.02, haggle: .45, stay: .9,
    bonus: (i, d) => d.cat === 'technika' || d.cat === 'cyber' ? .16 : 0,
    lines: ['Działa? Serio działa? Dobra, w tym miesiącu nie jem.', 'Mam tyle, ile mam. Reszta poszła na czynsz.', 'Współlokatorka mnie zabije. Biorę.', 'Nie patrz tak. To inwestycja.'],
    jobs: ['Zapłacę po wypłacie. Żartuję. Mam przy sobie.', 'Znalazłam przy śmietniku. Szkoda mi się zrobiło.'],
    story: [
      { type: 'toster', in: 'Toster z wynajmowanej kawalerki. Właściciel chce mi go potrącić z kaucji, a ja nie mam z czego.', out: 'Działa. Kaucja uratowana. Przynajmniej w tym miesiącu.' },
      { type: 'dron', in: 'Dorabiam na kurierce. Spadł mi na rondzie, a firma każe płacić za sprzęt. Nikt nie musi wiedzieć.', out: 'W pamięci został ostatni kurs. Adres znam aż za dobrze. To mój stary dom.' },
      { type: 'aparat', in: 'Był w kartonie po ojcu. Nigdy nie mówił, że robi zdjęcia.', out: 'Wywołałam film. Na każdej klatce ten sam peron, co roku w moje urodziny.' },
      { type: 'holo', in: 'Matka nagrała mi coś, zanim wyjechała. Dziesięć lat bałam się to odtworzyć.', out: 'Trzy minuty. Przez dwie się śmieje, bo nie umie trafić w przycisk. Dzięki.' },
    ],
  },
  {
    id: 'lowca', name: 'Handlarz', hint: 'Zaczyna nisko, ale daje się namówić na więcej', base: .8, pat: 0, haggle: .75, stay: .8, extra: .08,
    bonus: () => 0,
    lines: ['Gotówka, bez papierów, bez pamięci.', 'Za rogiem dają połowę. Za rogiem też oszukują.', 'Widziałem lepsze. Dziś w nocy nie widziałem.', 'Nie targuj się ze mną. No dobra, trochę.'],
    jobs: ['Zrób, żeby chodziło. Skąd to mam, to inna rozmowa.', 'Mam na to kupca. Kupiec nie lubi czekać.'],
    story: [
      { type: 'mlynek', in: 'Nie moje. Znajomego. Znajomy też nie wie, czyje.', out: 'Mieli jak złoto. Znajomy się wzruszy. Albo znajdę innego znajomego.' },
      { type: 'wentylator', in: 'Z biura komornika. Komornik zmienił branżę na bardziej siedzącą.', out: 'Dmucha, aż miło. Ostatni raz tak wiało, jak wynosili mi meble.' },
      { type: 'radio', in: 'Syn go rozkręcił, jak miał osiem lat. Teraz ma dwadzieścia osiem i nie odbiera telefonu.', out: 'Gra. Wyślę mu nagranie, bez słowa. Uparty jest. Po mnie.' },
      { type: 'samochodzik', in: 'Obiecałem mu taki na dziewiąte urodziny. Wypadło mi wtedy pół roku w innym mieście. Za kratami.', out: 'Przyjeżdża w sobotę. Pierwszy raz od lat sprzątam.' },
    ],
  },
  {
    id: 'babcia', name: 'Pani Zofia', hint: 'Szuka rzeczy do domu, najlepiej w starym kolorze', base: .93, pat: 0.1, haggle: .5, stay: .95,
    bonus: (i, d) => (d.cat === 'kuchnia' || d.cat === 'dom' ? .12 : 0) + (i.color == null ? .05 : 0),
    lines: ['Mieliśmy taki sam. Zabrali go razem z resztą.', 'W moim wieku kupuje się rzeczy, które przeżyją.', 'Ładne. A ładnych rzeczy nie zostawia się na widoku.', 'Proszę dobrze zapakować. Mam ciekawskich sąsiadów.'],
    jobs: ['Za moich czasów naprawiało się rzeczy. Ludzi też próbowaliśmy.', 'Sama bym to zrobiła, ale ręce już nie te. Oko nadal tak.'],
    story: [
      { type: 'waga', in: 'Trzydzieści lat ważyłam na niej kawę spod lady. Milicja ani razu nie spytała, skąd taka dokładna.', out: 'Co do grama. I proszę nie pytać, co będę na niej ważyć teraz.' },
      { type: 'lampa', in: 'Mąż stawiał ją w oknie, gdy droga była czysta. Zgasła tej nocy, kiedy nie wrócił.', out: 'Postawię ją w oknie. Nie po to, żeby wrócił. Niech widać, że ja zostałam.' },
      { type: 'maszyna', in: 'Pisałam na niej ulotki. Litera „R” skakała i właśnie po tym nas znaleźli.', out: '„R” już nie skacze. Szkoda, że dopiero teraz.' },
      { type: 'pozytywka', in: 'Dostałam ją od człowieka, który na nas doniósł. Czterdzieści lat nie mogłam jej ani naprawić, ani wyrzucić.', out: 'Ładna melodia. Teraz mogę ją oddać komuś, kto nie zna słów.' },
    ],
  },
  {
    id: 'dekorator', name: 'Scenograf', hint: 'Dopłaca za świeżo pomalowane rzeczy', base: .93, pat: -0.1, haggle: .45, stay: .7,
    bonus: i => i.color != null ? .16 : 0,
    lines: ['Ten kolor kłamie w dokładnie właściwy sposób.', 'Z trzeciego rzędu będzie wyglądać jak prawda.', 'W drugim akcie ktoś tym rzuci. Dlatego płacę teraz.', 'Budżet mamy żaden. Biorę.'],
    jobs: ['Premiera w piątek. Jak zwykle nic nie działa, łącznie z reżyserem.', 'Musi wyglądać na zniszczone i działać za każdym razem.'],
    story: [
      { type: 'budzik', in: 'Ma zadzwonić w trzecim akcie, kiedy na scenie nikt już nie żyje. Musi być głośny.', out: 'Reżyser podskoczył. Krytycy też podskoczą.' },
      { type: 'holo', in: 'Robimy „Hamleta” bez ojca. Aktor odszedł do reklamy pasty do zębów. Zostaje hologram.', out: 'Duch wreszcie mówi na temat. Najlepsza rola sezonu.' },
      { type: 'maszyna', in: 'Miasto oddaje nasz teatr pod biura. Chcę napisać list, którego nie da się skasować.', out: 'Dziewięć stron. Ratusz odpisał jednym zdaniem. Ale odpisał.' },
      { type: 'pozytywka', in: 'Ostatni spektakl. Zamiast oklasków kurtyna, ciemność i tylko to.', out: 'Siedzieli jeszcze jedenaście minut po melodii. Biur nie będzie. Na razie.' },
    ],
  },
  {
    id: 'zero', name: 'Zero', hint: 'Przepłaca za neony i rzadkie okazy, nie lubi się targować', base: .97, pat: 0.06, haggle: .25, stay: .6,
    bonus: (i, d) => (d.cat === 'cyber' ? .14 : 0) + (i.rare ? .12 : 0),
    lines: ['Skan czysty. Biorę.', 'Nie pytaj, do czego. Nie zapytam, skąd.', 'Cena bez znaczenia. Czas ma znaczenie.', 'Lubię rzeczy, które ktoś otwierał rękami.'],
    jobs: ['Serwis pyta o numer seryjny. Ty nie pytasz.', 'Otwórz, napraw, zapomnij.'],
    story: [
      { type: 'reka', in: 'Moja. Lewa. Od wtorku zaciska się, kiedy kłamię. W mojej pracy to kłopot.', out: 'Puściło. Powiem, że jestem pod wrażeniem, i zobaczymy, czy się zaciśnie.' },
      { type: 'dron', in: 'Śledził mnie sześć dni. Chcę wiedzieć, dla kogo. Do tego musi latać.', out: 'Poleciał prosto do domu. Wystarczyło pójść za nim.' },
      { type: 'antykythera', in: 'Podobno to najstarsza maszyna, która liczy. Chcę posłuchać, jak to robi.', out: 'Dwa tysiące lat i ani jednej aktualizacji. Zazdroszczę.' },
      { type: 'zegarek', in: 'Jedyna rzecz, jaką mam sprzed operacji. Nie pamiętam, od kogo.', out: 'Pod kopertą jest napis: „Wróć przed zmrokiem”. Chyba mam spóźnienie.' },
    ],
  },
];
export const customerById = Object.fromEntries(CUSTOMERS.map(c => [c.id, c]));
export const JOB_DONE = ['Działa. Dobra robota.', 'Uczciwie. Wrócę, jak znowu coś padnie.', 'Szybciej niż u zegarmistrza. I lepiej.', 'Dobrze wiedzieć, że ktoś tu jeszcze umie.'];
export const ORDER_LINES = ['Ma być dokładnie to. Drugi raz nie wyślę kartki.', 'Zostaw na ladzie po zmroku. Koperta będzie pod wycieraczką.', 'Kiedyś taki stał u mnie w domu. Przepadł w zakładzie.', 'Prezent dla kogoś, kto ma już wszystko oprócz tego.', 'Kolor ma się zgadzać. Reszta mnie nie interesuje.'];
