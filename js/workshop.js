// Warsztat: obracanie modelu, czyszczenie obudowy, próba mechanizmu, diagnoza i naprawa.
import * as T from '../vendor/three.js';
import { Model, CH, template, inner, vnoise } from './kit.js';
import { flow, covering, faultPool, STEPS, faultText } from './mech.js';
import { GESTURE } from './gestures.js';
import { Pen, CUE } from './sketch.js';
import { STAND, use } from './stanowiska.js';
import { Room } from './pokoj.js';
import { Table, OPTOOL } from './stol.js';
import { renderer, lights, bench, view, pose, partShot, glow } from './render.js';
import { scenic } from './efekty.js';
import { Particles } from './particles.js';
import { tool3d, toolLevel } from './tools3d.js';
import { itemById, COLORS } from './data/items.js';
import { LEVELS } from './data/upgrades.js';
import * as snd from './audio.js';

export const STAGES = { open: { name: 'Rozbieranie' }, parts: { name: 'Części' }, repair: { name: 'Mechanizm' }, close: { name: 'Składanie' }, sharp: { name: 'Ostrzenie' } };
export const WORK = { wash: 'Pocieraj, aż zejdzie brud', strip: 'Prowadź strumień piasku po starej farbie', rust: 'Dotykaj plam rdzy. Każda kropla rozchodzi się sama', paint: 'Przytrzymaj i prowadź pistolet równo po części' };
export const OUTSIDE = [['wash', 'Gąbka'], ['strip', 'Piaskarka'], ['rust', 'Kwas'], ['bath', 'Wanna'], ['paint', 'Pistolet']];
export const INSIDE = [['lens', 'Lupa'], ['screw', 'Wkrętak'], ['wrench', 'Klucz'], ['pliers', 'Szczypce'], ['hammer', 'Młotek'], ['oil', 'Oliwiarka'], ['lut', 'Lutownica'], ['air', 'Gruszka'], ['magnet', 'Magnes'], ['crank', 'Korbka'], ['meter', 'Miernik'], ['link', 'Złącze'], ['file', 'Pilnik']];
export const toolName = Object.fromEntries([...OUTSIDE, ...INSIDE]);
const FIXTOOL = { screw: ['screw', 'screw'], nut: ['wrench', 'wrench'], peg: ['pliers', 'hammer'] };
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), UP = V(0, 1, 0), clamp = (x, a, b) => Math.max(a, Math.min(b, x)), AXIS = { x: V(1, 0, 0), y: UP, z: V(0, 0, 1) };
const exposure = new Map();
const depthMat = new T.ShaderMaterial({ side: T.DoubleSide, vertexShader: 'varying float d; void main(){ gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); d=gl_Position.z*.5+.5; }', fragmentShader: 'varying float d; void main(){ float v=clamp(d,0.,.9999)*255.; gl_FragColor=vec4(floor(v)/255.,fract(v),0.,1.); }' });

export class Workshop {
  // cb: ui(), save(), hint(text), done(), stage(), pulse(id), info(part), panel(gest)
  constructor(cb) {
    this.cb = cb; this.scene = new T.Scene(); this.key = lights(this.scene); bench(this.key); this.room = new Room(this.scene); this.cam = new T.PerspectiveCamera(30, 1, .1, 80); this.ray = new T.Raycaster(); this.fxp = new Particles(); this.scene.add(this.fxp.obj); this.pen = new Pen(document.getElementById('ov'));
    this.hand = new T.Group(); this.scene.add(this.hand); this.yaw = this.ty = -.5; this.pitch = this.tp = .3; this.zoom = this.uz = this.fz = 1; this.pan = V(); this.inset = [110, 210]; this.ptr = new Map(); this.anims = []; this.fade = new Map(); this.waves = []; this.t = this.help = this.idle = 0;
    const mark = (c, o) => new T.MeshBasicMaterial({ color: c, transparent: true, opacity: o, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
    this.hi = mark('#ffb84a', .4); this.ghost = mark('#ffe3b0', .3); this.lay2 = mark('#ffe3b0', 0); this.bad = mark('#ff3524', .4); this.marks = []; this.flashes = [];
  }
  get s() { return this.inst.stages[this.inst.at]; }
  get surf() { return this.s === 'parts' && !!this.op && !!this.stats && !this.sp; }
  get pr() { return this.inst.prog; }
  resize() { this.pen.size(view.w, view.h, Math.min(2, view.dpr)); }
  start(inst, levels) {
    this.stop(); this.inst = inst; this.levels = levels; this.def = itemById[inst.type]; this.m = new Model(this.def, inst, inst.at, COLORS); this.scene.add(this.m.root); this.tool = null; this.mode = 'work'; this.uz = 1; this.order = flow(this.m.t.parts); this.cov = covering(this.m.t.parts); this.zb = null; this.outer = this.m.meshes.filter(m => { const d = m.userData.part.def; return !inner(d, this.m.t) && !d.ghost; }); this.room.lift(-this.m.t.radius * 1.02 - .1); this.split3(); this.enter(); this.resize(); [this.yaw, this.pitch] = [this.ty + .9, this.tp + .2]; this.zoom = this.fz; this.pan.set(0, 0, 0);
  }
  stop() { this.help = 0; this.film?.cancel(); this.film = null; this.swing = null; this.leaveStand(); this.ptr.clear(); this.act = this.gest = this.tr = null; snd.toolStop(); this.anims = []; this.waves = []; this.fade.clear(); this.unmark(); this.dropPieces(); this.room.dish.visible = false; this.m?.dispose(); this.m2?.dispose(); this.m = this.m2 = null; this.setTool(null); this.focus = null; this.pen.begin(0); }

  /* ---- które wierzchołki w ogóle da się dotknąć ---- */
  expose(pc) {
    const outer = pc.meshes, key = this.def.id + '/' + pc.id; let e = exposure.get(key); if (!e) {
      const N = 120, rt = new T.WebGLRenderTarget(N, N), buf = new Uint8Array(N * N * 4), sc = new T.Scene(), R = pc.c.r * 1.04, cam = new T.OrthographicCamera(-R, R, R, -R, 0, R * 2), old = renderer.getClearColor(new T.Color()), oa = renderer.getClearAlpha(), v = V(), n = V(), auto = renderer.shadowMap.enabled, g = pc.g;
      const back = [g.parent, g.position.clone(), g.quaternion.clone(), g.scale.x]; g.position.set(0, 0, 0); g.quaternion.identity(); g.scale.setScalar(1); if (!pc.base) for (const id of pc.c.ids) { const p = this.m.parts[id]; if (pc.c.off[id]) p.g.position.copy(p.loose).add(pc.c.off[id]); } sc.add(g); sc.overrideMaterial = depthMat; sc.updateMatrixWorld(true); renderer.setClearColor('#ffffff', 1); renderer.shadowMap.enabled = false;
      e = outer.map(m => new Uint8Array(m.geometry.attributes.position.count)); const glass = outer.filter(m => m.userData.mat === 'glass');
      const dirs = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]; for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) dirs.push([x, y, z]); for (const a of [-1, 1]) for (const b of [-1, 1]) dirs.push([a, b, 0], [a, 0, b], [0, a, b]);
      for (const [i, d] of dirs.entries()) {
        const D = V(...d).normalize(); cam.position.copy(D).multiplyScalar(R); cam.up.set(0, Math.abs(D.y) > .9 ? 0 : 1, Math.abs(D.y) > .9 ? 1 : 0); cam.lookAt(0, 0, 0); cam.updateMatrixWorld(); if (i >= 6) glass.forEach(g => g.visible = false);
        renderer.setRenderTarget(rt); renderer.clear(); renderer.render(sc, cam); renderer.readRenderTargetPixels(rt, 0, 0, N, N, buf); const PV = new T.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
        outer.forEach((m, mi) => { const p = m.geometry.attributes.position, q = m.geometry.attributes.normal, M4 = PV.clone().multiply(m.matrixWorld), nm = new T.Matrix3().getNormalMatrix(m.matrixWorld), ex = e[mi]; for (let k = 0; k < p.count; k++) { if (ex[k] > 2) continue; if (n.fromBufferAttribute(q, k).applyMatrix3(nm).normalize().dot(D) < .3) continue; v.fromBufferAttribute(p, k).applyMatrix4(M4); const x = (v.x * .5 + .5) * N | 0, y = (v.y * .5 + .5) * N | 0; if (x < 0 || y < 0 || x >= N || y >= N) continue; const o = (y * N + x) * 4; if (v.z * .5 + .5 < (buf[o] + buf[o + 1] / 255) / 255 + .02) ex[k]++; } });
        glass.forEach(g => g.visible = true);
      }
      for (const x of e) for (let k = 0; k < x.length; k++) x[k] = x[k] > 2 ? 1 : 0; // widoczne z co najmniej trzech stron
      renderer.setRenderTarget(null); renderer.setClearColor(old, oa); renderer.shadowMap.enabled = auto; rt.dispose(); back[0].add(g); g.position.copy(back[1]); g.quaternion.copy(back[2]); g.scale.setScalar(back[3]); g.updateMatrixWorld(true); exposure.set(key, e);
    }
    outer.forEach((m, i) => m.userData.ex = e[i]);
  }

