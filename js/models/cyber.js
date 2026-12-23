import { lathe, cyl, ring, cup, dome, sph, tor, tube, coil, box, shell, extr, merge, around, H, AX, AZ } from '../kit.js';
import { INSIDE } from './wnetrza.js';

export default [
  {
    id: 'reka', cat: 'cyber', name: 'Cybernetyczna dłoń', rareName: 'Prototyp dłoni pianistki', value: 170, raw: 'steel', view: [-.35, .55], open: [-.1, 1.2], sound: 'servo',
    stories: ['Znaleziona w barze z makaronem. Do dziś odruchowo łapie za pałeczki.', 'Poprzedni właściciel wymienił ją na nowszy model. Dłoń pokazała mu, co o tym myśli.'],
    rareStory: 'Zagrała sto dwa koncerty na dachach miasta. Pamięta każdy nokturn.',
    build(k) {
      k.part('przedramie', { name: 'Przedramię' }, () => {
        k.m(shell(2.66, .62, 1.4, .1, 'td', .04), 'paint', [-.95, -.27, 0], [0, 0, 0], 4); k.m(box(2.7, .12, 1.44, .05), 'carbon', [-.95, -.6, 0]); for (const z of [-.72, .72]) { k.m(box(2.2, .05, .04, .015), 'glowC', [-.95, -.3, z]); k.m(box(1.4, .18, .05, .02), 'carbon', [-1.1, -.12, z]); }
        k.m(cyl(.56, .34), 'carbon', [-2.42, -.27, 0], AX); k.m(ring(.6, .4, .1), 'alu', [-2.3, -.27, 0], AX); for (let i = 0; i < 5; i++) k.m(tube([[-2.58, -.27 + .26 * Math.cos(i * 1.257), .26 * Math.sin(i * 1.257)], [-2.75, -.3 + .3 * Math.cos(i * 1.257), .3 * Math.sin(i * 1.257)], [-2.95 - i * .04, -.42 + .26 * Math.cos(i * 1.257), .22 * Math.sin(i * 1.257)]], .045), ['w_czerwony', 'black', 'w_niebieski', 'black', 'w_żółty'][i]);
      });
      k.part('panel', { name: 'Panel przedramienia', at: [-.95, .1, 0], cover: [0, 1, 0] }, () => { k.m(box(2.56, .1, 1.34, .045), 'paint'); k.m(box(1.5, .05, .5, .02), 'carbon', [-.2, .05, 0]); k.m(box(.9, .03, .24, .01), 'glowC', [-.35, .075, 0]); for (let i = 0; i < 4; i++) k.m(box(.05, .06, .9, .02), 'carbon', [.72 + i * .12, .05, 0]); k.decal('nr', .42, .2, (g, w, h) => { g.fillStyle = '#ff3fa4'; g.font = '700 28px monospace'; g.fillText('RX-07', 50, h / 2 + 1); }, [.32, .085, 0], [-H, 0, 0], false); });
      for (const x of [-2.1, -.95, .2]) for (const z of [-.55, .55]) k.fix('screw', 'panel', [x, .15, z], [0, 1, 0], .8);
      k.part('nadgarstek', { name: 'Nadgarstek', at: [.52, -.27, 0] }, () => { k.m(cyl(.4, .3), 'carbon', [0, 0, 0], AX); for (const x of [-.12, 0, .12]) k.m(tor(.41, .035), 'alu', [x, 0, 0], [0, H, 0]); k.m(tor(.415, .02), 'glowM', [.06, 0, 0], [0, H, 0]); });
      k.part('srodrecze', { name: 'Śródręcze', at: [1.2, -.27, 0] }, () => { k.m(extr([[-.5, -.42], [.42, -.68], [.52, -.6], [.52, .6], [.42, .68], [-.5, .42]], .4, { bevel: .08 }), 'paint', [0, 0, 0], [H, 0, 0]); k.m(extr([[-.3, -.24], [.3, -.44], [.36, .4], [-.3, .24]], .46, { bevel: .05 }), 'carbon', [-.02, 0, 0], [H, 0, 0]); k.m(cyl(.14, .06), 'glowC', [-.02, .24, 0]); k.m(tor(.15, .025), 'alu', [-.02, .25, 0], AZ); for (let i = 0; i < 4; i++) k.m(sph(.11), 'alu', [.54, .02, -.48 + i * .32]); });
      const finger = (id, name, at, r, L, yaw = 0) => k.part(id, { name, at }, () => { let x = 0; const o = [0, yaw, 0], put = (g, m, X, Y = 0, q = [0, 0, 0]) => k.m(g.rotateX(q[0]).rotateY(q[1]).rotateZ(q[2]).translate(X, Y, 0).rotateY(yaw), m); L.forEach((l, i) => { const q = r * (1 - i * .1); put(box(l - .08, q * 1.7, q * 1.7, .045, .3), i % 2 ? 'carbon' : 'paint', x + l / 2); put(cyl(q * .72, q * 2), 'alu', x + l, 0, AZ); put(box(l * .5, .02, .03, .006, 1), 'glowC', x + l / 2, q * .87); x += l; }); put(sph(r * .8), 'rubber', x + .06); void o; });
      [['palec1', 'Palec wskazujący', -.48, [.44, .32, .24]], ['palec2', 'Palec środkowy', -.16, [.5, .36, .26]], ['palec3', 'Palec serdeczny', .16, [.46, .34, .25]], ['palec4', 'Mały palec', .48, [.36, .26, .2]]].forEach(([id, n, z, L]) => finger(id, n, [1.76, -.25, z], .12, L)); finger('kciuk0', 'Kciuk', [1.0, -.27, -.56], .13, [.42, .34], .95);
      INSIDE.reka(k);
    }, glow: 1, run(p, t) { ['palec1', 'palec2', 'palec3', 'palec4'].forEach((id, i) => p[id].g.rotation.z = -.5 + .5 * Math.cos(Math.max(0, t * 3 - i * .55))); p.kciuk0.g.rotation.y = .25 * Math.sin(t * 2); },
  },
  {
    id: 'dron', cat: 'cyber', name: 'Dron kurierski', rareName: 'Dron z nocnej poczty', value: 250, raw: 'steel', view: [-.55, .5], open: [0, 1.25], sound: 'drone',
    stories: ['Przez trzy lata nosił pierogi na sześćdziesiąte piętro. Ani razu nie dowiózł ciepłych.', 'W pamięci ma jeden niedoręczony list. Adresat wciąż mieszka przy Neonowej 9.'],
    rareStory: 'Latał tylko między północą a świtem. Mieszkańcy zostawiali mu na parapetach zapasowe śrubki.',
    build(k) {
      k.part('kadlub', { name: 'Kadłub' }, () => {
        k.m(lathe([[0, -.62], [.7, -.62], [1.1, -.46], [1.38, -.2], [1.38, .1], [1.28, .1], [1.26, -.12], [1.02, -.26], [0, -.28]]), 'paint'); k.m(tor(1.385, .03), 'glowC', [0, -.05, 0], AZ); k.m(tor(1.33, .045), 'carbon', [0, .1, 0], AZ); for (const x of [-1, 1]) { k.m(tube([[x * .5, -.55, .7], [x * .8, -1.05, .85], [x * .8, -1.1, 0], [x * .8, -1.05, -.85], [x * .5, -.55, -.7]], .05), 'carbon'); }
        for (const a of [.785, 2.356, 3.927, 5.498]) { const c = Math.cos(a), s = Math.sin(a); k.m(tube([[1.25 * c, -.1, 1.25 * s], [1.6 * c, .02, 1.6 * s], [1.95 * c, .06, 1.95 * s]], .1), 'carbon'); k.m(cyl(.24, .3), 'paint', [1.98 * c, .1, 1.98 * s]); k.m(tor(.62, .035), 'alu', [1.98 * c, .2, 1.98 * s], AZ); k.m(ring(.25, .2, .05), 'glowM', [1.98 * c, .0, 1.98 * s]); for (let i = 0; i < 3; i++) k.m(cyl(.018, .4), 'alu', [1.98 * c + .42 * Math.cos(a + i * 2.094), .18, 1.98 * s + .42 * Math.sin(a + i * 2.094)], [0, -(a + i * 2.094), H]); }
      });
      [.785, 2.356, 3.927, 5.498].forEach((a, i) => k.part('smiglo' + i, { name: 'Wirnik', at: [1.98 * Math.cos(a), .3, 1.98 * Math.sin(a)], spin: { axis: 'y', rate: i % 2 ? -26 : 26 } }, () => { k.m(cyl(.07, .1), 'alu'); for (const s of [0, Math.PI]) k.m(extr([[0, -.03], [.2, -.08], [.55, -.05], [.56, .02], [.2, .06], [0, .03]], .025, { bevel: .006, fine: false }).rotateX(H + .2).rotateY(s), 'orange', [0, .03, 0]); }));
      k.part('kamera', { name: 'Kamera', at: [0, -.62, 1.0] }, () => { k.m(box(.5, .34, .3, .08), 'carbon'); k.m(cyl(.15, .16), 'alu', [0, 0, .18], AZ); k.m(cyl(.11, .04), 'window', [0, 0, .27], AZ); k.m(sph(.035), 'glowM', [.18, .1, .15]); k.m(cyl(.05, .24), 'alu', [0, .2, -.1]); });
      k.part('paczka', { name: 'Paczka', at: [0, -.95, -.05] }, () => { k.m(box(.95, .5, .85, .03), 'bread'); k.m(box(.16, .52, .87, .01), 'cream'); k.decal('adres', .3, .2, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, 100, h); g.fillStyle = '#222'; g.font = '700 16px monospace'; g.fillText('NEONOWA 9', 50, 24); g.fillRect(16, 38, 68, 14); }, [.28, .05, .428], [0, 0, 0], false); });
      k.part('pokrywa', { name: 'Kopuła', at: [0, .12, 0], cover: [0, 1, 0] }, () => { k.m(dome(1.3, .52, .07), 'paint'); k.m(lathe([[.5, .485], [.52, .5], [.3, .545], [0, .56]]), 'carbon'); k.m(tor(.52, .025), 'glowC', [0, .49, 0], AZ); for (const x of [-1, 1]) k.m(box(.5, .06, .1, .02), 'carbon', [x * .82, .42, 0], [0, 0, -x * .55]); k.decal('nr9', .5, .5, g => { g.fillStyle = '#35e6ff'; g.font = '700 60px monospace'; g.fillText('K9', 50, 54); }, [0, .575, 0], [-H, 0, 0]); });
      for (let i = 0; i < 5; i++) { const a = i * 1.2566 + .3; k.fix('screw', 'pokrywa', [1.14 * Math.cos(a), .37, 1.14 * Math.sin(a)], [Math.cos(a) * .75, .8, Math.sin(a) * .75], .75); }
      INSIDE.dron(k);
    }, glow: 1, run(p, t, m) { m.inner.position.y = -m.t.center.y + .16 * Math.min(1, t) + .05 * Math.sin(t * 2.6); m.inner.rotation.z = .05 * Math.sin(t * 1.7); p.kamera.g.rotation.y = .4 * Math.sin(t * 1.3); },
  },
  {
    id: 'holo', cat: 'cyber', name: 'Holoprojektor', rareName: 'Holoprojektor z ostatniego kina', value: 320, raw: 'steel', view: [-.45, .38], open: [0, 1.25], sound: 'holo',
    stories: ['Wyświetlał menu w barze pod wiaduktem. Zupa wyglądała lepiej niż w rzeczywistości.', 'Dzieci z bloku oglądały na nim planety. Jedna z nich nazywa się teraz „Dziadek”.'],
    rareStory: 'Pokazał ostatni seans przed zgaszeniem kina. Na widowni siedziało dwanaście osób i jeden android.',
    build(k) {
      k.part('podstawa', { name: 'Podstawa' }, () => {
        k.m(lathe([[0, -1.95], [1.3, -1.95], [1.5, -1.8], [1.5, -1.62], [1.36, -1.5], [1.36, -.82], [1.24, -.82], [1.24, -1.32], [0, -1.32]]), 'paint'); k.m(tor(1.5, .035), 'glowM', [0, -1.71, 0], AZ); k.m(around(box(.08, .5, .16, .02), 18, 1.38, -1.16), 'carbon', [0, 0, 0], [0, 0, 0], 18);
        for (let i = 0; i < 3; i++) k.m(cyl(.09, .06), ['glowC', 'glowM', 'lime'][i], [-.24 + i * .24, -1.66, 1.5], AZ); k.m(tube([[-1.2, -1.8, -.8], [-1.6, -1.93, -1.0], [-1.9, -1.93, -.4], [-1.75, -1.93, .3]], .06), 'rubber'); for (let i = 0; i < 3; i++) k.m(cyl(.13, .12), 'rubber', [1.1 * Math.cos(i * 2.094 + .5), -2.0, 1.1 * Math.sin(i * 2.094 + .5)]);
      });
      k.part('plyta', { name: 'Płyta emitera', at: [0, -.74, 0], cover: [0, 1, 0] }, () => { k.m(ring(1.38, .62, .14), 'paint'); k.m(tor(.64, .05), 'alu', [0, .07, 0], AZ); k.m(tor(1.02, .02), 'glowC', [0, .075, 0], AZ); k.m(lathe([[0, -.02], [.6, -.02], [.5, .05], [0, .1]]), 'glass'); for (let i = 0; i < 3; i++) { const a = i * 2.094 + 1.57; k.m(extr([[-.12, 0], [.12, 0], [.06, .5], [-.06, .5]], .1, { bevel: .03 }), 'carbon', [1.14 * Math.cos(a), .06, 1.14 * Math.sin(a)], [0, H - a, 0]); k.m(sph(.05), 'glowM', [1.14 * Math.cos(a), .56, 1.14 * Math.sin(a)]); } });
      for (let i = 0; i < 6; i++) { const a = i * 1.0472 + .52; k.fix('screw', 'plyta', [1.24 * Math.cos(a), -.66, 1.24 * Math.sin(a)], [0, 1, 0], .75); }
      k.part('obraz', { at: [0, .62, 0], ghost: 1, spin: { axis: 'y', rate: .8 } }, () => {
        k.m(sph(.52), 'holo'); k.m(tor(.86, .03), 'holo', [0, 0, 0], [H + .35, 0, 0]); k.m(tor(.98, .015), 'holo', [0, 0, 0], [H + .35, 0, 0]); for (let i = 0; i < 9; i++) { const a = i * .7, h = .25 + (i * 37 % 7) * .07; k.m(box(.13, h, .13, .01, 1), 'holo', [.5 * Math.cos(a), -.62 + h / 2 - .2, .5 * Math.sin(a)]); } k.m(sph(.09), 'holo', [.8, .3, .1]); k.m(lathe([[.5, -1.3], [.9, .2], [.88, .2], [.48, -1.3]]), 'holo');
      });
      INSIDE.holo(k);
    }, glow: 1, run(p, t) { p.obraz.g.scale.setScalar(Math.min(1, .2 + t * .8) * (1 + .015 * Math.sin(t * 23))); },
  },
];
