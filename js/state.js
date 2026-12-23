// Stan gry i ekonomia. Bez dostępu do ekranu, żeby dało się to testować w Node.
import { ITEMS, itemById, CATEGORIES, COLORS } from './data/items.js';
import { CUSTOMERS, customerById, ORDER_LINES, JOB_DONE } from './data/customers.js';
import { TOOLS, SHELF, PAINTS, DECOR, DECOR_BONUS } from './data/upgrades.js';

export const KEY = 'drugie-zycie-v1';
export const STOCK_MAX = 6;
const pick = a => a[Math.random() * a.length | 0], chance = p => Math.random() < p;
export let S;

export const colorsOpen = () => Math.min(COLORS.length, PAINTS.start + S.paints * PAINTS.step);
export const shelfSize = () => SHELF.start + S.shelves;
export const decorMul = () => 1 + S.decor.length * DECOR_BONUS;
export const openItems = () => ITEMS.filter(d => S.cats.includes(d.cat));
export const nameOf = i => i.rare ? itemById[i.type].rareName : itemById[i.type].name;

/* ---------- przedmioty ---------- */
const pools = {}; // jakie usterki mogą trafić się w danym modelu; wypełniane przy pierwszym użyciu
export let pool = () => [['a', 'worn'], ['b', 'dry'], ['c', 'bent'], ['d', 'dust'], ['e', 'tune']].map(([id, k]) => ({ id, kinds: [k] })); export const setPool = f => { pool = t => pools[t] ??= f(t); };
const TUT = [{ p: 'posr', k: 'dry' }, { p: 'slimak', k: 'worn' }];
// 3–5 usterek, każda innego rodzaju i w innej części
export function makeFaults(d) {
  const n = 3 + (d.value > 157) + (d.value > 270), P = pool(d.id); let best = [];
  for (let t = 0; t < 40 && best.length < n; t++) { const out = []; for (const k of [...new Set(P.flatMap(p => p.kinds))].sort(() => Math.random() - .5)) { const o = P.filter(p => p.kinds.includes(k) && !out.some(f => f.p === p.id)); if (o.length && out.length < n) out.push({ p: pick(o).id, k }); } if (out.length > best.length) best = out; }
  return best;
}
export function makeItem(type, { junk = false, tutorial = false, strip, rare = !junk && !tutorial && chance(.05) } = {}) {
  const d = itemById[type], st = !d.nopaint && (strip ?? (!tutorial && chance(.35))), ru = !tutorial && chance(.35), faults = tutorial ? TUT.map(f => ({ ...f })) : makeFaults(d);
  const stages = ['wash', ...(st ? ['strip'] : []), ...(ru ? ['rust'] : []), 'open', 'repair', 'close', ...(st ? ['paint'] : [])];
  const margin = .7 + .15 * (st + ru) + .07 * faults.length + Math.random() * .16 - .08, value = Math.round(d.value * (.9 + Math.random() * .2) * (rare ? 2.2 : 1) * (junk ? .55 : 1));
  const hide = [st && 'strip', ru && 'rust'].filter(Boolean);
  return { id: ++S.uid, type, seed: Math.random() * 1e5 | 0, rare, junk, stages, faults, hidden: hide.length && chance(.4) ? pick(hide) : null, old: Math.random() * 8 | 0, color: null, value, price: junk || tutorial ? 0 : Math.max(5, Math.round(value / (1 + margin))), at: 0, scores: [], prog: null, stars: 0, story: Math.random() * d.stories.length | 0, tutorial };
}
// Los z wagami: rzadziej to, co było ostatnio na stole, częściej to, czego jeszcze nie było
const weigh = d => (S.recent.includes(d.id) ? .06 : 1) * (S.album[d.id] ? 1 / (1 + .35 * S.album[d.id].n) : 2.2);
const draw = a => { let r = Math.random() * a.reduce((s, d) => s + weigh(d), 0); for (const d of a) if ((r -= weigh(d)) < 0) return d; return a.at(-1); };
export const LOTS = 4;
export function newMarket() {
  const pool = openItems(), out = [], cats = new Set(); if (S.order && chance(.6)) { out.push(makeItem(S.order.type, { strip: S.order.color != null ? true : undefined })); cats.add(itemById[S.order.type].cat); }
  while (out.length < LOTS) { let p = pool.filter(d => !out.some(o => o.type === d.id)); if (!p.length) p = pool; const q = p.filter(d => !cats.has(d.cat)), d = draw(q.length ? q : p); cats.add(d.cat); out.push(makeItem(d.id)); }
  S.market = out.sort(() => Math.random() - .5);
}
// Na kreskę: biorę bez pieniędzy, płacę 20% więcej po sprzedaży. Jedna taka rzecz naraz.
export const creditPrice = i => Math.ceil(i.price * 1.2), hasDebt = () => [...S.stock, ...S.shelf].some(i => i?.owed);
export function buy(id, credit) {
  const i = S.market.find(x => x.id === id); if (!i || i.sold || S.stock.length >= STOCK_MAX || (credit ? hasDebt() : S.coins < i.price)) return;
  const n = { ...i }; if (credit) n.price = n.owed = creditPrice(i); else S.coins -= i.price; i.sold = true; S.stats.bought++; S.stock.push(n); return n;
}
export function junkItem() { return makeItem(draw(openItems().filter(d => !S.recent.slice(0, 2).includes(d.id))).id, { junk: true }); }
export const canJunk = () => !S.stock.some(i => i.junk && !i.done) && S.stock.length < STOCK_MAX;
export const canNextDay = () => S.worked > 0 || S.market.every(i => i.sold);
export function nextDay() { S.day++; S.worked = 0; newMarket(); if (!S.order && S.stats.sold >= 1) newOrder(); }
export function newOrder() {
  const d = pick(openItems()), color = !d.nopaint && chance(.5) ? Math.random() * colorsOpen() | 0 : null;
  S.order = { type: d.id, color, line: pick(ORDER_LINES), pay: Math.round(d.value * (color != null ? 1.75 : 1.5) * decorMul()) };
}
export const fitsOrder = i => !!(S.order && i.done && i.type === S.order.type && (S.order.color == null || (i.color ?? -1) === S.order.color));

