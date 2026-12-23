// Automatyczny gracz: przechodzi cały proces odnawiania wybranych przedmiotów w przeglądarce.
// Użycie: node tests/play.mjs mlynek,waga   (bez argumentu: wszystkie)
import { createRequire } from 'node:module'; import { spawn, execSync } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(execSync('npm root -g').toString().trim() + '/')('playwright');
const root = fileURLToPath(new URL('..', import.meta.url)), port = 8200 + (process.pid % 700), only = process.argv[2]?.split(','), level = +(process.argv[3] ?? 0);
const srv = spawn('node', ['server.cjs'], { cwd: root, env: { ...process.env, PORT: port }, stdio: 'ignore' }); await new Promise(r => setTimeout(r, 700)); let bad = 0;
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
try {
  const c = await b.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: 'block' }), p = await c.newPage(); p.setDefaultTimeout(60000);
  p.on('pageerror', e => { bad++; console.log('BŁĄD', e.message, e.stack?.slice(0, 400)); }); p.on('console', m => { if (m.type() === 'error') { bad++; console.log('KONSOLA', m.text().slice(0, 300)); } });
  await p.goto(`http://localhost:${port}/?test`); await p.waitForFunction(() => window.dz);
  const ids = only ?? await p.evaluate(async () => (await import('/js/data/items.js')).ITEMS.map(i => i.id));
  for (const id of ids) {
    const r = await p.evaluate(async ([id, level]) => {
      const { ws, st, act } = window.dz, S = st.S; for (const k in S.tools) S.tools[k] = level; document.hidden || (window.requestAnimationFrame = () => 0);
      const it = st.makeItem(id, { strip: id === 'zegarek' ? false : true }); if (!it.stages.includes('rust')) it.stages.splice(it.stages.indexOf('open'), 0, 'rust'); it.broken = [...st.breakable(id)].slice(0, 3); it.lost = { [it.broken[1]]: 1 }; it.hidden = null; S.stock.push(it); const t0 = performance.now(); act.work({ dataset: { id: it.id } }); const load = performance.now() - t0;
      const dt = 1 / 60, times = {}; let clock = 0, maxBrush = 0; const step = n => { for (let i = 0; i < n; i++) { const a = performance.now(); ws.tick(dt); if (ws.act?.k === 'brush') maxBrush = Math.max(maxBrush, performance.now() - a); clock += dt; } }, ev = (x, y) => ({ pointerId: 1, clientX: x, clientY: y }), log = []; let guard = 0;
      const settle = () => { ws.yaw = ws.ty; ws.pitch = ws.tp; step(1); };
      while (ws.mode === 'work' && guard++ < 400) {
        const s = ws.s, at = it.at, c0 = clock; if (ws.busy) { step(20); continue; } if (!s) break;
        if (ws.surf) {
          ws.setTool(s); let sweeps = 0; while (it.at === at && !ws.busy && sweeps < 45) {
            if (sweeps) ws.show(); settle(); if (sweeps === 3 && s === 'wash') { ws.pack(); const left = ws.left, q = JSON.parse(JSON.stringify(it.prog)); it.prog = q; ws.enter(); if (Math.abs(ws.left - left) > ws.total * .05) log.push('zapis masek się rozjechał: ' + left.toFixed(2) + ' → ' + ws.left.toFixed(2)); ws.setTool(s); ws.show(); settle(); }
            const pts = []; const v = new dz.T.Vector3(); for (const q of ws.stats) { if (q.done) continue; const P = q.m.geometry.attributes.position; for (let k = 0; k < q.on.length; k += 5) if (q.on[k] === 1) { v.fromBufferAttribute(P, k).applyMatrix4(q.m.matrixWorld); pts.push(ws.screen(v)); } } if (!pts.length) break; const x0 = Math.min(...pts.map(p => p[0])), x1 = Math.max(...pts.map(p => p[0])), y0 = Math.min(...pts.map(p => p[1])), y1 = Math.max(...pts.map(p => p[1])); let down = false, x = x0, dir = 1;
            for (let y = y0; y <= y1 + 12 && !ws.busy; y += 24) { const row = pts.filter(p => Math.abs(p[1] - y) < 16); if (!row.length) continue; const a = Math.min(...row.map(p => p[0])), z = Math.max(...row.map(p => p[0])); for (let q = 0; q <= z - a + 15 && !ws.busy; q += 15) { x = dir > 0 ? a + q : z - q; if (!down) { ws.down(ev(x, y)); if (ws.act?.k !== 'brush') { ws.up(ev(x, y)); continue; } down = true; } else ws.move(ev(x, y)); step(1); } dir = -dir; } if (down && !ws.busy) ws.up(ev(x, y0)); else { ws.ptr.clear(); } sweeps++;
          } if (sweeps >= 45) { log.push(`${s}: utknęło na ${(ws.progress * 100).toFixed(0)}%, zostało: ${ws.stats.filter(q => !q.done).map(q => `${q.m.userData.part.id}/${q.m.userData.mat} ${(q.left / q.total * 100).toFixed(0)}% z ${(q.total / ws.total * 100).toFixed(0)}%`).join(', ')}`); break; } times[s] = clock - c0; times[s + '#'] = sweeps; ws.ptr.clear(); continue;
        }
        const t = ws.list[0]; if (!t) { step(5); continue; } times[s] ??= 0; settle(); step(10); settle();
        if (t.kind === 'put') { const w = ws.world(t.id), [x, y] = ws.screen(w); ws.carry(t.id, 100, 700, 1); ws.move(ev(x, y)); step(3); ws.up(ev(x, y)); step(14); if (ws.list.some(q => q.id === t.id && q.kind === 'put')) log.push('nie wchodzi: ' + t.id); }
        else { ws.setTool(t.tool); let hit = false; for (const L of ws.list.filter(q => q.tool === t.tool)) { const [x, y] = ws.screen(ws.world(L.id)); ws.down(ev(x, y)); if (ws.act && ws.act.k !== 'orbit') { hit = true; if (L.kind === 'pull') { ws.move(ev(x + 30, y + 10)); step(3); ws.move(ev(x + 70, y + 20)); step(3); } else if (L.kind === 'unfix' || L.kind === 'fix') step(75); else step(4); ws.up(ev(x, y)); ws.ptr.clear(); break; } ws.up(ev(x, y)); ws.ptr.clear(); } if (!hit) { (it.miss ??= {})[t.id] = (it.miss[t.id] ?? 0) + 1; ws.show(); if (it.miss[t.id] > 4) { log.push(`nieosiągalne: ${s} ${t.kind} ${t.id}`); break; } } step(6); } times[s] += clock - c0;
      }
      let ok = ws.mode === 'ready'; if (ok) { ws.run(); step(60 * 5); ok = it.done && it.stars === 3; ws.render(); act.later(); }
      return { id, ok, stars: it.stars, load: load | 0, maxBrush: maxBrush.toFixed(1), total: clock | 0, times: Object.entries(times).map(([k, v]) => k + ':' + Math.round(v)).join(' '), log, stage: ws.inst?.stages[it.at] };
    }, [id, level]);
    if (!r.ok || r.log.length) bad++; console.log(r.ok ? 'OK ' : 'ŹLE', r.id, `${r.total}s`, `wczytanie ${r.load}ms`, `pędzel max ${r.maxBrush}ms`, r.times, r.log.join('; '), r.ok ? '' : r.stage);
  }
} finally { await b.close(); srv.kill(); }
process.exit(bad ? 1 : 0);