  leaveStand() { this.sp?.end(); this.sp = null; this.dip = 0; }
  /* ---- etapy ---- */
  enter() {
    this.leaveStand(); const i = this.inst, s = this.s, m = this.m; this.unmark(); this.op = this.stats = null; this.busy = false; this.idle = 0; this.gest = this.tr = this.focus = null; this.waves = []; this.uz = 1; this.slotKey = '';
    m.setStage(i.at); m.hint.value.set(0, 0, 0, 0); m.hintN.value = 0;
    if (!i.prog || i.prog.s !== s) i.prog = s === 'repair' ? { s, out: [], known: [], fixed: [], ok: [], sus: null, job: null, step: 0, q: [], wrong: 0 } : s === 'parts' ? { s, ok: {}, q: {}, sc: [] } : { s, out: [], got: [], off: [], on: [] };
    const pr = i.prog, open = ['open', 'parts', 'repair', 'close'].includes(s), ir = i.stages.indexOf('repair');
    for (const id in m.parts) {
      const p = m.parts[id], d = p.def; let vis = true; if (d.ghost) vis = !s; else if (inner(d, m.t)) vis = (open || !!d.peek) && !(s === 'repair' && pr.out.includes(id)); else if (d.fix) vis = s === 'open' ? !pr.out.includes(id) : s === 'close' ? pr.got.includes(id) || !this.pz.by[d.of] || this.pz.by[d.of].base : !open || !this.pz.by[d.of] || !!this.pz.by[d.of].base;
      p.out = !vis; p.turn = p.bend = 0; p.g.visible = vis; this.rest(p);
    }
    for (const pc of this.pcs) { const st = pc.base ? s === 'parts' ? 'table' : 'on' : s === 'open' ? pr.off.includes(pc.id) ? 'table' : 'on' : s === 'close' ? pr.on.includes(pc.id) ? 'on' : 'table' : open ? 'table' : 'on'; if (pc.st !== st) this.put(pc, st, !this.live); } this.live = true; this.held = null;
    if (i.at <= ir) for (const f of i.faults) if (!(s === 'repair' && pr.fixed.includes(f.p)) && m.parts[f.p]) this.spoil(f);
    this.screws(); if (!s) return this.cb.done(); if (s === 'parts') return this.enterParts();
    if (STAND[s]) { this.setTool(null); this.need = []; this.turn(...this.def.view); this.m.root.updateMatrixWorld(true); this.sp = STAND[s](this); this.cb.stage(s); this.cb.ui(); return; }
    if (s === 'repair') { this.need = ['lens']; if (pr.job) { this.focus = pr.job; const st = this.steps()[pr.step]; if (st?.g === 'put') m.parts[pr.job].g.visible = false; if (pr.step > 0 && st?.g !== 'put') this.heal(m.parts[pr.job], true); } this.refresh(); } else this.refresh(true);
    if (s === 'repair') this.turn(...this.def.open); this.cb.stage(s); this.cb.ui();
  }
  // Położenie spoczynkowe z uwzględnieniem obrotu i skrzywienia
  rest(p) { p.g.position.copy(p.loose ?? p.home); p.g.quaternion.copy(p.homeQ); if (p.turn) p.g.rotateZ(p.turn); if (p.bend) { p.g.rotateX(p.bend * .24); p.g.rotateY(p.bend * .16); } if (!p.def.fix) p.g.scale.setScalar(1); }
  mask(p, ch, v, lim = 0) { const P = p.def.at; for (const m of p.meshes) { const a = m.geometry.attributes.aM, q = m.geometry.attributes.position; for (let k = 0; k < a.count; k++) a.array[k * 4 + ch] = !lim || vnoise((q.getX(k) + P[0]) * 5, (q.getY(k) + P[1]) * 5, q.getZ(k) * 5) > lim ? v : 0; a.needsUpdate = true; } }
  spoil(f) {
    const p = this.m.parts[f.p], k = f.k; if (k === 'dry') this.mask(p, 1, 1, .5); if (k === 'dust') this.mask(p, 0, .85, .3); if (k === 'bent') { p.bend = 1; this.rest(p); } if (k === 'wires') for (const w of this.wiresOf(f.p)) w.g.visible = false;
    if (k === 'worn') { this.mask(p, 1, 1, .32); if (p.def.discs) this.chip(p); else { p.bend = .4; this.rest(p); } } if (k === 'unwound' || k === 'tune') this.mask(p, 3, 1);
  }
  // Wyłamane zęby: trzy zęby pierwszego koła cofnięte do wieńca
  chip(p) { const d = p.def.discs[0], ri = d.rp - d.m * .9, a0 = 1.1; for (const m of p.meshes) { const q = m.geometry.attributes.position.clone(); let ch = false; for (let k = 0; k < q.count; k++) { const x = q.getX(k), y = q.getY(k), r = Math.hypot(x, y); if (r <= ri + .004 || r > d.r + .01) continue; const da = Math.atan2(Math.sin(Math.atan2(y, x) - a0), Math.cos(Math.atan2(y, x) - a0)); if (Math.abs(da) < Math.PI * 3.1 / d.t) { q.setXYZ(k, x / r * ri, y / r * ri, q.getZ(k)); ch = true; } } if (ch) { m.userData.whole ??= m.geometry.attributes.position; m.geometry.setAttribute('position', q); } } }
  heal(p, now) { for (const m of p.meshes) { if (m.userData.whole) { m.geometry.setAttribute('position', m.userData.whole); m.userData.whole = null; } const a = m.geometry.attributes.aM; if (now) { a.array.fill(0); a.needsUpdate = true; } else this.anim(.5, t => { for (let k = 0; k < a.array.length; k++) a.array[k] *= t > .98 ? 0 : .86; a.needsUpdate = true; }); } p.bend = 0; p.turn = 0; this.rest(p); }
  wiresOf(id) { return Object.values(this.m.parts).filter(p => p.def.wire?.of === id); }
  next(score) {
    if (this.busy) return; this.busy = true; const i = this.inst; if (score != null) i.scores.push(score); this.act = this.gest = null; snd.toolStop(); this.unmark(); this.focus = null; this.waves = [];
    this.cb.left?.(this.s);
    snd.fx.stage(); snd.haptic([20, 40, 30]); this.sparkle(20); i.at++; i.prog = null; this.cb.save(); this.cb.ui(); const end = i.at >= i.stages.length;
    this.after(end ? .5 : 1, () => { this.leaveStand(); this.screws(); if (!end) { this.busy = false; return this.enter(); } this.turn(...this.def.view); this.setTool(null); this.shine(() => { this.busy = false; this.m.setStage(99); for (const id in this.m.parts) { const p = this.m.parts[id]; p.g.visible = !inner(p.def, this.m.t) || !!p.def.peek; } this.mode = 'ready'; this.cb.done(); }); });
  }
  // Na koniec po całym przedmiocie przechodzi połysk
  shine(cb) { const R = this.m.t.radius, c = this.m.t.center.y; snd.tone(700, 0, 1, .06, 'triangle', 2100); this.anim(1.1, t => { const y = c + R * (1 - 2 * t); for (const m of this.outer) { const p = m.userData.part.def.at[1], q = m.geometry.attributes.position, a = m.geometry.attributes.aM; let ch = false; for (let k = 0; k < q.count; k++) if (a.array[k * 4 + 3] && q.getY(k) + p > y) { a.array[k * 4 + 3] = 0; ch = true; } if (ch) a.needsUpdate = true; } if (Math.random() < .6) this.sparkle(1); }, cb); }
  sparkle(n, only) { const ms = (only ?? this.m.meshes).filter(m => m.visible && m.userData.part.g.visible), p = V(); for (let k = 0; k < n; k++) { const m = ms[Math.random() * ms.length | 0], a = m.geometry.attributes.position; p.fromBufferAttribute(a, Math.random() * a.count | 0).applyMatrix4(m.matrixWorld); p.z += .25; this.fxp.add(4, p, { size: .3 + Math.random() * .4, life: .5 + Math.random() * .7, color: '#fff1d2', v: [0, .15, 0] }); } }
  after(t, f) { this.anims.push({ t: 0, d: t, f: () => { }, end: f }); }
  anim(d, f, end) { this.anims.push({ t: 0, d, f, end }); }

  /* ---- etapy powierzchniowe ---- */
  scan() {
    this.stats = []; let total = 0; this.stall = 0;
    this.work.forEach(m => {
      const ok = this.op === 'paint' ? m.userData.mat === 'paint' : true, { a, st, o, inv } = this.arr(m), ex = m.userData.ex, w = this.m.area(m), s = { m, on: new Uint8Array(ex.length), total: 0, left: 0, done: !ok };
      const was = m.userData.was; if (ok) { for (let k = 0; k < ex.length; k++) { const v0 = inv ? 1 : was[k * st + o]; if (v0 && ex[k]) { s.on[k] = 1; s.total += w[k]; } const v = inv ? 1 - a.array[k * st + o] : a.array[k * st + o]; if (s.on[k] && v > 0) s.left += w[k]; else if (v <= 0) s.on[k] = s.on[k] ? 2 : 0; } a.needsUpdate = true; }
      this.stats.push(s); total += s.total;
    });
    for (const s of this.stats) { if (s.total < total * .004) { s.skip = true; s.done = true; } if (!s.left) s.done = true; } const sum = k => this.stats.reduce((x, s) => x + (s.skip ? 0 : s[k]), 0); this.total = sum('total'); this.left = sum('left');
  }
  get progress() { if (this.busy) return 1; if (this.s === 'parts') return Math.min(1, (this.tasksDone ?? 0) + (this.op ? this.part / Math.max(1, this.opCount) : 0)); if (this.sp) return this.sp.progress; return this.tasksDone ?? 0; }
  get part() { return this.sp ? this.sp.progress : this.stats && this.total ? 1 - this.left / this.total : 0; }
  // N = null: fala, która nie patrzy na kierunek ścianek; only – tylko ta część
  dab(P, N, r, power, only) {
    const l = V(), ln = V(), im = new T.Matrix4(); let hit = false;
    for (const s of this.stats) {
      const m = s.m; if (!m.userData.part.g.visible || (only && m.userData.part !== only) || (this.op === 'paint' && m.userData.mat !== 'paint')) continue; im.copy(m.matrixWorld).invert(); l.copy(P).applyMatrix4(im); const R = r / m.matrixWorld.getMaxScaleOnAxis(), bs = m.geometry.boundingSphere; if (l.distanceTo(bs.center) > bs.radius + R) continue;
      if (N) ln.copy(N).transformDirection(im); const free = !N || m.userData.mat === 'glass', { a, st, o, inv } = this.arr(m), p = m.geometry.attributes.position.array, n = m.geometry.attributes.normal.array, w = this.m.area(m), R2 = R * R; let ch = false;
      for (let k = 0, j = 0; k < a.count; k++, j += 3) {
        const dx = p[j] - l.x, dy = p[j + 1] - l.y, dz = p[j + 2] - l.z, d2 = dx * dx + dy * dy + dz * dz; if (d2 > R2) continue; let v = a.array[k * st + o]; if (inv) v = 1 - v; if (v <= 0) continue; if (!free && n[j] * ln.x + n[j + 1] * ln.y + n[j + 2] * ln.z < -.25) continue;
        const f = 1 - Math.sqrt(d2) / R; v *= 1 - Math.min(1, power * Math.min(1, f * (N ? 1.8 : 5))); if (v < .3) { v = 0; if (s.on[k] === 1) { s.on[k] = 2; s.left -= w[k]; if (!s.skip) this.left -= w[k]; } } a.array[k * st + o] = inv ? 1 - v : v; ch = hit = true;
      }
      if (ch) { a.needsUpdate = true; if (!s.done && s.left < s.total * (s.total < this.total * .05 ? .42 : .28)) this.partDone(s); }
    }
    return hit;
  }
  partDone(s) { s.done = true; if (!s.skip) this.left -= s.left; s.left = 0; for (let k = 0; k < s.on.length; k++) if (s.on[k] === 1) s.on[k] = 2; this.melt(s.m, this.op); if (s.total > this.total * .012) { snd.fx.part(this.chime = (this.chime ?? 0) + 1); snd.haptic(12); const c = s.m.geometry.boundingSphere.center.clone().applyMatrix4(s.m.matrixWorld); c.z += .5; this.fxp.burst(4, 4, c, .9, { size: .3, life: .7, color: '#fff1d2' }); } }
  // Resztki znikają płynnie. Gdy zaczyna się następna robota na tej samej siatce, poprzednie znikają od razu.
  melt(m, op) { const o = this.fade.get(m); if (o && o !== op) { const { a, st, o: k, inv } = this.arr(m, o); if (!inv || m.userData.mat === 'paint') { for (let i = k; i < a.array.length; i += st) a.array[i] = inv ? 1 : 0; a.needsUpdate = true; } } this.fade.set(m, op); }
  finishSurface(score) { this.opDone(score); }
  wave(P, max, v, only) { this.waves.push({ P: this.held.g.worldToLocal(P.clone()), r: .12, max, v, only, n: 0 }); }

