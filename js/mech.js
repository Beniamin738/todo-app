// Mechanizmy: części, które mają zadanie, źródło napędu i swoje typowe usterki.
// Wnętrze projektuje się w układzie [u, v, n]: u w prawo, v w górę, n w stronę patrzącego po otwarciu.
import * as T from '../vendor/three.js';
import { Kit, cyl, ring, sph, tor, tube, coil, spiral, box, lathe, extr, merge, around, zwoje, flat, pas, AX, AZ, fixGeo } from './kit.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), PI2 = Math.PI * 2;
const FRAMES = { front: [[1, 0, 0], [0, 1, 0], [0, 0, 1]], back: [[-1, 0, 0], [0, 1, 0], [0, 0, -1]], top: [[1, 0, 0], [0, 0, -1], [0, 1, 0]] };

// Koło zębate o module m. Środek pierwszego zęba leży pod kątem pi/t.
// fine – ile drobnych zębów wchodzi w miejsce jednego (zawsze nieparzyście, wtedy zazębienie zostaje poprawne); esc – ostre zęby koła wychwytowego
export function cog(t, m = .05, th = .07, { hole = .025, spokes = 0, rot = 0, fine = 1, esc = 0 } = {}) {
  const n = esc ? t : t * fine, M = esc ? m : m / fine, rp = t * m / 2, ro = rp + M * .9, ri = rp - M * 1.1, p = [];
  const prof = esc ? [[.02, ri], [.3, ri], [.52, ri + (ro - ri) * .55], [.62, ro], [.68, ro], [.7, ri]] : fine > 1 ? [[.23, ri], [.27, rp], [.41, ro], [.59, ro], [.73, rp], [.77, ri]] : [[.04, ri], [.19, ri], [.24, rp - M * .55], [.27, rp], [.33, rp + M * .5], [.42, ro], [.58, ro], [.67, rp + M * .5], [.73, rp], [.76, rp - M * .55], [.81, ri]];
  for (let i = 0; i < n; i++) for (const [f, r] of prof) { const a = (i + (esc < 0 ? 1 - f : f)) / n * PI2; p.push([r * Math.cos(a), r * Math.sin(a)]); } if (esc < 0) for (let i = 0; i < n; i++) p.splice(i * prof.length, prof.length, ...p.slice(i * prof.length, (i + 1) * prof.length).reverse());
  // ramiona między wieńcem a piastą
  const Ri = ri - Math.max(.04, rp * .11), hub = Math.max(.075, rp * .24), aw = .034 + rp * .05, holes = [[0, 0, hole]]; if (spokes && Ri - hub > .06) for (let i = 0; i < spokes; i++) { const a = i / spokes * PI2, b = (i + 1) / spokes * PI2, x = aw / 2 / Ri, y = Math.min(PI2 / spokes * .42, aw * .75 / hub); holes.push(q => { q.absarc(0, 0, Ri, a + x, b - x, false); q.absarc(0, 0, hub, b - y, a + y, true); q.closePath(); }); }
  return extr(p, th, { bevel: Math.min(.007, th * .15), holes, fine: false, crease: .5, bs: 1 }).rotateZ(rot);
}
// Gwint o zarysie trapezowym wzdłuż osi x: r0 – dno, r1 – wierzchołek, p – skok, x0 – gdzie grzbiet mija bok +y
export function thread(r0, r1, p, len, x0 = 0, hand = 1, starts = 1) {
  if (starts > 1) return merge([...Array(starts)].map((_, i) => thread(r0, r1, p, len, x0 + i * p / starts, hand, 1 / starts))); const w = Math.min(1, starts);
  const N = 20, a = (-len / 2 - x0) / p * PI2, b = (len / 2 - x0) / p * PI2, n = Math.ceil((b - a) / PI2 * N), pos = [], idx = [];
  for (let i = 0; i <= n; i++) { const t = a + (b - a) * i / n, x = x0 + t / PI2 * p, k = Math.min(1, Math.min(i, n - i) / (N * .35)), rc = r0 + (r1 - r0) * k; for (const [d, r] of [[-.36 * w, r0 * .98], [-.15 * w, rc], [.15 * w, rc], [.36 * w, r0 * .98]]) pos.push(Math.max(-len / 2, Math.min(len / 2, x + d * p)), r * Math.cos(t), hand * r * Math.sin(t)); }
  for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) { const q = i * 4 + j; hand > 0 ? idx.push(q, q + 4, q + 1, q + 4, q + 5, q + 1) : idx.push(q, q + 1, q + 4, q + 4, q + 1, q + 5); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx); return T.mergeVertices(T.toCreasedNormals(g, .5), 1e-4);
}
// Koło stożkowe: podstawa w z = 0, wierzchołek stożka w odległości ap ku +z
function bevelCog(t, m, ap, o) { const h = ap * .34, g = cog(t, m, h, o).translate(0, 0, h / 2), a = g.attributes.position; for (let i = 0; i < a.count; i++) { const k = 1 - a.getZ(i) / ap; a.setX(i, a.getX(i) * k); a.setY(i, a.getY(i) * k); } g.deleteAttribute('normal'); return T.mergeVertices(T.toCreasedNormals(g, .3), 1e-4); }
// Koło koronowe: zęby sterczą wzdłuż osi, ku +z
function crownCog(t, m, { rot = 0, spokes = 0, fine = 1 } = {}) { t *= fine; m /= fine; const R = t * m / 2, w = Math.PI * m * .46, l = m * 1.9, o = [ring(R + .03, spokes ? R * .8 : .03, .035).rotateX(H).translate(0, 0, -m - .015)]; if (spokes) for (let i = 0; i < spokes; i++) o.push(box(R * .7, .05, .03, .01, 1).translate(R * .35, 0, -m - .015).rotateZ(i / spokes * PI2)); for (let i = 0; i < t; i++) o.push(extr([[-.028, -w / 2], [.028, -w / 2], [.028, w / 2], [-.028, w / 2]], l, { bevel: .004, fine: false, bs: 1 }).translate(R, 0, -m * .1).rotateZ(rot + (i + .5) / t * PI2)); return merge(o); }
const mod = (a, b) => ((a % b) + b) % b, H = Math.PI / 2, rz = a => new T.Quaternion().setFromAxisAngle(V(0, 0, 1), a);
const arc = (a, b) => ((a - b) % PI2 + PI2 * 1.5) % PI2 - Math.PI;

