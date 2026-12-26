// Film z renowacji: ten sam przedmiot przechodzi jeszcze raz wszystkie etapy, tym razem w kilkanaście sekund.
import * as T from '../vendor/three.js';
import { Model, CH, inner } from './kit.js';
const NAMES = { wash: 'Mycie', strip: 'Stara farba', rust: 'Rdza', bath: 'Kąpiel z prądem', open: 'Rozbieranie', repair: 'Mechanizm', close: 'Składanie', sharp: 'Ostrzenie', paint: 'Nowy lakier' };
import { itemById, COLORS } from './data/items.js';
import { canvas, view, glow } from './render.js';
import * as snd from './audio.js';
const ws0 = i => i.rust ?? '-';
const LEN = { wash: 1.5, strip: 1.2, rust: 1.4, bath: 1.6, open: 1.1, repair: 2.6, close: 1, sharp: 1, paint: 1.4 }, V = (...a) => new T.Vector3(...a), ease = k => k * k * (3 - 2 * k), W = 720, Hh = 1280;
export const canFilm = () => typeof MediaRecorder === 'function' && !!HTMLCanvasElement.prototype.captureStream;
const mime = () => ['video/mp4;codecs=avc1.42E01E,mp4a.40.2', 'video/mp4', 'video/webm;codecs=vp9,opus', 'video/webm'].find(t => MediaRecorder.isTypeSupported(t)) ?? '';

