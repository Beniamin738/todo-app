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

/* ---------- 2. mapy normalnych ---------- */
// Osiem powtarzalnych faktur w jednej tablicy: r, g – nachylenie powierzchni, b – szorstkość (.5 = bez zmian), a – zagłębienia (ciemniejsze). Wysokość liczy HEIGHT, a normalna to jej pochodna.
export const FACE = { szczotka: 0, odlew: 1, drewno: 2, lakier: 3, rdza: 4, brud: 5, splot: 6, pory: 7 };
const HEIGHT = `${HASH}
  float n2(vec2 u, ivec2 per, int s){ vec2 p=u*vec2(per); ivec2 i=ivec2(floor(p)); vec2 f=fract(p), w=f*f*f*(f*(f*6.-15.)+10.); float r[4]; for(int k=0;k<4;k++){ ivec2 o=ivec2(k&1,k>>1), c=((i+o)%per+per)%per; uint n=hh(uvec3(c,s)); r[k]=dot(normalize(vec2(n&1023u,(n>>10)&1023u)/511.5-1.+1e-4),f-vec2(o)); } return mix(mix(r[0],r[1],w.x),mix(r[2],r[3],w.x),w.y); }
  vec2 c2(vec2 u, int per, int s){ vec2 p=u*float(per), f=fract(p), d=vec2(9.); ivec2 i=ivec2(floor(p)); for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ ivec2 o=ivec2(x,y), c=((i+o)%per+per)%per; uint n=hh(uvec3(c,s)); vec2 q=vec2(o)+vec2(n&1023u,(n>>10)&1023u)/1023.-f; float e=dot(q,q); if(e<d.x) d=vec2(e,d.x); else if(e<d.y) d.y=e; } return sqrt(d); }
  float hair(vec2 u, int n, float w, int s){ float m=0.; for(int i=0;i<n;i++){ uint a=hh(uvec3(i,s,7)), b=hh(uvec3(i,s,11)); vec2 c=vec2(a&1023u,(a>>10)&1023u)/1023., d=fract(u-c+.5)-.5; float t=float(b&1023u)/1023.*6.283, l=.05+.3*float((b>>10)&255u)/255.; vec2 k=vec2(cos(t),sin(t)); float x=dot(d,k), y=dot(d,vec2(-k.y,k.x))+x*x*.6*(float((b>>18)&255u)/128.-1.); m=max(m,smoothstep(w,0.,abs(y))*smoothstep(l,l*.6,abs(x))); } return m; }
  float height(vec2 u, int z){
    if(z==0) return n2(u,ivec2(3,70),1)*.5+n2(u,ivec2(6,110),2)*.4+n2(u,ivec2(5,5),3)*.5-hair(u,14,.0035,1)*.7;
    if(z==1) return n2(u,ivec2(28),4)*.6+n2(u,ivec2(60),5)*.35-smoothstep(.34,.1,c2(u,18,6).x)*.5;
    if(z==2){ float a=n2(u,ivec2(2,9),7); return n2(u+vec2(0.,a*.05),ivec2(2,30),8)*.8+n2(u,ivec2(5,84),9)*.55-smoothstep(.12,.4,n2(u,ivec2(9,100),10))*.9; }
    if(z==3) return n2(u,ivec2(20),11)*.55+n2(u,ivec2(40),12)*.14-hair(u,22,.003,2)*.3;
    if(z==4){ vec2 c=c2(u+n2(u,ivec2(12),13)*.03,22,14); return n2(u,ivec2(9),15)*1.1+n2(u,ivec2(34),16)*.8+c.x*.8-smoothstep(.3,.05,c2(u,30,17).x)*.9; }
    if(z==5) return n2(u,ivec2(7),18)*1.2+n2(u,ivec2(18),19)*.8+n2(u,ivec2(52),20)*.5+smoothstep(.32,.05,c2(u,26,21).x)*.55;
    if(z==6){ vec2 q=u*36.; float a=step(.5,fract((floor(q.x)+floor(q.y))*.5)); vec2 f=abs(fract(q)-.5)*2.; return mix(sqrt(max(0.,1.-f.x*f.x)),sqrt(max(0.,1.-f.y*f.y)),a)*.7+n2(u,ivec2(90),22)*.35; }
    vec2 c=c2(u+n2(u,ivec2(14),23)*.02,17,24); return smoothstep(0.,.3,c.y-c.x)*.55+n2(u,ivec2(48),25)*.3;
  }`;
