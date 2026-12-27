// Stan gry i ekonomia. Bez dostępu do ekranu, żeby dało się to testować w Node.
import { ITEMS, itemById, CATEGORIES, COLORS } from './data/items.js';
import { CUSTOMERS, customerById, ORDER_LINES, JOB_DONE } from './data/customers.js';
import { LETTERS, TRAITS, COLLECTIONS, COLLECT_BONUS } from './data/zdarzenia.js';
import { TOOLS, SHELF, PAINTS, DECOR, DECOR_BONUS } from './data/upgrades.js';

export const KEY = 'drugie-zycie-v1';
export const STOCK_MAX = 6;
const pick = a => a[Math.random() * a.length | 0], chance = p => Math.random() < p;
export let S;

export const colorsOpen = () => Math.min(COLORS.length, PAINTS.start + S.paints * PAINTS.step);
export const shelfSize = () => SHELF.start + S.shelves;
export const decorMul = () => 1 + S.decor.length * DECOR_BONUS + S.sets.length * COLLECT_BONUS;
export const openItems = () => ITEMS.filter(d => S.cats.includes(d.cat));
export const nameOf = i => { const d = itemById[i.type]; return i.odd && !i.done ? 'Nie wiadomo co' : i.rare ? d.rareName : d.variants?.[i.v]?.name ?? d.name; };

