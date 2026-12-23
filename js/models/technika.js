import { lathe, cyl, ring, sph, tor, tube, box, shell, extr, merge, around, H, AX, AZ, AZb } from '../kit.js';
import { INSIDE } from './wnetrza.js';

export default [
  {
    id: 'radio', cat: 'technika', name: 'Lampowe radio', rareName: 'Radio z prototypowni', value: 340, raw: 'wood', view: [-.45, .2], open: [Math.PI, .14], sound: 'radio',
    stories: ['W 1969 roku cała wieś słuchała przy nim lądowania na Księżycu.', 'Grało do tańca na pierwszej randce pewnej pary. Mają już czworo wnucząt.'],
    rareStory: 'Powstały tylko trzy sztuki. Na skali zaznaczono stację, której nie ma na żadnej mapie.',
    build(k) {
      k.part('skrzynia', { name: 'Skrzynia' }, () => {
        k.m(shell(3.5, 2.1, 1.3, .13, 'b', .06), 'paint', [0, -.15, 0], [0, 0, 0], 5); k.m(box(3.66, .14, 1.42, .06), 'paint', [0, -1.24, 0]); k.m(box(3.62, .1, 1.38, .05), 'walnut', [0, .94, 0]); for (const x of [-1.4, 1.4]) for (const z of [-.45, .45]) k.m(cyl(.13, .12), 'rubber', [x, -1.36, z]);
        k.m(tube([[-1.1, .98, 0], [-1.05, 1.32, 0], [-.6, 1.42, 0], [.6, 1.42, 0], [1.05, 1.32, 0], [1.1, .98, 0]], .06), 'chrome'); for (const x of [-1.1, 1.1]) k.m(cyl(.12, .06), 'chrome', [x, 1.0, 0]);
        k.m(box(3.3, .05, .05, .02), 'brass', [0, .78, .66]); k.m(box(3.3, .05, .05, .02), 'brass', [0, -1.08, .66]);
      });
      k.part('glosnik', { name: 'Maskownica głośnika', at: [-.72, -.15, .66] }, () => { k.m(box(1.7, 1.6, .05, .02), 'cloth'); for (const y of [-.8, .8]) k.m(box(1.78, .07, .09, .03), 'brass', [0, y, .02]); for (const x of [-.86, .86]) k.m(box(.07, 1.66, .09, .03), 'brass', [x, 0, .02]); for (let i = 0; i < 9; i++) k.m(box(1.66, .055, .06, .02), 'walnut', [0, -.64 + i * .16, .05]); });
      k.part('skala', { name: 'Skala', at: [.98, .22, .67] }, () => {
        k.m(tor(.55, .06), 'brass'); k.m(cyl(.54, .04), 'cream', [0, 0, 0], AZ);
        k.decal('skala', 1.04, 1.04, g => { g.strokeStyle = g.fillStyle = '#5a3a1c'; for (let i = 0; i <= 24; i++) { const a = Math.PI * (.8 + 1.4 * i / 24), r = i % 4 ? 41 : 37; g.lineWidth = i % 4 ? .8 : 1.8; g.beginPath(); g.moveTo(50 + 46 * Math.cos(a), 54 + 46 * Math.sin(a)); g.lineTo(50 + r * Math.cos(a), 54 + r * Math.sin(a)); g.stroke(); } g.font = '700 7px Georgia'; ['54', '60', '80', '100', '120', '140', '160'].forEach((n, i) => { const a = Math.PI * (.8 + 1.4 * i / 6); g.fillText(n, 50 + 29 * Math.cos(a), 54 + 29 * Math.sin(a)); }); g.font = 'italic 700 9px Georgia'; g.fillText('Zorza', 50, 78); }, [0, 0, .025]);
      });
      k.part('igla', { name: 'Wskazówka', at: [.98, .19, .72] }, () => { k.m(box(.03, .46, .02, .008, 1), 'red', [0, .2, 0]); k.m(cyl(.06, .05), 'brass', [0, 0, 0], AZ); });
      for (const [id, x, r] of [['galka1', .62, .17], ['galka2', .98, .12], ['galka3', 1.34, .17]]) k.part(id, { name: 'Pokrętło', at: [x, -.68, .7] }, () => { k.m(cyl(r, .16, r * .85), 'cream', [0, 0, .06], AZ); k.m(ring(r + .04, r, .03), 'brass', [0, 0, 0], AZ); k.m(box(.025, r, .02, .008, 1), 'red', [0, r * .4, .145]); });
      k.part('antena', { name: 'Antena', at: [1.45, 1, -.4] }, () => { const r = [0, 0, -.42]; k.m(cyl(.09, .08), 'black'); k.m(cyl(.04, .5), 'chrome', [.1, .22, 0], r); k.m(cyl(.028, .5), 'chrome', [.3, .66, 0], r); k.m(cyl(.018, .4), 'chrome', [.48, 1.06, 0], r); k.m(sph(.05), 'chrome', [.57, 1.26, 0]); });
      k.part('tyl', { name: 'Tylna ścianka', at: [0, -.15, -.62], cover: [0, 0, -1] }, () => { k.m(box(3.42, 2.02, .08, .03), 'walnut'); for (let j = 0; j < 3; j++) for (let i = 0; i < 9; i++) k.m(box(.22, .06, .03, .01, 1), 'black', [-1.2 + i * .3, .2 + j * .2, -.04]); k.m(tube([[1.2, -.7, -.05], [1.5, -.95, -.35], [1.2, -1.12, -.6], [.4, -1.14, -.5]], .045), 'rubber'); });
      for (const [x, y] of [[-1.55, -1], [0, -1], [1.55, -1], [-1.55, .7], [0, .7], [1.55, .7]]) k.fix(x ? 'screw' : 'peg', 'tyl', [x, y, -.67], [0, 0, -1]);
      INSIDE.radio(k);
    },
    glow: 1, run(p, t) { p.igla.g.rotation.z = 1.1 * Math.sin(t * .9) * Math.exp(-t * .15); },
  },
  {
    id: 'aparat', cat: 'technika', name: 'Aparat fotograficzny', rareName: 'Aparat himalaisty', value: 420, raw: 'steel', view: [-.45, .3], open: [Math.PI, .12], sound: 'shutter',
    stories: ['W środku był jeszcze film. Na wszystkich zdjęciach ten sam pies, za każdym razem szczęśliwy.', 'Fotoreporter nosił go pod płaszczem, żeby migawka nie zamarzła.'],
    rareStory: 'Był na ośmiu tysiącach metrów. Rysa na spodzie to podobno ślad raka.',
    build(k) {
      k.part('korpus', { name: 'Korpus' }, () => {
        k.m(shell(3.4, 1.7, .95, .12, 'b', .05), 'paint', [0, -.2, 0], [0, 0, 0], 5); k.m(box(3.5, .22, 1.05, .08), 'chrome', [0, -1.1, 0]);
        k.m(box(3.5, .3, 1.05, .1), 'chrome', [0, .72, 0]); k.m(extr([[-.62, 0], [.62, 0], [.42, .5], [-.42, .5]], .95, { bevel: .05 }), 'chrome', [0, .82, 0]); for (const x of [-1, 1]) k.m(tor(.11, .03), 'steel', [x * 1.8, .5, 0], [H, 0, 0]);
        k.m(box(.56, .28, .06, .03), 'window', [0, 1.05, .47]); k.m(box(.42, .24, .06, .03), 'window', [-1.25, .74, .52]); k.m(box(.62, .06, .5, .02), 'steel', [0, 1.34, -.05]); for (const x of [-.28, .28]) k.m(box(.05, .06, .5, .02), 'steel', [x, 1.4, -.05]);
        k.decal('zorza', 1, .2, (g, w, h) => { g.fillStyle = '#33383c'; g.font = '700 17px Georgia'; g.fillText('ZORZA', 50, h / 2 + 1); }, [0, .77, .532], [0, 0, 0], false);
        for (const x of [-1.2, 1.2]) k.m(cyl(.13, .05), 'steel', [x, -1.22, 0]);
      });
      k.part('czasy', { name: 'Pokrętło czasów', at: [.95, .98, .05] }, () => { k.m(cyl(.26, .2), 'steel'); k.m(around(box(.02, .18, .03, .005, 1), 24, .26), 'iron', [0, 0, 0], [0, 0, 0], 24); k.decal('czasy', .46, .46, g => { g.fillStyle = '#22262a'; g.font = '700 13px Georgia'; ['B', '30', '60', '125', '250', '500'].forEach((n, i) => g.fillText(n, 50 + 32 * Math.cos(i * 1.047), 50 + 32 * Math.sin(i * 1.047))); }, [0, .105, 0], [-H, 0, 0]); });
      k.part('spust', { name: 'Spust', at: [1.38, .92, .2] }, () => { k.m(ring(.14, .08, .1), 'steel'); k.m(cyl(.08, .18), 'red', [0, .05, 0]); });
      k.part('naciag', { name: 'Dźwignia naciągu', at: [1.4, .93, -.22] }, () => { k.m(cyl(.15, .12), 'chrome'); k.m(box(.5, .06, .13, .03), 'chrome', [.18, .03, -.12], [0, .6, 0]); });
      k.part('zwrotnik', { name: 'Korbka zwijania', at: [-1.25, .95, 0], spin: { axis: 'y', rate: 2 } }, () => { k.m(cyl(.24, .14), 'chrome'); k.m(box(.42, .04, .1, .02), 'steel', [0, .1, 0]); k.m(cyl(.05, .14), 'black', [.16, .17, 0]); });
      k.part('obiektyw', { name: 'Obiektyw', at: [0, -.2, .5] }, () => {
        k.m(ring(.82, .5, .16), 'chrome', [0, 0, .06], AZ); k.m(ring(.74, .5, .3), 'black', [0, 0, .26], AZ); k.m(around(box(.04, .22, .05, .01, 1), 36, .74), 'black', [0, 0, .28], AZ, 36); k.m(ring(.68, .46, .24), 'chrome', [0, 0, .5], AZ); k.m(ring(.62, .42, .2), 'black', [0, 0, .7], AZ);
        k.m(lathe([[.5, 0], [.3, .02], [0, .03]]), 'window', [0, 0, .5], AZ); k.m(lathe([[0, 0], [.45, 0], [.36, .1], [.2, .16], [0, .18]]), 'glass', [0, 0, .62], AZ); k.m(ring(.44, .34, .02), 'blue', [0, 0, .56], AZ);
      });
      k.part('tyl', { name: 'Tylna klapka', at: [0, -.2, -.46], cover: [0, 0, -1] }, () => { k.m(box(3.3, 1.62, .1, .04), 'leather'); k.m(box(3.36, .08, .12, .03), 'chrome', [0, .8, 0]); k.m(box(3.36, .08, .12, .03), 'chrome', [0, -.8, 0]); k.m(cyl(.4, .05), 'steel', [0, 0, -.05], AZb); k.m(tor(.4, .03), 'chrome', [0, 0, -.06]); });
      for (const x of [-1.45, 1.45]) for (const y of [-.85, .45]) k.fix('screw', 'tyl', [x, y, -.52], [0, 0, -1], .85);
      INSIDE.aparat(k);
    },
    run(p, t) { const c = t % 1.4; p.spust.g.position.y = p.spust.home.y - (c < .15 ? .05 : 0); p.naciag.g.rotation.y = c > .5 && c < 1.1 ? -1.3 * Math.sin((c - .5) / .6 * Math.PI) : 0; },
  },
  {
    id: 'maszyna', cat: 'technika', name: 'Maszyna do pisania', rareName: 'Maszyna noblistki', value: 520, raw: 'steel', view: [-.45, .5], open: [-.15, 1.1], sound: 'type',
    stories: ['Napisano na niej kryminał. Mordercą był ogrodnik, ale tylko dlatego, że zacinała się litera „L”.', 'Należała do sołtysa, który pisał podania w imieniu wszystkich, nawet kota.'],
    rareStory: 'Na wałku odcisnął się początek zdania. Końca szukają literaturoznawcy.',
    build(k) {
      k.part('korpus', { name: 'Korpus' }, () => {
        k.m(box(3.3, .22, 3, .08), 'paint', [0, -1.15, .1]); for (const x of [-1, 1]) { k.m(extr([[-1.35, -1.05], [1.5, -1.05], [1.45, -.75], [.35, -.1], [-.2, .3], [-1.35, .3]], .2, { bevel: .05 }), 'paint', [x * 1.52, 0, .1], [0, -H, 0]); for (const z of [-1.1, 1.3]) k.m(cyl(.16, .14, .18), 'rubber', [x * 1.4, -1.3, z]); }
        k.m(box(3, 1.35, .14, .05), 'paint', [0, -.4, -1.2]); k.m(box(2.9, .3, .14, .05), 'paint', [0, -.94, 1.52]);
        k.m(box(2.86, .05, 1.5, .02, .4), 'black', [0, -.98, .85], [.32, 0, 0]);
      });
      k.part('klawisze', { name: 'Klawiatura', at: [0, -.72, 1] }, () => {
        const caps = [], rims = [], rods = [], pos = []; for (let r = 0; r < 3; r++) for (let i = 0; i < 9; i++) pos.push([-1.16 + i * .28 + (r - 1) * .06, .2 - r * .16, -.32 + r * .32]);
        for (const [x, y, z] of pos) { caps.push(cyl(.1, .04).rotateX(.4636).translate(x, y + .015, z)); rims.push(ring(.125, .09, .06).rotateX(.4636).translate(x, y, z)); rods.push(box(.03, .3, .03, .008, 1).translate(x, y - .16, z)); }
        k.m(merge(caps), 'cream', [0, 0, 0], [0, 0, 0], 27); k.m(merge(rims), 'chrome', [0, 0, 0], [0, 0, 0], 27); k.m(merge(rods), 'iron', [0, 0, 0], [0, 0, 0], 27);
        const t = 'QWERTYUIOASDFGHJKLZXCVBNMĄĘ'; k.decal('lit', 2.6, .9, (g, w, h) => { g.fillStyle = '#2b1f19'; g.font = '800 4.6px sans-serif'; pos.forEach(([x, , z], i) => g.fillText(t[i], 50 + x / 2.6 * 100, h / 2 + z / .894 / 2.6 * 100 + .3)); }, [0, .083, .019], [-H + .463, 0, 0], false);
      });
      k.part('spacja', { name: 'Spacja', at: [0, -.98, 1.42] }, () => { k.m(box(1.5, .1, .2, .04), 'cream'); });
      k.part('wozek', { aside: 1, name: 'Wózek', at: [0, .5, -.7] }, () => { k.m(cyl(.26, 3), 'rubber', [0, 0, 0], AX); for (const x of [-1, 1]) { k.m(cyl(.2, .24, .22), 'black', [x * 1.68, 0, 0], AX); k.m(cyl(.05, .3), 'steel', [x * 1.52, 0, 0], AX); k.m(box(.08, .5, .7, .03), 'chrome', [x * 1.42, -.05, 0]); } k.m(box(2.9, .08, .1, .03), 'chrome', [0, .3, .16]); k.m(cyl(.05, 2.8), 'steel', [0, -.3, .2], AX); for (const x of [-.8, .8]) k.m(cyl(.08, .3), 'rubber', [x, .28, .12], AX); });
      k.part('kartka', { aside: 1, name: 'Kartka', at: [0, .9, -.86] }, () => { k.m(box(1.9, 1.5, .02, .008, .16), 'white', [0, .3, 0], [-.18, 0, 0]); k.decal('list', 1.7, 1.2, (g, w, h) => { g.fillStyle = '#3a3230'; g.font = '700 6px "Courier New",monospace'; g.textAlign = 'left'; ['Szanowni Państwo,', '', 'z radością donoszę, że', 'maszyna znowu działa.', '', 'Z poważaniem'].forEach((s, i) => g.fillText(s, 10, 12 + i * 9)); }, [0, .34, .02], [-.18, 0, 0], false); });
      k.part('dzwignia', { aside: 1, name: 'Dźwignia powrotu', at: [-1.62, .72, -.55] }, () => { k.m(tube([[0, 0, 0], [-.15, .2, .2], [-.3, .28, .55]], .05), 'chrome'); k.m(sph(.09), 'chrome', [-.31, .29, .58]); });
      k.part('pokrywa', { name: 'Pokrywa mechanizmu', at: [0, .05, .05], cover: [0, 1, .4] }, () => { k.m(extr([[-.55, .28], [-.5, .36], [.12, .22], [.6, -.18], [.56, -.26], [.08, .12]], 2.8, { bevel: .03 }), 'paint', [0, 0, 0], [0, -H, 0]); k.decal('zorza2', 1.2, .24, (g, w, h) => { g.fillStyle = '#e8c46a'; g.font = 'italic 700 17px Georgia'; g.fillText('Zorza', 50, h / 2 + 1); }, [0, .05, .4], [-H + .85, 0, 0], false); });
      for (const x of [-1.2, 1.2]) { k.fix('nut', 'pokrywa', [x, .36, -.18], [0, 1, .2], .8); k.fix('screw', 'pokrywa', [x, .02, .47], [0, .75, .65], .85); }
      INSIDE.maszyna(k);
    },
    run(p, t) { p.wozek.g.position.x = p.kartka.g.position.x = p.dzwignia.g.position.x = 0; const x = .45 - (t * 3 | 0) / 3 * .3 % .9; p.wozek.g.position.x = x; p.kartka.g.position.x = x; p.dzwignia.g.position.x = p.dzwignia.home.x + x; p.klawisze.g.position.y = p.klawisze.home.y - .035 * Math.abs(Math.sin(t * 9.4)); },
  },
];
