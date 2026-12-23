// Gesty napraw: każda usterka ma własny ruch. Gest dostaje kontekst g:
// c – środek części na ekranie, R – jej promień w pikselach, lv – poziom precyzji, done(jakość), bad(tekst), say(tekst).
import { CUE as C } from './sketch.js';
import * as snd from './audio.js';
const PI2 = Math.PI * 2, clamp = (x, a, b) => Math.max(a, Math.min(b, x)), dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), wrap = a => ((a + Math.PI) % PI2 + PI2) % PI2 - Math.PI;
const keep = (g, x, y, mx = 60, my = 60) => [clamp(x, mx, g.w - mx), clamp(y, g.top + my, g.bot - my)];
// Śledzi obrót palca wokół środka części
const spinner = g => { let a = null; return { down(x, y) { a = Math.atan2(y - g.c[1], x - g.c[0]); }, move(x, y) { if (Math.hypot(x - g.c[0], y - g.c[1]) < 10) return 0; const b = Math.atan2(y - g.c[1], x - g.c[0]), d = a == null ? 0 : wrap(b - a); a = b; return d; }, up() { a = null; } }; };
const hand = (o, x, y, a) => { o.path([[x, y], [x - 12 * Math.cos(a - .5), y - 12 * Math.sin(a - .5)]], { c: C.blue, w: 3 }); o.path([[x, y], [x - 12 * Math.cos(a + .5), y - 12 * Math.sin(a + .5)]], { c: C.blue, w: 3 }); };
const curve = (o, g, r, a0, a1) => { o.arc(g.c[0], g.c[1], r, a0, a1, { c: C.blue, w: 3, dash: [9, 8] }); const e = a1, s = Math.sign(a1 - a0); hand(o, g.c[0] + r * Math.cos(e), g.c[1] + r * Math.sin(e), e + s * Math.PI / 2); };

