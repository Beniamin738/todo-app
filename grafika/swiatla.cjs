// Neon i sznur żarówek: rysowane w przeglądarce, bo muszą świecić. Uruchom: NODE_PATH=$(npm root -g) node grafika/swiatla.cjs
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), R = path.join(__dirname, '..');
(async () => {
  const b = await chromium.launch(), p = await b.newPage(), font = fs.readFileSync(path.join(R, 'fonts/grenze-gotisch-latin-600-normal.woff2')).toString('base64');
  const out = await p.evaluate(async font => {
    const f = new FontFace('Neon', `url(data:font/woff2;base64,${font})`); await f.load(); document.fonts.add(f); const BONE = '#fff6e0', mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
    const glow = (g, d, l) => { for (const [blur, a] of l) { g.save(); g.shadowColor = `rgba(255,236,196,${a})`; g.shadowBlur = blur; d(g); g.restore(); } };
    const [n, g] = mk(420, 260); g.lineJoin = g.lineCap = 'round'; g.strokeStyle = '#8d8575'; g.lineWidth = 3; for (const x of [110, 310]) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 62); g.stroke(); }
    g.fillStyle = 'rgba(13,12,13,.72)'; g.fillRect(38, 60, 344, 160); glow(g, g => { g.strokeStyle = BONE; g.lineWidth = 6; g.strokeRect(38, 60, 344, 160); }, [[26, .8], [8, .9]]); glow(g, g => { g.font = '600 146px Neon'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = BONE; g.fillText('Skup', 210, 140); }, [[34, .9], [10, .9]]);
    const [l, c] = mk(900, 150), N = 10, at = x => 26 + 44 * Math.abs(Math.sin(x / 900 * Math.PI * 3)); c.strokeStyle = '#8d8575'; c.lineWidth = 3; c.beginPath(); for (let x = 0; x <= 900; x += 6) c.lineTo(x, at(x)); c.stroke();
    for (let i = 0; i < N; i++) { const x = 45 + i * 90, y = at(x), dead = i === 6; c.fillStyle = '#5d564c'; c.fillRect(x - 6, y - 2, 12, 14); const d = c => { c.beginPath(); c.ellipse(x, y + 26, 12, 15, 0, 0, 7); c.fill(); }; if (dead) { c.fillStyle = '#1c1a19'; d(c); c.strokeStyle = '#8d8575'; c.lineWidth = 2.5; c.stroke(); } else { const r = c.createRadialGradient(x, y + 26, 6, x, y + 26, 56); r.addColorStop(0, 'rgba(255,236,196,.5)'); r.addColorStop(1, 'rgba(255,236,196,0)'); c.fillStyle = r; c.fillRect(x - 60, y - 40, 120, 130); c.fillStyle = BONE; glow(c, d, [[18, .9]]); } }
    return [n, l].map(c => c.toDataURL('image/webp', .9).split(',')[1]);
  }, font);
  fs.writeFileSync(path.join(R, 'art/o-makatka.webp'), Buffer.from(out[0], 'base64')); fs.writeFileSync(path.join(R, 'art/o-lampki.webp'), Buffer.from(out[1], 'base64')); await b.close();
})();
