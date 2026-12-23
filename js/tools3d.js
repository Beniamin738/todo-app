// Narzędzia jako modele 3D. Końcówka robocza leży w punkcie (0,0,0), a oś Y wskazuje od powierzchni.
import * as T from '../vendor/three.js';
import { box, cyl, lathe, ring, tube, sph, tor, merge, around, extr, H, AX, AZ } from './kit.js';
const mat = (color, metalness = 0, roughness = .5) => new T.MeshStandardMaterial({ color, metalness, roughness });
const G = { steel: mat('#cfd5d8', 1, .22), dark: mat('#33363c', .4, .4), wood: mat('#b5703c', 0, .45), red: mat('#d23b2e', .05, .3), yellow: mat('#f2b92f', 0, .4), brass: mat('#e6b04b', 1, .25), blue: mat('#2f75b5', .05, .35), foam: mat('#f4c84a', 0, .95), scour: mat('#3f8f5b', 0, 1), cloth: mat('#f3efe4', 0, .95), bristle: mat('#e2c08a', 0, .9) };
const group = l => { const g = new T.Group(); for (const [geo, m, p = [0, 0, 0], r = [0, 0, 0]] of l) { const k = new T.Mesh(geo, m); k.position.set(...p); k.rotation.set(...r); k.castShadow = true; g.add(k); } return g; };
const paintMat = mat('#c8372d', 0, .3);
export const setPaint = hex => paintMat.color.set(hex);
const handle = (m, len, r = .1) => lathe([[0, 0], [r * .8, 0], [r, len * .15], [r * .85, len * .5], [r * 1.1, len * .85], [r * .8, len], [0, len]]);
const M = {
  wash: () => group([[box(.62, .2, .42, .09), G.foam, [0, .12, 0]], [box(.63, .07, .43, .03), G.scour, [0, .25, 0]]]),
  rust: () => group([[merge([...Array(28)].map((_, i) => cyl(.012, .22, .012, 5).translate(-.2 + (i % 7) * .067, .11, -.1 + (i / 7 | 0) * .067))), G.brass], [box(.56, .1, .32, .04), G.wood, [0, .26, 0]], [handle(G.wood, .95, .09), G.wood, [.2, .28, 0], [0, 0, -1.05]]]),
  strip: () => group([[box(.62, .035, .4, .01, 1), G.steel, [0, .16, .15], [.7, 0, 0]], [box(.2, .06, .2, .02, 1), G.steel, [0, .34, .38], [.7, 0, 0]], [handle(G.red, .8, .1), G.red, [0, .4, .46], [.95, 0, 0]]]),
  paint: () => group([[merge([...Array(24)].map((_, i) => cyl(.02, .34, .02, 5).translate(-.2 + (i % 8) * .057, .17, -.06 + (i / 8 | 0) * .06))), paintMat], [box(.52, .2, .22, .04), G.steel, [0, .42, 0]], [handle(G.wood, .95, .1), G.wood, [0, .5, 0]]]),
  polish: () => group([[lathe([[0, 0], [.34, .01], [.38, .08], [.3, .16], [0, .18]]), G.cloth], [cyl(.27, .1), G.blue, [0, .2, 0]], [handle(G.blue, .7, .12), G.blue, [0, .24, 0], [0, 0, -.5]]]),
  screw: () => group([[cyl(.045, .8, .045, 8), G.steel, [0, .42, 0]], [box(.13, .1, .03, .01, 1), G.steel, [0, .04, 0]], [box(.03, .1, .13, .01, 1), G.steel, [0, .04, 0]], [cyl(.1, .1), G.dark, [0, .84, 0]], [lathe([[0, 0], [.13, .02], [.17, .16], [.15, .5], [.17, .7], [.12, .82], [0, .84]]), G.yellow, [0, .86, 0]], [around(box(.03, .5, .04, .01, 1), 8, .165, .4), G.dark, [0, .84, 0]]]),
  power: () => group([[cyl(.045, .3, .045, 8), G.steel, [0, .15, 0]], [cyl(.12, .22, .17), G.dark, [0, .38, 0]], [cyl(.22, .6), G.yellow, [0, .78, 0]], [cyl(.19, .1), G.dark, [0, 1.12, 0]], [box(.24, .24, .8, .08), G.yellow, [0, .84, .45]], [box(.34, .42, .28, .06), G.dark, [0, .84, .9]]]),
  wrench: () => group([[ring(.24, .14, .1), G.steel, [0, .06, 0]], [box(.9, .07, .16, .03, .4), G.steel, [.62, .06, 0]], [ring(.2, .11, .1), G.steel, [1.12, .06, 0]], [box(.5, .085, .08, .02, .4), G.red, [.62, .07, 0]]]),
  pliers: () => group([[tube([[-.05, 0, 0], [-.14, .22, 0], [-.05, .45, 0], [.12, .75, 0], [.2, 1.25, 0]], .05), G.steel], [tube([[.05, 0, 0], [.14, .22, 0], [.05, .45, 0], [-.12, .75, 0], [-.2, 1.25, 0]], .05), G.steel], [cyl(.1, .14), G.dark, [0, .46, 0], AZ], [tube([[.13, .78, 0], [.19, 1, 0], [.21, 1.35, 0]], .085), G.red], [tube([[-.13, .78, 0], [-.19, 1, 0], [-.21, 1.35, 0]], .085), G.red]]),
  hammer: () => group([[cyl(.15, .22), G.steel, [0, .11, 0]], [box(.2, .24, .2, .04, 1), G.dark, [0, .32, 0]], [cyl(.05, .3, .13), G.steel, [0, .55, 0]], [handle(G.wood, 1.3, .08), G.wood, [.05, .33, 0], AX]]),
  oil: () => group([[tube([[0, .04, 0], [.08, .3, 0], [.3, .52, 0]], .028), G.brass], [lathe([[0, -.02], [.3, 0], [.32, .1], [.26, .3], [.08, .44], [.05, .52], [0, .53]]), G.red, [.52, .3, 0], [0, 0, -.35]], [tor(.17, .03), G.brass, [.9, .55, 0]]]),
};
const cache = {}; export const tool3d = id => cache[id] ??= M[id]();
