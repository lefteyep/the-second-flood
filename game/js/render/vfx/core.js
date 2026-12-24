// Grundbausteine der Effekte: Instanz-Pools (ein Draw Call je Pool, Bewegung komplett im Shader),
// Paletten je Magieart, gemeinsames GLSL. Pro Bild entsteht kein Müll.
import * as THREE from 'three';
import { MAP, heightAt } from '../../shared/map.js';
export { heightAt };

const lin = h => { const c = new THREE.Color(h); return new Float32Array([c.r, c.g, c.b]); };
// core = hellster Kern, hot = Hauptfarbe, mid = satt, deep = dunkler Grund, dust = Rauch/Staub
// circle = Zelle im Bodenzeichen-Atlas, rune = erste Runenzelle, mote = Schwebeteilchen, emblem = Zeichen
const P = (core, hot, mid, deep, dust, o) => ({ core: lin(core), hot: lin(hot), mid: lin(mid), deep: lin(deep), dust: lin(dust), iron: lin('#6b655f'), circle: 0, rune: 72, runes: 3, mote: 51, emblem: 49, ...o });
export const PALETTES = {
  storm:  P('#e6f4ff', '#52b8ff', '#0a78f5', '#082a86', '#8fa9c9', { circle: 0, mote: 50, emblem: 49 }),
  frostH: P('#f4fcff', '#6fd0ff', '#1a86f0', '#0a2f86', '#a9c4d8', { circle: 0, mote: 52, emblem: 60 }),
  holy:   P('#fff3cc', '#ffc34e', '#f08c12', '#7a4308', '#cbb78c', { circle: 1, mote: 54, emblem: 69 }),
  steel:  P('#ffffff', '#ffe2ae', '#d79a4e', '#4a3a28', '#a3937c', { circle: 1, mote: 54, emblem: 61 }),
  blood:  P('#ffcf86', '#ff3a12', '#e00d04', '#4a0302', '#8d6a58', { circle: 2, rune: 75, mote: 50, emblem: 65 }),
  earth:  P('#ffe9a8', '#ff8a1e', '#ee3c04', '#451002', '#94765c', { circle: 2, rune: 75, mote: 51, emblem: 68 }),
  spirit: P('#ffa088', '#ff1c28', '#b00a34', '#2c0b52', '#4a3a66', { circle: 2, rune: 75, mote: 51, emblem: 56 }),
  // Vorrat für kommende Völker
  nature: P('#ffffff', '#dfe2e0', '#98999a', '#26282c', '#a0a2a4', { circle: 3, rune: 78, runes: 2, mote: 53, emblem: 53 }),
  moon:   P('#eef0ff', '#9aa8ff', '#5a50f0', '#241a7a', '#9aa0c4', { circle: 3, rune: 78, runes: 2, mote: 58, emblem: 58 }),
  frost:  P('#f6ffff', '#9df4ff', '#2fc4e6', '#0b3c5c', '#a4c2cc', { circle: 4, rune: 72, mote: 52, emblem: 60 }),
  undead: P('#f6f2ff', '#cdc4ea', '#7a72a8', '#1a172c', '#77727e', { circle: 4, rune: 75, mote: 51, emblem: 59 }),
  shadow: P('#f4e4ff', '#b06cff', '#6a22d8', '#1c0840', '#54486a', { circle: 4, rune: 75, mote: 51, emblem: 59 }),
  // Tideshell, Bronzehorn, Dunefang: circle -1 = kein rundes Bodenzeichen, nur ein Ring
  tide:   P('#f2fffb', '#8fe6dc', '#1f9aa0', '#06343f', '#a9c6c4', { circle: -1, mote: 48, emblem: 71 }),
  amber:  P('#fff0c2', '#ffb640', '#c8730e', '#4a2503', '#b9a78a', { circle: -1, rune: 75, mote: 48, emblem: 68 }),
  salt:   P('#fff1dd', '#ff9a55', '#b8431a', '#3a0f06', '#c8ab86', { circle: -1, rune: 75, mote: 48, emblem: 65 }),
  arcane: P('#fff4ff', '#ff9aec', '#c23ad8', '#3c0c58', '#9a86a4', { circle: 0, rune: 72, mote: 51, emblem: 49 }),
};
// Palette eines Volks für unbekannte Helden (Name enthält ...)
const RACE = [[/tideshell/i, 'tide'], [/bronzehorn/i, 'amber'], [/dunefang/i, 'salt'], [/human|mensch/i, 'holy'], [/orc|ork/i, 'blood'], [/elf|elv|nacht|night|sylv|wald|druid/i, 'nature'], [/undead|untot|dead|bone|knochen|grab|scourge/i, 'undead'], [/frost|ice|eis|nord/i, 'frost'], [/demon|dämon|shadow|schatten|void/i, 'shadow']];
const KEYS = ['moon', 'frost', 'arcane', 'nature', 'shadow'];
export function paletteForRace(race = '') { for (const [r, n] of RACE) if (r.test(race)) return PALETTES[n]; let h = 0; for (const c of race) h = (h * 31 + c.charCodeAt(0)) >>> 0; return PALETTES[KEYS[h % KEYS.length]]; }
export const TEAM = ['#3F7BE0', '#D8383D', '#3FAE5A', '#E3B53A'].map(lin);
export const FRIEND = lin('#7fe8ff'), ENEMY = lin('#ff2f1c'), WHITE = lin('#ffffff');

