import { lathe, cyl, ring, cup, dome, sph, tor, tube, rod, box, extr, around, H, AX, AZ, AZb } from '../kit.js';
import { INSIDE } from './wnetrza.js';

export const clockFace = (roman, color = '#33241b') => g => {
  const N = roman ? ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'] : [12, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]; g.fillStyle = color;
  for (let i = 0; i < 60; i++) { g.save(); g.translate(50, 50); g.rotate(i * Math.PI / 30); g.fillRect(-.4, -48, i % 5 ? .7 : 1.6, i % 5 ? 2.5 : 5); g.restore(); }
  g.font = `700 ${roman ? 9 : 11}px Georgia`; N.forEach((n, i) => { const a = i * Math.PI / 6 - H; g.fillText(n, 50 + 36 * Math.cos(a), 51 + 36 * Math.sin(a)); });
};
export default [
  {
    id: 'lampa', cat: 'dom', name: 'Lampa naftowa', rareName: 'Lampa latarnika', value: 180, raw: 'steel', view: [-.4, .22], open: [-.2, 1.15], sound: 'flame',
    stories: ['Przy jej świetle ktoś napisał sto dwanaście listów miłosnych. Odpowiedź przyszła na sto trzynasty.', 'Wisiała w stodole i pilnowała nocnych narodzin źrebaków.'],
    rareStory: 'Świeciła na wieży, gdy zgasło wielkie światło. Trzy kutry trafiły dzięki niej do portu.',
    build(k) {
      k.part('zbiornik', { name: 'Zbiornik' }, () => {
        k.m(lathe([[0, -1.95], [1.15, -1.95], [1.2, -1.85], [1.05, -1.72], [1.12, -1.5], [1.1, -1.2], [.95, -1.0], [.95, -.95], [.88, -.95], [.88, -1.1], [0, -1.1]]), 'paint'); k.m(tor(1.1, .05), 'brass', [0, -1.7, 0], AZ); k.m(tor(1.13, .035), 'brass', [0, -1.35, 0], AZ);
        k.m(cyl(.13, .14), 'brass', [.75, -1.0, .72], [.7, 0, -.6]); k.m(cyl(.17, .06), 'brass', [.8, -.93, .77], [.7, 0, -.6]);
      });
      k.part('palak', { name: 'Pałąk', aside: 1 }, () => {
        for (const x of [-1, 1]) { k.m(tube([[x * 1.02, -1.55, 0], [x * 1.4, -1.1, 0], [x * 1.38, .3, 0], [x * 1.0, 1.25, 0], [x * .5, 1.42, 0]], .065), 'steel'); k.m(cyl(.12, .1), 'brass', [x * 1.08, -1.5, 0], AX); }
        k.m(tor(.5, .05), 'steel', [0, 1.42, 0], AZ);
      });
      k.part('raczka', { aside: 1, name: 'Uchwyt', at: [0, 1.42, 0] }, () => { k.m(tube([[-.52, 0, 0], [-.62, .4, 0], [-.3, .85, 0], [.3, .85, 0], [.62, .4, 0], [.52, 0, 0]], .045), 'steel'); k.m(tube([[-.25, .86, 0], [0, .9, 0], [.25, .86, 0]], .09), 'wood'); for (const x of [-1, 1]) k.m(sph(.08), 'brass', [x * .53, 0, 0]); });
      k.part('daszek', { name: 'Daszek', at: [0, 1.4, 0], cover: [0, 1, 0] }, () => { k.m(lathe([[.42, 0], [.62, .02], [.46, .22], [.28, .3], [.28, .42], [0, .5]]), 'brass'); k.m(around(box(.05, .12, .1, .02, 1), 10, .3, .36), 'brass', [0, 0, 0], [0, 0, 0], 10); });
      for (const a of [.7, 3.84]) k.fix('screw', 'daszek', [.55 * Math.cos(a), 1.52, .55 * Math.sin(a)], [Math.cos(a) * .8, 1, Math.sin(a) * .8]);
      k.part('klosz', { name: 'Klosz', at: [0, .1, 0], cover: [0, 1, 0], after: ['daszek'] }, () => { k.m(lathe([[.42, -.75], [.45, -.75], [.62, -.4], [.7, 0], [.56, .45], [.36, .8], [.34, 1.3], [.31, 1.3], [.33, .8], [.53, .45], [.67, 0], [.59, -.4], [.42, -.75]]), 'glass'); k.m(tor(.44, .03), 'brass', [0, -.75, 0], AZ); });
      k.part('kolnierz', { name: 'Kołnierz palnika', at: [0, -.8, 0], cover: [0, 1, 0], after: ['klosz'] }, () => { k.m(ring(.98, .7, .1), 'brass'); k.m(around(box(.03, .24, .14, .01, 1), 16, .8, .12), 'brass', [0, 0, 0], [0, 0, 0], 16); });
      for (let i = 0; i < 3; i++) { const a = i * 2.094 + .5; k.fix('nut', 'kolnierz', [.88 * Math.cos(a), -.74, .88 * Math.sin(a)], [0, 1, 0], .75); }
      INSIDE.lampa(k);
    },
    glow: 1, run(p, t) { p.plomien.g.scale.set(1 + .06 * Math.sin(t * 13), 1 + .12 * Math.sin(t * 9) * Math.sin(t * 5), 1); },
  },
  {
    id: 'wentylator', cat: 'dom', name: 'Wentylator stołowy', rareName: 'Wentylator z gabinetu detektywa', value: 230, raw: 'steel', view: [-.45, .15], open: [Math.PI + .25, .12], sound: 'fan',
    stories: ['Chłodził zakład krawiecki. Raz zdmuchnął wykrój i tak powstały pierwsze dzwony w mieście.', 'Szumiał przy łóżku przez trzydzieści letnich nocy. Bez niego nikt nie umiał zasnąć.'],
    rareStory: 'Rozwiewał dym nad niejedną zagadką. Na podstawce został ślad po kubku i numer telefonu.',
    build(k) {
      const Z = .55;
      k.part('podstawa', { name: 'Podstawa' }, () => {
        k.m(lathe([[0, -1.95], [.98, -1.95], [1.02, -1.86], [.9, -1.72], [.4, -1.6], [.2, -1.42], [.16, -.9], [.2, -.75], [0, -.72]]), 'paint'); k.m(tor(.98, .045), 'chrome', [0, -1.86, 0], AZ);
        for (let i = 0; i < 3; i++) k.m(cyl(.09, .06), i ? 'black' : 'red', [-.26 + i * .26, -1.68, .62], [.35, 0, 0]);
        k.m(tube([[0, -1.8, -.9], [.3, -1.93, -1.3], [.9, -1.93, -1.25], [1.3, -1.93, -.8]], .045), 'rubber'); k.m(box(.34, .5, .24, .06), 'paint', [0, -.62, -.12]);
      });
      k.part('silnik', { name: 'Obudowa silnika', at: [0, .15, -.15] }, () => { k.m(cup(.88, .7, .07), 'paint', [0, 0, 0], AZ); k.m(tor(.88, .035), 'chrome', [0, 0, -.1]); k.m(cyl(.09, .5), 'steel', [0, 0, .5], AZ); });
      k.part('kosz2', { name: 'Tylna siatka', at: [0, .15, .28] }, () => { k.m(tor(1.5, .035), 'chrome'); k.m(tor(.9, .02), 'chrome', [0, 0, -.04]); k.m(ring(.46, .2, .04), 'chrome', [0, 0, -.02], AZ); for (let i = 0; i < 16; i++) { const a = i / 16 * 2 * Math.PI; k.m(rod([.38 * Math.cos(a), .38 * Math.sin(a), -.03], [1.5 * Math.cos(a), 1.5 * Math.sin(a), 0], .018), 'chrome'); } });
      k.part('smiglo', { name: 'Śmigło', at: [0, .15, Z], spin: { axis: 'z', rate: 14 } }, () => {
        k.m(cyl(.24, .24), 'brass', [0, 0, 0], AZ); k.m(sph(.2), 'brass', [0, 0, .1]);
        for (let i = 0; i < 4; i++) { const a = i * H; k.m(extr(s => { s.moveTo(-.12, .2); s.bezierCurveTo(-.55, .5, -.6, 1.25, -.05, 1.33); s.bezierCurveTo(.4, 1.3, .42, .7, .12, .2); }, .05, { bevel: .015 }).rotateY(.38).rotateZ(a), 'brass'); }
      });
      k.part('kosz1', { name: 'Przednia siatka', at: [0, .15, .85] }, () => { k.m(tor(1.5, .045), 'chrome', [0, 0, -.45]); for (const [R, z] of [[1.15, -.05], [.7, .06]]) k.m(tor(R, .022), 'chrome', [0, 0, z]); k.m(cyl(.3, .07), 'paint', [0, 0, .1], AZ); k.m(tor(.3, .03), 'chrome', [0, 0, .12]); for (let i = 0; i < 20; i++) { const a = i / 20 * 2 * Math.PI, c = Math.cos(a), s = Math.sin(a); k.m(tube([[.28 * c, .28 * s, .09], [.7 * c, .7 * s, .06], [1.15 * c, 1.15 * s, -.05], [1.44 * c, 1.44 * s, -.25], [1.5 * c, 1.5 * s, -.45]], .018), 'chrome'); } });
      k.part('tyl', { name: 'Pokrywa silnika', at: [0, .15, -.5], cover: [0, 0, -1], after: ['galka'] }, () => { k.m(lathe([[0, 0], [.86, 0], [.83, .12], [.6, .32], [0, .38]]), 'paint', [0, 0, 0], AZb); for (let i = 0; i < 6; i++) k.m(box(.05, .26, .04, .015), 'black', [.4 * Math.cos(i * 1.047), .4 * Math.sin(i * 1.047), -.34], [0, 0, i * 1.047 - H]); });
      for (let i = 0; i < 4; i++) { const a = i * H + .78; k.fix('screw', 'tyl', [.76 * Math.cos(a), .15 + .76 * Math.sin(a), -.7], [Math.cos(a) * .4, Math.sin(a) * .4, -1], .8); }
      k.part('galka', { name: 'Gałka obrotu', at: [0, .15, -.88], cover: [0, 0, -1] }, () => { k.m(cyl(.13, .14, .11), 'black', [0, 0, 0], AZb); k.m(cyl(.05, .2), 'steel', [0, 0, .06], AZ); });
      k.fix('nut', 'galka', [0, .15, -.97], [0, 0, -1], .7);
      INSIDE.wentylator(k);
    },
  },
  {
    id: 'budzik', cat: 'dom', name: 'Budzik z dzwonkami', rareName: 'Budzik maszynisty', value: 290, raw: 'steel', view: [-.4, .15], open: [Math.PI + .1, .08], sound: 'alarm',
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
      INSIDE.budzik(k);
    },
    run(p, t) { p.mlotek.g.rotation.z = t < 2.6 ? .32 * Math.sin(t * 60) : 0; const s = t < 2.6 ? .03 * Math.sin(t * 90) : 0; p.dzwon1.g.position.x = p.dzwon1.home.x + s; p.dzwon2.g.position.x = p.dzwon2.home.x - s; },
  },
];