/* ---------- 3. mapa szorstkości ---------- */
// Smugi po palcach, rysy i pory: gładkie miejsca łapią ostre odbicie, zmatowione je rozmywają
const ROUGH = `
  float rough(vec2 u, int z, float h){ float sm=n2(u,ivec2(4),30)+n2(u,ivec2(9),31)*.6, f=n2(u+n2(u,ivec2(6),32)*.06,ivec2(16),33);
    if(z==0) return .5+sm*.55+n2(u,ivec2(4,64),34)*.35+hair(u,14,.0035,1)*.35;
    if(z==1) return .5+sm*.3-h*.3;
    if(z==2) return .52+sm*.35-h*.32;
    if(z==3) return .42+sm*.42+max(0.,f)*.35+hair(u,22,.003,2)*.5;
    if(z==4) return .62-h*.12;
    if(z==5) return .6+sm*.3;
    if(z==6) return .55+(.4-h)*.25;
    return .5+sm*.35+(.35-h)*.4; }`;
const FN = 256, faces = new T.WebGLArrayRenderTarget(FN, FN, 8, { depthBuffer: false }); soft(faces.texture); faces.texture.anisotropy = 4;
export const FX = { noise: { value: noise.texture }, faces: { value: faces.texture }, ao: { value: null }, aoK: { value: new T.Vector3() }, rim: { value: 0 }, mir: { value: null }, mirK: { value: 0 }, mirM: { value: new T.Matrix4() }, t: { value: 0 }, water: { value: new T.Vector2(0, 0) }, waterC: { value: new T.Vector4() }, glass: { value: new T.Vector3(0, 0, 0) } };
// Rzutowanie z trzech stron, bo bryły z kodu nie mają współrzędnych tekstury. tw – waga każdej strony, dn – przechył normalnej.
export const TRIPLANAR = `
  uniform sampler2DArray uFaces; uniform vec3 uFace; varying vec3 vO;
  vec4 face(float l, float s, vec3 tw, vec3 dx, vec3 dy, inout vec3 dn, float k){ vec4 r=vec4(0.);
    if(tw.x>0.){ vec4 t=textureGrad(uFaces,vec3(vP.zy*s,l),dx.zy*s,dy.zy*s); r+=t*tw.x; dn.zy+=(t.rg*2.-1.)*tw.x*k; }
    if(tw.y>0.){ vec4 t=textureGrad(uFaces,vec3(vP.xz*s,l),dx.xz*s,dy.xz*s); r+=t*tw.y; dn.xz+=(t.rg*2.-1.)*tw.y*k; }
    if(tw.z>0.){ vec4 t=textureGrad(uFaces,vec3(vP.xy*s,l),dx.xy*s,dy.xy*s); r+=t*tw.z; dn.xy+=(t.rg*2.-1.)*tw.z*k; }
    return r; }`;
