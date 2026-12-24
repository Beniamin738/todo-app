// Wszystkie dźwięki powstają na żywo w Web Audio, bez plików.
let ac, master, noise, tool = null; let on = true, buzz = true;
export const setSound = v => { on = v; if (master) master.gain.setTargetAtTime(v ? .8 : 0, ac.currentTime, .05); }; export const setHaptic = v => buzz = v;
export const haptic = p => { if (buzz) try { navigator.vibrate?.(p); } catch { /* brak wsparcia */ } };
export function unlock() {
  if (!ac) {
    const C = window.AudioContext || window.webkitAudioContext; if (!C) return; ac = new C(); master = ac.createGain(); master.gain.value = on ? .8 : 0;
    const comp = ac.createDynamicsCompressor(); master.connect(comp); comp.connect(ac.destination);
    noise = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  }
  if (!rain) weather(); if (ac.state !== 'running') ac.resume().catch(() => {});
}
export const suspend = () => { toolStop(); ac?.suspend?.().catch(() => {}); };
const ok = () => ac && on && ac.state === 'running';
export function tone(f, t = 0, dur = .3, vol = .15, type = 'sine', slide) {
  if (!ok()) return; const o = ac.createOscillator(), g = ac.createGain(), s = ac.currentTime + t; o.type = type; o.frequency.setValueAtTime(f, s); if (slide) o.frequency.exponentialRampToValueAtTime(slide, s + dur);
  g.gain.setValueAtTime(0, s); g.gain.linearRampToValueAtTime(vol, s + .006); g.gain.exponentialRampToValueAtTime(.0004, s + dur); o.connect(g).connect(master); o.start(s); o.stop(s + dur + .02);
}
export function hiss(f, t = 0, dur = .08, vol = .2, q = 1, type = 'bandpass') {
  if (!ok()) return; const s = ac.currentTime + t, n = ac.createBufferSource(), b = ac.createBiquadFilter(), g = ac.createGain(); n.buffer = noise; b.type = type; b.frequency.value = f; b.Q.value = q;
  g.gain.setValueAtTime(vol, s); g.gain.exponentialRampToValueAtTime(.0004, s + dur); n.connect(b).connect(g).connect(master); n.start(s, Math.random() * 1.8, dur + .05);
}
const bell = (f, t = 0, v = .12, d = 1) => { tone(f, t, d, v); tone(f * 2.76, t, d * .5, v * .35); tone(f * 5.4, t, d * .25, v * .15); };
// Dźwięk narzędzia, który podąża za prędkością palca
const TOOL = { wash: [700, 1.2, .5, 1100], rust: [3200, .9, .42, 3400], strip: [1500, 2.5, .5, 1500], air: [900, .6, .4, 700], lut: [5200, 1.4, .1, 900], paint: [480, .8, .42, 420], polish: [1900, 3.5, .26, 1600], screw: [240, 3, .3, 160], power: [330, 5, .3, 500] };
export function toolStart(kind) {
  toolStop(); if (!ok() || !TOOL[kind]) return; const n = ac.createBufferSource(), b = ac.createBiquadFilter(), g = ac.createGain(); n.buffer = noise; n.loop = true; b.type = 'bandpass'; b.Q.value = TOOL[kind][1]; b.frequency.value = TOOL[kind][0]; g.gain.value = 0; n.connect(b).connect(g).connect(master); n.start(); tool = { kind, n, b, g, last: 0 };
}
export function toolMove(v) { // v: 0–1
  if (!tool) return; const [f, , vol, k] = TOOL[tool.kind], t = ac.currentTime; tool.g.gain.setTargetAtTime(v < .02 ? 0 : vol * (.25 + .75 * v), t, .04); tool.b.frequency.setTargetAtTime(f + k * v, t, .05);
  if (v > .08 && t > tool.last) { tool.last = t + .05 + Math.random() * .08;
    if (tool.kind === 'wash') tone(500 + Math.random() * 900, 0, .05, .035, 'sine', 1200 + Math.random() * 900); if (tool.kind === 'rust') hiss(5500, 0, .03, .16, 2); if (tool.kind === 'strip') hiss(900 + Math.random() * 900, 0, .04, .22, 4);
    if (tool.kind === 'polish' && Math.random() < .25) tone(1100 + v * 700, 0, .09, .018, 'triangle', 1500 + v * 700); if (tool.kind === 'screw') { tool.last = t + .07; hiss(2600, 0, .015, .3, 6); } }
}
export function toolStop() { if (!tool) return; const { n, g } = tool; g.gain.setTargetAtTime(0, ac.currentTime, .03); n.stop(ac.currentTime + .2); tool = null; }

