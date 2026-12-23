import { cyl, ring, dome, sph, tor, tube, rod, box, shell, extr, merge, around, lathe, coil, H, AX, AZ, AZb } from '../kit.js';
import { lever, dial } from './wnetrza.js';
const grid = (n, f) => [...Array(n)].map((_, i) => f(i));
const shield = (w, h) => s => { s.moveTo(-w, h * .62); s.quadraticCurveTo(-w, h * .8, -w * .8, h * .8); s.lineTo(w * .8, h * .8); s.quadraticCurveTo(w, h * .8, w, h * .62); s.bezierCurveTo(w * 1.02, -h * .2, w * .62, -h * .78, 0, -h); s.bezierCurveTo(-w * .62, -h * .78, -w * 1.02, -h * .2, -w, h * .62); };
const rim = (w, h, n = 40) => { const p = []; for (let i = 0; i < n; i++) { const t = i / n; if (t < .3) { const u = t / .3 * 2 - 1; p.push([u * w * .92, h * .8, 0]); } else { const u = (t - .3) / .7, a = u * Math.PI, x = Math.cos(a), y = Math.sin(a); p.push([w * Math.sign(x) * Math.abs(x) ** .8, h * .62 - (h * 1.62) * y ** 1.25, 0]); } } return p; };

export default [
  {
    id: 'klodka', cat: 'sekret', nopaint: 1, name: 'Kłódka kolejowa', rareName: 'Kłódka z celi numer siedem', value: 175, raw: 'steel', view: [-.32, .16], open: [0, .1], sound: 'unlock',
    variants: [{ name: 'Kłódka kolejowa' }, { name: 'Kłódka skarbcowa', mats: { mosiadz: 'chrome', bronze: 'steel', iron: 'gold' } }, { name: 'Kłódka więzienna', mats: { mosiadz: 'iron', bronze: 'black' } }, { name: 'Kłódka portowa', mats: { mosiadz: 'patina', bronze: 'copper', iron: 'bronze' } }],
    build(k) {
      const W = 1.35, L = 1.55, Y = -.55;
      k.part('korpus', { name: 'Korpus' }, () => {
        k.m(extr(shield(W, L), .14, { bevel: .04 }), 'mosiadz', [0, Y, -.42]); for (const z of [-.28, -.08, .12, .3]) k.m(tube(rim(W * .97, L * .97), .12, true), 'mosiadz', [0, Y, z]);
        for (const x of [-.68, .68]) k.m(cyl(.26, .24), 'bronze', [x, Y + L * .82, -.02]); for (let i = 0; i < 10; i++) k.m(sph(.05), 'iron', [(i - 4.5) * .2, Y + L * .7, -.52]);
      });
      k.part('palak', { name: 'Kabłąk', at: [0, Y + L * .82, -.02] }, () => { k.m(tube([[-.68, -.1, 0], [-.68, .55, 0], [-.6, 1, 0], [-.32, 1.28, 0], [0, 1.36, 0], [.32, 1.28, 0], [.6, 1, 0], [.68, .55, 0], [.68, -.1, 0]], .165, false, 14), 'iron'); });
      k.part('plyta', { name: 'Płyta czołowa', at: [0, Y, .42], cover: [0, 0, 1] }, () => {
        k.m(extr(shield(W, L), .14, { bevel: .05 }), 'mosiadz'); k.m(tube(rim(W * .8, L * .8), .025, true), 'bronze', [0, 0, .08]); k.m(extr(shield(.3, .42), .05, { bevel: .015 }), 'bronze', [0, -.5, .08]); k.m(cyl(.075, .05), 'black', [0, -.42, .1], AZ); k.m(box(.06, .26, .05, .01, 1), 'black', [0, -.56, .1]);
        k.m(box(1.3, .34, .04, .02, .4), 'bronze', [0, .5, .08]); k.decal('kolej', 1.2, .3, g => { g.fillStyle = '#14100c'; g.font = '800 19px Georgia,serif'; g.fillText('No 1147', 50, 13.5); }, [0, .5, .104], [0, 0, 0], false); for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; k.m(sph(.032), 'iron', [.52 * Math.cos(a), -.02 + .3 * Math.sin(a) - .0, .08]); }
      });
      for (const [x, y] of [[-1.02, .92], [1.02, .92], [-.78, -.42], [.78, -.42]]) k.fix('screw', 'plyta', [x, Y + y, .51], [0, 0, 1], .85);
      k.frame('front', [0, Y, -.33], { m: .04 }); const T = { worn: 'wytarta, przepuszcza każdy klucz', bent: 'zgięta, nie wraca na miejsce', dust: 'zapchana rdzawym pyłem', bits: 'ktoś wsypał tu opiłki' };
      k.base('dno', () => { k.m(extr(shield(W * .88, L * .88), .03, { bevel: .008 }), 'iron', [0, 0, -.02]); for (const u of [-.52, 0, .52]) for (const s of [-1, 1]) k.m(box(.04, 1.15, .22, .01, .5), 'steel', [u + s * .2, .28, .1]); });
      k.mp('klucz', 'Klucz', 'key', [0, -.78, .16], { R: .4, must: 'key', does: 'Podnosi każdą zapadkę dokładnie tyle, ile trzeba' }, () => { k.m(cyl(.06, .3), 'steel', [0, 0, .06], AZ); k.m(ring(.2, .07, .08), 'bronze', [0, 0, .02], AZ); k.m(box(.07, .3, .1, .02, .6), 'steel', [0, .15, .12]); for (let i = 0; i < 4; i++) k.m(box(.12, .035, .1, .008, 1), 'steel', [.05, .06 + i * .07, .12]); });
      k.mp('tuleja', 'Tuleja zamka', 'shaft', [0, -.47, .12], { from: 'klucz', R: .22, spin: { axis: 'z', rate: 1 }, can: ['dry', 'dust'], txt: T, does: 'Obraca się razem z kluczem' }, () => { k.m(ring(.19, .09, .16), 'bronze', [0, 0, 0], AZ); k.m(around(box(.05, .06, .14, .01, 1), 10, .19), 'bronze', [0, 0, 0], AZ, 10); });
      ['Lewa', 'Środkowa', 'Prawa'].forEach((n, i) => {
        const u = (i - 1) * .52; k.mp('z' + i, `${n} zapadka`, 'shaft', [u, .1, .14], { from: 'tuleja', R: .24, slide: [0, .07, 0], can: [['dry', 'worn'], ['bent', 'dry'], ['dust', 'worn', 'bits']][i], txt: T, does: 'Musi stanąć równo z pozostałymi' }, () => { k.m(box(.26, .62, .1, .03, .5), 'bronze'); k.m(box(.27, .06, .12, .01, 1), 'steel', [0, -.02 + i * .07, 0]); k.m(cyl(.05, .13), 'iron', [0, .2, 0], AZ); k.m(cyl(.09, .1, .02), 'bronze', [0, -.35, 0]); });
        k.spring('s' + i, `Sprężynka ${['lewa', 'środkowa', 'prawa'][i]}`, [u, .6, .14], .085, .3, 5, { from: 'z' + i, does: 'Spycha zapadkę w dół, gdy wyjmiesz klucz' });
      });
      k.mp('rygiel', 'Rygiel', 'shaft', [0, .93, .14], { from: ['s0', 's1', 's2'], R: .5, slide: [-.09, 0, 0], txt: { bent: 'skrzywiony, ktoś próbował łomem', ...T }, does: 'Wchodzi w nacięcia kabłąka i trzyma' }, () => { k.m(box(1.7, .16, .16, .04, .4), 'steel'); for (const x of [-.72, .72]) k.m(box(.16, .24, .14, .03, .6), 'iron', [x, .02, 0]); for (let i = 0; i < 6; i++) k.m(cyl(.02, .18), 'black', [-.4 + i * .16, 0, 0], AZ); });
    },
    run(p, t) { p.palak.g.position.y = p.palak.home.y + .42 * Math.min(1, Math.max(0, t - .5) * 5); },
  },
  {
    id: 'zapalniczka', cat: 'sekret', name: 'Grająca zapalniczka', rareName: 'Zapalniczka z planu spalonego filmu', value: 215, raw: 'steel', view: [-.42, .22], open: [Math.PI, .12], sound: 'lighter', glow: 1,
    variants: [{ name: 'Zapalniczka z walcem' }, { name: 'Zapalniczka z tangiem', mats: { gold: 'chrome' } }, { name: 'Zapalniczka z kołysanką', mats: { gold: 'copper' } }, { name: 'Zapalniczka z marszem', mats: { gold: 'bronze' } }],
    build(k) {
      k.part('obudowa', { name: 'Obudowa' }, () => {
        k.m(shell(2.5, 2.4, .96, .12, 'bt', .06), 'paint', [0, -.7, 0], [0, 0, 0], 4); for (const y of [-1.88, .46]) k.m(tube([[-1.24, y, .47], [0, y, .47], [1.24, y, .47]], .05), 'gold'); for (const x of [-1.25, 1.25]) for (const y of [-.7]) k.m(box(.08, 2.3, 1, .03), 'gold', [x, y, 0]);
        for (let i = 0; i < 9; i++) k.m(tube([[-1 + i * .25, -1.72, .5], [-1 + i * .25, -.7, .52], [-1 + i * .25, .3, .5]], .018), 'gold'); k.m(cyl(.5, .06), 'gold', [0, -.7, .5], AZ); k.m(cyl(.42, .05), 'black', [0, -.7, .53], AZ); k.m(extr(s => { s.absarc(0, 0, .3, .9, 5.4, false); s.absarc(.12, 0, .2, 5.2, 1.1, true); }, .04, { bevel: .01, fine: false }), 'gold', [0, -.7, .56]);
        k.m(box(2.44, .1, .92, .03), 'gold', [0, .5, 0]);
      });
      k.part('kominek', { name: 'Kominek' }, () => { k.m(box(.9, .5, .62, .05), 'chrome', [.45, .78, 0]); for (const z of [-.32, .32]) for (let i = 0; i < 6; i++) k.m(cyl(.045, .03), 'black', [.2 + (i % 3) * .25, .7 + (i > 2 ? .2 : 0), z], AZ); k.m(box(.24, .3, .4, .04), 'chrome', [-.22, .7, 0]); });
      k.part('kolko', { name: 'Kółko krzesiwa', at: [-.22, .98, 0], spin: { axis: 'z', rate: 6 } }, () => { k.m(cyl(.2, .24), 'iron', [0, 0, 0], AZ); k.m(around(box(.03, .26, .03, .006, 1), 18, .2), 'steel', [0, 0, 0], AZ, 18); });
      k.part('wieko', { name: 'Wieko', at: [1.24, .56, 0] }, () => { const r = [0, 0, -.5]; k.m(box(.1, 1.1, .94, .04), 'gold', [.3, .5, 0], r); k.m(box(.7, .1, .94, .04), 'paint', [.27, 1.08, 0], r); k.m(cyl(.08, .9), 'brass', [0, 0, 0], AZ); });
      k.part('plomien', { at: [.45, 1.05, 0], ghost: 1 }, () => { k.m(lathe([[0, -.05], [.14, .06], [.18, .25], [.1, .55], [0, .85]]), 'glow'); });
      k.part('plecy', { name: 'Tylna ścianka', at: [0, -.7, -.46], cover: [0, 0, -1] }, () => { k.m(box(2.36, 2.26, .1, .04), 'paint'); k.m(tor(.62, .03), 'gold', [0, 0, -.05]); for (let i = 0; i < 12; i++) k.m(cyl(.035, .03), 'black', [.42 * Math.cos(i * .524), .42 * Math.sin(i * .524), -.055], AZ); });
      for (const x of [-1.02, 1.02]) for (const y of [-1.68, .28]) k.fix('screw', 'plecy', [x, y, -.52], [0, 0, -1], .75);
      k.frame('back', [0, -.7, .3], { m: .04, ls: .085 });
      k.base('dno', () => { k.m(box(2.2, 2.1, .04, .015, .4), 'steel', [0, 0, -.06]); for (const x of [-.98, .98]) for (const y of [-.95, .95]) k.m(cyl(.045, .1), 'brass', [x, y, 0], AZ); });
      k.barrel('beben', 'Sprężyna melodii', { at: [.58, -.52], big: [20, 0], does: 'Nakręca się, gdy otwierasz wieko' });
      k.wheel('walk', 'Koło walca', { mesh: ['beben', 2.55], big: [14, 1], pin: [9, 0], does: 'Napędza walec i regulator' });
      k.mp('walec', 'Walec z melodią', 'shaft', [-.45, .28, .2], { from: 'walk', R: .3, spin: { axis: 'x', rate: .9 }, can: ['dry', 'dust', 'bent'], does: 'Cztery takty zapisane w kołkach' }, () => { k.m(cyl(.14, .8), 'brass', [0, 0, 0], AX); k.m(merge(grid(36, i => sph(.015).translate(-.36 + (i * 17 % 36) / 36 * .72, .145 * Math.cos(i * 2.4), .145 * Math.sin(i * 2.4)))), 'steel', [0, 0, 0], [0, 0, 0], 36); k.m(cyl(.035, .98), 'steel', [0, 0, 0], AX); });
      k.mp('grzebien', 'Grzebień', 'comb', [-.45, .64, .16], { from: 'walec', R: .3, does: 'Każdy ząb to jeden dźwięk' }, () => { k.m(box(.8, .16, .06, .015, .5), 'steel', [0, .08, 0]); for (let i = 0; i < 12; i++) k.m(box(.042, .16 + i * .006, .022, .006, 1), 'chrome', [-.35 + i * .064, -.07, 0]); for (const x of [-.28, .28]) k.m(cyl(.04, .05), 'brass', [x, .1, .05], AZ); });
      k.balance('regul', 'Regulator tempa', [-.62, -.62, .16], .2, { from: 'walk', f: 10, does: 'Pilnuje, żeby walc nie zmienił się w marsz' });
      k.spring('kamien', 'Sprężyna krzemienia', [.2, .62, .12], .07, .5, 7, { does: 'Dociska krzemień do kółka' });
      k.mp('zawor', 'Zawór paliwa', 'dial', [.72, .22, .06], { from: 'kamien', turn: 1, R: .17, does: 'Ustawia wysokość płomienia' }, () => { k.m(cyl(.16, .1), 'brass', [0, 0, 0], AZ); k.m(around(box(.03, .1, .03, .006, 1), 12, .16), 'brass', [0, 0, 0], AZ, 12); k.m(box(.2, .03, .03, .005, 1), 'black', [0, 0, .06]); });
      k.plug('knot', 'Knot', [.72, .72, .1], { from: 'zawor', R: .2, does: 'Pije benzynę i czeka na iskrę' }, () => { k.m(cyl(.09, .34), 'white'); k.m(cyl(.12, .1), 'brass', [0, -.16, 0]); k.m(ring(.13, .08, .04), 'steel', [0, .1, 0]); });
    },
  },
  {
    id: 'tasownica', cat: 'sekret', name: 'Tasownica z kasyna', rareName: 'Tasownica ze stołu numer trzynaście', value: 250, raw: 'steel', view: [-.45, .34], open: [0, .1], sound: 'cards',
    build(k) {
      const card = (n, x, y, z, t = 0) => { for (let i = 0; i < n; i++) k.m(box(.92, .022, 1.3, .006, .6), 'white', [x + (i * 7 % 5) * .008, y + i * .032, z + (i * 3 % 5) * .008], [0, (i % 3 - 1) * .02, t]); };
      k.part('skrzynia', { name: 'Skrzynia' }, () => { k.m(shell(3.6, 1.7, 1.7, .12, 'f', .05), 'paint', [0, -.75, 0], [0, 0, 0], 5); k.m(box(3.86, .16, 1.94, .06), 'black', [0, -1.66, 0]); for (const x of [-1, 1]) for (const z of [-1, 1]) { k.m(sph(.13), 'gold', [x * 1.68, -1.8, z * .74]); k.m(box(.09, 1.6, .09, .03), 'gold', [x * 1.8, -.75, z * .85]); } });
      k.part('tacki', { name: 'Tacki na karty' }, () => { for (const s of [-1, 1]) { k.m(box(1.2, .06, 1.46, .02), 'chrome', [s * 1.1, .2, 0], [0, 0, s * .3]); for (const z of [-.72, .72]) k.m(box(1.2, .5, .05, .02), 'chrome', [s * 1.1, .42, z], [0, 0, s * .3]); k.m(cyl(.1, 1.36), 'rubber', [s * .5, .12, 0], AZ); } k.m(box(1.0, .05, 1.4, .02), 'velvet', [0, .13, 0]); });
      k.part('talia', { name: 'Talia' }, () => { card(12, -1.12, .27, 0, -.3); card(9, 1.12, .27, 0, .3); k.decal('dama', .8, 1.16, g => { g.fillStyle = '#7f1d1c'; g.fillRect(4, 4, 92, 137); g.strokeStyle = '#e9e0cd'; g.lineWidth = 2; g.strokeRect(9, 9, 82, 127); for (let y = 0; y < 9; y++) for (let x = 0; x < 6; x++) { g.beginPath(); g.moveTo(20 + x * 12, 15 + y * 14); g.lineTo(26 + x * 12, 22 + y * 14); g.lineTo(20 + x * 12, 29 + y * 14); g.lineTo(14 + x * 12, 22 + y * 14); g.closePath(); g.stroke(); } }, [1.2 - 0, .585, 0], [-H, .3, 0], false); });
      k.part('korba', { name: 'Korba', at: [1.86, -.6, 0], spin: { axis: 'x', rate: 4 } }, () => { k.m(cyl(.17, .12), 'gold', [0, 0, 0], AX); k.m(cyl(.05, .3), 'chrome', [.14, 0, 0], AX); k.m(rod([.28, 0, 0], [.28, .62, 0], .055), 'chrome'); k.m(cyl(.05, .34), 'chrome', [.44, .62, 0], AX); k.m(sph(.14), 'black', [.66, .62, 0]); });
      k.part('front', { name: 'Płyta przednia', at: [0, -.75, .84], cover: [0, 0, 1] }, () => { k.m(box(3.4, 1.52, .1, .04), 'paint'); k.m(box(2.5, .8, .05, .02), 'black', [0, 0, .05]); k.m(tube([[-1.25, -.4, 0], [1.25, -.4, 0], [1.25, .4, 0], [-1.25, .4, 0]], .025, true), 'gold', [0, 0, .08]); k.decal('kasyno', 2.3, .7, g => { g.fillStyle = '#c99a3c'; g.font = '700 13px Georgia,serif'; g.fillText('KASYNO', 50, 11); g.font = '600 7px Georgia,serif'; g.fillText('POD RZEKĄ', 50, 22); g.fillText('♠   ♦', 14, 16); g.fillText('♣   ♥', 86, 16); }, [0, 0, .08], [0, 0, 0], false); });
      for (const x of [-1.52, 1.52]) for (const y of [-.56, .56]) k.fix('screw', 'front', [x, -.75 + y, .9], [0, 0, 1], .85);
      k.frame('front', [0, -.75, -.1], { m: .045, ls: .1 });
      k.base('tyl', () => { k.m(box(3.3, 1.44, .05, .02, .4), 'iron', [0, 0, -.08]); for (const x of [-1.5, 1.5]) for (const y of [-.6, .6]) k.m(cyl(.05, .12), 'brass', [x, y, 0], AZ); });
      k.wheel('kor', 'Koło korby', { at: [1.12, -.2], big: [20, 0], rate: 1.6, does: 'Odbiera obrót korby' });
      k.wheel('roz', 'Koło rozdzielcze', { mesh: ['kor', 2.95], big: [16, 1], pin: [9, 0], does: 'Dzieli napęd na lewą i prawą talię' });
      k.wheel('prawy', 'Koło prawej rolki', { mesh: ['roz', 1.3], big: [10, 1], mat: 'steel', does: 'Zrzuca karty z prawej tacki' });
      k.wheel('posr', 'Koło pośrednie', { mesh: ['roz', 3.35], big: [14, 1], pin: [8, 2], does: 'Odwraca kierunek dla lewej strony' });
      k.wheel('lewy', 'Koło lewej rolki', { mesh: ['posr', 2.35], big: [12, 2], mat: 'steel', does: 'Zrzuca karty z lewej tacki' });
      k.spring('dol', 'Sprężyna lewej tacki', [-1.42, .1, .14], .09, .62, 7, { from: 'lewy', does: 'Dociska talię do rolki' });
      k.spring('dop', 'Sprężyna prawej tacki', [1.46, .42, .14], .08, .36, 5, { from: 'prawy', does: 'Dociska talię do rolki' });
      k.mp('rozdz', 'Grzebień rozdzielacza', 'comb', [-.98, -.44, .12], { from: ['dol', 'dop'], R: .32, does: 'Przepuszcza po jednej karcie na raz' }, () => { k.m(box(.8, .08, .1, .02, .5), 'steel'); for (let i = 0; i < 10; i++) k.m(box(.03, .2, .06, .008, 1), 'chrome', [-.34 + i * .075, .13, .02]); });
      dial(k, 'licz', 'Licznik rozdań', [.42, .48, .05], .17, { from: 'prawy', does: 'Kasyno chciało wiedzieć, ile razy' });
      lever(k, 'hamul', 'Hamulec stołu', [-.32, -.56, .1], [[0, 0, 0], [.18, .04, 0], [.36, -.03, 0]], { from: 'posr', does: 'Krupier zatrzymywał nim grę. Czasem w porę' });
    },
  },
];