/* ---------- 4. okluzja otoczenia ---------- */
// Ile otoczenia widzi każdy punkt. Liczona z głębi obrazu w połowie rozdzielczości i odejmowana od światła odbitego, nie od lampy.
export const FLOOR = 2; // warstwa z bryłami, które zasłaniają (bez szkła i kalkomanii)
const depthOnly = new T.MeshBasicMaterial({ side: T.DoubleSide, colorWrite: false }), R8 = { depthBuffer: false, format: T.RGBAFormat };
const DEPTH = `uniform sampler2D tD; uniform mat4 P; float vz(vec2 u){ return -P[3][2]/(texture(tD,u).r*2.-1.+P[2][2]); } vec3 vp(vec2 u){ float z=vz(u); vec2 n=u*2.-1.; return vec3((n*-z-vec2(P[2][0],P[2][1])*z)/vec2(P[0][0],P[1][1]),z); }`;
class Occlusion {
  constructor() {
    this.d = new T.WebGLRenderTarget(4, 4, { depthTexture: new T.DepthTexture(4, 4, T.UnsignedIntType), minFilter: T.NearestFilter, magFilter: T.NearestFilter }); this.a = new T.WebGLRenderTarget(4, 4, { ...R8, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); this.b = new T.WebGLRenderTarget(4, 4, R8); this.size = new T.Vector2();
    const u = { tD: { value: this.d.depthTexture }, P: { value: new T.Matrix4() }, px: { value: new T.Vector2() }, tA: { value: this.a.texture } };
    this.ao = pass(`uniform vec2 px; ${DEPTH} void main(){ if(texture(tD,v).r>=1.){ o=vec4(1.); return; } vec3 p=vp(v), l=p-vp(v-vec2(px.x,0.)), r=vp(v+vec2(px.x,0.))-p, d=p-vp(v-vec2(0.,px.y)), t=vp(v+vec2(0.,px.y))-p;
      vec3 n=normalize(cross(abs(l.z)<abs(r.z)?l:r,abs(d.z)<abs(t.z)?d:t)); float R=.9, s=min(.13,R*P[0][0]*.5/-p.z), sum=0.; ivec2 q=ivec2(gl_FragCoord.xy)&3; float a0=float((q.x*4+q.y*7+q.x*q.y*3)&15)/16.*6.2832, j=float((q.x*5+q.y*11)&15)/16.;
      for(int i=0;i<12;i++){ float k=(float(i)+j+.3)/12., a=a0+float(i)*2.4; vec2 u=v+vec2(cos(a),sin(a)*px.y/px.x)*s*k; vec3 e=vp(u)-p; float dd=dot(e,e), f=max(0.,1.-dd/(R*R)); sum+=f*f*max(0.,dot(e,n)-.012)/(dd+.004)*sqrt(dd+.004); }
      float A=pow(clamp(1.-sum/12.*3.4,0.,1.),2.1), z=clamp(-p.z/40.,0.,.999)*255.; o=vec4(A,floor(z)/255.,fract(z),1.); }`, u);
    this.blur = pass(`uniform sampler2D tA; uniform vec2 px; void main(){ vec4 c=texture(tA,v); float z=c.g*255.+c.b, s=0., w=0.; for(int y=-2;y<2;y++) for(int x=-2;x<2;x++){ vec4 t=texture(tA,v+(vec2(x,y)+.5)*px); float k=max(.001,1.-abs(t.g*255.+t.b-z)*3.2); s+=t.r*k; w+=k; } o=vec4(vec3(s/w),1.); }`, u); this.u = u;
  }
  run(r, scene, cam) {
    const s = r.getDrawingBufferSize(this.size), w = Math.ceil(s.x / 2), h = Math.ceil(s.y / 2); if (this.d.width !== w || this.d.height !== h) { for (const t of [this.d, this.a, this.b]) t.setSize(w, h); this.u.px.value.set(1 / w, 1 / h); } this.u.P.value.copy(cam.projectionMatrix);
    const old = r.getRenderTarget(), au = r.shadowMap.autoUpdate, mask = cam.layers.mask, om = scene.overrideMaterial; r.shadowMap.autoUpdate = false; cam.layers.set(FLOOR); scene.overrideMaterial = depthOnly; r.setRenderTarget(this.d); r.render(scene, cam); scene.overrideMaterial = om; cam.layers.mask = mask; r.setRenderTarget(old); r.shadowMap.autoUpdate = au;
    blit(r, this.ao, this.a); blit(r, this.blur, this.b); FX.ao.value = this.b.texture; FX.aoK.value.set(1 / s.x, 1 / s.y, 1);
  }
}
let occ, mir;
// Obraz stołu ze wszystkimi efektami; miniatury i drzeworyt rysują się bez nich
// Stopnie jakości: 3 – wszystko, 2 – bez odbicia w blacie, 1 – także bez okluzji i z prostym cieniem. Odbicie odświeża się co drugą klatkę.
export const level = { q: 3 }; let turn = 0;
export function scenic(r, scene, cam, room, both) {
  FX.aoK.value.z = 0; if (level.q < 3 || !room) FX.mirK.value = 0; else if (both || !(turn++ & 1) || !FX.mirK.value) (mir ??= new Mirror()).run(r, scene, cam, room); if (level.q > 1) (occ ??= new Occlusion()).run(r, scene, cam); FX.rim.value = level.q > 1 ? 1 : 0; r.render(scene, cam); FX.aoK.value.z = FX.rim.value = 0;
}
export const AO_HEAD = 'uniform sampler2D uAO; uniform vec3 uAOk; uniform float uRim;';
// 9. Obrys Fresnela: na krawędziach zwróconych od oka zbiera się chłodne światło okna, a od strony lampy ciepłe. Zakamarki i chropowate miejsca mają go mniej.
export const AO_USE = `if(uRim>0.){ vec3 wn=inverseTransformDirection(geometryNormal,viewMatrix); float f=pow(1.-saturate(dot(geometryNormal,geometryViewDir)),4.4)*1.5*mix(.16,1.,smoothstep(.001,.02,length(fwidth(geometryNormal)))), sh=mix(1.,texture(uAO,gl_FragCoord.xy*uAOk.xy).r,uAOk.z);
    vec3 w=vec3(.42,.58,.9)*smoothstep(-.55,.75,wn.x*.55+wn.y*.75-wn.z*.3)*1.15+vec3(1.,.55,.24)*smoothstep(.1,.9,-wn.x*.85+wn.y*.25)*.75; reflectedLight.directSpecular+=w*f*uRim*sh*sh*mix(1.05,.42,material.roughness)*mix(vec3(.6),material.specularColor+.35,.6); }
  { float oc=mix(1.,texture(uAO,gl_FragCoord.xy*uAOk.xy).r,uAOk.z*step(.99,opacity))*cav; reflectedLight.indirectDiffuse*=computeMultiBounceOcclusion(oc,material.diffuseContribution); float nv=saturate(dot(geometryNormal,geometryViewDir));
      reflectedLight.indirectSpecular*=saturate(pow(nv+oc,exp2(-16.*material.roughness-1.))-1.+oc); reflectedLight.directDiffuse*=mix(1.,oc,.68); reflectedLight.directSpecular*=mix(1.,oc,.8); }`;
// Cień i okluzja na blacie
export function floorShade(mat) { mat.onBeforeCompile = sh => { Object.assign(sh.uniforms, { uAO: FX.ao, uAOk: FX.aoK }); sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\n${AO_HEAD}`).replace('opacity * ( 1.0 - getShadowMask() )', '1.-(1.-opacity*(1.-getShadowMask()))*mix(1.,texture(uAO,gl_FragCoord.xy*uAOk.xy).r,uAOk.z)'); }; return mat; }

/* ---------- 5. miękki cień kierunkowy ---------- */
// Lampa ma swoją wielkość: im dalej od rzeczy pada cień, tym szerszy półcień. Najpierw szukamy, co zasłania, potem rozmywamy.
// shadowRadius to wielkość lampy; ujemna włącza tańszy wariant. gap – ile materiału jest między punktem a oświetloną stroną.
{
  const c = T.ShaderChunk, a = c.shadowmap_pars_fragment.lastIndexOf('float getShadow( sampler2D shadowMap'), b = c.shadowmap_pars_fragment.indexOf('#endif', c.shadowmap_pars_fragment.indexOf('return mix( 1.0, shadow, shadowIntensity );', a)); if (a < 0 || b < 0) throw new Error('inna wersja three.js');
  c.shadowmap_pars_fragment = c.shadowmap_pars_fragment.slice(0, a) + `
    vec2 dzDisk(int i, float n, float phi){ float r=sqrt((float(i)+.5)/n), t=float(i)*2.39996+phi; return vec2(cos(t),sin(t))*r; }
    float dzTap(sampler2D m, vec2 u, float z, vec2 px){ vec2 q=u/px-.5, f=fract(q); vec2 b=(floor(q)+.5)*px; vec4 d=vec4(textureLod(m,b,0.).r,textureLod(m,b+vec2(px.x,0.),0.).r,textureLod(m,b+vec2(0.,px.y),0.).r,textureLod(m,b+px,0.).r); d=step(vec4(z),d); return mix(mix(d.x,d.y,f.x),mix(d.z,d.w,f.x),f.y); }
    float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
      gap=0.; vec3 s=shadowCoord.xyz/shadowCoord.w; s.z+=shadowBias; if(s.x<0.||s.x>1.||s.y<0.||s.y>1.||s.z>1.) return 1.;
      vec2 px=1./shadowMapSize; if(shadowRadius<0.) return mix(1.,dzTap(shadowMap,s.xy,s.z,px),shadowIntensity);
      float phi=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832, sum=0., n=0., R=shadowRadius*px.x;
      for(int i=0;i<10;i++){ vec2 o=dzDisk(i,10.,phi)*R; float d=textureLod(shadowMap,s.xy+o,0.).r; if(d<s.z-length(o)*.12){ sum+=d; n+=1.; } }
      if(n<.5) return 1.; float w=s.z-sum/n; gap=w; w=clamp(w*7.,.03,1.)*R; float v=0.;
      if(w<px.x*7.){ for(int i=0;i<4;i++) v+=dzTap(shadowMap,s.xy+dzDisk(i,4.,1.)*w,s.z-w*.1,px); return mix(1.,v/4.,shadowIntensity); }
      for(int i=0;i<18;i++){ vec2 o=dzDisk(i,18.,phi)*w; v+=step(s.z-length(o)*.12,textureLod(shadowMap,s.xy+o,0.).r); }
      return mix(1.,v/18.,shadowIntensity); }
  ` + c.shadowmap_pars_fragment.slice(b);
  c.shadowmap_pars_fragment = 'float gap = -1.;\n' + c.shadowmap_pars_fragment;
}

/* ---------- 6. rozpraszanie podpowierzchniowe ---------- */
// Światło wchodzi w kamień, kość czy porcelanę i wychodzi obok: granica cienia robi się miękka i ciepła, a cienkie ścianki prześwitują.
// rgb – jak daleko rozchodzi się każda barwa, a – siła. Grubość bierze się z mapy cienia (gap), a dla okna z tyłu jest stała.
export const SSS_HEAD = `uniform vec4 uSss; vec3 dzSss(vec3 C, vec3 S, vec3 L, vec3 N, vec3 E, float g, float k){ float nl=dot(N,L); vec3 w=uSss.rgb*k*1.15, a=max(vec3(0.),(nl+w)/((1.+w)*(1.+w)))-max(0.,nl)*(1.-k*.25);
    float t=g<0.?.45:g*25.; vec3 T=exp(-t*(3.6-3.*uSss.rgb))*clamp(.35-nl*.65,0.,1.)*(.6+2.2*pow(saturate(dot(E,-normalize(L+N*.35))),3.))*k; return max(vec3(0.),a)*mix(S,C,w*.45)+T*C; }`;
const LIGHTS = T.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight ); gap = -1.; { vec3 full = directLight.color;').replace(/(vDirectionalShadowCoord\[ i \] \) : 1\.0;\s*#endif)/, '$1\n if ( sssK > 0. ) reflectedLight.directDiffuse += dzSss( full, directLight.color, directLight.direction, geometryNormal, geometryViewDir, gap, sssK ) * BRDF_Lambert( material.diffuseContribution ); }');
export const sssLights = k => `float sssK=${k};\n${LIGHTS}`;

/* ---------- 8. kaustyki wodne ---------- */
// Fale skupiają światło w ruchomą siatkę jasnych linii. Linie to granice komórek szumu, a dwie warstwy płyną z różną prędkością.
export const CAUSTIC = `float caust(vec2 p, float t){ vec3 w=texture(uNoise,vec3(p*.5,t*.021)).rgb-.5; float a=texture(uNoise,vec3(p+w.xy*.1,t*.045)).a, b=texture(uNoise,vec3(p*1.27+.37-w.yz*.1,.5-t*.055)).a; a=smoothstep(.62,.12,a); b=smoothstep(.62,.12,b); return a*a*.55+b*b*.55+a*b*2.2; }`;
// Woda w wannie: water.x – wysokość lustra, water.y – ile wody widać
export const WATER_HEAD = `uniform vec2 uWater; uniform vec4 uWaterC; uniform float uT; ${CAUSTIC}`;
export const WATER_USE = `if(uWater.y*real>0.){ vec3 W=cameraPosition-(vec4(vViewPosition,0.)*viewMatrix).xyz; float y=uWater.x+.03*sin(W.x*5.+uT*3.)+.02*sin(W.x*11.-uT*4.), u=smoothstep(.02,-.02,W.y-y)*uWater.y*step(distance(W,uWaterC.xyz),uWaterC.w), d=max(0.,y-W.y);
      outgoingLight=mix(outgoingLight,outgoingLight*exp(-d*vec3(.42,.13,.08))*vec3(.72,.94,1.)+vec3(.004,.02,.03),u); vec3 up=(vec4(normal,0.)*viewMatrix).xyz; outgoingLight+=(diffuseColor.rgb*.8+.1)*vec3(.6,.95,1.)*caust(W.xz*vec2(.2,.2)-W.y*vec2(.07,-.05),uT)*(.3+.9*max(0.,up.y+.25))*exp(-d*.25)*u*.95; outgoingLight+=vec3(.7,.95,1.)*smoothstep(.045,0.,abs(W.y-y))*.45*uWater.y*step(distance(W,uWaterC.xyz),uWaterC.w); }`;
// Szkło bez podwójnego rysowania sceny: środek prawie niewidoczny, brzegi jasne, a na nich odbite okno (chłodne) i lampa (ciepła)
export const glassy = (color, mid, rim, o) => new T.ShaderMaterial({ transparent: true, depthWrite: false, ...o, uniforms: { c: { value: new T.Color(color) }, k: { value: new T.Vector2(mid, rim) } }, vertexShader: 'varying vec3 n, e; void main(){ vec4 w=modelMatrix*vec4(position,1.); n=mat3(modelMatrix)*normal; e=cameraPosition-w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
  fragmentShader: `uniform vec3 c; uniform vec2 k; varying vec3 n, e; void main(){ vec3 N=normalize(n), E=normalize(e); float v=dot(N,E); if(v<0.){ N=-N; v=-v; } float F=pow(1.-v,2.2); vec3 R=reflect(-E,N); float w=smoothstep(.55,.75,R.x)*smoothstep(.98,.85,R.x), l=smoothstep(-.62,-.74,R.x)*smoothstep(-.95,-.85,R.x);
    vec3 s=vec3(.7,.85,1.)*w*.5+vec3(1.,.72,.4)*l*.8; gl_FragColor=vec4(c*(.35+F)+s,clamp(mix(k.x,k.y,F)+(w+l)*.3,0.,1.));
    #include <colorspace_fragment>
  }` });
// Akwarium: tył zakrywa stół za częścią, a zanurzona część (renderOrder 2) rysuje się na nim. Przód to szyba, smugi światła i lustro.
export function tank() {
  const g = new T.Group(), mk = front => { const m = new T.Mesh(new T.PlaneGeometry(1, 1), new T.ShaderMaterial({ transparent: front, depthWrite: !front, depthFunc: T.AlwaysDepth, uniforms: { uNoise: FX.noise, uT: FX.t, uWater: FX.water, uWaterC: FX.waterC, f: { value: 1 } }, vertexShader: 'varying vec2 v; varying vec3 W; void main(){ v=uv; vec4 w=modelMatrix*vec4(position,1.); W=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `precision highp sampler3D; uniform sampler3D uNoise; uniform float f; varying vec2 v; varying vec3 W; ${WATER_HEAD}
      void main(){ vec2 P=cameraPosition.xy+(W.xy-cameraPosition.xy)/f; float y=uWater.x+.03*sin(P.x*5.+uT*3.)+.02*sin(P.x*11.-uT*4.), d=y-P.y, e=min(v.x,1.-v.x)/fwidth(v.x), b=v.y/fwidth(v.y), rim=max(smoothstep(5.,3.5,e),smoothstep(9.,6.,b)), in1=smoothstep(14.,4.,min(e,b));
        float c=caust(vec2(P.x*.2+d*.03,d*.1+P.x*.02),uT), ray=caust(vec2(P.x*.33-d*.06,.3),uT*.7)*exp(-d*.5)*step(0.,d);
        ${front ? `float s=smoothstep(.07,0.,abs(d-.02)); vec4 k=d<0.?vec4(.8,.95,1.,.05):vec4(mix(vec3(.12,.36,.44),vec3(.75,.95,1.),clamp(ray*1.3,0.,1.)),.05+.13*ray); k=mix(k,vec4(.8,.97,1.,.75),s); k=mix(k,vec4(.62,.85,.9,.55+.35*smoothstep(.2,1.,v.y)),max(rim,in1*.28)); gl_FragColor=vec4(k.rgb,k.a*uWater.y);` : `if(d<0.||uWater.y<.5) discard; vec3 k=mix(vec3(.03,.155,.2),vec3(.005,.028,.045),smoothstep(0.,3.6,d)); k+=vec3(.35,.8,.9)*(c*.13*exp(-d*.4)+ray*.12); float fl=smoothstep(.75,0.,v.y*4.); k+=vec3(.3,.6,.65)*fl*(.05+.35*caust(vec2(P.x*.3,v.y*2.2),uT)); gl_FragColor=vec4(k,1.);`}
        #include <colorspace_fragment>
      }` })); m.renderOrder = front ? 6 : 1; m.frustumCulled = false; g.add(m); return m; }; g.userData.back = mk(false); g.userData.front = mk(true); g.visible = false; return g;
}

/* ---------- 7. odbicie w płaszczyźnie ---------- */
// Scena rysowana drugi raz z kamery odbitej pod blatem, w mniejszej rozdzielczości. Mipmapy dają rozmycie zależne od połysku.
// isXRRenderTarget: te same programy cieniujące co na ekranie, więc telefon nie kompiluje ich drugi raz.
class Mirror {
  constructor() { const t = this.t = new T.WebGLRenderTarget(4, 4, { generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, colorSpace: T.SRGBColorSpace }); t.isXRRenderTarget = true; t.texture.internalFormat = 'RGBA8'; this.cam = new T.PerspectiveCamera(); this.size = new T.Vector2(); this.p = new T.Vector3(); this.n = new T.Vector3(); this.m = new T.Matrix4(); }
  run(r, scene, cam, room) {
    const s = r.getDrawingBufferSize(this.size), k = 288 / Math.max(s.x, 1), w = Math.round(s.x * k), h = Math.round(s.y * k), c = this.cam, { p, n, m } = this; if (this.t.width !== w || this.t.height !== h) this.t.setSize(w, h);
    n.set(0, 1, 0).applyQuaternion(room.g.quaternion); p.copy(room.g.position); const d = -p.dot(n); m.set(1 - 2 * n.x * n.x, -2 * n.x * n.y, -2 * n.x * n.z, -2 * n.x * d, -2 * n.x * n.y, 1 - 2 * n.y * n.y, -2 * n.y * n.z, -2 * n.y * d, -2 * n.x * n.z, -2 * n.y * n.z, 1 - 2 * n.z * n.z, -2 * n.z * d, 0, 0, 0, 1);
    // Odbicie zmienia skrętność, więc obraz kamery jest jeszcze odwrócony w poziomie; ta sama macierz służy do odczytu
    c.matrixAutoUpdate = c.matrixWorldAutoUpdate = false; c.matrixWorld.multiplyMatrices(m, cam.matrixWorld).multiply(FLIP); c.matrixWorldInverse.copy(c.matrixWorld).invert(); c.projectionMatrix.copy(cam.projectionMatrix); c.projectionMatrix.elements[8] *= -1; c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
    FX.mirM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    const old = r.getRenderTarget(), sc = r.getScissorTest(); room.flat.forEach(q => q.visible = false); FX.mir.value = null; r.setScissorTest(false); r.setRenderTarget(this.t); r.clear(); const au = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; r.render(scene, c); r.shadowMap.autoUpdate = au; r.setRenderTarget(old); r.setScissorTest(sc); room.flat.forEach(q => q.visible = true); FX.mir.value = this.t.texture; FX.mirK.value = 1;
  }
}
const FLIP = new T.Matrix4().makeScale(-1, 1, 1);
// Blat i mata: kolor z obrazu, a na nim odbicie. gloss – siła, lod – rozmycie, bump – jak bardzo słoje łamią odbicie
export function polish(mat, gloss, lod, bump, off = 0) {
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, { uMir: FX.mir, uMirK: FX.mirK, uMirM: FX.mirM, uGl: { value: new T.Vector3(gloss, lod, bump) }, uNoise: FX.noise, uT: FX.t, uGlass: FX.glass, uOff: { value: new T.Vector2(0, off) } });
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform mat4 uMirM; varying vec4 vR; varying vec3 vE, vNf; varying vec2 vF; uniform vec2 uOff;').replace('#include <project_vertex>', '#include <project_vertex>\nvec4 wp=modelMatrix*vec4(position,1.); vR=uMirM*wp; vE=cameraPosition-wp.xyz; vNf=mat3(modelMatrix)*normal; vF=vec2(position.x,-position.y)+uOff;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      uniform sampler2D uMir; uniform float uMirK; uniform vec3 uGl, uGlass; varying vec4 vR; varying vec3 vE, vNf; varying vec2 vF; precision highp sampler3D; uniform sampler3D uNoise; uniform float uT; ${CAUSTIC}`).replace('#include <map_pars_fragment>', '#include <map_pars_fragment>\nfloat lu(vec2 u){ return dot(texture2D(map,u).rgb,vec3(.33)); }')
      .replace('#include <opaque_fragment>', `if(uMirK>0.){ vec2 e=vec2(.0012,0.), g=vec2(lu(vMapUv+e)-lu(vMapUv-e),lu(vMapUv+e.yx)-lu(vMapUv-e.yx)); vec2 u=vR.xy/vR.w+g*uGl.z; float c=saturate(dot(normalize(vE),normalize(vNf))), F=.07+.93*pow(1.-c,3.5), q=exp2(uGl.y)/288.*.8; vec3 s=vec3(0.);
        for(int i=0;i<4;i++){ vec2 o=vec2(float(i&1)-.5,float(i>>1)-.5); vec3 t=textureLod(uMir,u+o*q*vec2(1.,.6),uGl.y).rgb; s+=t*t*(t*.31+.69); }
        outgoingLight=outgoingLight*(1.-F*uGl.x*.5)+s*.25*F*uGl.x*(.55+1.6*lu(vMapUv)); }
      { // szklanka: cień, w nim zbiegające się światło i drżąca siatka; od okna idzie słaby blask deszczu
        vec2 q=(vF-uGlass.xy)*mat2(.986,.167,-.167,.986)/uGlass.z; if(max(abs(q.x),abs(q.y))<5.){ float x=(q.x-.7)/3.2, r=length(vec2((q.x-1.3)/2.1,q.y/1.25)), sh=smoothstep(1.05,.55,r), e=abs(q.y)-.95*pow(clamp(1.-x,0.,1.),1.6), in0=smoothstep(.05,-.25,e)*smoothstep(-.12,.1,x)*smoothstep(1.02,.7,x);
        float cu=exp(-abs(e)*9.)*smoothstep(-.05,.2,x)*smoothstep(1.05,.6,x), ca=caust(q*.13+vec2(0.,uT*.004),uT*1.5);
        outgoingLight*=1.-.55*sh*(1.-in0*.6)-.35*smoothstep(1.25,.9,length(q)); outgoingLight+=(diffuseColor.rgb*1.6+.05)*vec3(1.,.86,.62)*(cu*1.5+in0*(.35+ca*1.5)); }
        float far=smoothstep(-1.2,-6.4,vF.y); if(far>.02) outgoingLight+=(diffuseColor.rgb+.02)*mix(vec3(.45,.65,1.),vec3(1.,.4,.75),smoothstep(-2.,2.5,vF.x+sin(uT*.2)))*caust(vF*vec2(.13,.09)+vec2(0.,uT*.012),uT*.8)*far*.55; }
      #include <opaque_fragment>`);
  };
  mat.customProgramCacheKey = () => 'dzP'; return mat;
}

