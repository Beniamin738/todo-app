// Sprawdza mechanizmy: zazębienia, kolizje, przepływ energii i różnorodność usterek. node tests/mesh.mjs
import assert from 'node:assert/strict';
const ctx = new Proxy({}, { get: (o, k) => o[k] ?? (() => { }), set: (o, k, v) => (o[k] = v, true) }); globalThis.document = { createElement: () => ({ getContext: () => ctx }) };
const { ITEMS } = await import('../js/data/items.js'), { template } = await import('../js/kit.js'), { flow, covering, faultPool, STEPS, KINDS } = await import('../js/mech.js');
let bad = 0; const err = t => { bad++; console.log('  ŹLE ' + t); }, allKinds = new Set();
for (const d of ITEMS) {
  const t = template(d), P = t.parts, W = P.filter(p => p.discs), by = Object.fromEntries(P.map(p => [p.id, p])), order = flow(P); let mesh = 0;
  if (new Set(P.map(p => p.id)).size !== P.length) err(d.id + ': powtórzone id ' + P.map(p => p.id).filter((x, i, a) => a.indexOf(x) !== i));
  for (const a of W) for (const x of a.discs) if (x.mesh) { mesh++; const b = by[x.mesh[0]], y = b.discs.find(q => q.l === x.l && q.t === x.mesh[1]), D = Math.hypot(a.uv[0] - b.uv[0], a.uv[1] - b.uv[1]); if (Math.abs(D - x.rp - y.rp) > 1e-6) err(`${d.id}: ${a.id}–${b.id} zły rozstaw`); if (Math.abs(a.spin.rate * x.t + b.spin.rate * y.t) > 1e-6) err(`${d.id}: ${a.id}–${b.id} złe prędkości`);
    // ząb jednego koła musi trafiać we wrąb drugiego: ułamki podziałki dają razem pół
    const al = Math.atan2(a.uv[1] - b.uv[1], a.uv[0] - b.uv[0]), f = (ang, rot, n) => (((ang - rot) / (2 * Math.PI / n)) % 1 + 1) % 1, s = f(al, y.rot, y.t) + f(al + Math.PI, x.rot, x.t); if (Math.abs(s - .5 - Math.round(s - .5)) > .01) err(`${d.id}: ${a.id}–${b.id} zęby trafiają w zęby (${s.toFixed(2)})`); }
  for (let i = 0; i < W.length; i++) for (let j = i + 1; j < W.length; j++) for (const x of W[i].discs) for (const y of W[j].discs) { if (x.l !== y.l) continue; const pair = (x.mesh?.[0] === W[j].id && x.mesh[1] === y.t) || (y.mesh?.[0] === W[i].id && y.mesh[1] === x.t), D = Math.hypot(W[i].uv[0] - W[j].uv[0], W[i].uv[1] - W[j].uv[1]); if (!pair && D < x.r + y.r - .005) err(`${d.id}: ${W[i].id} i ${W[j].id} zderzają się na poziomie ${x.l}`); }
  for (const p of order) { if (!p.name || !p.does) err(`${d.id}: ${p.id} bez opisu`); if (!KINDS[p.kind]) err(`${d.id}: ${p.id} nieznany rodzaj ${p.kind}`); for (const s of [].concat(p.from ?? [])) if (!by[s]) err(`${d.id}: ${p.id} ma nieznane źródło ${s}`); for (const o of p.over ?? []) if (!by[o]) err(`${d.id}: ${p.id} przykrywa nieistniejące ${o}`); }
  const pool = faultPool(P), kinds = new Set(pool.flatMap(p => p.kinds)); kinds.forEach(k => allKinds.add(k)); for (const q of pool) for (const k of q.kinds) assert(STEPS(k, by[q.id].kind)?.length, `${d.id} ${q.id} ${k}`); covering(P);
  if (order.length < 6) err(d.id + ': za mało części mechanizmu'); if (kinds.size < 5) err(d.id + ': za mało rodzajów usterek'); if (t.count < 60) err(d.id + ': za mało elementów');
  console.log(`${d.id.padEnd(12)} części: ${String(order.length).padStart(2)}  zazębień: ${mesh}  elementów: ${String(t.count).padStart(3)}  usterki: ${[...kinds].join(', ')}`);
}
assert.equal(ITEMS.length, 18); assert.equal(allKinds.size, 11, 'nie każda usterka występuje: ' + [...allKinds]); console.log(bad ? `Błędów: ${bad}` : 'OK'); process.exit(bad ? 1 : 0);
