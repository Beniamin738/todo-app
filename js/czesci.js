// Podział przedmiotu na elementy, które da się rozłożyć na stole. Korpus trzyma mechanizm i nigdzie się nie rusza,
// reszta schodzi po kolei: najpierw to, co z wierzchu. Drobiazgi tego samego rodzaju (cztery koła, wskazówki) to jeden komplet.
import * as T from '../vendor/three.js';
import { inner, metalNames } from './kit.js';
const V = (...a) => new T.Vector3(...a);
// base – z czego składa się korpus; sets – komplety; dir – w którą stronę schodzi; after – co musi zejść wcześniej
const OWN = {
  toster: { base: ['obudowa', 'grzanka1', 'grzanka2'] }, reka: { dir: { kciuk0: [0, 0, -1] }, after: { srodrecze: ['kciuk0'] } },
  lampa: { after: { daszek: ['palak'], palak: ['raczka'] } }, wentylator: { base: ['podstawa', 'silnik'], dir: { kosz2: [0, 0, 1] } },
  budzik: { sets: [['godzinowa', 'minutowa']] }, zegarek: { sets: [['godzinowa', 'minutowa', 'sekundnik']] }, radio: { sets: [['skala', 'igla', 1]] },
  aparat: { sets: [['czasy', 'spust', 'naciag', 'zwrotnik']], dir: { czasy: [0, 1, 0] } }, maszyna: { sets: [['klawisze', 'spacja', 1]], dir: { dzwignia: [-1, 0, 0] }, after: { wozek: ['kartka', 'dzwignia'] } },
  bagnet: { base: ['rekojesc', 'jelec'], dir: { pochwa: [0, -1, 0] } }, katana: { base: ['rdzen'], after: { tsuba: ['klinga'] } }, obieraczka: { base: ['stojak', 'puszka'], dir: { noz: [0, 0, 1] } },
  lody: { base: ['wiadro', 'bebenek', 'skrzynka'] }, mikrometr: { dir: { wrzeciono: [0, 0, 1] } }, imadlo: { base: ['podstawa', 'korpus'], after: { szczeka: ['dzwignia'] } },
};
const boxOf = p => { const b = new T.Box3(); for (const q of p.meshes) { q.geo.computeBoundingBox(); b.union(q.geo.boundingBox.clone().translate(V(...p.at))); } return b; };
const cache = new Map();
export function pieces(def, t) {
  let r = cache.get(def.id); if (r) return r;
  const own = OWN[def.id] ?? {}, outer = t.parts.filter(p => !p.fix && !p.ghost && !inner(p, t)), baseIds = own.base ?? [outer.find(p => !p.cover).id], rest = outer.filter(p => !baseIds.includes(p.id)), left = new Set(rest.map(p => p.id)), list = [];
  const add = (ids, keep) => {
    ids.forEach(i => left.delete(i)); const ps = ids.map(i => t.byId[i]), bs = ps.map(boxOf), off = {}, b = new T.Box3();
    if (ids.length > 1 && !keep) { // komplet leży obok siebie, a nie tak, jak siedzi w przedmiocie
      const s = bs.map(q => q.getSize(V())), m = V(); s.forEach(q => m.max(q)); const n = [0, 1, 2].sort((x, y) => m.getComponent(x) - m.getComponent(y))[0], [u, v] = [0, 1, 2].filter(k => k !== n), cols = Math.ceil(Math.sqrt(ids.length)), rows = Math.ceil(ids.length / cols);
      ids.forEach((id, i) => { const c = bs[i].getCenter(V()), g = V(), row = i / cols | 0, inRow = Math.min(cols, ids.length - row * cols); g.setComponent(u, (i % cols - (inRow - 1) / 2) * m.getComponent(u) * 1.16); g.setComponent(v, ((rows - 1) / 2 - row) * m.getComponent(v) * 1.16); off[id] = g.sub(c); bs[i].translate(off[id]); });
    }
    const real = new T.Box3(); ps.forEach((p, i) => { b.union(bs[i]); real.union(boxOf(p)); }); const c = b.getCenter(V()), size = b.getSize(V()); let rad = 0; ps.forEach(p => { for (const q of p.meshes) { const a = q.geo.attributes.position; for (let i = 0; i < a.count; i += 2) rad = Math.max(rad, V().fromBufferAttribute(a, i).add(V(...p.at)).add(off[p.id] ?? V()).distanceTo(c)); } });
    const has = f => ps.some(p => p.meshes.some(q => f(q.mat))), o = { id: ids[0], ids, off, c, size, r: rad, real, paint: has(m => m === 'paint'), metal: has(m => metalNames.includes(m)), cover: ps.find(p => p.cover) }; list.push(o); return o;
  };
  const base = add(baseIds, 1); base.base = true; for (const [...s] of own.sets ?? []) { const keep = s.at(-1) === 1; if (keep) s.pop(); add(s, keep); }
  for (const p of rest) { if (!left.has(p.id)) continue; const m = /^(.*?)\d$/.exec(p.id), mats = x => x.meshes.map(q => q.mat).join(), like = m && !p.cover ? rest.filter(x => left.has(x.id) && /^(.*?)\d$/.exec(x.id)?.[1] === m[1] && mats(x) === mats(p)) : [p]; add(like.map(x => x.id)); }
  const by = {}; for (const c of list) for (const i of c.ids) by[i] = c; const B = base.real.getCenter(V()), S = base.real.getSize(V()).multiplyScalar(.5), axis = (v, k) => v.getComponent(k);
  for (const c of list) {
    if (c.base) continue; const e = own.dir?.[c.id]; if (c.cover) c.dir = V(...c.cover.cover).normalize(); else if (e) c.dir = V(...e); else { const d = c.real.getCenter(V()).sub(B).divide(S), k = [0, 1, 2].sort((x, y) => Math.abs(axis(d, y)) - Math.abs(axis(d, x)))[0]; c.dir = V().setComponent(k, Math.sign(axis(d, k)) || 1); c.vague = Math.abs(axis(d, k)) < .3; }
    c.after = new Set([...c.ids.flatMap(i => [...(t.byId[i].after ?? []), ...(own.after?.[i] ?? [])])].map(i => by[i]?.id).filter(i => i && i !== c.id && !by[i].base));
  }
  // Co leży przed częścią w kierunku zdejmowania, musi zejść pierwsze (byle nie w kółko)
  const waits = (a, b, seen = new Set()) => { if (a === b) return true; for (const x of by[a].after ?? []) if (!seen.has(x)) { seen.add(x); if (waits(x, b, seen)) return true; } return false; };
  for (const b of list) for (const a of list) { if (a === b || a.base || b.base || b.vague || a.vague) continue; const d = b.dir, k = [0, 1, 2].sort((x, y) => Math.abs(axis(d, y)) - Math.abs(axis(d, x)))[0], ca = a.real.getCenter(V()), cb = b.real.getCenter(V()); if (ca.sub(cb).dot(d) < .02) continue; if ([0, 1, 2].every(j => j === k || Math.min(axis(a.real.max, j), axis(b.real.max, j)) - Math.max(axis(a.real.min, j), axis(b.real.min, j)) > .06) && !waits(a.id, b.id)) b.after.add(a.id); }
  for (const c of list) c.fix = t.parts.filter(p => p.fix && c.ids.includes(p.of) && !c.base).map(p => p.id);
  // Gruba rdza trafia do wanny: jedna część, ta z największą metalową powierzchnią
  const area = c => c.size.x * c.size.y + c.size.y * c.size.z + c.size.x * c.size.z, m = list.filter(c => c.metal && !c.base).sort((a, b) => area(b) - area(a)); const blade = def.blade && list.find(c => c.ids.some(i => ['ostrze', 'glownia', 'klinga'].includes(i)));
  r = { base, list, by, deep: (blade || m[0] || base).id }; cache.set(def.id, r); return r;
}