  /* ---- rozkręcanie i składanie obudowy ---- */
  fixTask(id, kind) { const x = this.m.t.byId[id]; return { id, kind, tool: FIXTOOL[x.fix][kind === 'fix' ? 1 : 0], dir: x.dir }; }
  fixes(of) { return this.m.t.parts.filter(p => p.fix && p.of === of); }
  tasks() { // lista tego, co można teraz zrobić: {id, kind, tool, dir}
    if (this.s === 'repair') return this.jobTasks(); return this.outTasks();
  }

  /* ---- mechanizm: próba, diagnoza, naprawa ---- */
  fault(id) { return this.inst.faults.find(f => f.p === id && !this.pr.fixed.includes(id)); }
  steps() { const f = this.pr.job && this.inst.faults.find(f => f.p === this.pr.job); return f ? STEPS(f.k, this.m.t.byId[f.p].kind) : []; }
  above(id, s = new Set()) { for (const c of this.cov[id] ?? []) if (!s.has(c)) { s.add(c); this.above(c, s); } s.delete(id); return [...s]; }
  jobTasks() {
    const pr = this.pr, j = pr.job; if (!j) return []; const out = pr.out, by = this.m.t.byId, st = this.steps()[pr.step], open = x => this.fixes(x).filter(f => !out.includes(f.id));
    if (st?.g === 'pull') {
      const rem = this.above(j).filter(x => !out.includes(x)); if (!rem.length) return [{ id: j, kind: 'pull', tool: 'pliers', dir: by[j].nrm, main: 1 }]; let top = rem.filter(x => this.cov[x].every(c => out.includes(c))); if (!top.length) top = rem;
      return top.flatMap(x => { const f = open(x); return f.length ? f.map(q => ({ id: q.id, kind: 'unfix', tool: FIXTOOL[q.fix][0], dir: q.dir })) : [{ id: x, kind: 'pull', tool: 'pliers', dir: by[x].nrm }]; });
    }
    if (st?.g === 'put') return [{ id: j, kind: 'put', tool: null, dir: by[j].nrm, main: 1 }]; if (st) return [{ id: j, kind: 'gest', g: st.g, tool: st.tool ?? null, dir: by[j].nrm, main: 1 }];
    const gone = out.filter(x => !by[x].fix), low = gone.filter(x => !gone.some(y => this.cov[y].includes(x))), put = (low.length ? low : gone).map(x => ({ id: x, kind: 'put', tool: null, dir: by[x].nrm })); if (put.length) return put;
    return out.map(x => ({ id: x, kind: 'fix', tool: FIXTOOL[by[x].fix][1], dir: by[x].dir }));
  }
  trial() { // próba: energia idzie po kolei od źródła, aż trafi na usterkę
    const pr = this.pr; if (this.s !== 'repair' || pr.job || this.tr || this.busy) return; const ok = new Set(), seq = []; let stop = null;
    for (const p of this.order) { if (![].concat(p.from ?? []).every(s => ok.has(s))) continue; if (this.fault(p.id)) { stop = p.id; break; } ok.add(p.id); seq.push(p.id); }
    this.focus = null; this.uz = 1; this.turn(...this.def.open); this.unmark(); this.tr = { t: 0, seq, stop, i: -1, th: 0, on: new Map(), end: 0 }; snd.fx.pick(); this.cb.ui();
  }
  trialTick(dt) {
    const r = this.tr, pr = this.pr, gap = Math.max(.15, .4 - r.seq.length * .018), n = Math.floor((r.t += dt) / gap) - 1; if (!r.back) r.th += dt * 1.5 * Math.min(1, r.t);
    while (r.i < Math.min(n, r.seq.length - 1)) { const id = r.seq[++r.i]; r.on.set(id, r.t); this.flashPart(id, this.hi, .5); snd.tone(330 * 2 ** (r.i / 9), 0, .22, .1, 'triangle'); snd.hiss(2600 + r.i * 200, 0, .02, .25, 6); snd.haptic(6); }
    if (n >= r.seq.length && !r.end) { r.end = r.t; if (r.stop) { snd.fx.no(); snd.tone(120, .05, .4, .16, 'sawtooth', 70); snd.haptic([30, 40, 30]); this.flashPart(r.stop, this.bad, 1.3); pr.ok = r.seq; pr.sus = r.stop; this.cb.save(); } else { pr.ok = r.seq; pr.sus = null; this.whole = true; snd.play(this.def.sound); } }
    const osc = this.def.rock ? Math.sin(r.th * .9) * .95 : r.th; for (const [id, t0] of r.on) this.drive(this.m.parts[id], osc, r.back ?? Math.min(1, (r.t - t0) / .3), r.th); if (r.stop && r.end && !r.back) { const p = this.m.parts[r.stop], e = Math.exp(-(r.t - r.end) * 3); p.g.position.copy(p.home); p.g.position.x += Math.sin(r.t * 70) * .018 * e; p.g.position.y += Math.cos(r.t * 57) * .012 * e; }
    if (r.end && r.t - r.end > (r.stop ? 1.15 : 3)) { if (r.back == null) r.back = 1; r.back = Math.max(0, r.back - dt * 3.5); if (!r.back) { for (const id of r.on.keys()) this.rest(this.m.parts[id]); if (r.stop) this.rest(this.m.parts[r.stop]); this.tr = null; if (r.stop) { this.focus = r.stop; this.refresh(); this.cb.found(r.stop); } else { this.tasksDone = 1; this.next(this.repairScore()); if (this.inst.scores.length) this.inst.scores.push(this.inst.scores.at(-1)); } } }
  }
  drive(p, th, k = 1, raw = th) { // ustawia część w chwili th; k – stopień rozpędzenia
    const d = p.def; p.g.quaternion.copy(p.homeQ); p.g.position.copy(p.home); const q = new T.Quaternion(), lin = this.def.rock ? th : .5 - .5 * Math.cos(raw * 3); if (d.spin) p.g.quaternion.multiply(q.setFromAxisAngle(AXIS[d.spin.axis], d.spin.rate * (d.sway ? lin : th) * k)); // sway: koło chodzi razem z listwą, orbit: część wisi na czopie koła
    if (d.orbit) { const [w, a, r] = d.orbit, b = a + this.m.t.byId[w].spin.rate * th * k; p.g.position.add(V(r * (Math.cos(b) - Math.cos(a)), r * (Math.sin(b) - Math.sin(a)), 0).applyQuaternion(p.homeQ)); } if (d.swing) p.g.quaternion.multiply(q.setFromAxisAngle(AXIS[d.swing.axis], d.swing.amp * k * Math.sin(raw * d.swing.f)));
    if (d.dip) p.g.rotateZ(d.dip * k * lin);
    if (d.slide) p.g.position.add(V(...d.slide).multiplyScalar(lin * k).applyQuaternion(p.homeQ)); if (d.squash) p.g.scale.setComponent('xyz'.indexOf(d.squash), 1 - .12 * k * (.5 - .5 * Math.cos(raw * 3))); if (d.wire) return; if (['board', 'chip', 'coil', 'plug', 'wires', 'pipe', 'comb'].includes(d.kind) && !d.slide) p.g.scale.multiplyScalar(1 / p.g.scale.x * (1 + .025 * k * (.5 + .5 * Math.sin(raw * 9))));
  }
  flashPart(id, mat, d) { const p = this.m.parts[id]; for (const m of p.meshes) { const k = new T.Mesh(m.geometry, mat.clone()); k.renderOrder = 5; p.g.add(k); this.flashes.push({ k, t: d, d, o: .75 }); } }
  mechAt(x, y) { const s = this.pr.sus; if (s && !this.pr.job) { const [u, v] = this.scr(s); if (Math.hypot(u - x, v - y) < Math.max(40, this.radius(this.m.parts[s]) * .9)) return this.m.t.byId[s]; } const h = this.pick(x, y); let id = h?.object.userData.part.id, d = id && this.m.t.byId[id]; if (d?.wire) d = this.m.t.byId[d.wire.of]; if (d?.fix) d = this.m.t.byId[d.of]; if (d?.does) return d; let b = null, bd = 48; for (const p of this.order) { if (!this.m.parts[p.id].g.visible) continue; const [u, v] = this.scr(p.id), q = Math.hypot(u - x, v - y); if (q < bd) { bd = q; b = p; } } return b; }
  look(d) { // lupa
    const pr = this.pr; if (pr.job) return this.cb.info(d, d.id === pr.job ? this.fault(d.id) : null); const f = this.fault(d.id); snd.fx.pick(); if (!f) { this.focus = d.kind ? d.id : null; this.flashPart(d.id, this.ghost, .7); return this.cb.info(d, null); }
    pr.known.push(d.id); pr.job = d.id; pr.step = 0; pr.sus = null; this.focus = d.id; snd.tone(520, 0, .14, .1, 'triangle'); snd.tone(390, .13, .2, .1, 'triangle'); this.cb.save(); this.cb.info(d, f); this.refresh();
  }
  stepDone(q) { const pr = this.pr; this.help = 0; if (q != null) pr.q.push(clamp(q, .5, 1)); pr.step++; this.gest = null; this.act = null; snd.toolStop(); this.flashPart(pr.job, this.ghost, .5); this.cb.save(); this.refresh(); }
  jobDone() { const pr = this.pr, id = pr.job; pr.fixed.push(id); pr.job = null; pr.step = 0; pr.sus = null; const w = this.world(id); w.z += .3; this.fxp.burst(9, 4, w, 1.1, { size: .3, life: .7, color: '#fff1d2' }); snd.fx.part(pr.fixed.length * 2); snd.haptic([15, 30, 15]); this.cb.save(); this.after(.55, () => { if (!pr.job) this.focus = null; }); this.cb.fixed(id, pr.fixed.length === this.inst.faults.length); }
  repairScore() { const { q, wrong } = this.pr; return clamp((q.length ? q.reduce((a, b) => a + b, 0) / q.length : 1) - .04 * wrong, .6, 1); }

