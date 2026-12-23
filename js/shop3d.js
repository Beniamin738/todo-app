// Sklepik 3D: półki, lada, ozdoby i klienci.
import * as T from '../vendor/three.js';
import { box, cyl, lathe, ring, tube, sph, tor, dome, merge, around, H, AX, AZ } from './kit.js';
import { renderer, lights, view, thumbNow } from './render.js';
import { customerById } from './data/customers.js';
const mats = {}, mat = (c, r = .7, m = 0) => mats[c + r + m] ??= new T.MeshStandardMaterial({ color: c, roughness: r, metalness: m });
const add = (g, geo, m, p = [0, 0, 0], r = [0, 0, 0], s = 1) => { const k = new T.Mesh(geo, m); k.position.set(...p); k.rotation.set(...r); k.scale.setScalar(s); k.castShadow = k.receiveShadow = true; g.add(k); return k; };
const slot = i => [-1.72 + (i % 4) * 1.15, i < 4 ? 1.24 : 2.5];

function person(id) {
  const l = customerById[id].look, g = new T.Group(), skin = mat(l.skin, .65), hair = mat(l.hair, .8), coat = mat(l.coat, .85), dark = mat('#2a2022', .5);
  add(g, lathe([[0, -1.3], [.62, -1.3], [.6, -.6], [.46, -.1], [.3, .1], [.14, .16], [0, .17]]), coat); add(g, cyl(.13, .2), skin, [0, .2, 0]); add(g, sph(.42), skin, [0, .62, 0]);
  for (const x of [-1, 1]) { add(g, sph(.05), dark, [x * .15, .66, .385]); add(g, sph(.07), mat('#e98f80', .8), [x * .25, .53, .31], [0, 0, 0], .9); add(g, sph(.085), skin, [x * .42, .6, 0]); add(g, tube([[x * .4, -.02, 0], [x * .6, -.4, .12], [x * .42, -.72, .42]], .11), coat); add(g, sph(.11), skin, [x * .4, -.74, .48]); add(g, tube([[x * .22, .78, .36], [x * .15, .8, .39], [x * .09, .78, .4]], .018), hair); }
  add(g, sph(.06), skin, [0, .57, .42]); add(g, tube([[-.09, .44, .375], [0, .4, .395], [.09, .44, .375]], .018), mat('#a8423a', .6));
  const cap = (s = 1, y = .7, z = -.05) => { const k = add(g, sph(.45), hair, [0, y, z]); k.scale.set(s, .92, s); return k; };
  if (l.style === 'elegant') { cap(1, .76, -.09); add(g, tube([[-.17, .5, .4], [0, .53, .43], [.17, .5, .4]], .045), hair); add(g, cyl(.56, .05), dark, [0, 1.0, 0]); add(g, cyl(.34, .42, .32), dark, [0, 1.2, 0]); add(g, cyl(.345, .08), mat('#b0392e'), [0, 1.06, 0]); }
  if (l.style === 'kok') { cap(1.03, .75, -.08); add(g, sph(.2), hair, [0, 1.2, -.08]); for (const x of [-1, 1]) add(g, sph(.13), hair, [x * .36, .72, .1]); }
  if (l.style === 'czapka') { cap(1, .7, -.1); add(g, dome(.46, .34), mat('#7a4a32', .9), [0, .78, -.02]); add(g, cyl(.32, .04), mat('#7a4a32', .9), [0, .82, .3]); add(g, tube([[-.2, .49, .39], [-.08, .51, .43], [0, .48, .44], [.08, .51, .43], [.2, .49, .39]], .05), hair); }
  if (l.style === 'babcia') { cap(1.06, .76, -.09); add(g, sph(.22), hair, [0, 1.16, -.12]); for (const x of [-1, 1]) for (let i = 0; i < 3; i++) add(g, sph(.12), hair, [x * (.3 + i * .05), .95 - i * .15, .16 - i * .05]); }
  if (l.style === 'fala') { cap(1, .77, -.08); add(g, tube([[-.34, .98, .12], [0, 1.15, .22], [.34, .95, .14]], .15), hair); }
  if (l.extra === 'okulary') { for (const x of [-1, 1]) add(g, tor(.11, .018), mat('#c79a3a', .3, .8), [x * .15, .65, .42]); add(g, tube([[-.04, .66, .43], [0, .68, .44], [.04, .66, .43]], .015), mat('#c79a3a', .3, .8)); add(g, tor(.3, .07), mat('#e9d8d0', .9), [0, .14, .04], [H, 0, 0]); }
  if (l.extra === 'monokl') { add(g, tor(.11, .018), mat('#e0b24b', .3, .9), [.15, .65, .42]); add(g, box(.24, .12, .06, .03, 1), mat('#b0392e'), [0, .13, .27]); }
  if (l.extra === 'plecak') { for (const x of [-1, 1]) add(g, tube([[x * .24, .1, .1], [x * .28, -.2, .42], [x * .3, -.6, .5]], .045), mat('#3f6b4d')); add(g, box(.7, .8, .3, .1, .3), mat('#3f6b4d'), [0, -.3, -.5]); }
  if (l.extra === 'szalik') { add(g, tor(.27, .1), mat('#f0c04a', .95), [0, .16, .03], [H, 0, .1]); add(g, box(.18, .6, .08, .04, .3), mat('#f0c04a', .95), [.18, -.16, .38], [.15, 0, -.1]); }
  g.scale.setScalar(.76); return g;
}
const DECO = {
  roslina: g => { add(g, lathe([[0, 0], [.17, 0], [.24, .34], [.2, .34], [.18, .28], [0, .28]]), mat('#c0603a', .8), [-2.0, -.62, 1.7]); for (let i = 0; i < 13; i++) { const a = i * 2.4, r = .3 + (i % 3) * .12; add(g, tube([[0, 0, 0], [Math.cos(a) * r * .6, .45, Math.sin(a) * r * .6], [Math.cos(a) * r * 1.3, .32, Math.sin(a) * r * 1.3]], .035), mat(i % 2 ? '#4f8a4a' : '#6ba55a', .8), [-2.0, -.32, 1.7]); } },
  makatka: g => { for (let i = 0; i < 7; i++) add(g, box(.92, .125, .04, .02, 1), mat(['#d8563c', '#f0d9a8', '#2f7d7a', '#e8ab3a'][i % 4], .95), [1.85, .4 - i * .11, .06]); add(g, cyl(.03, 1.1), mat('#7a4a2c'), [1.85, .49, .07], AX); for (let i = 0; i < 9; i++) add(g, cyl(.014, .13), mat('#f0d9a8', .95), [1.45 + i * .1, -.38, .06]); },
  lampki: (g, o) => { const p = []; for (let i = 0; i <= 12; i++) p.push([-2.4 + i * .4, 3.42 - .16 * Math.abs(Math.sin(i * Math.PI / 4)), .35]); add(g, tube(p, .014), mat('#2f2a28')); o.bulbs = p.map((q, i) => add(g, sph(.065), new T.MeshStandardMaterial({ color: '#ffd98a', emissive: ['#ffb43c', '#ff7a4a', '#ffd76a'][i % 3], emissiveIntensity: 1 }), [q[0], q[1] - .08, q[2]])); },
  plakat: g => { const c = document.createElement('canvas'); c.width = 200; c.height = 280; const x = c.getContext('2d'); x.fillStyle = '#f3dfb4'; x.fillRect(0, 0, 200, 280); x.fillStyle = '#e98f5a'; x.fillRect(12, 12, 176, 200); x.fillStyle = '#f7c873'; x.beginPath(); x.arc(150, 60, 24, 0, 7); x.fill(); x.fillStyle = '#c23b2e'; x.beginPath(); x.ellipse(92, 88, 46, 54, 0, 0, 7); x.fill(); x.fillStyle = '#f7ead0'; for (const w of [30, 8]) { x.beginPath(); x.ellipse(92, 88, w, 54, 0, 0, 7); w === 30 && x.fill(); } x.fillStyle = '#c23b2e'; x.beginPath(); x.ellipse(92, 88, 12, 54, 0, 0, 7); x.fill(); x.fillStyle = '#6a3a22'; x.fillRect(80, 154, 24, 15); x.fillStyle = '#2f5d5a'; for (let i = 0; i < 8; i++) x.fillRect(12 + i * 22, 180 - (i * 37 % 26), 22, 60); x.fillStyle = '#2f5d5a'; x.font = '800 25px "Baloo 2",sans-serif'; x.textAlign = 'center'; x.fillText('NAD MIASTEM', 100, 262); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; add(g, box(.72, .98, .04, .015, .5), mat('#4a2f20'), [-.42, .04, .05]); add(g, new T.PlaneGeometry(.64, .9), new T.MeshStandardMaterial({ map: t, roughness: .8 }), [-.42, .04, .08]); },
  gramofon: g => { const p = [-1.05, -.62, 1.7]; add(g, box(.62, .26, .52, .04, .3), mat('#7a4527', .5), [p[0], p[1] + .13, p[2]]); add(g, cyl(.23, .03), mat('#1d1b1e', .3), [p[0], p[1] + .28, p[2]]); add(g, cyl(.07, .035), mat('#c8372d'), [p[0], p[1] + .285, p[2]]); add(g, tube([[p[0] + .2, p[1] + .28, p[2] - .15], [p[0] + .24, p[1] + .6, p[2] - .2], [p[0] + .1, p[1] + .8, p[2] - .12]], .035), mat('#e0ab45', .25, .9)); const h = add(g, lathe([[.04, 0], [.08, .18], [.2, .34], [.38, .44], [.36, .45], [.17, .36], [.05, .18], [.03, 0]]), mat('#e0ab45', .25, .9), [p[0] + .12, p[1] + .76, p[2] - .14], [.9, 0, .5]); h.material.side = T.DoubleSide; },
  kot: (g, o) => { const c = new T.Group(), f = mat('#e2873c', .9), w = mat('#fbeedd', .9), k = mat('#2a2022', .4); c.position.set(-.18, -.62, 1.75); add(c, lathe([[0, 0], [.24, .02], [.25, .16], [.17, .42], [0, .5]]), f); add(c, sph(.19), f, [0, .56, .06]); for (const x of [-1, 1]) { add(c, cyl(.075, .15, .01, 6), f, [x * .11, .76, .05], [0, 0, -x * .2]); add(c, sph(.024), k, [x * .07, .59, .235]); add(c, sph(.07), w, [x * .1, .04, .2]); add(c, sph(.05), w, [x * .035, .5, .22]); } add(c, sph(.02), mat('#d2606a'), [0, .53, .262]); o.tail = add(c, tube([[0, 0, 0], [.22, .02, .05], [.36, .12, .06], [.38, .3, .02]], .045), f, [.16, .06, -.05]); g.add(c); o.cat = c; },
};
export class Shop {
  constructor() {
    this.s = new T.Scene(); this.s.background = new T.Color('#2c5c5b'); const key = lights(this.s, 4.2); key.position.set(-2.5, 5, 7); key.target.position.set(0, .8, 0); this.cam = new T.PerspectiveCamera(28, 1, .1, 60); const g = this.room = new T.Group(); this.s.add(g);
    add(g, box(12, 9, .1, .01, 3), mat('#3a7672', .95), [0, 1.5, -.05]); for (let i = 0; i < 30; i++) add(g, box(.36, 1.7, .05, .02, 2), mat('#e9d6ad', .8), [-5.6 + i * .39, -.4, 0]).castShadow = false; add(g, box(12, .09, .12, .03, 3), mat('#8a5632', .6), [0, .5, .03]).castShadow = false;
    for (const y of [.66, 1.92]) { add(g, box(4.75, .1, .72, .03, .6), mat('#a9693a', .55), [0, y + .04, .38]); for (const x of [-2, 0, 2]) add(g, box(.08, .26, .5, .02, .5), mat('#6b3f25', .6), [x, y - .13, .3]); }
    add(g, box(5.6, .14, 1.1, .05, .8), mat('#b87643', .45), [0, -.7, 1.7]); add(g, box(5.4, 2, .9, .04, 1), mat('#7e4a2b', .6), [0, -1.75, 1.7]); for (let i = 0; i < 6; i++) add(g, box(.74, .9, .06, .03, 1), mat('#93582f', .6), [-2.1 + i * .84, -1.35, 2.15]);
    const r = [2.0, -.62, 1.85]; add(g, box(.6, .34, .5, .06, .3), mat('#b8342b', .3), [r[0], r[1] + .17, r[2]]); add(g, box(.56, .3, .2, .05, .3), mat('#b8342b', .3), [r[0], r[1] + .46, r[2] - .12]); add(g, box(.4, .14, .03, .01, 1), mat('#f7ecd0'), [r[0], r[1] + .5, r[2] - .01]); add(g, merge([...Array(9)].map((_, i) => cyl(.035, .05).translate(-.13 + (i % 3) * .13, 0, (i / 3 | 0) * .09))), mat('#f7ecd0', .4), [r[0], r[1] + .36, r[2] + .06], [.25, 0, 0]);
    this.items = []; this.decor = new Map(); this.o = {}; this.people = {}; this.t = 0;
  }
  sync(S, size) {
    for (let i = 0; i < 8; i++) {
      const it = S.shelf[i], cur = this.items[i]; if (cur?.id === (it?.id ?? null) && cur?.open === i < size) continue; cur?.g.removeFromParent(); const g = new T.Group(), [x, y] = slot(i); g.position.set(x, y, .5);
      if (it) { const t = new T.CanvasTexture(thumbNow(it, 'after', 280)); t.colorSpace = T.SRGBColorSpace; const m = new T.Mesh(new T.PlaneGeometry(1.1, 1.1), new T.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false })); m.position.set(0, .02, 0); g.add(m); const sh = new T.Mesh(new T.CircleGeometry(.42, 24), new T.MeshBasicMaterial({ color: '#2a160b', transparent: true, opacity: .35 })); sh.rotation.x = -H; sh.scale.y = .5; sh.position.y = -.48; g.add(sh); if (it.rare) { const s = new T.Mesh(sph(.07), mat('#ffd15a', .2, .9)); s.position.set(.42, -.38, .1); g.add(s); } }
      else if (i < size) { const e = new T.Mesh(box(.5, .02, .3, .008, 1), mat('#d9b98a', .9)); e.position.y = -.48; g.add(e); }
      this.room.add(g); this.items[i] = { id: it?.id ?? null, open: i < size, g };
    }
    for (const d of S.decor) if (!this.decor.has(d)) { const g = new T.Group(); DECO[d]?.(g, this.o); this.room.add(g); this.decor.set(d, g); }
    for (const [d, g] of this.decor) if (!S.decor.includes(d)) { g.removeFromParent(); this.decor.delete(d); }
    const c = S.customer; if (this.who?.key !== (c ? c.type + c.item + c.offer0 : null)) { if (this.who) this.leaving = this.who; this.who = null; if (c) { const g = this.people[c.type] ??= person(c.type); if (this.leaving?.g === g) this.leaving = null; g.position.set(3.6, -.5, 1.05); this.room.add(g); this.who = { g, key: c.type + c.item + c.offer0, item: c.item, t: 0 }; } }
  }
  region(top, height) { this.top = top; this.hh = height; }
  tick(dt) {
    this.t += dt; const w = view.w, h = view.h, H0 = this.hh, f = Math.tan(14 * Math.PI / 180), need = Math.max(4.75 / 2 / (f * w / h), 4.7 / 2 / (f * H0 / h)); this.cam.aspect = w / h; this.cam.setViewOffset(w, h, 0, h / 2 - (this.top + H0 / 2), w, h); this.cam.position.set(0, 1.75, need + .8); this.cam.lookAt(0, 1.17, 0); this.cam.updateProjectionMatrix();
    if (this.who) { const p = this.who, g = p.g; p.t += dt; g.position.x += (.85 - g.position.x) * (1 - Math.exp(-dt * 3.2)); const go = Math.min(1, Math.abs(g.position.x - .85)); g.position.y = -.5 + Math.abs(Math.sin(p.t * 8)) * .07 * go + Math.sin(p.t * 2) * .012; g.rotation.y = -go * .8 + .12 * Math.sin(p.t * .9); g.rotation.z = Math.sin(p.t * 8) * .03 * go; }
    if (this.leaving) { const g = this.leaving.g; g.position.x += dt * 3.4; g.rotation.y = 1.2; g.position.y = -.5 + Math.abs(Math.sin(this.t * 9)) * .07; if (g.position.x > 4) { g.removeFromParent(); this.leaving = null; } }
    for (const i of this.items) if (i) { const on = this.who && i.id === this.who.item, s = on ? 1.08 + .05 * Math.sin(this.t * 4) : 1; i.g.scale.setScalar(i.g.scale.x + (s - i.g.scale.x) * .15); }
    if (this.o.tail) this.o.tail.rotation.y = .35 * Math.sin(this.t * 1.6); if (this.o.cat) this.o.cat.scale.y = 1 + .015 * Math.sin(this.t * 2.2); this.o.bulbs?.forEach((b, i) => b.material.emissiveIntensity = 1.1 + .5 * Math.sin(this.t * 1.7 + i));
  }
  render() { renderer.render(this.s, this.cam); }
  at(x, y) { const r = new T.Raycaster(); r.setFromCamera(new T.Vector2(x / view.w * 2 - 1, 1 - y / view.h * 2), this.cam); for (const i of this.items) if (i?.id && r.intersectObject(i.g, true).length) return i.id; }
}
