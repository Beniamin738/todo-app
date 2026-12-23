// Warsztat: obracanie modelu, narzędzia i wszystkie etapy odnawiania.
import * as T from '../vendor/three.js';
import { Model, CH, template } from './kit.js';
import { renderer, lights, view, pose, partShot, glow } from './render.js';
import { Particles } from './particles.js';
import { tool3d, setPaint } from './tools3d.js';
import { itemById, COLORS } from './data/items.js';
import { LEVELS } from './data/upgrades.js';
import * as snd from './audio.js';

export const STAGES = {
  wash: { name: 'Mycie', tool: 'wash', tip: 'Trzyj palcem, aż zejdzie cały brud' }, strip: { name: 'Zdzieranie farby', tool: 'strip', tip: 'Zdrap starą farbę długimi ruchami' }, rust: { name: 'Usuwanie rdzy', tool: 'rust', tip: 'Szoruj rdzę szybko tam i z powrotem' },
  open: { name: 'Rozkręcanie' }, repair: { name: 'Naprawa' }, close: { name: 'Składanie' }, paint: { name: 'Malowanie', tool: 'paint', tip: 'Wybierz kolor i pokryj całość' }, polish: { name: 'Polerowanie', tool: 'polish', tip: 'Kółeczka dają najlepszy połysk' },
};
export const TOOLBOX = [['wash', 'Gąbka'], ['strip', 'Skrobak'], ['rust', 'Druciak'], ['screw', 'Śrubokręt'], ['wrench', 'Klucz'], ['pliers', 'Kombinerki'], ['hammer', 'Młotek'], ['oil', 'Oliwiarka'], ['paint', 'Pędzel'], ['polish', 'Polerka']];
export const toolName = Object.fromEntries(TOOLBOX);
const BRUSH = { wash: [.34, .2], strip: [.28, .42], rust: [.3, .17], paint: [.31, .2], polish: [.37, .15] };
const FIXTOOL = { screw: ['screw', 'screw'], nut: ['wrench', 'wrench'], peg: ['pliers', 'hammer'] };
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), UP = V(0, 1, 0), clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const exposure = new Map();
const depthMat = new T.ShaderMaterial({ side: T.DoubleSide, vertexShader: 'varying float d; void main(){ gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); d=gl_Position.z*.5+.5; }', fragmentShader: 'varying float d; void main(){ float v=clamp(d,0.,.9999)*255.; gl_FragColor=vec4(floor(v)/255.,fract(v),0.,1.); }' });

export class Workshop {
  // cb: ui(), save(), hint(text), done(), stage()
  constructor(cb) {
    this.cb = cb; this.scene = new T.Scene(); this.key = lights(this.scene); this.cam = new T.PerspectiveCamera(30, 1, .1, 80); this.ray = new T.Raycaster(); this.fxp = new Particles(); this.scene.add(this.fxp.obj);
    this.hand = new T.Group(); this.scene.add(this.hand); this.yaw = this.ty = -.5; this.pitch = this.tp = .3; this.zoom = 1; this.inset = [110, 210]; this.ptr = new Map(); this.anims = []; this.fade = new Set(); this.t = 0;
    this.hi = new T.MeshBasicMaterial({ color: '#ffb52e', transparent: true, opacity: .4, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, blending: T.AdditiveBlending });
    this.ghost = new T.MeshBasicMaterial({ color: '#8fe3ff', transparent: true, opacity: .35, depthWrite: false });
    this.marks = []; this.curl = new T.Mesh(new T.CylinderGeometry(1, 1, 1, 14, 1, true), new T.MeshStandardMaterial({ side: T.DoubleSide, roughness: .6 })); this.curl.visible = false; this.scene.add(this.curl); this.curls = [];
  }
  get s() { return this.inst.stages[this.inst.at]; }
  get surf() { return !!BRUSH[this.s]; }
  start(inst, levels) {
    this.stop(); this.inst = inst; this.levels = levels; this.def = itemById[inst.type]; this.m = new Model(this.def, inst, inst.at, COLORS); this.scene.add(this.m.root); this.tool = null; this.mode = 'work'; this.zoom = 1;
    this.expose(); this.enter(true); [this.yaw, this.pitch] = [this.ty + .9, this.tp + .2];
  }
  stop() { this.ptr.clear(); this.act = null; snd.toolStop(); this.anims = []; this.fade.clear(); this.unmark(); for (const c of this.curls) c.removeFromParent(); this.curls = []; this.curl.visible = false; this.m?.dispose(); this.m2?.dispose(); this.m = this.m2 = null; this.setTool(null); }

