// Zestaw do budowania modeli 3D z kodu: bryły, materiały i klasa Model.
// Każdy wierzchołek modelu pamięta, ile zostało na nim brudu, rdzy, starej farby i zmatowienia,
// dlatego powierzchnia czyści się dokładnie tam, gdzie dotknie jej narzędzie.
import * as T from '../vendor/three.js';
import { FX, FACE, TRIPLANAR, AO_HEAD, AO_USE, SSS_HEAD, sssLights, WATER_HEAD, WATER_USE } from './efekty.js';

const D = .115; // odstęp siatki na dużych powierzchniach
const V = (x, y, z) => new T.Vector3(x, y, z);
export const H = Math.PI / 2, AX = [0, 0, -H], AZ = [H, 0, 0], AZb = [-H, 0, 0];

/* ---------- bryły ---------- */
function subdivide(pts, step) {
  const o = [pts[0]];
  for (let i = 1; i < pts.length; i++) {
    const [ax, ay] = pts[i - 1], [bx, by] = pts[i], len = Math.hypot(bx - ax, by - ay); if (len < 1e-5) continue;
    const e = Math.min(.02, len * .2), ts = [e / len], n = Math.max(1, Math.ceil((len - 2 * e) / step));
    for (let k = 1; k < n; k++) ts.push((e + (len - 2 * e) * k / n) / len);
    ts.push(1 - e / len, 1);
    for (const t of ts) o.push([ax + (bx - ax) * t, ay + (by - ay) * t]);
  }
  return o;
}
// Bryła obrotowa wokół osi Y. Punkty [promień, wysokość] od dołu do góry po zewnętrznej stronie.
export function lathe(pts, seg) {
  const R = Math.max(...pts.map(p => p[0]));
  seg ??= Math.round(Math.min(96, Math.max(R < .03 ? 10 : R < .08 ? 16 : R < .12 ? 20 : R < .2 ? 26 : 36, 2 * Math.PI * R / .085)));
  return new T.LatheGeometry(subdivide(pts, D).map(p => new T.Vector2(Math.max(p[0], 1e-4), p[1])), seg);
}
export const cyl = (r, h, r2 = r, seg) => lathe([[0, -h / 2], [r, -h / 2], [r2, h / 2], [0, h / 2]], seg);
export const ring = (R, r, h) => lathe([[r, -h / 2], [R, -h / 2], [R, h / 2], [r, h / 2], [r, -h / 2]]);
export const cup = (r, h, t = .08) => lathe([[0, h / 2 - t], [r - t, h / 2 - t], [r - t, -h / 2], [r, -h / 2], [r, h / 2], [0, h / 2]]); // otwarty od dołu
export function dome(r, h, t = 0, r0 = 0) {
  const o = []; for (let i = 0; i <= 10; i++) { const a = i / 10 * H; o.push([Math.max(r0, r * Math.cos(a)), h * Math.sin(a)]); }
  return lathe(t ? [...o.map(p => [Math.max(0, p[0] - t), p[1] - t]).reverse(), ...o] : [[0, 0], ...o]);
}
export const sph = r => new T.SphereGeometry(r, Math.min(32, Math.max(10, Math.ceil(2 * Math.PI * r / D))), Math.min(20, Math.max(7, Math.ceil(Math.PI * r / D))));
export const tor = (R, r, arc = Math.PI * 2) => new T.TorusGeometry(R, r, r < .05 ? 8 : 12, Math.max(16, Math.ceil(R * arc / .06)), arc);
export function tube(pts, r = .05, closed = false, seg = r < .03 ? 7 : 10) {
  const c = new T.CatmullRomCurve3(pts.map(p => V(...p)), closed, 'centripetal');
  const g = new T.TubeGeometry(c, Math.max(4, Math.ceil(c.getLength() / Math.max(.07, r))), r, seg, closed);
  if (closed) return g;
  return merge([g, sph(r).translate(...pts[0]), sph(r).translate(...pts.at(-1))]);
}
export const rod = (a, b, r = .04) => tube([a, a.map((v, i) => (v + b[i]) / 2), b], r);
export function coil(R, r, h, turns) {
  const p = []; for (let i = 0; i <= turns * 12; i++) { const a = i / 12 * 2 * Math.PI; p.push(V(R * Math.cos(a), h * (i / (turns * 12) - .5), R * Math.sin(a))); }
  return new T.TubeGeometry(new T.CatmullRomCurve3(p), Math.round(turns * 20), r, 6);
}
export function spiral(R0, R1, r, turns) {
  // Płaska taśma postawiona na sztorc, jak w prawdziwej sprężynie zegarowej: r – połowa wysokości, grubość jest dużo mniejsza
  const N = Math.round(turns * 30), th = Math.min(r * .45, (R1 - R0) / turns * .2), h = r * 1.5, pos = [], nor = [], idx = [];
  for (let i = 0; i <= N; i++) { const a = i / 30 * 2 * Math.PI, q = R0 + (R1 - R0) * i / N, c = Math.cos(a), s = Math.sin(a); for (const [e, y, nx, ny] of [[-th, -h, -1, 0], [-th, h, -1, 0], [-th, h, 0, 1], [th, h, 0, 1], [th, h, 1, 0], [th, -h, 1, 0], [th, -h, 0, -1], [-th, -h, 0, -1]]) { pos.push((q + e) * c, y, (q + e) * s); nor.push(nx * c, ny, nx * s); } }
  for (let i = 0; i < N; i++) for (let j = 0; j < 8; j += 2) { const a = i * 8 + j, b = a + 8; idx.push(a, a + 1, b, a + 1, b + 1, b); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(nor, 3)); g.setIndex(idx); return g;
}
// Ciasno nawinięty drut albo lina: wałek z karbami, po jednym na zwój
export function zwoje(r, h, n, seg = r < .09 ? 16 : 24) {
  const p = [new T.Vector2(1e-4, -h / 2)], w = h / n / 2; for (let i = 0; i < n; i++) for (const a of [.12, .3, .5, .7, .88]) p.push(new T.Vector2(r - w + w * Math.sin(a * Math.PI), -h / 2 + w * (2 * i + 1 - Math.cos(a * Math.PI)))); p.push(new T.Vector2(1e-4, h / 2)); return new T.LatheGeometry(p, seg);
}
// Płaskownik poprowadzony po łuku: w0 – szerokość na początku, w1 – na końcu, th – grubość
export function flat(pts, w0 = .08, w1 = w0, th = .03) {
  const c = new T.CatmullRomCurve3(pts.map(p => V(...p)), false, 'centripetal'), n = pts.length < 3 ? 1 : (pts.length - 1) * 6, b = Math.min(th * .28, .008), pos = [], idx = [], t = V(0, 0, 0), sd = V(0, 0, 0);
  for (let i = 0; i <= n; i++) { const p = c.getPointAt(i / n); c.getTangentAt(i / n, t); sd.set(t.y, -t.x, 0).normalize(); const w = (w0 + (w1 - w0) * i / n) / 2, h = th / 2; for (const [x, z] of [[-w, -h + b], [-w, h - b], [-w + b, h], [w - b, h], [w, h - b], [w, -h + b], [w - b, -h], [-w + b, -h]]) pos.push(p.x + sd.x * x, p.y + sd.y * x, p.z + z); }
  for (let i = 0; i < n; i++) for (let j = 0; j < 8; j++) { const a = i * 8 + j, d = i * 8 + (j + 1) % 8; idx.push(a, d, a + 8, d, d + 8, a + 8); }
  for (let j = 1; j < 7; j++) idx.push(0, j + 1, j, n * 8, n * 8 + j, n * 8 + j + 1);
  let g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g = T.toCreasedNormals(g, .6); return T.mergeVertices(g, 1e-4);
}
// Obrys blachy o stałej szerokości, prowadzonej przez kolejne punkty; e – promień zaokrąglonych końców
export function pas(pts, w, e = w / 2) {
  const L = [], Q = [], n = pts.length, dir = i => { const a = pts[Math.max(0, i)], b = pts[Math.min(n - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; };
  for (let i = 0; i < n; i++) { const [x, y] = pts[i]; if (i === 0 || i === n - 1) { const d = i ? dir(n - 2).map(v => -v) : dir(0), a = Math.atan2(d[1], d[0]), f = Math.asin(Math.min(1, w / 2 / e)); for (let k = 0; k <= 12; k++) { const b = a + f + (Math.PI * 2 - 2 * f) * k / 12; (i ? Q : L).push([x + e * Math.cos(b), y + e * Math.sin(b)]); } } }
  const side = s => pts.slice(1, -1).map(([x, y], j) => { const a = dir(j), b = dir(j + 1), nx = -(a[1] + b[1]), ny = a[0] + b[0], l = Math.hypot(nx, ny), k = w / 2 / Math.max(.4, (nx * -a[1] + ny * a[0]) / l); return [x + s * k * nx / l, y + s * k * ny / l]; });
  return [...L, ...side(-1), ...Q, ...side(1).reverse()];
}
// Wyściółka obudowy: cienkie ścianki tuż przy środku skrzynki zrobionej przez shell
export function wyk(w, h, d, t, open, e = .016) { const s = [], c = []; for (const [L, a, b] of [[w, 'l', 'r'], [h, 'd', 't'], [d, 'b', 'f']]) { const A = open.includes(a) ? .03 : t, B = open.includes(b) ? .03 : t; s.push(L - A - B); c.push((A - B) / 2); } return shell(...s, e, open, .004).translate(...c); }
// Nieregularny kłębek
export function klebek(a, b, c, amp = .2, z = 1) { const g = new T.SphereGeometry(1, 34, 22), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), q = p.getZ(i), k = 1 + amp * ((vnoise(x * 2.2 + z, y * 2.2, q * 2.2) - .5) * 1.6 + (vnoise(x * 6 + z, y * 6, q * 6) - .5) * .7); p.setXYZ(i, x * a * k, y * b * k, q * c * k); } g.computeVertexNormals(); return g; }
// Zaokrąglony prostopadłościan z siatką gęstą na ścianach.
export function box(w, h, d, r = .05, step = D * 1.15) {
  if (Math.min(w, h, d) <= .016 && Math.max(w, h, d) < .32) return new T.BoxGeometry(w, h, d); // drobiazgom wystarczą proste ściany
  r = Math.min(r, w / 2.01, h / 2.01, d / 2.01);
  const axis = L => { const a = L / 2, o = [-a, -a + r * .3, -a + r], n = Math.max(1, Math.ceil((L - 2 * r) / step)); for (let i = 1; i < n; i++) o.push(-a + r + (L - 2 * r) * i / n); return [...o, a - r, a - r * .3, a]; };
  const S = [axis(w), axis(h), axis(d)], half = [w / 2 - r, h / 2 - r, d / 2 - r], pos = [], nor = [], idx = [];
  for (const [u, v, n] of [[1, 2, 0], [2, 0, 1], [0, 1, 2]]) for (const s of [1, -1]) {
    const base = pos.length / 3;
    for (const a of S[u]) for (const b of S[v]) {
      const p = [0, 0, 0]; p[u] = a; p[v] = b; p[n] = s * (half[n] + r);
      const q = p.map((x, i) => Math.max(-half[i], Math.min(half[i], x))), k = V(...p.map((x, i) => x - q[i])).normalize();
      pos.push(q[0] + k.x * r, q[1] + k.y * r, q[2] + k.z * r); nor.push(k.x, k.y, k.z);
    }
    const nu = S[u].length, nv = S[v].length;
    for (let i = 0; i < nu - 1; i++) for (let j = 0; j < nv - 1; j++) { const a = base + i * nv + j, b = a + nv; s > 0 ? idx.push(a, b, a + 1, b, b + 1, a + 1) : idx.push(a, a + 1, b, b, a + 1, b + 1); }
  }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(nor, 3)); g.setIndex(idx); return g;
}
export function shell(w, h, d, t, open = '', r = .05) {
  const o = [], b = (W, Hh, Dd, x, y, z) => o.push(box(W, Hh, Dd, Math.min(r, t * .45)).translate(x, y, z));
  if (!open.includes('t')) b(w, t, d, 0, h / 2 - t / 2, 0); if (!open.includes('d')) b(w, t, d, 0, -h / 2 + t / 2, 0);
  if (!open.includes('l')) b(t, h, d, -w / 2 + t / 2, 0, 0); if (!open.includes('r')) b(t, h, d, w / 2 - t / 2, 0, 0);
  if (!open.includes('f')) b(w, h, t, 0, 0, d / 2 - t / 2); if (!open.includes('b')) b(w, h, t, 0, 0, -d / 2 + t / 2);
  return merge(o);
}
// Wyciągnięty profil. shape: tablica punktów albo funkcja rysująca na T.Shape; holes: [[x,y,r],…] albo funkcje rysujące na T.Path
export function extr(shape, depth, { bevel = .03, holes = [], fine = true, crease = .7, bs = 2 } = {}) {
  const s = new T.Shape(); if (typeof shape === 'function') shape(s); else shape.forEach((p, i) => i ? s.lineTo(...p) : s.moveTo(...p)); s.closePath();
  for (const h of holes) { const p = new T.Path(); if (typeof h === 'function') h(p); else p.absarc(...h, 0, Math.PI * 2, true); s.holes.push(p); }
  let g = new T.ExtrudeGeometry(s, { depth: Math.max(.001, depth - 2 * bevel), bevelSize: bevel, bevelThickness: bevel, bevelOffset: -bevel, bevelSegments: bs, steps: 1, curveSegments: 10 });
  g.translate(0, 0, -depth / 2 + bevel); g.deleteAttribute('uv');
  if (fine) { g.deleteAttribute('normal'); g = new T.TessellateModifier(D * 1.7, 5).modify(g); }
  g = T.toCreasedNormals(g, crease); return T.mergeVertices(g, 1e-4);
}
const clean = g => { const o = new T.BufferGeometry(); o.setAttribute('position', g.attributes.position); o.setAttribute('normal', g.attributes.normal); o.setIndex(g.index ?? [...Array(g.attributes.position.count).keys()]); return o; };
export const merge = gs => T.mergeGeometries(gs.map(clean));
// Rozmieszcza kopie bryły dookoła osi Y
export const around = (g, n, R, y = 0, a0 = 0) => merge([...Array(n)].map((_, i) => g.clone().translate(R, y, 0).rotateY(a0 + i / n * 2 * Math.PI)));

