// Tryb offline. Sieć ma pierwszeństwo, a gdy jej brak (albo zwleka), gra bierze pliki z pamięci.
const CACHE = 'drugie-zycie-11';
const FILES = ['./', 'index.html', 'css/style.css', 'manifest.webmanifest', 'vendor/three.js',
  ...['main', 'state', 'kit', 'mech', 'sketch', 'efekty', 'gestures', 'render', 'workshop', 'stol', 'czesci', 'pokoj', 'stanowiska', 'film', 'tools3d', 'particles', 'audio', 'data/items', 'data/stories', 'data/decor', 'data/customers', 'data/upgrades', 'data/zdarzenia', 'data/przewodnik', 'data/numerki', 'models/wnetrza', 'models/kuchnia', 'models/antyk', 'models/cyber', 'models/dom', 'models/technika', 'models/skarby', 'models/stal', 'models/sekret', 'models/nowe'].map(f => `js/${f}.js`),
  ...['grenze-latin-600', 'grenze-latin-ext-600', 'grenze-gotisch-latin-600', 'grenze-gotisch-latin-ext-600', 'alegreya-sans-latin-400', 'alegreya-sans-latin-ext-400', 'alegreya-sans-latin-700', 'alegreya-sans-latin-ext-700'].map(f => `fonts/${f}-normal.woff2`),
  ...['sklep', 'ulica', 'targ', 'stol', 'sciana', 'kartoteka', 'slot', 'deski', 'blat', 'kolekcjoner', 'studentka', 'lowca', 'babcia', 'dekorator', 'zero', 'o-roslina', 'o-makatka', 'o-lampki', 'o-plakat', 'o-gramofon', 'o-kot', 'p-targ', 'p-warsztat', 'r-sciana', 'r-blat', 'r-mata', 'p-stol', 'p-czesci', 'p-mechanizm', 'p-lombard', 'p-zaplecze', 'p-kartoteka'].map(f => `art/${f}.webp`),
  'icons/icon-180.png', 'icons/icon-192.png', 'icons/icon-512.png'];

self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys()
  // usuwamy tylko pamięć tej gry i dawnej listy zadań spod tego samego adresu
  .then(k => Promise.all(k.filter(n => n !== CACHE && /^(drugie-zycie-|todo-app-)/.test(n)).map(n => caches.delete(n))))
  .then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || !u.href.startsWith(self.registration.scope)) return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE), hit = await cache.match(e.request, { ignoreSearch: true });
    const net = fetch(e.request).then(r => { if (r.ok) cache.put(u.origin + u.pathname, r.clone()); return r; });
    if (!hit) return net.catch(() => e.request.mode === 'navigate' ? cache.match('index.html') : Response.error());
    net.catch(() => { });
    return Promise.race([net.catch(() => hit), new Promise(r => setTimeout(r, 2500, hit))]);
  })());
});