  refresh(first) {
    this.unmark(); const s = this.s, pr = this.pr, P = this.m.parts; let L = this.tasks();
    if (s === 'repair') { if (pr.job && !L.length) { this.jobDone(); L = []; } this.tasksDone = (pr.fixed.length + (pr.job ? pr.step / (this.steps().length + 1) : 0)) / this.inst.faults.length; } else { const a = this.pcs.filter(p => !p.base), fx = a.flatMap(p => p.c.fix), done = s === 'open' ? a.filter(p => p.st !== 'on').length + fx.filter(i => P[i].out).length : a.filter(p => p.st === 'on').length + fx.filter(i => !P[i].out).length; this.tasksDone = done / (a.length + fx.length); this.screws(); }
    this.list = L; if (!L.length && s !== 'repair') { this.tasksDone = 1; this.cb.ui(); if (first) this.after(.3, () => this.next()); else this.next(); return; }
    for (const t of L) { if (t.kind === 'gest') continue; for (const id of t.pc ? t.pc.c.ids : [t.id]) for (const m of P[id].meshes) { const k = new T.Mesh(m.geometry, ['put', 'fix', 'lay'].includes(t.kind) ? t.kind === 'lay' ? this.lay2 : this.ghost : this.hi); k.matrixAutoUpdate = false; const g = new T.Group(); g.position.copy(P[id].home); g.quaternion.copy(t.kind === 'pull' ? P[id].g.quaternion : P[id].homeQ); if (P[t.id].def.fix) g.scale.setScalar(P[t.id].def.s); g.add(k); g.userData.id = t.id; this.m.inner.add(g); this.marks.push(g); k.renderOrder = 4; } }
    // Obrót sam z siebie tylko wtedy, gdy z tej strony nie ma już nic do zrobienia. „Pokaż” obraca kolejno do każdego miejsca.
    if (s !== 'repair') {
      const D = L.filter(t => t.dir), Q = this.targetQ(), sees = t => V(...t.dir).normalize().applyQuaternion(Q).z > .5, fixed = D.filter(t => !t.pc); let d = null;
      if (first === 'next') { const U = D.map(t => V(...t.dir).normalize()).filter((v, i, a) => a.findIndex(w => w.dot(v) > .8) === i); d = U.length ? U[this.look1 = ((this.look1 ?? -1) + 1) % U.length] : null; } else if (first || !D.some(sees)) { d = V(); for (const t of fixed.length ? fixed : D) d.add(V(...t.dir).normalize()); if (d.length() < .35 && D[0]) d.set(...(fixed[0] ?? D[0]).dir); }
      if (d && d.length() > .1) { d.normalize(); const [y, p] = this.dirView(d), o = this.def.open, up = Math.abs(d.y) > .8; this.turn(up ? o[0] : y + .18, up ? Math.sign(d.y) * Math.max(.75, Math.min(1.05, Math.abs(o[1]))) : p + .16); }
    }
    else if (L.length) { this.focus = L[0].main ? pr.job : L.length === 1 ? L[0].id : L[0].kind === 'put' ? pr.job : null; }
    this.need = s === 'repair' && !pr.job ? ['lens'] : [...new Set(L.map(t => t.tool).filter(Boolean))]; this.tray(); this.arm(); this.cb.ui();
  }
  unmark() { for (const g of this.marks) g.removeFromParent(); this.marks = []; this.list = []; this.need = []; this.trayIds = null; }
  // Tacka: przy wymianie trzy rozmiary tej samej części, przy składaniu to, co wcześniej zdjęte
  tray() { const L = this.list.filter(t => t.kind === 'put'); if (!L.length) { this.trayIds = null; return; } const id = L[0].id; if (!L[0].main) { this.trayIds = L.map(t => ({ key: t.id, id: t.id, s: 1, label: this.partName(t.id) })); return; } const seed = this.inst.seed + id.length, o = [{ key: id + 'a', id, s: 1, label: 'Nowa' }, { key: id + 'b', id, s: .74, label: 'Nowa' }, { key: id + 'c', id, s: 1.27, label: 'Nowa' }].slice(0, this.inst.tutorial ? 2 : 3); this.trayIds = o.map((x, i) => [x, (seed * (i + 3) * 7) % 11]).sort((a, b) => a[1] - b[1]).map((x, i) => ({ ...x[0], label: 'ABC'[i] })); }
  shot(e) { this.shots ??= new Map(); const k = this.inst.id + e.key; if (!this.shots.has(k)) this.shots.set(k, partShot(this.m, e.id, 150, this.list.find(t => t.id === e.id)?.main ? e.s / 1.27 : e.s)); return this.shots.get(k); }
  partName(id) { return this.m.parts[id].def.name ?? 'Część'; }

  /* ---- gest naprawy ---- */
  arm() { const t = this.list?.find(q => q.kind === 'gest'); if (!t || (t.tool && t.tool !== this.tool)) { if (this.gest) { this.gest = null; this.cb.panel(null); } return; } if (this.gest?.id === t.id && this.gest.kind === t.g) return; this.gest = GESTURE[t.g](this.ctx(t)); this.gest.id = t.id; this.gest.kind = t.g; if (this.gest.panel) this.cb.panel(this.gest, q => { this.heal(this.m.parts[t.id]); this.stepDone(q); }); }
  ctx(t) {
    const ws = this, p = this.m.parts[t.id], d = p.def, W = () => { const w = ws.world(t.id); w.z += .22; return w; }, at = (c, k = .3) => ws.point(c[0], c[1], ws.world(t.id).z + k), R = Math.random;
    return {
      get c() { return ws.scr(t.id); }, get R() { return ws.radius(p); }, get w() { return view.w; }, get top() { return ws.inset[0]; }, get bot() { return view.h - ws.inset[1]; }, lv: this.levels.polish + (this.levels.vise ? 1 : 0), rep: this.levels.repair, rnd: R,
      done: q => { ws.gest = null; ws.list = []; ws.after(.12, () => ws.stepDone(q)); }, get help() { return ws.help > 0; }, bad: () => { snd.fx.no(); snd.haptic(30); }, say: () => { snd.tone(150, 0, .12, .09, 'triangle'); snd.haptic(12); }, heal: () => ws.heal(p), bend: k => { p.bend = k; ws.rest(p); }, turn: a => { p.turn += a; ws.rest(p); }, wag: v => { ws.wagv = v; }, swing: () => { ws.swing = { id: t.id, t: 0 }; ws.fxp.burst(5, 2, W(), 1.2, { size: .07, life: .3, g: 4, color: '#3a393d' }); },
      drip: () => R() < .5 && ws.fxp.add(0, W(), { v: [(R() - .5) * .5, -.2, .1], g: 2, life: .5, size: .07, color: '#a87412' }), smoke: c => ws.fxp.add(0, at(c), { v: [(R() - .5) * .2, .5, .1], life: .9, size: .16, color: '#77747a', a: .4, grow: 1.6 }), steam: k => ws.fxp.add(0, W(), { v: [(R() - .3) * 1.6, .9 + R(), .2], life: .7, size: .14 + .1 * k, color: '#8d959b', a: .5, grow: 2 }), puff: c => ws.fxp.add(0, at(c), { v: [(R() - .5) * 1.6, (R() - .5) * 1.6, 0], life: .35, size: .1, color: '#9aa0a6', a: .35, grow: 2 }),
      joints: () => { const l = d.joints ?? [[-.7, -.3], [-.25, .25], [.2, -.2], [.65, .35]].map(([a, b]) => { const r = d.discs ? Math.max(...d.discs.map(q => q.r)) : d.R ?? .3; return [a * r, b * r, .1]; }); const q = l.map(v => ws.screen(V(...v).applyQuaternion(p.homeQ).add(p.home).applyMatrix4(ws.m.inner.matrixWorld)).slice(0, 2)), c = [0, 1].map(i => q.reduce((a, b) => a + b[i], 0) / q.length), e = Math.max(...q.map(b => Math.hypot(b[0] - c[0], b[1] - c[1]))), k = Math.max(1, 58 / Math.max(6, e)); return q.map(b => [c[0] + (b[0] - c[0]) * k, c[1] + (b[1] - c[1]) * k]); },
      wires: () => ws.wiresOf(t.id).map(w => ({ c: w.def.wire.c, a: () => ws.screen(w.home.clone().applyMatrix4(ws.m.inner.matrixWorld)), b: () => ws.screen(V(...w.def.wire.b).applyMatrix4(ws.m.inner.matrixWorld)), show: () => { w.g.visible = true; } })),
    };
  }