/* ---------- materiały ---------- */
// [kolor, metaliczność, szorstkość, czy rdzewieje]
const M = {
  stmos: ['#77603a', 1, .4, 1], perlaz: ['#b4ad9b', 1, .27, 1], podklad: ['#54544c', 0, .78], mika: ['#a8905c', .1, .3], bakelit: ['#2e1a12', 0, .28], drut: ['#7c3a1c', .75, .3], papier: ['#b59b6a', 0, .75], czern: ['#1a1b1d', 0, .38], plotno: ['#1d1b1c', 0, .92], pom: ['#cfc9b6', 0, .42], olow: ['#6a6c70', .75, .55, 1], sciezka: ['#2a5647', .15, .4], wata: ['#bdb49f', 0, 1], silikon: ['#7f9a90', 0, .28], stbraz: ['#4f4029', .9, .5, 1], glowN: ['#8b8071', .85, .4],
  blued: ['#2c3c5c', 1, .24, 1], nickel: ['#b9b4a6', 1, .3, 1], blacha: ['#8f9190', 1, .4, 1], bronze: ['#8a6a3e', 1, .4, 1], mosiadz: ['#9a7430', .3, .55, 1], patina: ['#4f7363', .55, .6, 1], stone: ['#c9bda4', 0, .85], clay: ['#5e3226', 0, .75], oak: ['#4a2f1e', 0, .6], water: ['#7ea3a4', .05, .06], rope: ['#c8a870', 0, .95],
  carbon: ['#17181c', .35, .4], pcb: ['#143a2c', .05, .36], alu: ['#d6dae0', .9, .34, 1], plast: ['#bfc0c0', 0, .35], neon: ['#9c2052', .1, .3], lime: ['#62792c', .05, .4],
  w_czerwony: ['#7f1d1c', 0, .5], w_niebieski: ['#223a66', 0, .5], w_żółty: ['#a47a22', 0, .5], w_zielony: ['#24523a', 0, .5],
  orange: ['#b04e1c', .05, .4], glowC: ['#35e6ff', 0, .35], glowM: ['#ff3fa4', 0, .35], holo: ['#5df0ff', 0, .3],
  steel: ['#b4b8ba', 1, .3, 1], chrome: ['#eef1f2', 1, .1, 1], iron: ['#626260', .9, .46, 1], brass: ['#b1945c', 1, .29, 1], copper: ['#b9775a', 1, .32, 1], gold: ['#c4a262', 1, .22, 1],
  wood: ['#6d3f25', 0, .5], walnut: ['#452718', 0, .45], rubber: ['#2a2829', 0, .85], black: ['#232428', .1, .28], cream: ['#d9c8a2', 0, .42], white: ['#d8d1c0', 0, .4], red: ['#7f1d1c', 0, .35], pink: ['#a8666c', 0, .55], skin: ['#f3c9a8', 0, .6],
  hair: ['#4d2c1e', 0, .6], cloth: ['#c9a366', 0, .95], velvet: ['#4f1826', 0, .95], leather: ['#3a3135', 0, .75], blue: ['#23365e', .4, .3], ceramic: ['#efe9dc', 0, .3], bread: ['#d99c55', 0, .9], coffee: ['#3a2015', 0, .95], ruby: ['#d1173f', .1, .1], board: ['#4d6b4a', 0, .6],
  glass: ['#dff2f5', .1, .05], glow: ['#ffb14a', 0, .4], window: ['#23384a', .4, .08], paint: ['#ffffff', .05, .34],
};
// Faktura powierzchni: [która, ile powtórzeń na jednostkę, siła]
const F = { szczotka: ['steel', 'chrome', 'brass', 'gold', 'alu', 'copper', 'fix', 'mosiadz', 'blued', 'nickel', 'blacha', 'perlaz', 'olow', 'stmos'], odlew: ['iron', 'bronze', 'patina', 'stbraz', 'stone', 'clay', 'bread', 'coffee', 'wata'], drewno: ['wood', 'walnut', 'oak'], splot: ['plotno', 'cloth', 'velvet', 'rope', 'hair', 'carbon'], pory: ['leather', 'skin', 'rubber'] }, FACES = {};
for (const k in F) for (const m of F[k]) FACES[m] = [FACE[k], { szczotka: 1.9, odlew: 2.1, drewno: .6, splot: 1, pory: 1.1 }[k], { szczotka: .035, odlew: .2, drewno: .34, splot: .8, pory: .6 }[k]];
Object.assign(FACES, { iron: [1, 3.1, .085], bronze: [1, 3.3, .07], stbraz: [1, 2.6, .12], podklad: [1, 4.2, .07], black: [3, 2.2, .06], czern: [3, 2.2, .05], bakelit: [3, 1.6, .06], pcb: [3, 2.4, .04], mika: [3, 1.4, .1], papier: [3, 2.6, .12], pom: [3, 2, .05], drut: [0, 3, .03], plotno: [6, 2.2, .35], wata: [4, 2.4, .8], perlaz: [0, 2.4, .01], patina: [1, 2.8, .1], rubber: [7, 3, .14], chrome: [0, 1.7, .015], gold: [0, 2.1, .03], alu: [0, 2.2, .04], stone: [1, .55, .2], ceramic: [3, .7, .3], glass: [3, .5, .05], water: [3, .5, .1], glow: [3, .5, .1], window: [3, .5, .1], ruby: [3, .5, .1] });
// Co przepuszcza światło: [r, g, b – jak daleko rozchodzi się barwa, siła]
const SSS = { pom: [1, .9, .75, .6], silikon: [.7, 1, .85, .8], papier: [1, .75, .45, .4], wata: [1, .9, .75, .6], stone: [1, .84, .6, .75], ceramic: [1, .8, .62, .7], cream: [1, .72, .42, .75], white: [1, .82, .66, .6], skin: [1, .34, .2, 1], hair: [1, .6, .35, .4], pink: [1, .5, .45, .7], plast: [.95, .9, .85, .55], rope: [1, .7, .4, .55], cloth: [1, .7, .42, .6], velvet: [1, .25, .3, .3], bread: [1, .6, .3, .7], ruby: [1, .1, .2, 1], water: [.35, .9, 1, 1], leather: [1, .4, .2, .25], red: [1, .2, .12, .5], orange: [1, .4, .1, .5], lime: [.7, 1, .3, .5], neon: [1, .2, .6, .5], clay: [1, .4, .2, .25], w_czerwony: [1, .2, .1, .5], w_niebieski: [.3, .5, 1, .5], w_żółty: [1, .75, .2, .5], w_zielony: [.4, 1, .5, .5] };
export const metalNames = Object.keys(M).filter(k => M[k][3]).concat('fix');
export const RAW = { steel: ['#a9afb2', .85, .5], wood: ['#8d6541', 0, .75] };