// Deszcz za oknem lombardu: dwa pasma szumu, cichsze przy pracy
let rain = null, wet = .5; export function weather(v = wet) {
  wet = v; if (!ac) return; if (!rain) { rain = ac.createGain(); rain.gain.value = 0; rain.connect(master); for (const [f, type, g] of [[420, 'lowpass', .1], [5200, 'highpass', .012]]) { const n = ac.createBufferSource(), b = ac.createBiquadFilter(), k = ac.createGain(); n.buffer = noise; n.loop = true; b.type = type; b.frequency.value = f; k.gain.value = g; n.connect(b).connect(k).connect(rain); n.start(0, Math.random()); } }
  rain.gain.setTargetAtTime(v, ac.currentTime, .8);
}

const melody = [[72, 0], [76, .3], [79, .6], [84, .9], [83, 1.2], [79, 1.5], [76, 1.8], [77, 2.1], [81, 2.4], [84, 2.7], [79, 3], [76, 3.3], [74, 3.6], [77, 3.9], [72, 4.2]], hz = n => 440 * 2 ** ((n - 69) / 12);
export const fx = {
  tap: () => { hiss(1800, 0, .025, .16, 3); tone(320, 0, .05, .05); }, pick: () => { hiss(2400, 0, .03, .2, 4); tone(520, 0, .07, .06, 'triangle'); }, no: () => tone(170, 0, .16, .1, 'triangle', 120),
  part: n => bell(hz(76 + [0, 2, 4, 7, 9, 12, 14, 16][n % 8]), 0, .07, .6), stage: () => [57, 64, 69].forEach((n, i) => bell(hz(n), i * .09, .1, 1.1)), done: () => [45, 57, 60, 64, 71].forEach((n, i) => bell(hz(n), i * .13, .12, 2)),
  pop: () => { hiss(1200, 0, .05, .3, 2); tone(210, 0, .12, .16, 'triangle', 420); }, snap: () => { hiss(3000, 0, .02, .4, 3); tone(180, 0, .1, .2, 'triangle', 90); bell(1500, .02, .04, .3); }, hammer: () => { hiss(900, 0, .05, .5, 1.5); tone(140, 0, .12, .3, 'triangle', 70); }, tight: () => { hiss(2000, 0, .03, .35, 5); tone(660, .01, .08, .07, 'triangle'); },
  oil: () => { tone(300, 0, .09, .12, 'sine', 900); tone(420, .1, .08, .08, 'sine', 1100); }, coin: () => { for (let i = 0; i < 5; i++) { tone(1900 + i * 160, i * .055, .16, .05, 'square'); hiss(7000, i * .055, .03, .1, 4); } bell(1318, .28, .08, .7); }, door: () => { bell(1568, 0, .08, .9); bell(1976, .13, .07, .9); }, star: i => bell(hz(79 + i * 5), 0, .13, 1), buy: () => { tone(420, 0, .1, .1, 'triangle', 640); hiss(3000, .05, .05, .15, 2); }, sad: () => { tone(330, 0, .18, .08, 'triangle', 260); }, roll: () => hiss(700, 0, .18, .2, 1.5),
};
// Dźwięki uruchomionych przedmiotów
export function play(kind) {
  const tick = (n, d) => { for (let i = 0; i < n; i++) { hiss(i % 2 ? 3200 : 4200, i * d, .02, .35, 8); tone(i % 2 ? 900 : 1150, i * d, .03, .04, 'triangle'); } };
  ({
    water: () => { for (let i = 0; i < 22; i++) tone(500 + Math.random() * 900, i * .18 + Math.random() * .06, .09, .08, 'sine', 1100 + Math.random() * 900); hiss(900, 0, 3.8, .06, .6); bell(1318, 3.2, .12, 1.6); }, gears: () => { for (let i = 0; i < 34; i++) { hiss(1500 + (i % 3) * 500, i * .12, .03, .28, 6); if (i % 4 === 0) tone(150, i * .12, .08, .1, 'triangle'); } bell(988, 3.9, .1, 1.4); },
    tower: () => { for (let i = 0; i < 9; i++) { hiss(700 + (i % 2) * 400, i * .45, .06, .5, 3); tone(i % 2 ? 130 : 165, i * .45, .12, .16, 'triangle'); } for (const t of [1.2, 2.6]) bell(392, t, .2, 2.4); }, servo: () => { [[220, 440, 0], [440, 300, .7], [300, 620, 1.4], [620, 260, 2.2]].forEach(([a, b, t]) => { tone(a, t, .55, .07, 'sawtooth', b); tone(a * 2.01, t, .55, .03, 'square', b * 2.01); }); for (let i = 0; i < 5; i++) hiss(3000, 3 + i * .12, .03, .3, 6); tone(1320, 3.8, .2, .08, 'square'); },
    drone: () => { for (const d of [1, 1.008, 1.5]) { tone(70 * d, 0, 1, .07, 'sawtooth', 190 * d); tone(190 * d, .95, 3.2, .07, 'sawtooth', 210 * d); } for (let i = 0; i < 60; i++) hiss(900, i * .07, .06, .07, 1); tone(1568, .2, .08, .08, 'square'); tone(2093, .32, .12, .08, 'square'); }, holo: () => { tone(110, 0, 3.6, .08, 'sawtooth', 113); [523, 659, 988, 1319, 1175, 1568].forEach((f, i) => { tone(f, .3 + i * .28, .7, .06, 'triangle'); tone(f * 1.005, .3 + i * .28, .7, .04, 'sine'); }); for (let i = 0; i < 8; i++) hiss(6000, i * .22, .02, .12, 9); },
    grind: () => { for (let i = 0; i < 26; i++) hiss(600 + 500 * Math.random(), i * .11, .12, .22, 1.2); }, ding: () => bell(1760, .3, .16, 1.8), toast: () => { tick(8, .15); hiss(900, 1.2, .1, .5, 1.5); tone(200, 1.2, .2, .25, 'triangle', 500); bell(2093, 1.24, .12, 1.4); }, flame: () => { hiss(1400, 0, .5, .25, .7); for (let i = 0; i < 14; i++) hiss(500 + Math.random() * 500, .4 + i * .2, .15, .06, 1); },
    fan: () => { for (let i = 0; i < 60; i++) hiss(380 + 120 * Math.sin(i), i * .065, .1, Math.min(.2, i * .008), 1); }, alarm: () => { for (let i = 0; i < 44; i++) { tone(i % 2 ? 2350 : 2090, i * .058, .12, .06, 'triangle'); } tick(8, .5); }, radio: () => { hiss(2500, 0, .9, .12, .6, 'highpass'); [60, 64, 67, 72, 71, 67, 64, 69, 72, 76, 74, 72].forEach((n, i) => { tone(hz(n), .9 + i * .24, .28, .08, 'sawtooth'); if (i % 2 === 0) tone(hz(n - 24), .9 + i * .24, .35, .12, 'triangle'); }); },
    shutter: () => { for (const t of [0, 1.4, 2.8]) { hiss(3500, t, .03, .5, 3); hiss(1800, t + .06, .04, .4, 3); for (let i = 0; i < 7; i++) hiss(2600, t + .5 + i * .08, .02, .14, 7); } }, type: () => { for (let i = 0; i < 28; i++) if (i % 7 !== 6) { hiss(1700 + Math.random() * 800, i * .125, .03, .4, 3); tone(190, i * .125, .04, .08, 'triangle'); } bell(2637, 3.3, .1, 1.1); }, tick: () => tick(20, .2), musicbox: () => melody.forEach(([n, t]) => bell(hz(n + 7), t, .1, 1.5)), car: () => { for (let i = 0; i < 40; i++) hiss(1100 + 300 * Math.sin(i * .5), i * .09, .06, .16, 3); tone(523, .3, .16, .1, 'square'); tone(523, .55, .26, .1, 'square'); },
    steel: () => { for (const [t, f] of [[0, 2100], [.5, 2500], [1.1, 1900]]) { hiss(5200, t, .3, .22, 2); tone(f, t + .02, .9, .05, 'triangle', f * 1.02); tone(f * 1.51, t + .02, .6, .025); } }, unlock: () => { for (let i = 0; i < 3; i++) hiss(2600 + i * 300, i * .13, .025, .4, 6); hiss(900, .6, .07, .6, 2); tone(130, .6, .25, .3, 'triangle', 80); bell(740, .68, .09, 1.5); },
    lighter: () => { hiss(5200, 0, .08, .5, 2); hiss(1100, .1, .7, .2, .7); const l = [[76, 0], [79, .5], [83, 1], [81, 1.5], [79, 1.75], [76, 2], [74, 2.5], [76, 3]]; l.forEach(([n, t]) => { bell(hz(n), .5 + t, .1, 1.4); bell(hz(n - 12), .5 + t, .04, 1.6); }); }, cards: () => { for (let k = 0; k < 3; k++) for (let i = 0; i < 26; i++) hiss(2800 + 700 * Math.sin(i), k * 1.1 + i * .024, .016, .3, 3); hiss(1500, 3.2, .08, .4, 2); bell(1318, 3.3, .08, 1); },
    peel: () => { for (let i = 0; i < 26; i++) hiss(1900 + 500 * Math.sin(i * .7), i * .1, .12, .13, 2); tone(300, 2.7, .1, .14, 'triangle', 600); }, ice: () => { for (let i = 0; i < 34; i++) { hiss(3800 + Math.random() * 2500, i * .085, .04, .16, 5); if (i % 5 === 0) tone(1800 + Math.random() * 900, i * .085, .07, .03); } bell(1568, 3, .1, 1.4); }, skate: () => { for (let i = 0; i < 46; i++) hiss(500 + 160 * Math.sin(i * .4), i * .07, .1, .16, 1.4); for (let i = 0; i < 6; i++) { hiss(1500, .3 + i * .55, .03, .4, 4); hiss(1500, .38 + i * .55, .03, .3, 4); } },
    dump: () => { for (let i = 0; i < 14; i++) hiss(2100, i * .08, .02, .3, 6); for (let i = 0; i < 26; i++) hiss(500 + Math.random() * 700, 1.2 + i * .06, .1, .22, 1.2); tone(90, 2.8, .25, .25, 'triangle', 60); }, kot: () => { for (let i = 0; i < 26; i++) { hiss(240, i * .05, .04, .5, 1.2); tone(62 + (i % 2) * 6, i * .05, .05, .16, 'triangle'); } tone(620, 1.5, .28, .05, 'triangle', 880); }, roslina: () => { for (let i = 0; i < 9; i++) hiss(2600 + Math.random() * 2200, i * .09, .09, .16, 1.4); }, plakat: () => { bell(1046, 0, .2, 1.6); bell(1046, .28, .2, 1.8); }, makatka: () => { for (let i = 0; i < 5; i++) tone(100, i * .17, .1, .09, 'sawtooth'); hiss(5200, .1, .05, .2, 5); hiss(5200, .62, .05, .2, 5); }, lampki: () => { for (let i = 0; i < 4; i++) { hiss(3600, i * .28, .02, .35, 7); bell(1568 + i * 130, i * .28, .04, .6); } }, gramofon: () => { for (let i = 0; i < 26; i++) hiss(3000 + Math.random() * 3000, i * .13, .012, .16, 6); [[57, 0], [60, .4], [64, .8], [63, 1.2], [60, 1.6], [57, 2], [56, 2.4], [57, 2.8]].forEach(([n, t]) => { tone(hz(n + 12), t, .36, .06, 'sawtooth'); tone(hz(n), t, .3, .07, 'triangle'); }); }, micro: () => { for (let i = 0; i < 12; i++) { hiss(4300, i * .07, .015, .35, 8); tone(1500, i * .07, .02, .04, 'triangle'); } bell(1760, 1, .1, 1.6); }, vise: () => { for (let i = 0; i < 9; i++) { tone(150 + i * 14, i * .16, .14, .08, 'sawtooth', 170 + i * 14); hiss(900, i * .16, .05, .2, 3); } hiss(1500, 1.6, .06, .6, 2); tone(110, 1.6, .3, .3, 'triangle', 60); },
  })[kind]?.();
}

// Dźwięk do filmu: ta sama ścieżka co w głośniku
export function record() { if (!ac) return null; const d = ac.createMediaStreamDestination(); master.connect(d); return { track: d.stream.getAudioTracks()[0], stop: () => { try { master.disconnect(d); } catch { /* już odłączone */ } } }; }
