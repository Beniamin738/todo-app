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
    const lvl = Object.values(S().tools).reduce((a, b) => a + b, 0) / 18; min += (it.stages.length * .55 + 1) * (1 - .5 * lvl); it.scores = [1]; s.finishItem(it); if (s.fitsOrder(it)) { s.sell(it.id, S().order.pay); S().order = null; } else s.toShelf(it.id); const c = s.spawnCustomer(); if (c) s.sell(c.item, c.offer); min += .3; items++;
    const g = goals()[0]; if (g && S().coins >= g[1] + 60) { s.buyUpgrade(...g[0]); firstUp ||= min; } if (s.canNextDay()) s.nextDay();
  }
  assert(items < 2000, 'nie da się wszystkiego odblokować'); hours.push([min / 60, items, firstUp]);
}
const med = k => hours.map(h => h[k]).sort((a, b) => a - b)[20]; console.log(`pełne odblokowanie: mediana ${med(0).toFixed(1)} h, ${med(1)} przedmiotów; pierwsze ulepszenie po ${med(2).toFixed(1)} min`);
s.reset(); s.S.shelf = [0, 1, 2, 3, 4].map(() => { const i = s.makeItem('waga'); i.scores = [1]; s.finishItem(i); return i; }); const r = s.away(864e5); assert.equal(r.length, 3); assert.equal(s.away(6e4), null);
s.S.coins = 0; s.S.market.forEach(i => i.sold = 0); s.S.stock = []; assert(s.canJunk() && s.junkItem().price === 0);
console.log('OK');