/* ---------- przedmioty ---------- */
const pools = {}; // jakie usterki mogą trafić się w danym modelu; wypełniane przy pierwszym użyciu
export let pool = () => [['a', 'worn'], ['b', 'dry'], ['c', 'bent'], ['d', 'dust'], ['e', 'tune']].map(([id, k]) => ({ id, kinds: [k] })); export const setPool = f => { pool = t => pools[t] ??= f(t); };
const TUT = [{ p: 'wal', k: 'dry' }, { p: 'docisk', k: 'worn' }], MECH = 11;
// 2–4 usterki, każda innego rodzaju i w innej części
export function makeFaults(d, n = 2 + (d.value > 157)) {
  const P = pool(d.id), must = P.filter(p => p.must); let best = [];
  for (let t = 0; t < 40 && best.length < n; t++) { const out = must.map(p => ({ p: p.id, k: p.must })); for (const k of [...new Set(P.flatMap(p => p.kinds))].sort(() => Math.random() - .5)) { if (out.some(f => f.k === k)) continue; const o = P.filter(p => p.kinds.includes(k) && !out.some(f => f.p === p.id)); if (o.length && out.length < n) out.push({ p: pick(o).id, k }); } if (out.length > best.length) best = out; }
  return best;
}
// Etapy są zawsze te same: rozbieranie, praca nad częściami, mechanizm, składanie. Ostrza dochodzą na końcu do kamienia.
export const stagesOf = d => ['open', 'parts', 'repair', 'close', ...(d.blade ? ['sharp'] : [])];
export function makeItem(type, { junk = false, tutorial = false, strip, rare = !junk && !tutorial && chance(.05), night = false } = {}) {
  const d = itemById[type], st = !d.nopaint && (strip ?? true), ru = night || (!tutorial && chance(d.blade ? .85 : .5)), rk = night || (S.stats.restored >= 3 && chance(d.blade ? .5 : .4)) ? 'bath' : 'rust', faults = tutorial ? TUT.map(f => ({ ...f })) : makeFaults(d, night ? 4 : undefined);
  const stages = stagesOf(d);
  const margin = .78 + .15 * ru + .07 * faults.length + Math.random() * .16 - .08, value = Math.round(d.value * (.9 + Math.random() * .2) * (rare ? 2.2 : 1) * (junk ? .55 : 1));
  const seen = S.album[type]?.v ?? [], fresh = (d.variants ?? []).map((_, k) => k).filter(k => !seen.includes(k)), v = !d.variants ? 0 : fresh.length && chance(.75) ? pick(fresh) : Math.random() * d.variants.length | 0;
  return { id: ++S.uid, v, type, seed: Math.random() * 1e5 | 0, rare, junk, stages, strip: st, rust: ru ? rk : null, faults, hidden: ru && !night && chance(.4) ? 'rust' : null, old: Math.random() * 8 | 0, color: null, value, price: junk || tutorial ? 0 : Math.max(5, Math.round(value / (1 + margin))), at: 0, scores: [], prog: null, stars: 0, story: Math.random() * d.stories.length | 0, tutorial };
}
// Los z wagami: rzadziej to, co było ostatnio na stole, częściej to, czego jeszcze nie było
const weigh = d => (S.recent.includes(d.id) ? .06 : 1) * (S.album[d.id] ? 1 / (1 + .35 * S.album[d.id].n) : 2.2);
const draw = a => { let r = Math.random() * a.reduce((s, d) => s + weigh(d), 0); for (const d of a) if ((r -= weigh(d)) < 0) return d; return a.at(-1); };
export const LOTS = 4;
export function newMarket() {
  const pool = openItems(), out = [], cats = new Set(); if (S.order && chance(.6)) { out.push(makeItem(S.order.type, { strip: S.order.color != null ? true : undefined })); cats.add(itemById[S.order.type].cat); }
  while (out.length < LOTS) { let p = pool.filter(d => !out.some(o => o.type === d.id)); if (!p.length) p = pool; const q = p.filter(d => !cats.has(d.cat)), d = draw(q.length ? q : p); cats.add(d.cat); out.push(makeItem(d.id)); }
  if (S.stats.restored >= 3) {
    const plain = out.filter(i => i.type !== S.order?.type && !i.rare).sort(() => Math.random() - .5);
    if (plain.length && chance(.3)) { const i = plain.pop(); i.hot = 1; i.price = Math.max(5, Math.round(i.price * .45)); }
    const odd = plain.filter(i => !S.odds.includes(i.type)); if (odd.length && chance(.38)) { const i = odd[0]; i.odd = 1; i.price = Math.max(5, Math.round(i.price * .75)); plain.splice(plain.indexOf(i), 1); }
    if (plain.length && chance(.45)) trace(plain[0]);
  }
  S.market = out.sort(() => Math.random() - .5);
}
// Zagadka: trzy ślady po dawnym właścicielu, odkrywane w trakcie pracy
export function trace(i) { i.clue = { who: pick(Object.keys(TRAITS)), got: 0 }; return i; }
export const marksOf = i => i.clue ? TRAITS[i.clue.who].slice(0, i.clue.got) : [];
export function suspects(i) { const w = i.clue.who, o = Object.keys(TRAITS).filter(k => k !== w), near = o.filter(k => TRAITS[k].filter((t, n) => t === TRAITS[w][n]).length), l = [w, ...near.sort((a, b) => (a.charCodeAt(1) * i.seed) % 7 - (b.charCodeAt(1) * i.seed) % 7).slice(0, 3)]; return l.sort((a, b) => (a.charCodeAt(0) * (i.seed + 3)) % 11 - (b.charCodeAt(0) * (i.seed + 3)) % 11); }
export const cluePay = i => Math.round(estimate(i) * 1.55);
export function guess(id, who) {
  const i = S.stock.find(x => x.id === id); if (!i?.done || !i.clue) return; const c = i.clue; if (c.who !== who) { delete i.clue; i.miss = 1; return { ok: false, who: c.who }; }
  const pay = cluePay(i); drop(i); gain(pay - (i.owed ?? 0), pay); S.stats.found++; return { ok: true, who, pay, i };
}
const drop = i => { S.stock = S.stock.filter(x => x !== i); }, gain = (c, e = c) => { S.coins += c; S.stats.earned += e; };
// Podejrzany towar: oddać, spytać Handlarza albo sprzedać po cichu i liczyć na szczęście
export const hotPay = { oddaj: i => Math.round(estimate(i) * .5), handlarz: i => Math.round(estimate(i) * .72) };
export function settleHot(id, how) {
  const i = S.stock.find(x => x.id === id); if (!i?.done || !i.hot) return; if (how === 'cicho') { if (!toShelf(id)) return; i.hot = 2; return { pay: 0 }; }
  const pay = hotPay[how](i); drop(i); gain(pay - (i.owed ?? 0), pay); S.stats.sold++; if (how === 'oddaj') S.stats.honest++; return { pay };
}
// Paczka od nieznajomego: list, darmowa rzecz i odpowiedź następnej nocy
export function openParcel() { const p = S.parcel; if (!p || S.stock.length >= STOCK_MAX) return; S.parcel = null; p.item.letter = p.l; S.stock.push(p.item); return p; }
export function sendBack(id) { const i = S.stock.find(x => x.id === id); if (!i?.done || i.letter == null) return; const pay = Math.round(estimate(i) * .85); drop(i); S.mail.push({ l: i.letter, pay, type: i.type }); S.stats.sent++; return { pay }; }
// Zlecenie nocy: jedna mocno zniszczona rzecz na każdy dzień kalendarza
export const today = (t = new Date()) => `${t.getFullYear()}-${String(t.getMonth() + 1).padStart(2, '0')}-${String(t.getDate()).padStart(2, '0')}`;
const dayHash = d => [...d].reduce((h, c) => (h * 31 + c.charCodeAt(0)) % 100003, 7);
export function nightJob() { if (S.stats.restored < 2) return null; const d = today(); if (S.night?.d !== d) { const o = openItems(), t = o[dayHash(d) % o.length]; S.night = { d, type: t.id, pay: Math.round(t.value * 1.9) }; } return S.night; }
export function takeNight() { const n = nightJob(); if (!n || n.taken || S.stock.length >= STOCK_MAX) return; const i = makeItem(n.type, { strip: true, rare: false, night: true }); i.price = 0; i.night = n.pay; n.taken = 1; S.stock.push(i); return i; }
export function returnNight(id) { const i = S.stock.find(x => x.id === id); if (!i?.done || !i.night) return; const pay = Math.round(i.night * (i.stars === 3 ? 1.15 : 1)); drop(i); gain(pay); S.stats.nights++; return { pay, i }; }
// Kolekcje
export const progressOf = c => { if (c.odd) return [Math.min(c.odd, S.odds.length), c.odd]; if (c.set) return [c.set.filter(t => S.album[t]).length, c.set.length]; const n = itemById[c.of].variants.length; return [Math.min(n, (S.album[c.of]?.v ?? []).length), n]; };
export function claimSets() { const l = COLLECTIONS.filter(c => { const [a, b] = progressOf(c); return a >= b && !S.sets.includes(c.id); }); for (const c of l) { S.sets.push(c.id); gain(c.gold); } return l; }
export function keepVise(id) { const i = S.stock.find(x => x.id === id); if (!i?.done || i.type !== 'imadlo' || S.vise) return false; S.coins = Math.max(0, S.coins - (i.owed ?? 0)); drop(i); S.vise = 1; return true; }
// Jak nowe czy z patyną: patyna zostawia starą farbę i rdzawy nalot, więc części tylko się myje
export function setFinish(i, how) { i.finish = how; if (how === 'patyna') { i.chip = i.strip; i.strip = false; i.rust = i.hidden = null; } }