// Styl drzeworytu na przedmiotach: k – siła (mniejsza przy otwartym mechanizmie), pitch – odstęp kresek w pikselach
export const cut = { k: { value: 1 }, pitch: { value: 5 } };
function patch(mat, u, kind = 0, face = [3, .7, .3], sss = [0, 0, 0, 0]) { // kind: 1 – słoje drewna, 2 – szczotkowany metal
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u, { uNoise: FX.noise, uCut: cut.k, uPitch: cut.pitch, uKind: { value: kind }, uFaces: FX.faces, uAO: FX.ao, uAOk: FX.aoK, uRim: FX.rim, uWater: FX.water, uWaterC: FX.waterC, uT: FX.t, uFace: { value: new T.Vector3(...face) }, uSss: { value: new T.Vector4(...sss) } });
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aM; attribute float aN; varying vec4 vM; varying float vN; varying vec3 vP, vO;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvM=aM; vN=aN; vP=position; vO=normal;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      precision highp sampler3D; precision highp sampler2DArray; uniform sampler3D uNoise; uniform vec3 uOld, uNew; uniform vec4 uHint; uniform float uHintN, uCut, uPitch, uCoat, uSize, uKind; varying vec4 vM; varying float vN; varying vec3 vP; uniform mat3 normalMatrix; ${AO_HEAD} ${WATER_HEAD} ${TRIPLANAR}
      float mk(float v, float n){ return smoothstep(.4,.6, v*1.5-.25+(n-.5)*.85); }
      float ln(float x, float v, float aa){ float t=1.-abs(fract(x)-.5)*2.; v=v*(1.+2.*aa)-aa; return smoothstep(v+aa,v-aa,t); }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
      vec4 n0=texture(uNoise,vP*.07), n1=texture(uNoise,vP*.31+.2), n2=texture(uNoise,vP*1.05+.4);
      float nn=n1.r*.45+n2.r*.55;
      float mD=mk(vM.x,nn), mR=mk(vM.y,n1.g*.6+n2.g*.4), mO=mk(vM.z,n1.b*.5+n2.b*.5), mW=smoothstep(.1,.9,vM.w), mN=mk(vN,nn);
      mO*=1.-smoothstep(.6,.66,n0.g*.45+n1.a*.55)*.95;
      float real=1.-uCut, grain=0., ov=max(mD,max(mR,mO*.9)); vec3 dn=vec3(0.); vec4 fb=vec4(.5,.5,.5,1.), fo=fb;
      if(real>0.){ vec3 dx=dFdx(vP), dy=dFdy(vP), tw=pow(abs(normalize(vO)),vec3(6.)); tw=max(tw/(tw.x+tw.y+tw.z)-.12,0.); tw/=tw.x+tw.y+tw.z; bool lak=mN>.5;
        if(ov<.98) fb=face(lak?3.:uFace.x,lak?.7:uFace.y,tw,dx,dy,dn,(lak?.1:uFace.z)*(1.-ov)*real);
        if(ov>.02) fo=face(mD>=max(mR,mO)?5.:mR>mO?4.:3.,mO>max(mR,mD)?.45:.75,tw,dx,dy,dn,(mD>=max(mR,mO)?.62:mR>mO?.95:.6)*ov*real); }
      if(uKind>.5&&uKind<2.5&&real>0.){ vec4 g1=texture(uNoise,vP*vec3(.05,.62,.62)+.13), g2=texture(uNoise,vP*vec3(.22,3.4,3.4)+.31); if(uKind<1.5){ float s=g1.r*.55+g1.g*.2+g2.b*.25, l=abs(fract(s*7.)-.5)*2.; grain=(l*.55+g2.r*.45-.5)*real; diffuseColor.rgb*=1.+grain*.85; } else { grain=(texture(uNoise,vP*vec3(1.6,15.,15.)).r-.5)*real; diffuseColor.rgb*=1.+grain*.03+(g1.g-.5)*.05*real; } }
      vec2 pr=vec2(0.); if(uKind>3.5&&real>0.){ vec2 q=vP.xy/.105; q.x+=.5*mod(floor(q.y),2.); vec2 e=fract(q)-.5; float r=length(e); pr=e/max(r,.05)*sin(r*46.)*smoothstep(.62,.5,r)*real; diffuseColor.rgb*=1.-.1*smoothstep(.42,.5,r)*real; }
      float cav=mix(1.,mix(1.,fb.a,.55)*(1.-ov)+fo.a*ov,real);
      diffuseColor.rgb=mix(diffuseColor.rgb,uNew,mN);
      float bend=length(fwidth(normalize(vNormal)))/max(1e-5,length(fwidth(vP)));
      float worn=uCut*uCoat*mN*max(smoothstep(5.,16.,bend)*smoothstep(.4,.58,n1.g*.5+n2.r*.5),smoothstep(.73,.79,n2.b*.6+n1.r*.4));
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.42,.36,.27),worn);
      diffuseColor.rgb=mix(diffuseColor.rgb,mix(uOld,vec3(.3,.26,.2),.18)*(.55+.5*n1.r),mO);
      diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*.6+vec3(.075,.065,.05),mW*(.55+.45*n1.a));
      diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.085,.022,.008),vec3(.5,.17,.045),n2.g*.65+n1.r*.35),mR);
      diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.045,.03,.016),vec3(.175,.15,.105),n0.r*.55+n1.a*.3+n2.a*.15)*(.7+.6*n0.g),mD*(.58+.34*smoothstep(.3,.7,n0.b)));
      diffuseColor.a=mix(diffuseColor.a,1.,max(mD*.93,max(mR,max(mO,mN))));`)
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
      if(uKind>2.5&&uKind<3.5) roughnessFactor=mix(roughnessFactor,.05,real); else if(uKind>1.5&&uKind<2.5) roughnessFactor=clamp(roughnessFactor*(1.+grain*.15)+.05*real,.04,1.); else if(uKind>.5&&uKind<1.5) roughnessFactor=clamp(roughnessFactor-grain*.3,.2,1.);
      roughnessFactor=mix(roughnessFactor,mix(.2,.3,uCut),mN); metalnessFactor*=1.-mN; metalnessFactor=mix(metalnessFactor,.8,worn);
      roughnessFactor=mix(roughnessFactor,.8,mO); metalnessFactor*=1.-mO;
      roughnessFactor=mix(roughnessFactor,max(roughnessFactor,.62+.2*n1.g),mW);
      float cover=max(mR,mD); roughnessFactor=mix(roughnessFactor,.96,cover); metalnessFactor*=1.-cover;
      if(real>0.) roughnessFactor=clamp(roughnessFactor*exp2((mix(fb.b,fo.b,ov)-.5)*mix(mix(.7,1.5,mW),.8,ov)),.04,1.);`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      totalEmissiveRadiance+=vec3(1.,.62,.12)*(dot(uHint,vec4(mD,mR,mO,mW))+uHintN*(1.-mN));`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      normal=normalize(normal+(texture(uNoise,vP*.8).rgb-.5)*(mD*.55+mR*1.+mO*.35+mW*.05)*mix(.45,.3,uCut));
      if(real>0.){ dn.xy+=pr*.09*(1.-ov); normal=normalize(normal+normalMatrix*dn/length(normalMatrix[0])*faceDirection);
        float hh=mO*.55+mN*.35+mD*.5+mR*.4; vec3 sx=dFdx(vViewPosition), sy=dFdy(vViewPosition), r1=cross(sy,normal), r2=cross(normal,sx); float det=dot(sx,r1); vec3 gr=sign(det)*(dFdx(hh)*r1+dFdy(hh)*r2); normal=normalize(abs(det)*normal+gr*.011*real); }`)
      .replace('#include <clipping_planes_pars_fragment>', `#include <clipping_planes_pars_fragment>\n${SSS_HEAD}`).replace('#include <lights_fragment_begin>', sssLights('uSss.a*uRim*real*(1.-ov)*(1.-mN)'))
      .replace('#include <aomap_fragment>', `if(uCut<.5) ${AO_USE}`)
      .replace('#include <opaque_fragment>', `
      if(uCut>.01){ vec3 W=vec3(.3,.55,.15); float E=dot(outgoingLight,W)/(dot(diffuseColor.rgb,W)*.85+.1), q=dot(vP,vec3(.36,1.,-.36)), fw=max(1e-6,length(vec2(dFdx(q),dFdy(q)))), lv=log2(fw*uPitch), f=exp2(-floor(lv)), aa=min(.9,2.*fw*f);
        float pool=clamp(.86+.55*dot(-vViewPosition.xy/uSize,vec2(-.62,.78)),.36,1.3); E*=mix(1.,pool,uCut); q+=(n0.a-.5)*.16+(n2.g-.5)*.012; float v=smoothstep(.03,.7,E)+(n2.a-.5)*.2*smoothstep(0.,.2,E), c=mix(ln(q*f,v,aa),ln(q*f*.5,v,aa*.5),fract(lv)); c=max(c,smoothstep(.15,.6,dot(totalEmissiveRadiance,W)));
        outgoingLight*=1.-uCut*.42*smoothstep(.35,.85,dot(diffuseColor.rgb,W))*(1.-metalnessFactor); outgoingLight=mix(outgoingLight,mix(outgoingLight*.07,(outgoingLight*1.35+diffuseColor.rgb*.1)*mix(.8,1.1,min(1.,pool)),c),uCut); }
      if(uKind>2.5&&uKind<3.5) outgoingLight+=vec3(.45,.85,.95)*caust(vP.xz*.3+vP.y*vec2(.12,.05),uT)*real*.5;
      ${WATER_USE}
      #include <opaque_fragment>`);
  };
  mat.customProgramCacheKey = () => 'dz13';
}