  /* ---- widok ---- */
  turn(y, p) { const T2 = Math.PI * 2; y = y + Math.round((this.ty - y) / T2) * T2; this.ty = y; this.tp = clamp(p, -1.4, 1.4); }
  dirView(d) { return [-Math.atan2(d.x, d.z), Math.atan2(d.y, Math.hypot(d.x, d.z))]; }
  targetQ() { return new T.Quaternion().setFromEuler(new T.Euler(this.tp, this.ty, 0, 'XYZ')); }
  show() { // „Pokaż”: na chwilę włącza podpowiedzi i obraca do miejsca, które zostało do zrobienia
    this.help = 6; if (this.sp) return this.cb.ui(); this.uz = 1; this.need = this.s === 'parts' && this.held ? [...new Set(this.todo(this.held).slice(0, 1).map(o => o === 'rust' && this.held.id === this.deep ? 'bath' : o))] : this.need; if (this.s === 'parts' && !this.surf) this.flash = 1.8; else if (this.surf) {
      const best = [0, null], n = V(), dirs = []; for (let y = 0; y < 8; y++) for (const p of [-.8, .1, .85]) dirs.push(V(Math.sin(y * .785) * Math.cos(p), Math.sin(p), Math.cos(y * .785) * Math.cos(p))); const sum = dirs.map(() => 0);
      for (const s of this.stats) { if (s.done) continue; const w = this.m.area(s.m), q = s.m.geometry.attributes.normal, nm = new T.Matrix3().getNormalMatrix(new T.Matrix4().multiplyMatrices(this.held.g.matrixWorld.clone().invert(), s.m.matrixWorld)); for (let k = 0; k < s.on.length; k += 2) if (s.on[k] === 1) { n.fromBufferAttribute(q, k).applyMatrix3(nm).normalize(); dirs.forEach((d, i) => { const c = n.dot(d); if (c > .35) sum[i] += w[k] * c; }); } }
      sum.forEach((v, i) => { if (v > best[0]) { best[0] = v; best[1] = dirs[i]; } }); if (best[1]) this.turn(...this.dirView(best[1])); this.flash = 1.8;
    } else if (this.s === 'repair') { this.turn(...this.def.open); this.flash = 1.8; if (this.pr.job) this.refresh(); else if (this.pr.sus) this.focus = this.pr.sus; } else if (this.s) { this.refresh('next'); this.flash = 1.8; }
    this.cb.ui();
  }
  fit(dt = 0) {
    const [top, b0] = this.inset, zone = b0 + this.zoneH(), kb = this.zb == null ? 1 : 1 - Math.exp(-dt * 6), bot = this.zb = (this.zb ?? 0) + (zone - (this.zb ?? 0)) * kb, w = view.w, h = view.h, fw = w - 16, fh = Math.max(150, h - top - zone), k = Math.tan(this.cam.fov / 2 * Math.PI / 180) * Math.min(fw, fh) / h, R = (this.m?.t.radius ?? 2.4) * .91; this.distTo = R / Math.sin(Math.atan(k)); this.dist = kb === 1 ? this.distTo : this.dist + (this.distTo - this.dist) * kb; this.cam.aspect = w / h; this.cam.setViewOffset(w, h, 0, (bot - top) / 2, w, h); this.cam.updateProjectionMatrix();
    // W naprawie kamera podjeżdża do mechanizmu, a potem do części
    let z = 1, c = null; const M = this.m?.t.mech; if (this.mode === 'work' && this.s === 'repair' && M && !this.busy) { const px = r => r / R * Math.min(fw, fh) / 2; if (this.focus && this.m.parts[this.focus]) { const p = this.m.parts[this.focus]; z = clamp(Math.min(fw, fh) * .23 / px(this.size(p)), 1.1, 2.8); c = this.world(this.focus); } else { z = clamp(Math.min(fw, fh) * .47 / px(M.R), 1, 2.2); c = V(...M.o).applyMatrix4(this.m.inner.matrixWorld); } }
    this.fz = z; this.to = c; if (this.pcs && this.lay) this.arrange();
  }
  size(p) { const d = p.def; return d.discs ? Math.max(...d.discs.map(q => q.r)) : d.R ?? p.meshes[0]?.geometry.boundingSphere.radius ?? .3; }
  radius(p) { const u = 2 * Math.tan(this.cam.fov / 2 * Math.PI / 180) * (this.dist / this.zoom - this.world(p.id).z) / view.h; return clamp(this.size(p) / u, 32, 120); }
  snap() { this.framing?.(0); this.yaw = this.ty; this.pitch = this.tp; this.zb = null; for (const p of this.pcs ?? []) p.t = 1; this.fit(); this.zoom = this.fz * this.uz; this.pan.copy(this.to ?? V()); }
  setTool(id) { this.tool = id; this.hand.clear(); this.handAt = null; if (id) { const g = tool3d(id, toolLevel(id, this.levels), true); this.hand.add(g); g.position.set(0, 0, 0); g.rotation.set(0, 0, 0); g.scale.setScalar(1); } if (this.m && this.mode === 'work' && !this.busy) this.s === 'parts' ? this.arm2() : this.arm(); }
  speed() { return [1, .72, .48, .28][this.levels.repair] * (this.levels.vise ? .8 : 1); }