export function finishItem(i) {
  const avg = i.scores.reduce((a, b) => a + b, 0) / Math.max(1, i.scores.length);
  i.stars = avg >= .93 ? 3 : avg >= .8 ? 2 : 1; i.done = true; i.prog = null; i.at = i.stages.length; S.worked++; S.stats.restored++;
  const a = S.album[i.type] ??= { n: 0, best: 0, top: 0 }; a.n++; if (i.rare) a.rare = 1;
  if (!a.snap || i.stars >= a.best || i.rare) a.snap = { ...i, prog: null }; a.best = Math.max(a.best, i.stars);
  S.recent = [i.type, ...S.recent.filter(t => t !== i.type)].slice(0, Math.max(1, Math.min(6, openItems().length - 3))); return unlock();
}

// Kolejne źródła towaru po odpowiedniej liczbie napraw
export function unlock() { const n = CATEGORIES.filter(c => S.stats.restored >= c.at && !S.cats.includes(c.id)); for (const c of n) { S.cats.push(c.id); freshStock(c.id); } return n; }

/* ---------- zlecenia ---------- */
export const chapter = c => { const n = S.story[c.id] ?? 0, h = c.story[n]; return h && S.cats.includes(itemById[h.type].cat) ? { ...h, n } : null; };
const jobPay = i => Math.round(i.value * .62 * decorMul());
export const canJob = () => S.stock.length < STOCK_MAX && S.stock.filter(i => i.job).length < 2;
function newJob() {
  const free = CUSTOMERS.filter(c => !S.stock.some(i => i.job?.who === c.id) && S.lastWho !== c.id), c = pick(free.filter(c => chapter(c) && !S.recent.slice(0, 2).includes(chapter(c).type)).length ? free.filter(c => chapter(c) && !S.recent.slice(0, 2).includes(chapter(c).type)) : free), h = chapter(c);
  const i = makeItem(h ? h.type : draw(openItems()).id, { rare: false }); i.price = 0; i.job = { who: c.id, pay: jobPay(i), ch: h?.n ?? null };
  return S.customer = { type: c.id, job: i, offer: i.job.pay, line: h ? h.in : pick(c.jobs) };
}
export function takeJob() { const c = S.customer; if (!c?.job || !canJob()) return; S.stock.push(c.job); S.customer = null; return c.job; }
// Oddanie zlecenia: za trzy gwiazdki napiwek
export function returnJob(id) {
  const i = S.stock.find(x => x.id === id); if (!i?.job || !i.done) return; const c = customerById[i.job.who], h = i.job.ch != null ? c.story[i.job.ch] : null, tip = i.stars === 3 ? Math.round(i.job.pay * .15) : 0;
  S.stock = S.stock.filter(x => x !== i); S.coins += i.job.pay + tip; S.stats.jobs++; S.stats.earned += i.job.pay + tip; if (h) S.story[c.id] = i.job.ch + 1; return { c, i, tip, pay: i.job.pay, line: h ? h.out : pick(JOB_DONE), last: !!h && i.job.ch === c.story.length - 1 };
}