/* ---------- elementy złączne ---------- */
const tint = (g, c) => { const o = clean(g), n = o.attributes.position.count, k = new T.Color(c), a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set([k.r, k.g, k.b], i * 3); o.setAttribute('color', new T.BufferAttribute(a, 3)); return o; };
let fixCache;
export function fixGeo(kind) {
  fixCache ??= {
    screw: T.mergeGeometries([tint(lathe([[0, -.02], [.1, -.02], [.1, .028], [.088, .046], [.05, .056], [0, .059]], 28), '#b9bcbd'), tint(box(.19, .03, .022, .003, 1).translate(0, .046, 0), '#0d0d0e'), tint(cyl(.04, .3, .045, 8).translate(0, -.17, 0), '#8d9499'), tint(coil(.045, .009, .24, 5).translate(0, -.17, 0), '#b9bfc2')]),
    nut: T.mergeGeometries([tint(T.mergeVertices(T.toCreasedNormals(cyl(.14, .11, .14, 6), .4)).translate(0, .04, 0), '#dcb25a'), tint(cyl(.06, .16, .06, 10).translate(0, .06, 0), '#a8afb3'), tint(ring(.17, .05, .02).translate(0, -.015, 0), '#c5cbce')]),
    peg: T.mergeGeometries([tint(lathe([[0, -.02], [.085, -.02], [.085, .03], [.05, .06], [0, .066]], 24), '#d49b55'), tint(cyl(.05, .3, .055, 8).translate(0, -.16, 0), '#b57c3d')]),
  };
  return fixCache[kind];
}

