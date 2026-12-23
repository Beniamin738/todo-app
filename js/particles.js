import * as T from '../vendor/three.js';
const N = 280;
// Cząsteczki: 0 pył, 1 bańka, 2 iskra, 3 płatek, 4 błysk
export class Particles {
  constructor() {
    this.p = [...Array(N)].map(() => ({ life: 0 })); this.i = 0; this.live = 0;
    const g = new T.BufferGeometry(); this.a = { position: new T.BufferAttribute(new Float32Array(N * 3), 3), col: new T.BufferAttribute(new Float32Array(N * 4), 4), inf: new T.BufferAttribute(new Float32Array(N * 3), 3) };
    for (const k in this.a) { this.a[k].setUsage(T.DynamicDrawUsage); g.setAttribute(k, this.a[k]); }
    this.mat = new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { px: { value: 1 } },
      vertexShader: 'attribute vec4 col; attribute vec3 inf; varying vec4 c; varying vec2 k; uniform float px; void main(){ c=col; k=inf.yz; vec4 p=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*p; gl_PointSize=max(1.,inf.x*px*projectionMatrix[1][1]/-p.z); }',
      fragmentShader: `varying vec4 c; varying vec2 k; void main(){ vec2 q=gl_PointCoord*2.-1.; float s=sin(k.y),o=cos(k.y); vec2 r=vec2(q.x*o-q.y*s,q.x*s+q.y*o); float d=length(q),a; vec3 t=c.rgb;
        if(k.x<.5) a=smoothstep(1.,.1,d); else if(k.x<1.5){ a=smoothstep(1.,.9,d)*(.25+.75*smoothstep(.55,.95,d)); float h=smoothstep(.3,.1,length(q-vec2(-.35,-.4))); a=max(a,h); t+=h; }
        else if(k.x<2.5){ a=smoothstep(1.,.0,d); t+=smoothstep(.45,.0,d); } else if(k.x<3.5) a=step(abs(r.x),.75)*step(abs(r.y),.5); else { a=max(smoothstep(.16,.0,abs(q.x)*(.25+abs(q.y))*1.6)*smoothstep(1.,.2,abs(q.y)),smoothstep(.16,.0,abs(q.y)*(.25+abs(q.x))*1.6)*smoothstep(1.,.2,abs(q.x))); }
        gl_FragColor=vec4(t,a*c.a); if(gl_FragColor.a<.01) discard; }` });
    this.obj = new T.Points(g, this.mat); this.obj.frustumCulled = false; this.obj.renderOrder = 9;
  }
  add(kind, pos, { v = [0, 0, 0], g = 0, life = .7, size = .1, color = '#ffffff', a = 1, spin = 0, grow = 0 } = {}) { const c = Particles.c.set(color); this.p[this.i++ % N] = { kind, x: pos.x, y: pos.y, z: pos.z, vx: v[0], vy: v[1], vz: v[2], g, life, max: life, size, r: c.r, gg: c.g, b: c.b, a, spin, rot: Math.random() * 6, grow }; }
  burst(n, kind, pos, sp, o) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, b = Math.random() * 2 - 1, q = Math.sqrt(1 - b * b) * sp * (.4 + Math.random() * .6); this.add(kind, pos, { ...o, v: [q * Math.cos(a), q * Math.sin(a) + (o.up ?? 0), b * sp * .6 + .4], life: (o.life ?? .7) * (.6 + Math.random() * .6), size: (o.size ?? .1) * (.6 + Math.random() * .8), spin: Math.random() * 8 - 4 }); } }
  tick(dt) {
    this.live = 0; const P = this.a.position.array, C = this.a.col.array, I = this.a.inf.array;
    this.p.forEach((p, i) => { if (p.life <= 0) { I[i * 3] = 0; C[i * 4 + 3] = 0; return; } this.live++; p.life -= dt; p.vy -= p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.rot += p.spin * dt; const t = Math.max(0, p.life / p.max);
      P.set([p.x, p.y, p.z], i * 3); C.set([p.r, p.gg, p.b, p.a * Math.min(1, t * 2.2)], i * 4); I.set([p.size * (1 + p.grow * (1 - t)), p.kind, p.rot], i * 3); });
    for (const k in this.a) this.a[k].needsUpdate = true;
  }
}
Particles.c = new T.Color();
