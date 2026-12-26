// Sprawdza ekonomię i symuluje, ile trwa pełne odblokowanie: node tests/economy.mjs
import assert from 'node:assert/strict';
const mem = {}; globalThis.localStorage = { getItem: k => mem[k] ?? null, setItem: (k, v) => { mem[k] = v; } };
const s = await import('../js/state.js'); const { CUSTOMERS } = await import('../js/data/customers.js'); const { ITEMS, CATEGORIES } = await import('../js/data/items.js'); const { TOOLS, DECOR } = await import('../js/data/upgrades.js');
s.load(); let lo = 9, sum = 0, n = 0;
s.S.cats = CATEGORIES.map(c => c.id);
for (const d of ITEMS) for (let k = 0; k < 400; k++) { const i = s.makeItem(d.id); for (const st of [.6, .85, 1]) { i.scores = [st]; s.finishItem(i); const c = CUSTOMERS[k % CUSTOMERS.length], p = s.offerFor(i, c, k % 5); lo = Math.min(lo, p / i.price); assert(p > i.price, 'sprzedaż ze stratą'); if (st === 1) { sum += p / i.price - 1; n++; } } }
const avg = sum / n; console.log(`zysk przy 3 gwiazdkach: średnio ${(avg * 100).toFixed(0)}%, najgorsza cena ${(lo * 100).toFixed(0)}% zakupu`); assert(avg > .6 && avg < 1.5);
const hours = [], uniq = [], jobs = [];
for (let run = 0; run < 40; run++) {
  s.reset(); let min = 0, items = 0, firstUp = 0; const S = () => s.S, seen = [];
  const goals = () => [...TOOLS.map(t => ['tool', t.id]), ['shelf'], ['paint'], ...DECOR.map(d => ['decor', d.id])].map(g => [g, s.upgradeCost(...g)]).filter(g => g[1] != null).sort((a, b) => a[1] - b[1]);
  while (goals().length && items < 2000) {
    if (!S().customer && s.canSpawn()) s.spawnCustomer(); if (S().customer?.job) s.takeJob();
    let it = S().stock.find(i => !i.done); if (!it) { const m = S().market.filter(i => !i.sold); it = m.map(i => s.buy(i.id)).find(Boolean) ?? m.map(i => s.buy(i.id, true)).find(Boolean); if (!it) { it = s.junkItem(); S().stock.push(it); } }
    const lvl = Object.values(S().tools).reduce((a, b) => a + b, 0) / 18; min += (it.stages.length * .5 + 2 + it.faults.length * .75 + .8) * (1 - .4 * lvl); it.scores = [1]; s.finishItem(it); seen.push(it.type);
    if (it.job) assert(s.returnJob(it.id).pay > 0); else if (s.fitsOrder(it)) { s.sell(it.id, S().order.pay); S().order = null; } else s.toShelf(it.id);
    if (!S().customer) s.spawnCustomer(); const c = S().customer; if (c?.item) s.sell(c.item, c.offer); assert(S().coins >= 0, 'dług'); min += .3; items++;
    const g = goals()[0]; if (g && S().coins >= g[1] + 60) { s.buyUpgrade(...g[0]); firstUp ||= min; } if (s.canNextDay()) s.nextDay();
  }
  assert(items < 2000, 'nie da się wszystkiego odblokować'); hours.push([min / 60, items, firstUp]); uniq.push(new Set(seen.slice(0, 12)).size); jobs.push(Object.values(S().story).reduce((a, b) => a + b, 0)); assert.equal(S().cats.length, CATEGORIES.length); for (let i = 2; i < 40; i++) assert(seen[i] !== seen[i - 1] || seen[i] !== seen[i - 2], 'trzy razy to samo pod rząd: ' + seen.slice(0, i + 1));
}
const mid = a => a.sort((x, y) => x - y)[20]; console.log(`różnych przedmiotów wśród pierwszych 12: mediana ${mid(uniq)}, najmniej ${uniq[0]}; rozdziały historii: ${mid(jobs)} z 24`); assert(uniq[0] >= 8);
const med = k => hours.map(h => h[k]).sort((a, b) => a - b)[20]; console.log(`pełne odblokowanie: mediana ${med(0).toFixed(1)} h, ${med(1)} przedmiotów; pierwsze ulepszenie po ${med(2).toFixed(1)} min`);
s.reset(); s.S.shelf = [0, 1, 2, 3, 4].map(() => { const i = s.makeItem('waga'); i.scores = [1]; s.finishItem(i); return i; }); const r = s.away(864e5); assert.equal(r.length, 3); assert.equal(s.away(6e4), null);
s.S.coins = 0; s.S.stock = []; s.S.shelf = []; assert(s.buy(s.S.market.find(i => !i.sold).id, true)?.owed > 0 && !s.buy(s.S.market.find(i => !i.sold).id, true), 'na kreskę tylko jedna rzecz'); s.S.market.forEach(i => i.sold = 0); s.S.stock = []; assert(s.canJunk() && s.junkItem().price === 0);
// usterki: 2–4, każda w innej części i innego rodzaju
for (const d of ITEMS) for (let k = 0; k < 50; k++) { const f = s.makeItem(d.id).faults; assert(f.length >= 2 && f.length <= 4 && new Set(f.map(x => x.k)).size === f.length && new Set(f.map(x => x.p)).size === f.length); }
// zapis z poprzedniej wersji: monety, album i gotowe rzeczy zostają, niedokończone dostają nowy mechanizm
const old = { v: 1, uid: 9, coins: 777, day: 5, worked: 0, tut: 9, cats: ['kuchnia', 'dom'], tools: { wash: 2 }, decor: ['kot'], market: [{ id: 1, type: 'radio', seed: 3, stages: ['wash', 'open', 'repair', 'close', 'polish'], broken: ['a'], lost: {}, scores: [], price: 9, value: 20, story: 0, at: 0 }], stock: [{ id: 2, type: 'toster', seed: 4, stages: ['wash', 'strip', 'open', 'repair', 'close', 'paint', 'polish'], broken: ['a'], lost: { a: 1 }, scores: [1], price: 9, value: 20, story: 0, at: 3, prog: { s: 'repair', out: ['a'] } }], shelf: [{ id: 3, type: 'budzik', seed: 5, stages: ['wash', 'open', 'repair', 'close', 'polish'], broken: ['b'], scores: [1], stars: 3, done: true, at: 5, price: 9, value: 20, story: 0 }], album: { budzik: { n: 1, best: 3, top: 90, snap: { id: 3, type: 'budzik', seed: 5, stages: ['wash', 'polish'], broken: [], scores: [1], stars: 3, done: true, at: 2, story: 0 } } }, stats: { sold: 4, restored: 6, earned: 900, bought: 3 }, last: Date.now() };
mem[s.KEY] = JSON.stringify(old); s.load(); const Z = s.S; assert.equal(Z.coins, 777); assert.equal(Z.tools.wash, 2); assert.equal(Z.tools.polish, 0); assert.equal(Z.shelf[0].stars, 3); assert(!Z.shelf[0].stages.includes('polish') && Z.album.budzik.snap.faults); assert(Z.stock[0].at === 0 && !Z.stock[0].prog && Z.stock[0].faults.length >= 2 && Z.stock[0].strip && Z.stock[0].stages.includes('parts') && !Z.stock[0].broken); assert(Z.market[0].faults.length >= 2);
assert(Z.cats.includes('antyk') && Z.cats.includes('technika') && !Z.cats.includes('skarby'), 'kategorie po naprawach');
// zapis z wersji 8: etapy na całej rzeczy zamieniają się w pracę nad częściami, a to, co zrobione, zostaje zrobione
{ const w = s.S, mk = (id, at, prog, o = {}) => ({ ...s.makeItem('budzik'), id, strip: undefined, rust: undefined, pre: undefined, stages: ['wash', 'strip', 'rust', 'open', 'repair', 'close', 'paint'], at, prog, ...o }), F = s.makeItem('budzik').faults; w.stock = [mk(901, 2, null), mk(902, 4, { s: 'repair', out: [], known: [], fixed: [F[0].p], ok: [], job: null, step: 0, q: [], wrong: 0 }, { faults: F }), mk(903, 7, null, { done: true, stars: 3 })]; mem[s.KEY] = JSON.stringify(w); s.load(); const [a, b, c] = [901, 902, 903].map(id => s.S.stock.find(i => i.id === id)); for (const i of [a, b, c]) assert.deepEqual(i.stages, ['open', 'parts', 'repair', 'close']); assert(a.at === 0 && a.pre.wash && a.pre.strip && !a.pre.rust && a.strip && a.rust === 'rust'); assert(b.at === 1 && b.pre.rust && !b.pre.paint && !b.faults.some(f => f.p === F[0].p)); assert(c.done && c.at === 4); }
console.log('OK');
