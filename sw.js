// Tryb offline. Sieć ma pierwszeństwo, a gdy jej brak (albo zwleka), gra bierze pliki z pamięci.
const CACHE = 'drugie-zycie-3';
const FILES = ['./', 'index.html', 'css/style.css', 'manifest.webmanifest', 'vendor/three.js',
  ...['main', 'state', 'kit', 'mech', 'sketch', 'gestures', 'render', 'workshop', 'tools3d', 'shop3d', 'particles', 'audio', 'data/items', 'data/customers', 'data/upgrades', 'models/wnetrza', 'models/kuchnia', 'models/antyk', 'models/cyber', 'models/dom', 'models/technika', 'models/skarby'].map(f => `js/${f}.js`),
  ...['caveat-brush-latin', 'caveat-brush-latin-ext', 'patrick-hand-latin', 'patrick-hand-latin-ext'].map(f => `fonts/${f}-400-normal.woff2`),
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