  /* ---- dotyk ---- */
  ndc(x, y) { return new T.Vector2(x / view.w * 2 - 1, 1 - y / view.h * 2); }
  point(x, y, z) { const n = this.ndc(x, y), d = V(n.x, n.y, .5).unproject(this.cam).sub(this.cam.position).normalize(); return this.cam.position.clone().addScaledVector(d, (this.cam.position.z - z) / -d.z); }
  pick(x, y) { this.ray.setFromCamera(this.ndc(x, y), this.cam); const l = (this.s === 'parts' && this.held ? this.held.meshes : this.s === 'repair' ? this.body.meshes.concat(this.m.meshes.filter(m => !m.userData.part.loose)) : this.m.meshes).filter(m => m.userData.part.g.visible && !(m.userData.mat === 'glass' && (!this.surf || this.stats?.find(s => s.m === m)?.done))); const h = this.ray.intersectObjects(l, false)[0]; if (h) { h.n = h.face.normal.clone().transformDirection(h.object.matrixWorld); if (h.n.dot(this.ray.ray.direction) > 0) h.n.negate(); } return h; }
  screen(p) { const v = p.clone().project(this.cam); return [(v.x + 1) / 2 * view.w, (1 - v.y) / 2 * view.h, v.z]; }
  world(id) { const p = this.m.parts[id], d = p.def; let b; if (d.fix) b = V(0, .03 * d.s, 0); else if (d.discs) b = V(0, 0, (Math.max(...d.discs.map(q => q.l)) + .5) * .09); else if (d.kind) b = V(0, 0, .04); else b = p.meshes[0].geometry.boundingSphere.center.clone(); return b.applyQuaternion(p.homeQ).add(p.home).applyMatrix4(this.m.inner.matrixWorld); }
  scr(id) { return this.screen(this.world(id)).slice(0, 2); }
  near(x, y, kinds, r = 46) { let best = null, bd = r; for (const t of this.list) { if (!kinds.includes(t.kind)) continue; const [sx, sy] = this.screen(this.world(t.id)), d = Math.hypot(sx - x, sy - y); if (t.dir && V(...t.dir).normalize().applyQuaternion(this.m.root.quaternion).z < .05) continue; if (d < bd) { bd = d; best = t; } } return best; }
  down(e) {
    this.idle = 0; this.ptr.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (this.ptr.size === 2) { this.cancel(); this.act = { k: 'pinch' }; this.pinch = this.gap(); return; } if (this.ptr.size > 1) return;
    const x = e.clientX, y = e.clientY, orbit = { k: 'orbit', x, y, d: 0 }; if (this.sp && !this.busy) { this.act = this.sp.down(x, y) ? { k: 'sp', x, y } : orbit; return; } if (this.mode !== 'work' || this.busy || this.tr) { this.act = orbit; return; }
    if (this.s === 'parts') {
      let h = this.held && this.pick(x, y); if (this.held) for (const [dx, dy] of [[14, 0], [-14, 0], [0, 14], [0, -14]]) h ??= this.pick(x + dx, y + dy);
      this.act = { ...orbit, tap: h || this.inHeld(x, y) ? null : 1 }; if (!h || !this.tool) return; if (!this.surf) { if (this.todo(this.held).length) this.wrongTool(); return; } const L = LEVELS[this.levels[this.op] ?? 0]; this.handAt = { p: h.point, n: h.n };
      if (this.op === 'wash') { this.act = { k: 'brush', x, y, px: x, py: y, last: null, v: 0 }; snd.toolStart('wash'); this.stroke(x, y); }
      if (this.op === 'strip' || this.op === 'paint') { this.act = { k: 'jet', x, y, px: x, py: y }; snd.toolStart(this.op === 'strip' ? 'air' : 'paint'); }
      if (this.op === 'rust') { this.act = { k: 'none' }; if (this.waves.length < 6) { this.wave(h.point, .95 * L.size, .75 * L.power); snd.fx.oil(); snd.haptic(8); this.swing = { P: h.point.clone(), t: 0 }; } }
      return;
    }
    if (this.s === 'open' || this.s === 'close') return this.downTable(x, y, orbit);
    if (this.gest?.down(x, y)) { this.act = { k: 'gest', x, y }; return; }
    let h = this.pick(x, y); const mine = q => h && (q.id === h.object.userData.part.id), t = this.near(x, y, ['unfix', 'fix'], 42) ?? this.list.find(q => q.kind === 'pull' && mine(q)) ?? this.near(x, y, ['pull', 'gest'], 62);
    if (!t || t.kind === 'gest') { this.act = orbit; if (t && t.tool && this.tool !== t.tool && this.tool !== 'lens') return this.wrongTool([t.tool]); return; }
    if (this.tool !== t.tool) { this.act = orbit; if (this.tool === 'lens') return; return this.wrongTool([t.tool]); } this.begin(t, x, y);
  }
  begin(t, x, y) {
    const p = this.m.parts[t.id], f = p.def.fix;
    if (f && t.tool !== 'hammer' && !(f === 'peg')) { this.act = { k: 'turn', t, x, y, mx: x, my: y, p: 0, nut: f === 'nut', dir: 0, run: 0, ang: null }; if (t.kind === 'fix') p.g.visible = true; snd.toolStart(t.tool === 'screw' && this.levels.repair >= 2 ? 'power' : 'screw'); return; }
    if (t.kind === 'pull' || t.kind === 'unfix') { this.act = { k: 'pull', t, x, y, max: f ? 36 : 66 }; snd.fx.tap(); return; }
    this.act = { k: 'none' }; this.swing = { id: t.id, t: 0 }; const h = this.hits ??= {}; h[t.id] = (h[t.id] ?? 0) + (this.levels.repair >= 2 ? 2 : 1); snd.fx.hammer(); snd.haptic(18); const w = this.world(t.id); w.z += .2; this.fxp.burst(5, 2, w, 1.4, { size: .08, life: .3, g: 4, color: '#3a393d' });
    p.g.visible = true; p.g.position.copy(p.home).addScaledVector(V(...p.def.dir).normalize(), .24 * Math.max(0, 1 - h[t.id] / 3)); if (h[t.id] >= 3) { delete h[t.id]; this.fixIn(t.id); }
  }
  wrongTool() { snd.fx.no(); snd.haptic(20); this.cb.wrong(); }
  gap() { const [a, b] = [...this.ptr.values()]; return { d: Math.hypot(a.x - b.x, a.y - b.y), x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }; }
  orbit(dx, dy) { const k = 1 / Math.sqrt(this.zoom); this.ty += dx * .0095 * k; this.tp = clamp(this.tp + dy * .0085 * k, -1.4, 1.4); }
  move(e) {
    const q = this.ptr.get(e.pointerId); if (!q) return; const x = e.clientX, y = e.clientY, dx = x - q.x, dy = y - q.y; q.x = x; q.y = y; this.idle = 0; const a = this.act; if (!a) return;
    if (a.k === 'pinch') { if (this.ptr.size < 2) return; const g = this.gap(), o = this.pinch; this.uz = clamp(this.uz * g.d / Math.max(20, o.d), .7, 2.4); this.orbit(g.x - o.x, g.y - o.y); this.pinch = g; }
    else if (a.k === 'orbit') { a.d += Math.hypot(dx, dy); if (a.d > 6) this.orbit(dx, dy); } else if (a.k === 'sp') { this.sp?.move(x, y); this.cb.tip?.(); } else if (a.k === 'gest') { a.x = x; a.y = y; this.gest?.move(x, y); } else if (a.k === 'brush' || a.k === 'jet') { a.x = x; a.y = y; } else if (a.k === 'grab') { a.d += Math.hypot(dx, dy); if (a.d > 12) this.act = { k: 'orbit', x, y, d: a.d }; } else if (a.k === 'lift') { a.d += Math.hypot(dx, dy); if (a.d > 10) { if (!a.pc.drag) snd.fx.pick(); a.pc.drag = this.point(x, y - 46, 1.2); } }
    else if (a.k === 'turn') {
      a.mx = x; a.my = y; if (a.nut) { const v = Math.abs(dx) > Math.abs(dy) ? dx : dy; if (v) { if (Math.sign(v) !== a.dir) { a.dir = Math.sign(v); a.run = 0; } const r0 = a.run; a.run += Math.abs(v); this.wagv = clamp((x - a.x) / 60, -1, 1); if (a.run > 30 && r0 <= 30) { a.p += .26 / Math.sqrt(this.speed()); snd.hiss(1500, 0, .05, .4, 5); snd.haptic(8); } } return; }
      const c = this.scr(a.t.id), r = Math.hypot(x - c[0], y - c[1]), b = Math.atan2(y - c[1], x - c[0]); if (r > 8 && a.ang != null) a.p += Math.abs(Math.atan2(Math.sin(b - a.ang), Math.cos(b - a.ang))) / 11; a.ang = r > 8 ? b : null; // kółka przyspieszają wkręcanie
      if (Math.hypot(x - a.x, y - a.y) > 46) { const t = this.near(x, y, [a.t.kind], 34); if (t && t.id !== a.t.id && t.tool === a.t.tool) { this.cancel(); this.begin(t, x, y); } }
    } else if (a.k === 'pull') { const d = Math.hypot(x - a.x, y - a.y), p = this.m.parts[a.t.id]; this.drag(p, (x - a.x) * .5, (y - a.y) * .5, .7); if (d > a.max) { this.act = { k: 'none' }; if (a.t.kind === 'unfix') { p.out = true; this.pr.out.push(a.t.id); snd.fx.pop(); snd.haptic(10); this.fly(p); this.cb.save(); this.refresh(); } else this.takeOut(a.t); } }
    else if (a.k === 'carry') { a.x = x; a.y = y; }
  }
  drag(p, dx, dy, k = 1) { const u = 2 * Math.tan(this.cam.fov / 2 * Math.PI / 180) * this.dist / this.zoom / view.h, v = V(dx * u, -dy * u, .3 * k).applyQuaternion(this.m.root.quaternion.clone().invert()); p.g.position.copy(p.home).add(v); }
  up(e) {
    this.ptr.delete(e.pointerId); const a = this.act; if (a?.k === 'pinch') { this.act = this.ptr.size < 1 ? null : { k: 'none' }; return; } if (this.ptr.size) return;
    if (a?.k === 'sp') this.sp?.up(); if (a?.k === 'gest') this.gest?.up(e.clientX, e.clientY); if (a?.k === 'orbit' && a.d < 10 && this.s === 'repair' && this.mode === 'work' && !this.busy && !this.tr) { const d = this.mechAt(a.x, a.y); if (d) { if (this.tool === 'lens') this.look(d); else if (!this.pr.job && !this.tool) this.wrongTool(['lens']); } }
    if (a?.k === 'pull') { const p = this.m.parts[a.t.id], s = p.g.position.clone(); this.anim(.18, t => p.g.position.lerpVectors(s, p.home, t)); } if (a?.k === 'grab') { this.act = null; return this.tapPiece(a); } if (a?.k === 'lift') { const pc = a.pc, far = pc.drag && e.clientY > view.h - this.inset[1] - this.zoneH() * .8; this.act = null; if (pc.drag) { pc.from = { p: pc.g.position.clone(), q: pc.g.quaternion.clone(), s: pc.g.scale.x }; pc.t = 0; pc.drag = null; } if (!far || a.d <= 10) this.tapPiece(a); return; }
    if (a?.k === 'orbit' && a.tap && a.d < 10 && this.s === 'parts' && this.mode === 'work' && !this.busy) { const pc = this.pieceAt(a.x, a.y); this.act = null; if (pc && pc !== this.held) return this.hold(pc); return this.lower(); }
    if (a?.k === 'carry') this.drop(e.clientX, e.clientY); else this.cancel(); this.act = null; snd.toolStop();
  }
  cancel() { const a = this.act; if (!a) return; if (a.k === 'turn') { const p = this.m.parts[a.t.id]; if (a.t.kind === 'fix') p.g.visible = false; this.rest(p); } if (a.k === 'carry') this.returnPart(); if (a.k === 'gest') { this.gest?.up(-999, -999); } if (a.k === 'sp') this.sp?.up(); this.act = null; snd.toolStop(); if (a.k === 'lift' && a.pc.drag) { a.pc.from = { p: a.pc.g.position.clone(), q: a.pc.g.quaternion.clone(), s: a.pc.g.scale.x }; a.pc.t = 0; a.pc.drag = null; } if (a.k === 'brush' || a.k === 'jet' || (a.k === 'none' && this.surf)) this.pack(); }
  fly(p, cb) { const s = p.g.position.clone(), q = p.g.quaternion.clone(), inv = this.m.root.quaternion.clone().invert(), off = p.def.fix && this.s !== 'repair' && this.room.dish.visible ? this.m.inner.worldToLocal(this.room.dish.getWorldPosition(V())).sub(s) : V(.4, -4.2, 2).applyQuaternion(inv), up = V(0, .5, .9).applyQuaternion(inv); this.anim(.5, t => { p.g.position.copy(s).addScaledVector(up, Math.sin(Math.min(1, t * 1.6) * Math.PI / 2)).addScaledVector(off, t * t); p.g.quaternion.copy(q); p.g.rotateX(t * 3); }, () => { if (p.out) p.g.visible = false; this.rest(p); cb?.(); if (this.m && p.def.fix) this.screws(); }); }
  takeOut(t) { const p = this.m.parts[t.id]; p.out = true; snd.fx.pop(); snd.haptic(15); this.fxp.burst(8, 0, this.world(t.id), .9, { size: .18, life: .5, color: '#8f8a80', a: .5 }); if (t.main) { this.fly(p, () => { this.heal(p, true); p.g.visible = !p.out; }); return this.stepDone(null); } this.pr.out.push(t.id); this.fly(p); this.cb.save(); this.refresh(); }
  fixIn(id) { const p = this.m.parts[id]; p.out = false; p.g.visible = true; this.rest(p); this.restore(id); snd.fx.tight(); snd.haptic(12); this.cb.save(); this.refresh(); }
  restore(id) { const pr = this.pr; if (this.s === 'close') pr.got.push(id); else pr.out = pr.out.filter(x => x !== id); }
  // przenoszenie części z tacki
  carry(key, x, y, pid) { const e = this.trayIds?.find(q => q.key === key); if (!e || this.act || this.busy) return; const p = this.m.parts[e.id]; this.ptr.set(pid, { x, y }); this.act = { k: 'carry', e, id: e.id, x, y, sx: x, sy: y }; this.dummy = this.m.make(p.def, this.m.inner); this.dummy.meshes.forEach(m => m.geometry.attributes.aM.array.fill(0)); this.dummy.g.scale.setScalar((p.def.fix ? p.def.s : 1) * e.s); this.act.o = this.dummy; snd.fx.pick(); }
  drop(x, y) {
    const a = this.act, tap = Math.hypot(x - a.sx, y - a.sy) < 12, t = this.list.find(q => q.id === a.id), [sx, sy] = this.scr(a.id), ok = tap || Math.min(Math.hypot(sx - x, sy - y), Math.hypot(sx - x, sy - y + 40)) < Math.max(95, this.radius(this.m.parts[a.id]));
    if (!ok) return this.returnPart(); if (a.e.s !== 1) { this.pr.wrong++; snd.fx.no(); snd.haptic(30); return this.returnPart(); } this.place(t);
  }
  returnPart() { this.dummy.g.removeFromParent(); this.dummy.meshes.forEach(m => m.geometry.dispose()); this.dummy = null; this.act = null; }
  place(t) { const id = t.id, p = this.m.parts[id], s = this.dummy.g.position.clone(); this.returnPart(); p.out = false; this.heal(p, true); p.g.visible = true; this.anim(.2, k => { if (!p.out) p.g.position.lerpVectors(s, p.home, k * k); }, () => { snd.fx.snap(); snd.haptic(20); }); if (t.main) return this.stepDone(null); this.restore(id); this.cb.save(); this.refresh(); }