  /* ---- które wierzchołki w ogóle da się dotknąć ---- */
  expose() {
    let e = exposure.get(this.def.id); if (!e) {
      const N = 144, rt = new T.WebGLRenderTarget(N, N), buf = new Uint8Array(N * N * 4), sc = new T.Scene(), R = this.m.t.radius * 1.02, cam = new T.OrthographicCamera(-R, R, R, -R, 0, R * 2), old = renderer.getClearColor(new T.Color()), oa = renderer.getClearAlpha(), v = V(), n = V(), auto = renderer.shadowMap.enabled;
      const back = this.m.root.quaternion.clone(); this.m.root.quaternion.identity(); this.m.root.position.set(0, 0, 0); sc.add(this.m.root); sc.overrideMaterial = depthMat; sc.updateMatrixWorld(true); renderer.setClearColor('#ffffff', 1); renderer.shadowMap.enabled = false;
      e = this.m.meshes.map(m => new Uint8Array(m.geometry.attributes.position.count)); const glass = this.m.meshes.filter(m => m.userData.mat === 'glass');
      const dirs = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]; for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) dirs.push([x, y, z]); for (const a of [-1, 1]) for (const b of [-1, 1]) dirs.push([a, b, 0], [a, 0, b], [0, a, b]);
      for (const [i, d] of dirs.entries()) {
        const D = V(...d).normalize(); cam.position.copy(D).multiplyScalar(R); cam.up.set(0, Math.abs(D.y) > .9 ? 0 : 1, Math.abs(D.y) > .9 ? 1 : 0); cam.lookAt(0, 0, 0); cam.updateMatrixWorld(); if (i >= 6) glass.forEach(g => g.visible = false);
        renderer.setRenderTarget(rt); renderer.clear(); renderer.render(sc, cam); renderer.readRenderTargetPixels(rt, 0, 0, N, N, buf); const PV = new T.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
        this.m.meshes.forEach((m, mi) => { const p = m.geometry.attributes.position, q = m.geometry.attributes.normal, M4 = PV.clone().multiply(m.matrixWorld), nm = new T.Matrix3().getNormalMatrix(m.matrixWorld), ex = e[mi]; for (let k = 0; k < p.count; k++) { if (ex[k] > 2) continue; if (n.fromBufferAttribute(q, k).applyMatrix3(nm).normalize().dot(D) < .3) continue; v.fromBufferAttribute(p, k).applyMatrix4(M4); const x = (v.x * .5 + .5) * N | 0, y = (v.y * .5 + .5) * N | 0; if (x < 0 || y < 0 || x >= N || y >= N) continue; const o = (y * N + x) * 4; if (v.z * .5 + .5 < (buf[o] + buf[o + 1] / 255) / 255 + .016) ex[k]++; } });
        glass.forEach(g => g.visible = true);
      }
      for (const x of e) for (let k = 0; k < x.length; k++) x[k] = x[k] > 2 ? 1 : 0; // widoczne z co najmniej trzech stron
      renderer.setRenderTarget(null); renderer.setClearColor(old, oa); renderer.shadowMap.enabled = auto; rt.dispose(); this.scene.add(this.m.root); this.m.root.quaternion.copy(back); exposure.set(this.def.id, e);
    }
    this.m.meshes.forEach((m, i) => m.userData.ex = e[i]);
  }

  /* ---- etapy ---- */
  enter(first) {
    const i = this.inst, s = this.s, st = i.stages, m = this.m; this.unmark(); this.stats = null; this.busy = false; this.idle = 0;
    m.setStage(i.at); m.hint.value.set(0, 0, 0, 0); m.hintN.value = 0;
    if (!i.prog || i.prog.s !== s) i.prog = { s, out: [], got: [], seat: [], oil: [], wrong: 0, order: s === 'close' ? null : undefined };
    const pr = i.prog, at = i.at, io = st.indexOf('open'), ir = st.indexOf('repair'), ic = st.indexOf('close');
    for (const id in m.parts) { const p = m.parts[id], d = p.def; let vis = true; if (d.fix || d.cover) { if (s === 'open') vis = !pr.out.includes(id); else if (s === 'repair') vis = false; else if (s === 'close') vis = pr.got.includes(id); } p.out = !vis; p.g.visible = vis; p.g.position.copy(p.home); p.g.quaternion.copy(p.homeQ); }
    if (at <= ir) for (const id of i.broken) { const p = m.parts[id]; if (!p) continue; if (i.lost[id] && !pr.got.includes(id)) { p.g.visible = false; p.out = true; } else if (!pr.got.includes(id)) this.ruin(p); if (s === 'repair' && pr.out.includes(id) && !pr.got.includes(id)) { p.g.visible = false; p.out = true; } }
    if (this.surf) { this.scan(pr.q); if (s === 'paint') { i.color ??= this.cb.defaultColor(); this.color(i.color); } }
    else if (s) this.refresh(true);
    if (!s) return this.cb.done();
    const v = s === 'repair' ? this.def.open : this.surf ? [first ? this.def.view[0] : this.def.view[0], this.def.view[1]] : null; if (v) this.turn(...v);
    this.cb.stage(s); this.cb.ui();
  }
  ruin(p) { for (const m of p.meshes) { const a = m.geometry.attributes.aM; for (let k = 0; k < a.count; k++) a.array[k * 4 + 1] = 1; a.needsUpdate = true; } p.g.rotateX(.16); p.g.rotateZ(.2); }
  heal(p) { for (const m of p.meshes) { const a = m.geometry.attributes.aM; a.array.fill(0); a.needsUpdate = true; } p.g.quaternion.copy(p.homeQ); }
  next(score) {
    if (this.busy) return; this.busy = true; const i = this.inst; if (score != null) i.scores.push(score); if (this.act) this.endStroke(); this.act = null; snd.toolStop(); this.unmark();
    if (this.s === 'wash' && i.hidden) { const h = i.hidden; i.hidden = null; setTimeout(() => this.cb.hint(h === 'rust' ? 'Pod brudem wyszła rdza!' : 'Pod brudem jest stara farba do zdarcia!', 2600), 900); }
    snd.fx.stage(); snd.haptic([20, 40, 30]); this.sparkle(26); i.at++; i.prog = null; this.cb.save(); this.cb.ui();
    this.after(1.05, () => { this.busy = false; if (i.at >= i.stages.length) { this.m.setStage(99); this.turn(...this.def.view); this.unmark(); this.mode = 'ready'; this.setTool(null); this.cb.done(); } else this.enter(); });
  }
  sparkle(n) { const ms = this.m.meshes.filter(m => m.visible && m.userData.part.g.visible), p = V(); for (let k = 0; k < n; k++) { const m = ms[Math.random() * ms.length | 0], a = m.geometry.attributes.position; p.fromBufferAttribute(a, Math.random() * a.count | 0).applyMatrix4(m.matrixWorld); p.z += .25; this.fxp.add(4, p, { size: .3 + Math.random() * .5, life: .5 + Math.random() * .7, color: '#fff3c4', v: [0, .15, 0] }); } }
  after(t, f) { this.anims.push({ t: 0, d: t, f: () => { }, end: f }); }
  anim(d, f, end) { this.anims.push({ t: 0, d, f, end }); }

  /* ---- etapy powierzchniowe ---- */
  arr(m) { const a = m.geometry.attributes; return this.s === 'paint' ? { a: a.aN, st: 1, o: 0, inv: true } : { a: a.aM, st: 4, o: CH[this.s], inv: false }; }
  scan(q) {
    this.stats = []; let total = 0, left = 0;
    this.m.meshes.forEach((m, mi) => {
      const ok = this.s === 'paint' ? m.userData.mat === 'paint' : true, { a, st, o, inv } = this.arr(m), ex = m.userData.ex, w = this.m.area(m), s = { m, on: new Uint8Array(ex.length), total: 0, left: 0, done: !ok };
      if (ok) { const str = q?.[mi]; for (let k = 0; k < ex.length; k++) { const v0 = inv ? 1 : a.array[k * st + o]; if (v0 > .5 && ex[k]) { s.on[k] = 1; s.total += w[k]; } if (str && str.length === ex.length && v0 > .5) { const v = +str[k] / 9; a.array[k * st + o] = inv ? 1 - v : v; } const v = inv ? 1 - a.array[k * st + o] : a.array[k * st + o]; if (s.on[k] && v > 0) s.left += w[k]; else if (v <= 0) s.on[k] = s.on[k] ? 2 : 0; } a.needsUpdate = true; }
      this.stats.push(s); total += s.total;
    });
    for (const s of this.stats) { if (s.total < total * .004 || s.m.userData.part.def.in) { s.skip = true; s.done = true; } if (!s.left) s.done = true; } total = this.stats.reduce((x, s) => x + (s.skip ? 0 : s.total), 0); left = this.stats.reduce((x, s) => x + (s.skip ? 0 : s.left), 0); this.total = total; this.left = left;
  }
  get progress() { if (this.busy) return 1; if (this.surf) return this.total ? 1 - this.left / this.total : 1; return this.tasksDone ?? 0; }
  dab(P, N, r, power) {
    const l = V(), ln = V(), im = new T.Matrix4(); let hit = false;
    for (const s of this.stats) {
      const m = s.m; if (!m.userData.part.g.visible || (this.s === 'paint' && m.userData.mat !== 'paint')) continue; im.copy(m.matrixWorld).invert(); l.copy(P).applyMatrix4(im); const sc = m.userData.part.g.scale.x, R = r / sc, bs = m.geometry.boundingSphere; if (l.distanceTo(bs.center) > bs.radius + R) continue;
      ln.copy(N).transformDirection(im); const { a, st, o, inv } = this.arr(m), p = m.geometry.attributes.position.array, n = m.geometry.attributes.normal.array, w = this.m.area(m), R2 = R * R; let ch = false;
      for (let k = 0, j = 0; k < a.count; k++, j += 3) {
        const dx = p[j] - l.x, dy = p[j + 1] - l.y, dz = p[j + 2] - l.z, d2 = dx * dx + dy * dy + dz * dz; if (d2 > R2) continue; let v = a.array[k * st + o]; if (inv) v = 1 - v; if (v <= 0) continue; if (m.userData.mat !== 'glass' && n[j] * ln.x + n[j + 1] * ln.y + n[j + 2] * ln.z < -.25) continue;
        const f = 1 - Math.sqrt(d2) / R; v *= 1 - Math.min(1, power * Math.min(1, f * 1.8)); if (v < .3) { v = 0; if (s.on[k] === 1) { s.on[k] = 2; s.left -= w[k]; if (!s.skip) this.left -= w[k]; } } a.array[k * st + o] = inv ? 1 - v : v; ch = hit = true;
      }
      if (ch) { a.needsUpdate = true; if (!s.done && s.left < s.total * (s.total < this.total * .05 ? .38 : .24)) this.partDone(s); }
    }
    return hit;
  }
  partDone(s) { s.done = true; if (!s.skip) this.left -= s.left; s.left = 0; for (let k = 0; k < s.on.length; k++) if (s.on[k] === 1) s.on[k] = 2; this.fade.add(s.m); if (s.total > this.total * .012) { snd.fx.part(this.chime = (this.chime ?? 0) + 1); snd.haptic(12); const c = s.m.geometry.boundingSphere.center.clone().applyMatrix4(s.m.matrixWorld); c.z += .5; this.fxp.burst(5, 4, c, .9, { size: .38, life: .7, color: '#fff3c4' }); } }
  finishSurface(score) { for (const s of this.stats) this.fade.add(s.m); this.next(score); }
  color(c) { this.inst.color = c; this.m.u.uNew.value.set(COLORS[c].hex); setPaint(COLORS[c].hex); }

  /* ---- rozkręcanie, naprawa i składanie ---- */
  covers() { return this.m.t.parts.filter(p => p.cover); }
  fixes(of) { return this.m.t.parts.filter(p => p.fix && p.of === of); }
  tasks() { // lista tego, co można teraz zrobić: {id, kind, tool, dir}
    const P = this.m.parts, pr = this.inst.prog, o = [], s = this.s;
    if (s === 'open') for (const c of this.covers()) { if (P[c.id].out || (c.after ?? []).some(a => !P[a].out)) continue; const f = this.fixes(c.id).filter(f => !P[f.id].out); if (f.length) for (const x of f) o.push({ id: x.id, kind: 'unfix', tool: FIXTOOL[x.fix][0], dir: x.dir }); else o.push({ id: c.id, kind: 'pull', tool: 'pliers', dir: c.cover }); }
    if (s === 'close') for (const c of this.covers()) { const inner = this.covers().filter(x => x.after?.includes(c.id)), ready = inner.every(x => !P[x.id].out && this.fixes(x.id).every(f => !P[f.id].out)); if (!ready) continue; if (P[c.id].out) o.push({ id: c.id, kind: 'put', tool: null, dir: c.cover }); else for (const f of this.fixes(c.id)) if (P[f.id].out) o.push({ id: f.id, kind: 'fix', tool: FIXTOOL[f.fix][1], dir: f.dir }); }
    if (s === 'repair') {
      const B = this.inst.broken.filter(b => P[b]); for (const b of B) { if (pr.got.includes(b)) { if (P[b].def.seat && !pr.seat.includes(b)) o.push({ id: b, kind: 'seat', tool: 'hammer' }); } else if (P[b].out) o.push({ id: b, kind: 'put', tool: null }); else o.push({ id: b, kind: 'pull', tool: 'pliers' }); }
      if (!o.length) for (const p of this.oilPoints()) if (!pr.oil.includes(p)) o.push({ id: p, kind: 'oil', tool: 'oil' });
    }
    return o;
  }
  oilPoints() { return this.m.t.parts.filter(p => p.in && p.oil).slice(0, 4).map(p => p.id); }
  refresh(first) {
    this.unmark(); const s = this.s, pr = this.inst.prog, P = this.m.parts; let L = this.tasks(); const count = () => { if (s === 'repair') { const B = this.inst.broken.length; return (pr.got.length + pr.oil.length + pr.seat.length) / (B + this.oilPoints().length + this.inst.broken.filter(b => P[b]?.def.seat).length); } const a = this.m.t.parts.filter(p => p.fix || p.cover), out = a.filter(p => P[p.id].out).length; return s === 'open' ? out / a.length : 1 - out / a.length; };
    this.tasksDone = count(); this.list = L; if (!L.length) { this.tasksDone = 1; this.cb.ui(); if (first) { this.after(.3, () => this.next(s === 'repair' ? this.repairScore() : null)); return; } return this.next(s === 'repair' ? this.repairScore() : null); }
    for (const t of L) for (const m of P[t.id].meshes) { const k = new T.Mesh(m.geometry, t.kind === 'put' || t.kind === 'fix' ? this.ghost : this.hi); k.matrixAutoUpdate = false; const g = new T.Group(); g.position.copy(P[t.id].home); g.quaternion.copy(t.kind === 'pull' && s === 'repair' ? P[t.id].g.quaternion : P[t.id].homeQ); g.scale.copy(P[t.id].g.scale); g.add(k); g.userData.id = t.id; this.m.inner.add(g); this.marks.push(g); k.renderOrder = 4; }
    const f = L[0]; if (s !== 'repair') { const d = V(); for (const t of L) d.add(V(...t.dir).normalize()); if (d.length() > .1) { d.normalize(); const facing = d.clone().applyQuaternion(this.targetQ()).z; if (facing < .62 || first) { const [y, p] = this.dirView(d); const o = this.def.open; this.turn(Math.abs(d.y) > .8 ? o[0] : y + .18, Math.abs(d.y) > .8 ? Math.max(.75, Math.min(1.05, o[1])) : p + .16); } } }
    this.need = [...new Set(L.map(t => t.tool).filter(Boolean))]; this.tray(); this.cb.ui();
  }
  repairScore() { return Math.max(.6, 1 - .09 * this.inst.prog.wrong); }
  unmark() { for (const g of this.marks) g.removeFromParent(); this.marks = []; this.list = []; this.need = []; this.trayIds = null; }
  tray() { // części leżące na tacce
    const L = this.list.filter(t => t.kind === 'put').map(t => t.id); if (!L.length) { this.trayIds = null; return; }
    if (this.s === 'close') { this.trayIds = L; return; } const i = this.inst, ok = this.m.t.parts.filter(p => p.broken && p.name && !i.broken.includes(p.id)).map(p => p.id); const extra = ok.length && !i.tutorial ? [ok[i.seed % ok.length]] : []; const all = [...L, ...extra]; this.trayIds = all.sort((a, b) => ((i.seed * 7 + a.charCodeAt(a.length - 1) * 13 + a.length * 5) % 11) - ((i.seed * 7 + b.charCodeAt(b.length - 1) * 13 + b.length * 5) % 11));
  }
  shot(id) { this.shots ??= new Map(); const k = this.inst.id + id; if (!this.shots.has(k)) { const p = this.m.parts[id]; void p; this.shots.set(k, partShot(this.m, id)); } return this.shots.get(k); }
  partName(id) { return this.m.parts[id].def.name ?? 'Część'; }

  /* ---- widok ---- */
  turn(y, p) { const T2 = Math.PI * 2; y = y + Math.round((this.ty - y) / T2) * T2; this.ty = y; this.tp = clamp(p, -1.4, 1.4); }
  dirView(d) { return [-Math.atan2(d.x, d.z), Math.atan2(d.y, Math.hypot(d.x, d.z))]; }
  targetQ() { return new T.Quaternion().setFromEuler(new T.Euler(this.tp, this.ty, 0, 'XYZ')); }
  show() { // „Pokaż”: obraca do miejsca, które zostało do zrobienia
    if (this.surf) {
      const best = [0, null], n = V(); const dirs = []; for (let y = 0; y < 8; y++) for (const p of [-.8, .1, .85]) dirs.push(V(Math.sin(y * .785) * Math.cos(p), Math.sin(p), Math.cos(y * .785) * Math.cos(p))); const sum = dirs.map(() => 0);
      for (const s of this.stats) { if (s.done) continue; const w = this.m.area(s.m), q = s.m.geometry.attributes.normal, nm = new T.Matrix3().getNormalMatrix(new T.Matrix4().multiplyMatrices(this.m.root.matrixWorld.clone().invert(), s.m.matrixWorld)); for (let k = 0; k < s.on.length; k += 2) if (s.on[k] === 1) { n.fromBufferAttribute(q, k).applyMatrix3(nm).normalize(); dirs.forEach((d, i) => { const c = n.dot(d); if (c > .35) sum[i] += w[k] * c; }); } }
      sum.forEach((v, i) => { if (v > best[0]) { best[0] = v; best[1] = dirs[i]; } }); if (best[1]) this.turn(...this.dirView(best[1])); this.flash = 1.8;
    } else if (this.s) { const t = this.list[0]; if (t) { if (this.s === 'repair') this.turn(...this.def.open); else this.refresh(true); } this.flash = 1.8; }
  }
  fit() {
    const [top, bot] = this.inset, w = view.w, h = view.h, fw = w - 16, fh = Math.max(160, h - top - bot), k = Math.tan(this.cam.fov / 2 * Math.PI / 180) * Math.min(fw, fh) / h, R = (this.m?.t.radius ?? 2.4) * .91; this.dist = R / Math.sin(Math.atan(k)); this.cam.aspect = w / h; this.cam.setViewOffset(w, h, 0, (bot - top) / 2, w, h); this.cam.updateProjectionMatrix();
  }
  setTool(id) {
    this.tool = id; this.hand.clear(); if (!id) return; const L = this.levels ?? {}, big = id === 'screw' && L.repair >= 2; const g = tool3d(big ? 'power' : id); this.hand.add(g); g.position.set(0, 0, 0); g.rotation.set(0, 0, 0); g.scale.setScalar(BRUSH[id] ? .8 + .28 * (LEVELS[L[id] ?? 0].size - 1) * 2 : .85); this.handAt = null;
  }
  speed() { return [1, .72, .48, .28][this.levels.repair]; }

  /* ---- dotyk ---- */
  ndc(x, y) { return new T.Vector2(x / view.w * 2 - 1, 1 - y / view.h * 2); }
  pick(x, y, all) { this.ray.setFromCamera(this.ndc(x, y), this.cam); const l = this.m.meshes.filter(m => m.userData.part.g.visible && !(m.userData.mat === 'glass' && (!this.surf || this.stats?.find(s => s.m === m)?.done))); const h = this.ray.intersectObjects(l, false)[0]; if (h) { h.n = h.face.normal.clone().transformDirection(h.object.matrixWorld); if (h.n.dot(this.ray.ray.direction) > 0) h.n.negate(); } return h; }
  screen(p) { const v = p.clone().project(this.cam); return [(v.x + 1) / 2 * view.w, (1 - v.y) / 2 * view.h, v.z]; }
  world(id) { const p = this.m.parts[id]; const b = p.meshes[0].geometry.boundingSphere.center.clone().multiply(p.g.scale); if (p.def.fix) b.set(0, .03, 0); return b.applyQuaternion(p.homeQ).add(p.home).applyMatrix4(this.m.inner.matrixWorld); }
  near(x, y, kinds, r = 46) { let best = null, bd = r; for (const t of this.list) { if (!kinds.includes(t.kind)) continue; const [sx, sy] = this.screen(this.world(t.id)), d = Math.hypot(sx - x, sy - y); if (t.dir && V(...t.dir).normalize().applyQuaternion(this.m.root.quaternion).z < .05) continue; if (d < bd) { bd = d; best = t; } } return best; }
  down(e) {
    this.idle = 0; this.ptr.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (this.ptr.size === 2) { this.endStroke(); this.act = { k: 'pinch' }; this.pinch = this.gap(); return; } if (this.ptr.size > 1) return;
    const x = e.clientX, y = e.clientY; if (this.mode !== 'work' || this.busy) { this.act = { k: 'orbit' }; return; } let h = this.pick(x, y);
    if (this.surf) { for (const [dx, dy] of [[14, 0], [-14, 0], [0, 14], [0, -14]]) h ??= this.pick(x + dx, y + dy); if (!h) { this.act = { k: 'orbit' }; return; } if (this.tool !== STAGES[this.s].tool) { this.act = { k: 'orbit' }; return this.wrongTool([STAGES[this.s].tool]); } this.act = { k: 'brush', x, y, px: x, py: y, last: null, v: 0, on: 0, off: 0 }; snd.toolStart(this.tool); this.stroke(x, y); return; }
    const t = this.near(x, y, ['unfix', 'fix', 'seat', 'oil'], 42) ?? (h && this.list.find(q => q.kind === 'pull' && q.id === h.object.userData.part.id)) ?? this.near(x, y, ['pull'], 60);
    if (!t) { if (h && this.list.some(q => q.kind === 'put') && !this.need.length) this.cb.hint('Przeciągnij część z tacki na podświetlone miejsce'); this.act = { k: 'orbit' }; return; }
    if (this.tool !== t.tool) { this.act = { k: 'orbit' }; return this.wrongTool([t.tool]); } this.begin(t, x, y);
  }
  begin(t, x, y) {
    const p = this.m.parts[t.id];
    if (t.kind === 'unfix' || (t.kind === 'fix' && t.tool !== 'hammer')) { this.act = { k: 'turn', t, x, y, p: 0 }; if (t.kind === 'fix') { p.g.visible = true; } snd.toolStart(t.tool === 'screw' && this.levels.repair >= 2 ? 'power' : 'screw'); return; }
    if (t.kind === 'pull') { this.act = { k: 'pull', t, x, y }; snd.fx.tap(); return; }
    if (t.kind === 'oil') { this.act = { k: 'none' }; this.swing = { id: t.id, t: 0 }; snd.fx.oil(); snd.haptic(8); this.inst.prog.oil.push(t.id); const w = this.world(t.id); w.z += .2; for (let i = 0; i < 6; i++) this.fxp.add(0, w, { v: [Math.random() - .5, Math.random() * .6, .3], g: 3, life: .6, size: .12, color: '#d9a02c' }); (this.spinning ??= new Map()).set(t.id, 2.5); this.cb.save(); this.refresh(); return; }
    this.act = { k: 'none' }; this.swing = { id: t.id, t: 0 }; const h = this.hits ??= {}; h[t.id] = (h[t.id] ?? 0) + (this.levels.repair >= 2 ? 2 : 1); snd.fx.hammer(); snd.haptic(18); const w = this.world(t.id); w.z += .2; this.fxp.burst(5, 2, w, 1.4, { size: .09, life: .3, g: 4, color: '#ffce6b' });
    if (t.kind === 'fix') { p.g.visible = true; p.g.position.copy(p.home).addScaledVector(V(...p.def.dir).normalize(), .24 * Math.max(0, 1 - h[t.id] / 3)); }
    if (h[t.id] >= 3) { delete h[t.id]; if (t.kind === 'fix') this.fixIn(t.id); else { this.inst.prog.seat.push(t.id); snd.fx.snap(); this.cb.save(); this.refresh(); } }
  }
  wrongTool(l) { snd.fx.no(); this.cb.hint(this.tool ? `Tu przyda się: ${toolName[l[0]].toLowerCase()}` : `Weź do ręki: ${toolName[l[0]].toLowerCase()}`); this.cb.pulse(l[0]); }
  gap() { const [a, b] = [...this.ptr.values()]; return { d: Math.hypot(a.x - b.x, a.y - b.y), x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }; }
  orbit(dx, dy) { this.ty += dx * .0095; this.tp = clamp(this.tp + dy * .0085, -1.4, 1.4); }
  move(e) {
    const q = this.ptr.get(e.pointerId); if (!q) return; const x = e.clientX, y = e.clientY, dx = x - q.x, dy = y - q.y; q.x = x; q.y = y; this.idle = 0; const a = this.act; if (!a) return;
    if (a.k === 'pinch') { if (this.ptr.size < 2) return; const g = this.gap(), o = this.pinch; this.zoom = clamp(this.zoom * g.d / Math.max(20, o.d), .85, 2.4); this.orbit(g.x - o.x, g.y - o.y); this.pinch = g; }
    else if (a.k === 'orbit') this.orbit(dx, dy); else if (a.k === 'brush') { a.x = x; a.y = y; } else if (a.k === 'turn') { a.mx = x; a.my = y; if (Math.hypot(x - a.x, y - a.y) > 40) { const t = this.near(x, y, [a.t.kind], 40); if (t && t.id !== a.t.id && t.tool === a.t.tool) { this.cancelTurn(); this.begin(t, x, y); } } }
    else if (a.k === 'pull') { const d = Math.hypot(x - a.x, y - a.y); const p = this.m.parts[a.t.id]; this.drag(p, x - a.x, y - a.y, .5); if (d > 52) { this.act = { k: 'none' }; this.takeOut(a.t.id); } }
    else if (a.k === 'carry') { a.x = x; a.y = y; }
  }
  drag(p, dx, dy, k = 1) { const u = 2 * Math.tan(this.cam.fov / 2 * Math.PI / 180) * this.dist / this.zoom / view.h, v = V(dx * u * k, -dy * u * k, .35 * k).applyQuaternion(this.m.root.quaternion.clone().invert()); p.g.position.copy(p.home).add(v); }
  up(e) {
    this.ptr.delete(e.pointerId); const a = this.act; if (a?.k === 'pinch') { if (this.ptr.size < 1) this.act = null; else this.act = { k: 'none' }; return; } if (this.ptr.size) return;
    if (a?.k === 'brush') this.endStroke(); if (a?.k === 'turn') this.cancelTurn(); if (a?.k === 'pull') { const p = this.m.parts[a.t.id], s = p.g.position.clone(); this.anim(.18, t => p.g.position.lerpVectors(s, p.home, t)); this.cb.hint('Złap i pociągnij, żeby wyjąć'); } if (a?.k === 'carry') this.drop(e.clientX, e.clientY); this.act = null; snd.toolStop();
  }
  endStroke() { const a = this.act; if (a?.k === 'turn') this.cancelTurn(); if (a?.k === 'carry') { this.returnPart(); } if (a?.k !== 'brush') return; this.act = null; snd.toolStop(); this.freeCurl(); this.pack(); }
  pack() { // zapis masek bieżącego etapu
    if (!this.surf || this.busy || !this.stats) return; this.inst.prog.q = this.m.meshes.map(m => { const { a, st, o, inv } = this.arr(m); let s = ''; for (let k = 0; k < a.count; k++) { const v = a.array[k * st + o]; s += Math.round((inv ? 1 - v : v) * 9); } return s; }); this.cb.save();
  }
  cancelTurn() { const a = this.act, p = this.m.parts[a.t.id]; snd.toolStop(); if (a.t.kind === 'fix') p.g.visible = false; p.g.position.copy(p.home); p.g.quaternion.copy(p.homeQ); this.act = null; }
  fly(p, cb) { const s = p.g.position.clone(), q = p.g.quaternion.clone(), inv = this.m.root.quaternion.clone().invert(), off = V(.4, -4.2, 2).applyQuaternion(inv), up = V(0, .5, .9).applyQuaternion(inv); this.anim(.5, t => { p.g.position.copy(s).addScaledVector(up, Math.sin(Math.min(1, t * 1.6) * Math.PI / 2)).addScaledVector(off, t * t); p.g.quaternion.copy(q); p.g.rotateX(t * 3); }, () => { p.g.visible = false; p.g.position.copy(p.home); p.g.quaternion.copy(p.homeQ); cb?.(); }); }
  takeOut(id) { const p = this.m.parts[id]; p.out = true; this.inst.prog.out.push(id); snd.fx.pop(); snd.haptic(15); const w = this.world(id); this.fxp.burst(8, 0, w, .9, { size: .2, life: .5, color: '#d8c7a4', a: .6 }); this.fly(p); this.cb.save(); this.refresh(); }
  fixIn(id) { const p = this.m.parts[id]; p.out = false; p.g.visible = true; p.g.position.copy(p.home); p.g.quaternion.copy(p.homeQ); this.inst.prog.got.push(id); snd.fx.tight(); snd.haptic(12); this.cb.save(); this.refresh(); }
  // przenoszenie części z tacki
  carry(id, x, y, pid) { if (this.act || this.busy) return; const p = this.m.parts[id]; this.ptr.set(pid, { x, y }); this.act = { k: 'carry', id, x, y, sx: x, sy: y }; const real = this.list.some(t => t.id === id && t.kind === 'put'); this.act.real = real; if (!real) { this.dummy = this.m.make(p.def, this.m.inner); } const o = this.dummy ?? p; if (real) this.heal(p); o.g.visible = true; this.act.o = o; snd.fx.pick(); }
  drop(x, y) {
    const a = this.act, tap = Math.hypot(x - a.sx, y - a.sy) < 12, t = tap ? this.list.find(q => q.kind === 'put') : this.near(x, y, ['put'], 95) ?? this.near(x, y - 40, ['put'], 95);
    if (tap && this.list.filter(q => q.kind === 'put').length > 1 && a.real) return this.place(a.id); if (!t) return this.returnPart(); if (!a.real || t.id !== a.id) { this.inst.prog.wrong++; snd.fx.no(); snd.haptic(30); this.cb.hint('Nie pasuje. Porównaj kształt z obrysem'); return this.returnPart(); } this.place(a.id);
  }
  returnPart() { const a = this.act, o = a.o; if (this.dummy) { o.g.removeFromParent(); o.meshes.forEach(m => m.geometry.dispose()); this.dummy = null; } else { o.g.visible = false; o.g.position.copy(o.home); } this.act = null; }
  place(id) { const p = this.m.parts[id], s = p.g.position.clone(); this.act = null; p.out = false; p.g.visible = true; p.g.quaternion.copy(p.homeQ); this.heal(p); this.inst.prog.got.push(id); this.anim(.2, t => p.g.position.lerpVectors(s, p.home, t * t), () => { snd.fx.snap(); snd.haptic(20); const w = this.world(id); w.z += .3; this.fxp.burst(8, 4, w, 1, { size: .3, life: .5, color: '#fff3c4' }); }); this.cb.save(); this.refresh(); }

  /* ---- pociągnięcie narzędzia ---- */
  stroke(x, y) {
    const a = this.act; let h = this.pick(x, y); if (!h) for (const [dx, dy] of [[12, 0], [-12, 0], [0, 12], [0, -12]]) if ((h = this.pick(x + dx, y + dy))) break; if (!h) { a.last = null; return false; } const [r0, p0] = BRUSH[this.s], L = LEVELS[this.levels[this.s]], r = r0 * L.size, pow = p0 * L.power, P = h.point; let hit = false, boost = 1;
    if (this.s === 'polish' && a.dir) { const d = Math.atan2(y - a.py, x - a.px), t = Math.atan2(Math.sin(d - a.dir), Math.cos(d - a.dir)); a.circ = (a.circ ?? 0) * .8 + clamp(Math.abs(t), 0, 1) * .4; boost = 1 + Math.min(1, a.circ); a.dir = d; } else a.dir = Math.atan2(y - a.py, x - a.px) || .01;
    const from = a.last && a.last.distanceTo(P) < .9 ? a.last : P, d = from.distanceTo(P), n = Math.min(12, Math.max(1, Math.ceil(d / (r * .4)))); for (let i = 1; i <= n; i++) hit = this.dab(from.clone().lerp(P, i / n), h.n, r, pow * boost) || hit; a.last = P.clone(); a.n = h.n; this.handAt = { p: P, n: h.n }; if (hit) this.spray(P, h.n, d); return hit;
  }
  spray(P, N, d) {
    const p = P.clone().addScaledVector(N, .08), f = this.fxp, q = Math.min(1, d * 3), R = Math.random, s = this.s;
    if (s === 'wash') { if (R() < .75) f.add(1, p.add(V(R() - .5, R() - .5, .1).multiplyScalar(.5)), { size: .08 + R() * .2, life: .5 + R() * .8, color: '#eefaff', a: .9, v: [(R() - .5) * .4, .1 + R() * .3, .2] }); if (R() < .25) f.add(0, P, { size: .1, life: .5, color: '#6b5637', g: 4, v: [(R() - .5) * 1.2, .4, .5] }); }
    if (s === 'rust') for (let i = 0; i < 1 + q * 4; i++) f.add(2, p, { size: .05 + R() * .05, life: .2 + R() * .35, color: R() < .4 ? '#ffe9a0' : '#ff9a2e', g: 6, v: [(R() - .5) * 5, R() * 3.4, R() * 2.5] }); if (s === 'rust' && R() < .4) f.add(0, p, { size: .25, life: .6, color: '#8a4a22', a: .35, v: [(R() - .5) * .5, .2, .4], grow: 1 });
    if (s === 'strip') { if (R() < .6) f.add(3, p, { size: .06 + R() * .12, life: .8, color: COLORS[this.inst.old].hex, g: 6, v: [(R() - .5) * 2, 1 + R(), 1], spin: R() * 10 - 5 }); this.rollCurl(P, N, d); }
    if (s === 'paint' && R() < .3) f.add(0, p, { size: .06, life: .4, color: COLORS[this.inst.color].hex, g: 3, v: [(R() - .5) * 1.5, .6, .5] }); if (s === 'polish' && R() < .22) f.add(4, p, { size: .2 + R() * .22, life: .35, color: '#fff7dc' });
  }
  rollCurl(P, N, d) { const c = this.curl; this.curlLen = Math.min(6, (this.curlLen ?? 0) + d); c.visible = this.curlLen > .15; const r = .035 + Math.sqrt(this.curlLen) * .05, a = this.act.dir ?? 0; c.material.color.set(COLORS[this.inst.old].hex); c.scale.set(r, .5 * LEVELS[this.levels.strip].size, r); c.position.copy(P).addScaledVector(N, r + .03); const side = V(-Math.sin(a), -Math.cos(a), 0).cross(N).cross(N).normalize(); c.quaternion.setFromUnitVectors(UP, side.length() > .1 ? side : V(1, 0, 0)); c.rotateY(-this.curlLen * 4); if (this.curlLen >= 6) this.freeCurl(); }
  freeCurl() { if (this.curl.visible) { const c = this.curl.clone(); c.material = this.curl.material.clone(); c.userData = { v: V((Math.random() - .5) * 1.4, 1.6, 1.2), t: 0 }; this.scene.add(c); this.curls.push(c); snd.fx.roll(); } this.curl.visible = false; this.curlLen = 0; }

  /* ---- klatka ---- */
  tick(dt) {
    if (!this.m) return false; this.t += dt; this.idle += dt; const m = this.m, a = this.act, k = 1 - Math.exp(-dt * 9);
    this.yaw += (this.ty - this.yaw) * (a?.k === 'orbit' || a?.k === 'pinch' ? 1 - Math.exp(-dt * 24) : k); this.pitch += (this.tp - this.pitch) * (a?.k === 'orbit' || a?.k === 'pinch' ? 1 - Math.exp(-dt * 24) : k); pose(m.root, this.yaw, this.pitch); this.fit(); this.cam.position.set(0, 0, this.dist / this.zoom); this.cam.updateMatrixWorld(); m.root.updateMatrixWorld(true); this.fxp.mat.uniforms.px.value = view.h * view.dpr / 2;
    for (const n of [...this.anims]) { n.t += dt; n.f(Math.min(1, n.t / n.d)); if (n.t >= n.d) { this.anims.splice(this.anims.indexOf(n), 1); n.end?.(); if (!this.m) return false; } }
    for (const q of this.fade) { let max = 0; const g = q.geometry.attributes, painted = this.lastSurf === 'paint' && q.userData.mat === 'paint', c = CH[this.lastSurf]; if (this.lastSurf === 'paint') { if (painted) for (let i = 0; i < g.aN.count; i++) { const v = 1 - (1 - g.aN.array[i]) * .8; g.aN.array[i] = v > .97 ? 1 : v; max = Math.max(max, 1 - g.aN.array[i]); } g.aN.needsUpdate = true; } else { for (let i = c; i < g.aM.array.length; i += 4) { const v = g.aM.array[i] * .8; g.aM.array[i] = v < .03 ? 0 : v; max = Math.max(max, g.aM.array[i]); } g.aM.needsUpdate = true; } if (max <= 0) this.fade.delete(q); }
    if (this.surf && !this.busy) this.lastSurf = this.s;
    if (a?.k === 'brush' && !this.busy) {
      const d = Math.hypot(a.x - a.px, a.y - a.py), v = Math.min(1, d / Math.max(.004, dt) / 1500); a.v += (v - a.v) * .35; snd.toolMove(a.last ? a.v : 0);
      if (d > 1.5) { const n = Math.min(4, Math.ceil(d / 26)), x0 = a.px, y0 = a.py; for (let i = 1; i <= n; i++) { const x = x0 + (a.x - x0) * i / n, y = y0 + (a.y - y0) * i / n; this.stroke(x, y); a.px = x; a.py = y; } }
      // Zakamarki: jeśli przy końcu dalsze tarcie nic nie daje, uznajemy etap za skończony.
      if (a.last && d > 1.5) { if (this.markLeft - this.left > this.total * .012 || this.markStats !== this.stats) { this.markLeft = this.left; this.markStats = this.stats; this.stall = 0; } else this.stall += dt; }
      if (this.left <= this.total * .05 || (this.progress > .82 && this.stall > 3.5)) this.finishSurface(1);
    }
    if (a?.k === 'turn') { const p = m.parts[a.t.id], out = a.t.kind === 'unfix'; a.p += dt / (this.speed() * .85); const q = Math.min(1, a.p), e = out ? q : 1 - q; snd.toolMove(.6); p.g.position.copy(p.home).addScaledVector(V(...p.def.dir).normalize(), .3 * e * p.def.s); p.g.quaternion.copy(p.homeQ); if (p.def.fix !== 'peg') p.g.rotateY((out ? 1 : -1) * q * 14); if (a.p >= 1) { const t = a.t; this.act = { k: 'none' }; snd.toolStop(); if (out) { p.out = true; this.inst.prog.out.push(t.id); snd.fx.pop(); snd.haptic(10); this.fly(p); this.cb.save(); this.refresh(); } else this.fixIn(t.id); if (this.ptr.size && !this.busy && this.s === (out ? 'open' : 'close')) { const [f] = this.ptr.values(), n = this.near(f.x, f.y, [t.kind], this.levels.repair >= 3 ? 1e4 : 42); if (n && n.tool === t.tool) this.begin(n, f.x, f.y); } } }
    if (a?.k === 'carry') { const c = this.screen(this.world(a.id)); this.drag(a.o, a.x - c[0], a.y - c[1] - 46); }
    if (this.spinning) for (const [id, t] of this.spinning) { const p = m.parts[id], s = p.def.spin; if (s) p.g.rotateOnAxis(s.axis === 'x' ? V(1, 0, 0) : s.axis === 'y' ? UP : V(0, 0, 1), dt * (s.rate + Math.sign(s.rate) * 2) * Math.min(1, t)); else p.g.rotation.z = p.def.swing ? .5 * Math.sin(this.t * p.def.swing) * Math.min(1, t) : 0; t - dt <= 0 ? this.spinning.delete(id) : this.spinning.set(id, t - dt); }
    for (const c of [...this.curls]) { const u = c.userData; u.t += dt; u.v.y -= 9 * dt; c.position.addScaledVector(u.v, dt); c.rotateX(dt * 5); if (u.t > 1.1) { c.removeFromParent(); this.curls.splice(this.curls.indexOf(c), 1); } }
    const pu = .5 + .5 * Math.sin(this.t * 5); this.hi.opacity = .18 + .3 * pu + (this.flash > 0 ? .3 : 0); this.ghost.opacity = .2 + .25 * pu; this.flash = Math.max(0, (this.flash ?? 0) - dt); const f = this.flash ? .45 * (.5 - .5 * Math.cos(this.flash * 10)) : 0; if (this.surf) { this.m.hint.value.set(0, 0, 0, 0); if (this.s === 'paint') this.m.hintN.value = f; else this.m.hint.value.setComponent(CH[this.s], f); }
    if (this.mode === 'run') this.runTick(dt); this.moveHand(dt); this.fxp.tick(dt); return true;
  }
  moveHand(dt) {
    const h = this.hand, a = this.act; h.visible = !!this.tool && this.mode === 'work' && !this.busy && a?.k !== 'carry'; if (!h.visible) return; const u = V(), q = new T.Quaternion(); let p, fast = 26, tw = 0;
    const [x, y] = [view.w * .87, view.h - this.inset[1] - 34], rest = V(this.ndc(x, y).x, this.ndc(x, y).y, .5).unproject(this.cam), dir = rest.sub(this.cam.position).normalize(), z = Math.min(2.2, this.dist * .2); p = this.cam.position.clone().addScaledVector(dir, (this.cam.position.z - z) / -dir.z); u.set(.35, 1, .25).normalize(); let wob = Math.sin(this.t * 2) * .04;
    const aim = id => { const w = this.world(id), d = this.m.parts[id].def.dir; p = w; if (d) u.copy(V(...d).normalize().applyQuaternion(this.m.root.quaternion)); else u.set(.25, .1, 1).normalize(); };
    if (a?.k === 'brush' && this.handAt) { p = this.handAt.p; u.copy(this.handAt.n).multiplyScalar(.55).add(V(.18, -.1, .62)).normalize(); fast = 60; wob = this.tool === 'polish' ? this.t * 14 : Math.sin(this.t * 40) * .04 * a.v; tw = 1; }
    else if (a?.k === 'turn') { aim(a.t.id); p.add(u.clone().multiplyScalar(.08 + .3 * (a.t.kind === 'unfix' ? a.p : 1 - a.p) * .8)); fast = 60; wob = this.tool === 'wrench' ? Math.sin(this.t * 12) * .7 : this.tool === 'pliers' ? Math.sin(this.t * 30) * .12 : (a.t.kind === 'unfix' ? 1 : -1) * this.t * 16; }
    else if (a?.k === 'pull') { const o = this.m.parts[a.t.id]; p = this.world(a.t.id).add(o.g.position.clone().sub(o.home).applyQuaternion(this.m.root.quaternion)); u.set(.3, .2, .9).normalize(); fast = 60; }
    else if (this.swing) { const s = this.swing; s.t += dt; aim(s.id); fast = 80; const e = Math.min(1, s.t / .26); p.add(u.clone().multiplyScalar(this.tool === 'hammer' ? .5 * Math.abs(Math.cos(e * Math.PI / 2 + .6)) : .12)); if (this.tool === 'oil') { u.set(.5, .8, .35).normalize(); wob = -.5; } if (s.t > .4) this.swing = null; }
    const k = 1 - Math.exp(-dt * fast); this.hp ??= p.clone(); this.hu ??= u.clone(); this.hp.lerp(p, k); this.hu.lerp(u, Math.min(1, k * .8)).normalize(); h.position.copy(this.hp); q.setFromUnitVectors(UP, this.hu); h.quaternion.copy(q); h.rotateY(wob + (tw ? .3 : 0));
  }
  /* ---- uruchomienie i porównanie ---- */
  run() { this.mode = 'run'; this.rt = 0; this.ran = false; snd.play(this.def.sound); this.turn(this.def.view[0], this.def.view[1]); this.zoom = 1; }
  runTick(dt) {
    this.rt += dt; const t = this.rt, m = this.m; for (const id in m.parts) { const p = m.parts[id], s = p.def.spin; if (s) p.g.rotateOnAxis(s.axis === 'x' ? V(1, 0, 0) : s.axis === 'y' ? UP : V(0, 0, 1), dt * s.rate * Math.min(1, t)); if (p.def.tick) p.g.rotation.z = -Math.floor(t * 5) / 5 * 1.2; } this.def.run?.(m.parts, t, m); if (this.def.glow) glow(m, Math.min(1, t) * (.85 + .15 * Math.sin(t * 9)));
    this.ty += dt * .12; if (Math.random() < dt * 5) this.sparkle(1); if (t > 4.4 && !this.ran) { this.ran = true; this.cb.ran(); }
  }
  compare(inst) { // widok „przed i po”
    if (this.inst !== inst || !this.m) { this.stop(); this.inst = inst; this.levels = {}; this.def = itemById[inst.type]; this.m = new Model(this.def, inst, 99, COLORS); this.scene.add(this.m.root); this.ty = this.def.view[0]; this.tp = this.def.view[1]; this.yaw = this.ty + 1.2; this.zoom = 1; if (this.def.glow) glow(this.m, .9); }
    this.mode = 'compare'; this.split = .5; this.setTool(null); this.unmark(); for (const id in this.m.parts) { const p = this.m.parts[id]; p.g.visible = true; } this.m2 = new Model(this.def, inst, 0, COLORS); this.scene.add(this.m2.root);
  }
  render() {
    if (!this.m) return; if (this.mode !== 'compare') { renderer.render(this.scene, this.cam); return; }
    pose(this.m2.root, this.yaw, this.pitch); this.fit(); const w = view.w, h = view.h, x = Math.round(w * this.split); renderer.setScissorTest(true); this.fxp.obj.visible = false;
    this.m.root.visible = false; this.m2.root.visible = true; renderer.setScissor(0, 0, x, h); renderer.render(this.scene, this.cam); this.m.root.visible = true; this.m2.root.visible = false; renderer.setScissor(x, 0, w - x, h); renderer.render(this.scene, this.cam); renderer.setScissorTest(false); this.fxp.obj.visible = true;
  }
}
export const breakableOf = type => template(itemById[type]).parts.filter(p => p.broken).map(p => p.id);
