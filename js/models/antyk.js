import { lathe, cyl, ring, cup, dome, sph, tor, tube, coil, box, shell, extr, merge, around, H, AX, AZ } from '../kit.js';
import { INSIDE } from './wnetrza.js';
const hand = (l, w) => extr([[-w, -.14], [w, -.14], [w * .7, l * .62], [w * 2.2, l * .68], [0, l], [-w * 2.2, l * .68], [-w * .7, l * .62]], .035, { bevel: .008, fine: false });
const ringText = (g, list, r, size, color) => { g.fillStyle = color; g.font = `700 ${size}px Georgia,serif`; list.forEach((n, i) => { const a = i / list.length * 2 * Math.PI - H; g.save(); g.translate(50 + r * Math.cos(a), 50 + r * Math.sin(a)); g.rotate(a + H); g.fillText(n, 0, 0); g.restore(); }); };
const ticks = (g, n, r0, r1, big, color) => { g.strokeStyle = color; for (let i = 0; i < n; i++) { const a = i / n * 2 * Math.PI, q = i % big ? (r0 + r1) / 2 : r0; g.lineWidth = i % big ? .4 : .9; g.beginPath(); g.moveTo(50 + r1 * Math.cos(a), 50 + r1 * Math.sin(a)); g.lineTo(50 + q * Math.cos(a), 50 + q * Math.sin(a)); g.stroke(); } };

