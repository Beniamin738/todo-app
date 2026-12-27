// Jeden wspólny renderer: warsztat, sklep i miniatury.
import * as T from '../vendor/three.js';
import { Model, cut } from './kit.js';
import { itemById, COLORS } from './data/items.js';
import { outline, dpr, res, width } from './sketch.js';
import { bake } from './efekty.js';

export const canvas = document.getElementById('gl');
export const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
renderer.toneMapping = T.NeutralToneMapping; renderer.toneMappingExposure = 1.08; cut.k.value = 0;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.BasicShadowMap; renderer.setClearColor(0, 0);
bake(renderer);
// Po powrocie z tła telefon potrafi skasować tekstury policzone na karcie graficznej
canvas.addEventListener('webglcontextrestored', () => { bake(renderer); env = dark = null; });
let env; export function environment() { if (!env) { const p = new T.PMREMGenerator(renderer); env = p.fromScene(new T.RoomEnvironment(), .03).texture; p.dispose(); } return env; }
// Odbicia: czarny pokój, wąskie okno z boku, lampa u góry i zimna smuga z tyłu
let dark; function night() {
  if (dark) return dark; const s = new T.Scene(), put = (c, k, w, h, p) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(k), side: T.DoubleSide })); m.position.set(...p); m.lookAt(0, 0, 0); s.add(m); };
  s.background = new T.Color('#0b0a0a'); put('#ffe4bd', 9, 3.2, 7, [-7, 3, 3.5]); put('#ffe4bd', 7, 6, 2.4, [-1, 8, 1]); put('#dfe8f5', 8, 1.2, 8, [7, 1, -3]); put('#ffe4bd', 1.5, 7, 6, [-4, 4, 8]); put('#ffe4bd', .5, 9, 5, [3, -2, 9]); put('#dfe8f5', 1.6, 12, 5, [0, 7, -5]); put('#8a7a63', .5, 12, 12, [0, -7, 0]);
  const p = new T.PMREMGenerator(renderer); dark = p.fromScene(s, .02).texture; p.dispose(); return dark;
}
export function lights(scene, size = 3.2) {
  scene.environment = environment();
  const key = new T.DirectionalLight('#ffe9c8', 4); key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -.0008; key.shadow.normalBias = .03; key.shadow.radius = 14;
  Object.assign(key.shadow.camera, { left: -size, right: size, top: size, bottom: -size, near: 1, far: 18 });
  const rim = new T.DirectionalLight('#dfe6f2', 6); rim.position.set(5, 2.2, -3.6); scene.add(key, rim, key.target); key.userData = { scene, rim }; mood(key, 1); return key;
}
// k = 1: jedna lampa z boku i głęboki cień; k = 0: jaśniejsze światło do pracy we wnętrzu
export function mood(key, k) { const m = (a, b) => a + (b - a) * k; key.userData.k = k; key.position.set(m(-3.5, -5.2), m(6, 5), m(6, 3.4)); key.intensity = m(2.1, 4.4); key.userData.rim.intensity = m(3, 6.5); const sc = key.userData.scene; sc.environment = k > .5 ? night() : environment(); sc.environmentIntensity = k > .5 ? .75 : .5; }
// Światło nad stołem: ciepła lampa kreślarska z lewej, chłodne okno z tyłu
export function bench(key) { const c = key.shadow.camera; Object.assign(c, { left: -6.5, right: 6.5, top: 6.5, bottom: -6.5, near: 1, far: 26 }); c.updateProjectionMatrix(); key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 70; key.shadow.normalBias = .04; key.color.set('#ffe7cb'); key.position.set(-5.2, 9, 4.6); key.intensity = 3.7; const fill = new T.DirectionalLight('#fff0dd', 1.15); fill.position.set(1.5, 1.2, 8); key.userData.scene.add(fill); const { rim, scene } = key.userData; rim.color.set('#9fc0ff'); rim.position.set(3.5, 5, -6); rim.intensity = 3.2; scene.environment = night(); scene.environmentIntensity = 1; }
export const view = { w: 1, h: 1, dpr: Math.min(2, devicePixelRatio || 1) };
// Drzeworyt: scena, a po niej czarne kontury z warstwy 2
export function draw(scene, cam, w = 1.5) {
  renderer.render(scene, cam); renderer.getDrawingBufferSize(res.value); dpr.value = renderer.getPixelRatio(); width.value = w * dpr.value;
  const au = renderer.shadowMap.autoUpdate; renderer.autoClear = false; renderer.shadowMap.autoUpdate = false; cam.layers.set(2); scene.overrideMaterial = outline; renderer.render(scene, cam); scene.overrideMaterial = null; cam.layers.set(0); renderer.autoClear = true; renderer.shadowMap.autoUpdate = au;
}
export function resize() { cut.pitch.value = 5.2 * view.dpr; view.w = innerWidth; view.h = innerHeight; const app = document.getElementById('app'); if (app) { view.w = app.clientWidth; view.h = app.clientHeight; } renderer.setPixelRatio(view.dpr); renderer.setSize(view.w, view.h); }

