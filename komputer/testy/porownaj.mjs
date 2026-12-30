// Rozgrywa prawdziwy js/state.js z tym samym losem co rdzeń w C++ i zapisuje każdy ruch, jego wynik i skrót stanu. gra.cpp powtarza ruchy i porównuje.
// node testy/porownaj.mjs plik_wyjściowy [ziarno numer]   (z dwoma ostatnimi: wypisuje stan po danym ruchu, do szukania różnic)
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
process.env.TZ = 'UTC'; const HERE = path.dirname(fileURLToPath(import.meta.url)), DANE = path.join(HERE, '../dane'), [OUT, ONLY, AT] = process.argv.slice(2);
/* ---------- los jak w DzMath.h ---------- */
let hi = 0, lo = 0; const M = (1n << 64n) - 1n;
const step = () => { let h = hi, l = lo; [h, l] = [h ^ (h << 13 | l >>> 19), l ^ l << 13]; [h, l] = [h ^ h >>> 7, l ^ (l >>> 7 | h << 25)]; [h, l] = [h ^ (h << 17 | l >>> 15), l ^ l << 17]; hi = h >>> 0; lo = l >>> 0; };
const seed = n => { let s = 0x9E3779B97F4A7C15n ^ (BigInt(n) * 0xBF58476D1CE4E5B9n & M); s ||= 1n; hi = Number(s >> 32n); lo = Number(s & 0xFFFFFFFFn); for (let i = 0; i < 4; i++) step(); };
Math.random = () => { step(); return (hi * 2097152 + (lo >>> 11)) / 9007199254740992; };
let NOW = Date.UTC(2026, 11, 30, 20); const D0 = Date; globalThis.Date = class extends D0 { constructor(...a) { a.length ? super(...a) : super(NOW); } static now() { return NOW; } };
const mem = {}; globalThis.localStorage = { getItem: k => mem[k] ?? null, setItem: (k, v) => { mem[k] = v; } };
const s = await import('../../js/state.js'), { CUSTOMERS } = await import('../../js/data/customers.js'), { ITEMS, itemById, CATEGORIES } = await import('../../js/data/items.js'), { TOOLS, DECOR } = await import('../../js/data/upgrades.js'), { COLLECTIONS, TRAITS } = await import('../../js/data/zdarzenia.js'), M3 = await import('../../js/mech.js').catch(() => null);
s.setPool(t => JSON.parse(fs.readFileSync(`${DANE}/przepisy/${t}.json`, 'utf8')).usterki);
/* ---------- skrót stanu ---------- */
const dv = new DataView(new ArrayBuffer(8));
const canon = x => { if (x == null) return 'n'; switch (typeof x) { case 'boolean': return x ? 't' : 'f'; case 'number': if (Number.isInteger(x)) return String(x); dv.setFloat64(0, x); return 'x' + dv.getBigUint64(0).toString(16).padStart(16, '0'); case 'string': return `"${x}"`; } return Array.isArray(x) ? `[${x.map(canon).join()}]` : `{${Object.keys(x).filter(k => x[k] != null && typeof x[k] !== 'function').sort().map(k => k + ':' + canon(x[k])).join()}}`; };
const hash = t => { let a = 2166136261, b = 5381; for (const c of Buffer.from(t, 'utf8')) { a = Math.imul(a ^ c, 16777619); b = Math.imul(b, 33) + c | 0; } return (a >>> 0).toString(16).padStart(8, '0') + (b >>> 0).toString(16).padStart(8, '0'); };
/* ---------- ruchy: to samo robi js/main.js ---------- */
const S = () => s.S, stock = id => S().stock.find(i => i.id === id), iso = () => new D0(NOW).toISOString().slice(0, 10);
const goals = () => [...TOOLS.map(t => ['tool', t.id]), ['shelf', ''], ['paint', ''], ...DECOR.map(d => ['decor', d.id])];
const OP = {
  start: n => { seed(n); delete mem[s.KEY]; s.load(); }, czas: ms => { NOW += ms; return iso(); }, buy: (id, c) => s.buy(id, c), junk: () => { if (!s.canJunk()) return false; S().stock.push(s.junkItem()); return true; }, day: () => s.nextDay(),
  slady: (id, n) => { const i = stock(id); i.clue = { ...i.clue, got: n }; }, kolor: (id, c, part) => { const i = stock(id); i.color = c; (i.colors ??= {})[part] = c; }, finish: (id, how) => s.setFinish(stock(id), how), done: (id, sc) => { const i = stock(id); i.scores = sc; return s.finishItem(i); },
  takejob: () => { const i = s.takeJob(); if (!i) return false; S().lastWho = i.job.who; return true; }, givejob: id => s.returnJob(id), shelf: id => s.toShelf(id), deliver: id => { const o = S().order, i = [...S().stock, ...S().shelf].find(i => i?.id === id); if (!i || !s.fitsOrder(i)) return null; const r = s.sell(id, o.pay); S().order = null; return r; }, skip: () => { S().order = null; },
  spawn: () => s.spawnCustomer(), accept: () => { const c = S().customer; return s.sell(c.item, c.offer); }, dismiss: () => s.dismiss(), guess: (id, w) => s.guess(id, w), hot: (id, how) => s.settleHot(id, how), parcel: () => s.openParcel(), back: id => s.sendBack(id), night: () => s.nightJob(),
  takenight: () => { const i = s.takeNight(); if (!i) return false; S().stock = [i, ...S().stock.filter(x => x !== i)]; return true; }, givenight: id => s.returnNight(id), sets: () => s.claimSets(), vise: id => s.keepVise(id), up: (k, id) => s.buyUpgrade(k, id),
  zapis: ms => { s.save(); NOW += ms; const r = s.load(); return [r, s.newCats]; }, wczytaj: (raw, n) => { seed(n); mem[s.KEY] = raw; const r = s.load(); return [r, s.newCats]; }, reset: () => s.reset(), monety: n => { S().coins = n; }, nic: () => { },
  // Wszystkie wyliczenia naraz: wyceny, oferty, ceny ulepszeń, postęp kolekcji, dostępność ruchów
  pytaj: k => { const c = CUSTOMERS[k % CUSTOMERS.length]; return { rzeczy: [...S().stock, ...S().shelf, ...S().market].filter(Boolean).map(i => [s.nameOf(i), s.estimate(i), s.creditPrice(i), s.cluePay(i), s.hotPay.oddaj(i), s.hotPay.handlarz(i), s.marksOf(i), i.clue ? s.suspects(i) : [], s.fitsOrder(i), s.hasColor(i, k % 5), s.offerFor(i, c, k % 5)]), ceny: goals().map(g => s.upgradeCost(...g) ?? -1), zestawy: COLLECTIONS.map(s.progressOf), noc: s.nightJob(), rozdzialy: CUSTOMERS.map(s.chapter), reszta: [s.decorMul(), s.colorsOpen(), s.shelfSize(), s.hasDebt(), s.canJunk(), s.canNextDay(), s.canJob(), s.canSpawn(), s.openItems().map(d => d.id)] }; },
  // Każda rzecz, każda liczba gwiazdek i wykończenie, każdy klient
  siatka: () => ITEMS.map(d => { const o = [s.stagesOf(d)]; for (const stars of [1, 2, 3]) for (const finish of [null, 'nowe', 'patyna']) for (const color of [null, 2]) { const i = { type: d.id, value: d.value * (stars === 2 ? 2.2 : 1), price: Math.round(d.value / 2), stars, finish, color, old: 1, rare: stars === 2, done: true }; o.push(s.estimate(i), s.creditPrice(i), ...CUSTOMERS.map((c, k) => s.offerFor(i, c, k))); } return o; }),
  usterki: () => M3 && Object.keys(M3.FAULTS).flatMap(f => Object.keys(M3.KINDS).map(k => [M3.STEPS(f, k).map(x => [x.g, x.tool ?? '']), M3.faultText(f, k)])),
};
const lines = []; let every = 1, count = 0, run = 0;
function op(name, ...a) { const r = OP[name](...a) ?? null, full = count++ % every === 0; if (ONLY && +ONLY === run && +AT === count - 1) { console.log(canon(r) + '\n' + canon(S())); process.exit(0); } if (OUT) lines.push(JSON.stringify([name, a, hash(canon(r)), full ? hash(canon(S())) : ''])); return r; }