const q = MAP.plateau;
export const GLSL = /* glsl */`
#define PI 3.14159265
uniform float uT;
float heightAt(vec2 p){ vec2 d = abs(p) - ${q.c.toFixed(3)}; float l = (d.x > 0. && d.y > 0.) ? 0. : length(d); float t = clamp(1. - (l - ${q.r.toFixed(3)}) / ${q.ramp.toFixed(3)}, 0., 1.); return ${q.h.toFixed(3)} * t * t * (3. - 2. * t); }
float hash1(float n){ return fract(sin(n * 91.3458) * 47453.5453); }
float hash2(vec2 p){ p = fract(p * vec2(.1031, .1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash2(i), hash2(i + vec2(1, 0)), f.x), mix(hash2(i + vec2(0, 1)), hash2(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p){ return vn(p) * .55 + vn(p * 2.03 + 7.1) * .28 + vn(p * 4.1 + 3.7) * .17; }
uniform vec3 uArm;
float ground(vec2 w){ // 1 = fester Boden, 0 = über der Schlucht: dort liegt kein Zeichen in der Luft
  float r = length(w); vec2 q = abs(vec2(w.x * uArm.x + w.y * uArm.y, w.y * uArm.x - w.x * uArm.y)); float gap = min(min(q.x, q.y) - ${(MAP.armHalfWidth + .5).toFixed(3)}, min(r - ${(MAP.discRadius + .5).toFixed(3)}, ${(MAP.canyonOuter - .3).toFixed(3)} - r));
  return 1. - smoothstep(0., .25, gap) * uArm.z; }
mat2 rot2(float a){ float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }
`;
export const OUT = /* glsl */`
#include <tonemapping_fragment>
#include <colorspace_fragment>
`;

export const arms = { value: new THREE.Vector3(1, 0, 0) }; // Brückenarme: cos, sin, 1 = Schlucht ausblenden
export const clock = { value: 0 }; // gemeinsame Effektzeit (Sekunden)

