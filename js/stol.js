// Stół: rozkładanie rzeczy na części, odkładanie ich na blat, praca nad jedną częścią w ręku i składanie z powrotem.
// Metody dokładane do klasy Workshop. Element (pc) ma jeden z trzech stanów: 'on' – na swoim miejscu, 'table' – leży, 'held' – w ręku.
import * as T from '../vendor/three.js';
import { CH } from './kit.js';
import { pieces } from './czesci.js';
import { STAND } from './stanowiska.js';
import { N as UPT, FLAT } from './pokoj.js';
import { view } from './render.js';
import { COLORS } from './data/items.js';
import * as snd from './audio.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), clamp = (x, a, b) => Math.max(a, Math.min(b, x)), ease = t => t < .5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2, Y = V(0, 1, 0);
export const OPS = ['wash', 'strip', 'rust', 'paint'], OPTOOL = { wash: 'wash', strip: 'strip', rust: 'rust', bath: 'rust', paint: 'paint' };

export const Table = {
  /* ---- elementy ---- */
  split3() {
    const m = this.m; this.pz = pieces(this.def, m.t); this.slots = {}; this.slotKey = '';
    this.pcs = this.pz.list.map(c => ({ c, id: c.id, base: !!c.base, st: 'on', t: 1, g: c.base ? m.root : null, meshes: c.ids.flatMap(i => m.parts[i].meshes), from: null, shake: 0, drag: null, rest: this.restQ(c) })); this.pcBy = Object.fromEntries(this.pcs.map(p => [p.id, p])); this.body = this.pcBy[this.pz.base.id]; this.held = null; this.live = false; this.frame = { c: m.t.center.clone(), s: 1 }; this.Q = this.targetNow();
  },
  dropPieces() { for (const p of this.pcs ?? []) if (!p.base && p.g) p.g.removeFromParent(); this.pcs = null; this.held = null; },
  // Jak część leży na blacie: na największej ściance, zewnętrzną stroną do góry, czubkiem od siebie
  restQ(c) {
    const s = c.size, k = [0, 1, 2].sort((a, b) => s.getComponent(a) - s.getComponent(b)), flat = s.getComponent(k[0]) < s.getComponent(k[2]) * .72 && !c.base, a = V(); a.setComponent(flat ? k[0] : 1, 1); if (flat && c.dir && c.dir.dot(a) < -.2) a.negate();
    const q = new T.Quaternion().setFromUnitVectors(a, Y), up = V(0, Math.abs(a.y) > .5 ? 0 : 1, Math.abs(a.y) > .5 ? -1 : 0).applyQuaternion(q), yaw = c.base ? this.def.open[0] * (Math.abs(this.def.open[0]) > 2 ? 1 : 1) + .12 : (up.z > .3 ? Math.PI : 0) + (((c.id.charCodeAt(0) * 7 + c.id.length * 13) % 11) / 11 - .5) * .7;
    return { q: FLAT.clone().multiply(new T.Quaternion().setFromAxisAngle(Y, yaw)).multiply(q), h: s.getComponent(flat ? k[0] : 1) / 2, face: a };
  },
  detach(pc) {
    const m = this.m, g = pc.g = new T.Group(); m.root.updateMatrixWorld(true); g.position.copy(pc.c.c).applyMatrix4(m.inner.matrixWorld); g.quaternion.copy(m.root.quaternion); g.scale.setScalar(m.root.scale.x); this.scene.add(g); pc.k = 0;
    for (const id of pc.c.ids) { const p = m.parts[id]; p.loose = p.home.clone().sub(pc.c.c); g.add(p.g); this.rest(p); }
  },
  attach(pc) { for (const id of pc.c.ids) { const p = this.m.parts[id]; p.loose = null; this.m.inner.add(p.g); this.rest(p); } pc.g.removeFromParent(); pc.g = null; },
  put(pc, st, now) {
    if (pc.st === st && !now) return; if (st !== 'on' && !pc.g) this.detach(pc);
    if (pc.base) { const v = st === 'on' ? this.m.t.center : pc.c.c, d = v.clone().add(this.m.inner.position); this.m.inner.position.copy(v).negate(); pc.g.position.add(d.multiplyScalar(pc.g.scale.x).applyQuaternion(pc.g.quaternion)); }
    pc.st = st; pc.drag = null; if (pc.g) pc.from = { p: pc.g.position.clone(), q: pc.g.quaternion.clone(), s: pc.g.scale.x }; pc.t = now ? 1 : 0; if (now) { if (st === 'on' && pc.g && !pc.base) this.attach(pc); else if (pc.g) this.move1(pc, 0); }
  },
  goal(pc) {
    if (pc.drag) return { p: pc.drag, q: this.m.root.quaternion, s: this.slots[pc.id]?.s ?? .6 };
    if (pc.st === 'held') { const H = this.grip ?? { p: V(0, 0, 1.4), r: 1.8 }; return { p: H.p.clone().add(V(0, this.dip ?? 0, 0)), q: this.Q, s: Math.min(3.4, H.r / pc.c.r) }; }
    if (pc.st === 'table') { const s = this.slots[pc.id]; return s ? { p: s.p, q: pc.rest.q, s: s.s } : { p: V(0, -2, 0), q: pc.rest.q, s: .5 }; }
    if (pc.base) { const f = this.frame; return { p: this.m.t.center.clone().sub(f.c).multiplyScalar(f.s).applyQuaternion(this.Q), q: this.Q, s: f.s }; } return { p: pc.c.c.clone().applyMatrix4(this.m.inner.matrixWorld), q: this.m.root.quaternion, s: this.m.root.scale.x };
  },
  move1(pc, dt) {
    const g = pc.g; if (!g) return; if (pc.drag) { g.position.lerp(pc.drag, 1 - Math.exp(-dt * 22)); g.quaternion.slerp(this.m.root.quaternion, 1 - Math.exp(-dt * 8)); return; }
    pc.t = Math.min(1, pc.t + dt / .55); const e = ease(pc.t), G = this.goal(pc), f = pc.from; if (pc.t < 1 && f) { g.position.lerpVectors(f.p, G.p, e).addScaledVector(UPT, Math.sin(e * Math.PI) * .7); g.quaternion.slerpQuaternions(f.q, G.q, e); g.scale.setScalar(f.s + (G.s - f.s) * e); } else { g.position.copy(G.p); g.quaternion.copy(G.q); g.scale.setScalar(G.s); }
    if (pc.shake > 0) { pc.shake -= dt; g.position.x += Math.sin(pc.shake * 60) * .05 * Math.min(1, pc.shake * 4); }
    if (!pc.base) { const k = pc.st === 'on' ? 1 - e : Math.max(pc.k, e); if (k !== pc.k) { pc.k = k; for (const id of pc.c.ids) { const p = this.m.parts[id]; if (pc.c.off[id]) p.g.position.copy(p.loose).addScaledVector(pc.c.off[id], k); } } if (pc.st === 'on' && pc.t >= 1) { this.attach(pc); snd.fx.snap(); snd.haptic(12); } }
  },
  posePieces(dt) { const table = this.s !== 'repair'; for (const p of this.pcs) if (p.g && !p.base) p.g.visible = table || p.st === 'on'; this.framing(dt); this.Q = this.targetNow(); this.move1(this.body, dt); this.m.root.updateMatrixWorld(true); for (const pc of this.pcs) if (!pc.base && pc.g) { this.move1(pc, dt); pc.g?.updateMatrixWorld(true); } },
  // Kadr obejmuje to, co jest złożone, i miejsce na następną część. Dzięki temu rękojeść bez ostrza leży na środku.
  framing(dt) {
    const f = this.frame, m = this.m.t, box = new T.Box3(), add = pc => box.union(new T.Box3().setFromCenterAndSize(pc.c.c, pc.c.size)); let s = 1; const c = m.center.clone();
    if (this.mode === 'work' && (this.s === 'open' || this.s === 'close')) { for (const pc of this.pcs) if (pc.st === 'on' || this.list?.some(t => t.pc === pc)) add(pc); const r = box.getSize(V()).length() / 2; s = clamp(m.radius * .92 / r, 1, 1.9); box.getCenter(c); }
    const k = dt ? 1 - Math.exp(-dt * 4) : 1; f.c.lerp(c, k); f.s += (s - f.s) * k;
  },
  targetNow() { return new T.Quaternion().setFromEuler(new T.Euler(this.pitch, this.yaw, 0, 'XYZ')); },
  wobble(pc) { snd.fx.no(); snd.haptic(18); if (pc.g && !pc.base) { pc.shake = .35; return; } for (const id of pc.c.ids) { const p = this.m.parts[id]; this.anim(.3, t => { if (p.loose) return; p.g.position.copy(p.home); if (t < 1) p.g.position.x += Math.sin(t * 22) * .035 * (1 - t); }); } },

  /* ---- gdzie co leży: rzędy pod przedmiotem, liczone w pikselach i rzucane na blat ---- */
  get lay() { return this.mode === 'work' && ['open', 'parts', 'close'].includes(this.s); },
  zoneH() { return this.lay ? clamp((view.h - this.inset[0] - this.inset[1]) * .36, 92, 200) : 0; },
  arrange() {
    const [top, bot] = this.inset, w = view.w, h = view.h, zh = this.zoneH(), key = [top, bot, w, h, this.s].map(Math.round).join() + this.s; if (key === this.slotKey) return; this.slotKey = key;
    const cam = this.cam.clone(); cam.position.set(0, 0, this.distTo); cam.setViewOffset(w, h, 0, (bot + zh - top) / 2, w, h); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); const u = 2 * Math.tan(cam.fov / 2 * Math.PI / 180) / h, ray = (x, y) => V(x / w * 2 - 1, 1 - y / h * 2, .5).unproject(cam).sub(cam.position).normalize();
    const lay = (id, x, y, px, r, hh) => { let p = this.room.hit(cam.position, ray(x, y)), s = px * u * (cam.position.z - p.z) / r; p = this.room.hit(cam.position, ray(x, y + hh * s / (u * (cam.position.z - p.z)) * .35)); s = px * u * (cam.position.z - p.z) / r; this.slots[id] = { p: p.addScaledVector(UPT, hh * s + .02), s, px }; };
    const L = this.pcs.filter(p => !p.base).map(p => ({ id: p.id, r: p.c.r, h: p.rest.h, w: clamp(p.c.r ** .6, .62, 1.55) })).sort((a, b) => b.r - a.r); L.push({ id: '*', r: .72, h: 0, w: .8 }); const rows = L.length > 4 ? 2 : 1, R = [[], []]; if (rows === 1) R[0] = L; else { const half = L.reduce((a, b) => a + b.w, 0) / 2; let sum = 0; for (const e of L) { R[sum < half - .2 ? 0 : 1].push(e); sum += e.w; } }
    const rh = zh / rows, y0 = h - bot - zh; for (let i = 0; i < rows; i++) { const row = R[i], tot = row.reduce((a, b) => a + b.w, 0), unit = Math.min((w - 20) / tot, rh / Math.max(...row.map(e => e.w)) * 1.16), used = unit * tot; let x = (w - used) / 2; if (i) row.reverse(); for (const e of row) { const c = unit * e.w; lay(e.id, x + c / 2, y0 + rh * (i + .5), c * .47, e.r, e.h); x += c; } }
    const b = this.body.c, fh = h - top - bot - zh; lay(b.id, w / 2, top + fh * .56, Math.min(w * .44, fh * .47), b.r, this.body.rest.h); const d = this.slots['*']; if (d) { const D = this.room.dish; D.position.copy(this.room.g.worldToLocal(d.p.clone())); D.scale.setScalar(d.s); }
    const z = 1.5, k = u * (cam.position.z - z), H = h - top - bot, gy = top + H * .46, dir = ray(w / 2, gy); this.grip = { p: cam.position.clone().addScaledVector(dir, (cam.position.z - z) / -dir.z), r: Math.min(w * .45, H * .41) * k };
  },
  screws() { const l = this.m.t.parts.filter(p => p.fix && this.m.parts[p.id].out && !this.m.t.byId[p.of].in).map(p => ({ kind: p.fix, s: p.s })); this.room.dish.visible = this.mode === 'work' && ['open', 'parts', 'close'].includes(this.s); this.room.screws(l); },

  /* ---- rozbieranie i składanie ---- */
  outTasks() {
    const P = this.m.parts, o = [], s = this.s, on = id => this.pcBy[id].st === 'on', fx = pc => pc.c.fix;
    if (s === 'open') for (const pc of this.pcs) { if (pc.base || pc.st !== 'on' || [...pc.c.after].some(on)) continue; const f = fx(pc).filter(i => !P[i].out); if (f.length) for (const i of f) o.push(this.fixTask(i, 'unfix')); else o.push({ id: pc.id, pc, kind: 'lift', dir: pc.c.dir?.toArray() ?? null }); }
    if (s === 'close') for (const pc of this.pcs) { if (pc.base) continue; const under = this.pcs.filter(x => !x.base && x.c.after.has(pc.id)); if (!under.every(x => x.st === 'on' && fx(x).every(i => !P[i].out))) continue; if (pc.st !== 'on') o.push({ id: pc.id, pc, kind: 'lay', dir: pc.c.dir?.toArray() ?? null }); else for (const i of fx(pc)) if (P[i].out) o.push(this.fixTask(i, 'fix')); }
    return o;
  },
  takeOff(pc) { this.pr.off.push(pc.id); this.put(pc, 'table'); snd.fx.pop(); snd.haptic(15); this.cb.save(); this.refresh(); },
  putOn(pc) { this.pr.on.push(pc.id); this.put(pc, 'on'); snd.fx.pick(); this.cb.save(); this.refresh(); },
  // Element pod palcem. Drobne części na blacie łapie też obok nich.
  pieceAt(x, y) {
    this.ray.setFromCamera(this.ndc(x, y), this.cam); const ms = this.pcs.flatMap(p => p.meshes), h = this.ray.intersectObjects(ms.filter(m => m.userData.part.g.visible), false)[0]; if (h) return this.pcs.find(p => p.meshes.includes(h.object));
    let b = null, bd = 40; for (const p of this.pcs) if (p.st === 'table') { const [u, v] = this.screen(p.g.position), d = Math.hypot(u - x, v - y); if (d < bd) { bd = d; b = p; } } return b;
  },
  // Czy palec jest w obrysie trzymanej części. W prześwicie kosza albo obręczy nie sięga się po to, co leży za nią.
  inHeld(x, y) { const pc = this.held; if (!pc?.g) return false; let a = 1e9, b = 1e9, c = -1e9, d = -1e9; const h = pc.c.size, v = V(), o = pc.base ? pc.c.c : V(), M = pc.base ? this.m.inner.matrixWorld : pc.g.matrixWorld; for (let i = 0; i < 8; i++) { const [p, q] = this.screen(v.set(i & 1 ? .5 : -.5, i & 2 ? .5 : -.5, i & 4 ? .5 : -.5).multiply(h).add(o).applyMatrix4(M)); a = Math.min(a, p); c = Math.max(c, p); b = Math.min(b, q); d = Math.max(d, q); } return x > a && x < c && y > b && y < d; },
  downTable(x, y, orbit) { // etapy rozbierania i składania
    const pc = this.pieceAt(x, y), free = this.list.some(q => q.pc && q.pc === pc); let t = this.near(x, y, ['unfix', 'fix'], free ? 18 : 42); if (free && t?.tool !== this.tool) t = null; if (t) { if (this.tool !== t.tool) { this.act = orbit; return this.wrongTool(); } return this.begin(t, x, y); }
    this.act = pc && !pc.base ? { k: pc.st === 'on' ? 'grab' : 'lift', pc, x, y, d: 0 } : orbit;
  },
  tapPiece(a) {
    const pc = a.pc, t = this.list.find(q => q.pc === pc); if (a.k === 'grab') { if (t?.kind === 'lift') this.takeOff(pc); else if (this.s === 'open') { const f = pc.c.fix.some(i => !this.m.parts[i].out); this.wobble(pc); if (f && !['screw', 'wrench', 'pliers'].includes(this.tool)) this.cb.wrong(); } }
    else if (this.s === 'close') { if (t?.kind === 'lay') this.putOn(pc); else this.wobble(pc); }
  },

  /* ---- praca nad częściami ---- */
  rusty(pc) { return pc.meshes.some(m => { const a = m.geometry.attributes.aM.array; for (let i = 1; i < a.length; i += 4) if (a[i] > .5) return true; return false; }); },
  needs(pc) { const i = this.inst, pre = i.pre ?? {}, o = []; if (!pre.wash) o.push('wash'); if (i.strip && pc.c.paint && !pre.strip) o.push('strip'); if (pc.rust && i.rust) o.push('rust'); if (i.strip && pc.c.paint && !pre.paint) o.push('paint'); return o; },
  has(tool) { const op = OPTOOL[tool]; return this.pcs?.some(p => p.ops?.includes(op) && (op !== 'rust' || (tool === 'bath') === (p.id === this.deep))); },
  todo(pc) { const ok = this.pr.ok[pc.id] ?? {}; return pc.ops.filter(o => !ok[o]); },
  get allDone() { return this.s === 'parts' && this.pcs.every(p => !this.todo(p).length); },
  enterParts() {
    const pr = this.pr, i = this.inst; for (const pc of this.pcs) { pc.rust = this.rusty(pc); pc.ops = this.needs(pc); for (const m of pc.meshes) m.userData.was = Uint8Array.from(m.geometry.attributes.aM.array, v => v > .5 ? 1 : 0); // stan sprzed pracy
      for (const o of Object.keys(pr.ok[pc.id] ?? {})) this.wipe(pc, o); if (i.strip && !pr.ok[pc.id]?.paint && !i.pre?.paint) for (const m of pc.meshes) if (m.userData.mat === 'paint') { m.geometry.attributes.aN.array.fill(0); m.geometry.attributes.aN.needsUpdate = true; } }
    for (const k in pr.q) { const [id, o] = k.split('/'), pc = this.pcBy[id]; if (pc) this.unpack(pc, o, pr.q[k]); } const rusted = this.pcs.filter(p => p.rust); this.deep = i.rust === 'bath' ? (rusted.find(p => p.id === this.pz.deep) ?? rusted[0])?.id : null; i.brush ??= this.cb.defaultColor(); this.op = this.stats = null; this.need = []; this.list = []; this.tally(); this.cb.stage('parts'); this.cb.ui();
  },
  wipe(pc, op) { for (const m of pc.meshes) { const { a, st, o, inv } = this.arr(m, op); if (inv && m.userData.mat !== 'paint') continue; for (let k = 0; k < a.count; k++) a.array[k * st + o] = inv ? 1 : 0; a.needsUpdate = true; } },
  tally() { let a = 0, b = 0; for (const p of this.pcs) { b += p.ops.length; a += p.ops.length - this.todo(p).length; } this.tasksDone = b ? a / b : 1; this.opCount = b; },
  hold(pc) {
    if (this.held === pc) return; if (this.held) this.lower(); this.held = pc; this.put(pc, 'held'); snd.fx.pick(); snd.haptic(8); const f = pc.base ? null : pc.rest.face; if (pc.base) this.turn(...this.def.view); else { const [y, p] = this.dirView(Math.abs(f.y) > .7 ? V(.35, .75 * Math.sign(f.y), .8) : f); this.turn(y + .28, p + .18); } this.yaw = this.ty; this.pitch = this.tp; this.expose(pc); this.arm2(); this.cb.ui();
  },
  lower() { const pc = this.held; if (!pc) return; this.pack(); this.leaveStand(); this.held = null; this.dip = 0; this.op = this.stats = null; this.waves = []; this.act = null; snd.toolStop(); this.put(pc, 'table'); this.cb.ui(); },
  // Co wybrane narzędzie może zrobić z częścią w ręku: ok, done, no (nie ten sposób) albo wait (najpierw co innego)
  can(pc, tool) { const op = OPTOOL[tool]; if (!op) return 'no'; const ok = this.pr.ok[pc.id] ?? {}, has = o => pc.ops.includes(o) && !ok[o]; if (!pc.ops.includes(op)) return 'no'; if (ok[op]) return 'done'; if (op !== 'wash' && has('wash')) return 'wait'; if (op === 'paint' && has('strip')) return 'wait'; if (op === 'rust' && (tool === 'bath') !== (pc.id === this.deep)) return 'no'; return 'ok'; },
  arm2() {
    if (this.s !== 'parts') return; this.pack(); this.leaveStand(); this.op = this.stats = null; this.waves = []; this.dip = 0; const pc = this.held; if (!pc || !this.tool || this.can(pc, this.tool) !== 'ok') return; const op = this.op = OPTOOL[this.tool]; this.work = pc.meshes;
    if (op === 'paint') { const i = this.inst; i.colors ??= {}; if (i.colors[pc.id] == null) this.tintPiece(pc, i.brush); } if (this.tool === 'bath') { this.sp = STAND.bath(this); return; } this.scan(); if (!this.total || this.left <= 0) this.opDone(null);
  },
  tintPiece(pc, c) { const i = this.inst; i.colors ??= {}; for (const id of pc.c.ids) i.colors[id] = c; for (const m of pc.meshes) if (m.material.uNew) m.material.uNew.value.set(COLORS[c].hex); },
  color(c) {
    this.inst.brush = c; const pc = this.held; if (!pc?.c.paint || !this.inst.strip) return; const ok = this.pr.ok[pc.id], old = this.inst.colors?.[pc.id]; if (old === c) return; if (this.can(pc, 'paint') === 'wait') return;
    if (ok?.paint) { delete ok.paint; for (const m of pc.meshes) if (m.userData.mat === 'paint') { this.fade.delete(m); m.material.color.set(COLORS[old].hex); m.material.metalness = .05; m.material.roughness = .25; const a = m.geometry.attributes.aN; a.array.fill(0); a.needsUpdate = true; } this.tally(); this.tintPiece(pc, c); this.op = null; this.arm2(); } else this.tintPiece(pc, c); this.cb.save();
  },
  opDone(score) {
    const pc = this.held, op = this.op, pr = this.pr; if (!pc || !op) return; const ok = pr.ok[pc.id] ??= {}; ok[op] = 1; delete pr.q[pc.id + '/' + op]; if (this.stats) for (const s of this.stats) this.melt(s.m, op); if (score != null) { pr.sc.push(score); snd.fx.part(3 + pr.sc.length % 6); snd.haptic([15, 30, 15]); this.sparkle(10, pc.meshes); }
    if (op === 'wash') this.inst.hidden = null; this.leaveStand(); this.op = this.stats = null; this.waves = []; this.act = this.act && { k: 'none' }; snd.toolStop(); this.tally(); this.cb.save(); this.cb.ui(); this.help = 0;
    if (!this.todo(pc).length) this.after(.75, () => { if (this.held === pc && !this.todo(pc).length && this.op == null) { this.lower(); snd.fx.tap(); if (this.allDone) { snd.fx.stage(); this.sparkle(24); } this.cb.ui(); } }); else if (score == null) this.arm2();
  },
  partsNext() { if (!this.allDone || this.busy) return; this.lower(); const i = this.inst, q = this.pr.sc, big = this.pcs.filter(p => p.c.paint && i.colors?.[p.id] != null).sort((a, b) => b.base - a.base || b.c.r - a.c.r)[0]; if (big) i.color = i.colors[big.id]; delete i.pre; this.next(q.length ? q.reduce((a, b) => a + b, 0) / q.length : 1); },
  pack() { if (!this.op || !this.stats || this.busy || !this.held) return; this.pr.q[this.held.id + '/' + this.op] = this.held.meshes.map((m, i) => { if (this.stats[i]?.done) return '0'.repeat(m.geometry.attributes.position.count); const { a, st, o, inv } = this.arr(m, this.op); let s = ''; for (let k = 0; k < a.count; k++) { const v = a.array[k * st + o]; s += Math.round((inv ? 1 - v : v) * 9); } return s; }); this.cb.save(); },
  unpack(pc, op, q) { pc.meshes.forEach((m, i) => { const { a, st, o, inv } = this.arr(m, op), s = q?.[i]; if (!s || s.length !== a.count || (inv && m.userData.mat !== 'paint')) return; for (let k = 0; k < a.count; k++) { const v = +s[k] / 9; if (inv) a.array[k * st + o] = 1 - v; else if (a.array[k * st + o] > .5) a.array[k * st + o] = v; } a.needsUpdate = true; }); },
  arr(m, op = this.op) { const a = m.geometry.attributes; return op === 'paint' ? { a: a.aN, st: 1, o: 0, inv: true } : { a: a.aM, st: 4, o: CH[op], inv: false }; },
};
