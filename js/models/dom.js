import { lathe, cyl, ring, cup, dome, sph, tor, tube, rod, coil, spiral, box, shell, extr, gearGeo, merge, around, H, AX, AZ, AZb } from '../kit.js';
const grid = (n, f) => [...Array(n)].map((_, i) => f(i));

export const clockFace = (roman, color = '#33241b') => g => {
  const N = roman ? ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'] : [12, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]; g.fillStyle = color;
  for (let i = 0; i < 60; i++) { g.save(); g.translate(50, 50); g.rotate(i * Math.PI / 30); g.fillRect(-.4, -48, i % 5 ? .7 : 1.6, i % 5 ? 2.5 : 5); g.restore(); }
  g.font = `700 ${roman ? 9 : 11}px Georgia`; N.forEach((n, i) => { const a = i * Math.PI / 6 - H; g.fillText(n, 50 + 36 * Math.cos(a), 51 + 36 * Math.sin(a)); });
};
export default [
  {
    id: 'lampa', cat: 'dom', name: 'Lampa naftowa', rareName: 'Lampa latarnika', value: 140, raw: 'steel', view: [-.4, .22], open: [-.4, .95], sound: 'flame',
    stories: ['Przy jej świetle ktoś napisał sto dwanaście listów miłosnych. Odpowiedź przyszła na sto trzynasty.', 'Wisiała w stodole i pilnowała nocnych narodzin źrebaków.'],
    rareStory: 'Świeciła na wieży, gdy zgasło wielkie światło. Trzy kutry trafiły dzięki niej do portu.',
    build(k) {
      k.part('zbiornik', { name: 'Zbiornik' }, () => {
        k.m(lathe([[0, -1.95], [1.15, -1.95], [1.2, -1.85], [1.05, -1.72], [1.12, -1.5], [1.1, -1.2], [.95, -1.0], [.95, -.95], [.88, -.95], [.88, -1.1], [0, -1.1]]), 'paint'); k.m(tor(1.1, .05), 'brass', [0, -1.7, 0], AZ); k.m(tor(1.13, .035), 'brass', [0, -1.35, 0], AZ);
        k.m(cyl(.13, .14), 'brass', [.75, -1.0, .72], [.7, 0, -.6]); k.m(cyl(.17, .06), 'brass', [.8, -.93, .77], [.7, 0, -.6]);
        for (const x of [-1, 1]) { k.m(tube([[x * 1.02, -1.55, 0], [x * 1.4, -1.1, 0], [x * 1.38, .3, 0], [x * 1.0, 1.25, 0], [x * .5, 1.42, 0]], .065), 'steel'); k.m(cyl(.12, .1), 'brass', [x * 1.08, -1.5, 0], AX); }
        k.m(tor(.5, .05), 'steel', [0, 1.42, 0], AZ);
      });
      k.part('raczka', { name: 'Uchwyt', at: [0, 1.42, 0] }, () => { k.m(tube([[-.52, 0, 0], [-.62, .4, 0], [-.3, .85, 0], [.3, .85, 0], [.62, .4, 0], [.52, 0, 0]], .045), 'steel'); k.m(tube([[-.25, .86, 0], [0, .9, 0], [.25, .86, 0]], .09), 'wood'); for (const x of [-1, 1]) k.m(sph(.08), 'brass', [x * .53, 0, 0]); });
      k.part('daszek', { name: 'Daszek', at: [0, 1.4, 0], cover: [0, 1, 0] }, () => { k.m(lathe([[.42, 0], [.62, .02], [.46, .22], [.28, .3], [.28, .42], [0, .5]]), 'brass'); k.m(around(box(.05, .12, .1, .02, 1), 10, .3, .36), 'brass', [0, 0, 0], [0, 0, 0], 10); });
      for (const a of [.7, 3.84]) k.fix('screw', 'daszek', [.55 * Math.cos(a), 1.52, .55 * Math.sin(a)], [Math.cos(a) * .8, 1, Math.sin(a) * .8]);
      k.part('klosz', { name: 'Klosz', at: [0, .1, 0], cover: [0, 1, 0], after: ['daszek'] }, () => { k.m(lathe([[.42, -.75], [.45, -.75], [.62, -.4], [.7, 0], [.56, .45], [.36, .8], [.34, 1.3], [.31, 1.3], [.33, .8], [.53, .45], [.67, 0], [.59, -.4], [.42, -.75]]), 'glass'); k.m(tor(.44, .03), 'brass', [0, -.75, 0], AZ); });
      k.part('kolnierz', { name: 'Kołnierz palnika', at: [0, -.8, 0], cover: [0, 1, 0], after: ['klosz'] }, () => { k.m(ring(.98, .7, .1), 'brass'); k.m(around(box(.03, .24, .14, .01, 1), 16, .8, .12), 'brass', [0, 0, 0], [0, 0, 0], 16); });
      for (let i = 0; i < 3; i++) { const a = i * 2.094 + .5; k.fix('nut', 'kolnierz', [.88 * Math.cos(a), -.74, .88 * Math.sin(a)], [0, 1, 0], .75); }
      k.part('dno', { in: 1 }, () => { k.m(cyl(.86, .06), 'brass', [0, -1.0, 0]); k.m(cyl(.24, .35, .2), 'brass', [0, -.8, 0]); });
      k.part('knot', { name: 'Knot', at: [0, -.5, 0], in: 1, broken: 1 }, () => { k.m(box(.3, .5, .07, .03, .2), 'white'); k.m(box(.34, .2, .14, .03, 1), 'brass', [0, -.16, 0]); });
      k.part('plomien', { at: [0, -.15, 0], in: 1 }, () => { k.m(lathe([[0, -.12], [.1, -.02], [.13, .12], [.07, .32], [0, .48]]), 'glow'); });
      k.gear('g1', 'Zębatka knota', [.48, -.86, .22], .24, 11, { axis: 'y', broken: 1, rate: 2 }); k.gear('g2', 'Zębatka pokrętła', [.2, -.86, .56], .17, 8, { axis: 'y', mat: 'steel', broken: 1, rate: -3 });
      k.part('sprezyna', { name: 'Sprężyna palnika', at: [-.5, -.82, .1], in: 1, broken: 1 }, () => { k.m(coil(.14, .026, .3, 5), 'steel'); });
      k.part('dysza', { name: 'Dysza', at: [-.15, -.86, -.55], in: 1, broken: 1, oil: 1 }, () => { k.m(cyl(.15, .16), 'brass'); k.m(cyl(.05, .3), 'copper', [0, .1, 0]); k.m(around(sph(.03), 6, .1, .09), 'steel', [0, 0, 0], [0, 0, 0], 6); });
    },
    glow: 1, run(p, t) { p.plomien.g.scale.set(1 + .06 * Math.sin(t * 13), 1 + .12 * Math.sin(t * 9) * Math.sin(t * 5), 1); },
  },
  {
    id: 'wentylator', cat: 'dom', name: 'Wentylator stołowy', rareName: 'Wentylator z gabinetu detektywa', value: 175, raw: 'steel', view: [-.45, .15], open: [Math.PI + .25, .12], sound: 'fan',
    stories: ['Chłodził zakład krawiecki. Raz zdmuchnął wykrój i tak powstały pierwsze dzwony w mieście.', 'Szumiał przy łóżku przez trzydzieści letnich nocy. Bez niego nikt nie umiał zasnąć.'],
    rareStory: 'Rozwiewał dym nad niejedną zagadką. Na podstawce został ślad po kubku i numer telefonu.',
    build(k) {
      const Z = .55;
      k.part('podstawa', { name: 'Podstawa' }, () => {
        k.m(lathe([[0, -1.95], [.98, -1.95], [1.02, -1.86], [.9, -1.72], [.4, -1.6], [.2, -1.42], [.16, -.9], [.2, -.75], [0, -.72]]), 'paint'); k.m(tor(.98, .045), 'chrome', [0, -1.86, 0], AZ);
        for (let i = 0; i < 3; i++) k.m(cyl(.09, .06), i ? 'black' : 'red', [-.26 + i * .26, -1.68, .62], [.35, 0, 0]);
        k.m(tube([[0, -1.8, -.9], [.3, -1.93, -1.3], [.9, -1.93, -1.25], [1.3, -1.93, -.8]], .045), 'rubber'); k.m(box(.34, .5, .24, .06), 'paint', [0, -.62, -.12]);
      });
      k.part('silnik', { name: 'Obudowa silnika', at: [0, .15, -.15] }, () => { k.m(cup(.62, .7, .07), 'paint', [0, 0, 0], AZ); k.m(tor(.62, .035), 'chrome', [0, 0, -.1]); k.m(cyl(.09, .5), 'steel', [0, 0, .5], AZ); });
      k.part('kosz2', { name: 'Tylna siatka', at: [0, .15, .28] }, () => { k.m(tor(1.5, .035), 'chrome'); k.m(tor(.9, .02), 'chrome', [0, 0, -.04]); k.m(ring(.4, .2, .04), 'chrome', [0, 0, -.02], AZ); for (let i = 0; i < 16; i++) { const a = i / 16 * 2 * Math.PI; k.m(rod([.38 * Math.cos(a), .38 * Math.sin(a), -.03], [1.5 * Math.cos(a), 1.5 * Math.sin(a), 0], .018), 'chrome'); } });
      k.part('smiglo', { name: 'Śmigło', at: [0, .15, Z], spin: { axis: 'z', rate: 14 } }, () => {
        k.m(cyl(.24, .24), 'brass', [0, 0, 0], AZ); k.m(sph(.2), 'brass', [0, 0, .1]);
        for (let i = 0; i < 4; i++) { const a = i * H; k.m(extr(s => { s.moveTo(-.12, .2); s.bezierCurveTo(-.55, .5, -.6, 1.25, -.05, 1.33); s.bezierCurveTo(.4, 1.3, .42, .7, .12, .2); }, .05, { bevel: .015 }).rotateY(.38).rotateZ(a), 'brass'); }
      });
      k.part('kosz1', { name: 'Przednia siatka', at: [0, .15, .85] }, () => { k.m(tor(1.5, .045), 'chrome', [0, 0, -.45]); for (const [R, z] of [[1.15, -.05], [.7, .06]]) k.m(tor(R, .022), 'chrome', [0, 0, z]); k.m(cyl(.3, .07), 'paint', [0, 0, .1], AZ); k.m(tor(.3, .03), 'chrome', [0, 0, .12]); for (let i = 0; i < 20; i++) { const a = i / 20 * 2 * Math.PI, c = Math.cos(a), s = Math.sin(a); k.m(tube([[.28 * c, .28 * s, .09], [.7 * c, .7 * s, .06], [1.15 * c, 1.15 * s, -.05], [1.44 * c, 1.44 * s, -.25], [1.5 * c, 1.5 * s, -.45]], .018), 'chrome'); } });
      k.part('tyl', { name: 'Pokrywa silnika', at: [0, .15, -.5], cover: [0, 0, -1], after: ['galka'] }, () => { k.m(lathe([[0, 0], [.6, 0], [.58, .12], [.42, .3], [0, .36]]), 'paint', [0, 0, 0], AZb); for (let i = 0; i < 6; i++) k.m(box(.05, .26, .04, .015), 'black', [.33 * Math.cos(i * 1.047), .33 * Math.sin(i * 1.047), -.31], [0, 0, i * 1.047 - H]); });
      for (let i = 0; i < 4; i++) { const a = i * H + .78; k.fix('screw', 'tyl', [.52 * Math.cos(a), .15 + .52 * Math.sin(a), -.7], [Math.cos(a) * .4, Math.sin(a) * .4, -1], .8); }
      k.part('galka', { name: 'Gałka obrotu', at: [0, .15, -.88], cover: [0, 0, -1] }, () => { k.m(cyl(.13, .14, .11), 'black', [0, 0, 0], AZb); k.m(cyl(.05, .2), 'steel', [0, 0, .06], AZ); });
      k.fix('nut', 'galka', [0, .15, -.97], [0, 0, -1], .7);
      k.part('stojan', { in: 1 }, () => { k.m(cyl(.53, .06), 'iron', [0, .15, -.18], AZ); });
      k.part('wirnik', { name: 'Wirnik', at: [0, .15, -.36], in: 1, broken: 1, oil: 1, spin: { axis: 'z', rate: 14 } }, () => { k.m(cyl(.16, .3), 'steel', [0, 0, 0], AZ); for (let i = 0; i < 8; i++) k.m(box(.03, .05, .28, .01, 1), 'copper', [.165 * Math.cos(i * .785), .165 * Math.sin(i * .785), 0], [0, 0, i * .785]); k.m(cyl(.05, .4), 'brass', [0, 0, 0], AZ); });
      ['Górna cewka', 'Lewa cewka', 'Dolna cewka', 'Prawa cewka'].forEach((name, i) => { const a = H + i * H; k.part('c' + i, { name, at: [.36 * Math.cos(a), .15 + .36 * Math.sin(a), -.34], in: 1, broken: i < 3 ? 1 : 0 }, () => { k.m(coil(.1, .028, .22, 5), 'copper', [0, 0, 0], AZ); k.m(cyl(.06, .26), 'iron', [0, 0, 0], AZ); }); });
    },
  },
  {
    id: 'budzik', cat: 'dom', name: 'Budzik z dzwonkami', rareName: 'Budzik maszynisty', value: 220, raw: 'steel', view: [-.4, .15], open: [Math.PI + .1, .08], sound: 'alarm',
    stories: ['Obudził trzy pokolenia piekarzy. Czwarte wybrało studia dzienne.', 'Dzwonił tak skutecznie, że wstawał cały akademik, łącznie z portierem.'],
    rareStory: 'Dzięki niemu nocny pospieszny ani razu nie spóźnił się z odjazdem.',
    build(k) {
      k.part('koperta', { name: 'Koperta' }, () => {
        k.m(cup(1.35, 1, .09), 'paint', [0, -.3, 0], AZ, 1, 1); k.m(tor(1.34, .09), 'chrome', [0, -.3, .5]); k.m(tor(1.36, .05), 'chrome', [0, -.3, -.42]);
        for (const x of [-1, 1]) { k.m(tube([[x * .75, -1.35, 0], [x * .95, -1.65, .1], [x * 1.05, -1.85, .15]], .09), 'chrome'); k.m(sph(.13), 'chrome', [x * 1.06, -1.88, .15]); }
        k.m(tube([[-.62, 1.0, 0], [-.55, 1.85, 0], [0, 2.08, 0], [.55, 1.85, 0], [.62, 1.0, 0]], .05), 'chrome');
      });
      for (const [id, x] of [['dzwon1', -1], ['dzwon2', 1]]) k.part(id, { name: 'Dzwonek', at: [x * .72, 1.02, 0] }, () => { const r = [0, 0, -x * .5]; k.m(dome(.55, .42, .03), 'brass', [0, 0, 0], r); k.m(cyl(.05, .55), 'steel', [0, .05, 0], r); k.m(sph(.09), 'brass', [x * .22, .4, 0]); });
      k.part('mlotek', { name: 'Młoteczek', at: [0, .95, 0] }, () => { k.m(cyl(.035, .6), 'steel', [0, .3, 0]); k.m(cyl(.11, .26), 'steel', [0, .62, 0], AX); });
      k.part('tarcza', { name: 'Tarcza', at: [0, -.3, .5] }, () => { k.m(cyl(1.25, .05), 'cream', [0, 0, 0], AZ); k.decal('budzik', 2.4, 2.4, clockFace(false), [0, 0, .03]); });
      const hand = (l, w) => extr([[-w, -.18], [w, -.18], [w * 1.4, l * .6], [0, l], [-w * 1.4, l * .6]], .03, { bevel: .008, fine: false });
      k.part('godzinowa', { name: 'Wskazówka godzinowa', at: [0, -.3, .57], spin: { axis: 'z', rate: -.12 } }, () => k.m(hand(.62, .05), 'black', [0, 0, 0], [0, 0, 1.0]));
      k.part('minutowa', { name: 'Wskazówka minutowa', at: [0, -.3, .61], spin: { axis: 'z', rate: -1.4 } }, () => { k.m(hand(.98, .035), 'black', [0, 0, 0], [0, 0, -1.05]); k.m(cyl(.08, .06), 'brass', [0, 0, .02], AZ); });
      k.part('szybka', {}, () => k.m(lathe([[0, 0], [1.24, 0], [1.1, .1], [.6, .18], [0, .2]]), 'glass', [0, -.3, .56], AZ));
      k.part('tyl', { name: 'Dekiel', at: [0, -.3, -.5], cover: [0, 0, -1], after: ['klucz'] }, () => { k.m(cyl(1.26, .07), 'chrome', [0, 0, 0], AZ); k.m(tor(.9, .025), 'chrome', [0, 0, -.04]); for (let i = 0; i < 5; i++) k.m(cyl(.05, .03), 'black', [-.3 + i * .15, -.65, -.04], AZ); });
      for (let i = 0; i < 4; i++) { const a = i * H + .78; k.fix('screw', 'tyl', [1.08 * Math.cos(a), -.3 + 1.08 * Math.sin(a), -.55], [0, 0, -1]); }
      k.part('klucz', { name: 'Kluczyk do nakręcania', at: [-.38, -.1, -.68], cover: [0, 0, -1] }, () => { k.m(cyl(.05, .3), 'brass', [0, 0, .05], AZ); for (const x of [-1, 1]) k.m(tor(.13, .045), 'brass', [x * .15, 0, -.12]); });
      k.fix('nut', 'klucz', [-.38, -.1, -.84], [0, 0, -1], .6);
      k.part('plyta', { in: 1 }, () => { k.m(cyl(1.18, .06), 'brass', [0, -.3, .05], AZ); for (let i = 0; i < 4; i++) k.m(cyl(.06, .4), 'steel', [.98 * Math.cos(i * H), -.3 + .98 * Math.sin(i * H), -.12], AZ); });
      k.gear('g1', 'Koło główne', [-.38, -.02, -.12], .46, 24, { broken: 1, rate: .6 }); k.gear('g2', 'Koło minutowe', [.34, .08, -.12], .34, 18, { broken: 1, rate: -1 }); k.gear('g3', 'Koło wychwytowe', [.55, -.52, -.12], .27, 14, { mat: 'steel', broken: 1, rate: 2 }); k.gear('g4', 'Zębnik', [-.02, .5, -.12], .17, 9, { mat: 'steel', rate: -2.5 });
      k.part('balans', { name: 'Balans', at: [.02, -.62, -.2], in: 1, broken: 1, oil: 1, swing: 6 }, () => { k.m(tor(.27, .03), 'gold'); k.m(box(.54, .05, .03, .01, 1), 'gold'); k.m(spiral(.05, .17, .012, 4), 'steel', [0, 0, -.05], AZ); k.m(cyl(.035, .22), 'steel', [0, 0, 0], AZ); });
      k.part('beben', { name: 'Bęben sprężyny', at: [-.6, -.78, -.12], in: 1, oil: 1, broken: 1 }, () => { k.m(ring(.25, .2, .16), 'brass', [0, 0, 0], AZ); k.m(spiral(.05, .19, .018, 5), 'steel', [0, 0, -.04], AZ); });
    },
    run(p, t) { p.mlotek.g.rotation.z = t < 2.6 ? .32 * Math.sin(t * 60) : 0; const s = t < 2.6 ? .03 * Math.sin(t * 90) : 0; p.dzwon1.g.position.x = p.dzwon1.home.x + s; p.dzwon2.g.position.x = p.dzwon2.home.x - s; },
  },
];
