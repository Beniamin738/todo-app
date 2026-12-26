// Zaplecze lombardu: blat, skórzana podkładka, ściana z oknem i deszcz. Obrazy powstają w grafika/pokoj.py.
// Kamera patrzy zawsze wzdłuż osi Z, a cały stół jest pochylony w jej stronę: n to kierunek „w górę” od blatu.
import * as T from '../vendor/three.js';
import { lathe, fixGeo } from './kit.js';
import { dress, floorShade, polish, tank, glassy, FX, FLOOR } from './efekty.js';
export const TILT = .56, N = new T.Vector3(0, Math.cos(TILT), Math.sin(TILT)), FLAT = new T.Quaternion().setFromAxisAngle(new T.Vector3(1, 0, 0), TILT);
const K = .6, WK = .5, WALL = 6.6; // skala obrazów względem przedmiotów i odległość ściany od środka podkładki
const load = f => { const t = new T.TextureLoader().load(`art/${f}.webp`); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };
const RAIN = `uniform float t; varying vec2 v; float h(vec2 p){ return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5); }
  float drop(vec2 p,float s,float k){ p*=s; float c=floor(p.x), r=h(vec2(c,k)); p.y+=t*(.5+r)*k; vec2 g=vec2(c,floor(p.y)), f=vec2(fract(p.x)-.5,fract(p.y)); float x=(h(g+k)-.5)*.5, on=step(.62,h(g*1.7+k)); return on*smoothstep(.26,.0,abs(f.x-x))*smoothstep(0.,.12,f.y)*smoothstep(1.,.2,f.y); }
  void main(){ float a=drop(v*vec2(1.,.55),9.,1.3)*.55+drop(v*vec2(1.,.5)+.3,16.,2.1)*.4+drop(v*vec2(1.,.4)+.7,26.,3.4)*.25; gl_FragColor=vec4(vec3(.55,.68,.9)*a*.5,1.); }`;
