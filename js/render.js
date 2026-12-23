// Jeden wspólny renderer: warsztat, sklep i miniatury.
import * as T from '../vendor/three.js';
import { Model } from './kit.js';
import { itemById, COLORS } from './data/items.js';
import { outline, boil, dpr, res, width } from './sketch.js';

export const canvas = document.getElementById('gl');
export const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
renderer.toneMapping = T.NeutralToneMapping; renderer.toneMappingExposure = 1.08;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFShadowMap; renderer.setClearColor(0, 0);
let env; export function environment() { if (!env) { const p = new T.PMREMGenerator(renderer); env = p.fromScene(new T.RoomEnvironment(), .03).texture; p.dispose(); } return env; }
export function lights(scene, size = 3.2) {
  scene.environment = environment(); scene.environmentIntensity = .55;
  const key = new T.DirectionalLight('#fff4e2', 2.5); key.position.set(-3.5, 6, 6); key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -.0008; key.shadow.normalBias = .03; key.shadow.radius = 3;
  Object.assign(key.shadow.camera, { left: -size, right: size, top: size, bottom: -size, near: 1, far: 18 });
  const rim = new T.DirectionalLight('#d8e6ff', 3.4); rim.position.set(5, 2.5, -4); scene.add(key, rim, key.target); return key;
}
export const view = { w: 1, h: 1, dpr: Math.min(2, devicePixelRatio || 1), lines: true };
// Scena, a po niej czarne kontury z warstwy 2
export function draw(scene, cam, w = 1.5) {
  renderer.render(scene, cam); if (!view.lines) return; renderer.getDrawingBufferSize(res.value); dpr.value = renderer.getPixelRatio(); width.value = w * dpr.value;
  const au = renderer.shadowMap.autoUpdate; renderer.autoClear = false; renderer.shadowMap.autoUpdate = false; cam.layers.set(2); scene.overrideMaterial = outline; renderer.render(scene, cam); scene.overrideMaterial = null; cam.layers.set(0); renderer.autoClear = true; renderer.shadowMap.autoUpdate = au;
}
export const tickBoil = t => { boil.value = Math.floor(t * 5) % 5; };
export function resize() { view.w = innerWidth; view.h = innerHeight; const app = document.getElementById('app'); if (app) { view.w = app.clientWidth; view.h = app.clientHeight; } renderer.setPixelRatio(view.dpr); renderer.setSize(view.w, view.h); }

const pose = (root, yaw, pitch) => root.quaternion.setFromEuler(new T.Euler(pitch, yaw, 0, 'XYZ'));
export { pose };

let ts, tc; const thumbs = new Map(), queue = [];
export { shot as shotForTest };
function shot(root, radius, size, yaw, pitch, dark, w = size > 200 ? 1.7 : 1.4) {
  if (!ts) { ts = new T.Scene(); lights(ts); tc = new T.PerspectiveCamera(26, 1, .1, 60); }
  ts.add(root); pose(root, yaw, pitch); tc.position.z = radius / Math.sin(13 * Math.PI / 180) * 1.02; tc.updateProjectionMatrix();
  if (dark) ts.overrideMaterial = new T.MeshBasicMaterial({ color: dark });
  renderer.setPixelRatio(1); renderer.setSize(size, size, false); if (dark) renderer.render(ts, tc); else draw(ts, tc, w); ts.overrideMaterial = null;
  const c = document.createElement('canvas'); c.width = c.height = size; c.getContext('2d').drawImage(canvas, 0, 0); ts.remove(root);
  renderer.setPixelRatio(view.dpr); renderer.setSize(view.w, view.h, false); return c;
}
export function keyOf(i, which) { const at = which === 'before' ? 0 : which === 'after' ? 9 : i.at; return [i.type, i.seed, i.old, i.color, i.stages.join(), at].join('|'); }
export function thumbNow(inst, which = 'now', size = 280) {
  const key = keyOf(inst, which); let c = thumbs.get(key); if (c) return c;
  const def = itemById[inst.type], at = which === 'before' ? 0 : which === 'after' ? 9 : inst.at, m = new Model(def, inst, at, COLORS, true);
  if (def.glow && at > 8) glow(m, 1);
  c = shot(m.root, m.t.radius, size, def.view[0], def.view[1]); m.dispose();
  if (thumbs.size > 70) thumbs.delete(thumbs.keys().next().value); thumbs.set(key, c); return c;
}
export function silhouette(type) { const key = 'sil' + type; let c = thumbs.get(key); if (!c) { const def = itemById[type], m = new Model(def, { seed: 1, old: 0, color: null, stages: [] }, 9, COLORS, true); c = shot(m.root, m.t.radius, 220, def.view[0], def.view[1], '#4a4440'); m.dispose(); thumbs.set(key, c); } return c; }
export function glow(m, k) { for (const n of ['glow', 'glowC', 'glowM', 'holo']) if (m.mats[n]) m.mats[n].emissiveIntensity = .15 + (n === 'glow' ? 1.6 : .75) * k; }
export function partShot(m, id, size = 150, s = 1) { // miniatura części do tacki; s pokazuje różnicę rozmiaru
  const p = m.t.byId[id], root = new T.Group(), hold = new T.Group(), o = m.make(p, hold); o.g.position.set(0, 0, 0); root.add(hold); o.meshes.forEach(q => { const a = q.geometry.attributes.aM; a.array.fill(0); });
  const b = new T.Box3().setFromObject(o.g).getBoundingSphere(new T.Sphere()); hold.position.copy(b.center).multiplyScalar(-s); hold.scale.setScalar(s);
  const v = m.def.open, c = shot(root, b.radius * .9, size, v[0] + .3, v[1] * .85 + .1); o.meshes.forEach(q => q.geometry.dispose()); return c;
}
// Miniatury: najpierw z pamięci, potem z bazy w telefonie, a dopiero na końcu renderowane, po jednej na klatkę.
const VER = 'v4|'; let base; const db = () => base ??= new Promise(ok => { try { const q = indexedDB.open('drugie-zycie-mini', 1); q.onupgradeneeded = () => q.result.createObjectStore('m'); q.onsuccess = () => ok(q.result); q.onerror = q.onblocked = () => ok(null); } catch { ok(null); } });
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
