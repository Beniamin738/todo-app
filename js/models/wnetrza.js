// Mechanizmy wewnątrz przedmiotów. Współrzędne [u, v, n] patrząc na otwarty przedmiot:
// u w prawo, v w górę, n ku patrzącemu. Kąty kół policzono tak, żeby osie się nie przecinały (sprawdza to tests/mesh.mjs).
import { lathe, cyl, ring, cup, dome, sph, tor, tube, rod, coil, spiral, box, extr, merge, around, H, AX, AZ } from '../kit.js';
import '../mech.js';
const grid = (n, f) => [...Array(n)].map((_, i) => f(i));
const SRC = {}; // część bez "from" jest źródłem napędu
export const valve = (k, id, name, uvn, o) => k.plug(id, name, uvn, o, () => { k.m(cyl(.13, .14), 'black', [0, .05, 0]); k.m(lathe([[.1, .1], [.15, .2], [.15, .46], [.08, .6], [0, .63]]), 'glass'); k.m(cyl(.07, .28), 'steel', [0, .3, 0]); k.m(tor(.05, .014), 'glow', [0, .48, 0], AZ); k.m(cyl(.03, .36), 'glow', [0, .32, 0]); for (let i = 0; i < 4; i++) k.m(cyl(.014, .1), 'steel', [.07 * Math.cos(i * H), -.05, .07 * Math.sin(i * H)]); });
export const cap = (k, id, name, uvn, mat, o) => k.plug(id, name, uvn, o, () => { k.m(cyl(.14, .5), mat); k.m(ring(.15, .1, .05), 'steel', [0, .24, 0]); k.m(box(.05, .44, .02, .006, 1), 'white', [0, 0, .135]); for (const x of [-.06, .06]) k.m(cyl(.016, .16), 'steel', [x, -.32, 0]); });
export const dial = (k, id, name, uvn, R, o, extra) => k.mp(id, name, 'dial', uvn, { R, turn: 1, ...o }, () => { k.m(cyl(R, .08), 'steel', [0, 0, 0], AZ); k.m(around(box(.02, .08, .03, .006, 1), 18, R), 'steel', [0, 0, 0], AZ, 18); k.m(cyl(R * .72, .05), 'cream', [0, 0, .05], AZ); k.m(box(.03, R * .62, .03, .01, 1), 'red', [0, R * .3, .085]); k.m(cyl(.04, .12), 'brass', [0, 0, .06], AZ); extra?.(); });
export const rack = (k, id, name, [u, v], len, side, v0, m, o) => k.mp(id, name, 'comb', [u, v, 0], { R: .3, ...o }, () => { const p = Math.PI * m; k.m(box(.09, len, .06, .015, .4), 'steel', [side * -.055, 0, 0]); const n = Math.floor(len / p), t = []; for (let i = -n; i <= n; i++) { const y = v0 - v + i * p; if (Math.abs(y) < len / 2 - .03) t.push(extr([[0, -p * .3], [side * m * 1.7, -p * .14], [side * m * 1.7, p * .14], [0, p * .3]], .055, { bevel: .006, fine: false }).translate(side * -.012 - side * m * .85, y, 0)); } k.m(merge(t), 'steel', [0, 0, 0], [0, 0, 0], t.length); });
export const lever = (k, id, name, uvn, pts, o) => k.mp(id, name, 'shaft', uvn, { R: .25, swing: { axis: 'z', amp: .22, f: 3 }, ...o }, () => { k.m(tube(pts, .035), 'steel'); k.m(cyl(.075, .1), 'brass', [0, 0, 0], AZ); k.m(sph(.065), 'brass', pts.at(-1)); });
const spool = (k, id, name, uvn, o) => k.mp(id, name, 'shaft', uvn, { R: .28, spin: { axis: 'z', rate: .8 }, ...o }, () => { k.m(cyl(.23, .12), 'black', [0, 0, 0], AZ); for (const z of [-.08, .08]) k.m(ring(.28, .05, .025), 'steel', [0, 0, z], AZ); k.m(cyl(.04, .28), 'brass', [0, 0, .02], AZ); for (let i = 0; i < 5; i++) k.m(cyl(.03, .03), 'black', [.16 * Math.cos(i * 1.257), .16 * Math.sin(i * 1.257), .1], AZ); });
export const winding = (k, n, R, r) => { for (let i = 0; i < n; i++) { const a = i / n * 2 * Math.PI; k.m(coil(r, r * .28, r * 2, 5), 'copper', [R * Math.cos(a), R * Math.sin(a), 0], [H, 0, a]); k.m(cyl(r * .6, r * 2.3), 'iron', [R * Math.cos(a), R * Math.sin(a), 0], AZ); } };

