// Ulepszenia. costs[i] to cena przejścia z poziomu i na i+1.
export const TOOLS = [
  { id: 'wash', name: 'Gąbka', levels: ['Zwykła gąbka', 'Gruba gąbka', 'Szczotka z pianą', 'Myjka parowa'], costs: [60, 280, 950] },
  { id: 'rust', name: 'Szczotka do rdzy', levels: ['Druciak', 'Szczotka mosiężna', 'Klocek szlifierski', 'Szlifierka'], costs: [60, 280, 950] },
  { id: 'strip', name: 'Skrobak', levels: ['Stary skrobak', 'Ostry skrobak', 'Szeroki skrobak', 'Opalarka'], costs: [80, 320, 1000] },
  { id: 'repair', name: 'Skrzynka majstra', levels: ['Pudełko po butach', 'Skrzynka z klejem', 'Dobra skrzynka', 'Zestaw zegarmistrza'], costs: [80, 320, 1000] },
  { id: 'paint', name: 'Pędzel', levels: ['Mały pędzel', 'Szeroki pędzel', 'Wałek', 'Pistolet lakierniczy'], costs: [80, 320, 1000] },
  { id: 'polish', name: 'Ściereczka', levels: ['Bawełniana szmatka', 'Irchowa ściereczka', 'Filc z woskiem', 'Polerka'], costs: [60, 280, 950] },
];
// size – mnożnik szerokości narzędzia, power – ile schodzi za jednym pociągnięciem
export const LEVELS = [{ size: 1, power: 1 }, { size: 1.28, power: 1.35 }, { size: 1.55, power: 1.8 }, { size: 1.9, power: 2.5 }];

export const SHELF = { name: 'Dodatkowa półka', start: 2, costs: [80, 180, 350, 700, 1200, 1900] };
export const PAINTS = { name: 'Paleta farb', start: 5, step: 2, costs: [120, 500, 1200] };
export const DECOR = [
  { id: 'roslina', name: 'Paprotka', text: 'Robi się zieleniej', cost: 90 },
  { id: 'makatka', name: 'Pleciona makatka', text: 'Ściana od razu cieplejsza', cost: 200 },
  { id: 'lampki', name: 'Sznur lampek', text: 'Wieczorny nastrój przez cały dzień', cost: 420 },
  { id: 'plakat', name: 'Stary plakat', text: 'Balon nad miastem, rok 1934', cost: 800 },
  { id: 'gramofon', name: 'Gramofon', text: 'Trzeszczy tak, jak trzeba', cost: 1400 },
  { id: 'kot', name: 'Kot Śrubek', text: 'Nic nie robi i robi to świetnie', cost: 2400 },
];
export const DECOR_BONUS = .02; // każda ozdoba podnosi oferty klientów o 2%