Object.assign(Kit.prototype, {
  // ls – odstęp poziomów, m – moduł zębów w tym mechanizmie
  frame(face, o, { ls = .1, m = .05, fine = 3, jew = 0 } = {}) { const B = FRAMES[face].map(a => V(...a)); this.ls = ls; this.F = { B, o: V(...o), q: new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(...B)), ls, m, fine, jew }; this.w ??= {}; },
  pos([u, v, n = 0]) { const { B, o } = this.F; return o.clone().addScaledVector(B[0], u).addScaledVector(B[1], v).addScaledVector(B[2], n).toArray(); },
  // Układ pomocniczy wewnątrz mechanizmu: o – początek, X, Y, Z – osie zapisane w [u, v, n]. Na przykład wał pionowy.
  sub(o, axes, fn, f = {}) { const F = this.F, B = axes.map(([a, b, c]) => V().addScaledVector(F.B[0], a).addScaledVector(F.B[1], b).addScaledVector(F.B[2], c)), w = this.w; this.F = { ...F, ...f, B, o: V(...this.pos(o)), q: new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(...B)), main: ([a, b, c = 0]) => o.map((x, i) => x + axes[0][i] * a + axes[1][i] * b + axes[2][i] * c), nrm: F.B[2] }; this.w = {}; fn(); this.F = F; this.w = w; },
  // Wkręt z nacięciem i słupek z wkrętem, przykręcone na stałe
  srub([x, y, z], r = .06, mat = 'steel') { const a = (x * 7.3 + y * 3.1) % Math.PI; this.m(lathe([[r * .7, -.004], [r, 0], [r, r * .5], [r * .84, r * .68], [0, r * .72]]), mat, [x, y, z], AZ); this.m(box(r * 1.72, r * .26, r * .34, .002, 1), 'czern', [x, y, z + r * .58], [0, 0, a]); },
  slup([x, y, z], h, r = .05, mat = 'brass') { this.m(lathe([[r * 1.35, -h / 2], [r * 1.35, -h / 2 + .03], [r, -h / 2 + .045], [r, h / 2 - .02], [r * 1.15, h / 2], [0, h / 2]]), mat, [x, y, z], AZ); this.srub([x, y, z + h / 2], r * .95); },
  turned(a) { return this.F.q.clone().multiply(rz(a)); }, // obrót w płaszczyźnie mechanizmu
  // Część mechanizmu. kind – rodzaj (decyduje o usterkach), from – skąd bierze napęd, does – po co jest.
  mp(id, name, kind, uvn, o, f) { this.part(id, { name, kind, at: this.pos(uvn), q: this.F.q, uv: this.F.main ? this.F.main(uvn) : uvn, in: 1, nrm: (this.F.nrm ?? this.F.B[2]).toArray(), ...o }, f); return this.cur; },
  base(id, f) { this.part(id, { at: this.pos([0, 0, 0]), q: this.F.q, in: 1 }, f); },
  // Oś z kołem (big) i zębnikiem (pin), każde jako [zęby, poziom]. mesh: [poprzednia oś, kąt] – pozycja, kierunek i prędkość wynikają z zazębienia.
  wheel(id, name, { at, mesh, big, pin, bev, mat = 'brass', pmat = 'steel', spokes = 5, kind = 'gear', from, rate = 1, th = .04, deco, m = this.F.m, esc, fine = this.F.fine, top = .72, ...o }) {
    // bev: { t, n – wysokość podziałowa, dir – w którą stronę patrzą zęby, with – zęby współpracującego zębnika, crown }
    const d = [big, bev && [bev.t, bev.n / this.F.ls, bev], pin].filter(Boolean).map(([t, l, b]) => ({ t, l, m, r: t * m / 2 + m * .82, rp: t * m / 2, rot: 0, ...(b && { bev: { dir: 1, ...b } }) }));
    if (mesh && this.w[mesh[0]].worm) { // koło ślimakowe: [ślimak, strona, przesunięcie wzdłuż ślimaka]
      const w = this.w[mesh[0]], [, s, off = 0] = mesh, b = d.find(x => x.l === w.l), c = Math.cos(w.A), e = Math.sin(w.A), k = s * (w.r + b.rp), f = w.A - s * H; at = [w.c[0] + off * c - k * e, w.c[1] + off * e + k * c];
      b.rot = f + s * ((s > 0 ? w.x0 : w.x0 + Math.PI * m / 2) - off) / b.rp; rate = -s * w.rate / b.t; b.wm = [mesh[0], s, off]; from ??= mesh[0]; mesh = null;
    } else if (mesh && this.w[mesh[0]].pinion) { // drugie koło stożkowe na tym samym zębniku
      const w = this.w[mesh[0]], b = d.find(x => x.bev), dir = b.bev.dir; at = w.g; b.rot = w.a - dir * (w.rot - (dir === w.dir ? 0 : Math.PI) + Math.PI / w.t) * w.t / b.t; rate = -dir * w.rate * w.t / b.t; b.bw = mesh[0]; from ??= mesh[0]; mesh = null;
    } else if (mesh) {
      const p = this.w[mesh[0]], al = mesh[1]; let a, b; for (const x of p.discs) for (const y of d) if (x.l === y.l && !x.bev && !y.bev) [a, b] = [x, y]; if (!a) throw Error(`${id}: brak wspólnego poziomu z ${mesh[0]}`);
      at = [p.uv[0] + (a.rp + b.rp) * Math.cos(al), p.uv[1] + (a.rp + b.rp) * Math.sin(al)]; rate = -p.rate * a.t / b.t; from ??= mesh[0];
      const f1 = (al - a.rot - Math.PI / a.t) / (PI2 / a.t); b.rot = al + Math.PI - (.5 - f1) * PI2 / b.t - Math.PI / b.t; b.mesh = [mesh[0], a.t];
    }
    this.w[id] = { uv: at, discs: d, rate, mesh: mesh?.[0] }; const ls = this.F.ls, lo = Math.min(...d.map(x => x.l)), hi = Math.max(...d.map(x => x.l)), zs = lo * ls - ls * .4, ze = hi * ls + ls * top;
    this.mp(id, name, kind, [at[0], at[1], 0], { from, spin: { axis: 'z', rate }, [this.F.main ? 'xdiscs' : 'discs']: d, ...(this.F.main && { suv: at, R: Math.max(...d.map(x => x.r)) }), ...o }, () => {
      d.forEach((x, i) => { const g = i === 0 && big; if (x.bev) { const { dir, n, crown, sp = 0 } = x.bev, e = { rot: dir * x.rot, spokes: sp, fine }; this.m(crown ? crownCog(x.t, m, e) : bevelCog(x.t, m, x.bev.with * m / 2, e), mat, [0, 0, n], [dir > 0 ? 0 : Math.PI, 0, 0]); return; } this.m(cog(x.t, m, g ? th : Math.min(ls * 1.15, .1), { spokes: g ? spokes : 0, rot: x.rot, fine, esc: g && esc ? Math.sign(rate) || 1 : 0 }), g ? mat : pmat, [0, 0, x.l * ls]); });
      this.m(lathe([[0, zs], [.026, zs], [.026, ze - .035], [.013, ze - .025], [.013, ze], [0, ze + .004]]), 'steel', [0, 0, 0], AZ); this.m(lathe([[.026, 0], [.062, 0], [.056, .022], [.036, .032], [.026, .032]]), mat === 'steel' ? 'steel' : 'brass', [0, 0, hi * ls + .02], AZ); deco?.(hi * ls, ls);
    });
  },
  // Ślimak styczny do koła: mesh: [koło, kąt, poziom] albo wolny: at, ang, l, rate. shaft – ile wałka wystaje z obu stron
  worm(id, name, { mesh, at, ang = 0, l = 0, r = .06, len = .4, rate = 1, shaft = [.08, .08], mat = 'steel', ...o }, deco) {
    const m = this.F.m, ls = this.F.ls; let A = ang, x0 = 0, c = at, from; if (mesh) { const w = this.w[mesh[0]], a = mesh[1], d = w.discs.find(x => x.l === mesh[2] && !x.bev); l = mesh[2]; A = a + H; c = [w.uv[0] + (d.rp + r) * Math.cos(a), w.uv[1] + (d.rp + r) * Math.sin(a)]; x0 = mod(d.rot - a, PI2 / d.t) * d.rp; rate = -d.t * w.rate; from = mesh[0]; }
    const w = this.w[id] = { worm: 1, c, A, r, x0, rate, l, m, len, of: mesh?.[0] }, fine = this.F.fine, r0 = r - m * .95 / fine; this.mp(id, name, 'shaft', [c[0], c[1], l * ls], { from, q: this.turned(A), spin: { axis: 'x', rate }, R: Math.max(.16, len * .5), thr: w, ...o }, () => {
      const [a, b] = shaft, L = len + a + b, x = (b - a) / 2; this.m(cyl(r0, len), mat, [0, 0, 0], AX); this.m(thread(r0, r + m * .78 / fine, Math.PI * m, len, x0, 1, fine), mat); this.m(cyl(Math.min(.03, r0 * .8), L), 'steel', [x, 0, 0], AX); for (const e of [-1, 1]) this.m(cyl(r + m * .5, .03), 'brass', [e * (len / 2 + .015), 0, 0], AX); deco?.();
    });
  },
  // Zębnik na osi leżącej, mesh: [koło, kąt]. shape: bevel – stożkowy, flat – prosty przy kole koronowym, crown – sam ma zęby koronowe
  bpin(id, name, { mesh: [g, a], t, l, shape = 'bevel', shaft = [.1, .3], mat = 'steel', kind = 'shaft', ...o }, deco) {
    const m = this.F.m, ls = this.F.ls, w = this.w[g], d = w.discs.find(x => shape === 'crown' ? x.l === l : x.bev), dir = d.bev?.dir ?? 1, n0 = d.bev?.n ?? l * ls, r = t * m / 2, c = Math.cos(a), s = Math.sin(a), B = this.F.B;
    const e = mod(d.rot - a, PI2 / d.t), rot = -dir * e * d.rp / r - Math.PI / t, rate = -dir * w.rate * d.t / t, Z = V().addScaledVector(B[0], -c).addScaledVector(B[1], -s), X = B[2].clone().multiplyScalar(-dir), q = new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(X, Z.clone().cross(X), Z));
    this.w[id] = { pinion: 1, g: w.uv, a, t, rot, rate, dir }; this.mp(id, name, kind, [w.uv[0] + d.rp * c, w.uv[1] + d.rp * s, n0 + dir * r], { from: g, q, spin: { axis: 'z', rate }, R: Math.max(.16, r), bp: { g, a, t, rot, rate, dir, shape, m }, ...o }, () => {
      this.m(shape === 'crown' ? crownCog(t, m, { rot, spokes: t > 10 ? 4 : 0, fine: this.F.fine }) : shape === 'flat' ? cog(t, m, .09, { rot, fine: this.F.fine }) : bevelCog(t, m, d.rp, { rot, fine: this.F.fine }), mat); this.m(cyl(.032, shaft[0] + shaft[1]), 'steel', [0, 0, (shaft[0] - shaft[1]) / 2], AZ); this.m(ring(.07, .03, .04), 'brass', [0, 0, -.06], AZ); deco?.();
    });
  },
  // Bęben ze sprężyną, źródło energii mechanizmu
  barrel(id, name, o) { const R = o.big[0] * (o.m ?? this.F.m) / 2; this.wheel(id, name, { kind: 'spring', spokes: 0, does: 'Napięta sprężyna napędza cały mechanizm', ...o, deco: z => { this.m(ring(R * .86, R * .82, .08), 'brass', [0, 0, z + .05], AZ); this.m(spiral(R * .2, R * .8, .022, 11), 'blued', [0, 0, z + .05], AZ); this.m(cyl(R * .19, .07), 'steel', [0, 0, z + .05], AZ); this.m(box(.07, .07, .08, .008, 1), 'steel', [0, 0, z + .11]); } }); },
  // Mostek trzymający osie: over – co przykrywa; na końcach śruby
  bridge(id, name, pts, n, over, { w = .15, mat = this.F.jew ? 'nickel' : 'brass', rub = [], one, ...o } = {}) {
    const feet = one ? [pts.at(-1)] : [pts[0], pts.at(-1)]; this.base(id + '_n', () => { for (const [u, v] of feet) this.m(cyl(.055, n), 'brass', [u, v, n / 2 - .03], AZ); });
    this.part(id, { name, at: this.pos([0, 0, n]), q: this.F.q, in: 1, lid: 1, over, does: 'Trzyma osie kół w równych odstępach', nrm: this.F.B[2].toArray(), ...o }, () => {
this.m(extr(pas(pts, w, w * .66), .05, { bevel: .012, fine: false, bs: 2, crease: .45 }), mat); for (const [u, v] of rub) { if (this.F.jew) { this.m(ring(.058, .036, .014), 'gold', [u, v, .026], AZ); this.m(lathe([[.012, 0], [.036, 0], [.036, .006], [.016, -.002]]), 'ruby', [u, v, .027], AZ); this.m(cyl(.011, .03), 'steel', [u, v, .02], AZ); } else { this.m(lathe([[.016, .001], [.046, .009], [.05, .009], [.05, 0]]), 'mosiadz', [u, v, .024], AZ); this.m(cyl(.016, .03), 'steel', [u, v, .022], AZ); } }
    });
    for (const [u, v] of feet) this.fix('screw', id, this.pos([u, v, n + .03]), this.F.B[2].toArray(), .62);
  },
  // Balans z włosem albo inne wahadło: nadaje tempo
  balance(id, name, [u, v, n], R, o = {}) { const { f = 7, mat = 'gold', ...r } = o; this.mp(id, name, 'osc', [u, v, n], { swing: { axis: 'z', amp: 1.1, f }, R, does: 'Waha się równo i odmierza tempo', ...r }, () => { this.m(ring(R * 1.04, R * .93, .05), mat, [0, 0, 0], AZ); this.m(extr(s => { s.moveTo(-R * .95, -.018); s.quadraticCurveTo(0, -.05, R * .95, -.018); s.lineTo(R * .95, .018); s.quadraticCurveTo(0, .05, -R * .95, .018); }, .025, { bevel: .005, fine: false }), mat); this.m(around(cyl(.016, .045, .016, 10).rotateZ(H), 14, R * 1.06), mat, [0, 0, 0], AZ, 14); this.m(spiral(.05, R * .62, .008, 9), 'blued', [0, 0, .05], AZ); this.m(cyl(.018, .2), 'steel', [0, 0, 0], AZ); this.m(ring(.05, .018, .03), 'brass', [0, 0, .05], AZ); }); },
  // Kotwica wychwytu między kołem wychwytowym a balansem
  pallet(id, name, [u, v, n], to, o = {}) { const a = Math.atan2(to[1] - v, to[0] - u), l = Math.hypot(to[0] - u, to[1] - v) * .62; this.mp(id, name, 'shaft', [u, v, n], { swing: { axis: 'z', amp: .16, f: 7 }, R: .24, does: 'Wypuszcza koło wychwytowe ząb po zębie', ...o }, () => { // kotwica z jednego kawałka stali: widełki z przodu, dwa pazury od strony koła
    this.m(extr([[-.045, 0], [-.05, .07], [-.085, .135], [-.15, .165], [-.12, .185], [-.06, .175], [0, .12], [.035, .03], [l - .06, .014], [l - .035, .045], [l + .02, .045], [l + .02, .024], [l - .012, .016], [l - .012, -.016], [l + .02, -.024], [l + .02, -.045], [l - .035, -.045], [l - .06, -.014], [.035, -.03], [0, -.12], [-.06, -.175], [-.12, -.185], [-.15, -.165], [-.085, -.135], [-.05, -.07]].reverse(), .035, { bevel: .006, fine: false, bs: 1 }), 'steel', [0, 0, 0], [0, 0, a]); if (this.F.jew) for (const s of [-1, 1]) this.m(box(.05, .022, .04, .004, 1), 'ruby', [-.14 * Math.cos(a) - s * .168 * Math.sin(a), -.14 * Math.sin(a) + s * .168 * Math.cos(a), 0], [0, 0, a - s * .4]); this.m(cyl(.016, .22), 'steel', [0, 0, 0], AZ); this.m(ring(.045, .016, .045), 'steel', [0, 0, 0], AZ); }); },
  // Płytka z elementami; pęknięcie biegnie przez joints
  board(id, name, [u, v, n], w, h, o = {}) {
    const { seed = 1, led = 'glow', mat = 'pcb', chip = 1, ...r } = o; let s = seed * 977; const R = () => (s = (s * 16807 + 11) % 2147483647) / 2147483647;
    this.mp(id, name, 'board', [u, v, n], { R: Math.min(w, h) / 2, joints: [[-.4, -.3], [-.18, .12], [.06, -.1], [.24, .2], [.42, .32]].map(([a, b]) => [a * w, b * h, .035]), ...r }, () => {
      this.m(box(w, h, .035, .006, .4), mat); const tr = [], via = [], sm = [[], [], []], ln = (x, y, l, a = 0) => tr.push(box(l, .009, .004, .001, 1).rotateZ(a).translate(x, y, .018));
      for (let i = 0; i < 13; i++) { const l = (.12 + R() * .3) * w, x = (R() - .5) * (w * .92 - l), y = (R() - .5) * h * .88; for (let j = 0; j < 1 + i % 3; j++) { const q = Math.min(h * .45, y + j * .018); ln(x, q, l); ln(x + l / 2 + .013, q + .013, .036, .785); via.push(cyl(.009, .006, .009, 8).rotateX(H).translate(x - l / 2, q, .018)); } }
      for (let i = 0; i < 6; i++) ln((R() - .5) * w * .85, (R() - .5) * h * .4, h * .3, H); this.m(merge(tr), 'sciezka', [0, 0, 0], [0, 0, 0], 8); for (const x of [-1, 1]) for (const y of [-1, 1]) via.push(ring(.026, .013, .006).rotateX(H).translate(x * (w / 2 - .035), y * (h / 2 - .035), .018));
      for (let i = 0; i < 16; i++) { const x = (R() - .5) * w * .84, y = (R() - .5) * h * .84, v = i % 2; if (chip && Math.hypot(x + w * .16, y) < Math.min(w, h) * .34) continue; sm[i % 3].push(box(v ? .036 : .02, v ? .02 : .036, .016, .003, 1).translate(x, y, .026)); for (const s of [-1, 1]) sm[2].push(box(v ? .011 : .021, v ? .021 : .011, .017, .002, 1).translate(x + (v ? s * .018 : 0), y + (v ? 0 : s * .018), .026)); }
      sm.forEach((g, i) => g.length && this.m(merge(g), ['czern', 'papier', 'alu'][i], [0, 0, 0], [0, 0, 0], 6)); this.m(merge(via), 'gold', [0, 0, 0], [0, 0, 0], 4);
      if (chip) { const c = Math.min(w, h) * .36, X = -w * .16; this.m(box(c, c, .035, .005, 1), 'czern', [X, 0, .04]); this.m(cyl(c * .05, .004), 'papier', [X - c * .36, c * .36, .058], AZ); const pins = []; for (let i = 0; i < 9; i++) for (const q of [-1, 1]) { const o = (i - 4) * c * .1; pins.push(box(.007, .026, .008, .001, 1).translate(X + o, q * (c / 2 + .012), .024)); pins.push(box(.026, .007, .008, .001, 1).translate(X + q * (c / 2 + .012), o, .024)); } this.m(merge(pins), 'alu', [0, 0, 0], [0, 0, 0], 36); }
      for (let i = 0; i < 3; i++) { const p = [w * (.17 + i * .11), -h * .3], r = .036 - (i % 2) * .008; this.m(cyl(r, .1), i % 2 ? 'blue' : 'czern', [p[0], p[1], .065], AZ); this.m(cyl(r * .86, .006), 'alu', [p[0], p[1], .116], AZ); }
      this.m(box(.1, .05, .06, .006, 1), 'pom', [w * .3, h * .36, .045]); for (let i = 0; i < 3; i++) this.m(cyl(.006, .03), 'gold', [w * .3 - .03 + i * .03, h * .36, .08], AZ); for (let i = 0; i < 2; i++) this.m(box(.022, .014, .014, .003, 1), led, [-w * .42 + i * .05, h * .42, .025]);
    });
  },
  // Wiązka przewodów: [początek, koniec, kolor kredki]
  wires(id, name, list, o = {}) {
    const mid = list.reduce((a, [, b]) => a.map((x, i) => x + b[i] / list.length), [0, 0, 0]);
    this.mp(id, name, 'wires', mid, { R: .35, does: 'Doprowadzają prąd dalej', ...o }, () => { for (const [a, b, c] of list) for (const [q, e] of [[a, .05], [b, .07]]) { const w = [q[0] - mid[0], q[1] - mid[1], q[2] - mid[2]]; this.m(lathe([[e * 1.05, -.03], [e * 1.05, 0], [e * .8, .012], [e * .5, .012], [e * .5, -.03]]), 'bakelit', w, AZ); this.m(ring(e * .74, e * .4, .035), 'brass', [w[0], w[1], w[2] + .02], AZ); this.m(ring(e * .5, e * .3, .06), 'w_' + c, [w[0], w[1], w[2] + .035], AZ); } });
    list.forEach(([a, b, c], i) => { const h = Math.max(a[2], b[2]) + .16 + i * .03; this.part(`${id}_${i}`, { at: this.pos(a), q: this.F.q, in: 1, wire: { of: id, c, b: this.pos(b) } }, () => { const e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], z = h - a[2]; this.m(tube([[0, 0, 0], [e[0] * .12, e[1] * .12, z * .8], [e[0] * .5, e[1] * .5 - .05, z], [e[0] * .88, e[1] * .88, z * .8 + e[2] * .2], e], .017), 'w_' + c); }); });
  },
  pipe(id, name, pts, r = .07, o = {}) { const { mat = 'copper', ...q } = o, c = pts[pts.length >> 1]; this.mp(id, name, 'pipe', c, { R: .22, does: 'Prowadzi ciśnienie dalej', ...q }, () => { const l = pts.map(p => p.map((x, i) => x - c[i])); this.m(tube(l, r), mat); for (const p of [l[0], [0, 0, 0], l.at(-1)]) { this.m(cyl(r * 1.5, r * 1.1, r * 1.5, 6), 'brass', p, AX); this.m(ring(r * 1.25, r * .9, r * 1.8), 'brass', p, AX); } }); },
  // Element wtykany: lampa, bezpiecznik, ogniwo
  plug(id, name, uvn, o, f) { return this.mp(id, name, 'plug', uvn, { R: .2, ...o }, f); },
  spring(id, name, uvn, R, h, turns, o = {}) { const { axis = 'y', mat = 'steel', ...q } = o, r = axis === 'x' ? AX : axis === 'z' ? AZ : [0, 0, 0]; this.mp(id, name, 'coilspring', uvn, { R: h / 2, squash: axis, ...q }, () => { const w = mat === 'rubber' ? .3 : .14; this.m(coil(R, R * w, h, mat === 'rubber' ? turns : Math.round(turns * 1.5)), mat, [0, 0, 0], r); for (const s of [-1, 1]) this.m(ring(R * 1.16, R * .5, .018), 'steel', axis === 'x' ? [s * h / 2, 0, 0] : axis === 'z' ? [0, 0, s * h / 2] : [0, s * h / 2, 0], r); }); },
});
export { fixGeo };

