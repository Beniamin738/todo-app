// Sprawdza ekonomię i symuluje, ile trwa pełne odblokowanie: node tests/economy.mjs
import assert from 'node:assert/strict';
const mem = {}; globalThis.localStorage = { getItem: k => mem[k] ?? null, setItem: (k, v) => { mem[k] = v; } };
const s = await import('../js/state.js'); const { CUSTOMERS } = await import('../js/data/customers.js'); const { ITEMS, CATEGORIES } = await import('../js/data/items.js'); const { TOOLS, DECOR } = await import('../js/data/upgrades.js');
s.load(); let lo = 9, sum = 0, n = 0;
s.S.cats = CATEGORIES.map(c => c.id);
for (const d of ITEMS) for (let k = 0; k < 400; k++) { const i = s.makeItem(d.id); for (const st of [.6, .85, 1]) { i.scores = [st]; s.finishItem(i); const c = CUSTOMERS[k % 5], p = s.offerFor(i, c, k % 5); lo = Math.min(lo, p / i.price); assert(p > i.price, 'sprzedaż ze stratą'); if (st === 1) { sum += p / i.price - 1; n++; } } }
const avg = sum / n; console.log(`zysk przy 3 gwiazdkach: średnio ${(avg * 100).toFixed(0)}%, najgorsza cena ${(lo * 100).toFixed(0)}% zakupu`); assert(avg > .6 && avg < 1.5);
const hours = [];
for (let run = 0; run < 40; run++) {
  s.reset(); let min = 0, items = 0, firstUp = 0; const S = () => s.S;
  const goals = () => [...TOOLS.map(t => ['tool', t.id]), ['shelf'], ['paint'], ...CATEGORIES.map(c => ['cat', c.id]), ...DECOR.map(d => ['decor', d.id])].map(g => [g, s.upgradeCost(...g)]).filter(g => g[1] != null).sort((a, b) => a[1] * (a[0][0] === 'cat' ? .4 : 1) - b[1] * (b[0][0] === 'cat' ? .4 : 1));
  while (goals().length && items < 2000) {
    let it = S().stock[0]; if (!it) { const m = S().market.filter(i => !i.sold && i.price <= S().coins).sort((a, b) => b.value - b.price - a.value + a.price)[0]; if (m) { S().coins -= m.price; m.sold = 1; it = m; } else it = s.junkItem(); S().stock.push(it); }
    const lvl = Object.values(S().tools).reduce((a, b) => a + b, 0) / 18; min += (it.stages.length * .5 + it.faults.length * .75 + .8) * (1 - .4 * lvl); it.scores = [1]; s.finishItem(it); if (s.fitsOrder(it)) { s.sell(it.id, S().order.pay); S().order = null; } else s.toShelf(it.id); const c = s.spawnCustomer(); if (c) s.sell(c.item, c.offer); min += .3; items++;
    const g = goals()[0]; if (g && S().coins >= g[1] + 60) { s.buyUpgrade(...g[0]); firstUp ||= min; } if (s.canNextDay()) s.nextDay();
  }
  assert(items < 2000, 'nie da się wszystkiego odblokować'); hours.push([min / 60, items, firstUp]);
}
const med = k => hours.map(h => h[k]).sort((a, b) => a - b)[20]; console.log(`pełne odblokowanie: mediana ${med(0).toFixed(1)} h, ${med(1)} przedmiotów; pierwsze ulepszenie po ${med(2).toFixed(1)} min`);
s.reset(); s.S.shelf = [0, 1, 2, 3, 4].map(() => { const i = s.makeItem('waga'); i.scores = [1]; s.finishItem(i); return i; }); const r = s.away(864e5); assert.equal(r.length, 3); assert.equal(s.away(6e4), null);
s.S.coins = 0; s.S.market.forEach(i => i.sold = 0); s.S.stock = []; assert(s.canJunk() && s.junkItem().price === 0);
// usterki: 3–5, każda w innej części i innego rodzaju
for (const d of ITEMS) for (let k = 0; k < 50; k++) { const f = s.makeItem(d.id).faults; assert(f.length >= 3 && f.length <= 5 && new Set(f.map(x => x.k)).size === f.length && new Set(f.map(x => x.p)).size === f.length); }
// zapis z poprzedniej wersji: monety, album i gotowe rzeczy zostają, niedokończone dostają nowy mechanizm
const old = { v: 1, uid: 9, coins: 777, day: 5, worked: 0, tut: 9, cats: ['kuchnia', 'dom'], tools: { wash: 2 }, decor: ['kot'], market: [{ id: 1, type: 'radio', seed: 3, stages: ['wash', 'open', 'repair', 'close', 'polish'], broken: ['a'], lost: {}, scores: [], price: 9, value: 20, story: 0, at: 0 }], stock: [{ id: 2, type: 'toster', seed: 4, stages: ['wash', 'strip', 'open', 'repair', 'close', 'paint', 'polish'], broken: ['a'], lost: { a: 1 }, scores: [1], price: 9, value: 20, story: 0, at: 3, prog: { s: 'repair', out: ['a'] } }], shelf: [{ id: 3, type: 'budzik', seed: 5, stages: ['wash', 'open', 'repair', 'close', 'polish'], broken: ['b'], scores: [1], stars: 3, done: true, at: 5, price: 9, value: 20, story: 0 }], album: { budzik: { n: 1, best: 3, top: 90, snap: { id: 3, type: 'budzik', seed: 5, stages: ['wash', 'polish'], broken: [], scores: [1], stars: 3, done: true, at: 2, story: 0 } } }, stats: { sold: 4, restored: 6, earned: 900, bought: 3 }, last: Date.now() };
mem[s.KEY] = JSON.stringify(old); s.load(); const Z = s.S; assert.equal(Z.coins, 777); assert.equal(Z.tools.wash, 2); assert.equal(Z.tools.polish, 0); assert.equal(Z.shelf[0].stars, 3); assert(!Z.shelf[0].stages.includes('polish') && Z.album.budzik.snap.faults); assert(Z.stock[0].at === 0 && !Z.stock[0].prog && Z.stock[0].faults.length >= 3 && Z.stock[0].stages.includes('strip') && !Z.stock[0].broken); assert(Z.market[0].faults.length >= 3);
console.log('OK');
