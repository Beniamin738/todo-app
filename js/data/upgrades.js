// Ulepszenia. costs[i] to cena przejścia z poziomu i na i+1.
export const TOOLS = [
  { id: 'wash', name: 'Gąbka', levels: ['Zwykła gąbka', 'Gruba gąbka', 'Szczotka z pianą', 'Myjka parowa'], costs: [60, 260, 720] },
  { id: 'rust', name: 'Odrdzewiacz', levels: ['Ocet z kuchni', 'Zwykły odrdzewiacz', 'Mocny odrdzewiacz', 'Odrdzewiacz z laboratorium'], costs: [60, 260, 720] },
  { id: 'strip', name: 'Opalarka', levels: ['Stara suszarka', 'Prosta opalarka', 'Szeroka dysza', 'Opalarka z nadmuchem'], costs: [80, 300, 760] },
  { id: 'repair', name: 'Wkrętaki i klucze', levels: ['Wkrętak po dziadku', 'Klucz z grzechotką', 'Wkrętarka', 'Zestaw mechanika'], costs: [80, 300, 760] },
  { id: 'paint', name: 'Pistolet', levels: ['Pistolet z targu', 'Równa dysza', 'Większy zbiornik', 'Pistolet lakierniczy'], costs: [80, 300, 760] },
  { id: 'polish', name: 'Precyzja', levels: ['Gołe oko', 'Okulary', 'Lupa na głowę', 'Pewna ręka mistrza'], costs: [60, 260, 720] },
];
// size – mnożnik szerokości narzędzia, power – ile schodzi za jednym pociągnięciem
export const LEVELS = [{ size: 1, power: 1 }, { size: 1.28, power: 1.35 }, { size: 1.55, power: 1.8 }, { size: 1.9, power: 2.5 }];

export const SHELF = { name: 'Dodatkowa półka', start: 2, costs: [70, 160, 300, 560, 900, 1400] };
export const PAINTS = { name: 'Paleta farb', start: 5, step: 2, costs: [110, 420, 950] };
export const DECOR = [
  { id: 'roslina', name: 'Paprotka', text: 'Robi się zieleniej', cost: 90 },
  { id: 'makatka', name: 'Pleciona makatka', text: 'Ściana od razu cieplejsza', cost: 200 },
  { id: 'lampki', name: 'Sznur lampek', text: 'Wieczorny nastrój przez cały dzień', cost: 380 },
  { id: 'plakat', name: 'Stary plakat', text: 'Balon nad miastem, rok 1934', cost: 650 },
  { id: 'gramofon', name: 'Gramofon', text: 'Trzeszczy tak, jak trzeba', cost: 1000 },
  { id: 'kot', name: 'Kot Śrubek', text: 'Nic nie robi i robi to świetnie', cost: 1600 },
];
export const DECOR_BONUS = .02; // każda ozdoba podnosi oferty klientów o 2%