/* ---------- usterki ---------- */
// Kroki naprawy: g – gest, tool – narzędzie. Kolejność części w mechanizmie wyznacza pole from.
export const FAULTS = {
  worn: { gear: 'wyłamane zęby', spring: 'pęknięta sprężyna', coilspring: 'zmęczona sprężyna', shaft: 'starty czop', motor: 'spalone uzwojenie', coil: 'przepalone uzwojenie', plug: 'nie działa, do wymiany', any: 'zużyta, do wymiany' },
  dry: { any: 'zatarte, brakuje oleju' }, bent: { any: 'skrzywione, trzeba wyprostować' }, dust: { any: 'zapchane kurzem' }, bits: { any: 'między zębami utknęły śrubki' }, crack: { any: 'pęknięte połączenie, do przelutowania' },
  wires: { any: 'przewody wypadły z gniazd' }, tune: { any: 'rozregulowane' }, unwound: { any: 'sprężyna straciła naciąg' }, leak: { any: 'nieszczelne połączenie' }, code: { any: 'przerwany obwód w układzie' }, key: { any: 'klucz zaginął, trzeba dorobić nowy' },
};
export const KINDS = { gear: ['worn', 'dry', 'bent', 'dust', 'bits'], shaft: ['dry', 'bent', 'worn'], spring: ['unwound', 'worn'], coilspring: ['worn', 'dry'], osc: ['tune', 'dry', 'bent'], board: ['crack', 'dust'], chip: ['code', 'crack'], motor: ['worn', 'dry', 'dust'], coil: ['crack', 'worn'], plug: ['worn'], wires: ['wires'], pipe: ['leak'], dial: ['tune', 'dust'], comb: ['bent', 'dust'], key: ['key'] };
const FINISH = { gear: ['align'], motor: ['solder', 'lut'], coil: ['solder', 'lut'], shaft: ['hammer', 'hammer'], spring: ['wind', 'crank'] };
export const STEPS = (k, kind) => ({
  worn: [{ g: 'pull', tool: 'pliers' }, { g: 'put' }, ...(FINISH[kind] ? [{ g: FINISH[kind][0], tool: FINISH[kind][1] ?? null }] : [])], dry: [{ g: 'oil', tool: 'oil' }], bent: [{ g: 'hammer', tool: 'hammer' }], dust: [{ g: 'blow', tool: 'air' }], bits: [{ g: 'magnet', tool: 'magnet' }], crack: [{ g: 'solder', tool: 'lut' }],
  wires: [{ g: 'wires', tool: 'pliers' }], tune: [{ g: 'tune', tool: 'meter' }], unwound: [{ g: 'wind', tool: 'crank' }], leak: [{ g: 'leak', tool: 'wrench' }], code: [{ g: 'code', tool: 'link' }], key: [{ g: 'key', tool: 'file' }],
}[k]);
export const faultText = (k, kind) => FAULTS[k][kind] ?? FAULTS[k].any;