export class Film {
  constructor(ws, inst, name, end) {
    this.ws = ws; this.name = name; this.end = end; ws.stop(); ws.inst = inst; ws.levels = {}; ws.def = itemById[inst.type]; const m = ws.m = new Model(ws.def, inst, 0, COLORS); ws.scene.add(m.root); ws.mode = 'film'; ws.film = this; ws.inset = [0, 0]; ws.resize(); ws.pan.set(0, 0, 0); ws.to = null; ws.uz = ws.zoom = .86; [ws.ty, ws.tp] = ws.def.view; ws.yaw = ws.ty; ws.pitch = ws.tp;
    this.outer = m.meshes.filter(q => !inner(q.userData.part.def, m.t) && !q.userData.part.def.ghost); this.covers = Object.values(m.parts).filter(p => (p.def.cover || p.def.fix) && !inner(p.def, m.t)); this.ins = Object.values(m.parts).filter(p => inner(p.def, m.t)); this.mech = this.ins.filter(p => p.def.kind);
    const st = ['wash', inst.strip && 'strip', inst.rust, 'open', 'repair', 'close', ws.def.blade && 'sharp', inst.strip && 'paint'].filter(Boolean); this.order = st;
    this.seg = [...st.map(s => ({ s, d: LEN[s] })), { s: null, d: 3.4 }]; this.total = this.seg.reduce((a, b) => a + b.d, 0); this.i = -1; this.t = 0; this.all = 0; this.c = document.createElement('canvas'); this.c.width = W; this.c.height = Hh; this.g = this.c.getContext('2d'); this.next();
    if (canFilm()) try { const st = this.c.captureStream(30); this.aud = snd.record(); if (this.aud?.track) st.addTrack(this.aud.track); this.type = mime(); this.rec = new MediaRecorder(st, { mimeType: this.type || undefined, videoBitsPerSecond: 5e6 }); this.parts = []; this.rec.ondataavailable = e => e.data.size && this.parts.push(e.data); this.rec.onstop = () => { this.aud?.stop(); if (!this.dead) this.end(new Blob(this.parts, { type: this.rec.mimeType || this.type || 'video/webm' })); }; this.rec.start(500); } catch { this.rec = null; }
  }
  vis(open) { for (const p of this.ins) p.g.visible = open || !!p.def.peek; }
  next() {
    const m = this.ws.m; this.i++; this.t = 0; const q = this.seg[this.i]; if (!q) return this.stop(); { const L = k => this.order.indexOf(k) >= this.i; m.masks({ wash: L('wash'), strip: L('strip'), rust: L(ws0(this.ws.inst)), paint: !L('paint') && this.ws.inst.strip, polish: q.s !== null }); } for (const p of Object.values(m.parts)) { this.ws.rest(p); if (!p.def.ghost) p.g.visible = true; } const s = q.s, fly = ['repair'].includes(s); for (const p of this.covers) p.g.visible = !fly; this.vis(['open', 'repair', 'close'].includes(s)); this.done = -1;
    if (s === 'repair') this.ws.turn(...this.ws.def.open); else if (s === 'open' || s === 'close') this.ws.turn(...this.ws.def.open); else this.ws.turn(...this.ws.def.view); this.ws.uz = s === 'repair' ? 1.25 : .86; if (s === 'open' || s === 'close') snd.fx.pop(); else if (!s) { m.setStage(99); snd.play(this.ws.def.sound); } else snd.fx.stage();
  }
  tick(dt) {
    const ws = this.ws, m = ws.m, q = this.seg[this.i]; if (!q || this.over) return; this.t += dt; this.all += dt; const k = Math.min(1, this.t / q.d), s = q.s, Q = m.t.radius; ws.ty += dt * (s ? .28 : .6);
    if (s in CH || s === 'paint') { const y = m.t.center.y + Q * (1 - 2 * ease(k)), ch = CH[s]; if ((this.odd = !this.odd)) for (const o of this.outer) { if (s === 'paint' && o.userData.mat !== 'paint') continue; const P = o.userData.part.def.at[1], p = o.geometry.attributes.position, a = s === 'paint' ? o.geometry.attributes.aN : o.geometry.attributes.aM; for (let i = 0; i < p.count; i++) if (p.getY(i) + P > y) { if (s === 'paint') a.array[i] = 1; else a.array[i * 4 + ch] = 0; } a.needsUpdate = true; } const w = V((Math.random() - .5) * Q * 1.4, y - m.t.center.y, Q * .5); if (Math.random() < .8) ws.fxp.add(s === 'wash' || s === 'bath' ? 1 : s === 'strip' ? 3 : 0, w, { size: .12 + Math.random() * .16, life: .6, color: { wash: '#5d7f93', bath: '#8fc4dd', rust: '#b0562a', strip: COLORS[ws.inst.old].hex, paint: COLORS[ws.inst.color ?? 0].hex }[s], a: .8, v: [0, s === 'strip' ? -1 : .7, .3] }); if (Math.random() < dt * 14) snd.hiss(900 + Math.random() * 2600, 0, .06, .1, 1.5); }
    if (s === 'open' || s === 'close') { const e = ease(s === 'open' ? k : 1 - k); this.covers.forEach((p, i) => { const f = Math.min(1, Math.max(0, e * 1.6 - (p.def.cover ? .5 : i / this.covers.length * .4))), d = V(...(p.def.cover ?? p.def.dir)).normalize(); p.g.visible = f < 1; p.g.position.copy(p.home).addScaledVector(d, f * f * 2.6); if (p.def.fix) p.g.rotateY(dt * 20 * (s === 'open' ? 1 : -1)); }); }
    if (s === 'repair') { const n = Math.floor(k * 1.35 * this.mech.length); this.mech.forEach((p, i) => { p.g.visible = i <= n; ws.drive(p, this.t * 2.4, Math.min(1, Math.max(0, n - i) * .5)); }); if (n !== this.done && n < this.mech.length) { this.done = n; snd.fx.snap(); } }
    if (s === 'sharp' && Math.random() < .7) { ws.fxp.burst(2, 2, V((Math.random() - .5) * Q, (Math.random() - .3) * Q * .6, Q * .4), 1.6, { size: .08, life: .4, g: 3, color: '#ffd9a0' }); if (Math.random() < .3) snd.hiss(2600, 0, .12, .16, 3); }
    if (!s) { const t = this.t; for (const id in m.parts) { const p = m.parts[id]; if (p.g.visible && p.def.spin) p.g.rotateOnAxis(V(+(p.def.spin.axis === 'x'), +(p.def.spin.axis === 'y'), +(p.def.spin.axis === 'z')), dt * p.def.spin.rate * Math.min(1, t)); } ws.def.run?.(m.parts, t * 1.3, m); if (ws.def.glow || ws.def.lamp) glow(m, Math.min(1, t)); if (Math.random() < dt * 9) ws.sparkle(1); }
    if (this.t >= q.d) this.next();
  }
  shot() { // jedna klatka: obraz 3D i podpis
    if (this.over) return; const g = this.g, q = this.seg[this.i], cw = canvas.width, h = Math.min(canvas.height, cw * Hh / W), w = h * W / Hh; g.fillStyle = '#0d0c0d'; g.fillRect(0, 0, W, Hh); const z = g.createRadialGradient(W / 2, 600, 60, W / 2, 600, 560); z.addColorStop(0, '#393330'); z.addColorStop(1, '#0d0c0d'); g.fillStyle = z; g.fillRect(0, 0, W, Hh); g.drawImage(canvas, (cw - w) / 2, (canvas.height - h) / 2, w, h, 0, 0, W, Hh); const f0 = g.createLinearGradient(0, 940, 0, Hh); f0.addColorStop(0, '#0d0c0d00'); f0.addColorStop(.5, '#0d0c0dcc'); f0.addColorStop(1, '#0d0c0d'); g.fillStyle = f0; g.fillRect(0, 940, W, Hh - 940);
    g.fillStyle = '#e9e0cd'; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.font = '600 62px "Grenze",serif'; g.fillText(q?.s ? NAMES[q.s] : 'Działa', 48, 1128); let f = 36; g.font = `400 ${f}px "Alegreya Sans",sans-serif`; while (g.measureText(this.name).width > 620) g.font = `400 ${--f}px "Alegreya Sans",sans-serif`; g.fillStyle = '#c9c0ae'; g.fillText(this.name, 48, 1176); g.fillStyle = '#4a4541'; g.fillRect(48, 1206, 624, 5); g.fillStyle = '#ffb231'; g.fillRect(48, 1206, 624 * Math.min(1, this.all / this.total), 5); g.font = '600 40px "Grenze",serif'; g.fillStyle = '#e9e0cd'; g.fillText('Drugie Życie', 48, 96);
  }
  stop() { if (this.over) return; this.over = true; if (this.rec?.state === 'recording') this.rec.stop(); else { this.aud?.stop(); if (!this.dead) this.end(null); } }
  cancel() { this.dead = true; this.stop(); }
}