  /* ---- mycie ---- */
  stroke(x, y) {
    const a = this.act; let h = this.pick(x, y); if (!h) for (const [dx, dy] of [[12, 0], [-12, 0], [0, 12], [0, -12]]) if ((h = this.pick(x + dx, y + dy))) break; if (!h) { a.last = null; return false; } const L = LEVELS[this.levels.wash], r = .62 * L.size, P = h.point; let hit = false;
    const from = a.last && a.last.distanceTo(P) < 1.1 ? a.last : P, d = from.distanceTo(P), n = Math.min(10, Math.max(1, Math.ceil(d / (r * .4)))); for (let i = 1; i <= n; i++) hit = this.dab(from.clone().lerp(P, i / n), h.n, r, .34 * L.power) || hit; a.last = P.clone(); this.handAt = { p: P, n: h.n }; if (hit) this.spray('wash', P, h.n); return hit;
  }
  spray(s, P, N) {
    const p = P.clone().addScaledVector(N, .08), f = this.fxp, R = Math.random;
    if (s === 'wash') { if (R() < .75) f.add(1, p.add(V(R() - .5, R() - .5, .1).multiplyScalar(.6)), { size: .09 + R() * .2, life: .5 + R() * .8, color: '#5d7f93', a: .85, v: [(R() - .5) * .4, .1 + R() * .3, .2] }); if (R() < .25) f.add(0, P, { size: .1, life: .5, color: '#6b5637', g: 4, v: [(R() - .5) * 1.2, .4, .5] }); }
    if (s === 'strip') { f.add(3, p, { size: .05 + R() * .1, life: .8, color: COLORS[this.inst.old].hex, g: 6, v: [(R() - .7) * 3.4, 1.2 + R() * 1.4, 1], spin: R() * 10 - 5 }); if (R() < .7) f.add(2, p, { size: .05 + R() * .05, life: .3, color: '#ffcf7a', g: 5, v: [(R() - .7) * 5, 1 + R() * 3, 1] }); if (R() < .5) f.add(0, p, { size: .3, life: .8, color: '#b7a58a', a: .22, v: [-.6, .5, .3], grow: 2 }); }
    if (s === 'rust') f.add(1, p, { size: .06 + R() * .1, life: .5, color: '#b0562a', a: .9, v: [(R() - .5) * .6, .3 + R() * .4, .2] }); if (s === 'paint') f.add(0, p.add(V((R() - .5) * .3, (R() - .5) * .3, .25)), { size: .1, life: .3, color: COLORS[this.inst.brush ?? 0].hex, a: .5, v: [0, 0, -1], grow: 1 });
  }
  // Strumień z piaskarki albo pistoletu: im wolniej prowadzony, tym więcej zdejmuje albo kryje
  jet(dt) {
    const a = this.act, L = LEVELS[this.levels[this.op] ?? 0], sand = this.op === 'strip', r = (sand ? .62 : .74) * L.size, d = Math.hypot(a.x - a.px, a.y - a.py), n = Math.min(6, Math.max(1, Math.ceil(d / 22))), x0 = a.px, y0 = a.py; let hit = false;
    for (let i = 1; i <= n; i++) { const h = this.pick(x0 + (a.x - x0) * i / n, y0 + (a.y - y0) * i / n); if (!h) continue; hit = true; this.handAt = { p: h.point, n: h.n }; const on = this.dab(h.point, h.n, r, 1 - Math.exp(-(dt * (sand ? 16 : 12) + d * .007) * L.power / n)); if (Math.random() < .8 && (on || Math.random() < .3)) this.spray(this.op, h.point, h.n); if (!this.stats) return; }
    a.px = a.x; a.py = a.y; snd.toolMove(hit ? .9 : .35);
  }
  surfTick(dt) {
    const a = this.act, before = this.left, busy = a && ['brush', 'jet'].includes(a.k) || this.waves.length;
    if (a?.k === 'brush') { const d = Math.hypot(a.x - a.px, a.y - a.py), v = Math.min(1, d / Math.max(.004, dt) / 1500); a.v += (v - a.v) * .35; snd.toolMove(a.last ? a.v : 0); if (d > 1.5) { const n = Math.min(4, Math.ceil(d / 30)), x0 = a.px, y0 = a.py; for (let i = 1; i <= n; i++) { const x = x0 + (a.x - x0) * i / n, y = y0 + (a.y - y0) * i / n; this.stroke(x, y); a.px = x; a.py = y; } } }
    if (a?.k === 'jet') this.jet(dt);
    for (const w of [...this.waves]) { w.r += w.v * dt; const P = this.held.g.localToWorld(w.P.clone()); if (w.n++ % 2 === 0) this.dab(P, null, w.r, 1); if (Math.random() < .5) this.spray('rust', P.add(V((Math.random() - .5) * w.r, (Math.random() - .5) * w.r, .2)), V(0, 0, 1)); if (w.r >= w.max) { this.waves.splice(this.waves.indexOf(w), 1); if (!this.waves.length) this.pack(); } }
    // Zakamarki: jeśli przy końcu dalsza praca nic nie daje, uznajemy część za skończoną.
    if (busy) { this.stall = before - this.left > this.total * .0008 ? 0 : (this.stall ?? 0) + dt; } if (this.left <= this.total * .1 || (this.part > .75 && this.stall > 1.6) || (this.part > .6 && this.stall > 3.2)) this.opDone(1);
  }

