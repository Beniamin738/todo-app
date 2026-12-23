// Ołówek: kreskowany materiał, kontury i papier. Kolory zostają tylko w przedmiotach do naprawy.
import * as T from '../vendor/three.js';
export const PAPER = '#f6f1e4', INK = '#37363a';
export const boil = { value: 0 }, dpr = { value: 1 }, res = { value: new T.Vector2(1, 1) }, width = { value: 1.5 };
const NOISE = `float h1(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
  float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }`;
const cache = new Map();
// tone: 1 – biała kartka, 0 – najciemniejszy grafit
export function pencil(tone = .8, own = false) {
  const key = Math.round(tone * 20) / 20; if (!own && cache.has(key)) return cache.get(key);
  const m = new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { tone: { value: key }, boil, dpr },
    vertexShader: 'varying vec3 vN; void main(){ vN=normalize(normalMatrix*normal); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `uniform float tone,boil,dpr; varying vec3 vN; ${NOISE}
      float hatch(vec2 p,float a,float w,float d){ float c=cos(a),s=sin(a); vec2 q=vec2(c*p.x+s*p.y,c*p.y-s*p.x); q.y+=(ns(q*vec2(.03,.02)+boil*5.3)-.5)*4.; float l=abs(fract(q.y/w)-.5)*w; return smoothstep(d+.7,d-.5,l)*(.5+.6*ns(q*vec2(.09,.6)+boil*3.1)); }
      void main(){ vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n; vec2 p=gl_FragCoord.xy/dpr; float lit=clamp(dot(n,normalize(vec3(-.45,.75,.55)))*.6+.45,0.,1.); float k=1.-tone*(.52+.52*lit);
        float a=hatch(p,.8,4.6,.35+k*.9)*smoothstep(.12,.42,k)+hatch(p+9.,-.45,5.2,.3+k*.8)*smoothstep(.45,.75,k)*.8; float s=clamp(a*(.35+k*.65)+k*k*.42+(ns(p*.9)-.5)*.07*k,0.,.94);
        gl_FragColor=vec4(mix(vec3(.968,.948,.9),vec3(.2,.197,.215),s),1.); }` });
  if (!own) cache.set(key, m); return m;
}
const lin = new T.Color(); export const toneOf = c => { lin.set(c); const l = Math.sqrt(lin.r * .3 + lin.g * .6 + lin.b * .1); return .22 + .78 * l; };
export const outline = new T.ShaderMaterial({ side: T.BackSide, uniforms: { boil, res, w: width },
  vertexShader: `uniform vec2 res; uniform float w,boil; ${NOISE} void main(){ vec4 p=projectionMatrix*modelViewMatrix*vec4(position,1.); vec3 n=normalize(normalMatrix*normal); vec2 d=(projectionMatrix*vec4(n,0.)).xy; d/=max(1e-4,length(d)); p.xy+=d*w*(.55+.9*ns(position.xy*2.3+position.z*1.7+boil*2.7))*2./res*p.w; gl_Position=p; }`,
  fragmentShader: 'void main(){ gl_FragColor=vec4(.17,.165,.18,1.); }' });
// Papier z włóknami i plamkami jako tło strony
export function paper() {
  const n = 220, c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d'); x.fillStyle = PAPER; x.fillRect(0, 0, n, n); const d = x.getImageData(0, 0, n, n); let s = 7; const R = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < d.data.length; i += 4) { const v = (R() - .5) * 9; d.data[i] += v; d.data[i + 1] += v; d.data[i + 2] += v * 1.2; } x.putImageData(d, 0, 0);
  for (let i = 0; i < 46; i++) { x.strokeStyle = `rgba(110,95,70,${.03 + R() * .06})`; x.lineWidth = .6; x.beginPath(); const a = R() * n, b = R() * n; x.moveTo(a, b); x.quadraticCurveTo(a + R() * 14 - 7, b + R() * 14 - 7, a + R() * 24 - 12, b + R() * 24 - 12); x.stroke(); }
  document.documentElement.style.setProperty('--sheet', `url(${c.toDataURL()})`);
}

/* ---------- rysowanie na wierzchu sceny ---------- */
export const CRAYON = { green: '#2c9a4b', red: '#d8392d', blue: '#2b6bd1', amber: '#ee9d14', ink: INK, paper: '#fffdf6' };
export class Pen {
  constructor(canvas) { this.el = canvas; this.x = canvas.getContext('2d'); this.t = 0; this.used = false; }
  size(w, h, d) { this.w = w; this.h = h; this.d = d; this.el.width = w * d; this.el.height = h * d; }
  begin(t) { this.t = Math.floor(t * 7); if (this.used) { this.x.setTransform(1, 0, 0, 1, 0, 0); this.x.clearRect(0, 0, this.el.width, this.el.height); } this.x.setTransform(this.d, 0, 0, this.d, 0, 0); this.x.lineCap = this.x.lineJoin = 'round'; this.used = false; this.k = 0; }
  j(i, a = 1.3) { const s = Math.sin((i + 1) * 127.1 + this.t * 311.7 + this.k * 74.7) * 43758.5453; return (s - Math.floor(s) - .5) * 2 * a; }
  path(p, { c = INK, w = 2.4, halo = 1, fill, close, dash, wob = 1.1, a = 1 } = {}) {
    const x = this.x; this.used = true; this.k++; x.globalAlpha = a; x.beginPath(); p.forEach(([u, v], i) => { const q = [u + this.j(i, wob), v + this.j(i + 50, wob)]; i ? x.lineTo(...q) : x.moveTo(...q); }); if (close) x.closePath(); if (fill) { x.fillStyle = fill; x.fill(); }
    if (halo && w) { x.setLineDash([]); x.strokeStyle = CRAYON.paper; x.lineWidth = w + 3.4; x.globalAlpha = a * .8; x.stroke(); x.globalAlpha = a; } if (w) { x.setLineDash(dash ?? []); x.strokeStyle = c; x.lineWidth = w; x.stroke(); x.setLineDash([]); } x.globalAlpha = 1;
  }
  line(a, b, o) { this.path([a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], b], o); }
  arc(cx, cy, r, a0, a1, o) { const n = Math.max(3, Math.ceil(Math.abs(a1 - a0) * Math.max(r / 13, 1.6))), p = []; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; p.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); } this.path(p, o); }
  ring(cx, cy, r, o) { this.arc(cx, cy, Math.max(1, r), 0, Math.PI * 2, { close: 1, ...o }); }
  rect(l, t, w, h, o) { this.path([[l, t], [l + w / 2, t], [l + w, t], [l + w, t + h / 2], [l + w, t + h], [l + w / 2, t + h], [l, t + h], [l, t + h / 2]], { close: 1, ...o }); }
  hatch(l, t, w, h, c, gap = 6) { const x = this.x; x.save(); x.beginPath(); x.rect(l, t, w, h); x.clip(); for (let q = -h; q < w; q += gap) this.path([[l + q, t + h], [l + q + h, t]], { c, w: 2.4, halo: 0, wob: .9 }); x.restore(); }
  text(t, cx, cy, size = 18, c = INK) { const x = this.x; this.used = true; x.font = `${size}px "Caveat Brush",cursive`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineWidth = 5; x.strokeStyle = CRAYON.paper; x.strokeText(t, cx, cy); x.fillStyle = c; x.fillText(t, cx, cy); }
}
