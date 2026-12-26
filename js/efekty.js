// Efekty materiałów i światła na stole warsztatowym. Wszystkie tekstury powstają raz, przy starcie, na karcie graficznej.
import * as T from '../vendor/three.js';

/* ---------- 1. szum proceduralny ---------- */
// Tekstura 3D, która powtarza się bez szwu: r, g, b – trzy niezależne szumy gradientowe (dwie oktawy), a – szum komórkowy.
const HASH = `
  uint hh(uvec3 p){ p*=uvec3(1597334673u,3812015801u,2798796415u); uint n=(p.x^p.y^p.z)*1597334673u; n^=n>>15; n*=2246822519u; return n^(n>>13); }
  vec3 h3(ivec3 p, int per, int s){ uint n=hh(uvec3(((p%per)+per)%per+s*131)); return vec3(n&1023u,(n>>10)&1023u,(n>>20)&1023u)/1023.; }
  float gn(vec3 p, int per, int s){ ivec3 i=ivec3(floor(p)); vec3 f=fract(p), u=f*f*f*(f*(f*6.-15.)+10.); float r[8];
    for(int k=0;k<8;k++){ ivec3 o=ivec3(k&1,(k>>1)&1,k>>2); r[k]=dot(normalize(h3(i+o,per,s)*2.-1.+1e-4),f-vec3(o)); }
    return mix(mix(mix(r[0],r[1],u.x),mix(r[2],r[3],u.x),u.y),mix(mix(r[4],r[5],u.x),mix(r[6],r[7],u.x),u.y),u.z); }
  vec2 cell(vec3 p, int per, int s){ ivec3 i=ivec3(floor(p)); vec3 f=fract(p); vec2 d=vec2(9.); for(int z=-1;z<2;z++) for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ ivec3 o=ivec3(x,y,z); vec3 q=vec3(o)+h3(i+o,per,s)-f; float e=dot(q,q); if(e<d.x) d=vec2(e,d.x); else if(e<d.y) d.y=e; } return sqrt(d); }`;
const quad = new T.Mesh(new T.PlaneGeometry(2, 2)), qs = new T.Scene(), qc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); quad.frustumCulled = false; qs.add(quad);
export const pass = (frag, uniforms = {}, o) => new T.ShaderMaterial({ glslVersion: T.GLSL3, depthTest: false, depthWrite: false, uniforms, vertexShader: 'out vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: `precision highp float; precision highp int; in vec2 v; out vec4 o;\n${frag}`, ...o });
export function blit(r, mat, rt, layer = 0) { const old = r.getRenderTarget(), sh = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; quad.material = mat; r.setRenderTarget(rt, layer); r.render(qs, qc); r.setRenderTarget(old); r.shadowMap.autoUpdate = sh; }
// Warstwa po warstwie; mipmapy dopiero po ostatniej
function layers(r, rt, n, frag) { const m = pass(frag, { z: { value: 0 } }); rt.texture.generateMipmaps = false; for (let i = 0; i < n; i++) { m.uniforms.z.value = i; if (i === n - 1) rt.texture.generateMipmaps = true; blit(r, m, rt, i); } m.dispose(); }
const soft = t => { t.wrapS = t.wrapT = t.wrapR = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; };

const N3 = 64, noise = new T.WebGL3DRenderTarget(N3, N3, N3, { depthBuffer: false }); soft(noise.texture);
export const FX = { noise: { value: noise.texture } };
export function bake(r) {
  layers(r, noise, N3, `uniform float z; ${HASH} void main(){ vec3 p=vec3(v,(z+.5)/${N3}.); vec4 c; for(int k=0;k<3;k++) c[k]=.5+.78*(gn(p*14.,14,k)+.5*gn(p*28.,28,k+5)); c.a=1.12-1.15*cell(p*12.,12,9).x; o=clamp(c,0.,1.); }`);
}