/* ---------- budowa szablonu ---------- */
export class Kit {
  constructor() { this.parts = []; this.count = 0; this.decals = {}; }
  // opts: name, at, in (wnętrze), spin:{axis,rate}, cover:[kierunek], after:[id]; części mechanizmu opisuje mech.js
  part(id, opts, f) { this.cur = { id, at: [0, 0, 0], ...opts, raw: {} }; this.parts.push(this.cur); f(); }
  m(geo, mat, p = [0, 0, 0], r = [0, 0, 0], n = 1, s = 1) {
    const g = mat.startsWith('decal') ? geo.clone() : clean(geo).clone(); if (!g.index) g.setIndex([...Array(g.attributes.position.count).keys()]);
    g.applyMatrix4(new T.Matrix4().compose(V(...p), new T.Quaternion().setFromEuler(new T.Euler(...r)), Array.isArray(s) ? V(...s) : V(s, s, s)));
    (this.cur.raw[mat] ??= []).push(g); this.count += n;
  }
  decal(key, w, h, draw, p, r = [0, 0, 0], round = true) {
    const c = document.createElement('canvas'); c.width = 512; c.height = Math.round(512 * h / w); const x = c.getContext('2d'); x.scale(c.width / 100, c.width / 100); x.textAlign = 'center'; x.textBaseline = 'middle'; draw(x, 100, 100 * h / w);
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; this.decals['decal' + key] = t;
    this.m(round ? new T.RingGeometry(.0001, w / 2, 40, Math.max(2, Math.ceil(w / 2 / D))) : new T.PlaneGeometry(w, h, Math.ceil(w / D), Math.ceil(h / D)), 'decal' + key, p, r);
  }
  // Etykieta owinięta wokół wałka (oś y), arc – jaką część obwodu zajmuje
  etyk(key, R, h, draw, p, r = [0, 0, 0], arc = 1.9) {
    const w = R * arc, n = 'e' + key; this.decal(n, w, h, draw, [0, 0, 0]); this.cur.raw['decal' + n].pop(); this.count--; if (!this.cur.raw['decal' + n].length) delete this.cur.raw['decal' + n];
    this.m(new T.CylinderGeometry(R, R, h, 14, 1, true, -arc / 2, arc), 'decal' + n, p, r);
  }
  fix(kind, of, p, dir, s = 1) { this.parts.push({ id: 'f' + this.parts.length, fix: kind, of, at: p, dir, s }); this.count++; }
}
const templates = new Map();
export function template(def) {
  let t = templates.get(def.id); if (t) return t;
  const k = new Kit(); def.build(k);
  for (const p of k.parts) {
    if (p.fix) { p.meshes = [{ mat: 'fix', geo: fixGeo(p.fix) }]; continue; }
    p.meshes = Object.entries(p.raw).map(([mat, gs]) => { const geo = gs.length > 1 ? T.mergeGeometries(gs) : gs[0]; return { mat, geo }; }); delete p.raw;
    for (const q of p.meshes) { q.geo.computeBoundingSphere(); q.geo.computeBoundingBox(); }
  }
  const box3 = new T.Box3(); for (const p of k.parts) for (const q of p.meshes) { q.geo.boundingBox ?? q.geo.computeBoundingBox(); if (!p.fix) box3.union(q.geo.boundingBox.clone().translate(V(...p.at))); }
  const s = box3.getBoundingSphere(new T.Sphere()); let r = 0; const v = V(0, 0, 0);
  for (const p of k.parts) if (!p.fix) for (const q of p.meshes) { const a = q.geo.attributes.position; for (let i = 0; i < a.count; i += 3) r = Math.max(r, v.fromBufferAttribute(a, i).add(V(...p.at)).distanceTo(s.center)); }
  let mech = null; if (k.F) { let R = .3; for (const p of k.parts) if (p.kind) R = Math.max(R, Math.hypot(p.uv[0], p.uv[1]) + (p.discs ? Math.max(...p.discs.map(d => d.r)) : p.R ?? .2)); mech = { o: k.F.o.toArray(), n: k.F.B[2].toArray(), R }; }
  t = { mech, ls: k.ls, parts: k.parts, count: k.count, decals: k.decals, center: s.center, radius: r, byId: Object.fromEntries(k.parts.map(p => [p.id, p])) };
  templates.set(def.id, t); return t;
}
// Pole powierzchni przypadające na wierzchołek
function areas(geo) {
  if (geo.userData.area) return geo.userData.area;
  const p = geo.attributes.position, ix = geo.index.array, w = new Float32Array(p.count), a = V(), b = V(), c = V();
  for (let i = 0; i < ix.length; i += 3) { a.fromBufferAttribute(p, ix[i]); b.fromBufferAttribute(p, ix[i + 1]).sub(a); c.fromBufferAttribute(p, ix[i + 2]).sub(a); const s = b.cross(c).length() / 6; w[ix[i]] += s; w[ix[i + 1]] += s; w[ix[i + 2]] += s; }
  return geo.userData.area = w;
}
export function vnoise(x, y, z) {
  const h = (a, b, c) => { const s = Math.sin(a * 127.1 + b * 311.7 + c * 74.7) * 43758.5453; return s - Math.floor(s); }, i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), f = x - i, g = y - j, e = z - k, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g), w = e * e * (3 - 2 * e), m = (a, b, t) => a + (b - a) * t;
  return m(m(m(h(i, j, k), h(i + 1, j, k), u), m(h(i, j + 1, k), h(i + 1, j + 1, k), u), v), m(m(h(i, j, k + 1), h(i + 1, j, k + 1), u), m(h(i, j + 1, k + 1), h(i + 1, j + 1, k + 1), u), v), w);
}
// Plamy rdzy: duże zacieki z postrzępionym brzegiem
const blotch = (x, y, z) => .5 + ((vnoise(x * 1.5 + y * .5, y * 1.5 - x * .4, z * 1.6 + y * .3) - .5) * .7 + (vnoise(x * 4.1, y * 4.1 + z, z * 4.1) - .5) * .42) * 1.25;
export const CH = { wash: 0, rust: 1, strip: 2, polish: 3, bath: 1 };