export default [
  {
    id: 'klepsydra', cat: 'antyk', name: 'Zegar wodny', rareName: 'Zegar wodny z biblioteki w Aleksandrii', value: 120, raw: 'wood', view: [-.45, .2], open: [0, .1], sound: 'water', rock: 1,
    stories: ['Odmierzał czas przemówień w sądzie. Pewien mówca dolewał wody, kiedy nikt nie patrzył.', 'Kapał dwa tysiące lat przed pierwszym budzikiem. I też nikt go nie lubił o świcie.'],
    rareStory: 'Stał przy wejściu do czytelni. Bibliotekarze zamykali drzwi dokładnie wtedy, gdy zadzwonił gong.',
    build(k) {
      k.part('skrzynia', { name: 'Obudowa' }, () => {
        k.m(shell(2.3, 2.9, .95, .13, 'f', .05), 'paint', [0, 0, 0], [0, 0, 0], 5); k.m(box(2.7, .2, 1.3, .05), 'stone', [0, -1.56, 0]); k.m(box(3, .16, 1.55, .05), 'stone', [0, -1.74, 0]); k.m(box(2.6, .14, 1.2, .05), 'stone', [0, 1.52, 0]);
        for (const x of [-1, 1]) { k.m(lathe([[.17, -1.4], [.14, -1.3], [.12, 1.1], [.15, 1.2], [.2, 1.36], [0, 1.36]]), 'stone', [x * 1.3, 0, .3]); for (let i = 0; i < 6; i++) k.m(cyl(.018, 2.3), 'clay', [x * 1.3 + .135 * Math.cos(i * 1.047), -.1, .3 + .135 * Math.sin(i * 1.047)]); }
        for (let i = 0; i < 9; i++) k.m(box(.16, .1, .05, .015, 1), i % 2 ? 'clay' : 'bronze', [-1.12 + i * .28, 1.52, .61]);
      });
      k.part('amfora', { name: 'Amfora', at: [-.5, 1.6, 0] }, () => { k.m(lathe([[0, 0], [.22, 0], [.24, .06], [.16, .12], [.42, .4], [.5, .66], [.4, .92], [.17, 1.06], [.15, 1.26], [.24, 1.34], [.2, 1.36], [.12, 1.26], [0, 1.22]]), 'clay'); k.m(ring(.51, .47, .07), 'black', [0, .66, 0]); k.m(ring(.455, .42, .05), 'black', [0, .84, 0]); for (const x of [-1, 1]) k.m(tube([[x * .16, 1.2, 0], [x * .4, 1.2, 0], [x * .44, 1.0, 0], [x * .38, .86, 0]], .045), 'clay'); });
      k.part('talerz', { name: 'Talerz gongu', at: [.62, 1.62, 0] }, () => { k.m(cyl(.06, .34), 'bronze', [0, .16, 0]); k.m(lathe([[0, .34], [.3, .36], [.48, .46], [.46, .48], [.28, .4], [0, .38]]), 'bronze'); k.m(sph(.1), 'gold', [.05, .48, .02]); });
      k.part('drzwi', { name: 'Drzwi z tarczą', at: [0, 0, .5], cover: [0, 0, 1], after: ['wskaz'] }, () => {
        k.m(box(2.2, 2.8, .1, .03), 'paint'); k.m(tor(.86, .06), 'bronze', [0, .3, .06]); k.m(cyl(.85, .03), 'cream', [0, .3, .05], AZ); for (const y of [-.86, -1.16]) k.m(box(1.9, .05, .04, .015), 'bronze', [0, y, .06]);
        k.decal('grecki', 1.68, 1.68, g => { ringText(g, ['Α', 'Β', 'Γ', 'Δ', 'Ε', 'Ϛ', 'Ζ', 'Η', 'Θ', 'Ι', 'ΙΑ', 'ΙΒ'], 38, 9, '#6b2f1c'); ticks(g, 60, 27, 31, 5, '#6b2f1c'); g.beginPath(); g.arc(50, 50, 31, 0, 7); g.stroke(); }, [0, .3, .07]);
        k.m(tube([...Array(29)].map((_, i) => [-.84 + i * .06, -1.01 + .07 * Math.sin(i * .9), .06]), .02), 'clay');
      });
      for (const x of [-.96, .96]) for (const y of [-1.24, 1.24]) k.fix('peg', 'drzwi', [x, y, .56], [0, 0, 1]);
      k.part('wskaz', { name: 'Wskazówka', at: [0, .3, .6], cover: [0, 0, 1], spin: { axis: 'z', rate: -.5 } }, () => { k.m(hand(.62, .04), 'bronze', [0, 0, 0], [0, 0, .7]); k.m(cyl(.09, .05), 'gold', [0, 0, 0], AZ); });
      k.fix('nut', 'wskaz', [0, .3, .64], [0, 0, 1], .55); INSIDE.klepsydra(k);
    }, run(p, t) { p.talerz.g.rotation.z = t % 1.6 < .3 ? .05 * Math.sin(t * 60) : 0; },
  },
  {
    id: 'antykythera', cat: 'antyk', nopaint: 1, name: 'Kalkulator nieba z wraku', rareName: 'Mechanizm z Antykithiry', value: 260, raw: 'wood', view: [-.45, .15], open: [0, .06], sound: 'gears',
    stories: ['Przeleżał na dnie morza dwa tysiące lat. Ośmiornica używała go jako komody.', 'Wystarczy pokręcić korbką, a pokaże, gdzie będzie Księżyc za sto lat. Pogody nie przewiduje.'],
    rareStory: 'Najstarszy znany komputer świata. Na odwrocie grecki majster podpisał się jednym słowem: „działa”.',
    build(k) {
      k.part('skrzynia', { name: 'Skrzynka' }, () => { k.m(shell(2.62, 3.22, .95, .14, 'f', .05), 'oak', [0, 0, 0], [0, 0, 0], 5); for (const y of [-1.2, 1.2]) for (const x of [-1, 1]) k.m(box(.06, .12, .99, .02), 'patina', [x * 1.33, y, -.02]); k.m(box(2.9, .16, 1.25, .05), 'oak', [0, -1.7, 0]); for (const x of [-1, 1]) for (const y of [-1.2, 0, 1.2]) k.m(sph(.055), 'bronze', [x * 1.36, y, .2]); });
      k.part('korba', { name: 'Korba', at: [-1.36, .94, 0], spin: { axis: 'x', rate: 2.4 } }, () => { k.m(cyl(.16, .1), 'patina', [0, 0, 0], AX); k.m(cyl(.05, .3), 'bronze', [-.12, 0, 0], AX); k.m(box(.07, .56, .12, .03), 'bronze', [-.24, .2, 0]); k.m(cyl(.07, .3), 'oak', [-.4, .42, 0], AX); });
      k.part('plyta', { name: 'Płyta z tarczami', at: [0, 0, .5], cover: [0, 0, 1], after: ['reka1'] }, () => {
        k.m(box(2.5, 3.1, .08, .025), 'bronze'); k.m(tor(1.02, .055), 'gold', [0, .42, .05]); k.m(ring(1.0, .5, .04), 'stone', [0, .42, .05], AZ); k.m(tor(.52, .04), 'patina', [-.55, -.98, .05]); k.m(tor(.4, .035), 'patina', [.68, -.98, .05]); k.m(tor(.24, .02), 'patina', [.68, -.98, .05]);
        k.decal('zodiak', 2.02, 2.02, g => { ringText(g, ['ΚΡΙΟΣ', 'ΤΑΥΡΟΣ', 'ΔΙΔΥΜΟΙ', 'ΚΑΡΚΙΝΟΣ', 'ΛΕΩΝ', 'ΠΑΡΘΕΝΟΣ', 'ΖΥΓΟΣ', 'ΣΚΟΡΠΙΟΣ', 'ΤΟΞΟΤΗΣ', 'ΑΙΓΟΚΕΡΩΣ', 'ΥΔΡΟΧΟΟΣ', 'ΙΧΘΥΕΣ'], 43.5, 3.7, '#3a2510'); ticks(g, 120, 36, 39, 10, '#3a2510'); ticks(g, 60, 26, 28, 5, '#3a2510'); g.beginPath(); g.arc(50, 50, 28, 0, 7); g.stroke(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; g.beginPath(); g.moveTo(50, 50); g.lineTo(50 + 20 * Math.cos(a), 50 + 20 * Math.sin(a)); g.stroke(); } }, [0, .42, .075]);
        k.decal('saros', .98, .98, g => { g.strokeStyle = '#3a2510'; g.lineWidth = 1.2; g.beginPath(); for (let i = 0; i < 220; i++) { const a = i * .115, r = 8 + i * .17; g.lineTo(50 + r * Math.cos(a), 50 + r * Math.sin(a)); } g.stroke(); ticks(g, 36, 20, 45, 1, '#3a251088'); }, [-.55, -.98, .05]);
      });
      for (const x of [-1.12, 1.12]) for (const y of [-1.4, 0, 1.4]) k.fix('peg', 'plyta', [x, y, .55], [0, 0, 1], .85);
      k.part('reka1', { name: 'Wskazówki Słońca i Księżyca', at: [0, .42, .62], cover: [0, 0, 1], spin: { axis: 'z', rate: -.7 } }, () => { k.m(hand(.84, .035), 'gold', [0, 0, 0], [0, 0, .5]); k.m(sph(.09), 'gold', [-.3, .54, .03]); k.m(hand(.62, .03), 'chrome', [0, 0, .04], [0, 0, -1.2]); k.m(sph(.07), 'black', [.34, .13, .08]); k.m(cyl(.1, .1), 'bronze', [0, 0, .02], AZ); });
      k.fix('nut', 'reka1', [0, .42, .7], [0, 0, 1], .55); INSIDE.antykythera(k);
    }, run() { },
  },
  {
    id: 'foliot', cat: 'antyk', name: 'Zegar z wieży', rareName: 'Zegar z wieży ratuszowej, rok 1402', value: 200, raw: 'wood', view: [-.45, .15], open: [0, .06], sound: 'tower',
    stories: ['Miał tylko jedną wskazówkę. Minutami nikt się wtedy nie przejmował.', 'Strażnik wieży podciągał ciężary co rano. W dniu ślubu córki zapomniał i dzień trwał podwójnie.'],
    rareStory: 'Bił na trwogę, na jarmark i na obiad. Miasto nauczyło się rozróżniać po rytmie.',
    build(k) {
      k.part('skrzynia', { name: 'Obudowa' }, () => {
        k.m(shell(2.36, 2.8, .95, .14, 'f', .04), 'paint', [0, -.1, 0], [0, 0, 0], 5); k.m(box(2.7, .16, 1.25, .04), 'oak', [0, -1.56, 0]); k.m(box(2.6, .14, 1.15, .04), 'oak', [0, 1.36, 0]); for (const x of [-1, 1]) { k.m(box(.12, .74, .12, .03), 'oak', [x * .74, 1.76, -.3]); k.m(box(.12, .74, .12, .03), 'oak', [x * .74, 1.76, .3]); k.m(box(1.26, .1, 1.1, .03), 'clay', [x * .5, 2.34, 0], [0, 0, -x * .62]); for (let i = 0; i < 4; i++) k.m(box(.05, .07, 1.12, .015), 'clay', [x * (.12 + i * .27), 2.63 - i * .19, 0], [0, 0, -x * .62]); }
        k.m(box(1.6, .09, .1, .02), 'oak', [0, 2.12, 0]);
      });
      k.part('dzwon', { name: 'Dzwon', at: [0, 2.06, 0] }, () => { k.m(lathe([[.36, -.56], [.4, -.56], [.36, -.42], [.26, -.2], [.2, -.06], [0, 0], [0, -.04], [.16, -.1], [.22, -.22], [.33, -.5]]), 'bronze'); k.m(tor(.375, .02), 'gold', [0, -.5, 0], AZ); k.m(sph(.08), 'iron', [0, -.52, 0]); k.m(tor(.07, .025), 'iron', [0, .04, 0]); });
      for (const [id, x, y] of [['ciezar1', -.42, -2.4], ['ciezar2', .42, -2.1]]) k.part(id, { name: 'Ciężar', at: [x, y, .1] }, () => { k.m(cyl(.03, -1.62 - y), 'rope', [0, (-1.62 - y) / 2, 0]); k.m(lathe([[0, -.5], [.2, -.48], [.24, -.3], [.2, -.06], [.07, 0], [0, .02]]), 'stone'); k.m(ring(.235, .18, .05), 'iron', [0, -.28, 0]); });
      k.part('tarcza', { name: 'Tarcza', at: [0, -.1, .5], cover: [0, 0, 1], after: ['reka'] }, () => {
        k.m(box(2.26, 2.7, .1, .03), 'paint'); k.m(cyl(.98, .04), 'blue', [0, .16, .06], AZ); k.m(tor(.99, .06), 'gold', [0, .16, .07]); k.m(extr([...Array(24)].map((_, i) => [(i % 2 ? .22 : .42) * Math.cos(i * .2618), (i % 2 ? .22 : .42) * Math.sin(i * .2618)]), .03, { bevel: .006, fine: false }), 'gold', [0, .16, .09]);
        k.decal('wieza', 1.92, 1.92, g => { ringText(g, ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'], 40, 10, '#f3cf6b'); ticks(g, 48, 29, 32, 4, '#f3cf6b'); }, [0, .16, .085]); for (const x of [-.8, .8]) for (const y of [-1.14]) k.m(extr([[0, .12], [.1, 0], [0, -.12], [-.1, 0]], .04, { bevel: .01, fine: false }), 'gold', [x, y, .06]); k.m(box(1.2, .05, .04, .015), 'gold', [0, -1.14, .06]);
      });
      for (const x of [-1, 1]) for (const y of [-1.3, 1.1]) k.fix('peg', 'tarcza', [x, y, .56], [0, 0, 1]);
      k.part('reka', { name: 'Wskazówka', at: [0, .06, .64], cover: [0, 0, 1], spin: { axis: 'z', rate: -.4 } }, () => { k.m(hand(.74, .05), 'gold', [0, 0, 0], [0, 0, .5]); k.m(sph(.09), 'gold', [.07, -.13, .01]); k.m(cyl(.1, .05), 'iron', [0, 0, 0], AZ); });
      k.fix('nut', 'reka', [0, .06, .69], [0, 0, 1], .6); INSIDE.foliot(k);
    }, run(p, t) { p.dzwon.g.rotation.z = .24 * Math.sin(t * 4.2) * Math.min(1, t); p.ciezar1.g.position.y = p.ciezar1.home.y - .02 * t; },
  },
];