const pose = (root, yaw, pitch) => root.quaternion.setFromEuler(new T.Euler(pitch, yaw, 0, 'XYZ'));
export { pose };

let ts, tc; const thumbs = new Map(), queue = [];
export { shot as shotForTest };
// real: tak, jak na stole warsztatowym; bez tego drzeworyt, jak w Lombardzie i na targu
function shot(root, radius, size, yaw, pitch, dark, w = size > 200 ? 1.7 : 1.4, real = false) {
  if (!ts) { ts = new T.Scene(); lights(ts); tc = new T.PerspectiveCamera(26, 1, .1, 60); }
  ts.add(root); pose(root, yaw, pitch); tc.position.z = radius / Math.sin(13 * Math.PI / 180) * 1.02; tc.updateProjectionMatrix();
  if (dark) ts.overrideMaterial = new T.MeshBasicMaterial({ color: dark });
  const was = [cut.k.value, cut.pitch.value]; cut.k.value = real ? 0 : 1; cut.pitch.value = size / 62;
  renderer.setPixelRatio(1); renderer.setSize(size, size, false); if (dark || real) renderer.render(ts, tc); else draw(ts, tc, w); ts.overrideMaterial = null;
  const c = document.createElement('canvas'); c.width = c.height = size; c.getContext('2d').drawImage(canvas, 0, 0); ts.remove(root); [cut.k.value, cut.pitch.value] = was;
  renderer.setPixelRatio(view.dpr); renderer.setSize(view.w, view.h, false); return c;
}
export function keyOf(i, which) { const at = which === 'before' ? 0 : which === 'after' ? 9 : i.at; return [i.type, i.seed, i.old, i.color, JSON.stringify(i.colors ?? 0), i.strip ? 1 : 0, i.rust ?? '', JSON.stringify(i.pre ?? 0), at <= i.stages.indexOf('parts') ? 0 : at < i.stages.length ? 1 : 2, i.v ?? 0, i.finish ?? '', i.chip ? 1 : 0].join('|'); }
export function thumbNow(inst, which = 'now', size = 280) {
  const key = keyOf(inst, which); let c = thumbs.get(key); if (c) return c;
  const def = itemById[inst.type], at = which === 'before' ? 0 : which === 'after' ? 9 : inst.at, m = new Model(def, inst, at, COLORS, true);
  if ((def.glow || def.lamp) && at > 8) glow(m, 1);
  c = shot(m.root, m.t.radius, size, def.view[0], def.view[1]); m.dispose();
  if (thumbs.size > 70) thumbs.delete(thumbs.keys().next().value); thumbs.set(key, c); return c;
}
export function silhouette(type) { const key = 'sil' + type; let c = thumbs.get(key); if (!c) { const def = itemById[type], m = new Model(def, { seed: 1, old: 0, color: null, stages: ['parts'] }, 9, COLORS, true); c = shot(m.root, m.t.radius, 220, def.view[0], def.view[1], '#4a4440'); m.dispose(); thumbs.set(key, c); } return c; }
const HALO = { glow: '#ff8a2a', glowN: '#ff5a12', glowC: '#19c8ff', glowM: '#ff2f95', holo: '#35dcff' }; let soft; const softTex = () => { if (!soft) { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, '#fff'); g.addColorStop(.25, '#fff6'); g.addColorStop(.55, '#fff1'); g.addColorStop(.85, '#fff0'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); soft = new T.CanvasTexture(c); } return soft; };
// Świecące części: blask w materiale, poświata wokół i światło padające na resztę przedmiotu
export function glow(m, k) {
  for (const n in HALO) if (m.mats[n]) m.mats[n].emissiveIntensity = .15 + (n === 'glow' ? 1.6 : 1.1) * k;
  if (!m.halo) { m.halo = []; const L = m.def.lamp; if (L) { const li = new T.PointLight(L[3], 0, m.t.radius * 2, 1.4), sp = new T.Sprite(new T.SpriteMaterial({ map: softTex(), color: L[3], blending: T.AdditiveBlending, depthWrite: false, depthTest: false, transparent: true })); sp.scale.set(L[4], L[5] ?? L[4] * .5, 1); li.position.set(L[0], L[1], L[2]); sp.position.copy(li.position); m.inner.add(li, sp); m.halo.push([sp, li]); if (L[6]) { const s2 = sp.clone(); s2.position.set(...L[6]); m.inner.add(s2); } } const by = {}; for (const q of m.meshes) if (HALO[q.userData.mat]) { const b = new T.Box3().setFromBufferAttribute(q.geometry.attributes.position), s = b.getSize(new T.Vector3()); (by[q.userData.mat] ??= []).push([q, b, s.length()]); }
    for (const n in by) { const [q, b, l] = by[n].sort((a, z) => z[2] - a[2])[0], c = b.getCenter(new T.Vector3()), sp = new T.Sprite(new T.SpriteMaterial({ map: softTex(), color: HALO[n], blending: T.AdditiveBlending, depthWrite: false, transparent: true })), li = new T.PointLight(HALO[n], 0, m.t.radius * 1.6, 1.6); sp.scale.setScalar(Math.min(m.t.radius * (n === 'glow' ? 1.6 : 1.15), Math.max(l * 1.5, m.t.radius * .7))); sp.position.copy(c); li.position.copy(c); li.position.y += .25; li.position.z += .25; q.userData.part.g.add(sp, li); m.halo.push([sp, li]); } }
  for (const [sp, li] of m.halo) { sp.material.opacity = .42 * k; li.intensity = 5 * k; }
}
export function partShot(m, id, size = 150, s = 1) { // miniatura części do tacki; s pokazuje różnicę rozmiaru
  const p = m.t.byId[id], root = new T.Group(), hold = new T.Group(), o = m.make(p, hold); o.g.position.set(0, 0, 0); root.add(hold); o.meshes.forEach(q => { const a = q.geometry.attributes.aM; a.array.fill(0); });
  const b = new T.Box3().setFromObject(o.g).getBoundingSphere(new T.Sphere()); hold.position.copy(b.center).multiplyScalar(-s); hold.scale.setScalar(s);
  const v = m.def.open, c = shot(root, b.radius * .9, size, v[0] + .3, v[1] * .85 + .1, null, 1, true); o.meshes.forEach(q => q.geometry.dispose()); return c;
}
// Miniatury: najpierw z pamięci, potem z bazy w telefonie, a dopiero na końcu renderowane, po jednej na klatkę.
const VER = 'v9|'; let base; const db = () => base ??= new Promise(ok => { try { const q = indexedDB.open('drugie-zycie-mini', 1); q.onupgradeneeded = () => q.result.createObjectStore('m'); q.onsuccess = () => ok(q.result); q.onerror = q.onblocked = () => ok(null); } catch { ok(null); } });
const read = async k => { const d = await db(); return d && new Promise(ok => { const q = d.transaction('m').objectStore('m').get(VER + k); q.onsuccess = () => ok(q.result); q.onerror = () => ok(null); }); };
async function write(k, c) { const d = await db(); if (d) c.toBlob(b => { if (!b) return; const s = d.transaction('m', 'readwrite').objectStore('m'), n = s.count(); n.onsuccess = () => { if (n.result > 240) s.clear(); s.put(b, VER + k); }; }, 'image/webp', .9); }
export async function thumb(el, inst, which) {
  const sil = typeof inst === 'string', key = sil ? 'sil' + inst : keyOf(inst, which), put = c => { if (!el.isConnected) return; const x = el.getContext('2d'); el.width = el.height = c.width; x.drawImage(c, 0, 0); el.classList.add('ready'); };
  if (thumbs.has(key)) return put(thumbs.get(key));
  try { const b = await read(key); if (b) { const i = await createImageBitmap(b); thumbs.set(key, i); return put(i); } } catch { /* bez bazy też działa */ }
  queue.push(() => { if (!el.isConnected) return false; const had = thumbs.has(key), c = sil ? silhouette(inst) : thumbNow(inst, which); put(c); if (!had) write(key, c); });
}
// Po zmianie ekranu najpierw pokazuje się ekran, a między miniaturami zostaje czas na dotyk
let rest = 0; export const holdThumbs = ms => rest = performance.now() + ms;
export function pumpThumbs() { const t = performance.now(); if (t < rest) return true; let j; while ((j = queue.shift())) if (j() !== false) { const e = performance.now(); rest = e + Math.min(250, e - t); return true; } return false; }