// Części wnętrza (razem ze śrubami mostków) i te z nich, których nie widać w zamkniętym przedmiocie
export const inner = (p, t) => !!(p.in || (p.fix && t.byId[p.of]?.in));
const hidden = (p, t) => inner(p, t) && !p.peek;
export class Model {
  constructor(def, inst, at = 0, colors, outer = false) { // outer: bez mechanizmu (miniatury)
    this.def = def; this.inst = inst; this.t = template(def); this.root = new T.Group(); this.inner = new T.Group(); this.root.add(this.inner); this.inner.position.copy(this.t.center).negate();
    this.parts = {}; this.meshes = []; this.mats = {}; this.colors = colors;
    this.u = { uOld: { value: new T.Color(colors[inst.old].hex) }, uNew: { value: new T.Color() } };
    this.u.uSize = { value: this.t.radius }; this.hint = { value: new T.Vector4(0, 0, 0, 0) }; this.hintN = { value: 0 };
    for (const p of this.t.parts) if (!outer || !hidden(p, this.t)) this.parts[p.id] = this.make(p, this.inner);
    this.setStage(at);
  }
  // Każda część ma własny lakier, reszta materiałów jest wspólna
  mat(name, id = '') {
    const key = name === 'paint' ? 'paint:' + id : name; if (this.mats[key]) return this.mats[key]; const as = this.def.variants?.[this.inst.v ?? 0]?.mats?.[name] ?? name;
    let [color, metalness, roughness] = M[as] ?? ['#ffffff', 0, .55];
    if (name === 'fix') [metalness, roughness] = [.9, .3];
    if (name === 'paint') { if (this.inst.strip || this.inst.chip) [color, metalness, roughness] = RAW[this.def.raw]; else color = this.colors[this.inst.old].hex; }
    const m = new T.MeshStandardMaterial({ color, metalness, roughness });
    if (name === 'glass') { m.transparent = true; m.opacity = .22; m.depthWrite = false; }
    if (name.startsWith('glow') || name === 'holo') { m.emissive = new T.Color(name === 'glow' ? '#ff8a1e' : name === 'glowN' ? '#ff4d0c' : name === 'glowM' ? '#ff1f8f' : '#12cfff'); m.emissiveIntensity = .15; } if (name === 'holo') { m.transparent = true; m.opacity = .5; m.depthWrite = false; } if (name === 'water') { m.transparent = true; m.opacity = .4; }
    if (name === 'fix') m.vertexColors = true;
    if (name.startsWith('decal')) { m.map = this.t.decals[name]; m.transparent = true; m.polygonOffset = true; m.polygonOffsetFactor = -1; m.side = T.DoubleSide; }
    const wood = /^(wood|walnut|oak)$/.test(as) || (name === 'paint' && this.def.raw === 'wood' && (this.inst.strip || this.inst.chip)); const uNew = { value: new T.Color(this.colors[this.colorOf(id)].hex) }; patch(m, { ...this.u, uNew, uHint: this.hint, uHintN: name === 'paint' ? this.hintN : { value: 0 }, uCoat: { value: name === 'paint' ? 1 : 0 } }, wood ? 1 : name === 'water' ? 3 : as === 'perlaz' ? 4 : metalness > .8 ? 2 : 0, wood ? [2, .6, .34] : name === 'paint' && (this.inst.strip || this.inst.chip) ? FACES[this.def.raw] : FACES[as], SSS[as]); m.uNew = uNew; return this.mats[key] = m;
  }
  colorOf(id) { return this.inst.colors?.[id] ?? this.inst.color ?? 0; }
  make(p, parent) {
    const g = new T.Group(); g.position.set(...p.at); if (p.q) g.quaternion.copy(p.q); parent.add(g);
    if (p.fix) { g.quaternion.setFromUnitVectors(V(0, 1, 0), V(...p.dir).normalize()); g.scale.setScalar(p.s); }
    const o = { id: p.id, def: p, g, home: g.position.clone(), homeQ: g.quaternion.clone(), meshes: [], out: false };
    for (const q of p.meshes) {
      const geo = new T.BufferGeometry(); for (const k in q.geo.attributes) geo.setAttribute(k, q.geo.attributes[k]); geo.setIndex(q.geo.index); geo.boundingSphere = q.geo.boundingSphere; geo.boundingBox = q.geo.boundingBox;
      const n = q.geo.attributes.position.count, aM = new T.BufferAttribute(new Float32Array(n * 4), 4), aN = new T.BufferAttribute(new Float32Array(n), 1); geo.setAttribute('aM', aM); geo.setAttribute('aN', aN);
      const m = new T.Mesh(geo, this.mat(q.mat, p.id)); m.castShadow = q.mat !== 'glass' && !q.mat.startsWith('decal'); m.receiveShadow = true; if (q.mat === 'glass') m.renderOrder = 2; if (!/^(glass|decal|holo|water)/.test(q.mat)) m.layers.enable(2); // warstwa 2 dostaje ołówkowy kontur
      m.userData = { part: o, mat: q.mat, src: q.geo }; g.add(m); o.meshes.push(m); if (parent === this.inner) this.meshes.push(m);
    }
    return o;
  }
  // Jak wygląda przedmiot po ukończeniu etapów o indeksie < at. Powierzchnie zmienia tylko praca nad częściami.
  setStage(at) {
    const i = this.inst, raw = at <= i.stages.indexOf('parts'), pre = i.pre ?? {}; for (const k in this.parts) if (this.parts[k].def.ghost) this.parts[k].g.visible = at >= i.stages.length;
    this.masks({ wash: raw && !pre.wash, rust: raw && !pre.rust, strip: raw && !pre.strip, paint: !raw || !!pre.paint, polish: at < i.stages.length });
  }
  // on: co jeszcze widać (brud, rdza, stara farba, zmatowienie) i czy jest nowy lakier; ids – tylko te części
  masks(on, ids) {
    const i = this.inst, pat = i.finish === 'patyna'; for (const k of ids ?? Object.keys(this.parts)) { const p = this.parts[k]; if (!p || inner(p.def, this.t) || p.def.ghost) continue; for (const m of p.meshes) { const pt = m.userData.mat === 'paint'; this.fill(m, { wash: on.wash, rust: metalNames.includes(m.userData.mat) && (pat ? .57 : on.rust && i.rust ? i.rust === 'bath' ? .22 : .34 : 0), strip: pt && ((on.strip && i.strip) || (pat && i.chip)), polish: on.polish || pat }, pt && i.strip && on.paint); } }
  }
  fill(m, on, neu) {
    const a = m.geometry.attributes, p = a.position, P = m.userData.part.def.at, sd = this.inst.seed % 97;
    for (let i = 0; i < p.count; i++) {
      a.aM.array[i * 4] = on.wash ? 1 : 0; a.aM.array[i * 4 + 2] = on.strip ? 1 : 0; a.aM.array[i * 4 + 3] = on.polish ? this.inst.finish === 'patyna' ? .62 : 1 : 0; a.aN.array[i] = neu ? 1 : 0;
      a.aM.array[i * 4 + 1] = on.rust && blotch(p.getX(i) + P[0] + sd, p.getY(i) + P[1], p.getZ(i) + P[2]) > on.rust ? 1 : 0;
    }
    a.aM.needsUpdate = a.aN.needsUpdate = true;
  }
  area(m) { return areas(m.userData.src); }
  dispose() { this.root.removeFromParent(); for (const m of this.meshes) m.geometry.dispose(); for (const k in this.mats) this.mats[k].dispose(); }
}