/** Ringpuffer aus Instanzen in EINEM verschränkten Vertexpuffer. layout: [['aA',4],...] */
// Leuchtkraft aller Effekte: die neue Arena hat eine empfindlichere Tonkurve, gewöhnliche Zauber sollen die Figuren nicht überstrahlen
export const gain = { value: 1 };
export class Pool {
  constructor(scene, { name, geometry, layout, capacity, vert, frag, uniforms = {}, order = 0, blending = 'premul', side = THREE.DoubleSide, live = false, depthTest = true, depthWrite = false, transparent = true }) {
    const g = this.geometry = new THREE.InstancedBufferGeometry();
    g.index = geometry.index; for (const k in geometry.attributes) g.setAttribute(k, geometry.attributes[k]);
    this.stride = layout.reduce((s, l) => s + l[1], 0); this.cap = capacity; this.live = live;
    this.d = new Float32Array(this.stride * capacity);
    this.buf = new THREE.InstancedInterleavedBuffer(this.d, this.stride, 1); this.buf.setUsage(THREE.DynamicDrawUsage);
    let o = 0, decl = ''; for (const [n, s] of layout) { g.setAttribute(n, new THREE.InterleavedBufferAttribute(this.buf, s, o)); decl += `attribute ${['', 'float', 'vec2', 'vec3', 'vec4'][s]} ${n};\n`; o += s; }
    g.instanceCount = live ? 0 : capacity;
    // Mit MSAA liest die Karte Varyings am Rand etwas außerhalb der Fläche: 1. - y wird dort negativ, pow() davon ist NaN und damit ein schwarzer Punkt. Deshalb hier für alle Effekte: Basis nie unter 0, Farbe nie unter 0.
    const m = this.material = new THREE.ShaderMaterial({ uniforms: { uT: clock, uArm: arms, uGain: gain, ...uniforms }, vertexShader: decl + GLSL + vert, fragmentShader: '#define pow(a, b) pow(max(a, 0.), b)\nuniform float uGain;\n' + GLSL + frag.replace(/\}\s*$/, ' gl_FragColor.rgb = max(gl_FragColor.rgb * uGain, 0.); }'), transparent, depthWrite, depthTest, side });
    if (blending === 'premul') { m.blending = THREE.CustomBlending; m.blendSrc = THREE.OneFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor; }
    else if (blending === 'light') { m.blending = THREE.CustomBlending; m.blendSrc = THREE.DstColorFactor; m.blendDst = THREE.OneFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor; }
    this.mesh = new THREE.Mesh(g, m); this.mesh.name = 'vfx:' + name; this.mesh.frustumCulled = false; this.mesh.renderOrder = order; this.mesh.visible = false; this.mesh.matrixAutoUpdate = false;
    scene.add(this.mesh);
    this.done = () => { if (this.live) return; this.full = false; this.first = this.head; this.n = 0; }; this.buf.onUpload(this.done); // erst nach dem Hochladen gilt der Bereich als erledigt
    this.head = 0; this.first = 0; this.n = 0; this.end = -1; this.r0 = { start: 0, count: 0 }; this.r1 = { start: 0, count: 0 };
  }
  /** liefert den Startindex einer neuen Instanz in this.d; end = Zeitpunkt, ab dem sie unsichtbar ist */
  alloc(end) {
    if (this.live) { if (this.n >= this.cap) return (this.cap - 1) * this.stride; return this.n++ * this.stride; }
    const i = this.head; this.head = i + 1 === this.cap ? 0 : i + 1; this.n++; if (end > this.end) this.end = end; return i * this.stride;
  }
  begin() { this.n = 0; } // nur live
  flush() {
    const b = this.buf, u = b.updateRanges;
    if (this.live) { this.geometry.instanceCount = this.n; this.mesh.visible = this.n > 0; if (this.n) { u.length = 0; this.r0.start = 0; this.r0.count = this.n * this.stride; u.push(this.r0); b.needsUpdate = true; } return; }
    this.mesh.visible = clock.value < this.end;
    if (this.full) { u.length = 0; b.needsUpdate = true; return; }
    if (!this.n) return;
    u.length = 0;
    if (this.n < this.cap) {
      const s = this.stride, tail = this.cap - this.first;
      this.r0.start = this.first * s; this.r0.count = Math.min(this.n, tail) * s; u.push(this.r0);
      if (this.n > tail) { this.r1.start = 0; this.r1.count = (this.n - tail) * s; u.push(this.r1); }
    }
    b.needsUpdate = true;
  }
  clear() { this.d.fill(0); this.end = -1; this.full = !this.live; this.first = this.head = this.n = 0; }
  dispose() { this.mesh.removeFromParent(); this.geometry.dispose(); this.material.dispose(); }
}
export const rnd = (a, b) => a + (b - a) * Math.random();
export const quad = () => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; };
export function grid(nx, ny) { // x,y in 0..1
  const p = [], ix = []; for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) p.push(i / nx, j / ny, 0);
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1; ix.push(a, b, c, b, c + 1, c); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(p), 3)); g.setIndex(ix); return g;
}

/** Kreisring statt Quadrat: x, y in 0..1 wie grid(), innen = Anteil des Außenradius. Spart die leere Mitte großer Kreise */
export function reif(innen, n = 64) { const p = [], ix = [], k = 1 / Math.cos(Math.PI / n); for (let i = 0; i <= n; i++) { const a = i / n * Math.PI * 2, c = Math.cos(a), s = Math.sin(a); p.push(.5 + c * .5 * innen, .5 + s * .5 * innen, 0, .5 + c * .5 * k, .5 + s * .5 * k, 0); if (i < n) { const j = i * 2; ix.push(j, j + 1, j + 2, j + 1, j + 3, j + 2); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(p), 3)); g.setIndex(ix); return g; }

/** Obergrenze für gleichzeitig sichtbare Fläche: nimm(jetzt, ende, menge) sagt nein, wenn die Summe zu groß würde. So kann ein Haufen Zauber nie unbegrenzt teuer werden */
export class Konto { constructor(max) { this.max = max; this.summe = 0; this.l = []; } nimm(jetzt, ende, m) { const l = this.l; for (let i = l.length - 2; i >= 0; i -= 2) if (l[i] <= jetzt) { this.summe -= l[i + 1]; l[i] = l[l.length - 2]; l[i + 1] = l[l.length - 1]; l.length -= 2; } if (this.summe + m > this.max && l.length) return false; l.push(ende, m); this.summe += m; return true; } leer() { this.l.length = 0; this.summe = 0; } }
