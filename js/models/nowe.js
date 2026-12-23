import { cyl, ring, cup, dome, sph, tor, tube, rod, box, shell, extr, merge, around, lathe, coil, H, AX, AZ, AZb } from '../kit.js';
import { lever, dial } from './wnetrza.js';
import { axle } from './stal.js';
const grid = (n, f) => [...Array(n)].map((_, i) => f(i));

export default [
  {
    id: 'obieraczka', cat: 'kuchnia', name: 'Obieraczka do jabłek', rareName: 'Obieraczka z widmowym patentem', value: 120, raw: 'steel', view: [-.45, .24], open: [0, .1], sound: 'peel',
    build(k) {
      k.part('stojak', { name: 'Stojak' }, () => { k.m(tube([[.55, -1.7, 0], [.55, -.9, 0], [.75, -.2, 0], [.75, .5, 0]], .17), 'paint'); k.m(box(1.5, .2, .8, .07), 'paint', [.45, -.95, 0]); k.m(box(.26, 1.0, .62, .07), 'paint', [-.2, -1.45, 0]); k.m(box(1.0, .2, .6, .07), 'paint', [.2, -1.95, 0]); k.m(cyl(.07, .7), 'steel', [.35, -1.62, 0]); k.m(cyl(.2, .06), 'steel', [.35, -1.28, 0]); k.m(tube([[.05, -2.2, 0], [.35, -2.14, 0], [.65, -2.2, 0]], .055), 'steel'); for (let i = 0; i < 8; i++) k.m(tor(.075, .012), 'steel', [.35, -1.9 + i * .07, 0], [H, 0, 0]); });
      k.part('widelec', { name: 'Widelec z jabłkiem', at: [-.2, .35, 0], spin: { axis: 'x', rate: -4 } }, () => { k.m(cyl(.07, 1.7), 'steel', [.1, 0, 0], AX); k.m(cyl(.16, .1), 'iron', [-.6, 0, 0], AX); for (let i = 0; i < 3; i++) k.m(rod([-.6, .09 * Math.cos(i * 2.1), .09 * Math.sin(i * 2.1)], [-1.0, .09 * Math.cos(i * 2.1), .09 * Math.sin(i * 2.1)], .025), 'chrome'); k.m(lathe([[0, -.5], [.22, -.56], [.5, -.4], [.64, 0], [.56, .36], [.3, .5], [.1, .42], [0, .38]]), 'w_czerwony', [-1.42, 0, 0], AX); k.m(tube([[-1.85, 0, 0], [-1.98, .06, .02], [-2.08, .16, .03]], .025), 'wood'); });
      k.part('noz', { name: 'Ramię noża', at: [-.35, -.55, .25] }, () => { k.m(tube([[0, 0, 0], [-.35, .2, .25], [-.8, .55, .4], [-1.0, .8, .42]], .055), 'iron'); k.m(box(.34, .06, .22, .015, 1), 'chrome', [-1.05, .92, .38], [.4, 0, .5]); k.m(cyl(.11, .2), 'brass', [0, 0, 0], AZ); });
      k.part('puszka', { name: 'Obudowa przekładni' }, () => { k.m(cup(1.12, .42, .1), 'paint', [.75, .35, -.02], AZb); k.m(tor(1.06, .06), 'paint', [.75, .35, .2]); for (let i = 0; i < 16; i++) k.m(sph(.035), 'paint', [.75 + 1.06 * Math.cos(i * .393), .35 + 1.06 * Math.sin(i * .393), .25]); });
      k.part('korba', { name: 'Korba', at: [.75, .35, .5], cover: [0, 0, 1], spin: { axis: 'z', rate: -2.2 } }, () => { k.m(cyl(.14, .16), 'steel', [0, 0, 0], AZ); k.m(tube([[0, 0, .04], [.3, -.42, .08], [.42, -.9, .08]], .07), 'steel'); k.m(cyl(.045, .3), 'steel', [.42, -.95, .2], AZ); k.m(lathe([[0, 0], [.1, 0], [.13, .2], [.09, .42], [0, .46]]), 'walnut', [.42, -.95, .22], AZ); });
      k.fix('nut', 'korba', [.75, .35, .62], [0, 0, 1], .85);
      k.part('dekiel', { name: 'Pokrywa przekładni', at: [.75, .35, .28], cover: [0, 0, 1], after: ['korba'] }, () => { k.m(cyl(1.0, .1), 'paint', [0, 0, 0], AZ); k.m(tor(.72, .035), 'gold', [0, 0, .05]); k.m(tor(.3, .04), 'gold', [0, 0, .05]); k.decal('patent', 1.4, 1.4, g => { g.fillStyle = '#c99a3c'; g.font = '700 11px Georgia,serif'; 'PATENT · 1874 · PATENT · 1874 · '.split('').forEach((c, i, a) => { g.save(); g.translate(50, 50); g.rotate(i / a.length * Math.PI * 2); g.fillText(c, 0, -37); g.restore(); }); }, [0, 0, .056]); });
      for (let i = 0; i < 3; i++) k.fix('screw', 'dekiel', [.75 + .87 * Math.cos(i * 2.094 + H), .35 + .87 * Math.sin(i * 2.094 + H), .34], [0, 0, 1], .7);
      k.frame('front', [.75, .35, -.12], { m: .036, ls: .085 });
      k.base('dno', () => { k.m(cyl(.98, .04), 'iron', [0, 0, -.06], AZ); });
      k.wheel('kor', 'Koło korby', { at: [.12, .1], big: [24, 0], mat: 'iron', does: 'Duże koło: jeden obrót ręki' });
      k.wheel('wid', 'Koło widelca', { mesh: ['kor', 3.0], big: [12, 1], pin: [9, 0], does: 'Kręci jabłkiem dużo szybciej niż ręką' });
      k.wheel('slim', 'Koło posuwu', { mesh: ['wid', 4.35], big: [13, 1], pin: [8, 2], mat: 'copper', does: 'Prowadzi nóż wzdłuż jabłka' });
      k.wheel('krzyw', 'Krzywka zrzutu', { mesh: ['slim', 5.75], big: [12, 2], mat: 'steel', does: 'Na końcu spycha obrane jabłko' });
      k.spring('spr', 'Sprężyna noża', [.02, .78, .12], .07, .5, 7, { axis: 'x', from: 'slim', does: 'Dociska ostrze do skórki' });
      lever(k, 'dzw', 'Dźwignia noża', [-.62, .42, .12], [[0, 0, 0], [.12, .12, 0], [.26, .16, 0]], { from: 'spr', does: 'Podąża za kształtem jabłka' });
      lever(k, 'zap', 'Zapadka powrotu', [.72, -.36, .12], [[0, 0, 0], [-.04, -.14, 0], [-.18, -.26, 0]], { from: 'krzyw', can: ['dry', 'bent', 'worn'], does: 'Cofa nóż na początek' });
    },
  },
  {
    id: 'lody', cat: 'kuchnia', name: 'Maszynka do lodów', rareName: 'Maszynka z hotelu na jeden sezon', value: 145, raw: 'wood', view: [-.5, .4], open: [-.1, 1.15], sound: 'ice',
    build(k) {
      k.part('wiadro', { name: 'Wiadro' }, () => { const n = 18; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; k.m(box(.42, 2.2, .14, .04), 'paint', [1.17 * Math.sin(a), -.95, 1.17 * Math.cos(a)], [0, a, 0]); } for (const [y, r] of [[-1.75, 1.27], [-.3, 1.27]]) k.m(ring(r, r - .05, .16), 'iron', [0, y, 0]); k.m(cyl(1.14, .1), 'oak', [0, -1.98, 0]); });
      k.part('bebenek', { name: 'Bębenek' }, () => { k.m(cyl(.86, 1.9), 'alu', [0, -.85, 0]); k.m(ring(.9, .82, .1), 'chrome', [0, .1, 0]); for (let i = 0; i < 11; i++) k.m(box(.24, .2, .2, .05, .7), 'glass', [1.0 * Math.cos(i * .571), .06 + (i % 3) * .05, 1.0 * Math.sin(i * .571)], [i, i * 2, i * .5]); });
      k.part('skrzynka', { name: 'Skrzynka przekładni' }, () => { k.m(shell(2.0, .5, 1.66, .1, 't', .04), 'iron', [0, .42, 0], [0, 0, 0], 5); k.m(box(2.9, .12, .34, .04), 'iron', [0, .2, 0]); for (const x of [-1.32, 1.32]) { k.m(box(.12, .5, .3, .04), 'iron', [x, 0, 0]); k.m(cyl(.1, .1), 'brass', [x * 1.05, .1, 0], AX); } });
      k.part('korba', { name: 'Korba', at: [1.06, .46, 0], spin: { axis: 'x', rate: 2.6 } }, () => { k.m(cyl(.14, .14), 'brass', [0, 0, 0], AX); k.m(cyl(.06, .5), 'iron', [.24, 0, 0], AX); k.m(rod([.46, 0, 0], [.46, -.75, 0], .065), 'iron'); k.m(cyl(.045, .2), 'iron', [.56, -.75, 0], AX); k.m(lathe([[0, 0], [.1, 0], [.14, .2], [.1, .44], [0, .48]]), 'walnut', [.6, -.75, 0], AX); });
      k.part('wieko', { name: 'Wieko przekładni', at: [0, .72, 0], cover: [0, 1, 0] }, () => { k.m(box(2.06, .1, 1.72, .04), 'iron'); k.m(cyl(.34, .12), 'brass', [0, .08, 0]); k.m(dome(.2, .14), 'brass', [0, .14, 0]); k.m(tor(.55, .03), 'brass', [0, .06, 0], [H, 0, 0]); for (let i = 0; i < 8; i++) k.m(sph(.04), 'brass', [.55 * Math.cos(i * .785 + .4), .07, .55 * Math.sin(i * .785 + .4)]); });
      for (const x of [-.86, .86]) for (const z of [-.68, .68]) k.fix('screw', 'wieko', [x, .78, z], [0, 1, 0], .8);
      k.frame('top', [0, .28, 0], { m: .04, ls: .085 });
      k.base('dno', () => { k.m(box(1.8, 1.46, .04, .015, .4), 'steel', [0, 0, -.05]); for (const x of [-.8, .8]) for (const y of [-.62, .62]) k.m(cyl(.04, .1), 'brass', [x, y, 0], AZ); });
      k.wheel('kor', 'Koło korby', { at: [.52, -.12], big: [18, 0], mat: 'iron', does: 'Zamienia obrót korby na obrót bębenka' });
      k.wheel('sr', 'Koło bębenka', { mesh: ['kor', 2.95], big: [16, 1], pin: [10, 0], does: 'Kręci bębenkiem w lodzie z solą' });
      k.wheel('mies', 'Koło mieszadła', { mesh: ['sr', 3.55], big: [13, 1], pin: [8, 2], mat: 'copper', does: 'Kręci mieszadłem w drugą stronę, żeby lody były gładkie' });
      k.wheel('licz', 'Koło skrobaka', { mesh: ['mies', 1.15], big: [11, 2], mat: 'steel', does: 'Zgarnia lód ze ścianek' });
      k.spring('doc', 'Sprężyna skrobaka', [.18, .56, .12], .07, .46, 6, { axis: 'x', from: 'licz', does: 'Dociska skrobak do blachy' });
      k.pipe('smar', 'Rurka smarowania', [[-.3, -.62, .06], [.1, -.62, .08], [.46, -.62, .06]], .04, { from: 'kor', does: 'Doprowadza olej, ale nie do lodów' });
      lever(k, 'zap', 'Zapadka kierunku', [.72, .48, .1], [[0, 0, 0], [-.02, -.12, 0], [-.1, -.22, 0]], { from: 'kor', does: 'Nie pozwala kręcić do tyłu' });
    },
  },
  {
    id: 'wrotki', cat: 'dom', name: 'Wrotka na klucz', rareName: 'Wrotka kurierki z podziemia', value: 190, raw: 'steel', view: [-.6, .42], open: [-.1, 1.1], sound: 'skate',
    build(k) {
      k.part('rama', { name: 'Rama' }, () => { k.m(box(3.5, .1, .5, .03), 'steel', [0, -.62, 0]); for (const x of [-1.15, 1.15]) { k.m(box(.34, .5, .6, .06), 'steel', [x, -.78, 0]); k.m(cyl(.055, 1.56), 'steel', [x, -1.0, 0], AZ); } k.m(box(2.0, .5, .08, .03), 'steel', [0, -.45, -.5]); k.m(box(2.0, .5, .08, .03), 'steel', [0, -.45, .5]); });
      for (const [id, x, z] of [['k1', 1.15, 1], ['k2', 1.15, -1], ['k3', -1.15, 1], ['k4', -1.15, -1]]) k.part(id, { name: 'Kółko', at: [x, -1.0, z * .58], spin: { axis: 'z', rate: -9 } }, () => { k.m(lathe([[.12, -.17], [.38, -.17], [.42, -.12], [.42, .12], [.38, .17], [.12, .17]]), 'w_czerwony', [0, 0, 0], AZ); k.m(ring(.2, .06, .37), 'chrome', [0, 0, 0], AZ); k.m(around(sph(.026), 8, .13), 'steel', [0, 0, z * .18], AZ, 8); k.m(cyl(.06, .42, .06, 6), 'brass', [0, 0, 0], AZ); });
      k.part('pieta', { name: 'Zapiętek z paskiem' }, () => { k.m(tube([[-1.0, -.1, .62], [-1.55, -.05, .5], [-1.8, 0, 0], [-1.55, -.05, -.5], [-1.0, -.1, -.62]], .07), 'steel'); k.m(extr(s => { s.absarc(0, 0, .72, H + .45, H * 3 - .45, false); s.absarc(0, 0, .62, H * 3 - .45, H + .45, true); }, .8, { bevel: .02 }), 'leather', [-1.12, .28, 0], [-H, 0, 0]); k.m(tube([[-1.35, .42, .62], [-.9, .82, .5], [-.7, 1.0, 0], [-.9, .82, -.5], [-1.35, .42, -.62]], .06), 'leather'); k.m(box(.26, .22, .06, .03), 'brass', [-.98, .76, .56], [.3, 0, .6]); });
      k.part('nosek', { name: 'Zaciski noska' }, () => { for (const z of [-1, 1]) { k.m(tube([[1.4, -.3, z * .5], [1.45, -.02, z * .62], [1.3, .22, z * .56], [1.05, .25, z * .42]], .065), 'steel'); k.m(box(.5, .3, .07, .03), 'steel', [1.25, -.12, z * .64]); for (let i = 0; i < 4; i++) k.m(sph(.03), 'steel', [1.08 + i * .11, -.12, z * .69]); } });
      k.part('platforma', { name: 'Platforma', at: [0, -.22, 0], cover: [0, 1, 0] }, () => { k.m(extr(s => { s.moveTo(-1.6, -.4); s.quadraticCurveTo(-1.75, 0, -1.6, .4); s.lineTo(-.2, .42); s.quadraticCurveTo(.6, .62, 1.5, .56); s.quadraticCurveTo(1.85, 0, 1.5, -.56); s.quadraticCurveTo(.6, -.62, -.2, -.42); }, .12, { bevel: .03 }), 'paint', [0, 0, 0], [-H, 0, 0]); for (let i = 0; i < 12; i++) k.m(box(.05, .03, .6, .01, .8), 'rubber', [-1.2 + i * .22, .07, 0]); k.m(cyl(.12, .05), 'brass', [.0, .08, 0]); });
      for (const [x, z] of [[-1.42, .24], [-1.42, -.24], [1.4, .36], [1.4, -.36]]) k.fix('screw', 'platforma', [x, -.14, z], [0, 1, 0], .8);
      k.frame('top', [0, -.55, 0], { m: .04 }); const T = { worn: 'starte na gładko', dry: 'piszczy, brakuje smaru', dust: 'pełne piachu', bits: 'wpadły drobne kamyki' };
      k.base('blacha', () => { for (const x of [-1.5, 1.5]) for (const y of [-.18, .18]) k.m(cyl(.035, .08), 'brass', [x, y, .02], AZ); });
      const bear = (id, n, u, v, from, can) => k.mp(id, n, 'shaft', [u, v, .1], { from, R: .17, spin: { axis: 'z', rate: 4 }, can, txt: T, does: 'Osiem kulek, żeby jechało samo' }, () => { k.m(ring(.17, .13, .1), 'chrome', [0, 0, 0], AZ); k.m(around(sph(.028), 8, .1), 'steel', [0, 0, 0], AZ, 8); k.m(ring(.07, .035, .1), 'chrome', [0, 0, 0], AZ); });
      k.mp('sruba', 'Śruba regulacji', 'shaft', [0, 0, .1], { R: .42, can: ['dry', 'bent', 'dust'], spinY: 1, spin: { axis: 'x', rate: 2 }, does: 'Klucz z szyi: wrotka rośnie razem ze stopą' }, () => { k.m(cyl(.06, 1.1), 'steel', [0, 0, 0], AX); for (let i = 0; i < 16; i++) k.m(tor(.066, .012), 'steel', [-.48 + i * .064, 0, 0], [0, H, 0]); k.m(cyl(.11, .1, .11, 6), 'brass', [.56, 0, 0], AX); });
      bear('l1', 'Łożysko przednie lewe', 1.06, .22, 'sruba', ['dust', 'bits']); bear('l2', 'Łożysko przednie prawe', 1.06, -.22, 'sruba', ['dry', 'worn']);
      k.spring('g1', 'Przedni amortyzator', [.78, 0, .14], .1, .26, 3, { axis: 'z', mat: 'rubber', from: ['l1', 'l2'], does: 'Guma i sprężyna, zanim wymyślono asfalt' });
      k.spring('g2', 'Tylny amortyzator', [-.78, 0, .14], .1, .26, 3, { axis: 'z', mat: 'rubber', from: 'sruba', does: 'Bierze na siebie krawężniki' });
      bear('l3', 'Łożysko tylne lewe', -1.06, .22, 'g2', ['dry', 'dust']); bear('l4', 'Łożysko tylne prawe', -1.06, -.22, 'g2', ['worn', 'bits']);
    },
    run(p, t, m) { m.inner.position.x = -m.t.center.x + .2 * Math.sin(t * 1.8); m.inner.position.y = -m.t.center.y; },
  },
  {
    id: 'wywrotka', cat: 'dom', name: 'Blaszana wywrotka', rareName: 'Wywrotka z wystawy fabryki', value: 240, raw: 'steel', view: [-.65, .34], open: [-.15, 1.15], sound: 'dump', lamp: [2.12, -.2, .5, '#ffdf9a', 1.3, 1.3, [2.12, -.2, -.5]],
    build(k) {
      k.part('rama', { name: 'Rama' }, () => { k.m(box(4.1, .14, 1.0, .04), 'black', [0, -.62, 0]); for (const z of [-.42, .42]) k.m(box(3.9, .2, .1, .03), 'iron', [0, -.52, z]); for (const x of [-1.25, 1.3]) k.m(cyl(.055, 1.75), 'steel', [x, -.78, 0], AZ); k.m(box(.16, .24, 1.7, .05), 'chrome', [2.08, -.55, 0]); });
      const wheel = (id, x, z, w = .3) => k.part(id, { name: 'Koło', at: [x, -.78, z * .86], spin: { axis: 'z', rate: -6 } }, () => { k.m(lathe([[.22, -w / 2], [.42, -w / 2], [.5, -w / 3], [.5, w / 3], [.42, w / 2], [.22, w / 2]]), 'rubber', [0, 0, 0], AZ); k.m(around(box(.05, w * .9, .09, .015, 1), 16, .49), 'rubber', [0, 0, 0], AZ, 16); k.m(cyl(.28, w * .9), 'w_czerwony', [0, 0, 0], AZ); k.m(sph(.1), 'chrome', [0, 0, z * w * .42]); }); wheel('k1', 1.3, 1); wheel('k2', 1.3, -1); wheel('k3', -1.25, 1, .36); wheel('k4', -1.25, -1, .36);
      k.part('kabina', { name: 'Kabina' }, () => { k.m(extr(s => { s.moveTo(.42, -.5); s.lineTo(.42, .95); s.quadraticCurveTo(.44, 1.05, .56, 1.05); s.lineTo(1.12, 1.05); s.quadraticCurveTo(1.24, 1.04, 1.28, .9); s.lineTo(1.42, .3); s.lineTo(1.98, .2); s.quadraticCurveTo(2.1, .15, 2.1, 0); s.lineTo(2.1, -.5); s.lineTo(1.86, -.5); s.absarc(1.3, -.68, .6, .3, Math.PI - .3, false); }, 1.46, { bevel: .07 }), 'paint'); for (const z of [-.74, .74]) k.m(extr([[.58, .3], [1.24, .3], [1.12, .88], [.58, .88]], .04, { bevel: .015 }), 'window', [0, 0, z]); k.m(box(.05, .56, 1.1, .015), 'window', [1.33, .62, 0], [0, 0, .24]); for (const z of [-.5, .5]) { k.m(sph(.16), 'white', [2.05, -.2, z]); k.m(tor(.165, .035), 'chrome', [2.08, -.2, z], [0, H, 0]); } for (let i = 0; i < 6; i++) k.m(box(.05, .035, .56, .012), 'chrome', [2.12, -.42 + i * .085, 0]); k.m(cyl(.08, .06), 'chrome', [1.72, .27, 0]); });
      k.part('korbka', { name: 'Korbka podnośnika', at: [-.1, -.42, .62], spin: { axis: 'z', rate: 3 } }, () => { k.m(cyl(.1, .16), 'brass', [0, 0, 0], AZ); k.m(rod([0, 0, .08], [0, -.3, .08], .035), 'steel'); k.m(sph(.08), 'black', [0, -.32, .14]); });
      k.part('skrzynia', { name: 'Skrzynia ładunkowa', at: [-.95, .2, 0], cover: [0, 1, 0] }, () => { k.m(shell(2.5, .9, 1.7, .09, 't', .03), 'paint', [0, .1, 0], [0, 0, 0], 5); for (let i = 0; i < 5; i++) for (const z of [-.88, .88]) k.m(box(.09, .9, .07, .02), 'paint', [-1 + i * .5, .1, z]); for (const z of [-.86, .86]) k.m(box(2.6, .1, .14, .03), 'chrome', [0, .56, z]); k.m(box(.7, .08, 1.7, .03), 'paint', [1.45, .62, 0], [0, 0, .12]); for (let i = 0; i < 14; i++) k.m(sph(.18 + (i % 4) * .05), 'coffee', [-.85 + (i % 5) * .42, .12 + (i % 3) * .08, -.45 + (i >> 2) * .28]); });
      for (const x of [-1.95, .0]) for (const z of [-.62, .62]) k.fix('screw', 'skrzynia', [x, -.16, z * 1.44], [0, .25, Math.sign(z)], .8);
      k.frame('top', [-.75, -.5, 0], { m: .036, ls: .085 });
      k.base('dno', () => { k.m(box(2.2, .78, .04, .015, .4), 'steel', [0, 0, -.03]); for (const x of [-1, 1]) for (const y of [-.32, .32]) k.m(cyl(.03, .06), 'brass', [x, y, .0], AZ); });
      k.wheel('slim', 'Ślimak korbki', { at: [.62, -.1], pin: [9, 0], pmat: 'steel', does: 'Kręcisz lekko, a podnosi tonę piasku', deco: z => k.m(coil(.1, .022, .22, 4), 'brass', [0, 0, z + .14], AZ) });
      k.wheel('kolo', 'Koło ślimakowe', { mesh: ['slim', 2.9], big: [19, 0], pin: [8, 1], does: 'Zamienia wiele obrotów na jeden mocny' });
      k.wheel('waln', 'Koło podnośnika', { mesh: ['kolo', 3.4], big: [14, 1], mat: 'copper', does: 'Obraca wał, na którym leży skrzynia' });
      k.mp('ramie', 'Ramię podnośnika', 'shaft', [-.86, .08, .16], { from: 'waln', R: .26, swing: { axis: 'z', amp: .2, f: 2 }, does: 'Pcha skrzynię do góry' }, () => { k.m(box(.12, .62, .08, .03, .5), 'iron'); for (const y of [-.26, .26]) k.m(cyl(.07, .14), 'brass', [0, y, 0], AZ); });
      k.spring('spr', 'Sprężyna powrotna', [-.5, -.3, .1], .055, .4, 6, { axis: 'x', from: 'ramie', does: 'Pomaga skrzyni wrócić' });
      lever(k, 'klapa', 'Zatrzask klapy', [-.94, -.31, .1], [[0, 0, 0], [.08, .06, 0], [.2, .03, 0]], { from: 'ramie', R: .18, does: 'Otwiera tylną klapę we właściwej chwili' });
      k.plug('bat', 'Bateria reflektorów', [.82, .26, .08], { R: .2, does: 'Świeci nawet w piaskownicy po zmroku' }, () => { k.m(cyl(.085, .42), 'red', [0, 0, 0], AX); k.m(cyl(.088, .1), 'black', [-.15, 0, 0], AX); k.m(cyl(.03, .05), 'chrome', [.23, 0, 0], AX); });
      k.wires('kab', 'Przewody reflektorów', [[[.5, .3, .05], [.3, -.32, .06], 'czerwony'], [[.36, .3, .05], [.92, -.32, .06], 'żółty']], { from: 'bat', R: .25, does: 'Biegną pod kabiną do żarówek' });
    },
    run(p, t) { const a = Math.min(.62, Math.max(0, t - .6) * .35), g = p.skrzynia.g; g.rotation.z = a; g.position.x = p.skrzynia.home.x - a * .35; g.position.y = p.skrzynia.home.y + a * .95; },
  },
  {
    id: 'mikrometr', cat: 'technika', nopaint: 1, name: 'Mikrometr', rareName: 'Wzorzec z zamkniętej fabryki', value: 265, raw: 'steel', view: [-.3, .2], open: [0, .12], sound: 'micro',
    build(k) {
      const arc = (R, r) => s => { s.absarc(0, 0, R, Math.PI * .97, Math.PI * 2.03, false); s.absarc(0, 0, r, Math.PI * 2.03, Math.PI * .97, true); };
      k.part('kablak', { name: 'Kabłąk' }, () => { k.m(extr(arc(1.35, .98), .34, { bevel: .06 }), 'iron', [-.95, .25, 0]); for (const x of [-1.17, 1.17]) k.m(box(.42, .52, .36, .06), 'iron', [-.95 + x, .4, 0]); k.m(cyl(.13, .3), 'chrome', [-1.86, .4, 0], AX); k.m(cyl(.13, .1), 'gold', [-1.68, .4, 0], AX); for (let i = 0; i < 12; i++) { const a = Math.PI * (1.12 + i * .0691); k.m(cyl(.035, .37), 'steel', [-.95 + 1.17 * Math.cos(a), .25 + 1.17 * Math.sin(a), 0], AZ); } });
      k.part('wrzeciono', { name: 'Wrzeciono' }, () => { k.m(cyl(.13, 1.1), 'chrome', [-.38, .4, 0], AX); k.m(cyl(.13, .08), 'gold', [-.95, .4, 0], AX); });
      k.part('zacisk', { name: 'Dźwignia blokady', at: [.24, .4, .22] }, () => { k.m(cyl(.1, .14), 'brass', [0, 0, 0], AZ); k.m(tube([[0, 0, .04], [.02, .2, .08], [.08, .36, .1]], .04), 'brass'); });
      k.part('plytka', { name: 'Okładzina kabłąka', at: [-.95, -.92, .19], cover: [0, 0, 1] }, () => { k.m(extr(s => { s.absarc(0, 1.17, 1.3, Math.PI * 1.27, Math.PI * 1.73, false); s.absarc(0, 1.17, 1.03, Math.PI * 1.73, Math.PI * 1.27, true); }, .08, { bevel: .025 }), 'black'); k.decal('zakres', .9, .2, g => { g.fillStyle = '#e9e0cd'; g.font = '700 11px Georgia,serif'; g.fillText('0 – 25 mm  0,01', 50, 11); }, [0, .0, .045], [0, 0, 0], false); });
      for (const s of [-1, 1]) k.fix('screw', 'plytka', [-.95 + s * .66, .25 - .97, .24], [0, 0, 1], .55);
      k.part('beben', { name: 'Bęben z podziałką', at: [1.75, .4, 0], cover: [1, 0, 0] }, () => { k.m(lathe([[.36, -.95], [.42, -.86], [.44, .5], [.4, .56], [.4, .9], [0, .95]]), 'chrome', [0, 0, 0], [0, 0, -H]); for (let i = 0; i < 25; i++) { const a = i / 25 * Math.PI * 2; k.m(box(i % 5 ? .1 : .18, .012, .012, .002, 1), 'black', [-.76, .43 * Math.cos(a), .43 * Math.sin(a)], [a, 0, 0]); } k.m(around(box(.05, .4, .03, .008, 1), 28, .43), 'steel', [.1, 0, 0], AX, 28); });
      k.fix('screw', 'beben', [2.72, .4, 0], [1, 0, 0], .9);
      k.frame('front', [1.3, .4, 0], { m: .04 }); const T = { dry: 'chodzi ciężko, brak oleju', worn: 'zerwany gwint', bent: 'minimalnie krzywe, a tu to wieczność', dust: 'opiłki w gwincie', bits: 'opiłki w gwincie' };
      k.base('os', () => { k.m(cyl(.09, 2.2), 'steel', [0, 0, 0], AX); });
      k.mp('skala', 'Tuleja z podziałką', 'dial', [-.72, 0, .02], { R: .26, must: 'tune', turn: 1, does: 'Po każdej naprawie trzeba ją ustawić na zero' }, () => { k.m(cyl(.26, .5), 'chrome', [0, 0, 0], AX); for (let i = 0; i < 10; i++) k.m(box(.01, i % 5 ? .08 : .14, .01, .002, 1), 'black', [-.2 + i * .045, .04, .26]); k.m(box(.46, .012, .012, .002, 1), 'black', [0, 0, .262]); });
      k.mp('sruba', 'Śruba mikrometryczna', 'shaft', [-.18, 0, .04], { from: 'skala', R: .26, spin: { axis: 'x', rate: 3 }, can: ['dry', 'bits'], txt: T, does: 'Jeden obrót to dokładnie pół milimetra' }, () => { k.m(cyl(.17, .5), 'steel', [0, 0, 0], AX); for (let i = 0; i < 13; i++) k.m(tor(.17, .014), 'steel', [-.23 + i * .038, 0, 0], [0, H, 0]); });
      k.mp('nakr', 'Nakrętka gwintu', 'shaft', [.24, 0, .04], { from: 'sruba', R: .24, can: ['worn', 'dry'], txt: T, does: 'Kasuje luz, zanim go zobaczysz' }, () => { k.m(cyl(.24, .16, .24, 6), 'brass', [0, 0, 0], AX); k.m(ring(.2, .1, .22), 'brass', [0, 0, 0], AX); });
      k.mp('zapadka', 'Zapadka sprzęgiełka', 'comb', [.5, 0, .04], { from: 'nakr', R: .22, txt: T, can: ['bent', 'dust'], does: 'Terkocze, gdy nacisk jest już dobry' }, () => { k.m(cyl(.13, .1), 'steel', [0, 0, 0], AX); k.m(around(box(.05, .1, .05, .008, 1), 14, .16), 'steel', [0, 0, 0], AX, 14); });
      k.spring('spr', 'Sprężyna sprzęgiełka', [.78, 0, .04], .12, .3, 5, { axis: 'x', from: 'zapadka', does: 'Każdy pomiar z tą samą siłą' });
      k.mp('blok', 'Pierścień blokady', 'shaft', [-1.04, 0, .06], { from: 'skala', R: .24, can: ['dry', 'bent', 'bits'], txt: T, does: 'Trzyma wynik, póki go nie zapiszesz' }, () => { k.m(ring(.27, .15, .1), 'brass', [0, 0, 0], AX); k.m(around(box(.03, .1, .03, .006, 1), 16, .27), 'brass', [0, 0, 0], AX, 16); });
    },
  },
  {
    id: 'imadlo', cat: 'technika', name: 'Imadło', rareName: 'Imadło odlane z dzwonu', value: 295, raw: 'steel', view: [-.55, .36], open: [-.1, 1.12], sound: 'vise',
    build(k) {
      k.part('podstawa', { name: 'Podstawa' }, () => { k.m(cyl(1.25, .22), 'paint', [-.2, -1.5, 0]); k.m(cyl(.95, .3, .8), 'paint', [-.2, -1.26, 0]); for (let i = 0; i < 4; i++) { const a = i * H + H / 2, c = Math.cos(a), s = Math.sin(a); k.m(cyl(.28, .2), 'paint', [-.2 + 1.2 * c, -1.52, 1.2 * s]); k.m(cyl(.13, .1, .13, 6), 'steel', [-.2 + 1.2 * c, -1.38, 1.2 * s]); } for (let i = 0; i < 24; i++) k.m(box(.02, .08, .05, .004, 1), 'steel', [-.2 + .96 * Math.cos(i * .262), -1.38, .96 * Math.sin(i * .262)]); });
      k.part('korpus', { name: 'Korpus' }, () => { k.m(shell(2.3, .9, 1.1, .12, 't', .05), 'paint', [-.25, -.72, 0], [0, 0, 0], 5); k.m(extr(s => { s.moveTo(-1.4, -.4); s.lineTo(-.5, -.4); s.lineTo(-.5, .62); s.lineTo(-1.0, .62); s.quadraticCurveTo(-1.45, .5, -1.4, -.4); }, 1.7, { bevel: .08 }), 'paint', [0, .2, 0]); k.m(box(.7, .1, .9, .03), 'steel', [-1.2, .5, 0]); k.m(box(.14, .4, 1.8, .03), 'steel', [-.42, .66, 0]); for (let i = 0; i < 10; i++) k.m(box(.02, .34, .05, .004, 1), 'iron', [-.34, .66, -.78 + i * .173]); });
      k.part('szczeka', { name: 'Szczęka ruchoma', at: [.6, 0, 0] }, () => { k.m(extr(s => { s.moveTo(-.2, -.75); s.lineTo(1.0, -.75); s.lineTo(1.05, -.2); s.quadraticCurveTo(.95, .5, .5, .82); s.lineTo(-.2, .82); }, 1.0, { bevel: .08 }), 'paint', [.32, 0, 0]); k.m(box(.5, .5, 1.7, .08), 'paint', [.38, .58, 0]); k.m(box(.14, .4, 1.8, .03), 'steel', [.08, .66, 0]); for (let i = 0; i < 10; i++) k.m(box(.02, .34, .05, .004, 1), 'iron', [.0, .66, -.78 + i * .173]); });
      k.part('dzwignia', { name: 'Dźwignia', at: [2.15, -.45, 0], spin: { axis: 'x', rate: 2 } }, () => { k.m(cyl(.2, .4), 'steel', [0, 0, 0], AX); k.m(sph(.24), 'steel', [.24, 0, 0]); k.m(cyl(.06, 2.1), 'chrome', [.24, 0, 0], [.7, 0, 0]); for (const s of [-1, 1]) k.m(sph(.12), 'chrome', [.24, s * .8, s * .68]); });
      k.part('oslona', { name: 'Osłona śruby', at: [.0, -.22, 0], cover: [0, 1, 0] }, () => { k.m(box(1.0, .1, 1.12, .04), 'paint'); k.m(box(.6, .04, .4, .015), 'brass', [0, .06, 0]); k.decal('rok', .5, .3, g => { g.fillStyle = '#14100c'; g.font = '800 34px Georgia,serif'; g.fillText('1911', 50, 32); }, [0, .083, 0], [-H, 0, 0], false); });
      for (const x of [-.38, .38]) for (const z of [-.44, .44]) k.fix('screw', 'oslona', [x, -.16, z], [0, 1, 0], .7);
      k.frame('top', [0, -.95, 0], { m: .04 }); const T = { dry: 'zatarte, brakuje smaru', worn: 'zerwany gwint', bent: 'skrzywione, ktoś użył rury jako przedłużki', dust: 'zapchane opiłkami', bits: 'utknęły w tym opiłki' };
      k.base('koryto', () => { k.m(box(2.0, .84, .04, .015, .4), 'iron', [-.25, 0, -.1]); for (const v of [-.36, .36]) k.m(box(1.9, .06, .14, .015, .5), 'steel', [-.25, v, -.02]); });
      k.mp('sruba', 'Śruba pociągowa', 'shaft', [.06, 0, .3], { R: .4, spin: { axis: 'x', rate: 2 }, can: ['dry', 'dust', 'bent'], txt: T, does: 'Gwint trapezowy. Kręcisz dwoma palcami, a trzyma jak dwóch ludzi' }, () => { k.m(cyl(.12, .84), 'steel', [0, 0, 0], AX); for (let i = 0; i < 12; i++) k.m(tor(.125, .024), 'steel', [-.38 + i * .069, 0, 0], [0, H, 0]); });
      k.mp('nakr', 'Nakrętka pociągowa', 'shaft', [-.5, 0, .3], { from: 'sruba', R: .26, can: ['worn', 'bits'], txt: T, does: 'Siedzi w korpusie i zamienia obrót na ścisk' }, () => { k.m(box(.24, .4, .3, .05, .5), 'brass'); k.m(ring(.17, .1, .32), 'brass', [0, 0, 0], AX); for (const y of [-.14, .14]) k.m(cyl(.03, .04), 'steel', [0, y, .16], AZ); });
      k.mp('klin', 'Klin prowadnicy', 'comb', [.02, .3, .2], { from: 'nakr', R: .3, txt: T, can: ['bent', 'dust'], does: 'Kasuje luz szczęki' }, () => { k.m(box(.8, .08, .12, .02, .4), 'steel'); for (let i = 0; i < 4; i++) k.m(cyl(.035, .1), 'brass', [-.3 + i * .2, .05, 0]); });
      k.spring('spr', 'Sprężyna odpychająca', [.02, -.29, .2], .08, .6, 7, { axis: 'x', from: 'nakr', does: 'Odsuwa szczękę, gdy popuszczasz śrubę' });
      k.mp('loz', 'Łożysko oporowe', 'shaft', [.62, 0, .3], { from: 'spr', R: .2, spin: { axis: 'x', rate: 2 }, can: ['dry', 'worn', 'dust'], txt: T, does: 'Bierze na siebie całą siłę ścisku' }, () => { k.m(ring(.2, .12, .06), 'chrome', [-.05, 0, 0], AX); k.m(around(sph(.032), 9, .16), 'steel', [0, 0, 0], AX, 9); k.m(ring(.2, .12, .06), 'chrome', [.05, 0, 0], AX); });
      axle(k, 'sworz', 'Sworzeń obrotu', [-.92, 0, .16], .1, { from: 'klin', can: ['dry', 'bits', 'bent'], txt: T, does: 'Pozwala obrócić całe imadło' });
    },
    run(p, t) { p.szczeka.g.position.x = p.szczeka.home.x - .16 * Math.min(1, t / 2) + .16; },
  },
];