export class Room {
  constructor(scene) {
    const g = this.g = new T.Group(); g.quaternion.copy(FLAT); scene.add(g); this.mats = []; const basic = (map, o) => { const m = new T.MeshBasicMaterial({ map, toneMapped: false, ...o }); this.mats.push(m); return m; };
    const plane = (w, h, m, p, r) => { const q = new T.Mesh(new T.PlaneGeometry(w, h), m); q.position.set(...p); q.rotation.set(...r); g.add(q); return q; }, flat = [-Math.PI / 2, 0, 0];
    this.flat = [plane(18 * K, 30 * K, polish(basic(load('r-blat')), 6, .1, .02, -4 * K), [0, 0, -4 * K], flat), plane(11 * K, 13 * K, polish(basic(load('r-mata'), { polygonOffset: true, polygonOffsetFactor: -1 }), 2, 2.7, .12), [0, .004, 0], flat)]; this.flat[1].renderOrder = -2; this.flat[0].renderOrder = -1;
    const wall = new T.Group(); wall.position.set(0, 0, -WALL); g.add(wall); const w = new T.Mesh(new T.PlaneGeometry(24 * WK, 16 * WK), basic(load('r-sciana'), { color: '#c9c4c4' })); w.position.y = 8 * WK; wall.position.x = 1.1 * WK; wall.add(w);
    // za ścianą ciemność, żeby przy szerokim ekranie nie było widać końca świata
    const back = new T.Mesh(new T.PlaneGeometry(80, 60), new T.MeshBasicMaterial({ color: '#0a0706', toneMapped: false })); back.position.set(0, 0, -.2); wall.add(back);
    this.rain = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { t: { value: 0 } }, vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: RAIN });
    const r = new T.Mesh(new T.PlaneGeometry(10.6 * WK, 9.2 * WK), this.rain); r.position.set(-1.2 * WK, 7.4 * WK, .02); wall.add(r);
    const sh = new T.Mesh(new T.PlaneGeometry(26, 26), floorShade(new T.ShadowMaterial({ opacity: .62, color: '#0a0503', polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -8 }))); sh.layers.enable(FLOOR); sh.rotation.set(...flat); sh.position.y = .012; sh.receiveShadow = true; g.add(sh); this.flat.push(sh);
    // Szklanka wody z tyłu po lewej: gruby spód, woda i drżące lustro. Światło, które przez nią przechodzi, rysuje polish()
    const gl = this.glass = new T.Group(), R = .44, X = -2.35, Z = -4.75; gl.position.set(X, .01, Z); g.add(gl); FX.glass.value.set(X, Z, R);
    const add = (geo, m, y, o) => { const q = new T.Mesh(geo, m); q.position.y = y; q.renderOrder = o; gl.add(q); return q; }; add(lathe([[0, .02], [R * .86, .02], [R * .9, .16], [0, .13]], 40), glassy('#bfe0e6', .1, .7), 0, 1); add(lathe([[0, .15], [R * .89, .16], [R * .95, .82], [0, .82]], 40), glassy('#5aa9b8', .1, .5), 0, 2); this.lustro = add(new T.CircleGeometry(R * .95, 40).rotateX(-Math.PI / 2), glassy('#d5eef4', .02, .75), .825, 3); add(lathe([[R * .9, 0], [R * 1.03, 1.2], [R * .97, 1.2], [R * .86, .1]], 44), glassy('#e4f4f7', .03, .8, { side: T.DoubleSide }), 0, 4);
    this.tank = tank(); scene.add(this.tank); this.flat.push(...this.tank.children);
    // Blaszany spodek na śrubki
    this.dish = new T.Group(); this.dish.add(new T.Mesh(lathe([[0, 0], [.52, 0], [.6, .03], [.68, .14], [.71, .14], [.63, 0], [.55, -.03], [0, -.03]], 40), dress(new T.MeshStandardMaterial({ color: '#8d8a84', metalness: .9, roughness: .38, side: T.DoubleSide }), [0, 1.6, .06]))); this.dish.children[0].layers.enable(FLOOR); this.dish.children[0].castShadow = this.dish.children[0].receiveShadow = true; this.dish.visible = false; g.add(this.dish); this.bits = []; this.fixMat = dress(new T.MeshStandardMaterial({ color: '#fff', metalness: .9, roughness: .3, vertexColors: true }), [0, 1.6, .06]);
    this.lift(-2.5);
  }
  // h – wysokość blatu pod środkiem przedmiotu
  lift(h) { this.h = h; this.g.position.set(0, h, 0); this.g.updateMatrixWorld(true); }
  // Punkt blatu pod promieniem z kamery
  hit(cam, dir) { const p = new T.Vector3(0, this.h, 0), k = p.sub(cam).dot(N) / dir.dot(N); return cam.clone().addScaledVector(dir, k); }
  screws(list) { // śrubki, które leżą na spodku
    for (const b of this.bits) b.removeFromParent(); this.bits = list.map((f, i) => { const m = new T.Mesh(fixGeo(f.kind), this.fixMat), a = i * 2.4, r = .1 + .34 * Math.sqrt((i + .5) / Math.max(6, list.length)); m.scale.setScalar(f.s * .8); m.position.set(Math.cos(a) * r, .07 + (i % 3) * .03, Math.sin(a) * r); m.rotation.set(Math.PI / 2 + Math.sin(i * 7) * .3, i * 1.3, i * 2.1); m.castShadow = true; m.layers.enable(FLOOR); this.dish.add(m); return m; });
  }
  tick(dt) { this.rain.uniforms.t.value += dt; FX.t.value += dt; const t = FX.t.value; this.lustro.rotation.set(Math.sin(t * 1.7) * .012, 0, Math.cos(t * 1.3) * .012); }
  // Woda w wannie: c – środek części, R – jej promień, w i h – rozmiar wanny, y – wysokość lustra, k – ile wody widać (0 chowa)
  bath(k, c, R, w, h, y, cam) {
    const T0 = this.tank; T0.visible = k > 0; FX.water.value.set(y ?? 0, k); if (!k) return; const { back, front } = T0.userData; FX.waterC.value.set(c.x, c.y, c.z, R * 1.06);
    for (const [q, z] of [[back, c.z - R * 1.1], [front, c.z + R * .4]]) { const f = q.material.uniforms.f.value = (cam.z - z) / (cam.z - c.z); q.position.subVectors(c, cam).setY(y - h / 2 + h * .06 - cam.y).multiplyScalar(f).add(cam); q.scale.set(w * f, h * 1.12 * f, 1); }
  }
}