// Na kreskę: biorę bez pieniędzy, płacę 20% więcej po sprzedaży. Jedna taka rzecz naraz.
export const creditPrice = i => Math.ceil(i.price * 1.2), hasDebt = () => [...S.stock, ...S.shelf].some(i => i?.owed);
export function buy(id, credit) {
  const i = S.market.find(x => x.id === id); if (!i || i.sold || S.stock.length >= STOCK_MAX || (credit ? hasDebt() : S.coins < i.price)) return;
  const n = { ...i }; if (credit) n.price = n.owed = creditPrice(i); else S.coins -= i.price; i.sold = true; S.stats.bought++; S.stock.push(n); return n;
}
export function junkItem() { return makeItem(draw(openItems().filter(d => !S.recent.slice(0, 2).includes(d.id))).id, { junk: true }); }
export const canJunk = () => !S.stock.some(i => i.junk && !i.done) && S.stock.length < STOCK_MAX;
export const canNextDay = () => S.worked > 0 || S.market.every(i => i.sold);
export function nextDay() {
  S.day++; S.worked = 0; const ev = []; for (const m of S.mail) { gain(m.pay); ev.push({ k: 'mail', ...m }); } S.mail = [];
  if (S.heat) { if (chance(.35)) { const fine = Math.min(S.coins, Math.round(S.heat * .5)); S.coins -= fine; ev.push({ k: 'kontrola', fine }); } S.heat = 0; }
  if (!S.parcel && S.stats.restored >= 3 && chance(.4)) { const l = [...LETTERS.keys()].filter(k => !S.letters.includes(k)); if (!l.length) { S.letters = []; l.push(...LETTERS.keys()); } const k = pick(l), i = makeItem(draw(openItems()).id, { rare: false }); i.price = 0; S.letters.push(k); S.parcel = { l: k, item: i }; ev.push({ k: 'paczka' }); }
  newMarket(); if (!S.order && S.stats.sold >= 1) newOrder(); return ev;
}
export function newOrder() {
  const d = pick(openItems()), color = !d.nopaint && chance(.5) ? Math.random() * colorsOpen() | 0 : null;
  S.order = { type: d.id, color, line: pick(ORDER_LINES), pay: Math.round(d.value * (color != null ? 1.75 : 1.5) * decorMul()) };
}
export const fitsOrder = i => !!(S.order && i.done && !i.job && !i.night && i.letter == null && i.hot !== 1 && i.type === S.order.type && (S.order.color == null || hasColor(i, S.order.color)));
// Kolor zamówienia liczy się, gdy ma go choć jedna pomalowana część
export const hasColor = (i, c) => (i.color ?? -1) === c || Object.values(i.colors ?? {}).includes(c);