// Narzędzia i drobiazgi na stole: te same faktury, ale bez brudu i lakieru
export function dress(mat, face = [3, .7, .2], sss = [0, 0, 0, 0]) {
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, { uFaces: FX.faces, uAO: FX.ao, uAOk: FX.aoK, uRim: FX.rim, uFace: { value: new T.Vector3(...face) }, uSss: { value: new T.Vector4(...sss) } });
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP, vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP=position; vO=normal;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nprecision highp sampler2DArray; varying vec3 vP; uniform mat3 normalMatrix; ${AO_HEAD} ${TRIPLANAR}`).replace('#include <clipping_planes_pars_fragment>', `#include <clipping_planes_pars_fragment>\n${SSS_HEAD}`).replace('#include <lights_fragment_begin>', sssLights('uSss.a*uRim'))
      .replace('#include <color_fragment>', `#include <color_fragment>
      vec3 dn=vec3(0.), tw=pow(abs(normalize(vO)),vec3(6.)); tw=max(tw/(tw.x+tw.y+tw.z)-.12,0.); tw/=tw.x+tw.y+tw.z; vec4 fc=face(uFace.x,uFace.y,tw,dFdx(vP),dFdy(vP),dn,uFace.z); float cav=mix(1.,fc.a,.6);`).replace('#include <aomap_fragment>', AO_USE)
      .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor*exp2((fc.b-.5)*1.3),.04,1.);')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal=normalize(normal+normalMatrix*dn/length(normalMatrix[0])*faceDirection);');
  };
  mat.customProgramCacheKey = () => 'dzN'; return mat;
}
export function bake(r) {
  layers(r, noise, N3, `uniform float z; ${HASH} void main(){ vec3 p=vec3(v,(z+.5)/${N3}.); vec4 c; for(int k=0;k<3;k++) c[k]=.5+.78*(gn(p*14.,14,k)+.5*gn(p*28.,28,k+5)); c.a=1.12-1.15*cell(p*12.,12,9).x; o=clamp(c,0.,1.); }`);
  layers(r, faces, 8, `uniform float z; ${HEIGHT}${ROUGH} void main(){ int l=int(z+.5); float e=1./${FN}., h=height(v,l); vec2 d=vec2(height(v+vec2(e,0.),l)-height(v-vec2(e,0.),l),height(v+vec2(0.,e),l)-height(v-vec2(0.,e),l)); vec3 n=normalize(vec3(-d*2.2,1.)); o=vec4(n.xy*.5+.5,clamp(rough(v,l,h),0.,1.),clamp(h*(l==5||l==4?.4:.9)+.9,0.,1.)); }`);
}
