// Gemalte Teilchen für Treffer: ein Bilderbogen (assets/fx/wucht.webp), zwei Zeichenaufrufe (Boden, Luft). Die Bahn rechnet der Shader.
import { bildIn } from '../bilder.js';
import * as THREE from 'three';
import { Pool, Konto, clock, quad, rnd, heightAt } from '../vfx/core.js';

const LAYOUT = [['aA', 4], ['aB', 4], ['aC', 4], ['aD', 4]];
const RUND = [0, 2, 86, 96, 98, 100, 102], KRATER = [54, 80, 82, 84];
export const M = { BURST: 0, DUST: 1, CHIP: 2, SPARK: 3, GROUND: 4, SWING: 5 };
// aA Ort, Beginn | aB Geschwindigkeit, Dauer | aC Größe Anfang, Ende, Drehung, Drehtempo | aD Feld (8 x 14 Raster), Art, Schwerkraft, Deckung
const VERT = /* glsl */`
varying vec2 vUv, vUv2, vP; varying vec4 vK;
// sichtbarer Teil der Staubstufen: halbe Breite, Oberkante; leere Ränder werden gar nicht erst gezeichnet
const float SB[8] = float[8](.60, .82, .96, .98, .98, .94, .84, .76), SO[8] = float[8](.40, .66, .86, .92, .92, .86, .76, .58);
vec2 knapp(vec2 c, vec2 a, vec2 b){ return mix(a, b, c * .5 + .5); }
void main(){
  float t = uT - aA.w, life = aB.w, k = t / max(life, 1e-4); if (t < 0. || k >= 1. || life <= 0.) { gl_Position = vec4(2., 2., 2., 1.); return; }
  int m = int(aD.y + .5); vec2 c = position.xy; vec3 p = aA.xyz, v = aB.xyz; float s = aC.x, g = aD.z, rot = aC.z, feld = aD.x, gross = 2., mixF = 0., feld2 = feld;
  if (m == 1) { int st = int(min(k * 7., 6.99)); c = knapp(c, vec2(-SB[st], -.48), vec2(SB[st], SO[st])); }
  else if (m == 0 && feld > 67.) c = knapp(c, vec2(-.96, -.10), vec2(.86, .14)); else if (m == 0 && (feld == 4. || feld == 6.)) c = knapp(c, vec2(-.12, -.36), vec2(1., .52)); else if (m == 5) c.y = mix(.12, .97, c.y * .5 + .5);
  vec4 mv;
  if (m == 4) { // liegt am Boden, wächst im ersten Augenblick auf
    s = aC.y * mix(.55, 1., 1. - pow(1. - min(t / .09, 1.), 3.)); vec2 w = p.xz + rot2(rot) * c * s; mv = viewMatrix * vec4(w.x, heightAt(w) + .035, w.y, 1.); mv.z += .08;
  } else if (m == 5) { // Schwung: flache Scheibe um den Kämpfer, leicht gekippt; aB.x = Neigung, aD.z = Schlagrichtung
    vec2 w = rot2(rot) * vec2(c.x, c.y) * s; vec3 q = vec3(w.x, c.x * aB.x * s, w.y); mv = viewMatrix * vec4(p + q, 1.); mv.z += .25;
  } else {
    if (m == 2) { // Splitter: fliegt, springt einmal kurz, bleibt liegen
      float gy = heightAt(p.xz + v.xz * .3) + aC.x * .45, h = max(p.y - gy, 0.), T = (v.y + sqrt(max(v.y * v.y - 2. * g * h, 0.))) / -g, u2 = max(-(v.y + g * T) * .30, 0.), T2 = 2. * u2 / -g;
      if (t < T) { p += v * t; p.y += .5 * g * t * t; rot += aC.w * t; } else { float q = min(t - T, T2); p.xz += v.xz * T + v.xz * .35 * q; p.y = gy + u2 * q + .5 * g * q * q; rot += aC.w * (T + q * .4); }
      gross = 1.;
    } else { float d = m == 1 ? 3.2 : 1.8, e = (1. - exp(-d * t)) / d; p += v * e; v = v * exp(-d * t) + vec3(0., g * t, 0.); p.y += .5 * g * t * t; rot += aC.w * t; s = mix(aC.x, aC.y, 1. - pow(1. - k, 2.4)); if (m == 3) p.y = max(p.y, heightAt(p.xz) + .03); }
    if (m == 1) { p.y += s * .42; float f = k * 7.; float a = floor(f); mixF = f - a; feld = 16. + mod(a, 4.) * 2. + floor(a / 4.) * 16.; float b = min(a + 1., 7.); feld2 = 16. + mod(b, 4.) * 2. + floor(b / 4.) * 16.; }
    mv = viewMatrix * vec4(p, 1.);
    if (m == 3) { vec2 vv = (viewMatrix * vec4(v, 0.)).xy; float l = length(vv); vec2 d = l > 1e-3 ? vv / l : vec2(1., 0.); mv.xy += d * c.x * s * (1. + l * .42) + vec2(-d.y, d.x) * c.y * s * .5; }
    else mv.xy += rot2(rot) * c * s;
    if (m == 0 || m == 3) mv.xyz *= 1. - 1.5 / length(mv.xyz); else mv.z += min(s * .5, .8); // Funken vor die Figuren, die der Schlag verbindet: 1,5 m auf der Sehlinie, denn die Orcs sind breit und verdeckten sonst fast jeden Treffer
  }
  gl_Position = projectionMatrix * mv; vP = c;
  vec2 q = clamp(c * .5 + .5, .004, .996); if (m == 3) q = vec2(q.x, .75 + q.y * .25 - .115); q.y = 1. - q.y; if (m == 4 || (m == 1 && g > 0.)) q.x = 1. - q.x; if (m == 3) { q.y = .04 + (c.y * -.5 + .5) * .42; }
  vUv = (vec2(mod(feld, 8.), floor(feld / 8.)) + q * gross) / vec2(8., 14.); vUv2 = (vec2(mod(feld2, 8.), floor(feld2 / 8.)) + q * gross) / vec2(8., 14.);
  vK = vec4(k, aD.y, aD.w, mixF); if (m == 5) vK.w = -aD.z;
}`;
const FRAG = /* glsl */`
uniform sampler2D uAtlas; uniform vec3 uLicht; varying vec2 vUv, vUv2, vP; varying vec4 vK;
void main(){
  int m = int(vK.y + .5); float k = vK.x; vec4 c = texture2D(uAtlas, vUv); if (vK.w > 0.) c = mix(c, texture2D(uAtlas, vUv2), vK.w); float a = c.a * vK.z; vec3 col = c.rgb; if (vK.y - float(m) > .2) col = vec3(dot(col, vec3(.5, .4, .1))) * vec3(1.02, 1.16, 1.18); // Elfen: Abendlicht statt Glut
  if (m == 1 || m == 2) col = mix(col, vec3(dot(col, vec3(.3, .59, .11))) * vec3(1.05, 1., .95), .45); // an den grauen Boden angleichen
  if (m == 0) { float r = length(vP); a *= smoothstep(k * 1.25 - .55, k * 1.25 - .15, r) * (1. - smoothstep(.55, 1., k)); col *= mix(2.1, 1.35, smoothstep(0., .6, r)) * (1. - .35 * k); }   // Kern verlischt zuerst, die Striche laufen nach außen
  else if (m == 3) { a *= 1. - smoothstep(.45, 1., k); col *= mix(3.0, 1.0, k); }
  else if (m == 5) { float an = atan(vP.x, vP.y) * -vK.w / 1.35, kopf = mix(-1.1, 1.5, 1. - pow(1. - min(k * 1.9, 1.), 2.)); a *= smoothstep(kopf, kopf - .10, an) * smoothstep(kopf - 1.7, kopf - .2, an) * (1. - smoothstep(.45, 1., k)); col *= uLicht * 1.9; }
  else if (m == 4) { vec3 f = pow(mix(c.rgb, vec3(c.g), .4) / .2158, vec3(1.35)); float o = c.a * vK.z * (1. - smoothstep(.72, 1., k)); gl_FragColor = vec4(max(f - 1., 0.) * uLicht * .16 * o, (1. - min(min(f.r, f.g), min(f.b, 1.))) * o); return; } // Abweichung vom Grau auf den vorhandenen Boden
  else if (m == 1) { a *= 1. - smoothstep(.6, 1., k); col *= uLicht * 1.55; }
  else { a *= 1. - smoothstep(.8, 1., k); col *= uLicht; }
  if (a < .004) discard; gl_FragColor = vec4(col * a, a);
}`;