export function finishItem(i) {
  const avg = i.scores.reduce((a, b) => a + b, 0) / Math.max(1, i.scores.length);
  i.stars = avg >= .93 ? 3 : avg >= .8 ? 2 : 1; i.done = true; i.prog = null; i.at = i.stages.length; S.worked++; S.stats.restored++;
  const a = S.album[i.type] ??= { n: 0, best: 0, top: 0 }; a.n++; if (i.rare) a.rare = 1; if (itemById[i.type].variants) a.v = [...new Set([...(a.v ?? []), i.v ?? 0])]; if (i.odd && !S.odds.includes(i.type)) S.odds.push(i.type);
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
export const estimate = i => Math.round(i.value * starMul[i.stars] * decorMul() * (i.finish === 'patyna' ? .92 : 1));
export function offerFor(i, c, fav) {
  const d = itemById[i.type], shown = i.color ?? (d.nopaint ? -1 : i.old), m = c.base + c.bonus(i, d) + (fav === shown ? .08 : 0) + (S.lastSold.includes(i.type) ? 0 : .06) + (i.finish === 'patyna' ? c.pat : i.finish === 'nowe' && c.pat < 0 ? -c.pat * .5 : 0);
  return Math.max(Math.ceil(i.price * 1.12) + 3, Math.round(estimate(i) * m * (.95 + Math.random() * .1)));
}
const forSale = () => S.shelf.filter(i => i && !fitsOrder(i));
export const canSpawn = () => forSale().length > 0 || (S.stats.sold > 0 && canJob());
export function spawnCustomer() {
  const items = forSale(); if (S.stats.sold && canJob() && (!items.length || chance(.38))) return newJob(); if (!items.length) return null;
  const c = pick(CUSTOMERS.filter(c => c.id !== S.lastWho)), fav = Math.random() * colorsOpen() | 0, scored = items.map(i => ({ i, w: 1 + 6 * Math.max(0, c.bonus(i, itemById[i.type])) }));
  let r = Math.random() * scored.reduce((a, b) => a + b.w, 0), t = scored[0].i; for (const s of scored) if ((r -= s.w) < 0) { t = s.i; break; }
  return S.customer = { type: c.id, item: t.id, offer: offerFor(t, c, fav), line: pick(c.lines) };
}
export const dismiss = () => { S.lastWho = S.customer?.type ?? S.lastWho; S.customer = null; };
export function sell(id, price) {
  const k = S.shelf.findIndex(i => i?.id === id), i = k >= 0 ? S.shelf[k] : S.stock.find(x => x.id === id); if (!i) return;
  if (k >= 0) S.shelf[k] = null; else S.stock = S.stock.filter(x => x.id !== id);
  S.coins += price - (i.owed ?? 0); S.lastSold = [i.type, ...S.lastSold].slice(0, 3); S.stats.sold++; S.stats.earned += price; const a = S.album[i.type]; if (a) a.top = Math.max(a.top, price); if (i.hot) S.heat += price; if (S.customer?.item === id) dismiss(); return i;
}
export function toShelf(id) { const n = shelfSize(); while (S.shelf.length < n) S.shelf.push(null); const k = S.shelf.indexOf(null), i = S.stock.find(x => x.id === id); if (k < 0 || !i?.done || i.job || i.night) return false; S.shelf[k] = i; S.stock = S.stock.filter(x => x.id !== id); return true; }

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
  S = { v: 1, mech: MECH, uid: 0, coins: 160, day: 1, worked: 0, market: [], stock: [], shelf: [], tools: Object.fromEntries(TOOLS.map(t => [t.id, 0])), shelves: 0, paints: 0, cats: ['kuchnia'], decor: [], album: {}, order: null, customer: null, recent: [], lastSold: [], lastWho: null, story: {}, sets: [], odds: [], letters: [], mail: [], parcel: null, night: null, heat: 0, vise: 0, seen: {}, set: { sound: true, haptic: true, fx: true, q: 3 }, last: Date.now(), stats: { sold: 0, restored: 0, earned: 0, bought: 0, jobs: 0, found: 0, honest: 0, sent: 0, nights: 0 } };
  newMarket(); S.stock.push(makeItem('mlynek', { tutorial: true })); S.stock[0].old = 1;
}
let store; try { store = globalThis.localStorage; store?.getItem(KEY); } catch { store = null; }
export let saveOk = true;
export function save() { S.last = Date.now(); if (!store) return saveOk = false; try { store.setItem(KEY, JSON.stringify(S)); saveOk = true; } catch { saveOk = false; } }
export let newCats = [];
export function load() {
  let raw; try { raw = JSON.parse(store?.getItem(KEY)); } catch { /* uszkodzony zapis */ }
  if (!raw || raw.v !== 1) { fresh(); return null; }
  const base = (fresh(), S); S = { ...base, ...raw, mech: raw.mech, tools: { ...base.tools, ...raw.tools }, set: { ...base.set, ...raw.set }, stats: { ...base.stats, ...raw.stats } };
  migrate(); newCats = unlock(); return away(Date.now() - S.last);
}
// Zapisy z poprzedniej wersji: gotowe rzeczy zostają, a niedokończone zaczynają się od nowa z nowym mechanizmem
function migrate() {
  const old = i => i && !i.faults, done = i => { i.stages = i.stages.filter(s => s !== 'polish'); i.at = i.stages.length; i.prog = null; i.faults = []; delete i.broken; delete i.lost; };
  for (const i of [...S.shelf, ...Object.values(S.album).map(a => a.snap)]) if (old(i)) done(i);
  for (const i of [...S.stock, ...S.market]) if (old(i)) { if (i.done) { done(i); continue; } const n = makeItem(i.type, { junk: i.junk, tutorial: i.tutorial, strip: i.stages.includes('strip'), rare: i.rare }); Object.assign(i, { stages: n.stages, strip: n.strip, rust: n.rust, faults: n.faults, hidden: n.hidden, at: 0, prog: null, scores: [] }); delete i.broken; delete i.lost; }
  for (const i of [...S.shelf, ...S.stock, ...S.market, ...Object.values(S.album).map(a => a.snap), S.customer?.job, S.parcel?.item]) modern(i);
  if ((S.mech ?? 0) < MECH) { for (const i of [...S.stock, ...S.market, S.customer?.job, S.parcel?.item]) refit(i); S.mech = MECH; }
}
// Mechanizmy zmieniły części: usterka części, której już nie ma, przechodzi na inną
function refit(i) {
  if (!i?.faults?.length || i.done || i.at > i.stages.indexOf('repair')) return; const P = pool(i.type), ok = f => P.some(p => p.id === f.p && p.kinds.includes(f.k)); if (i.faults.every(ok)) return;
  const here = i.stages[i.at] === 'repair', left = here && i.prog?.fixed ? i.faults.filter(f => !i.prog.fixed.includes(f.p)).length || 1 : i.faults.length; i.faults = i.tutorial ? TUT.map(f => ({ ...f })) : makeFaults(itemById[i.type], left); if (here) i.prog = null;
}
// Wersja 8 czyściła i malowała całą rzecz naraz. Co już zrobione, zostaje zrobione: pre to etapy zaliczone dla wszystkich części.
export function modern(i) {
  if (!i || i.stages.includes('parts')) return; const o = i.stages, at = i.at ?? 0, was = o[at], past = k => o.includes(k) && o.indexOf(k) < at, rk = o.find(k => k === 'rust' || k === 'bath') ?? null; i.strip = o.includes('strip'); i.rust = rk; i.stages = stagesOf(itemById[i.type]);
  if (i.done) { i.at = i.stages.length; return; } if (i.hidden) i.hidden = i.hidden === rk ? 'rust' : null;
  const pre = {}; if (past('wash')) pre.wash = 1; if (past('strip')) pre.strip = 1; if (rk && past(rk)) pre.rust = 1; if (past('paint') || (at >= o.length && i.strip)) pre.paint = 1; if (Object.keys(pre).length) i.pre = pre;
  const open = o.indexOf('open'), fixed = was === 'repair' ? i.prog?.fixed ?? [] : at > o.indexOf('repair') ? i.faults.map(f => f.p) : []; i.faults = i.faults.filter(f => !fixed.includes(f.p)); i.at = at > open ? 1 : 0; i.prog = null;
}
export function reset() { const set = S.set; fresh(); S.set = set; save(); }
// Sprzedaż pod nieobecność: najwyżej 3 rzeczy, mniej więcej jedna na 20 minut.
export function away(ms) {
  const n = Math.min(3, Math.floor(ms / 12e5)); if (n < 1) return null; const sold = [];
  for (const i of S.shelf.filter(i => i && !fitsOrder(i)).slice(0, n)) { const price = Math.max(Math.ceil(i.price * 1.1) + 2, Math.round(estimate(i) * .92)); sell(i.id, price); sold.push({ i, price }); }
  if (sold.length) S.customer = null; return sold.length ? sold : null;
}
