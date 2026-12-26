// Automatyczny gracz. Przechodzi całe odnawianie samymi gestami palca (te same zdarzenia, które wysyła ekran dotykowy).
//   node tests/play.mjs mlynek,waga         całe odnawianie wybranych przedmiotów (bez argumentu: wszystkie)
//   node tests/play.mjs faults mlynek       każda możliwa usterka każdej części
//   LEVEL=3 …                               narzędzia ulepszone do wskazanego poziomu
import { createRequire } from 'node:module'; import { spawn, execSync } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(execSync('npm root -g').toString().trim() + '/')('playwright');
const args = process.argv.slice(2), deep = args[0] === 'faults' && !!args.shift(), root = fileURLToPath(new URL('..', import.meta.url)), port = 8200 + (process.pid % 700), only = args[0]?.split(','), level = +(process.env.LEVEL ?? 0);
const srv = spawn('node', ['server.cjs'], { cwd: root, env: { ...process.env, PORT: port }, stdio: 'ignore' }); await new Promise(r => setTimeout(r, 700)); let bad = 0; const kinds = {};
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
try {
  const c = await b.newContext({ viewport: { width: +(process.env.W ?? 390), height: +(process.env.H ?? 844) }, serviceWorkers: 'block' }), p = await c.newPage(); p.setDefaultTimeout(60000);
  p.on('pageerror', e => { bad++; console.log('BŁĄD', e.message, e.stack?.slice(0, 500)); }); p.on('console', m => { if (m.type() === 'error') { bad++; console.log('KONSOLA', m.text().slice(0, 300)); } });
  await p.goto(`http://localhost:${port}/?test`); await p.waitForFunction(() => window.dz, null, { timeout: 12000 }); await p.click('[data-a=guideend]'); await p.evaluate(player, level);
  for (const id of only ?? await p.evaluate(async () => (await import('/js/data/items.js')).ITEMS.map(i => i.id))) {
    const r = await p.evaluate(([id, deep]) => deep ? window.allFaults(id) : window.playItem(id), [id, deep]); if (!r.ok) bad++;
    for (const k of r.kinds) kinds[k] = 1; console.log(r.ok ? 'OK ' : 'ŹLE', r.id, r.info, r.log.join('; '));
  }
  console.log('rodzaje usterek:', Object.keys(kinds).length, Object.keys(kinds).join(' '));
} finally { await b.close(); srv.kill(); }
process.exit(bad ? 1 : 0);

