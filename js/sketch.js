// Wspólny styl: czarne tło, jasna kreska. Narzędzia mają cień w trzech tonach, jak w drzeworycie.
import * as T from '../vendor/three.js';
export const INK = '#0d0c0d', BONE = '#e9e0cd';
export const boil = { value: 0 }, dpr = { value: 1 }, res = { value: new T.Vector2(1, 1) }, width = { value: 1.5 };
const NOISE = `float h1(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
  float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }`;
const cache = new Map();
// tone: 1 – kość, 0 – czerń
export function engraved(tone = .8) {
  const key = Math.round(tone * 20) / 20; if (cache.has(key)) return cache.get(key);
  const m = new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { tone: { value: key }, dpr },
    vertexShader: 'varying vec3 vN; void main(){ vN=normalize(normalMatrix*normal); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `uniform float tone,dpr; varying vec3 vN; ${NOISE}
      void main(){ vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n; vec2 p=gl_FragCoord.xy/dpr; float l=dot(n,normalize(vec3(-.6,.65,.5)))+(ns(p*.55)-.5)*.16; float a=smoothstep(.32,.4,l), b=smoothstep(-.12,-.04,l), r=smoothstep(.66,.8,1.-abs(n.z));
        float v=mix(.03,.3*tone+.05,b); v=mix(v,.28+.72*tone,a); v=max(v,r*.62); gl_FragColor=vec4(mix(vec3(.05,.047,.05),vec3(.914,.878,.804),v),1.); }` });
  cache.set(key, m); return m;
}
export const outline = new T.ShaderMaterial({ side: T.BackSide, uniforms: { boil, res, w: width },
  vertexShader: `uniform vec2 res; uniform float w,boil; ${NOISE} void main(){ vec4 p=projectionMatrix*modelViewMatrix*vec4(position,1.); vec3 n=normalize(normalMatrix*normal); vec2 d=(projectionMatrix*vec4(n,0.)).xy; d/=max(1e-4,length(d)); p.xy+=d*w*(.55+.9*ns(position.xy*2.3+position.z*1.7+boil*2.7))*2./res*p.w; gl_Position=p; }`,
  fragmentShader: 'void main(){ gl_FragColor=vec4(.03,.028,.03,1.); }' });
/* ---------- rysowanie na wierzchu sceny ---------- */
export const CUE = { green: '#6fdc8c', red: '#ff5b47', blue: '#74b2ff', amber: '#ffb231', ink: BONE, paper: INK };
export class Pen {
  constructor(canvas) { this.el = canvas; this.x = canvas.getContext('2d'); this.t = 0; this.used = false; }
  size(w, h, d) { this.w = w; this.h = h; this.d = d; this.el.width = w * d; this.el.height = h * d; }
  begin(t) { this.t = Math.floor(t * 7); if (this.used) { this.x.setTransform(1, 0, 0, 1, 0, 0); this.x.clearRect(0, 0, this.el.width, this.el.height); } this.x.setTransform(this.d, 0, 0, this.d, 0, 0); this.x.lineCap = this.x.lineJoin = 'round'; this.used = false; this.k = 0; }
  j(i, a = 1.3) { const s = Math.sin((i + 1) * 127.1 + this.t * 311.7 + this.k * 74.7) * 43758.5453; return (s - Math.floor(s) - .5) * 2 * a; }
  path(p, { c = BONE, w = 2.4, halo = 1, fill, close, dash, wob = 1.1, a = 1 } = {}) {
    const x = this.x; this.used = true; this.k++; x.globalAlpha = a; x.beginPath(); p.forEach(([u, v], i) => { const q = [u + this.j(i, wob), v + this.j(i + 50, wob)]; i ? x.lineTo(...q) : x.moveTo(...q); }); if (close) x.closePath(); if (fill) { x.fillStyle = fill; x.fill(); }
    if (halo && w) { x.setLineDash([]); x.strokeStyle = CUE.paper; x.lineWidth = w + 3.4; x.globalAlpha = a * .8; x.stroke(); x.globalAlpha = a; } if (w) { x.setLineDash(dash ?? []); x.strokeStyle = c; x.lineWidth = w; x.stroke(); x.setLineDash([]); } x.globalAlpha = 1;
  }
  line(a, b, o) { this.path([a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], b], o); }
  arc(cx, cy, r, a0, a1, o) { const n = Math.max(3, Math.ceil(Math.abs(a1 - a0) * Math.max(r / 13, 1.6))), p = []; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; p.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); } this.path(p, o); }
  ring(cx, cy, r, o) { this.arc(cx, cy, Math.max(1, r), 0, Math.PI * 2, { close: 1, ...o }); }
  rect(l, t, w, h, o) { this.path([[l, t], [l + w / 2, t], [l + w, t], [l + w, t + h / 2], [l + w, t + h], [l + w / 2, t + h], [l, t + h], [l, t + h / 2]], { close: 1, ...o }); }
  hatch(l, t, w, h, c, gap = 6) { const x = this.x; x.save(); x.beginPath(); x.rect(l, t, w, h); x.clip(); for (let q = -h; q < w; q += gap) this.path([[l + q, t + h], [l + q + h, t]], { c, w: 2.4, halo: 0, wob: .9 }); x.restore(); }
  text(t, cx, cy, size = 18, c = BONE) { const x = this.x; this.used = true; x.font = `600 ${size}px "Grenze",serif`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineWidth = 5; x.strokeStyle = CUE.paper; x.strokeText(t, cx, cy); x.fillStyle = c; x.fillText(t, cx, cy); }
}
