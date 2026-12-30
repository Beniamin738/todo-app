// Wyciąga z wersji na telefon przepisy na przedmioty (bryły, części, mechanizmy, napisy) dla Blendera i Unreala.
// NODE_PATH=$(npm root -g) node komputer/narzedzia/przepisy.cjs  ->  komputer/dane/*.json, komputer/dane/napisy/*.png
const fs = require('fs'), path = require('path'), os = require('os'), http = require('http'), { chromium } = require('playwright');
const R = path.join(__dirname, '../..'), W = fs.mkdtempSync(path.join(os.tmpdir(), 'przepisy-')), O = path.join(R, 'komputer/dane');
fs.cpSync(path.join(R, 'js'), W + '/js', { recursive: true }); fs.cpSync(path.join(R, 'vendor'), W + '/vendor', { recursive: true });
const ed = (f, g) => { const p = path.join(W, 'js', f); fs.writeFileSync(p, g(fs.readFileSync(p, 'utf8'))); };
const PASS = s => s.replace(/T\.mergeGeometries\(/g, 'REC.mg(T,').replace(/T\.mergeVertices\(/g, 'REC.ps(T.mergeVertices,').replace(/T\.toCreasedNormals\(/g, 'REC.ps(T.toCreasedNormals,');
fs.writeFileSync(W + '/js/rec.js', `
import * as T from '../vendor/three.js';
let depth = 0; const id = () => new T.Matrix4(), cp = r => r.map(x => ({ ...x, m: x.m.clone() }));
const A = T.BufferGeometry.prototype, ap = A.applyMatrix4, cl = A.copy;
A.applyMatrix4 = function (m) { ap.call(this, m); if (this.rec) for (const r of this.rec) r.m.premultiply(m); return this; };
A.copy = function (s) { cl.call(this, s); if (s.rec) this.rec = cp(s.rec); else if (s.type !== 'BufferGeometry') this.rec = of(s); return this; };
export const of = g => g.rec ? cp(g.rec) : [g.type !== 'BufferGeometry' && g.parameters ? { f: 'T.' + g.type, a: [JSON.parse(JSON.stringify(g.parameters))], m: id() } : { f: 'mesh', a: [Array.from(g.attributes.position.array, v => +v.toFixed(5)), g.index ? Array.from(g.index.array) : null], m: id() }];
const pts = (s, n = 24) => s.getPoints(n).map(p => [p.x, p.y]);
export const REC = {
  mg: (T, gs, ...a) => { const o = T.mergeGeometries(gs, ...a); o.rec = gs.flatMap(of); return o; },
  ps: (f, g, ...a) => { const r = g.rec, o = f(g, ...a); if (r) o.rec = r; return o; },
  clean: (f, g) => { const r = of(g), o = f(g); o.rec = r; return o; },
  wrap: (f, name) => (...a) => { depth++; let o; try { o = f(...a); } finally { depth--; } if (!depth) { let q = a; if (name === 'extr') { const [sh, d, op = {}] = a, s = new T.Shape(); if (typeof sh === 'function') sh(s); else sh.forEach((p, i) => i ? s.lineTo(...p) : s.moveTo(...p)); s.closePath(); q = [pts(s), d, { bevel: op.bevel ?? .03, crease: op.crease ?? .7, holes: (op.holes ?? []).map(h => { if (typeof h !== 'function') return { c: h }; const p = new T.Path(); h(p); return { p: pts(p) }; }) }]; } o.rec = [{ f: name, a: JSON.parse(JSON.stringify(q)), m: id() }]; } return o; },
};
globalThis.REC = REC;`);
const FN = ['lathe', 'dome', 'tube', 'coil', 'spiral', 'zwoje', 'flat', 'klebek', 'box', 'extr', 'shell'], CN = ['cyl', 'ring', 'cup', 'sph', 'tor', 'rod'];
ed('kit.js', s => { s = PASS(s).replace("import * as T from '../vendor/three.js';", "import * as T from '../vendor/three.js'; import { REC } from './rec.js';"); for (const n of CN) s = s.replace(`export const ${n} =`, `export let ${n} =`); s = s.replace('const clean = g =>', 'const clean0 = g =>') + `\nfunction clean(g) { return REC.clean(clean0, g); }\n` + [...FN, ...CN].map(n => `${n} = REC.wrap(${n}, '${n}');`).join('\n'); return s.replace('c.width = 512; c.height = Math.round(512 * h / w)', 'c.width = 2048; c.height = Math.round(2048 * h / w)'); });
ed('mech.js', s => PASS(s) + '\n' + ['cog', 'thread', 'bevelCog', 'crownCog'].map(n => `${n} = REC.wrap(${n}, '${n}');`).join('\n'));
for (const f of fs.readdirSync(W + '/js/models')) ed('models/' + f, PASS);
fs.writeFileSync(W + '/index.html', '<meta charset=utf-8><script type=module>import "./js/rec.js"; const I = await import("./js/data/items.js"), K = await import("./js/kit.js"), M = await import("./js/mech.js"), C = await import("./js/czesci.js"); window.X = { I, K, M, C }; window.ok = 1;</script>');
const T = { '.js': 'text/javascript', '.html': 'text/html' }, srv = http.createServer((q, r) => { const f = path.join(W, q.url === '/' ? 'index.html' : q.url.split('?')[0]); if (!fs.existsSync(f)) return r.writeHead(404).end(); r.writeHead(200, { 'content-type': T[path.extname(f)] ?? 'text/plain' }); fs.createReadStream(f).pipe(r); });
srv.listen(0, async () => {
  const b = await chromium.launch(), p = await b.newPage(); p.on('pageerror', e => { console.error('BŁĄD', e.message); process.exitCode = 1; }); await p.goto(`http://localhost:${srv.address().port}/`); await p.waitForFunction(() => window.ok, null, { timeout: 30000 });
  fs.rmSync(O + '/napisy', { recursive: true, force: true }); fs.mkdirSync(O + '/napisy', { recursive: true }); fs.mkdirSync(O + '/przepisy', { recursive: true });
  const ids = await p.evaluate(() => X.I.ITEMS.map(d => d.id)); const lista = [];
  for (const id of ids) {
    const r = await p.evaluate(async id => {
      const { REC } = await import('./js/rec.js'), { of } = await import('./js/rec.js'), d = X.I.itemById[id], t = X.K.template(d), k = new X.K.Kit(); d.build(k); const nn = v => v instanceof Object && 'x' in v && 'w' in v ? [v.x, v.y, v.z, v.w] : v;
      const pool = X.M.faultPool(t.parts), cov = X.M.covering(t.parts), order = X.M.flow(t.parts).map(p => p.id);
      const parts = k.parts.map(p => { const { raw, q, ...o } = p, out = { ...o, ...(q && { q: nn(q) }) }; if (!p.fix) out.bryly = Object.entries(raw).flatMap(([mat, gs]) => gs.flatMap(g => of(g).map(x => ({ mat, f: x.f, a: x.a, m: x.m.toArray().map(v => +v.toFixed(6)) })))); return JSON.parse(JSON.stringify(out, (a, v) => typeof v === 'number' && !Number.isInteger(v) ? +v.toFixed(6) : v)); });
      const pc = X.C.pieces(d, t), va = v => v && [v.x, v.y, v.z].map(n => +n.toFixed(5)), kawalki = pc.list.map(c => ({ id: c.id, ids: c.ids, baza: !!c.base, farba: c.paint, metal: c.metal, srodek: va(c.c), rozmiar: va(c.size), r: c.r, kierunek: va(c.dir), po: [...(c.after ?? [])], mocowania: c.fix, przesuniecia: Object.fromEntries(Object.entries(c.off).map(([i, v]) => [i, va(v)])) }));
      const { build, stories, rareStory, ...def } = d; return { def: JSON.parse(JSON.stringify({ ...def, stories, rareStory })), srodek: t.center.toArray(), promien: t.radius, mech: t.mech, ls: t.ls, kawalki, gleboka: pc.deep, usterki: pool, przykrywa: cov, kolejnosc: order, czesci: parts, png: Object.fromEntries(Object.entries(k.decals).map(([a, c]) => [a, c.image.toDataURL('image/png')])) };
    }, id);
    for (const [k, u] of Object.entries(r.png)) fs.writeFileSync(`${O}/napisy/${id}_${k}.png`, Buffer.from(u.split(',')[1], 'base64')); r.napisy = Object.keys(r.png); delete r.png;
    fs.writeFileSync(`${O}/przepisy/${id}.json`, JSON.stringify(r)); const f = {}; for (const c of r.czesci) for (const x of c.bryly ?? []) f[x.f] = (f[x.f] ?? 0) + 1; lista.push(f); console.log(id.padEnd(12), r.czesci.length, 'części', JSON.stringify(f));
  }
  // Wspólne dane gry: ceny, klienci, teksty
  const gra = await p.evaluate(async () => { const o = {}; for (const f of ['items', 'customers', 'decor', 'przewodnik', 'stories', 'upgrades', 'zdarzenia']) { const m = await import('./js/data/' + f + '.js'); for (const [k, v] of Object.entries(m)) if (k !== 'ITEMS' && k !== 'itemById' && typeof v !== 'function') o[k] = v; } o.FAULTS = X.M.FAULTS; o.KINDS = X.M.KINDS; o.STEPS = {}; for (const k of Object.keys(X.M.FAULTS)) { o.STEPS[k] = {}; for (const r of Object.keys(X.M.KINDS)) o.STEPS[k][r] = X.M.STEPS(k, r); } o.PRZEDMIOTY = X.I.ITEMS.map(d => d.id); const S = await import('./js/stanowiska.js').catch(() => null); if (S?.USE) o.UZYCIE = Object.fromEntries(Object.entries(S.USE).map(([k, { draw, init, ...v }]) => [k, v])); return JSON.parse(JSON.stringify(o)); });
  fs.writeFileSync(O + '/gra.json', JSON.stringify(gra, null, 1)); console.log('gra.json:', Object.keys(gra).join(' '));
  await b.close(); srv.close(); fs.rmSync(W, { recursive: true, force: true });
});