/* ---------- sprzedaż ---------- */
const starMul = [0, .82, .93, 1.08];
export const estimate = i => Math.round(i.value * starMul[i.stars] * decorMul());
export function offerFor(i, c, fav) {
  const d = itemById[i.type], shown = i.color ?? (d.nopaint ? -1 : i.old), m = c.base + c.bonus(i, d) + (fav === shown ? .08 : 0) + (S.lastSold.includes(i.type) ? 0 : .06);
  return Math.max(Math.ceil(i.price * 1.12) + 3, Math.round(estimate(i) * m * (.95 + Math.random() * .1)));
}
const forSale = () => S.shelf.filter(i => i && !fitsOrder(i));
export const canSpawn = () => forSale().length > 0 || (S.stats.sold > 0 && canJob());
export function spawnCustomer() {
  const items = forSale(); if (S.stats.sold && canJob() && (!items.length || chance(.38))) return newJob(); if (!items.length) return null;
  const c = pick(CUSTOMERS.filter(c => c.id !== S.lastWho)), fav = Math.random() * colorsOpen() | 0, scored = items.map(i => ({ i, w: 1 + 6 * Math.max(0, c.bonus(i, itemById[i.type])) }));
  let r = Math.random() * scored.reduce((a, b) => a + b.w, 0), t = scored[0].i; for (const s of scored) if ((r -= s.w) < 0) { t = s.i; break; }
  return S.customer = { type: c.id, item: t.id, offer: offerFor(t, c, fav), line: pick(c.lines), haggled: false };
}
export const dismiss = () => { S.lastWho = S.customer?.type ?? S.lastWho; S.customer = null; };
export function haggle() {
  const c = S.customer, d = customerById[c.type]; c.haggled = true;
  if (chance(d.haggle)) { c.offer = Math.ceil(c.offer * (1.1 + Math.random() * .1 + (d.extra ?? 0))); c.line = pick(['Niech stracę.', 'Uczciwie. Tyle mogę dołożyć.', 'Twarda sztuka. Zgoda.']); return 'up'; }
  if (chance(d.stay)) { c.line = pick(['Więcej nie ma i nie będzie.', 'To moja ostatnia oferta.']); return 'same'; }
  dismiss(); return 'gone';
}
export function sell(id, price) {
  const k = S.shelf.findIndex(i => i?.id === id), i = k >= 0 ? S.shelf[k] : S.stock.find(x => x.id === id); if (!i) return;
  if (k >= 0) S.shelf[k] = null; else S.stock = S.stock.filter(x => x.id !== id);
  S.coins += price - (i.owed ?? 0); S.lastSold = [i.type, ...S.lastSold].slice(0, 3); S.stats.sold++; S.stats.earned += price; const a = S.album[i.type]; if (a) a.top = Math.max(a.top, price); if (S.customer?.item === id) dismiss(); return i;
}
export function toShelf(id) { const n = shelfSize(); while (S.shelf.length < n) S.shelf.push(null); const k = S.shelf.indexOf(null), i = S.stock.find(x => x.id === id); if (k < 0 || !i?.done || i.job) return false; S.shelf[k] = i; S.stock = S.stock.filter(x => x.id !== id); return true; }