// Kolejność przepływu energii: każda część po swoim źródle
export function flow(parts) {
  const l = parts.filter(p => p.kind), out = [], seen = new Set(), src = p => [].concat(p.from ?? []);
  for (let guard = 0; out.length < l.length && guard < 60; guard++) for (const p of l) if (!seen.has(p.id) && src(p).every(s => seen.has(s))) { seen.add(p.id); out.push(p); }
  if (out.length < l.length) throw Error('Mechanizm ma pętlę albo złe źródło: ' + l.filter(p => !seen.has(p.id)).map(p => p.id)); return out;
}
// Co leży nad częścią i trzeba to zdjąć, żeby ją wyjąć (koła liczone z geometrii, mostki z listy)
export function covering(parts) {
  const W = parts.filter(p => p.discs), o = {}; for (const p of parts) if (p.in) o[p.id] = parts.filter(l => l.over?.includes(p.id)).map(l => l.id);
  for (const a of W) for (const b of W) if (a !== b && !o[b.id].includes(a.id) && a.discs.some(x => b.discs.some(y => x.l > y.l && Math.hypot(a.uv[0] - b.uv[0], a.uv[1] - b.uv[1]) < x.r + y.r - .02))) o[b.id].push(a.id);
  return o;
}
// Które usterki mogą się trafić na której części
export function faultPool(parts) {
  const cov = covering(parts), depth = (id, s = new Set()) => { for (const c of cov[id] ?? []) if (!s.has(c)) { s.add(c); depth(c, s); } return s; };
  return flow(parts).map(p => { const n = depth(p.id).size, loop = depth(p.id).has(p.id); return { id: p.id, must: p.must, kinds: (p.can ?? KINDS[p.kind] ?? []).filter(k => k !== 'worn' || (n <= 3 && !loop)) }; }).filter(p => p.kinds.length);
}
