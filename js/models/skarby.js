import { lathe, cyl, ring, cup, dome, sph, tor, tube, rod, coil, spiral, box, shell, extr, gearGeo, merge, around, H, AX, AZ, AZb } from '../kit.js';
import { clockFace } from './dom.js';
const grid = (n, f) => [...Array(n)].map((_, i) => f(i));

export default [
  {
    id: 'zegarek', cat: 'skarby', name: 'Zegarek kieszonkowy', rareName: 'Zegarek zawiadowcy z Orient Expressu', value: 560, raw: 'steel', view: [-.35, .2], open: [Math.PI, .1], sound: 'tick',
    stories: ['Zatrzymał się dokładnie w chwili, gdy ktoś powiedział „tak”. Właściciel nigdy go nie nakręcił.', 'Wygrany w szachy od kapitana żeglugi rzecznej. Zawsze spieszył się o cztery minuty.'],
    rareStory: 'Według niego ruszały najsłynniejsze pociągi Europy. Punktualnie, co do sekundy.',
    build(k) {
      const Y = -.35;
      k.part('koperta', { name: 'Koperta' }, () => {
        k.m(lathe([[0, .16], [1.42, .16], [1.42, -.3], [1.52, -.3], [1.6, -.12], [1.6, .16], [1.5, .34], [1.36, .4], [1.34, .2], [0, .2]]), 'gold', [0, Y, 0], AZ); k.m(around(sph(.04), 40, 1.6, 0), 'gold', [0, Y, .02], AZ, 40);
        k.m(cyl(.2, .22), 'gold', [0, Y + 1.68, 0]);
      });
      k.part('koronka', { name: 'Koronka', at: [0, Y + 1.88, 0], spin: { axis: 'y', rate: 1 } }, () => { k.m(cyl(.24, .26, .2), 'gold'); k.m(around(box(.03, .24, .04, .01, 1), 18, .23), 'gold', [0, 0, 0], [0, 0, 0], 18); k.m(dome(.18, .1), 'gold', [0, .12, 0]); });
      k.part('ucho', { name: 'Uszko z łańcuszkiem', at: [0, Y + 2.05, 0] }, () => { k.m(tor(.36, .055), 'gold', [0, .05, 0]); for (let i = 0; i < 9; i++) k.m(tor(.11, .032), 'gold', [.42 + i * .15, .2 - .16 * Math.sin(i * .42), .02], [i % 2 ? H : 0, 0, 0]); });
      k.part('tarcza', { name: 'Tarcza', at: [0, Y, .24] }, () => {
        k.m(cyl(1.32, .04), 'cream', [0, 0, 0], AZ); k.decal('zeg', 2.56, 2.56, g => { clockFace(true)(g); g.strokeStyle = '#33241b'; g.lineWidth = .6; g.beginPath(); g.arc(50, 70, 9, 0, 7); g.stroke(); for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; g.beginPath(); g.moveTo(50 + 9 * Math.cos(a), 70 + 9 * Math.sin(a)); g.lineTo(50 + 7 * Math.cos(a), 70 + 7 * Math.sin(a)); g.stroke(); } }, [0, 0, .025]);
      });
      const hand = (l, w) => extr(s => { s.moveTo(-w * .5, -.12); s.lineTo(w * .5, -.12); s.lineTo(w * .4, l * .5); s.quadraticCurveTo(w * 2.4, l * .66, 0, l); s.quadraticCurveTo(-w * 2.4, l * .66, -w * .4, l * .5); }, .02, { bevel: .005, fine: false });
      k.part('godzinowa', { name: 'Wskazówka godzinowa', at: [0, Y, .3], spin: { axis: 'z', rate: -.15 } }, () => k.m(hand(.66, .07), 'blue', [0, 0, 0], [0, 0, 1.0]));
      k.part('minutowa', { name: 'Wskazówka minutowa', at: [0, Y, .33], spin: { axis: 'z', rate: -1.2 } }, () => { k.m(hand(1.04, .055), 'blue', [0, 0, 0], [0, 0, -1.05]); k.m(cyl(.06, .05), 'gold', [0, 0, .01], AZ); });
      k.part('sekundnik', { name: 'Sekundnik', at: [0, Y - .51, .28], tick: 1 }, () => { k.m(box(.018, .24, .015, .005, 1), 'red', [0, .08, 0]); k.m(cyl(.03, .03), 'gold', [0, 0, 0], AZ); });
      k.part('szybka', {}, () => k.m(lathe([[0, 0], [1.34, 0], [1.2, .08], [.7, .15], [0, .18]]), 'glass', [0, Y, .32], AZ));
      k.part('dekiel', { name: 'Dekiel', at: [0, Y, -.3], cover: [0, 0, -1] }, () => { k.m(lathe([[0, 0], [1.5, 0], [1.44, .08], [1.1, .15], [.6, .19], [0, .2]]), 'gold', [0, 0, 0], AZb); k.m(tor(1.05, .025), 'gold', [0, 0, -.17]); k.m(tor(.62, .02), 'gold', [0, 0, -.2]); for (let i = 0; i < 8; i++) k.m(sph(.05), 'gold', [.84 * Math.cos(i * .785), .84 * Math.sin(i * .785), -.18]); k.m(extr(grid(10, i => [(i % 2 ? .2 : .44) * Math.cos(i * .628 + H), (i % 2 ? .2 : .44) * Math.sin(i * .628 + H)]), .04, { bevel: .01 }), 'gold', [0, 0, -.21]); });
      for (let i = 0; i < 6; i++) { const a = i * 1.047 + .52; k.fix('screw', 'dekiel', [1.3 * Math.cos(a), Y + 1.3 * Math.sin(a), -.4], [Math.cos(a) * .3, Math.sin(a) * .3, -1], .7); }
      k.part('mechanizm', { in: 1 }, () => { k.m(cyl(1.38, .05), 'steel', [0, Y, .08], AZ); for (let i = 0; i < 6; i++) k.m(cyl(.05, .2), 'brass', [1.2 * Math.cos(i * 1.047), Y + 1.2 * Math.sin(i * 1.047), 0], AZ); });
      k.gear('g1', 'Koło naciągowe', [-.42, Y + .55, -.02], .46, 26, { th: .07, broken: 1, rate: .5 }); k.gear('g2', 'Koło środkowe', [.35, Y + .42, -.04], .36, 22, { th: .06, mat: 'gold', broken: 1, rate: -.8 }); k.gear('g3', 'Koło trzecie', [.72, Y - .15, -.02], .29, 18, { th: .06, broken: 1, rate: 1.4 }); k.gear('g4', 'Koło sekundowe', [.3, Y - .62, -.04], .27, 16, { th: .05, mat: 'gold', broken: 1, rate: -2.2 });
      k.part('balans', { name: 'Koło balansowe', at: [-.5, Y - .42, -.1], in: 1, broken: 1, oil: 1, swing: 8 }, () => { k.m(tor(.4, .035), 'gold'); k.m(box(.8, .06, .03, .01, 1), 'gold'); k.m(around(sph(.035), 10, .42), 'gold', [0, 0, 0], AZ, 10); k.m(spiral(.05, .27, .012, 5), 'blue', [0, 0, -.05], AZ); k.m(cyl(.035, .2), 'steel', [0, 0, 0], AZ); });
      k.part('rubiny', { in: 1 }, () => { for (const [x, y] of [[-.42, .55], [.35, .42], [.72, -.15], [.3, -.62], [-.02, -.02], [.0, 1.05], [-.98, .1]]) { k.m(ring(.09, .05, .03), 'gold', [x, Y + y, -.13], AZ); k.m(sph(.05), 'ruby', [x, Y + y, -.13]); } });
      k.part('mostek', { name: 'Mostek', at: [-.98, Y - .1, -.03], in: 1, oil: 0 }, () => { k.m(box(.2, .5, .05, .02, .4), 'steel', [0, .1, 0]); });
    },
    run() { },
  },
  {
    id: 'pozytywka', cat: 'skarby', name: 'Pozytywka z baletnicą', rareName: 'Pozytywka z wiedeńskiej wystawy', value: 700, raw: 'wood', view: [-.5, .42], open: [-.35, 1.0], sound: 'musicbox',
    stories: ['Grała kołysankę trzem pokoleniom. Każde twierdzi, że to o nim.', 'Ktoś ukrył w niej bilet do kina i nigdy nie powiedział, z kim był na seansie.'],
    rareStory: 'Zdobyła złoty medal w 1889 roku. Melodii nie ma w żadnym zapisie nutowym.',
    build(k) {
      k.part('szkatulka', { name: 'Szkatułka' }, () => {
        k.m(shell(2.9, 1.2, 2.2, .13, 't', .05), 'paint', [0, -1.15, 0], [0, 0, 0], 5); k.m(box(3.1, .14, 2.4, .06), 'paint', [0, -1.78, 0]);
        for (const x of [-1, 1]) for (const z of [-1, 1]) { k.m(sph(.14), 'gold', [x * 1.38, -1.92, z * 1.02]); k.m(box(.1, 1.1, .1, .03), 'gold', [x * 1.44, -1.15, z * 1.09]); }
        k.m(tube([[-.9, -1.15, 1.12], [-.6, -.92, 1.12], [-.3, -1.15, 1.12], [-.6, -1.35, 1.12], [-.72, -1.2, 1.12]], .03), 'gold'); k.m(tube([[.9, -1.15, 1.12], [.6, -.92, 1.12], [.3, -1.15, 1.12], [.6, -1.35, 1.12], [.72, -1.2, 1.12]], .03), 'gold'); k.m(cyl(.2, .06), 'gold', [0, -1.12, 1.11], AZ); k.m(cyl(.05, .05), 'black', [0, -1.1, 1.15], AZ); k.m(box(.04, .14, .04, .01, 1), 'black', [0, -1.17, 1.13]);
      });
      k.part('wieko', { name: 'Wieko', at: [0, -.52, -1.08] }, () => { const r = [-.22, 0, 0], q = (x, y, z) => [x, y * Math.cos(.22) + z * .218, -y * .218 + z]; k.m(box(2.9, 2.1, .16, .05), 'paint', q(0, 1.05, 0), r); k.m(box(2.6, 1.8, .03, .01), 'velvet', q(0, 1.05, .09), r); k.m(box(2.1, 1.4, .03, .01), 'window', q(0, 1.05, .11), r); for (const y of [.33, 1.77]) k.m(box(2.2, .06, .06, .02), 'gold', q(0, y, .12), r); for (const x of [-1.08, 1.08]) k.m(box(.06, 1.5, .06, .02), 'gold', q(x, 1.05, .12), r); for (const x of [-.9, .9]) k.m(cyl(.06, .4), 'brass', [x, 0, 0], AX); });
      k.part('korbka', { name: 'Korbka', at: [1.52, -1.15, 0], spin: { axis: 'x', rate: 2.5 } }, () => { k.m(cyl(.13, .08), 'gold', [0, 0, 0], AX); k.m(cyl(.045, .4), 'gold', [.15, 0, 0], AX); k.m(rod([.33, 0, 0], [.33, .42, 0], .045), 'gold'); k.m(cyl(.04, .3), 'gold', [.45, .42, 0], AX); k.m(sph(.1), 'cream', [.6, .42, 0]); });
      k.part('pokrywa', { name: 'Płyta z podestem', at: [0, -.6, 0], cover: [0, 1, 0], after: ['baletnica'] }, () => { k.m(box(2.6, .08, 1.9, .03), 'velvet'); k.m(ring(.62, .5, .07), 'gold', [0, .05, .1]); k.m(cyl(.5, .06), 'chrome', [0, .06, .1]); });
      for (const x of [-1.12, 1.12]) for (const z of [-.78, .78]) k.fix('peg', 'pokrywa', [x, -.54, z], [0, 1, 0], .9);
      k.part('baletnica', { name: 'Baletnica', at: [0, -.5, .1], cover: [0, 1, 0], spin: { axis: 'y', rate: 2 } }, () => {
        k.m(cyl(.05, .1), 'gold', [0, .03, 0]); k.m(tube([[0, .05, 0], [.02, .35, 0], [0, .62, 0]], .05), 'skin'); k.m(cyl(.04, .14, .06), 'pink', [0, .1, 0]); k.m(tube([[0, .6, 0], [.18, .42, .03], [.02, .34, .05]], .045), 'skin');
        k.m(lathe([[.05, .62], [.52, .56], [.6, .6], [.4, .72], [.14, .8]]), 'white'); k.m(lathe([[.05, .68], [.42, .66], [.46, .7], [.28, .8], [.12, .84]]), 'pink'); k.m(lathe([[.1, .78], [.09, .9], [.13, 1.04], [.07, 1.12], [0, 1.13]]), 'pink');
        k.m(cyl(.04, .1), 'skin', [0, 1.15, 0]); k.m(sph(.12), 'skin', [0, 1.3, 0]); k.m(sph(.125), 'hair', [0, 1.33, -.025]); k.m(sph(.06), 'hair', [0, 1.46, -.05]);
        for (const x of [-1, 1]) k.m(tube([[x * .11, 1.06, 0], [x * .28, 1.25, .02], [x * .22, 1.5, .04], [x * .04, 1.62, .05]], .032), 'skin');
      });
      k.part('spod', { in: 1 }, () => { k.m(box(2.5, .08, 1.8, .02, .4), 'brass', [0, -1.42, 0]); for (const x of [-.95, .55]) k.m(box(.08, .5, .3, .02, .4), 'steel', [x, -1.15, -.35]); });
      k.part('walec', { name: 'Walec z kołkami', at: [-.2, -1.05, -.35], in: 1, broken: 1, oil: 1, spin: { axis: 'x', rate: 1 } }, () => { k.m(cyl(.27, 1.3), 'brass', [0, 0, 0], AX); const p = []; for (let i = 0; i < 70; i++) { const a = i * 2.4, x = -.6 + (i * 37 % 70) / 70 * 1.2; p.push(sph(.022).translate(x, .28 * Math.cos(a), .28 * Math.sin(a))); } k.m(merge(p), 'steel', [0, 0, 0], [0, 0, 0], 70); k.m(cyl(.06, 1.6), 'steel', [0, 0, 0], AX); });
      k.part('grzebien', { name: 'Grzebień', at: [-.2, -1.1, .22], in: 1, broken: 1 }, () => { k.m(box(1.4, .08, .3, .02, .4), 'steel', [0, 0, .12]); for (let i = 0; i < 18; i++) k.m(box(.05, .03, .3 + i * .008, .008, 1), 'chrome', [-.61 + i * .072, .02, -.14]); for (const x of [-.5, 0, .5]) k.m(cyl(.06, .05), 'brass', [x, .06, .15]); });
      k.gear('g1', 'Koło walca', [.75, -1.05, -.35], .33, 18, { axis: 'x', broken: 1, rate: 1 }); k.gear('g2', 'Koło napędu', [.98, -1.2, .3], .27, 14, { axis: 'y', mat: 'steel', broken: 1, rate: -1.5 });
      k.part('beben', { name: 'Bęben sprężyny', at: [-1.0, -1.2, .5], in: 1, broken: 1, oil: 1 }, () => { k.m(ring(.26, .21, .22), 'brass'); k.m(spiral(.05, .2, .02, 5), 'steel', [0, .06, 0]); k.m(cyl(.05, .34), 'steel'); });
      k.part('regulator', { name: 'Regulator tempa', at: [.45, -1.15, .62], in: 1, broken: 1, spin: { axis: 'y', rate: 9 } }, () => { k.m(cyl(.03, .4), 'steel'); for (const x of [-1, 1]) k.m(box(.2, .16, .02, .006, 1), 'copper', [x * .12, .08, 0]); k.m(cyl(.08, .06), 'brass', [0, -.16, 0]); });
    },
    run() { },
  },
  {
    id: 'samochodzik', cat: 'skarby', name: 'Blaszany samochodzik', rareName: 'Samochodzik z witryny Domu Towarowego', value: 850, raw: 'steel', view: [-.7, .32], open: [-.6, .75], sound: 'car',
    stories: ['Wygrał wszystkie wyścigi na dywanie w latach 1956–1961. Potem właściciel poszedł do liceum.', 'Znaleziony za kaflowym piecem. Szukało go troje dzieci i jeden bardzo smutny tata.'],
    rareStory: 'Jedyny egzemplarz z wystawy. Pół miasta przyklejało nosy do szyby, żeby go zobaczyć.',
    build(k) {
      // przód auta to +x
      k.part('podwozie', { name: 'Podwozie' }, () => { k.m(box(3.9, .12, 1.5, .05), 'black', [0, -.72, 0]); for (const x of [-1, 1]) { k.m(box(.14, .16, 1.75, .06), 'chrome', [x * 2.02, -.62, 0]); for (const z of [-.45, .45]) k.m(box(.12, .28, .1, .04), 'chrome', [x * 2.06, -.6, z]); } for (const x of [-1.2, 1.2]) k.m(cyl(.05, 1.6), 'steel', [x, -.74, 0], AZ); for (const z of [-1, 1]) k.m(box(1.5, .09, .16, .04), 'chrome', [0, -.68, z * .84]); });
      for (const [id, x, z] of [['k1', 1.2, 1], ['k2', 1.2, -1], ['k3', -1.2, 1], ['k4', -1.2, -1]]) k.part(id, { name: 'Koło', at: [x, -.74, z * .82], spin: { axis: 'z', rate: -8 } }, () => { k.m(lathe([[.2, -.13], [.38, -.13], [.44, -.07], [.44, .07], [.38, .13], [.2, .13]]), 'rubber', [0, 0, 0], AZ); k.m(ring(.3, .24, .28), 'white', [0, 0, 0], AZ); k.m(cyl(.24, .24), 'steel', [0, 0, 0], AZ); k.m(sph(.13), 'chrome', [0, 0, z * .1]); for (let i = 0; i < 5; i++) k.m(cyl(.028, .28), 'iron', [.17 * Math.cos(i * 1.257), .17 * Math.sin(i * 1.257), 0], AZ); });
      k.part('karoseria', { name: 'Karoseria', at: [0, 0, 0], cover: [0, 1, 0], after: ['kluczyk'] }, () => {
        const arch = (s, x) => { s.lineTo(x + .54, -.62); s.absarc(x, -.68, .54, .1, Math.PI - .1, false); };
        const side = s => { s.moveTo(-2, -.62); s.bezierCurveTo(-2.06, -.2, -1.95, .02, -1.5, .08); s.lineTo(1.3, .06); s.bezierCurveTo(1.85, 0, 2.02, -.25, 2, -.62); arch(s, 1.2); arch(s, -1.2); };
        for (const z of [-.76, .76]) k.m(extr(side, .14, { bevel: .05 }), 'paint', [0, 0, z]);
        k.m(tube([[-1.94, -.5, 0], [-1.95, -.2, 0], [-1.78, .02, 0], [-1.45, .09, 0]], .02), 'chrome');
        const skin = pts => { const g = []; for (let i = 1; i < pts.length; i++) { const [a, b] = pts[i - 1], [c, d] = pts[i], l = Math.hypot(c - a, d - b); g.push(box(l + .05, .1, 1.5, .04).rotateZ(Math.atan2(d - b, c - a)).translate((a + c) / 2, (b + d) / 2, 0)); } return merge(g); };
        k.m(skin([[-1.98, -.6], [-1.98, -.25], [-1.82, -.02], [-1.45, .06]]), 'paint'); k.m(skin([[.62, .06], [1.3, .04], [1.72, -.05], [1.95, -.28], [1.98, -.6]]), 'paint');
        k.m(extr(s => { s.moveTo(-1.48, .04); s.bezierCurveTo(-1.2, .62, -.95, .84, -.5, .86); s.lineTo(.05, .86); s.bezierCurveTo(.4, .84, .6, .5, .82, .04); }, 1.3, { bevel: .14 }), 'paint');
        const win = [[-1.08, .16], [-.32, .16], [-.32, .7], [-.55, .7], [-.85, .56]], win2 = [[-.2, .16], [.6, .16], [.38, .56], [.05, .7], [-.2, .7]]; for (const z of [-.655, .655]) for (const w of [win, win2]) k.m(extr(w, .04, { bevel: .015 }), 'window', [0, 0, z]);
        k.m(box(.04, .6, 1.02, .015), 'window', [.62, .46, 0], [0, 0, .5]); k.m(box(.04, .6, 1.02, .015), 'window', [-1.27, .44, 0], [0, 0, -.55]);
        for (const z of [-.5, .5]) { k.m(sph(.17), 'white', [1.92, -.16, z]); k.m(tor(.17, .035), 'chrome', [1.93, -.16, z], [0, H, 0]); k.m(sph(.08), 'red', [-1.99, -.25, z]); }
        for (let i = 0; i < 4; i++) k.m(box(.05, .035, .5, .012), 'chrome', [2.02, -.42 + i * .08, 0]); k.m(tube([[.75, .13, 0], [1.3, .11, 0], [1.75, .02, 0]], .025), 'chrome'); for (const z of [-.87, .87]) { k.m(box(3.4, .05, .04, .015), 'white', [0, -.08, z * .965]); k.m(box(.2, .04, .05, .015), 'chrome', [-.1, .0, z * .97]); }
        for (const s of [-1, 1]) { k.m(cyl(.24, .03), 'white', [0, -.3, s * .84], AZ); k.decal('siedem' + (s > 0 ? 'a' : 'b'), .46, .46, g => { g.fillStyle = '#33241b'; g.font = '800 70px "Baloo 2",sans-serif'; g.fillText('7', 50, 56); }, [0, -.3, s * .86], [0, s > 0 ? 0 : Math.PI, 0]); }
      });
      for (const [x, z] of [[1.72, .72], [1.72, -.72], [-1.72, .72], [-1.72, -.72]]) k.fix('screw', 'karoseria', [x, x > 0 ? .02 : .08, z], [Math.sign(x) * .25, 1, 0], .8);
      k.part('kluczyk', { name: 'Kluczyk', at: [-.45, .92, 0], cover: [0, 1, 0], spin: { axis: 'y', rate: 2.5 } }, () => { k.m(cyl(.05, .6), 'brass', [0, .2, 0]); k.m(cyl(.11, .08), 'brass', [0, 0, 0]); for (const x of [-1, 1]) k.m(tor(.2, .055), 'brass', [x * .22, .62, 0]); });
      k.fix('nut', 'kluczyk', [-.45, .99, 0], [0, 1, 0], .7);
      k.part('rama', { in: 1 }, () => { for (const z of [-.34, .3]) k.m(box(1.7, .8, .04, .015, .4), 'steel', [-.5, -.28, z]); k.m(box(2.6, .05, 1.2, .02, .4), 'steel', [0, -.62, 0]); k.m(box(.4, .3, .9, .08, .3), 'red', [.62, -.45, 0]); k.m(box(.12, .5, .9, .05, .3), 'red', [.42, -.25, 0]); });
      k.part('kierownica', { name: 'Kierownica', at: [1.02, -.15, .2], in: 1, broken: 1 }, () => { k.m(tor(.18, .03), 'black', [0, 0, 0], [0, H, .5]); k.m(rod([0, 0, 0], [.3, -.3, 0], .03), 'steel'); });
      k.gear('g1', 'Duża zębatka napędu', [-.95, -.15, .4], .38, 20, { broken: 1, rate: 2 }); k.gear('g2', 'Mała zębatka napędu', [-.3, -.1, .4], .24, 12, { mat: 'steel', broken: 1, rate: -3 });
      k.part('beben', { name: 'Sprężyna naciągu', at: [-.55, .26, -.02], in: 1, broken: 1, oil: 1, spin: { axis: 'z', rate: 1 } }, () => { k.m(spiral(.06, .32, .035, 5), 'steel', [0, 0, 0], AZ); k.m(cyl(.06, .56), 'brass', [0, 0, 0], AZ); });
      k.part('walek', { name: 'Wałek napędowy', at: [1.45, -.45, 0], in: 1, broken: 1, oil: 1, spin: { axis: 'z', rate: 4 } }, () => { k.m(cyl(.09, 1), 'copper', [0, 0, 0], AZ); k.m(gearGeo(.2, 10, .1), 'brass', [0, 0, .25]); k.m(ring(.15, .08, .08), 'steel', [0, 0, -.35], AZ); });
    },
    run(p, t, m) { m.inner.position.x = m.t.center.x * -1 + .25 * Math.sin(t * 2.2); m.inner.position.y = -m.t.center.y + .02 * Math.abs(Math.sin(t * 22)); },
  },
];