/* ---------- ulepszenia ---------- */
export function upgradeCost(kind, id) {
  if (kind === 'tool') return TOOLS.find(t => t.id === id).costs[S.tools[id]];
  if (kind === 'shelf') return SHELF.costs[S.shelves]; if (kind === 'paint') return PAINTS.costs[S.paints];
  if (kind === 'decor') return S.decor.includes(id) ? undefined : DECOR.find(c => c.id === id).cost;
}
export function buyUpgrade(kind, id) {
  const c = upgradeCost(kind, id); if (c == null || S.coins < c) return false; S.coins -= c;
  if (kind === 'tool') S.tools[id]++; else if (kind === 'shelf') S.shelves++; else if (kind === 'paint') S.paints++; else S.decor.push(id);
  return true;
}
function freshStock(cat) { let k = S.market.findIndex(i => i?.sold); if (k < 0) k = S.market.length < LOTS ? S.market.length : Math.random() * LOTS | 0; const it = makeItem(draw(ITEMS.filter(x => x.cat === cat)).id); S.market[k] = it; }

/* ---------- zapis ---------- */
function fresh() {
  S = { v: 1, uid: 0, coins: 160, day: 1, worked: 0, market: [], stock: [], shelf: [], tools: Object.fromEntries(TOOLS.map(t => [t.id, 0])), shelves: 0, paints: 0, cats: ['kuchnia'], decor: [], album: {}, order: null, customer: null, recent: [], lastSold: [], lastWho: null, story: {}, tut: 0, seen: {}, set: { sound: true, haptic: true }, last: Date.now(), stats: { sold: 0, restored: 0, earned: 0, bought: 0, jobs: 0 } };
  newMarket(); S.stock.push(makeItem('mlynek', { tutorial: true })); S.stock[0].old = 1;
}
let store; try { store = globalThis.localStorage; store?.getItem(KEY); } catch { store = null; }
export let saveOk = true;
export function save() { S.last = Date.now(); if (!store) return saveOk = false; try { store.setItem(KEY, JSON.stringify(S)); saveOk = true; } catch { saveOk = false; } }
export function load() {
  let raw; try { raw = JSON.parse(store?.getItem(KEY)); } catch { /* uszkodzony zapis */ }
  if (!raw || raw.v !== 1) { fresh(); return null; }
  const base = (fresh(), S); S = { ...base, ...raw, tools: { ...base.tools, ...raw.tools }, set: { ...base.set, ...raw.set }, stats: { ...base.stats, ...raw.stats } };
  migrate(); unlock(); return away(Date.now() - S.last);
}
// Zapisy z poprzedniej wersji: gotowe rzeczy zostają, a niedokończone zaczynają się od nowa z nowym mechanizmem
function migrate() {
  const old = i => i && !i.faults, done = i => { i.stages = i.stages.filter(s => s !== 'polish'); i.at = i.stages.length; i.prog = null; i.faults = []; delete i.broken; delete i.lost; };
  for (const i of [...S.shelf, ...Object.values(S.album).map(a => a.snap)]) if (old(i)) done(i);
  for (const i of [...S.stock, ...S.market]) if (old(i)) { if (i.done) { done(i); continue; } const n = makeItem(i.type, { junk: i.junk, tutorial: i.tutorial, strip: i.stages.includes('strip'), rare: i.rare }); Object.assign(i, { stages: n.stages, faults: n.faults, hidden: n.hidden, at: 0, prog: null, scores: [] }); delete i.broken; delete i.lost; }
}
export function reset() { const set = S.set; fresh(); S.set = set; save(); }
// Sprzedaż pod nieobecność: najwyżej 3 rzeczy, mniej więcej jedna na 20 minut.
export function away(ms) {
  const n = Math.min(3, Math.floor(ms / 12e5)); if (n < 1) return null; const sold = [];
  for (const i of S.shelf.filter(i => i && !fitsOrder(i)).slice(0, n)) { const price = Math.max(Math.ceil(i.price * 1.1) + 2, Math.round(estimate(i) * .92)); sell(i.id, price); sold.push({ i, price }); }
  if (sold.length) S.customer = null; return sold.length ? sold : null;
}