export const INSIDE = {
  mlynek(k) {
    k.frame('top', [0, -.36, 0], { m: .0494 });
    k.base('spod', () => { k.m(box(1.9, 1.9, .05, .02, .4), 'steel', [0, 0, -.06]); for (const x of [-.82, .82]) for (const y of [-.82, .82]) k.m(cyl(.05, .05), 'brass', [x, y, -.02], AZ); });
    k.wheel('wal', 'Wał główny', { at: [0, 0], big: [18, 0], does: 'Odbiera obrót korby i rozdziela napęd', len: 1 });
    k.mp('zarno', 'Żarna', 'shaft', [0, 0, .28], { from: 'wal', R: .3, lid: 1, over: ['wal'], spin: { axis: 'z', rate: 1 }, can: ['dry', 'bent', 'dust'], does: 'Rozcierają ziarna na proszek' }, () => { k.m(cyl(.3, .24, .16), 'iron', [0, 0, 0], AZ); k.m(around(box(.06, .22, .08, .02, 1), 14, .26), 'steel', [0, 0, 0], AZ, 14); k.m(ring(.16, .07, .08), 'brass', [0, 0, .14], AZ); k.m(cyl(.06, .9), 'steel', [0, 0, .5], AZ); });
    k.wheel('posr', 'Koło pośrednie', { mesh: ['wal', 5.6], big: [14, 1], pin: [10, 0], does: 'Przyspiesza obrót dla podajnika' });
    k.wheel('slimak', 'Podajnik ziaren', { mesh: ['posr', 1.34], pin: [9, 1], does: 'Podsypuje ziarna pod żarna', deco: z => k.m(coil(.11, .025, .2, 3), 'brass', [0, 0, z + .1], AZ) });
    k.spring('docisk', 'Sprężyna docisku', [-.62, .52, .12], .14, .5, 6, { from: 'zarno', does: 'Dociska żarna do siebie' });
    dial(k, 'regul', 'Regulator grubości', [-.6, -.52, .03], .27, { from: 'docisk', does: 'Ustawia, jak drobna będzie kawa' });
    lever(k, 'zapadka', 'Zapadka korby', [-.12, .74, .02], [[0, 0, 0], [.14, -.06, 0], [.2, -.22, 0]], { from: 'wal', does: 'Nie pozwala korbie się cofnąć' });
  },
  waga(k) {
    k.frame('back', [0, -.6, .06], { m: .036, ls: .09 });
    k.base('rama', () => { k.m(box(1.96, 1.76, .05, .02, .4), 'steel', [0, 0, -.08]); for (const x of [-.86, .86]) for (const y of [-.74, .74]) k.m(cyl(.05, .1), 'brass', [x, y, -.02], AZ); });
    k.mp('belka', 'Belka nośna', 'shaft', [-.2, .74, .14], { ...SRC, R: .5, slide: [0, -.12, 0], does: 'Przenosi ciężar z misy na sprężyny' }, () => { k.m(box(1.2, .12, .1, .03, .4), 'iron'); k.m(cyl(.07, .26), 'steel', [.2, .12, 0]); for (const x of [-.42, -.08, .4]) k.m(cyl(.05, .16), 'brass', [x, 0, 0], AZ); });
    k.spring('s1', 'Sprężyna lewa', [-.62, .22, .14], .12, .78, 9, { from: 'belka', does: 'Rozciąga się pod ciężarem, tyle samo za każdym razem' });
    k.spring('s2', 'Sprężyna środkowa', [-.28, .22, .14], .12, .78, 9, { from: 'belka', does: 'Rozciąga się razem z lewą i dzieli z nią ciężar' });
    rack(k, 'listwa', 'Listwa zębata', [.294, .1], 1.1, -1, .25, .036, { from: ['s1', 's2'], slide: [0, -.216, 0], does: 'Zamienia ruch w dół na obrót koła' });
    k.wheel('zebnik', 'Koło przełożenia', { at: [.51, .25], big: [24, 1], pin: [12, 0], from: 'listwa', does: 'Powiększa mały ruch listwy' });
    k.wheel('wskaz', 'Oś wskazówki', { mesh: ['zebnik', 3.77], pin: [9, 1], does: 'Obraca wskazówkę na tarczy' });
    k.pipe('tlumik', 'Tłumik olejowy', [[-.8, -.5, .1], [-.42, -.5, .1], [-.05, -.5, .1]], .09, { from: 'belka', does: 'Uspokaja drgania wskazówki' });
    dial(k, 'zero', 'Regulator zera', [.58, -.52, .03], .24, { from: 'wskaz', does: 'Ustawia wskazówkę na zero, gdy misa jest pusta' });
  },
  toster(k) {
    k.frame('back', [0, -.15, -.36], { m: .0462, ls: .085 });
    k.base('plyta', () => { k.m(box(2.2, 1.8, .04, .015, .4), 'steel', [0, 0, -.06]); for (let i = 0; i < 6; i++) k.m(box(.12, .03, .02, .006, 1), 'black', [-.75 + i * .3, .84, -.03]); });
    k.wires('przew', 'Przewody zasilania', [[[.21, .78, .05], [-.21, .44, .05], 'czerwony'], [[.21, .6, .05], [-.21, .8, .05], 'niebieski'], [[.21, .42, .05], [-.21, .62, .05], 'żółty']], { ...SRC, does: 'Doprowadzają prąd z gniazdka' });
    k.plug('bezp', 'Bezpiecznik', [.6, .03, .05], { from: 'przew', R: .22, does: 'Przepala się pierwszy i chroni resztę' }, () => { k.m(cyl(.055, .3), 'glass', [0, 0, 0], AX); k.m(cyl(.01, .3), 'glow', [0, 0, 0], AX); for (const x of [-.17, .17]) k.m(cyl(.065, .1), 'chrome', [x, 0, 0], AX); });
    dial(k, 'termo', 'Termostat', [-.9, -.7, .04], .15, { from: 'bezp', does: 'Pilnuje temperatury grzania' });
    for (const [id, u, n] of [['g1', .6, 'Lewa grzałka'], ['g2', -.6, 'Prawa grzałka']]) k.mp(id, n, 'coil', [u, .46, .03], { from: 'termo', R: .35, does: 'Rozgrzewa się i opieka chleb', joints: [[-.3, -.2, .06], [.3, -.1, .06], [-.3, 0, .06], [.3, .12, .06], [-.3, .22, .06]] }, () => { k.m(box(.72, .64, .035, .012, .4), 'ceramic'); k.m(tube(grid(12, i => [i % 2 ? .3 : -.3, -.26 + i * .047, .035]), .015), 'glow', [0, 0, 0], [0, 0, 0], 6); for (const y of [-.31, .31]) k.m(box(.76, .05, .07, .015, .5), 'steel', [0, y, 0]); });
    k.barrel('timer', 'Sprężyna czasomierza', { at: [.49, -.42], big: [14, 0], does: 'Odmierza czas pieczenia, gdy wciśniesz dźwignię' });
    k.wheel('kolo2', 'Koło czasomierza', { mesh: ['timer', 3.15], big: [14, 1], pin: [8, 0], does: 'Zwalnia sprężynę do równego tempa' });
    k.wheel('krzywka', 'Krzywka zwalniająca', { mesh: ['kolo2', 2.94], big: [12, 2], pin: [8, 1], mat: 'copper', does: 'Po obrocie trąca zapadkę' });
    lever(k, 'zapadka', 'Zapadka', [-.93, -.16, .1], [[0, 0, 0], [.1, .1, 0], [.05, .24, 0]], { from: 'krzywka', does: 'Trzyma grzanki na dole, póki nie minie czas' });
    k.spring('wyrzut', 'Sprężyna wyrzutnika', [0, .4, .06], .075, .74, 10, { from: 'zapadka', does: 'Wyrzuca gotowe grzanki' });
    for (const [id, z] of [['grzanka1', -.215], ['grzanka2', .36]]) k.part(id, { at: [0, 0, z], peek: 1 }, () => { k.m(box(1.5, 1.4, .13, .06, .3), 'bread'); });
  },
  lampa(k) {
    k.frame('top', [0, -.93, 0], { m: .05, ls: .09 });
    k.base('dno', () => { k.m(cyl(.86, .05), 'brass', [0, 0, -.07], AZ); });
    k.wheel('pokr', 'Oś pokrętła', { at: [.43, 0], big: [12, 0], ...SRC, does: 'Przenosi obrót pokrętła do środka' });
    k.wheel('posr', 'Koło pośrednie', { mesh: ['pokr', 3.45], big: [14, 1], pin: [9, 0], does: 'Zwalnia ruch, żeby knot dało się ustawić dokładnie' });
    k.wheel('winda', 'Zębnik windy knota', { mesh: ['posr', 1.91], pin: [10, 1], does: 'Podnosi i opuszcza knot' });
    k.pipe('paliwo', 'Rurka paliwa', [[.52, -.42, .03], [.12, -.66, .05], [-.36, -.58, .03]], .045, { ...SRC, does: 'Prowadzi naftę ze zbiornika' });
    k.mp('dysza', 'Dysza', 'shaft', [-.52, -.48, .06], { from: 'paliwo', R: .16, can: ['dust'], does: 'Rozpyla naftę na drobną mgiełkę' }, () => { k.m(cyl(.14, .14), 'brass', [0, 0, 0], AZ); k.m(cyl(.05, .24), 'copper', [0, 0, .12], AZ); k.m(around(sph(.03), 6, .1), 'steel', [0, 0, .08], AZ, 6); });
    dial(k, 'powietrze', 'Przesłona powietrza', [-.62, .02, .02], .16, { from: 'dysza', does: 'Dobiera ilość powietrza do płomienia' });
    k.spring('iskra', 'Sprężyna iskrownika', [.5, .5, .05], .075, .34, 5, { ...SRC, axis: 'x', does: 'Naciąga krzesiwo' });
    k.mp('krzesiwo', 'Krzesiwo', 'gear', [.1, .66, .06], { from: 'iskra', R: .16, can: ['bent', 'bits'], spin: { axis: 'z', rate: 3 }, does: 'Sypie iskry i zapala naftę' }, () => { k.m(cyl(.13, .07), 'iron', [0, 0, 0], AZ); k.m(around(box(.02, .07, .03, .005, 1), 20, .13), 'steel', [0, 0, 0], AZ, 20); k.m(cyl(.03, .2), 'brass', [0, 0, 0], AZ); });
    k.plug('knot', 'Knot', [0, .02, .42], { from: ['winda', 'powietrze', 'krzesiwo'], R: .26, peek: 1, lid: 1, over: ['posr'], does: 'Nasiąka naftą i trzyma płomień' }, () => { k.m(box(.3, .07, .5, .03, .2), 'white', [0, 0, .04]); k.m(box(.36, .16, .2, .04, .5), 'brass', [0, 0, -.12]); });
    k.part('plomien', { at: [0, -.15, 0], in: 1, peek: 1, ghost: 1 }, () => { k.m(lathe([[0, -.12], [.1, -.02], [.13, .12], [.07, .32], [0, .48]]), 'glow'); });
  },
  wentylator(k) {
    k.frame('back', [0, .15, -.2], { m: .0306, ls: .09 });
    k.base('stojan', () => { k.m(cyl(.77, .05), 'iron', [0, 0, -.03], AZ); });
    k.wires('przew', 'Przewody silnika', [[[.68, -.02, .03], [.12, .68, .08], 'czerwony'], [[.52, -.46, .03], [.56, .42, .08], 'niebieski']], { ...SRC, does: 'Prowadzą prąd z przełącznika' });
    k.plug('kond', 'Kondensator rozruchowy', [-.56, .3, .2], { from: 'przew', R: .2, does: 'Daje silnikowi mocnego kopa na start' }, () => { k.m(cyl(.1, .3), 'blue'); k.m(ring(.11, .06, .04), 'steel', [0, .14, 0]); for (const x of [-.04, .04]) k.m(cyl(.014, .1), 'steel', [x, .19, 0]); });
    k.mp('uzw', 'Uzwojenie stojana', 'coil', [0, 0, .06], { from: 'kond', R: .5, joints: [[-.44, -.1, .08], [-.3, .3, .08], [.05, .45, .08], [.35, .28, .08], [.45, -.05, .08]], does: 'Wytwarza wirujące pole magnetyczne' }, () => winding(k, 8, .44, .075));
    k.wheel('wirnik', 'Wirnik', { at: [0, 0], pin: [9, 2], kind: 'motor', from: 'uzw', rate: 6, does: 'Goni pole magnetyczne i kręci śmigłem', can: ['dry', 'dust'], deco: () => { k.m(cyl(.27, .16), 'steel', [0, 0, .05], AZ); for (let i = 0; i < 10; i++) k.m(box(.04, .03, .17, .008, 1), 'copper', [.265 * Math.cos(i * .628), .265 * Math.sin(i * .628), .05], [0, 0, i * .628]); } });
    k.wheel('redu', 'Reduktor obrotu', { mesh: ['wirnik', 4.63], big: [20, 2], pin: [8, 3], does: 'Zamienia szybkie obroty na powolny ruch głowicy' });
    k.wheel('mimo', 'Mimośród', { mesh: ['redu', 2.59], big: [20, 3], mat: 'steel', spokes: 3, does: 'Zamienia obrót na ruch w lewo i w prawo' });
    lever(k, 'ciegno', 'Cięgno obrotu', [-.4, -.22, .36], [[0, 0, 0], [.02, -.2, 0], [.2, -.42, 0]], { from: 'mimo', lid: 1, over: ['mimo'], does: 'Skręca głowicę wentylatora' });
    k.mp('lozysko', 'Łożysko', 'shaft', [0, 0, .27], { from: 'wirnik', R: .15, spin: { axis: 'z', rate: 6 }, can: ['dry', 'dust'], does: 'Utrzymuje wał bez tarcia' }, () => { k.m(ring(.15, .11, .06), 'chrome', [0, 0, 0], AZ); k.m(around(sph(.024), 8, .085), 'steel', [0, 0, 0], AZ, 8); k.m(ring(.06, .03, .06), 'chrome', [0, 0, 0], AZ); });
  },
  budzik(k) {
    k.frame('back', [0, -.3, -.01], { m: .046, ls: .08 });
    k.base('plyta', () => { k.m(cyl(1.18, .05), 'iron', [0, 0, -.06], AZ); for (let i = 0; i < 4; i++) k.m(cyl(.05, .3), 'steel', [1.08 * Math.cos(i * H + .4), 1.08 * Math.sin(i * H + .4), .08], AZ); });
    k.barrel('beben', 'Bęben sprężyny chodu', { at: [.33, .41], big: [22, 0], rate: .5 });
    k.wheel('minut', 'Koło minutowe', { mesh: ['beben', 4.72], big: [20, 1], pin: [9, 0], does: 'Obraca się raz na godzinę i niesie dużą wskazówkę' });
    k.wheel('trzecie', 'Koło trzecie', { mesh: ['minut', 2.48], big: [16, 2], pin: [8, 1], does: 'Przyspiesza ruch dla wychwytu' });
    k.wheel('wych', 'Koło wychwytowe', { mesh: ['trzecie', 5.35], big: [12, 3], pin: [8, 2], mat: 'steel', spokes: 3, does: 'Oddaje energię balansowi małymi porcjami' });
    k.pallet('kotwica', 'Kotwica', [-.12, -.57, .24], [-.42, -.7], { from: 'wych', f: 6 });
    k.balance('balans', 'Balans', [-.46, -.72, .3], .28, { from: 'kotwica', f: 6 });
    k.bridge('mostek', 'Mostek chodu', [[.98, -.4], [.15, -.35], [-.98, -.38]], .36, ['wych', 'trzecie', 'kotwica'], { rub: [[.15, -.35]] });
    k.barrel('beben2', 'Sprężyna dzwonka', { at: [-.78, .1], big: [14, 0], does: 'Osobny zapas energii tylko na budzenie' });
    k.wheel('kdzw', 'Koło dzwonka', { mesh: ['beben2', 1.29], big: [10, 1], pin: [8, 0], mat: 'steel', does: 'Szarpie dźwignią młoteczka' });
    lever(k, 'dzw', 'Dźwignia młoteczka', [-.3, .9, .12], [[0, 0, 0], [-.18, -.06, 0], [-.3, -.18, 0]], { from: 'kdzw', does: 'Porusza młoteczkiem między dzwonkami' });
  },
  zegarek(k) {
    k.frame('back', [0, -.35, .04], { m: .0414, ls: .058 }); const th = .036;
    k.base('platyna', () => { k.m(cyl(1.32, .04), 'iron', [0, 0, -.045], AZ); });
    k.wheel('naciag', 'Koło naciągu', { at: [.14, -.3], big: [12, 0], th, ...SRC, mat: 'steel', does: 'Przenosi obrót koronki na sprężynę' });
    k.barrel('beben', 'Bęben sprężyny', { mesh: ['naciag', 3.15], big: [24, 0], th, does: 'Magazynuje energię na cały dzień' });
    k.wheel('srod', 'Koło środkowe', { mesh: ['beben', 1.23], big: [24, 1], pin: [9, 0], th, mat: 'gold', does: 'Niesie wskazówkę minutową' });
    k.wheel('trzecie', 'Koło trzecie', { mesh: ['srod', .59], big: [20, 2], pin: [8, 1], th, does: 'Przyspiesza ruch dla sekundnika' });
    k.wheel('sek', 'Koło sekundowe', { mesh: ['trzecie', 5.59], big: [18, 0], pin: [8, 2], th, mat: 'gold', does: 'Obraca sekundnik raz na minutę' });
    k.wheel('wych', 'Koło wychwytowe', { mesh: ['sek', 5.15], big: [13, 1], pin: [8, 0], th, mat: 'steel', spokes: 3, does: 'Oddaje energię balansowi, ząb po zębie' });
    k.pallet('kotwica', 'Kotwica z rubinami', [.58, -.56, .1], [.2, -.82], { from: 'wych' });
    k.balance('balans', 'Balans z włosem', [.06, -.86, .19], .34, { from: 'kotwica', f: 8 });
    k.bridge('mostek1', 'Mostek przekładni', [[-1.08, .58], [-.38, .34], [.17, .71], [.62, .33], [1.2, .3]], .2, ['srod', 'trzecie', 'sek', 'beben'], { rub: [[-.38, .34], [.17, .71], [.62, .33]], w: .13 });
    k.bridge('mostek2', 'Mostek balansu', [[.06, -.86], [-.62, -1.02]], .28, ['balans'], { rub: [[.06, -.86]], w: .13, one: 1 });
  },
  radio(k) {
    k.frame('back', [0, -.15, -.1], { m: .045 });
    k.base('chassis', () => { k.m(box(3.1, .12, .8, .03, .3), 'steel', [0, -.76, .1]); k.m(box(3.1, 1.6, .04, .015, .4), 'board', [0, .05, -.5]); for (const u of [.5, .1, -.3, -.72]) k.m(ring(.17, .1, .06), 'black', [u, -.67, .15]); });
    k.wires('siec', 'Przewody sieciowe', [[[1.45, .7, .1], [.88, .12, .22], 'czerwony'], [[1.05, .76, .1], [1.28, .12, .22], 'niebieski']], { ...SRC, does: 'Doprowadzają prąd z gniazdka' });
    k.mp('trafo', 'Transformator', 'coil', [1.08, -.32, .1], { from: 'siec', R: .35, joints: [[-.3, .3, .3], [-.12, .2, .3], [.05, .32, .3], [.3, .2, .3]], does: 'Podnosi napięcie dla lamp' }, () => { for (let i = 0; i < 6; i++) k.m(box(.07, .62, .5, .01, .4), 'iron', [-.25 + i * .1, 0, 0]); k.m(cyl(.24, .5), 'copper', [0, 0, .12], AX); k.m(box(.7, .06, .56, .02, .4), 'steel', [0, .33, 0]); });
    valve(k, 'prost', 'Lampa prostownika', [.5, -.62, .15], { from: 'trafo', does: 'Zamienia prąd zmienny na stały' });
    cap(k, 'filtr', 'Kondensator filtra', [.6, .52, .06], 'copper', { from: 'prost', does: 'Wygładza prąd, żeby radio nie buczało' });
    k.board('plytka', 'Płytka rozdzielcza', [.08, .52, -.05], .68, .56, { from: 'filtr', seed: 3, mat: 'board', chip: 0, does: 'Rozdziela zasilanie między lampy' });
    k.wheel('skalad', 'Koło strojenia', { at: [-.68, .4], big: [16, 0], ...SRC, does: 'Kręci się razem z gałką na froncie' });
    k.wheel('przek', 'Przekładnia strojenia', { mesh: ['skalad', 3.05], big: [14, 1], pin: [8, 0], does: 'Pozwala trafić w stację co do kreski' });
    k.mp('stroj', 'Kondensator obrotowy', 'dial', [-1.2, -.34, .16], { from: 'przek', turn: 1, R: .27, does: 'Wybiera jedną stację spośród wszystkich' }, () => { for (let i = 0; i < 5; i++) k.m(extr(s => { s.absarc(0, 0, .26, i % 2 ? Math.PI : 0, i % 2 ? Math.PI * 2 : Math.PI); }, .018, { bevel: .004, fine: false }), i % 2 ? 'steel' : 'brass', [0, 0, -.12 + i * .06]); k.m(cyl(.04, .44), 'steel', [0, 0, 0], AZ); });
    valve(k, 'miesz', 'Lampa mieszacza', [.1, -.62, .15], { from: ['plytka', 'stroj'], does: 'Wyławia sygnał wybranej stacji' });
    valve(k, 'detek', 'Lampa detektora', [-.3, -.62, .15], { from: 'miesz', does: 'Wydobywa dźwięk z fali radiowej' });
    valve(k, 'wyj', 'Lampa wyjściowa', [-.72, -.62, .15], { from: 'detek', does: 'Wzmacnia dźwięk dla głośnika' });
    k.mp('glosnikM', 'Głośnik', 'coil', [.72, .1, -.32], { from: 'wyj', R: .5, can: ['crack', 'dust'], joints: [[-.3, -.1, .3], [-.12, .12, .3], [.1, .05, .3], [.28, .2, .3]], does: 'Porusza powietrzem i gra' }, () => { k.m(lathe([[.2, -.05], [.6, -.28], [.64, -.28], [.64, -.23], [.58, -.23], [.18, 0]]), 'iron', [0, 0, 0], AZ); k.m(cyl(.3, .22), 'steel', [0, 0, .08], AZ); k.m(cyl(.18, .08), 'copper', [0, 0, .22], AZ); });
  },
  aparat(k) {
    k.frame('back', [0, -.2, .02], { m: .05, ls: .075 });
    k.base('komora', () => { k.m(box(3.1, 1.44, .04, .015, .4), 'black', [0, 0, -.24]); for (const x of [-1.5, 1.5]) for (const y of [-.64, .64]) k.m(cyl(.05, .2), 'brass', [x, y, -.12], AZ); });
    k.barrel('naciagS', 'Sprężyna naciągu', { at: [-1.12, .12], big: [14, 0], does: 'Napina się, gdy ruszasz dźwignią' });
    k.wheel('transp', 'Koło transportu filmu', { mesh: ['naciagS', .18], big: [14, 1], pin: [8, 0], does: 'Przesuwa film o jedną klatkę' });
    k.wheel('licz', 'Koło licznika zdjęć', { mesh: ['transp', 4.62], big: [10, 2], pin: [8, 1], mat: 'steel', does: 'Liczy zrobione zdjęcia' });
    k.mp('rolka', 'Rolka zębata', 'shaft', [-1.28, -.48, .04], { from: 'transp', R: .2, can: ['dry', 'bent'], spinY: 1, spin: { axis: 'x', rate: 2 }, does: 'Chwyta film za dziurki' }, () => { k.m(cyl(.09, .4), 'steel', [0, 0, 0], AX); for (const x of [-.13, .13]) k.m(around(box(.05, .035, .035, .008, 1), 9, .1), 'steel', [x, 0, 0], AX, 9); });
    lever(k, 'zaczep', 'Zapadka spustu', [-.42, .56, .1], [[0, 0, 0], [.2, .04, 0], [.36, -.06, 0]], { from: 'transp', does: 'Trzyma napiętą migawkę do chwili zdjęcia' });
    k.balance('czasy2', 'Regulator czasów', [.24, .38, .1], .2, { from: 'zaczep', f: 9, does: 'Odmierza ułamki sekundy' });
    k.mp('migawka', 'Lamelki migawki', 'comb', [.14, -.2, -.1], { from: 'czasy2', R: .4, does: 'Odsłaniają film na jedną chwilę' }, () => { for (let i = 0; i < 6; i++) k.m(box(1.0, .16, .018, .006, .5), i % 2 ? 'iron' : 'steel', [0, -.36 + i * .14, i * .012]); });
    k.plug('bateria', 'Bateria światłomierza', [1.32, -.5, .06], { ...SRC, R: .16, does: 'Zasila światłomierz' }, () => { k.m(cyl(.14, .1), 'chrome', [0, 0, 0], AZ); k.m(cyl(.1, .13), 'brass', [0, 0, .01], AZ); });
    k.wires('swiat', 'Przewody światłomierza', [[[1.1, -.42, .05], [.86, .06, .06], 'czerwony'], [[.86, -.52, .05], [1.36, .02, .06], 'zielony']], { from: 'bateria', does: 'Niosą prąd do wskaźnika' });
    dial(k, 'galw', 'Światłomierz', [1.08, .36, .04], .25, { from: 'swiat', does: 'Mierzy, ile światła wpada do aparatu' });
  },
  maszyna(k) {
    k.frame('top', [0, -.56, -.12], { m: .0462, ls: .09 });
    k.base('kosz', () => { k.m(box(2.7, 1.5, .05, .02, .4), 'iron', [0, 0, -.07]); k.m(tor(.62, .035, Math.PI), 'steel', [-.45, -.05, .1]); k.m(tube([[-1.1, .75, .14], [-.45, .68, .2], [.2, .75, .14]], .02), 'black'); });
    k.mp('klaw', 'Listwa klawiszy', 'comb', [-.45, -.56, .06], { ...SRC, R: .5, slide: [0, 0, .05], does: 'Zbiera naciśnięcia z klawiatury' }, () => { k.m(box(1.3, .08, .06, .015, .4), 'steel'); for (let i = 0; i < 14; i++) k.m(box(.03, .24, .03, .008, 1), 'chrome', [-.58 + i * .09, .1, .02]); });
    k.spring('spr', 'Sprężyna powrotna', [-1.16, -.18, .08], .08, .5, 7, { from: 'klaw', does: 'Podnosi klawisze z powrotem' });
    for (const [id, n, a0] of [['dzwP', 'Prawe czcionki', .2], ['dzwL', 'Lewe czcionki', 1.75]]) k.mp(id, n, 'comb', [-.45, -.05, .1], { from: 'spr', R: .45, does: 'Uderzają w taśmę i odbijają literę' }, () => { for (let i = 0; i < 6; i++) { const a = a0 + i * .22, c = Math.cos(a), s = Math.sin(a); k.m(rod([.16 * c, .16 * s, 0], [.6 * c, .6 * s, .04], .018), 'steel'); k.m(box(.055, .055, .08, .012, 1), 'chrome', [.15 * c, .15 * s, .03]); } });
    k.barrel('beben', 'Sprężyna wózka', { at: [.89, .22], big: [16, 0], does: 'Ciągnie wózek w lewo' });
    k.wheel('ciag', 'Koło ciągu', { mesh: ['beben', 4.06], big: [14, 1], pin: [8, 0], does: 'Przesuwa wózek po każdej literze' });
    k.wheel('wych', 'Wychwyt wózka', { mesh: ['ciag', 6.26], big: [10, 2], pin: [8, 1], mat: 'steel', does: 'Zatrzymuje wózek dokładnie co jedną literę' });
    spool(k, 'szp2', 'Prawa szpula taśmy', [.14, .46, .08], { from: 'ciag', does: 'Nawija taśmę z tuszem' }); spool(k, 'szp1', 'Lewa szpula taśmy', [-1.06, .46, .08], { from: 'szp2', does: 'Oddaje taśmę, a po drodze czeka tusz' });
    k.mp('dzwonek', 'Dzwonek wiersza', 'osc', [.2, -.5, .1], { from: 'wych', R: .16, swing: { axis: 'z', amp: .3, f: 9 }, can: ['tune', 'dry'], does: 'Ostrzega, że wiersz się kończy' }, () => { k.m(dome(.17, .13, .02), 'brass', [0, 0, 0], AZ); k.m(cyl(.025, .22), 'steel', [0, 0, .08], AZ); k.m(rod([.2, 0, 0], [.2, .16, .06], .02), 'steel'); });
  },
  pozytywka(k) {
    k.frame('top', [0, -1.36, 0], { m: .0462, ls: .1 });
    k.base('spod', () => { k.m(box(2.5, 1.8, .05, .02, .4), 'brass', [0, 0, -.06]); for (const u of [-.86, .56]) k.m(box(.06, .2, .42, .015, .5), 'steel', [u, .52, .18]); });
    k.barrel('beben', 'Bęben sprężyny', { at: [-.62, -.12], big: [24, 0], does: 'Oddaje energię z nakręconej korbki' });
    k.wheel('walc', 'Koło walca', { mesh: ['beben', .49], big: [18, 1], pin: [9, 0], does: 'Napędza walec z melodią i dalszą przekładnię' });
    k.mp('walec', 'Walec z kołkami', 'shaft', [-.15, .52, .42], { from: 'walc', R: .4, lid: 1, over: ['walc', 'beben'], spin: { axis: 'x', rate: .8 }, does: 'Ma melodię zapisaną w układzie kołków' }, () => { k.m(cyl(.2, 1.2), 'brass', [0, 0, 0], AX); const p = grid(64, i => { const a = i * 2.4; return sph(.018).translate(-.55 + (i * 37 % 64) / 64 * 1.1, .21 * Math.cos(a), .21 * Math.sin(a)); }); k.m(merge(p), 'steel', [0, 0, 0], [0, 0, 0], 64); k.m(cyl(.05, 1.44), 'steel', [0, 0, 0], AX); });
    k.mp('grzebien', 'Grzebień', 'comb', [-.15, .1, .4], { from: 'walec', R: .45, lid: 1, over: ['walc', 'beben'], does: 'Każdy ząb to jeden dźwięk' }, () => { k.m(box(1.25, .26, .07, .02, .4), 'steel', [0, -.12, 0]); for (let i = 0; i < 18; i++) k.m(box(.046, .24 + i * .006, .025, .007, 1), 'chrome', [-.56 + i * .066, .1, 0]); for (const x of [-.5, 0, .5]) k.m(cyl(.05, .05), 'brass', [x, -.14, .05], AZ); });
    k.wheel('posr', 'Koło pośrednie', { mesh: ['walc', 5.93], big: [18, 0], does: 'Rozpędza regulator' });
    k.wheel('regul', 'Regulator powietrzny', { mesh: ['posr', 1.26], pin: [8, 0], kind: 'osc', does: 'Łopatki stawiają opór powietrzu i trzymają równe tempo', deco: z => { for (const a of [0, Math.PI]) k.m(box(.2, .015, .2, .005, 1), 'copper', [.12 * Math.cos(a), 0, z + .2]); k.m(cyl(.025, .3), 'steel', [0, 0, z + .15], AZ); } });
    k.mp('stolik', 'Wałek baletnicy', 'shaft', [.2, -.6, .18], { from: 'walc', R: .22, spin: { axis: 'z', rate: 1.6 }, does: 'Obraca baletnicę w rytm melodii' }, () => { k.m(cyl(.05, .5), 'steel', [0, 0, .1], AZ); k.m(cyl(.2, .05), 'brass', [0, 0, -.12], AZ); k.m(around(box(.05, .05, .05, .01, 1), 14, .19), 'brass', [0, 0, -.12], AZ, 14); k.m(cyl(.11, .06), 'gold', [0, 0, .32], AZ); });
    lever(k, 'hamulec', 'Hamulec wieka', [1.05, -.62, .06], [[0, 0, 0], [-.18, .06, 0], [-.3, .0, .05]], { from: 'posr', does: 'Zatrzymuje muzykę po zamknięciu wieka' });
  },
  samochodzik(k) {
    k.frame('top', [0, -.58, 0], { m: .045, ls: .1 });
    k.base('rama', () => { k.m(box(2.6, 1.2, .05, .02, .4), 'steel', [0, 0, -.07]); for (const v of [-.46, .46]) k.m(box(.3, .04, .24, .01, .5), 'steel', [-1.16, v, .06]); });
    k.barrel('beben', 'Sprężyna napędu', { at: [.38, 0], big: [18, 0], does: 'Nakręcasz ją kluczykiem, a ona pcha auto' });
    k.wheel('napl', 'Koło napędu', { mesh: ['beben', 3.14], big: [15, 1], pin: [8, 0], does: 'Zamienia siłę sprężyny na prędkość' });
    k.wheel('napm', 'Koło skrzyni', { mesh: ['napl', 3.14], big: [12, 2], pin: [8, 1], mat: 'steel', does: 'Przekazuje obrót na tylną oś' });
    k.mp('os', 'Tylna oś', 'shaft', [-1.16, 0, .1], { from: 'napm', R: .4, spin: { axis: 'y', rate: 4 }, does: 'Kręci tylnymi kołami' }, () => { k.m(cyl(.05, 1.2), 'steel'); k.m(cyl(.18, .06), 'copper', [0, .05, 0]); k.m(around(box(.04, .06, .04, .01, 1), 14, .18), 'copper', [0, .05, 0], [0, 0, 0], 14); });
    k.balance('regul', 'Regulator prędkości', [-.68, .42, .3], .15, { from: 'napm', f: 12, does: 'Pilnuje, żeby auto nie wystrzeliło od razu' });
    k.mp('drazek', 'Drążek kierowniczy', 'shaft', [.92, 0, .2], { from: 'beben', R: .35, swing: { axis: 'z', amp: .16, f: 2.2 }, does: 'Skręca przednie koła raz w lewo, raz w prawo' }, () => { k.m(box(.07, .96, .05, .015, .4), 'iron'); k.m(cyl(.07, .1), 'brass', [0, 0, 0], AZ); for (const y of [-.44, .44]) k.m(sph(.06), 'brass', [0, y, 0]); });
    k.plug('bat', 'Bateria', [.3, -.5, .05], { ...SRC, R: .2, does: 'Zasila reflektory' }, () => { k.m(cyl(.09, .5), 'red', [0, 0, 0], AX); k.m(cyl(.092, .12), 'black', [-.18, 0, 0], AX); k.m(cyl(.035, .06), 'chrome', [.27, 0, 0], AX); });
    k.wires('lamp', 'Przewody reflektorów', [[[.7, -.5, .06], [1.18, .28, .1], 'czerwony'], [[.72, .5, .06], [1.18, -.2, .1], 'żółty']], { from: 'bat', does: 'Łączą baterię z żarówkami' });
    k.plug('zar', 'Żarówki', [1.2, .5, .1], { from: 'lamp', R: .13, does: 'Świecą w reflektorach' }, () => { k.m(sph(.08), 'glow', [0, 0, .06]); k.m(cyl(.05, .1), 'brass', [0, 0, -.04], AZ); });
  },
  klepsydra(k) {
    k.frame('front', [0, 0, -.18], { m: .0506, ls: .095 });
    k.base('tylna', () => { k.m(box(1.92, 2.6, .05, .02, .4), 'oak', [0, 0, -.1]); k.m(ring(.3, .25, .62), 'glass', [.7, -.86, .04]); k.m(cyl(.24, .34), 'water', [.7, -.98, .04]); k.m(cyl(.31, .05), 'bronze', [.7, -1.18, .04]); });
    k.pipe('rura1', 'Rura z amfory', [[-.72, 1.2, .04], [-.76, .5, .04], [-.62, -.1, .04]], .06, { ...SRC, mat: 'bronze', does: 'Woda spływa z amfory na dachu' });
    dial(k, 'zawor', 'Zawór dopływu', [-.6, -.38, .04], .24, { from: 'rura1', does: 'Pilnuje, żeby kapało zawsze tak samo szybko' });
    k.pipe('rura2', 'Rura do naczynia', [[-.56, -.68, .04], [-.1, -.98, .06], [.38, -.9, .04]], .055, { from: 'zawor', mat: 'bronze', does: 'Prowadzi wodę do naczynia pomiarowego' });
    k.mp('plywak', 'Pływak', 'shaft', [.7, -.72, .04], { from: 'rura2', R: .24, can: ['dust', 'bent'], slide: [0, .06, 0], does: 'Unosi się razem z poziomem wody' }, () => { k.m(cyl(.2, .14), 'oak'); k.m(cyl(.035, .5), 'bronze', [0, .28, 0]); });
    rack(k, 'listwa', 'Listwa zębata', [.633, .42], 1.5, 1, .63, .0506, { from: 'plywak', slide: [0, .253, 0], does: 'Zamienia ruch w górę na obrót' });
    k.wheel('zebnik', 'Koło pływaka', { at: [.38, .63], big: [20, 1], pin: [10, 0], from: 'listwa', mat: 'bronze', pmat: 'brass', does: 'Obraca się, gdy woda się podnosi' });
    k.wheel('godz', 'Koło godzin', { mesh: ['zebnik', 3.26], big: [18, 2], pin: [8, 1], mat: 'bronze', pmat: 'brass', does: 'Porusza figurkę, która wskazuje godzinę' });
    k.wheel('kal', 'Koło kalendarza', { mesh: ['godz', 5.57], big: [14, 3], pin: [8, 2], mat: 'copper', pmat: 'brass', does: 'Latem i zimą godziny miały różną długość, a ono to poprawia' });
    k.bridge('mostek', 'Brązowy mostek', [[-.86, .3], [-.32, .54], [.17, .11], [.86, -.1]], .4, ['kal', 'godz'], { mat: 'bronze' });
    k.mp('gong', 'Gong pełnej godziny', 'osc', [-.3, 1.14, .1], { from: 'godz', R: .18, swing: { axis: 'z', amp: .3, f: 5 }, can: ['dry', 'bent', 'tune'], does: 'Kulka wpada na talerz i ogłasza godzinę' }, () => { k.m(dome(.2, .1, .02), 'gold', [0, 0, 0], AZ); k.m(sph(.05), 'bronze', [.26, .02, .05]); k.m(cyl(.025, .2), 'bronze', [0, 0, .04], AZ); });
  },
  antykythera(k) {
    k.frame('front', [0, 0, -.22], { m: .0414, ls: .09 });
    k.base('rama', () => { k.m(box(2.3, 2.9, .05, .02, .4), 'patina', [0, 0, -.08]); for (const x of [-1.06, 1.06]) for (const y of [-1.36, 1.36]) k.m(cyl(.06, .4), 'patina', [x, y, .12], AZ); }); const b = { mat: 'bronze', pmat: 'brass' };
    k.wheel('kor', 'Koło korby', { at: [-.82, .94], big: [12, 0], ...b, ...SRC, rate: 1.5, does: 'Jeden obrót korby to około dwa i pół miesiąca' });
    k.wheel('slonce', 'Wielkie koło słoneczne', { mesh: ['kor', 5.3], big: [34, 0], ...b, spokes: 4, does: 'Jeden obrót to jeden rok na niebie' });
    k.wheel('ksiezyc', 'Koło Księżyca', { mesh: ['slonce', 5.58], big: [24, 1], pin: [10, 0], ...b, does: 'Prowadzi Księżyc przez znaki zodiaku' });
    k.wheel('epi', 'Koło nierównego biegu', { mesh: ['ksiezyc', 2.84], big: [20, 2], pin: [9, 1], ...b, does: 'Raz przyspiesza, raz zwalnia, tak jak prawdziwy Księżyc' });
    k.wheel('faza', 'Koło faz Księżyca', { mesh: ['epi', 4.94], big: [14, 3], pin: [8, 2], ...b, mat: 'copper', does: 'Obraca czarno-białą kulkę: nów, kwadra, pełnia' });
    k.wheel('zacm', 'Koło zaćmień', { mesh: ['slonce', .31], big: [22, 2], pin: [12, 0], ...b, does: 'Odlicza 223 miesiące, po których zaćmienia się powtarzają' });
    k.wheel('saros', 'Koło spirali Saros', { mesh: ['zacm', 2.04], big: [16, 1], pin: [10, 2], ...b, mat: 'copper', does: 'Przesuwa wskazówkę po spirali zaćmień' });
    k.bridge('mostek', 'Mostek z brązu', [[-1.0, -.42], [-.12, -.81], [.95, -1.08]], .42, ['faza', 'epi', 'ksiezyc'], { mat: 'gold' });
    dial(k, 'kalend', 'Pierścień kalendarza', [-.78, -1.12, .04], .24, { from: 'faza', does: 'Dodaje dzień co cztery lata' });
    lever(k, 'igrzyska', 'Dźwignia igrzysk', [.86, -.62, .06], [[0, 0, 0], [.08, .2, 0], [.02, .42, 0]], { from: 'ksiezyc', does: 'Przypomina, w którym roku wypada olimpiada' });
  },
  foliot(k) {
    k.frame('front', [0, -.1, -.22], { m: .0374, ls: .095 }); const b = { mat: 'iron', pmat: 'steel' };
    k.base('rama', () => { k.m(box(2, 2.5, .05, .02, .4), 'oak', [0, 0, -.09]); for (const x of [-.94, .94]) k.m(box(.1, 2.4, .1, .02, .5), 'iron', [x, 0, 0]); for (const y of [-1.12, 1.18]) k.m(box(1.9, .09, .1, .02, .5), 'iron', [0, y, 0]); });
    const drum = z => { k.m(cyl(.24, .14), 'oak', [0, 0, z + .1], AZ); k.m(coil(.25, .025, .11, 4), 'rope', [0, 0, z + .1], AZ); }, txt = { unwound: 'ciężar opadł do ziemi, trzeba go podciągnąć', worn: 'przetarta lina' };
    k.wheel('beben', 'Bęben ciężaru', { at: [.3, .37], big: [24, 0], ...b, spokes: 0, kind: 'spring', txt, rate: .6, deco: drum, does: 'Ciężar na linie ciągnie w dół i napędza zegar' });
    k.wheel('posr', 'Koło chodu', { mesh: ['beben', 5.12], big: [20, 1], pin: [8, 0], ...b, does: 'Przyspiesza powolny ruch bębna' });
    k.wheel('koronne', 'Koło koronowe', { mesh: ['posr', 1.63], big: [13, 2], pin: [8, 1], ...b, spokes: 3, does: 'Popycha łopatki wrzeciona, raz górną, raz dolną' });
    k.mp('wrzec', 'Wrzeciono z łopatkami', 'shaft', [.42, .74, .24], { from: 'koronne', R: .3, swing: { axis: 'y', amp: .5, f: 3 }, does: 'Zamienia obrót na ruch tam i z powrotem' }, () => { k.m(cyl(.035, .62), 'steel'); for (const [y, r] of [[-.2, .1], [.12, -.1]]) k.m(box(.16, .1, .02, .006, 1), 'steel', [r, y, 0]); });
    k.mp('kolebnik', 'Kolebnik', 'osc', [.1, 1.02, .28], { from: 'wrzec', R: .5, swing: { axis: 'y', amp: .5, f: 3 }, does: 'Najstarszy regulator: ciężarki wahają się i tną czas na równe kawałki' }, () => { k.m(box(1.5, .06, .06, .02, .4), 'iron'); for (const x of [-.6, .6]) { k.m(cyl(.09, .16), 'stone', [x, -.13, 0]); k.m(tor(.04, .012), 'iron', [x, -.03, 0]); } for (let i = 0; i < 10; i++) k.m(box(.02, .04, .07, .004, 1), 'iron', [-.68 + i * .15, .04, 0]); });
    k.bridge('mostek', 'Kuta poprzeczka', [[.94, -.5], [.51, -.0], [.51, .34], [.9, .6]], .33, ['koronne', 'posr'], { mat: 'iron', w: .12 });
    k.wheel('beben2', 'Bęben bicia', { at: [-.56, -.63], big: [15, 0], ...b, spokes: 0, kind: 'spring', txt, deco: z => { k.m(cyl(.17, .12), 'oak', [0, 0, z + .09], AZ); k.m(coil(.18, .022, .1, 4), 'rope', [0, 0, z + .09], AZ); }, does: 'Drugi ciężar, tylko dla dzwonu' });
    k.wheel('sworz', 'Koło sworzniowe', { mesh: ['beben2', .66], big: [14, 1], pin: [8, 0], ...b, does: 'Sworznie podnoszą młot', deco: z => k.m(around(cyl(.02, .1), 7, .2), 'brass', [0, 0, z + .06], AZ, 7) });
    k.wheel('wiatrak', 'Wiatrak hamujący', { mesh: ['sworz', 2.43], pin: [8, 1], ...b, does: 'Opór powietrza sprawia, że uderzenia są równe', deco: z => { for (const a of [0, Math.PI]) k.m(box(.24, .16, .02, .006, .5), 'copper', [.18 * Math.cos(a), 0, z + .1], [.5, 0, 0]); } });
    lever(k, 'mlot', 'Dźwignia młota', [-.72, .42, .08], [[0, 0, 0], [.04, .3, 0], [.2, .56, 0]], { from: 'sworz', does: 'Ciągnie drut, a na dachu bije dzwon' });
  },
  reka(k) {
    k.frame('top', [-.95, -.26, 0], { m: .036, ls: .1 });
    k.base('plyta', () => { k.m(box(2.4, 1.14, .05, .02, .4), 'carbon', [0, 0, -.07]); for (const v of [-.53, .53]) k.m(box(2.2, .02, .02, .006, .5), 'glowC', [0, v, -.03]); });
    k.plug('ogniwo', 'Ogniwo zasilające', [-.98, .08, .1], { ...SRC, R: .28, does: 'Zimne ogniwo, wystarcza na 40 lat' }, () => { k.m(cyl(.16, .62), 'alu'); k.m(cyl(.165, .3), 'glowM'); for (const y of [-.16, .16]) k.m(ring(.175, .1, .03), 'black', [0, y, 0]); k.m(cyl(.07, .1), 'gold', [0, .35, 0]); });
    k.wires('nerwy', 'Sztuczne nerwy', [[[-.7, .38, .05], [-.42, 0, .06], 'czerwony'], [[-.7, .04, .05], [-.42, -.36, .06], 'niebieski'], [[-.7, -.3, .05], [-.42, .36, .06], 'żółty']], { from: 'ogniwo', does: 'Łączą zasilanie ze sterownikiem' });
    k.board('mozg', 'Sterownik ruchu', [-.05, 0, .02], .56, .94, { from: 'nerwy', kind2: 'chip', led: 'glowC', seed: 5, can: ['code', 'crack'], does: 'Zamienia myśl na ruch palców' });
    k.wheel('serwo', 'Serwo palców', { at: [.52, .22], pin: [9, 0], kind: 'motor', from: 'mozg', rate: 3, does: 'Mały silnik z siłą ludzkiej dłoni', can: ['worn', 'dry'], deco: () => { k.m(box(.34, .34, .3, .04, .5), 'carbon', [0, .02, .22]); k.m(cyl(.13, .06), 'copper', [0, .02, .39], AZ); k.m(box(.2, .02, .01, .004, 1), 'glowM', [0, .13, .375]); } });
    k.wheel('prze', 'Przekładnia palców', { mesh: ['serwo', 4.71], big: [16, 0], pin: [8, 1], mat: 'alu', does: 'Zamienia prędkość silnika na siłę chwytu' });
    k.wheel('zwijacz', 'Zwijacz ścięgien', { mesh: ['prze', .1], big: [12, 1], mat: 'gold', spokes: 0, does: 'Nawija linki i zgina palce' });
    k.mp('sciegna', 'Ścięgna palców', 'comb', [1.0, .12, .16], { from: 'zwijacz', R: .25, slide: [.03, 0, 0], does: 'Cztery linki, każda do innego palca' }, () => { for (let i = 0; i < 4; i++) { k.m(cyl(.018, .5), 'alu', [0, -.15 + i * .1, 0], AX); k.m(cyl(.035, .1), 'neon', [-.12, -.15 + i * .1, 0], AX); } k.m(box(.06, .46, .1, .015, 1), 'carbon', [.12, 0, -.04]); });
    k.pipe('hydr', 'Przewód hydrauliczny', [[-.72, -.48, .1], [-.38, -.52, .16], [.16, -.5, .16]], .04, { from: 'ogniwo', mat: 'neon', does: 'Chłodzi serwo i tłumi drgania' });
    dial(k, 'dotyk', 'Czujnik dotyku', [.98, .44, .06], .13, { from: 'mozg', does: 'Dzięki niemu dłoń nie zgniecie jajka' });
  },
  dron(k) {
    k.frame('top', [0, -.12, 0], { m: .04, ls: .1 });
    k.base('plyta', () => { k.m(cyl(1.16, .05), 'carbon', [0, 0, -.07], AZ); k.m(tor(1.1, .014), 'glowC', [0, 0, -.03]); });
    k.plug('bat', 'Akumulator', [0, -.82, .08], { ...SRC, R: .28, does: 'Wystarcza na dwadzieścia minut lotu' }, () => { k.m(box(.7, .3, .2, .04, .5), 'orange'); k.m(box(.5, .02, .21, .006, 1), 'black', [0, .06, 0]); for (let i = 0; i < 4; i++) k.m(box(.06, .06, .01, .004, 1), 'glowG', [-.2 + i * .1, -.07, .105]); });
    k.wires('przew', 'Szyna zasilania', [[[-.28, -.56, .05], [0, -.2, .08], 'czerwony'], [[0, -.56, .05], [.28, -.2, .08], 'niebieski'], [[.28, -.56, .05], [-.28, -.2, .08], 'żółty']], { from: 'bat', does: 'Rozdziela prąd po pokładzie' });
    k.board('kontroler', 'Kontroler lotu', [0, .1, .02], .62, .46, { from: 'przew', seed: 8, led: 'glowC', can: ['code', 'dust'], does: 'Czterysta razy na sekundę poprawia lot' });
    k.board('esc', 'Regulator silników', [-.2, .72, .02], .62, .36, { from: 'kontroler', seed: 11, led: 'glowM', chip: 1, can: ['crack', 'dust'], does: 'Decyduje, który wirnik ma kręcić szybciej' });
    k.balance('zyro', 'Żyroskop', [.62, .72, .14], .18, { from: 'kontroler', mat: 'alu', f: 10, does: 'Czuje każdy przechył i mówi, gdzie jest góra' });
    dial(k, 'gimbal', 'Stabilizator kamery', [-.78, .62, .04], .15, { from: 'zyro', does: 'Obraz się nie trzęsie nawet w burzy' });
    for (const [s, n, d] of [[-1, 'lewych', 'L'], [1, 'prawych', 'P']]) {
      k.wheel('m' + d, `Silnik ${n} wirników`, { at: [s * .7, -.5], pin: [9, 0], kind: 'motor', from: 'esc', rate: s * 6, does: 'Bezszczotkowy, wyje jak osa', can: ['worn', 'dry', 'dust'], deco: () => { k.m(cyl(.17, .2), 'alu', [0, 0, .18], AZ); for (let i = 0; i < 9; i++) k.m(box(.05, .03, .16, .008, 1), 'copper', [.165 * Math.cos(i * .698), .165 * Math.sin(i * .698), .18], [0, 0, i * .698]); } });
      k.wheel('p' + d, `Przekładnia ${n} wirników`, { mesh: ['m' + d, s < 0 ? 1.62 : 1.52], big: [18, 0], mat: 'lime', does: 'Dzieli moc na dwa ramiona' });
    }
  },
  holo(k) {
    k.frame('top', [0, -1.18, 0], { m: .04, ls: .1 });
    k.base('spod', () => { k.m(cyl(1.18, .05), 'carbon', [0, 0, -.07], AZ); for (let i = 0; i < 12; i++) k.m(box(.1, .02, .02, .005, 1), 'glowC', [1.13 * Math.cos(i * .5236), 1.13 * Math.sin(i * .5236), -.03], [0, 0, i * .5236 + H]); });
    k.plug('ogniwo', 'Ogniwo plazmowe', [-.82, -.36, .12], { ...SRC, R: .24, does: 'Świeci, nawet gdy nikt nie patrzy' }, () => { k.m(cyl(.17, .1), 'alu', [0, 0, -.12], AZ); k.m(cyl(.13, .26), 'glowM', [0, 0, .04], AZ); k.m(cyl(.17, .06), 'alu', [0, 0, .2], AZ); for (let i = 0; i < 4; i++) k.m(cyl(.018, .28), 'alu', [.155 * Math.cos(i * H), .155 * Math.sin(i * H), .04], AZ); });
    k.board('moc', 'Regulator mocy', [-.76, .24, .02], .46, .5, { from: 'ogniwo', seed: 4, led: 'glowM', can: ['crack', 'dust'], does: 'Dawkuje plazmę, żeby nie wybiło szyb' });
    k.wires('szyna', 'Szyna danych', [[[-.46, .4, .06], [.16, .7, .08], 'żółty'], [[-.44, .14, .06], [-.4, .62, .08], 'czerwony'], [[-.44, -.12, .06], [-.12, .56, .08], 'niebieski']], { from: 'moc', does: 'Niesie obraz warstwa po warstwie' });
    k.board('proc', 'Procesor obrazu', [-.12, .88, .02], .58, .36, { from: 'szyna', seed: 9, led: 'glowC', can: ['code'], does: 'Układa punkty światła w kształt' });
    k.wheel('silnik', 'Silnik skanera', { at: [-.2, -.48], pin: [9, 0], kind: 'motor', from: 'proc', rate: 3, does: 'Kręci lustrami skanera', can: ['worn', 'dust'], deco: () => { k.m(cyl(.18, .2), 'alu', [0, 0, .18], AZ); k.m(ring(.185, .1, .04), 'neon', [0, 0, .22], AZ); for (let i = 0; i < 6; i++) k.m(cyl(.02, .02), 'black', [.1 * Math.cos(i * 1.047), .1 * Math.sin(i * 1.047), .285], AZ); } });
    k.wheel('redu', 'Przekładnia skanera', { mesh: ['silnik', 6.1], big: [20, 0], pin: [8, 1], mat: 'alu', does: 'Dobiera prędkość do częstotliwości obrazu' });
    k.wheel('pryzmat', 'Wirujący pryzmat', { mesh: ['redu', 1.57], big: [24, 1], mat: 'gold', does: 'Rozbija promień na tysiące punktów', deco: z => { for (let i = 0; i < 6; i++) k.m(box(.14, .05, .16, .01, 1), 'glass', [.27 * Math.cos(i * 1.047), .27 * Math.sin(i * 1.047), z + .1], [0, 0, i * 1.047 + H]); } });
    k.mp('laser', 'Emiter laserowy', 'coil', [.62, .84, .1], { from: 'proc', R: .2, joints: [[-.14, -.08, .14], [-.04, .08, .14], [.06, -.05, .14], [.15, .1, .14]], does: 'Źródło spójnego światła' }, () => { k.m(cyl(.11, .4), 'alu', [0, 0, 0], AX); k.m(coil(.13, .018, .26, 8), 'copper', [0, 0, 0], AX); k.m(cyl(.06, .06), 'glowM', [-.22, 0, 0], AX); });
    k.mp('soczewka', 'Soczewka skupiająca', 'dial', [.44, .0, .36], { from: ['pryzmat', 'laser'], turn: 1, lid: 1, over: ['pryzmat'], R: .3, does: 'Ustawia ostrość hologramu' }, () => { k.m(tor(.3, .04), 'alu'); k.m(around(box(.02, .05, .03, .006, 1), 24, .33), 'carbon', [0, 0, 0], AZ, 24); k.m(lathe([[0, -.05], [.28, 0], [0, .05]]), 'glass', [0, 0, 0], AZ); k.m(sph(.03), 'neon', [0, .3, .04]); });
    k.pipe('chlod', 'Obieg chłodziwa', [[-1.0, -.12, .04], [-.62, -.82, .08], [-.1, -1.0, .04]], .045, { from: 'ogniwo', mat: 'lime', does: 'Odbiera ciepło z emitera' });
  },
};
