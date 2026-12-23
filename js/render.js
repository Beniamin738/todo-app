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
  scene.environment = environment(); scene.environmentIntensity = .62;
  const key = new T.DirectionalLight('#fff4e2', 2.5); key.position.set(-3.5, 6, 6); key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -.0008; key.shadow.normalBias = .03; key.shadow.radius = 3;
  Object.assign(key.shadow.camera, { left: -size, right: size, top: size, bottom: -size, near: 1, far: 18 });
  const rim = new T.DirectionalLight('#9fd6e8', 1.1); rim.position.set(5, 1.5, -3); scene.add(key, rim, key.target); return key;
}
export const view = { w: 1, h: 1, dpr: Math.min(2, devicePixelRatio || 1), lines: true };
// Scena, a po niej ołówkowe kontury z warstwy 2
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
export function silhouette(type) { const key = 'sil' + type; let c = thumbs.get(key); if (!c) { const def = itemById[type], m = new Model(def, { seed: 1, old: 0, color: null, stages: [] }, 9, COLORS, true); c = shot(m.root, m.t.radius, 220, def.view[0], def.view[1], '#b9b4a8'); m.dispose(); thumbs.set(key, c); } return c; }
export function glow(m, k) { for (const n of ['glow', 'glowC', 'glowM', 'holo']) if (m.mats[n]) m.mats[n].emissiveIntensity = .15 + (n === 'glow' ? 1.6 : .75) * k; }
export function partShot(m, id, size = 150, s = 1) { // miniatura części do tacki; s pokazuje różnicę rozmiaru
  const p = m.t.byId[id], root = new T.Group(), hold = new T.Group(), o = m.make(p, hold); o.g.position.set(0, 0, 0); root.add(hold); o.meshes.forEach(q => { const a = q.geometry.attributes.aM; a.array.fill(0); });
  const b = new T.Box3().setFromObject(o.g).getBoundingSphere(new T.Sphere()); hold.position.copy(b.center).multiplyScalar(-s); hold.scale.setScalar(s);
  const v = m.def.open, c = shot(root, b.radius * .9, size, v[0] + .3, v[1] * .85 + .1); o.meshes.forEach(q => q.geometry.dispose()); return c;
}
// Miniatury wczytują się po jednej na klatkę, żeby ekran nie zamarzał.
export function thumb(el, inst, which) {
  const put = c => { const x = el.getContext('2d'); el.width = el.height = c.width; x.drawImage(c, 0, 0); el.classList.add('ready'); };
  const c = typeof inst === 'string' ? thumbs.get('sil' + inst) : thumbs.get(keyOf(inst, which)); if (c) return put(c);
  queue.push(() => el.isConnected && put(typeof inst === 'string' ? silhouette(inst) : thumbNow(inst, which)));
}
export function pumpThumbs() { let j; while ((j = queue.shift())) if (j() !== false) return true; return false; }