  /* ---- klatka ---- */
  tick(dt) {
    if (!this.m) return false; this.t += dt; this.idle += dt; if (this.help > 0 && (this.help -= dt) <= 0) this.cb.ui(); this.room.tick(dt); const m = this.m, a = this.act, grab = a?.k === 'orbit' || a?.k === 'pinch', k = 1 - Math.exp(-dt * (grab ? 24 : 8));
    this.yaw += (this.ty - this.yaw) * k; this.pitch += (this.tp - this.pitch) * k; if (this.pcs) this.posePieces(dt); else { pose(m.root, this.yaw, this.pitch); m.root.updateMatrixWorld(true); } this.fit(dt); const kz = 1 - Math.exp(-dt * 6); this.zoom += (this.fz * this.uz - this.zoom) * kz; this.pan.lerp(this.to ?? V(), kz); this.cam.position.set(this.pan.x, this.pan.y, this.dist / this.zoom + this.pan.z * (this.to ? 1 : 0)); this.cam.updateMatrixWorld(); this.fxp.mat.uniforms.px.value = view.h * view.dpr / 2;
    for (const n of [...this.anims]) { n.t += dt; n.f(Math.min(1, n.t / n.d)); if (n.t >= n.d) { const i = this.anims.indexOf(n); if (i >= 0) this.anims.splice(i, 1); n.end?.(); if (!this.m) return false; } }
    for (const [q, op] of this.fade) { let max = 0; const { a: g, st, o, inv } = this.arr(q, op); if (inv && q.userData.mat !== 'paint') { this.fade.delete(q); continue; } for (let i = o; i < g.array.length; i += st) { let v = (inv ? 1 - g.array[i] : g.array[i]) * .8; if (v < .03) v = 0; g.array[i] = inv ? 1 - v : v; if (v > max) max = v; } g.needsUpdate = true; if (max <= 0) this.fade.delete(q); }
    if (this.sp && !this.busy) this.sp.tick(dt); if (!this.m) return false;
    if (this.surf && !this.busy) this.surfTick(dt);
    if (this.tr && !this.busy) this.trialTick(dt); if (this.gest && !this.busy) this.gest.tick(dt);
    if (a?.k === 'turn' && this.act === a) { const p = m.parts[a.t.id], out = a.t.kind === 'unfix'; if (!a.nut) a.p += dt / (this.speed() * .95); const q = Math.min(1, a.p), e = out ? q : 1 - q; snd.toolMove(a.nut ? 0 : .6); p.g.position.copy(p.home).addScaledVector(V(...p.def.dir).normalize(), .3 * e * p.def.s); p.g.quaternion.copy(p.homeQ); p.g.rotateY((out ? 1 : -1) * q * 14); if (a.p >= 1) { const t = a.t; this.act = { k: 'none' }; snd.toolStop(); if (out) { p.out = true; this.pr.out.push(t.id); snd.fx.pop(); snd.haptic(10); this.fly(p); this.cb.save(); this.refresh(); } else this.fixIn(t.id); if (this.ptr.size && !this.busy) { const [f] = this.ptr.values(), n = this.near(f.x, f.y, [t.kind], this.levels.repair >= 3 ? 1e4 : 42); if (n && n.tool === t.tool) this.begin(n, f.x, f.y); } } }
    if (a?.k === 'carry' && this.act === a) { const c = this.scr(a.id); this.drag(a.o, a.x - c[0], a.y - c[1] - 40); }
    for (const f of [...this.flashes]) { f.t -= dt; f.k.material.opacity = f.o * Math.max(0, f.t / f.d) * (.6 + .4 * Math.cos(f.t * 14)); if (f.t <= 0) { f.k.removeFromParent(); f.k.material.dispose(); this.flashes.splice(this.flashes.indexOf(f), 1); } }
    const pu = .5 + .5 * Math.sin(this.t * 5); const lit = this.help > 0; this.hi.opacity = lit ? .3 + .4 * pu : 0; this.ghost.opacity = lit || a?.k === 'carry' ? .5 + .25 * pu : .22; this.lay2.opacity = lit ? .3 + .2 * pu : 0; this.flash = Math.max(0, (this.flash ?? 0) - dt); const f = this.flash ? .45 * (.5 - .5 * Math.cos(this.flash * 10)) : 0; if (this.s === 'parts') { m.hint.value.set(0, 0, 0, 0); m.hintN.value = 0; if (!this.op) m.hint.value.set(f, f, f, 0); else if (this.op === 'paint') m.hintN.value = f; else m.hint.value.setComponent(CH[this.op], f); }
    if (this.mode === 'film') this.film?.tick(dt); if (!this.m) return false; if (this.mode === 'run') this.runTick(dt); if (this.mode === 'use' && this.sp) this.runTick(dt * this.sp.energy, true); this.moveHand(dt); this.fxp.tick(dt); this.sketch(); return true;
  }
  sketch() { // znaczniki kredką na wierzchu
    const o = this.pen, m = this.m; o.begin(this.t); if (this.sp && !this.busy) return this.sp.draw(o); if (this.mode !== 'work' || this.busy || this.act?.k === 'pinch') return; const r = this.tr, bob = Math.sin(this.t * 5) * 3;
    if (r && !r.back) { r.seq.slice(0, r.i + 1).forEach(id => { const age = r.t - r.on.get(id); for (const s of [].concat(m.t.byId[id].from ?? [])) { const a = this.scr(s), b = this.scr(id), k = Math.min(1, age / .22), e = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]; o.path([a, [(a[0] + e[0]) / 2, (a[1] + e[1]) / 2], e], { c: CUE.amber, w: 5, a: Math.max(.35, 1 - age * .5) }); } }); if (r.stop && r.end) { const c = this.scr(r.stop), R = this.radius(m.parts[r.stop]); o.ring(...c, R + 6, { c: CUE.red, w: 5 }); o.text('?', c[0], c[1], 54, CUE.red); } return; }
    if (this.s === 'parts') { if (this.help > 0 && !this.held) for (const p of this.pcs) if (this.todo(p).length) { const c = this.screen(p.g.position); o.ring(c[0], c[1], (this.slots[p.id]?.px ?? 30) * .9 + bob, { c: CUE.amber, w: 3 }); } return; }
    if (this.s !== 'repair') { if (this.help > 0) for (const t of this.list) { const c = t.pc && t.kind === 'lay' ? this.screen(t.pc.g?.position ?? V()) : this.scr(t.id); o.ring(c[0], c[1], (t.pc ? 34 : 22) + bob, { c: CUE.amber, w: 3 }); } return; }
    if (this.gest) { this.gest.draw(o); return; } const pr = this.pr;
    if (!pr.job) { if (pr.sus) { const c = this.scr(pr.sus), R = this.radius(m.parts[pr.sus]); o.ring(...c, R + 8 + bob, { c: CUE.red, w: 4 }); o.text('?', c[0], c[1] - R - 34 + bob, 46, CUE.red); } return; }
    if (this.help > 0) for (const t of this.list) { const c = this.scr(t.id); if (t.kind === 'gest') o.ring(...c, this.radius(m.parts[t.id]) + 6 + bob, { c: CUE.amber, w: 4 }); else if (t.kind === 'unfix' || t.kind === 'fix') o.ring(...c, 24 + bob, { c: t.kind === 'fix' ? CUE.blue : CUE.amber, w: 3.4 }); }
  }
  moveHand(dt) {
    const h = this.hand, a = this.act; h.visible = !!this.tool && this.tool !== 'bath' && this.mode === 'work' && !this.busy && !this.sp && a?.k !== 'carry' && !this.tr && !this.gest?.panel; if (!h.visible) return; const u = V(), q = new T.Quaternion(), F = this.cam.position.z; let p, fast = 26, wob = Math.sin(this.t * 2) * .04;
    p = this.point(view.w * .87, view.h - this.inset[1] - 30, Math.min(2.2, F * .2)); u.set(.35, 1, .25).normalize();
    const aim = id => { p = this.world(id); const d = this.m.parts[id].def.dir; if (d) u.copy(V(...d).normalize().applyQuaternion(this.m.root.quaternion)); else u.set(.35, .75, .7).normalize(); };
    if (a?.k === 'brush' && this.handAt) { p = this.handAt.p.clone(); u.copy(this.handAt.n).multiplyScalar(.55).add(V(.18, -.1, .62)).normalize(); fast = 60; wob = Math.sin(this.t * 40) * .03; }
    else if (a?.k === 'jet' && this.handAt) { u.set(.62, -.5, .72).normalize(); p = this.handAt.p.clone().addScaledVector(u, .85); fast = 60; wob = Math.PI + .5 + Math.sin(this.t * 70) * .015; }
    else if (a?.k === 'gest' && !this.swing) { p = this.point(a.x, a.y, this.world(this.gest?.id ?? this.focus ?? this.order[0].id).z + .25); u.set(.45, .8, .5).normalize(); fast = 70; if (this.gest?.kind === 'leak') { u.set(.1, .2, 1).normalize(); aim(this.gest.id); u.set(.1, .2, 1).normalize(); wob = -(this.wagv ?? 0); } }
    else if (a?.k === 'turn') { aim(a.t.id); p.add(u.clone().multiplyScalar(.08 + .24 * (a.t.kind === 'unfix' ? a.p : 1 - a.p))); fast = 60; wob = a.nut ? -(this.wagv ?? 0) : (a.t.kind === 'unfix' ? 1 : -1) * this.t * 16; }
    else if (a?.k === 'pull') { const o = this.m.parts[a.t.id]; aim(a.t.id); p.add(o.g.position.clone().sub(o.home).applyQuaternion(this.m.root.quaternion)); u.set(.3, .5, .8).normalize(); fast = 60; }
    else if (this.swing) { const s = this.swing; if (s.id) aim(s.id); else { p = s.P.clone(); u.set(.3, .9, .3).normalize(); } }
    if (this.swing) { const s = this.swing; s.t += dt; fast = 80; if (s.id) aim(s.id); const e = Math.min(1, s.t / .26); p.add(u.clone().multiplyScalar(this.tool === 'hammer' ? .5 * Math.abs(Math.cos(e * Math.PI / 2 + .6)) : .16)); if (s.t > .4) this.swing = null; }
    const k = 1 - Math.exp(-dt * fast); this.hp ??= p.clone(); this.hu ??= u.clone(); this.hp.lerp(p, k); this.hu.lerp(u, Math.min(1, k * .8)).normalize(); h.position.copy(this.hp); q.setFromUnitVectors(UP, this.hu); h.quaternion.copy(q); h.rotateY(wob); const big = this.s === 'parts' ? .8 + .2 * (LEVELS[(this.levels ?? {})[this.tool] ?? 0].size - 1) : .74; h.scale.setScalar(big * this.m.t.radius / 2.4 / Math.max(1, this.zoom) ** .9);
  }
  /* ---- uruchomienie i porównanie ---- */
  run() { this.leaveStand(); this.mode = 'run'; this.rt = 0; this.ran = false; snd.play(this.def.sound); this.turn(this.def.view[0], this.def.view[1]); this.uz = 1; }
  use() { this.mode = 'use'; this.rt = 0; this.ran = false; this.turn(this.def.view[0], this.def.view[1]); this.uz = .8; this.setTool(null); this.sp = use(this); this.cb.ui(); }
  runTick(dt, using) {
    this.rt += dt; const t = this.rt, m = this.m; for (const id in m.parts) { const p = m.parts[id], s = p.def.spin; if (!p.g.visible) continue; if (s) p.g.rotateOnAxis(AXIS[s.axis], dt * s.rate * Math.min(1, t)); if (p.def.tick) p.g.rotation.z = -Math.floor(t * 5) / 5 * 1.2; } this.def.run?.(m.parts, t, m); if (this.def.glow || this.def.lamp) glow(m, Math.min(1, t) * (.85 + .15 * Math.sin(t * 9)));
    this.ty += dt * .12; if (Math.random() < dt * 5) this.sparkle(1); if (!using && t > 4.4 && !this.ran) { this.ran = true; this.cb.ran(); }
  }
  compare(inst) { // widok „przed i po”
    this.stop(); this.inst = inst; this.levels = {}; this.def = itemById[inst.type]; this.m = new Model(this.def, inst, 99, COLORS, true); this.scene.add(this.m.root); this.ty = this.def.view[0]; this.tp = this.def.view[1]; this.yaw = this.ty + 1.2; this.uz = this.zoom = 1; this.pan.set(0, 0, 0); if (this.def.glow || this.def.lamp) glow(this.m, .9);
    this.mode = 'compare'; this.split = .5; this.resize(); this.m2 = new Model(this.def, inst, 0, COLORS, true); this.scene.add(this.m2.root);
  }
  render() {
    if (!this.m) return; if (this.mode !== 'compare') { scenic(renderer, this.scene, this.cam, this.film ? null : this.room); this.film?.shot(); return; }
    pose(this.m2.root, this.yaw, this.pitch); const w = view.w, h = view.h, x = Math.round(w * this.split); renderer.setScissorTest(true); this.fxp.obj.visible = false;
    this.m.root.visible = false; this.m2.root.visible = true; renderer.setScissor(0, 0, x, h); scenic(renderer, this.scene, this.cam, this.room, true); this.m.root.visible = true; this.m2.root.visible = false; renderer.setScissor(x, 0, w - x, h); scenic(renderer, this.scene, this.cam, this.room, true); renderer.setScissorTest(false); this.fxp.obj.visible = true;
  }
}
Object.assign(Workshop.prototype, Object.defineProperties({}, Object.fromEntries(Object.entries(Object.getOwnPropertyDescriptors(Table)).filter(([, d]) => !d.get)))); for (const [k, d] of Object.entries(Object.getOwnPropertyDescriptors(Table))) if (d.get) Object.defineProperty(Workshop.prototype, k, d);
export const faultsOf = type => faultPool(template(itemById[type]).parts); export { faultText, STEPS };