// Kod działający na stronie
function player(level) {
  const { ws, st, act, T, view } = window.dz, S = st.S, dt = 1 / 60, ev = (x, y) => ({ pointerId: 1, clientX: x, clientY: y }); let clock = 0, log = [], where = ''; window.requestAnimationFrame = () => 0; for (const k in S.tools) S.tools[k] = level;
  const step = n => { for (let i = 0; i < n; i++) { ws.tick(dt); clock += dt; } }, settle = () => { ws.snap(); step(1); ws.snap(); step(1); }, down = (x, y) => ws.down(ev(x, y)), move = (x, y) => ws.move(ev(x, y)), up = (x, y) => ws.up(ev(x, y));
  const inside = (x, y, what) => { if (x < 4 || x > view.w - 4 || y < ws.inset[0] - 6 || y > view.h - ws.inset[1] + 6) { const t = `poza ekranem: ${where} ${what} (${x | 0},${y | 0})`; if (!log.includes(t)) log.push(t); } };
  function gesture() { // jeden gest naprawy według jego własnej podpowiedzi
    const g = ws.gest, k = g.kind, C = () => ws.scr(g.id), R = Math.min(60, ws.radius(ws.m.parts[g.id])), on = () => ws.gest === g; let [x, y] = C(); inside(x, y, 'część');
    if (k === 'code') { const z = window.dz.puzzle; if (!z) return log.push('brak panelu łamigłówki'); const B = document.querySelectorAll('#code .board button'); z.t.forEach((_, i) => { for (let n = 0; z.t[i] !== z.answer[i] && n < 4 && !z.solved(); n++) B[i].click(); }); return 'code'; }
    if (k === 'key') { const z = window.dz.puzzle, q = s => document.querySelector('#code ' + s); if (!z) return log.push('brak panelu zamka'); q('[data-k=turn]').click(); if (z.solved()) log.push('zamek puszcza bez piłowania'); z.need.forEach((d, i) => { for (let n = 0; n < d; n++) q(`rect[data-i="${i}"]`).dispatchEvent(new PointerEvent('pointerdown', { bubbles: true })); }); q('[data-k=turn]').click(); if (!z.solved()) log.push('klucz nie pasuje'); return 'code'; }
    if (k === 'oil') { down(x, y); for (let i = 0; on() && i < 400 && g.level < g.auto().hold; i++) step(1); up(x, y); }
    if (k === 'hammer') for (let i = 0; on() && i < 900; i++) { step(1); if (on() && g.auto().hit) { down(x, y); up(x, y); } }
    if (k === 'solder') { let q = g.auto().to; inside(q[0], q[1], 'pęknięcie'); down(q[0], q[1]); for (let i = 0; on() && i < 900; i++) { q = g.auto().to; move(q[0], q[1]); step(1); } inside(q[0], q[1], 'koniec pęknięcia'); up(...q); }
    if (k === 'wind') { let a = 0; down(x + R, y); for (let i = 0; on() && i < 900 && !g.auto().stop; i++) { a += .16; move(x + R * Math.cos(a), y + R * Math.sin(a)); step(1); } up(x, y); }
    if (k === 'tune' || k === 'align') { let a = 0; down(x + R, y); for (let i = 0; on() && i < 900; i++) { const d = Math.max(-.12, Math.min(.12, g.auto().rot)); a += d; move(x + R * Math.cos(a), y + R * Math.sin(a)); step(1); } up(x, y); }
    if (k === 'leak') { down(x, y); for (let i = 0; on() && i < 900; i++) { move(x + 30 * Math.sin(i / 5), y); step(1); } up(x, y); }
    if (k === 'blow' || k === 'magnet') { let q = g.auto().to ?? [x, y]; [x, y] = q; down(x, y); for (let i = 0; on() && i < 1500; i++) { q = g.auto().to ?? q; x += (q[0] - x) * .12; y += (q[1] - y) * .12; move(x, y); step(1); } inside(x, y, 'koniec'); up(x, y); }
    if (k === 'wires') for (let i = 0; on() && i < 9; i++) { const { from, to } = g.auto(); if (!from) break; inside(...from, 'wtyczka'); inside(...to, 'gniazdo'); down(...from); for (let n = 1; n <= 8; n++) { move(from[0] + (to[0] - from[0]) * n / 8, from[1] + (to[1] - from[1]) * n / 8); step(1); } up(...to); step(2); }
    step(4); if (ws.gest === g) log.push(`gest nie kończy się: ${where} ${k}`);
  }
  // Punkt ekranu, w którym palec trafia w część (szukany wśród jej wierzchołków)
  function spot(pc) {
    const v = new T.Vector3(), pts = []; for (const m of pc.meshes) { const P = m.geometry.attributes.position, d = Math.max(1, P.count / 60 | 0); for (let k = 0; k < P.count; k += d) pts.push(ws.screen(v.fromBufferAttribute(P, k).applyMatrix4(m.matrixWorld))); }
    if (pc.g && !pc.base) pts.unshift(ws.screen(pc.g.position)); return pts.find(([x, y]) => x > 4 && x < view.w - 4 && y > ws.inset[0] - 6 && y < view.h - ws.inset[1] + 6 && ws.pieceAt(x, y) === pc);
  }
  let hand = 0;
  function piece(t) { // zdejmowanie i zakładanie części: stuknięcie, a co drugą zakładaną przeciągnięcie
    const q = spot(t.pc); if (!q) { const m = window.miss ??= {}, k = ws.inst.id + where + t.id + t.kind; m[k] = (m[k] ?? 0) + 1; ws.show(); if (m[k] > 6) { log.push(`nie da się dotknąć: ${where} ${t.kind} ${t.id} ${ws.list.map(q => q.id + q.dir)}`); return 'stop'; } return; }
    const st0 = t.pc.st; down(...q); if (t.kind === 'lay' && hand++ % 2) { const [x, y] = ws.screen(ws.m.root.position); for (let i = 1; i < 9; i++) { move(q[0] + (x - q[0]) * i / 8, q[1] + (y - q[1]) * i / 8); step(1); } up(x, y); } else up(...q); ws.ptr.clear(); if (t.pc.st === st0) { log.push(`część nie reaguje: ${where} ${t.kind} ${t.id}`); return 'stop'; } step(35);
  }
  function parts() { // każda część do ręki i po kolei to, czego potrzebuje
    if (ws.allDone) { if (ws.held) ws.lower(); step(40); act.enough(); step(4); return; } settle(); const pc = ws.pcs.find(p => ws.todo(p).length); if (ws.held !== pc) { if (ws.held) ws.lower(); step(40); settle(); const q = spot(pc); if (!q) { log.push(`nie da się wziąć: ${where} ${pc.id}`); return 'stop'; } down(...q); up(...q); ws.ptr.clear(); if (ws.held !== pc) { log.push(`nie trafia do ręki: ${where} ${pc.id}`); return 'stop'; } step(35); }
    const op = ws.todo(pc)[0], tool = op === 'rust' && pc.id === ws.deep ? 'bath' : op; if (!document.querySelector(`#tools [data-id=${tool}]`)) { log.push(`brak narzędzia ${tool}`); return 'stop'; } ws.setTool(tool); if (op === 'paint') act.color({ dataset: { id: String(hand++ % 3) } }); const c = clock, r = tool === 'bath' ? stand() : ws.op ? surface() : 0; (window.ops ??= {})[tool] = [...(window.ops[tool] ?? []), clock - c]; if (ws.todo(pc)[0] === op) { log.push(`robota nie zaliczona: ${where} ${pc.id} ${op} [${ws.op} ${ws.held?.id} ${ws.can(pc, tool)} ${ws.busy} ${ws.part} ${ws.tool}]`); return 'stop'; } step(50); return r;
  }
  function task() { // rozkręcanie, wyjmowanie i wkładanie
    const t = ws.list[0]; settle(); if (t.pc) return piece(t); if (t.kind === 'gest') { if (ws.tool !== t.tool) ws.setTool(t.tool); step(1); return ws.gest ? gesture() : log.push('brak gestu ' + t.g); }
    if (t.kind === 'put') { const [x, y] = ws.scr(t.id), e = ws.trayIds.find(q => q.id === t.id && q.s === 1); inside(x, y, 'miejsce ' + t.id); ws.carry(e.key, 100, view.h - 160, 1); move(x, y); step(3); up(x, y); step(14); if (ws.list.some(q => q.id === t.id && q.kind === 'put')) log.push('nie wchodzi: ' + t.id); return; }
    ws.setTool(t.tool); let hit = false; for (const L of ws.list.filter(q => q.tool === t.tool)) {
      const [x, y] = ws.scr(L.id); inside(x, y, L.kind + ' ' + L.id); down(x, y); const a = ws.act; if (a && !['orbit', 'grab', 'lift'].includes(a.k)) { hit = a.t === undefined || a.t.id === L.id || a.t; if (a.k === 'pull') for (let i = 1; i < 9; i++) { move(x + i * 10, y + i * 2); step(1); } else if (a.k === 'turn') for (let i = 0; i < 240 && ws.act === a; i++) { if (a.nut) move(x + 24 * Math.sin(i / 5), y); step(1); } else step(4); up(x, y); ws.ptr.clear(); break; } up(x, y); ws.ptr.clear(); }
    if (!hit) { const m = window.miss ??= {}, k = ws.inst.id + where + t.id; m[k] = (m[k] ?? 0) + 1; ws.show(); if (m[k] > 3) { log.push(`nieosiągalne: ${where} ${ws.s} ${t.kind} ${t.id}`); return 'stop'; } } step(6);
  }
  function surface() {
    const s = ws.op, pc = ws.held, tool = s; let n = 0; const on = () => ws.op === s && ws.held === pc && !ws.busy, v = new T.Vector3();
    while (on() && n++ < 60) {
      if (n > 1) ws.show(); settle(); if (!on()) break; const pts = []; if (!ws.stats) { log.push(`brak pomiaru: ${where} ${pc.id} ${s} ${n} ${ws.tool} ${ws.can(pc, ws.tool)} ${!!ws.sp} deep=${ws.deep}`); return 'stop'; } for (const q of ws.stats) { if (q.done) continue; const P = q.m.geometry.attributes.position; for (let k = 0; k < q.on.length; k += 5) if (q.on[k] === 1) { v.fromBufferAttribute(P, k).applyMatrix4(q.m.matrixWorld); pts.push(ws.screen(v)); } } if (!pts.length) break;
      if (s === 'rust') { for (let k = 0; k < 7 && on(); k++) { const q = pts[Math.random() * pts.length | 0]; down(...q); step(14); if (on()) up(...q); ws.ptr.clear(); } continue; }
      { const y0 = Math.min(...pts.map(p => p[1])), y1 = Math.max(...pts.map(p => p[1])); let d = false, dir = 1; for (let y = y0; y <= y1 + 14 && on(); y += 30) { const row = pts.filter(p => Math.abs(p[1] - y) < 18); if (!row.length) continue; const a = Math.min(...row.map(p => p[0])), z = Math.max(...row.map(p => p[0])); for (let q = 0; q <= z - a + 16 && on(); q += 16) { const x = dir > 0 ? a + q : z - q; if (!d) { down(x, y); if (!['brush', 'jet'].includes(ws.act?.k)) { ws.act = null; ws.ptr.clear(); continue; } d = true; } else move(x, y); step(1); } dir = -dir; } if (on()) up(0, 0); ws.ptr.clear(); if (n === 2 && on()) { ws.pack(); const left = ws.left; ws.inst.prog = JSON.parse(JSON.stringify(ws.inst.prog)); ws.enter(); ws.hold(ws.pcBy[pc.id]); if (ws.op !== s || Math.abs(ws.left - left) > ws.total * .05) log.push(`zapis masek się rozjechał ${left / ws.total} ${ws.left / ws.total}`); } continue; }
    }
    if (on()) { log.push(`${s}: utknęło na ${pc.id} ${(ws.part * 100).toFixed(0)}%: ${ws.stats.filter(q => !q.done).map(q => q.m.userData.part.id + '/' + q.m.userData.mat).join(', ')}`); return 'stop'; } ws.ptr.clear();
  }
  function stand() { // wanna, kamień i próba w akcji
    const s = ws.s === 'parts' ? 'bath' : ws.s, at = ws.inst.at, p = ws.sp, on = () => ws.sp === p && !ws.busy && ws.inst.at === at; settle(); const cx = view.w / 2, cy = view.h * .45; let n = 0;
    if (s === 'bath') { down(cx, cy); for (let i = 1; i <= 20; i++) { move(cx, cy + i * 10); step(1); } up(cx, cy + 200); ws.ptr.clear(); let held = false; while (on() && n++ < 3000) { const w = p.auto().press; if (w !== held) { held = w; w ? down(cx, cy) : up(cx, cy); if (!w) ws.ptr.clear(); } step(1); } ws.ptr.clear(); }
    else { let x = cx, y = cy, d = 5, held = false; while (on() && n++ < 4000) { const a = p.auto(); if (a.phase === 2) { if (held) { up(x, y); ws.ptr.clear(); } step(4); down(cx, 250); for (let i = 1; i <= 30; i++) { move(cx, 250 + i * 10); step(1); } up(cx, 550); ws.ptr.clear(); step(80); break; } if (a.flipping) { if (held) { up(x, y); ws.ptr.clear(); held = false; } step(1); continue; } if (!held) { down(x = cx, y = cy); held = true; } x += Math.max(-9, Math.min(9, a.dx)); y += d; if (Math.abs(y - cy) > 90) d = -d; move(x, y); step(1); } ws.ptr.clear(); }
    if (on()) { log.push(`stanowisko nie kończy się: ${s} ${p.progress.toFixed(2)}`); return 'stop'; }
  }
  function useIt() { ws.use(); const p = ws.sp, a = p.auto(), [cx, cy] = a.center; let n = 0; settle(); if (!p.tip) log.push('próba bez opisu'); while (ws.sp && ws.mode === 'use' && !ws.ran && n++ < 2600) { if (p.u >= 1) { step(1); continue; } if (a.g === 'crank') { if (n === 1) down(cx + 70, cy); move(cx + 70 * Math.cos(n * .12), cy + 70 * Math.sin(n * .12)); step(1); } else if (a.g === 'hold') { if (n === 1) down(cx, cy); step(1); } else if (a.g === 'tap') { down(cx, cy); up(cx, cy); ws.ptr.clear(); step(20); } else if (a.g === 'flick') { down(cx - 80, cy); for (let i = 1; i < 9; i++) { move(cx - 80 + i * 20, cy); step(1); } up(cx + 80, cy); ws.ptr.clear(); step(8); } else { if (n === 1) { window.tx = cx; down(cx, cy); } window.tx += Math.max(-6, Math.min(6, p.auto().dx)); move(window.tx, cy); step(1); } if (n % 40 === 0) ws.render(); } ws.ptr.clear(); if (!ws.inst.done) log.push(`próba w akcji nie kończy się: ${a.g} ${p.u.toFixed(2)}`); return n; }
  function run(until) { let guard = 0; while (ws.mode === 'work' && guard++ < 700 && !until?.()) { if (ws.busy || ws.tr) { step(20); continue; } if (ws.s === 'parts') { if (parts()) return; continue; } if (ws.sp) { if (stand()) return; continue; } if (ws.s === 'repair' && !ws.pr.job) { step(40); if (ws.pr.sus) { settle(); ws.setTool('lens'); const [x, y] = ws.scr(ws.pr.sus), id = ws.pr.sus; inside(x, y, 'lupa'); down(x, y); up(x, y); if (!ws.pr.job) { log.push(`lupa nie trafia: ${id}`); ws.look(ws.m.t.byId[id]); } } else act.test(); continue; } if (!ws.list.length) { step(5); continue; } const r = task(); if (r === 'stop') return; if (r === 'code') return 'code'; } if (guard >= 700) log.push('pętla bez końca: ' + ws.s + ' ' + ws.list?.map(t => t.kind + ':' + t.id) + ' ' + ws.act?.k + ' ' + ws.tool); }
  const go = async until => { while (run(until) === 'code') await new Promise(r => setTimeout(r, 900)); };
  window.playItem = async id => {
    log = []; clock = 0; const it = st.makeItem(id, { strip: true }), times = {}, metal = window.bathTurn = !window.bathTurn; it.rust = metal ? 'bath' : 'rust'; it.finish = 'nowe'; it.hidden = null; where = id; S.stock = [it]; const f = it.faults.map(f => f.p + ':' + f.k); const t0 = performance.now(); act.work({ dataset: { id: it.id } }); const load = performance.now() - t0;
    for (const s of [...it.stages]) { const c = clock, at = it.stages.indexOf(s); await go(() => it.at !== at); times[s] = Math.round(clock - c); if (it.at === at) break; step(80); }
    step(120); let ok = ws.mode === 'ready'; if (ok) { useIt(); step(5); ok = it.done && it.stars === 3; if (!ok) log.push(`gwiazdki ${it.stars}: ${it.scores.map(x => x.toFixed(2))}`); ws.render(); } else log.push('stanęło: ' + ws.s); act.later(); if (!document.querySelector('#code').hidden) log.push('panel został');
    return { id, ok: ok && !log.length, log, kinds: it.faults.map(f => f.k), info: `${clock | 0}s wczytanie ${load | 0}ms ${Object.entries(times).map(([k, v]) => k + ':' + v).join(' ')} [${f}]` };
  };
  window.allFaults = async id => {
    log = []; clock = 0; const P = st.pool(id), seen = new Set(); let n = 0; const it = st.makeItem(id, { strip: false }); it.hidden = null; S.stock = [it]; act.work({ dataset: { id: it.id } });
    for (const { id: p, kinds } of P) for (const k of kinds) { where = `${p}:${k}`; it.faults = [{ p, k }]; it.at = it.stages.indexOf('repair'); it.prog = null; it.scores = []; ws.mode = 'work'; ws.busy = false; ws.tr = null; ws.anims = []; ws.enter(); settle(); const at = it.at, c = clock; await go(() => it.at !== at); if (it.at === at) log.push('nienaprawione ' + where); if (clock - c > 45) log.push(`${where} trwało ${(clock - c) | 0}s`); seen.add(k); n++; ws.anims = []; }
    ws.busy = false; act.leave(); return { id, ok: !log.length, log, kinds: [...seen], info: `${n} usterek, średnio ${(clock / n).toFixed(0)}s` };
  };
}
