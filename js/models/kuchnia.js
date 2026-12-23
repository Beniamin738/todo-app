import { lathe, cyl, ring, cup, dome, sph, tor, tube, rod, coil, spiral, box, shell, extr, gearGeo, merge, around, H, AX, AZ, AZb } from '../kit.js';
const grid = (n, f) => [...Array(n)].map((_, i) => f(i));

export default [
  {
    id: 'mlynek', cat: 'kuchnia', name: 'Młynek do kawy', rareName: 'Młynek z pierwszej palarni w mieście', value: 60, raw: 'wood', view: [-.55, .38], open: [-.45, 1.05], sound: 'grind',
    stories: ['Dziadek mielił w nim kawę w każdą niedzielę o siódmej. Nikt w domu nie potrzebował budzika.', 'W szufladce wciąż pachnie kawą, choć ostatnie ziarna zmielono trzydzieści lat temu.'],
    rareStory: 'Na dnie szufladki ktoś zapisał ołówkiem sekretną proporcję mieszanki.',
    build(k) {
      k.part('skrzynka', { name: 'Skrzynka' }, () => {
        k.m(shell(2.2, 1.6, 2.2, .14, 'tf'), 'paint', [0, -.8, 0], [0, 0, 0], 4);
        k.m(box(2.2, .5, .14), 'paint', [0, -.25, 1.03]); k.m(box(2.2, .3, .14), 'paint', [0, -1.45, 1.03]); for (const x of [-.9, .9]) k.m(box(.4, .82, .14), 'paint', [x, -.9, 1.03]);
        k.m(box(2.6, .16, 2.6, .06), 'paint', [0, -1.66, 0]); for (const x of [-1, 1]) for (const z of [-1, 1]) k.m(cyl(.14, .14, .18), 'brass', [x, -1.8, z]);
        k.m(box(1.9, .05, 1.9, .02, .4), 'walnut', [0, -.42, 0]);
      });
      k.part('szuflada', { name: 'Szufladka', at: [0, -.9, 1.06] }, () => {
        k.m(box(1.34, .74, .12, .04), 'paint', [0, 0, .03]); k.m(shell(1.2, .5, 1.5, .06, 'tf'), 'wood', [0, -.06, -.78], [0, 0, 0], 4); k.m(box(1.05, .1, 1.3, .04, .4), 'coffee', [0, -.18, -.76]);
        k.m(cyl(.06, .12), 'brass', [0, 0, .14], AZ); k.m(sph(.13), 'brass', [0, 0, .26]); k.m(ring(.17, .05, .03), 'brass', [0, 0, .1], AZ);
      });
      k.part('pokrywa', { name: 'Kopuła', at: [0, .06, 0], cover: [0, 1, 0], after: ['korba'] }, () => {
        k.m(box(2.4, .14, 2.4, .05), 'paint', [0, 0, 0]); k.m(ring(1.02, .86, .08), 'brass', [0, .1, 0]);
        k.m(lathe([[.9, .1], [.92, .2], [.8, .55], [.55, .82], [.24, .95], [.24, 1.12], [.13, 1.16], [.13, 1.1]]), 'brass'); k.m(tor(.24, .035), 'brass', [0, 1.0, 0], AZ);
        k.m(tor(.9, .04), 'brass', [0, .2, 0], AZ);
      });
      for (const x of [-1, 1]) for (const z of [-1, 1]) k.fix('screw', 'pokrywa', [x, .14, z], [0, 1, 0]);
      k.part('korba', { name: 'Korba', at: [0, 1.3, 0], cover: [0, 1, 0], spin: { axis: 'y', rate: 3 } }, () => {
        k.m(cyl(.15, .14), 'steel'); k.m(tube([[0, 0, 0], [.4, .1, 0], [.85, .02, 0], [1.3, .08, 0]], .06), 'steel'); k.m(cyl(.05, .5), 'steel', [1.3, .28, 0]);
        k.m(lathe([[0, 0], [.1, 0], [.17, .2], [.13, .42], [0, .5]]), 'wood', [1.3, .16, 0]); k.m(ring(.12, .04, .04), 'brass', [1.3, .14, 0]);
      });
      k.fix('nut', 'korba', [0, 1.4, 0], [0, 1, 0]);
      // wnętrze widoczne z góry
      k.part('mostek', { in: 1 }, () => { k.m(box(1.9, .07, .3, .03, .4), 'steel', [0, -.36, 0]); k.m(cyl(.09, 1.3), 'steel', [0, .3, 0]); k.m(cyl(.18, .12), 'iron', [0, -.28, 0]); for (const x of [-.8, .8]) k.m(cyl(.06, .05), 'brass', [x, -.31, 0]); });
      k.part('zarno', { name: 'Żarna', at: [0, -.12, 0], in: 1, broken: 1, oil: 1, spin: { axis: 'y', rate: 3 } }, () => { k.m(cyl(.3, .22, .18), 'iron'); k.m(around(box(.06, .22, .08, .02, 1), 12, .28), 'steel', [0, 0, 0], [0, 0, 0], 12); k.m(ring(.16, .07, .08), 'brass', [0, .14, 0]); });
      k.gear('kolo', 'Duża zębatka', [.52, -.2, .5], .36, 16, { axis: 'y', broken: 1, rate: -2 }); k.gear('zebnik', 'Mała zębatka', [.52, -.2, -.48], .24, 10, { axis: 'y', mat: 'steel', broken: 1, rate: 3 });
      k.part('sprezyna', { name: 'Sprężyna', at: [-.55, -.16, .5], in: 1, broken: 1 }, () => { k.m(coil(.17, .03, .42, 6), 'steel'); k.m(ring(.22, .06, .04), 'brass', [0, -.22, 0]); });
      k.part('lozysko', { name: 'Łożysko', at: [-.55, -.3, -.5], in: 1, broken: 1, oil: 1, spin: { axis: 'y', rate: 2 } }, () => { k.m(ring(.32, .25, .14), 'steel'); k.m(ring(.15, .08, .14), 'steel'); k.m(around(sph(.05), 8, .2), 'chrome', [0, 0, 0], [0, 0, 0], 8); });
    },
    run(p, t) { p.szuflada.g.position.z = p.szuflada.home.z + .9 * Math.min(1, Math.max(0, t - 1.5)); },
  },
  {
    id: 'waga', cat: 'kuchnia', name: 'Waga kuchenna', rareName: 'Waga cukiernika królowej', value: 80, raw: 'steel', view: [-.5, .28], open: [Math.PI, .12], sound: 'ding',
    stories: ['Odmierzyła mąkę na dwieście wesel. Raz się pomyliła i tak powstał rodzinny przepis na zakalec.', 'Stała w sklepie kolonialnym. Dzieci sprawdzały na niej, ile waży kot.'],
    rareStory: 'Dokładna co do ziarenka cukru. Podobno królowa sprawdzała to osobiście.',
    build(k) {
      k.part('obudowa', { name: 'Obudowa' }, () => {
        k.m(shell(2.3, 2.1, 1.3, .12, 'b'), 'paint', [0, -.6, 0], [0, 0, 0], 5); k.m(box(2.7, .16, 1.7, .06), 'paint', [0, -1.7, 0]); for (const x of [-1.1, 1.1]) for (const z of [-.6, .6]) k.m(cyl(.15, .14, .18), 'rubber', [x, -1.84, z]);
        k.m(lathe([[.5, .45], [.42, .52], [.3, .62], [.18, .64]]), 'chrome'); for (const x of [-1, 1]) k.m(rod([x * 1.17, -1.5, .5], [x * 1.17, .3, .5], .035), 'chrome');
      });
      k.part('tarcza', { name: 'Tarcza', at: [0, -.6, .66] }, () => {
        k.m(cyl(.92, .05), 'cream', [0, 0, 0], AZ); k.m(tor(.93, .07), 'chrome', [0, 0, .03]);
        k.decal('waga', 1.7, 1.7, (g, w) => { g.fillStyle = '#33241b'; for (let i = 0; i < 50; i++) { g.save(); g.translate(50, 50); g.rotate(i / 50 * 2 * Math.PI); g.fillRect(-.4, -47, i % 5 ? .6 : 1.3, i % 5 ? 4 : 8); g.restore(); } g.font = '700 9px Georgia'; for (let i = 0; i < 10; i++) { const a = i / 10 * 2 * Math.PI - H; g.fillText(i, 50 + 33 * Math.cos(a), 50 + 33 * Math.sin(a)); } g.font = '700 7px Georgia'; g.fillText('kg', 50, 66); }, [0, 0, .03]);
      });
      k.part('wskazowka', { name: 'Wskazówka', at: [0, -.6, .74] }, () => { k.m(extr([[-.05, -.2], [.05, -.2], [.02, .7], [-.02, .7]], .03, { bevel: .005, fine: false }), 'red'); k.m(cyl(.09, .06), 'brass', [0, 0, 0], AZ); });
      k.part('szybka', {}, () => k.m(lathe([[0, 0], [.88, 0], [.8, .06], [0, .12]]), 'glass', [0, -.6, .74], AZ));
      k.part('misa', { name: 'Misa', at: [0, .62, 0] }, () => { k.m(cyl(.1, .4), 'chrome', [0, .1, 0]); k.m(lathe([[0, .24], [.6, .26], [1.15, .5], [1.45, .85], [1.5, .87], [1.44, .92], [1.1, .58], [.6, .34], [0, .32]]), 'brass'); k.m(tor(1.47, .04), 'brass', [0, .88, 0], AZ); });
      k.part('tyl', { name: 'Tylna klapa', at: [0, -.6, -.62], cover: [0, 0, -1] }, () => { k.m(box(2.26, 2.06, .08, .03), 'paint'); for (let i = 0; i < 6; i++) k.m(box(1.1, .05, .05, .02, .3), 'chrome', [0, -.4 + i * .14, -.05]); k.m(tor(.16, .03), 'chrome', [0, .75, -.06]); });
      for (const x of [-.95, .95]) for (const y of [-1.45, .25]) k.fix('screw', 'tyl', [x, y, -.67], [0, 0, -1]);
      k.part('rama', { in: 1 }, () => { k.m(box(1.9, 1.7, .05, .02, .4), 'steel', [0, -.6, .1]); for (const x of [-.8, .8]) for (const y of [-1.3, .1]) k.m(cyl(.05, .3), 'brass', [x, y, 0], AZ); k.m(box(.14, 1.6, .1, .02, .4), 'iron', [.1, -.5, -.02]); k.m(merge(grid(14, i => box(.06, .05, .1, .01, 1).translate(.19, -1.2 + i * .1, -.02))), 'iron', [0, 0, 0], [0, 0, 0], 14); });
      k.gear('g1', 'Zębatka wskazówki', [.55, -.45, -.05], .34, 16, { broken: 1, rate: 1.5 }); k.gear('g2', 'Zębatka zapasowa', [.55, -1.08, -.05], .24, 11, { mat: 'steel', broken: 1, rate: -2 });
      for (const [id, x, n] of [['s1', -.3, 'Lewa sprężyna'], ['s2', -.68, 'Druga sprężyna']]) k.part(id, { name: n, at: [x, -.55, -.12], in: 1, broken: 1 }, () => { k.m(coil(.13, .028, .9, 9), 'steel'); k.m(tor(.07, .022), 'steel', [0, .54, 0]); k.m(tor(.07, .022), 'steel', [0, -.54, 0]); });
      k.part('tlumik', { name: 'Tłumik', at: [-.45, -1.33, -.12], in: 1, oil: 1 }, () => { k.m(cyl(.13, .5), 'copper', [0, 0, 0], AX); k.m(cyl(.05, .85), 'steel', [0, 0, 0], AX); });
    },
    run(p, t) { p.misa.g.position.y = p.misa.home.y - .08 * (1 - Math.exp(-t * 2) * Math.cos(t * 7)); p.wskazowka.g.rotation.z = -2.2 * (1 - Math.exp(-t * 1.4) * Math.cos(t * 6)); },
  },
  {
    id: 'toster', cat: 'kuchnia', name: 'Toster', rareName: 'Toster z hotelu Bristol', value: 105, raw: 'steel', view: [-.6, .35], open: [Math.PI - .3, .5], sound: 'toast',
    stories: ['Miał tylko dwa ustawienia: blade i węgiel. Rodzina twierdzi, że to dodawało porankom charakteru.', 'Wygrany na loterii fantowej w remizie. Pierwsza grzanka wystrzeliła aż na szafę.'],
    rareStory: 'Przygotowywał grzanki gwiazdom kina. Jedna z nich zostawiła odcisk szminki na instrukcji.',
    build(k) {
      k.part('obudowa', { name: 'Obudowa' }, () => {
        k.m(box(2.6, .14, 1.7, .06), 'black', [0, -1.2, 0]); for (const x of [-1, 1]) for (const z of [-.6, .6]) k.m(cyl(.14, .16, .16), 'rubber', [x, -1.33, z]);
        k.m(box(2.5, 2, .12, .05), 'paint', [0, -.15, .74]); for (const x of [-1, 1]) k.m(box(.12, 2, 1.5, .05), 'black', [x * 1.24, -.15, 0]);
        for (const z of [-.72, 0, .72]) k.m(box(2.5, .14, z ? .26 : .3, .05), 'chrome', [0, .88, z]); for (const x of [-1, 1]) k.m(box(.34, .14, 1.6, .05), 'chrome', [x * 1.1, .88, 0]);
        for (let i = 0; i < 3; i++) k.m(box(2.1, .05, .05, .02), 'chrome', [0, -.55 + i * .16, .82]); k.m(extr([[0, .3], [.09, .09], [.3, 0], [.09, -.09], [0, -.3], [-.09, -.09], [-.3, 0], [-.09, .09]], .05, { bevel: .01, fine: false }), 'chrome', [0, .3, .82]);
        for (const x of [-1, 1]) k.m(tube([[x * 1.3, .15, -.4], [x * 1.52, .2, -.3], [x * 1.52, .2, .3], [x * 1.3, .15, .4]], .07), 'black');
        k.m(tube([[-1.2, -1.05, -.6], [-1.7, -1.2, -.8], [-1.75, -1.25, -.2], [-1.6, -1.27, .4]], .05), 'rubber');
      });
      k.part('dzwignia', { name: 'Dźwignia', at: [1.36, .45, .55] }, () => { k.m(box(.12, .1, .1), 'steel'); k.m(box(.2, .16, .34, .06), 'black', [.12, 0, 0]); });
      k.part('pokretlo', { name: 'Pokrętło', at: [1.32, -.75, .5] }, () => { k.m(cyl(.18, .14, .15), 'black', [.05, 0, 0], AX); k.m(box(.04, .22, .04, .01), 'chrome', [.13, .04, 0]); });
      k.part('tyl', { name: 'Tylna ścianka', at: [0, -.15, -.74], cover: [0, 0, -1] }, () => { k.m(box(2.36, 1.9, .1, .04), 'paint'); for (let i = 0; i < 5; i++) k.m(box(1.4, .06, .04, .02), 'chrome', [0, -.4 + i * .2, -.06]); });
      for (const x of [-1, 1]) for (const y of [-.95, .65]) k.fix('screw', 'tyl', [x, y, -.8], [0, 0, -1]);
      k.part('ruszt', { in: 1 }, () => { for (const z of [-.36, .36]) for (let i = 0; i < 7; i++) k.m(rod([-.8 + i * .27, -.85, z + .14], [-.8 + i * .27, .75, z + .14], .018), 'steel'); k.m(box(2.1, .06, 1.3, .02, .5), 'steel', [0, -.95, 0]); });
      for (const [id, x, n] of [['h1', -.62, 'Lewa grzałka'], ['h2', .62, 'Prawa grzałka']]) k.part(id, { name: n, at: [x, -.05, -.5], in: 1, broken: 1 }, () => { k.m(box(.9, 1.3, .04, .015, .4), 'ceramic'); k.m(tube(grid(18, i => [i % 2 ? .38 : -.38, -.55 + i * .065, -.04]), .016), 'copper', [0, 0, 0], [0, 0, 0], 9); for (const y of [-.6, .6]) k.m(box(.94, .06, .08, .02, .5), 'steel', [0, y, 0]); });
      k.part('termostat', { name: 'Termostat', at: [0, -.72, -.55], in: 1, broken: 1, oil: 1 }, () => { k.m(box(.3, .3, .14), 'black'); k.m(box(.05, .5, .03, .01, 1), 'copper', [.08, .25, -.05]); k.m(cyl(.05, .08), 'brass', [-.06, .02, -.09], AZ); });
      k.part('sprezyna', { name: 'Sprężyna wyrzutnika', at: [0, .15, -.56], in: 1, broken: 1, oil: 1 }, () => { k.m(coil(.09, .024, 1, 11), 'steel'); k.m(sph(.07), 'brass', [0, .52, 0]); });
      for (const [id, z] of [['grzanka1', -.36], ['grzanka2', .36]]) k.part(id, { at: [0, 0, z], in: 1 }, () => { k.m(box(1.5, 1.4, .2, .09, .3), 'bread'); });
    },
    run(p, t) { const j = Math.max(0, t - 1.2), y = j ? .75 * (1 - Math.exp(-j * 5) * Math.cos(j * 12)) : -.02 * t; p.grzanka1.g.position.y = p.grzanka2.g.position.y = y; p.dzwignia.g.position.y = p.dzwignia.home.y - (j ? .9 * Math.exp(-j * 9) : .9 * Math.min(1, t * 2)); },
  },
];