export class Teilchen {
  constructor(root) {
    this.tex = new THREE.Texture(); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.flipY = false; this.tex.anisotropy = 4; this.tex.minFilter = THREE.LinearMipmapLinearFilter; this.licht = { value: new THREE.Vector3(.80, .74, .66) };
    const u = { uAtlas: { value: this.tex }, uLicht: this.licht, uGain: { value: 1 } };
    this.boden = new Pool(root, { name: 'wucht-boden', geometry: quad(), layout: LAYOUT, capacity: 90, vert: VERT, frag: FRAG, uniforms: u, order: 11 });
    this.luft = new Pool(root, { name: 'wucht', geometry: quad(), layout: LAYOUT, capacity: 1600, vert: VERT, frag: FRAG, uniforms: u, order: 30 }); this.density = 1; this.kalt = 0; this.staub = new Konto(110);
  }
  async load(url) { await bildIn(this.tex, url); }
  put(pool, t, x, y, z, vx, vy, vz, life, s0, s1, rot, spin, feld, art, g, alpha) { const d = pool.d, o = pool.alloc(t + life); d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = t; d[o + 4] = vx; d[o + 5] = vy; d[o + 6] = vz; d[o + 7] = life; d[o + 8] = s0; d[o + 9] = s1; d[o + 10] = rot; d[o + 11] = spin; d[o + 12] = feld; d[o + 13] = art + (art === M.BURST || art === M.SPARK || art === M.SWING ? this.kalt : 0); d[o + 14] = g; d[o + 15] = alpha; }
  many(n) { n *= this.density; const k = Math.floor(n); return k + (Math.random() < n - k ? 1 : 0); }
  /** Funkenstoß; ang = Bildrichtung für einseitige Stöße, sonst rundum */
  burst(t, x, y, z, size, ang = null, life = .15) { this.put(this.luft, t, x, y, z, 0, 0, 0, life, size * (ang === null ? .46 : .7), size * (ang === null ? .74 : 1.1), ang ?? Math.random() * 6.283, 0, ang === null ? RUND[Math.random() * RUND.length | 0] : Math.random() < .5 ? 4 : 6, M.BURST, 0, 1); }
  /** einzelne Funken fliegen in Richtung dx,dz */
  sparks(t, x, y, z, n, dx, dz, v, size = .075) { for (n = this.many(n); n > 0; n--) { const a = Math.atan2(dz, dx) + (Math.random() - .5) * 2.4, s = v * rnd(.35, 1); this.put(this.luft, t, x, y, z, Math.cos(a) * s, rnd(.8, 4.2), Math.sin(a) * s, rnd(.18, .46), size * rnd(.7, 1.3), size * .4, 0, 0, 52, M.SPARK, -13, 1); } }
  dust(t, x, z, n, dx, dz, v, size, alpha = .5, r = .2) { for (n = this.many(n); n > 0; n--) { const a = Math.random() * 6.283, q = v * rnd(.5, 1), px = x + Math.cos(a) * r, pz = z + Math.sin(a) * r, s = size * rnd(.75, 1.25), L = rnd(.55, 1.05); if (!this.staub.nimm(clock.value, t + L, s * s)) return; this.put(this.luft, t, px, heightAt(px, pz), pz, (dx + Math.cos(a) * .55) * q, rnd(.1, .5), (dz + Math.sin(a) * .55) * q, L, s * 1.05, s * 1.45, rnd(-.14, .14), rnd(-.12, .12), 16, M.DUST, rnd(-.01, .01), alpha * rnd(.7, 1)); } }
  chips(t, x, z, n, dx, dz, v, size) { for (n = this.many(n); n > 0; n--) { const a = Math.random() * 6.283, q = v * rnd(.3, 1), f = 48 + (Math.random() < .5 ? 0 : 2) + (Math.random() < .5 ? 0 : 1) + (Math.random() < .5 ? 0 : 8); this.put(this.luft, t, x + Math.cos(a) * .25, heightAt(x, z) + .12, z + Math.sin(a) * .25, (dx * .8 + Math.cos(a) * .7) * q, rnd(.7, 1.5) * v, (dz * .8 + Math.sin(a) * .7) * q, rnd(1.6, 2.8), size * rnd(.45, 1.15), 0, a, rnd(-9, 9), f, M.CHIP, -15, 1); } }
  /** gesprungenes Pflaster; fern = Blickrichtung am Boden, damit das gemalte Licht von hinten links kommt */
  cracks(t, x, z, R, life, fern = 0) { this.put(this.boden, t, x, 0, z, 0, 0, 0, life, R, R, fern + rnd(-.45, .45), 0, KRATER[Math.random() * 4 | 0], M.GROUND, 0, 1); }
  /** Schwung einer schweren Waffe; seite 1 oder -1, tilt neigt den Bogen */
  swing(t, x, y, z, R, yaw, seite, tilt, life = .24, alpha = .6) { this.put(this.luft, t, x, y, z, tilt, 0, 0, life, R, R, yaw, 0, 64 + (Math.random() < .5 ? 0 : 2), M.SWING, seite, alpha); }
  /** kurzer Hieb am Treffpunkt, ang = Bildrichtung */
  cut(t, x, y, z, size, ang, life = .13) { this.put(this.luft, t, x, y, z, 0, 0, 0, life, size * .8, size * 1.15, ang, 0, 68 + (Math.random() < .5 ? 0 : 2), M.BURST, 0, .9); }
  flush() { this.boden.flush(); this.luft.flush(); }
  clear() { this.staub.leer(); this.boden.clear(); this.luft.clear(); }
  dispose() { this.boden.dispose(); this.luft.dispose(); this.tex.dispose(); }
}