/* ---------- gracz ---------- */
const mul = a => () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
function play(n, nights) {
  run = n; count = 0; every = 1; const R = mul(n), any = a => a[R() * a.length | 0], p = x => R() < x; op('start', n, NOW); if (p(.5)) op('monety', 3000);
  for (let d = 0; d < nights; d++) {
    if (count > 150) every = 25; op('czas', p(.7) ? 864e5 : 6e5); if (p(.5)) op('pytaj', R() * 60 | 0); op('night'); if (p(.4)) op('takenight'); if (p(.6)) op('parcel');
    for (let k = 0; k < 3; k++) { const free = S().market.filter(i => !i.sold); if (free.length && p(.7)) op('buy', any(free).id, p(.2)); } if (p(.4)) op('junk');
    for (const i of S().stock.filter(i => !i.done && p(.75))) {
      if (i.clue && p(.8)) op('slady', i.id, 1 + (R() * 3 | 0)); if (p(.6)) op('finish', i.id, p(.5) ? 'patyna' : 'nowe'); if (i.strip && p(.6)) op('kolor', i.id, S().order?.color != null && p(.5) ? S().order.color : R() * s.colorsOpen() | 0, 'korpus');
      op('done', i.id, Array.from({ length: 1 + (R() * 5 | 0) }, () => Math.round((.6 + R() * .4) * 1000) / 1000));
    }
    if (p(.5)) op('sets');
    for (const i of S().stock.filter(i => i.done)) {
      if (i.job) op('givejob', i.id); else if (i.night) op('givenight', i.id); else if (i.letter != null && p(.8)) op('back', i.id); else if (i.hot && p(.8)) op('hot', i.id, any(['oddaj', 'handlarz', 'cicho'])); else if (i.clue && p(.8)) op('guess', i.id, p(.5) ? i.clue.who : any(Object.keys(TRAITS)));
      else if (s.fitsOrder(i)) op('deliver', i.id); else if (i.type === 'imadlo' && p(.5)) op('vise', i.id); else op('shelf', i.id);
    }
    for (let k = 0; k < 4; k++) { if (!S().customer && s.canSpawn()) op('spawn'); const c = S().customer; if (!c) continue; if (p(.2)) op('dismiss'); else if (c.job) { if (!op('takejob')) op('dismiss'); } else op('accept'); }
    if (p(.15)) op('skip'); if (p(.5)) op('up', ...any(goals())); if (p(.12)) op('zapis', any([5e3, 13e5, 4e6, 9e8])); if (s.canNextDay()) op('day');
  }
  op('zapis', 1e3);
}
/* ---------- zapisy z telefonu, także stare ---------- */
function old(n) {
  run = n; count = 0; every = 1; op('start', n, NOW); const add = (raw, k) => { op('wczytaj', typeof raw === 'string' ? raw : JSON.stringify(raw), n * 100 + k); op('pytaj', k); op('zapis', 13e5); op('day'); op('pytaj', k + 1); };
  add({ v: 1, uid: 9, coins: 777, day: 5, worked: 0, tut: 9, cats: ['kuchnia', 'dom'], tools: { wash: 2 }, decor: ['kot'], market: [{ id: 1, type: 'radio', seed: 3, stars: 0, old: 1, stages: ['wash', 'open', 'repair', 'close', 'polish'], broken: ['a'], lost: {}, scores: [], price: 9, value: 20, story: 0, at: 0 }], stock: [{ id: 2, type: 'toster', seed: 4, stars: 0, old: 2, stages: ['wash', 'strip', 'open', 'repair', 'close', 'paint', 'polish'], broken: ['a'], lost: { a: 1 }, scores: [1], price: 9, value: 20, story: 0, at: 3, prog: { s: 'repair', out: ['a'] } }], shelf: [{ id: 3, type: 'budzik', seed: 5, old: 3, stages: ['wash', 'open', 'repair', 'close', 'polish'], broken: ['b'], scores: [1], stars: 3, done: true, at: 5, price: 9, value: 20, story: 0 }], album: { budzik: { n: 1, best: 3, top: 90, snap: { id: 3, type: 'budzik', seed: 5, old: 3, stages: ['wash', 'polish'], broken: [], scores: [1], stars: 3, done: true, at: 2, story: 0, value: 20, price: 9 } } }, stats: { sold: 4, restored: 6, earned: 900, bought: 3 }, last: NOW }, 1);
  // wersja 8: czyszczenie i malowanie całej rzeczy naraz, w każdym możliwym etapie
  for (const type of ['budzik', 'katana', 'klodka', 'reka']) for (const k of [0, 3]) { const w = JSON.parse(JSON.stringify(S())), all = ['wash', 'strip', k ? 'bath' : 'rust', 'open', 'repair', 'close', 'paint'].filter(x => !itemById[type].nopaint || !['strip', 'paint'].includes(x)), end = all.length; w.uid = Math.max(990, w.uid); w.stock = [0, 1, 2, 3].map(j => { const i = { ...s.makeItem(type), id: 901 + j, stages: all, at: Math.min(j + k, end - 1), hidden: j % 2 ? 'rust' : null, prog: null }; delete i.strip; delete i.rust; if (all[i.at] === 'repair') i.prog = { s: 'repair', out: [], known: [], fixed: [i.faults[0].p], ok: [], job: null, step: 0, q: [], wrong: 0 }; if (i.at === end - 1 && k) { i.done = true; i.stars = 3; i.at = end; } return i; }); add(w, 2 + k); }
  // wersja 10: części, których już nie ma
  { const w = JSON.parse(JSON.stringify(S())), X = [{ p: 'stara', k: 'dry' }, { p: 'a', k: 'worn' }], rep = fixed => ({ s: 'repair', out: [], known: [], fixed, ok: [], job: 'stara', step: 1, q: [], wrong: 0 }), mk = (id, at, prog, faults = X) => ({ ...s.makeItem('budzik'), id, prog, faults, at }); w.uid = Math.max(990, w.uid); w.stock = [mk(911, 0, null), mk(912, 2, rep(['a'])), mk(914, 3, null), mk(915, 4, null)]; delete w.mech; add(w, 6); }
  for (const bad of ['', 'null', '{', '[]', '{"v":2}', '"x"', '{"v":1']) add(bad, 7); op('reset');
}
function fixed() { run = 0; count = 0; every = 1; op('start', 1, NOW); op('siatka'); op('usterki'); for (let k = 0; k < 8; k++) { op('wczytaj', JSON.stringify({ v: 1, cats: CATEGORIES.slice(0, k + 1).map(c => c.id), stats: { restored: CATEGORIES[k].at + 2 }, decor: DECOR.slice(0, k % 7).map(d => d.id), sets: k > 4 ? ['zamki'] : [], paints: k % 4, last: NOW }), k); op('siatka'); for (let d = 0; d < 30; d++) { op('czas', 864e5); op('night'); } } }
/* ---------- tempo, jak w tests/economy.mjs ---------- */
function pace(n) {
  seed(n); s.reset(); let min = 0, items = 0, firstUp = 0; const left = () => goals().map(g => [g, s.upgradeCost(...g)]).filter(g => g[1] != null).sort((a, b) => a[1] - b[1]);
  while (left().length && items < 2000) {
    if (!S().customer && s.canSpawn()) s.spawnCustomer(); if (S().customer?.job) OP.takejob();
    let it = S().stock.find(i => !i.done); if (!it) { const m = S().market.filter(i => !i.sold); it = m.map(i => s.buy(i.id)).find(Boolean) ?? m.map(i => s.buy(i.id, true)).find(Boolean); if (!it) { it = s.junkItem(); S().stock.push(it); } }
    const lvl = Object.values(S().tools).reduce((a, b) => a + b, 0) / 18; min += (it.stages.length * .5 + 2 + it.faults.length * .75 + .8) * (1 - .4 * lvl); it.scores = [1]; s.finishItem(it);
    if (it.job) s.returnJob(it.id); else if (s.fitsOrder(it)) OP.deliver(it.id); else s.toShelf(it.id);
    if (!S().customer) s.spawnCustomer(); const c = S().customer; if (c?.item) s.sell(c.item, c.offer); min += .3; items++;
    const g = left()[0]; if (g && S().coins >= g[1] + 60) { s.buyUpgrade(...g[0]); firstUp ||= min; } if (s.canNextDay()) s.nextDay();
  }
  return [min, items, firstUp];
}
fixed(); for (let n = 1; n <= 24; n++) play(n, n % 3 ? 14 : 40); for (let n = 101; n <= 106; n++) old(n);
if (OUT) { for (let n = 1; n <= 40; n++) lines.push(JSON.stringify(['tempo', [n], hash(canon(pace(n))), ''])); fs.writeFileSync(OUT, lines.join('\n') + '\n'); console.log(`js/state.js: ${lines.length} ruchów i wyliczeń`); }
