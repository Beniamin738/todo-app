// Typy klientów. base – ile płacą względem wyceny, haggle – szansa udanego targowania,
// stay – szansa, że po nieudanym targowaniu zostaną przy swojej ofercie.
// bonus(inst, item) – dodatek do ceny, gdy przedmiot trafia w gust.
export const CUSTOMERS = [
  {
    id: 'kolekcjoner', name: 'Kolekcjoner', hint: 'Dopłaca za starożytności, skarby i 3 gwiazdki',
    base: .94, haggle: .5, stay: .75, look: { skin: '#f0c9a4', hair: '#d9d5cd', style: 'elegant', coat: '#5b3a4e', extra: 'monokl' },
    bonus: (i, d) => (d.cat === 'skarby' || d.cat === 'antyk' ? .12 : 0) + (i.rare ? .15 : 0) + (i.stars === 3 ? .06 : 0),
    lines: ['Cóż za egzemplarz! Proszę mi go nie owijać, popatrzę po drodze.', 'Mam w domu puste miejsce na półce. Dokładnie w tym rozmiarze.', 'Takiego wykończenia nie widuje się co dzień.'],
  },
  {
    id: 'studentka', name: 'Studentka', hint: 'Szuka techniki i neonów, ale liczy każdy grosz',
    base: .86, haggle: .45, stay: .9, look: { skin: '#e2a878', hair: '#7a2f24', style: 'kok', coat: '#e0a02f', extra: 'plecak' },
    bonus: (i, d) => d.cat === 'technika' || d.cat === 'cyber' ? .16 : 0,
    lines: ['O rany, działa? Biorę do akademika!', 'Mam tyle, ile mam, ale bardzo mi się podoba.', 'Współlokatorka mnie zabije. Biorę.'],
  },
  {
    id: 'lowca', name: 'Łowca okazji', hint: 'Zaczyna nisko, ale łatwo go namówić na więcej',
    base: .8, haggle: .75, stay: .8, extra: .08, look: { skin: '#f3d2b3', hair: '#4a3426', style: 'czapka', coat: '#3f6f8f', extra: 'wasy' },
    bonus: () => 0,
    lines: ['Widziałem taniej, ale niech będzie moja strata.', 'Gotówka od ręki. To chyba uczciwie?', 'Na targu dałbym połowę. No dobrze, trochę więcej.'],
  },
  {
    id: 'babcia', name: 'Pani Zofia', hint: 'Kocha rzeczy do domu, najlepiej w starym kolorze',
    base: .93, haggle: .5, stay: .95, look: { skin: '#f4d3bb', hair: '#eceaf0', style: 'babcia', coat: '#7c9a78', extra: 'okulary' },
    bonus: (i, d) => (d.cat === 'kuchnia' || d.cat === 'dom' ? .12 : 0) + (i.color == null ? .05 : 0),
    lines: ['Taki sam stał u mojej mamy! Aż się łezka kręci.', 'Kochanie, jak to się pięknie błyszczy!', 'Wnuczek się ucieszy. A jak nie, to zatrzymam.'],
  },
  {
    id: 'dekorator', name: 'Dekorator wnętrz', hint: 'Dopłaca za świeżo pomalowane rzeczy',
    base: .93, haggle: .45, stay: .7, look: { skin: '#8d5a3b', hair: '#231a17', style: 'fala', coat: '#cf5f4a', extra: 'szalik' },
    bonus: i => i.color != null ? .16 : 0,
    lines: ['Ten kolor! Widzę go przy oknie, w popołudniowym słońcu.', 'Klient chciał „coś z duszą”. Właśnie to znalazłem.', 'Idealny akcent do salonu.'],
  },
];
export const customerById = Object.fromEntries(CUSTOMERS.map(c => [c.id, c]));

export const ORDER_LINES = [
  'Szukam czegoś na prezent. To musi być dokładnie to.',
  'Miałem taki w dzieciństwie. Pomożesz mi go odzyskać?',
  'Urządzam kawiarnię i brakuje mi tylko jednego drobiazgu.',
  'Obiecałam to siostrze na urodziny. Zapłacę więcej!',
  'Scenografia do przedstawienia gotowa, prawie. Ratuj!',
];