export const GESTURE = {
  // Oliwiarka: przytrzymaj i puść w zielonym polu
  oil(g) {
    let lvl = .06, on = false, q = 1, dry = true; const lo = .6 - .03 * g.lv, hi = .8 + .035 * g.lv;
    return {
      tip: 'Przytrzymaj, a potem puść, gdy olej dojdzie do zielonego pola',
      down(x, y) { if (dist([x, y], g.c) > g.R + 70) return false; on = true; snd.fx.oil(); return true; }, move() { },
      up() { if (!on) return; on = false; if (lvl > hi) { q -= .16; lvl = .1; g.bad('Za dużo oleju! Wytarte, spróbuj jeszcze raz'); } else if (lvl >= lo) { g.heal(); g.done(q); } else if (!dry) g.say('Jeszcze trochę oleju'); },
      tick(dt) { if (on) { lvl = Math.min(1, lvl + dt * (.52 - .05 * g.lv)); dry = false; g.drip(); if (Math.random() < dt * 9) snd.tone(260 + lvl * 700, 0, .06, .05); } },
      draw(o) { const h = 132, w = 26, [x, y] = keep(g, g.c[0] + (g.c[0] > g.w * .62 ? -1 : 1) * (g.R + 44), g.c[1], 28, 76), t = y - h / 2; o.rect(x - w / 2, t, w, h, { fill: C.paper, w: 2.6 }); o.path([[x - w / 2, t + h * (1 - hi)], [x + w / 2, t + h * (1 - hi)], [x + w / 2, t + h * (1 - lo)], [x - w / 2, t + h * (1 - lo)]], { fill: C.green, w: 0, close: 1, a: .55 }); o.hatch(x - w / 2 + 3, t + h * (1 - lvl), w - 6, h * lvl, '#a87412', 5); o.line([x - w / 2 - 5, t + h * (1 - lvl)], [x + w / 2 + 5, t + h * (1 - lvl)], { w: 3 }); if (!on) o.ring(g.c[0], g.c[1], g.R, { c: C.amber, w: 3, dash: [10, 8] }); },
      auto: () => ({ hold: (lo + hi) / 2 }), get level() { return lvl; },
    };
  },
  // Młotek: uderz, gdy krąg się zejdzie
  hammer(g) {
    let t = 0, n = 0, q = 1, flash = 0; const T = 1.15, need = 3, r0 = () => Math.max(34, g.R * .8), rad = () => r0() * (2.5 - 1.9 * (t / T)), tol = .24 + .05 * g.lv;
    return {
      tip: 'Uderz, gdy krąg zejdzie się z celem',
      down(x, y) { if (dist([x, y], g.c) > g.R + 80) return false; const e = Math.abs(rad() / r0() - 1); g.swing(); snd.fx.hammer(); snd.haptic(18); if (e < tol) { n++; flash = 1; snd.tone(700 + n * 180, .02, .18, .1, 'triangle'); } else if (e < tol * 2.2) { n++; q -= .05; g.say('Blisko! Poczekaj, aż kręgi się pokryją'); } else { q -= .03; g.say(rad() > r0() ? 'Za wcześnie' : 'Za późno'); } g.bend(1 - n / need); t = 0; if (n >= need) { g.heal(); g.done(q); } return true; },
      move() { }, up() { }, tick(dt) { t += dt * (1 - .06 * g.lv); if (t > T) t = 0; flash = Math.max(0, flash - dt * 3); },
      draw(o) { const e = Math.abs(rad() / r0() - 1) < tol; o.ring(g.c[0], g.c[1], r0(), { c: C.green, w: 4 + flash * 5 }); o.ring(g.c[0], g.c[1], rad(), { c: e ? C.green : C.ink, w: 3 }); for (let i = 0; i < need; i++) o.ring(g.c[0] + (i - 1) * 24, g.c[1] + r0() + 26, 7, { fill: i < n ? C.green : C.paper, w: 2.4 }); },
      auto: () => ({ hit: Math.abs(rad() / r0() - 1) < tol * .5 }),
    };
  },
  // Lutownica: prowadź grot spokojnie wzdłuż pęknięcia
  solder(g) {
    let s = 0, f = null, q = 1, off = 0, warn = 0; const pts = () => g.joints(), len = p => p.slice(1).reduce((a, b, i) => a + dist(b, p[i]), 0);
    const at = (p, d) => { for (let i = 1; i < p.length; i++) { const l = dist(p[i], p[i - 1]); if (d <= l || i === p.length - 1) { const k = clamp(d / l, 0, 1); return [p[i - 1][0] + (p[i][0] - p[i - 1][0]) * k, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * k, i]; } d -= l; } };
    return {
      tip: 'Prowadź grot powoli wzdłuż pęknięcia', down(x, y) { const p = pts(), a = at(p, s * len(p)); if (dist([x, y], a) > 58) { if (dist([x, y], g.c) < g.R + 60) { g.say('Zacznij od świecącego punktu'); return true; } return false; } f = [x, y]; snd.toolStart('lut'); return true; }, move(x, y) { if (f) f = [x, y]; }, up() { f = null; snd.toolStop(); },
      tick(dt) { if (!f) return; const p = pts(), L = len(p), a = at(p, s * L), d = dist(f, a); snd.toolMove(.6); if (d > 62) { off += dt; if (off > .25 && warn <= 0) { q -= .04; warn = 1.4; g.say('Za szybko! Cyna musi złapać'); } } else off = 0; warn -= dt; if (d < 62) { let best = s; for (let k = 0; k <= 16; k++) { const u = Math.min(1, s + k * Math.max(.015, 4 / L)), z = at(p, u * L); if (dist(z, f) < dist(at(p, best * L), f) - .05) best = u; } s = Math.min(best, s + dt * (105 + 25 * g.lv) / L); if (Math.random() < dt * 16) g.smoke(a); } if (s >= .985) { snd.toolStop(); snd.fx.snap(); g.heal(); g.done(q); } },
      draw(o) { const p = pts(), L = len(p), a = at(p, s * L), jag = [a.slice(0, 2)]; for (let i = a[2]; i < p.length; i++) { const u = jag.at(-1), n = Math.ceil(dist(u, p[i]) / 13); for (let k = 1; k <= n; k++) jag.push([u[0] + (p[i][0] - u[0]) * k / n + (k < n ? (k % 2 ? 4 : -4) : 0), u[1] + (p[i][1] - u[1]) * k / n + (k < n ? (k % 2 ? 3 : -3) : 0)]); } o.path(jag, { c: '#1d1c20', w: 4 }); const dn = p.slice(0, a[2]).concat([a.slice(0, 2)]); if (s > 0) { o.path(dn, { c: '#6f757c', w: 8 }); o.path(dn, { c: '#e9eef2', w: 3.5, halo: 0 }); } o.ring(a[0], a[1], f ? 9 : 15, { fill: C.amber, c: C.red, w: 3 }); o.ring(...p.at(-1), 7, { c: C.green, w: 3 }); },
      auto: () => { const p = pts(), L = len(p), a = at(p, Math.min(1, s + .05) * L); return { to: a }; },
    };
  },
  // Korbka: kręć zgodnie ze strzałką i nie przekręć
  wind(g) {
    let lvl = .05, on = false, q = 1, clk = 0; const sp = spinner(g), lo = .74 - .03 * g.lv, hi = .92 + .015 * g.lv;
    return {
      tip: 'Kręć kółka zgodnie ze strzałką i puść w zielonym polu', down(x, y) { if (dist([x, y], g.c) > g.R + 110) return false; on = true; sp.down(x, y); return true; },
      move(x, y) { if (!on) return; const d = sp.move(x, y); if (d <= 0) return; lvl += d / PI2 / (3.4 - .35 * g.lv); g.turn(-d); clk += d; if (clk > .42) { clk = 0; snd.hiss(2400 + lvl * 1800, 0, .02, .3, 6); snd.haptic(4); } if (lvl > 1) { lvl = .4; q -= .12; g.bad('Za mocno! Sprężyna odskoczyła'); snd.tone(500, 0, .4, .12, 'sawtooth', 90); } },
      up() { if (!on) return; on = false; sp.up(); if (lvl >= lo && lvl <= hi) { g.heal(); g.done(q); } else if (lvl > hi) { q -= .06; lvl = .6; g.say('Trochę za mocno, popuszczam'); } }, tick() { },
      draw(o) { const r = g.R + 30, a = v => -Math.PI * .5 + v * PI2 * .92; o.arc(...g.c, r, a(0), a(1), { w: 12, c: C.paper, halo: 1 }); o.arc(...g.c, r, a(lo), a(hi), { w: 11, c: C.green, halo: 0, a: .7 }); o.arc(...g.c, r, a(hi), a(1), { w: 11, c: C.red, halo: 0, a: .6 }); o.arc(...g.c, r, a(0), a(Math.max(.02, Math.min(1, lvl))), { w: 5, halo: 0 }); const z = a(Math.min(1, lvl)); o.line([g.c[0] + (r - 13) * Math.cos(z), g.c[1] + (r - 13) * Math.sin(z)], [g.c[0] + (r + 13) * Math.cos(z), g.c[1] + (r + 13) * Math.sin(z)], { w: 4 }); if (!on) curve(o, g, g.R * .72 + 4, -2.4, .9); },
      auto: () => ({ spin: 1, stop: lvl >= (lo + hi) / 2 }),
    };
  },
  // Miernik: obracaj, aż dwie fale się pokryją
  tune(g) {
    let u = (g.rnd() < .5 ? -1 : 1) * (1.5 + g.rnd() * 1.1), on = false, hold = 0, t = 0; const sp = spinner(g), tol = .13 + .045 * g.lv; g.turn(u);
    return {
      tip: 'Obracaj część, aż obie fale się pokryją', down(x, y) { if (dist([x, y], g.c) > g.R + 90) return false; on = true; sp.down(x, y); return true; }, move(x, y) { if (!on) return; const d = sp.move(x, y) * .7; u = clamp(u - d, -3.1, 3.1); g.turn(-d); if (Math.random() < .3) snd.tone(300 + 260 * Math.max(0, 1 - Math.abs(u) / 2), 0, .05, .04); }, up() { on = false; sp.up(); },
      tick(dt) { t += dt; if (Math.abs(u) < tol) { hold += dt; if (Math.random() < dt * 12) snd.tone(880, 0, .08, .05); } else hold = 0; if (hold > .55) { g.heal(); snd.fx.tight(); g.done(1); } },
      draw(o) { const w = Math.min(230, g.w - 40), h = 78, [x, y] = keep(g, g.c[0], g.c[1] - g.R - 66 > g.top + 40 ? g.c[1] - g.R - 66 : g.c[1] + g.R + 66, w / 2 + 12, h / 2 + 6), l = x - w / 2, ok = Math.abs(u) < tol, wave = (ph, a, f) => [...Array(31)].map((_, i) => [l + 8 + i * (w - 16) / 30, y + a * Math.sin(i * .5 * f + t * 5 + ph)]); o.rect(l, y - h / 2, w, h, { fill: C.paper, w: 2.8 }); o.path(wave(0, 24, 1), { c: C.green, w: 5, halo: 0, a: .75 }); o.path(wave(u * 1.35, 24 - Math.abs(u) * 4, 1 + u * .07), { c: ok ? C.green : C.red, w: 2.8, halo: 0 }); if (!on) curve(o, g, g.R + 16, -2.5 * Math.sign(u) - 1.57 + (u > 0 ? 1.2 : -1.2), -1.57 + 1.1 * Math.sign(u)); if (ok) o.arc(...g.c, g.R + 16, -1.57, -1.57 + PI2 * Math.min(1, hold / .55), { c: C.green, w: 5 }); },
      auto: () => ({ rot: u / .7 }),
    };
  },
  // Ustawienie nowego koła: znak na zębie ma trafić w strzałkę
  align(g) {
    let u = (g.rnd() < .5 ? -1 : 1) * (.8 + g.rnd() * 1.3), on = false, clk = 0, hold = 0; const sp = spinner(g), tol = .1 + .04 * g.lv; g.turn(u);
    return {
      free: true, tip: 'Obróć koło tak, żeby czerwony znak trafił w strzałkę', down(x, y) { if (dist([x, y], g.c) > g.R + 80) return false; on = true; sp.down(x, y); return true; }, move(x, y) { if (!on) return; const d = sp.move(x, y); u = wrap(u - d); g.turn(-d); clk += Math.abs(d); if (clk > .2) { clk = 0; snd.hiss(3200, 0, .015, .22, 7); snd.haptic(3); } }, up() { if (on && Math.abs(u) < tol * 1.6) hold = 1; on = false; sp.up(); },
      tick(dt) { if (Math.abs(u) < tol) hold += dt * 2.6; else if (hold < 1) hold = 0; if (hold >= 1) { g.turn(-u); u = 0; snd.fx.snap(); snd.haptic(15); g.done(1); } },
      draw(o) { const [x, y] = g.c, r = g.R, a = -Math.PI / 2 - u, ok = Math.abs(u) < tol; o.path([[x, y - r - 8], [x - 11, y - r - 30], [x + 11, y - r - 30]], { close: 1, fill: ok ? C.green : C.amber, w: 2.6 }); o.ring(x, y, r + 5, { w: 2, dash: [5, 8] }); o.ring(x + r * .9 * Math.cos(a), y + r * .9 * Math.sin(a), 8, { fill: ok ? C.green : C.red, w: 2.4 }); },
      auto: () => ({ rot: u }),
    };
  },
  // Klucz na cieknącym złączu: ruchy tam i z powrotem, aż spadnie ciśnienie wycieku
  leak(g) {
    let n = 0, on = null, dir = 0, run = 0; const need = 7 - g.rep;
    return {
      tip: 'Ruszaj kluczem tam i z powrotem, aż przestanie cieknąć', down(x, y) { if (dist([x, y], g.c) > g.R + 90) return false; on = [x, y]; dir = run = 0; return true; },
      move(x, y) { if (!on) return; const dx = x - on[0], dy = y - on[1], v = Math.abs(dx) > Math.abs(dy) ? dx : dy; on = [x, y]; g.wag((x - g.c[0]) / 90); if (!v) return; if (Math.sign(v) !== dir) { dir = Math.sign(v); run = 0; } run += Math.abs(v); if (run > 38 && run - Math.abs(v) <= 38) { n++; snd.hiss(1700 + n * 160, 0, .05, .4, 5); snd.haptic(10); if (n >= need) { on = null; snd.fx.tight(); g.heal(); g.done(1); } } }, up() { on = null; },
      tick(dt) { const k = 1 - n / need; if (Math.random() < dt * 40 * k) g.steam(k); if (Math.random() < dt * 7 * k) snd.hiss(4200, 0, .12, .09 * k, .8, 'highpass'); },
      draw(o) { const [x, y] = keep(g, g.c[0] + (g.c[0] > g.w / 2 ? -1 : 1) * (g.R + 62), g.c[1] - 46, 40, 40), k = 1 - n / need, z = Math.PI * (1 + k); o.ring(x, y, 32, { fill: C.paper, w: 2.8 }); o.arc(x, y, 23, Math.PI * 1.0, Math.PI * 1.22, { c: C.green, w: 7, halo: 0 }); o.arc(x, y, 23, Math.PI * 1.6, Math.PI * 2, { c: C.red, w: 7, halo: 0 }); o.line([x, y], [x + 21 * Math.cos(z), y + 21 * Math.sin(z)], { w: 3.2, halo: 0 }); if (!on) { const r = g.R * .5 + 24; o.path([[g.c[0] - r, g.c[1] + g.R + 22], [g.c[0] + r, g.c[1] + g.R + 22]], { c: C.blue, w: 3, dash: [9, 7] }); hand(o, g.c[0] + r, g.c[1] + g.R + 22, 0); hand(o, g.c[0] - r, g.c[1] + g.R + 22, Math.PI); } },
      auto: () => ({ saw: 60 }),
    };
  },
  // Dmuchawa: wydmuchaj kłęby kurzu
  blow(g) {
    let f = null; const R = Math.max(46, g.R), l = [...Array(13)].map((_, i) => { const a = i * 2.4, r = R * (.25 + .8 * Math.sqrt(i / 13)); return { x: r * Math.cos(a), y: r * Math.sin(a), vx: 0, vy: 0, s: 9 + g.rnd() * 9, stuck: i % 3 === 0 ? .35 : 0, a: 1 }; });
    return {
      tip: 'Przytrzymaj dmuchawę i zdmuchnij kłęby kurzu na boki', down(x, y) { if (dist([x, y], g.c) > R * 2 + 90) return false; f = [x, y]; snd.toolStart('air'); return true; }, move(x, y) { if (f) f = [x, y]; }, up() { f = null; snd.toolStop(); },
      tick(dt) { if (f) { snd.toolMove(1); if (Math.random() < dt * 26) g.puff(f); } for (const p of l) { if (p.a <= 0) continue; if (f) { const dx = p.x + g.c[0] - f[0], dy = p.y + g.c[1] - f[1], d = Math.max(9, Math.hypot(dx, dy)), reach = 105 + 18 * g.lv; if (d < reach) { if (p.stuck > 0) { if (d < 62) p.stuck -= dt; } else { const k = (1 - d / reach) * (1500 + 250 * g.lv) * dt; p.vx += dx / d * k; p.vy += dy / d * k; } } } p.x += p.vx * dt; p.y += p.vy * dt; const z = Math.exp(-dt * 2.4); p.vx *= z; p.vy *= z; if (Math.hypot(p.x, p.y) > R * 1.5 + 22) { if (p.a === 1) snd.tone(500 + 500 * g.rnd(), 0, .06, .03); p.a -= dt * 3.5; } } if (l.filter(p => p.a >= 1).length <= 1 && !l.some(p => p.a > 0 && p.a < 1)) { snd.toolStop(); g.heal(); g.done(1); } },
      draw(o) { for (const p of l) if (p.a > 0) { const x = p.x + g.c[0], y = p.y + g.c[1]; o.ring(x, y, p.s, { fill: '#b9b0a0', c: '#5f584c', w: 2, a: Math.min(1, p.a), wob: 2.6 }); o.ring(x + 2, y - 2, p.s * .45, { c: '#5f584c', w: 1.6, halo: 0, a: Math.min(1, p.a) * .7, wob: 2.2 }); } if (!f) o.ring(...g.c, R * 1.3, { c: C.amber, w: 2.6, dash: [9, 9] }); },
      auto: () => { const p = l.find(q => q.a >= 1); return p ? { to: [g.c[0] + p.x * .72, g.c[1] + p.y * .72] } : {}; },
    };
  },
  // Magnes: wyłów zgubione śrubki i przenieś do pudełka
  magnet(g) {
    let f = null; const R = Math.max(44, g.R), box = () => keep(g, g.c[0] + (g.c[0] > g.w / 2 ? -1 : 1) * (R + 78), g.c[1] + R * .7 + 30, 44, 40), l = [...Array(4)].map((_, i) => { const a = i * 1.7 + g.rnd(), r = R * (.35 + .5 * g.rnd()); return { x: r * Math.cos(a), y: r * Math.sin(a), rot: g.rnd() * 6, on: false, in: false, ox: (i % 2 ? 1 : -1) * 11, oy: i > 1 ? 13 : 3 }; });
    return {
      tip: 'Zbierz magnesem śrubki i przenieś je do pudełka', down(x, y) { if (dist([x, y], g.c) > R * 2 + 100) return false; f = [x, y]; return true; }, move(x, y) { if (f) f = [x, y]; }, up() { f = null; for (const p of l) if (p.on) { p.on = false; const a = g.rnd() * 6; p.x = R * .5 * Math.cos(a); p.y = R * .5 * Math.sin(a); } },
      tick(dt) { if (!f) return; const b = box(); for (const p of l) { if (p.in) continue; if (!p.on && Math.hypot(p.x + g.c[0] - f[0], p.y + g.c[1] - f[1]) < 34 + 7 * g.lv) { p.on = true; snd.hiss(5200, 0, .02, .4, 8); snd.tone(1900, 0, .05, .05, 'triangle'); snd.haptic(8); } if (p.on) { const k = 1 - Math.exp(-dt * 20); p.x += (f[0] + p.ox - g.c[0] - p.x) * k; p.y += (f[1] + p.oy - g.c[1] - p.y) * k; if (dist(f, b) < 44) { p.in = true; p.on = false; snd.fx.snap(); } } } if (l.every(p => p.in)) { g.heal(); g.done(1); } },
      draw(o) { const b = box(), n = l.filter(p => p.in).length; o.rect(b[0] - 34, b[1] - 20, 68, 42, { fill: C.paper, c: l.some(p => p.on) ? C.green : C.ink, w: 3 }); o.text(`${n}/4`, b[0], b[1] + 1, 20); for (const p of l) if (!p.in) { const x = p.x + g.c[0], y = p.y + g.c[1], c = Math.cos(p.rot), s = Math.sin(p.rot), q = (u, v) => [x + u * c - v * s, y + u * s + v * c]; o.path([q(-9, -3), q(8, -3), q(12, 0), q(8, 3), q(-9, 3)], { close: 1, fill: '#d2d8dc', w: 2 }); o.path([q(-14, -7), q(-8, -7), q(-8, 7), q(-14, 7)], { close: 1, fill: '#eef1f3', w: 2 }); for (const u of [-3, 1, 5]) o.path([q(u, -3), q(u + 2, 3)], { w: 1.3, halo: 0 }); if (!f) o.ring(x, y, 17, { c: C.amber, w: 2.4, dash: [6, 6] }); } },
      auto: () => { const p = l.find(q => !q.in && !q.on); return { to: p ? [p.x + g.c[0], p.y + g.c[1]] : box() }; },
    };
  },
  // Szczypce: wepnij przewody do gniazd w tym samym kolorze
  wires(g) {
    const W = g.wires(), COL = { czerwony: C.red, niebieski: C.blue, żółty: C.amber, zielony: C.green }, ord = W.map((_, i) => i).sort((a, b) => ((a * 7 + 3) % 5) - ((b * 7 + 3) % 5)); let q = 1, f = null, cur = -1; const got = W.map(() => false), rest = i => keep(g, g.c[0] + (ord.indexOf(i) - (W.length - 1) / 2) * 72, g.c[1] + g.R + 74, 30, 26);
    return {
      tip: 'Przeciągnij wtyczki do gniazd z tym samym numerem i kolorem', down(x, y) { let b = 44; W.forEach((_, i) => { const d = dist([x, y], rest(i)); if (!got[i] && d < b) { b = d; cur = i; } }); if (cur < 0) return dist([x, y], g.c) < g.R + 40; f = [x, y]; snd.fx.pick(); return true; }, move(x, y) { if (cur >= 0) f = [x, y]; },
      up(x, y) { if (cur < 0) return; let b = 46, s = -1; W.forEach((w, i) => { const d = dist([x, y], w.b()); if (d < b) { b = d; s = i; } }); const i = cur; cur = -1; f = null; if (s < 0) return; if (s !== i) { q -= .07; g.bad('To nie to gniazdo. Dopasuj numer i kolor'); return; } got[i] = true; W[i].show(); snd.fx.snap(); snd.haptic(15); if (got.every(Boolean)) { g.heal(); g.done(q); } }, tick() { },
      draw(o) { W.forEach((w, i) => { const c = COL[w.c], b = w.b(), a = w.a(); if (got[i]) return; o.ring(...b, 15, { fill: C.paper, c, w: 4 }); o.text(i + 1, b[0], b[1] + 1, 17, c); const e = cur === i ? f : rest(i), m = [(a[0] + e[0]) / 2 + (e[1] - a[1]) * .16, (a[1] + e[1]) / 2 + 26], p = []; for (let k = 0; k <= 10; k++) { const t = k / 10; p.push([(1 - t) ** 2 * a[0] + 2 * t * (1 - t) * m[0] + t * t * e[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * m[1] + t * t * e[1]]); } o.path(p, { c, w: 6, wob: .6 }); o.ring(...e, 15, { fill: c, w: 2.6 }); o.text(i + 1, e[0], e[1] + 1, 17); }); },
      auto: () => { const i = got.indexOf(false); return i < 0 ? {} : { from: rest(i), to: W[i].b() }; },
    };
  },
  key: () => ({ tip: 'Zajrzyj do zamka i opiłuj ząbki klucza', panel: true, down: () => false, move() { }, up() { }, tick() { }, draw() { }, auto: () => ({ key: 1 }) }),
  code: () => ({ tip: 'Obracaj kafelki, aż prąd przejdzie z lewej na prawą', panel: true, down: () => false, move() { }, up() { }, tick() { }, draw() { }, auto: () => ({ code: 1 }) }),
};

// Zamek bez klucza: każda zapadka wisi na innej głębokości i tak samo głęboko trzeba spiłować ząbek
export function lock(rnd) {
  const N = 5, need = []; while (need.length < N) { const d = 1 + (rnd() * 5 | 0); if (d !== need.at(-1) && need.filter(x => x === d).length < 2) need.push(d); } const cut = Array(N).fill(0), ok = Array(N).fill(false); let q = 1;
  return { N, need, cut, ok, max: 6, file: i => { if (ok[i] || cut[i] >= 6) return false; cut[i]++; return true; }, get score() { return Math.max(.6, q); }, turn() { const r = need.map((d, i) => cut[i] === d ? 'ok' : cut[i] < d ? 'high' : 'low'); r.forEach((s, i) => { ok[i] = s === 'ok'; if (s === 'low') { cut[i] = 0; q -= .05; } }); return r; }, solved: () => ok.every(Boolean) };
}

// Łamigłówka „przerwany obwód”: kafelki 4×4, bity połączeń 1 góra, 2 prawo, 4 dół, 8 lewo
export function circuit(rnd, level = 0) {
  const N = 4, D = [[0, -1, 1], [1, 0, 2], [0, 1, 4], [-1, 0, 8]], op = b => b < 4 ? b * 4 : b / 4, c = Array(N * N).fill(0), r0 = rnd() * N | 0; let x = 0, y = r0; const seen = new Set([y * N]), path = [[0, y]]; c[y * N] |= 8;
  for (let guard = 0; guard < 90; guard++) { if (x === N - 1 && path.length >= 5) break; const o = D.filter(([a, b]) => { const u = x + a, v = y + b; return u >= 0 && v >= 0 && u < N && v < N && !seen.has(v * N + u) && (a >= 0 || rnd() < .4); }); if (!o.length) { if (x === N - 1) break; return circuit(rnd, level); } const [a, b, bit] = o[rnd() * o.length | 0]; c[y * N + x] |= bit; x += a; y += b; c[y * N + x] |= op(bit); seen.add(y * N + x); path.push([x, y]); }
  if (x !== N - 1) return circuit(rnd, level); c[y * N + x] |= 2; for (let i = 0; i < c.length; i++) if (!c[i]) c[i] = [3, 6, 5, 10, 7][rnd() * 5 | 0];
  const turn = b => (b << 1 | b >> 3) & 15, fixed = new Set(path.slice(0, level).map(([u, v]) => v * N + u)), t = c.map((b, i) => { let k = fixed.has(i) ? 0 : 1 + (rnd() * 3 | 0); while (k--) b = turn(b); return b; });
  const live = () => { const on = new Set(), q = []; if (t[r0 * N] & 8) q.push(r0 * N); while (q.length) { const i = q.pop(); if (on.has(i)) continue; on.add(i); const u = i % N, v = i / N | 0; for (const [a, b, bit] of D) { const w = u + a, z = v + b; if (t[i] & bit && w >= 0 && z >= 0 && w < N && z < N && t[z * N + w] & op(bit)) q.push(z * N + w); } } return on; };
  return { t, N, r0, r1: y, turn: i => { t[i] = turn(t[i]); }, live, solved: () => { const e = y * N + N - 1; return live().has(e) && !!(t[e] & 2); }, answer: c, fixed };
}
