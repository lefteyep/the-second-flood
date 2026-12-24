// Gemalte Bilder für die großen Zauber: ein Bilderbogen (assets/fx/zauber.webp, 6 x 11 Einheiten), ein Zeichenaufruf. Bewegung und Aufbau rechnet der Shader.
import * as THREE from 'three';
import { Pool, Konto, clock, quad, reif, rnd, heightAt } from '../vfx/core.js';
import { bildIn } from '../bilder.js';

const LAYOUT = [['aA', 4], ['aB', 4], ['aC', 4], ['aD', 4], ['aE', 4], ['aF', 4]];
/** Felder im Bogen: x, y, breite, höhe in Einheiten, y zählt von oben */
export const BILD = {
  blitz: [[0, 0, 1, 3], [1, 0, 1, 3], [2, 0, 1, 3]], sturm: [3, 0, 2, 2], asche: [3, 2, 2, 2], siegel: [3, 4, 2, 2], fluegel: [0, 3, 3, 2],
  feder: [[5, 0, .5, 2], [5.5, 0, .5, 2], [5, 2, .5, 2], [5.5, 2, .5, 2]], maske: [5, 4, 1, 1], // darunter: dieselbe Maske, Maul offen
  sichel: [[0, 5, 1, 1], [1, 5, 1, 1], [2, 5, 1, 1], [0, 6, 1, 1], [1, 6, 1, 1], [2, 6, 1, 1]], schnitt: [[3, 6, 1, 1], [4, 6, 1, 1], [5, 6, 1, 1]],
  kranz: [0, 7, 2, 2], weide: [2, 7, 2, 2], krone: [4, 7, 1, .68], speer: [5, 7, .33, 1], wehen: [5.34, 7, .66, 1], reiter: [4, 8, 1, 1], klage: [5, 8, 1, 1], blatt: [[1.5, 9, .25, 1], [1.5, 9, .25, 1], [1.75, 9, .25, 1]],
  zweig: [[3.52, 4.52, .47, .96], [4.01, 4.52, .47, .96]], // hängende Weidenzweige, liegen in der leeren Mitte des Siegelrings
  ranke: [[0, 9, .5, 1], [.5, 9, .5, 1], [1, 9, .5, 1]], kerze: [[2, 9, .5, 1], [2.5, 9, .5, 1]], deckel: [[3, 9, .5, 1], [3.5, 9, .5, 1]], arm: [[4, 9, .5, 1], [4.5, 9, .5, 1]], kette: [[5, 9, .5, 1], [5.5, 9, .5, 1]],
  schlacke: [[0, 10, 1, 1], [1, 10, 1, 1], [2, 10, 1, 1], [3, 10, 1, 1]], scholle: [[4, 10, 1, .5], [4, 10.5, 1, .5]], brocken: [[5, 10, .5, .5], [5.5, 10, .5, .5]],
};
const A = { BLITZ: 0, SCHEIBE: 1, FREI: 2, FLUEGEL: 3, HIEB: 4, SCHNITT: 5, MASKE: 6, STECKT: 7, WAECHST: 8, GEIST: 9, SCHWEBT: 10, HAENGT: 11, PFEIL: 12 };
// aA Ort, Beginn | aB Geschwindigkeit, Dauer | aC halbe Breite, halbe Höhe, Drehung, Drehtempo | aD Feld | aE Art, Deckung, Helligkeit, Leuchtanteil | aF je nach Art
const VERT = /* glsl */`
varying vec2 vUv, vP; varying vec4 vK, vF; varying float vT, vArt; varying vec2 vW;
void main(){
  vW = vec2(0.); float t = uT - aA.w, life = aB.w, k = t / max(life, 1e-4); if (t < 0. || k >= 1. || life <= 0.) { gl_Position = vec4(2., 2., 2., 1.); return; }
  int m = int(aE.x + .5); vec2 c = position.z < -.5 ? normalize(position.xy) * (length(position.xy) > .9 ? 1. : aB.x) : position.xy, h = aC.xy; vec3 p = aA.xyz, v = aB.xyz; float rot = aC.z + aC.w * t; vec4 mv;
  if (m == 0) { c.x *= .68; float y = c.y * .5 + .5; p.xz += vec2(viewMatrix[0].x, viewMatrix[2].x) * (c.x * h.x + aC.z * y * h.y); p.y += (y - .085) * h.y * 2.; mv = viewMatrix * vec4(p, 1.); mv.z += .6; } // steht aufrecht auf dem Einschlag
  else if (m == 1) { v = vec3(0.); vec2 w = p.xz + rot2(rot) * c * h * (aF.z > 0. ? mix(aF.z, 1., 1. - pow(1. - min(t / .7, 1.), 3.)) : 1.); vW = w; mv = viewMatrix * vec4(w.x, heightAt(w) + p.y, w.y, 1.); mv.z += .06; }
  else if (m == 2) { p += v * t; p.x += sin(t * 2.3 + aA.x) * .35 * t; p.y = max(p.y + .5 * aF.x * t * t, heightAt(p.xz) + .06); mv = viewMatrix * vec4(p, 1.); mv.xy += rot2(rot) * (c * vec2(h.x * (.45 + .55 * abs(cos(t * 3.1 + aA.z))), h.y)); mv.z += .3; } // Feder taumelt herab
  else if (m == 3) { // Flügel: Wurzel am Helden, schlägt einmal auf und breitet sich aus
    float T = aF.z, s = aC.z, u = c.x * .5 + .5, q = min(t, T), auf = 1. - pow(1. - min(t / .16, 1.), 3.); vec3 d = vec3(aF.x, 0., aF.y), a = vec3(-aF.y, 0., aF.x) * s;
    float fl = mix(1.35, .34, auf) + .22 * sin(t * 13.) * exp(-t * 2.) + u * .22; p += d * length(v) * q; vec3 aus = a * cos(fl) + vec3(0., sin(fl), 0.);
    p += aus * u * 2. * h.x * mix(.55, 1., auf) + d * ((c.y - .35) * h.y - u * u * h.x * .5) + vec3(0., (c.y - .35) * h.y * .45, 0.); mv = viewMatrix * vec4(p, 1.); mv.z += .3; }
  else if (m == 4) { vec2 w = rot2(rot) * c * h; mv = viewMatrix * vec4(p + vec3(w.x, w.x * aF.x + w.y * aF.y, w.y), 1.); mv.z += .3; }
  else if (m == 5) { mv = viewMatrix * vec4(p, 1.); mv.xy += rot2(rot) * c * h; mv.z += .7; }
  else if (m == 6) { p += v * (1. - exp(-1.6 * t)) / 1.6; mv = viewMatrix * vec4(p, 1.); mv.xy += c * h * mix(.55, 1., 1. - pow(1. - min(t / .5, 1.), 3.)); mv.z += .2; }
  else if (m == 8) { float y = c.y * .5 + .5, f = 1. - pow(1. - min(t / aF.x, 1.), 3.) - smoothstep(life - .45, life, t); p.y += y * h.y * 2. - .1 - (1. - f) * h.y * 2.1; p.xz += vec2(viewMatrix[0].x, viewMatrix[2].x) * (c.x * h.x + (aC.z + .05 * sin(t * 2.2 + aA.x * 3.)) * y * y * h.y); mv = viewMatrix * vec4(p, 1.); mv.z += .1; } // wächst aus dem Boden und sinkt wieder ein
  else if (m == 9) { p += v * t; p.y += .12 * sin(t * 5. + aA.x); mv = viewMatrix * vec4(p, 1.); mv.xy += vec2(c.x * aF.x, c.y) * h * mix(.7, 1., min(t / .35, 1.)); mv.z += .4; }
  else if (m == 10) { p += v * t; mv = viewMatrix * vec4(p, 1.); mv.xy += c * h; mv.z += .5; }
  else if (m == 12) { vec3 d = normalize(v), s = normalize(cross(d, cameraPosition - p)); p += v * t - d * (c.y + 1.) * h.y + s * c.x * h.x; mv = viewMatrix * vec4(p, 1.); mv.z += .5; } // fliegt mit der Spitze voran
  else if (m == 11) { float y = .5 - c.y * .5; p.y -= y * h.y * 2.; p.xz += vec2(viewMatrix[0].x, viewMatrix[2].x) * (c.x * h.x + .11 * sin(t * 1.1 + aA.x * 2. - y * 1.3) * y * y * h.y); mv = viewMatrix * vec4(p, 1.); mv.z += .3; } // Zweig hängt herab und wiegt sich unten
  else { float f = min(t / .17, 1.); float y = c.y * .5 + .5; p.y += (1. - f * f) * 9. + y * h.y * 2. - .42 + .05 * sin(min(max(t - .17, 0.) * 40., 12.56)) ; p.xz += vec2(viewMatrix[0].x, viewMatrix[2].x) * (c.x * h.x + aC.z * y * h.y); mv = viewMatrix * vec4(p, 1.); mv.z += .15; } // Feder schlägt ein und bleibt stecken
  gl_Position = projectionMatrix * mv; vP = c; vT = t; vArt = aE.x; vK = vec4(k, aE.yzw); vF = aF; if (m == 3 || m == 7 || m == 8 || m == 0) vF.w = life - t;
  vec2 q = clamp(c * .5 + .5, .004, .996); q.y = 1. - q.y; vUv = (aD.xy + q * aD.zw) / vec2(6., 11.);
}`;
const FRAG = /* glsl */`
uniform sampler2D uAtlas; uniform vec3 uLicht; varying vec2 vUv, vP; varying vec4 vK, vF; varying float vT, vArt; varying vec2 vW;
void main(){
  int m = int(vArt + .5); float k = vK.x, a = vK.y, g = vK.z, add = vK.w; vec2 uv = vUv; float r = length(vP);
  if (m == 6 || m == 9) uv += (vec2(vn(vP * 2.4 + vec2(0., -vT * 1.4)), vn(vP * 2.4 + vec2(5., -vT * 1.4))) - .5) * .009 * (1. + 2. * k);
  vec4 c = texture2D(uAtlas, uv); if (m == 6) { vec4 o = texture2D(uAtlas, uv + vec2(0., 1. / 11.)); c = mix(c, o, smoothstep(vF.x, vF.x + .16, vT)); }
  a *= c.a; vec3 col = c.rgb; float L = max(col.r, max(col.g, col.b));
  if (m == 0) { float y = vP.y * .5 + .5, an = smoothstep(1. - vT / .045, 1. - vT / .045 + .08, y); float fl = vT < .07 ? 2.6 : (.55 + .9 * step(.45, hash1(floor(vT * 26.) + vF.x))) * (1. - k); a *= an * min(fl, 1.); g *= .7 + fl * .8; a *= smoothstep(1., .8, y); }
  else if (m == 1) { a *= smoothstep(0., .35, vT) * (1. - smoothstep(1. - vF.w, 1., k)); if (vF.x > 0.) { a *= ground(vW); float w = fract(atan(vP.x, vP.y) / 6.28318 + 1.); float z = smoothstep(w - .04, w, vT / vF.x); a *= max(z, smoothstep(.55, .3, r)); g *= 1. + 1.6 * exp(-abs(vT / vF.x - w) * 22.) + .12 * sin(vT * 2.4); } if (vF.y > 0.) g *= 1. + vF.y * pow(max(0., sin(vT * 7.3 + vP.x * 3.) * sin(vT * 17.1)), 6.); { float n = vn(vP * 3. + vT * .5); if (add < .5) a *= .62 + .6 * n; } }
  else if (m == 2) a *= smoothstep(0., .1, vT) * (1. - smoothstep(.7, 1., k));
  else if (m == 3) { float w = vP.x * .5 + .5, e = vn(vP * vec2(9., 5.)), z = 1. - vF.w / .4; a *= smoothstep(0., .07, vT) * smoothstep(z * 1.5 - .5, z * 1.5 - .3, e * .55 + (1. - w) * .5); g *= 1. + 1.2 * exp(-vT * 7.); } // löst sich von den Spitzen her auf
  else if (m == 4 || m == 5) { float s = vF.z, x = vP.x * s * .5 + .5, f = 1. - pow(1. - min(k * 2.6, 1.), 2.); a *= smoothstep(f + .02, f - .06, x) * smoothstep(k * 1.75 - .95, k * 1.75 - .5, x + .22 * (vn(vP * 8.) - .5)); g *= 1. + 1.6 * exp(-abs(x - f) * 9.) * (1. - k); }
  else if (m == 6) { a *= smoothstep(0., .35, vT) * (1. - smoothstep(.62, 1., k)) * smoothstep(-1., -.55, vP.y); g *= 1. + smoothstep(vF.x, vF.x + .1, vT) * .8 * exp(-(vT - vF.x) * 2.); }
  else if (m == 8) { a *= smoothstep(0., .3, vF.w) * smoothstep(0., .05, vP.y * .5 + .5 - .02 - .13 * vP.x * vP.x); } // Fußlinie gewölbt, sonst steht das Bild auf einem geraden Strich
  else if (m == 9) { a *= smoothstep(0., .25, vT) * (1. - smoothstep(.65, 1., k)) * smoothstep(-1., -.6, vP.y); }
  else if (m == 12) { a *= smoothstep(0., .03, vT) * (1. - smoothstep(.85, 1., k)); g *= 1. + .8 * smoothstep(.2, -1., vP.y); }
  else if (m == 10) a *= smoothstep(0., .2, vT) * (1. - smoothstep(.7, 1., k));
  else if (m == 11) { float y = .5 - vP.y * .5, o = min(vT / .75, 1.); a *= smoothstep(y - .12, y, o * 1.12) * (1. - smoothstep(.72, 1., k)); }
  else { g *= 1. + .8 * exp(-max(vT - .17, 0.) * 6.); a *= smoothstep(0., .06, vT) * smoothstep(0., .45, vF.w) * smoothstep(-.80, -.70, vP.y + .10 * sin(vP.x * 9.)); float fu = smoothstep(.45, -.7, vP.y) * smoothstep(.12, .25, vT); col += mix(vec3(1.5, .72, .18), vec3(.42, .56, .58), vF.y) * fu * fu * (.95 + .25 * sin(vT * 3. + vF.x));  g *= 1. + smoothstep(.5, .1, vF.w); }
  if (a < .004) discard; col *= mix(uLicht * 1.3, vec3(1.), max(add, smoothstep(.55, .95, L) * .8)) * g; gl_FragColor = vec4(col * a, a * (1. - add));
}`;

export class Malerei {
  constructor(root) {
    this.tex = new THREE.Texture(); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.flipY = false; this.tex.anisotropy = 4; this.tex.minFilter = THREE.LinearMipmapLinearFilter; this.bereit = false; this.stufe = 2; this.konto = new Konto(8); this.hiebe = new Konto(34);
    const ring = reif(.5), P = ring.attributes.position; for (let i = 0; i < P.count; i++) P.setXYZ(i, P.getX(i) * 2 - 1, P.getY(i) * 2 - 1, -1); // z = -1: Ring, Innenrand kommt je Bild aus aB.x
    const mk = (name, cap, order, geometry = quad(), live = false) => new Pool(root, { name, live, geometry, layout: LAYOUT, capacity: cap, vert: VERT, frag: FRAG, order, uniforms: { uAtlas: { value: this.tex }, uLicht: { value: new THREE.Vector3(.80, .74, .66) }, uGain: { value: 1 } } });
    this.flach = mk('zauber-flach', 24, 14, ring); this.hoch = mk('zauber', 220, 31); this.marke = mk('zauber-marke', 12, 31, quad(), true); this.pools = [this.flach, this.hoch, this.marke];
  }
  async load(url, halb) { if (!halb) { try { await bildIn(this.tex, url); this.bereit = true; } catch { console.warn('Zauberbilder fehlen'); } return; } const im = new Image(); im.src = url; try { await im.decode(); } catch { console.warn('Zauberbilder fehlen'); return; } let q = im; { q = document.createElement('canvas'); q.width = im.naturalWidth >> 1; q.height = im.naturalHeight >> 1; q.getContext('2d').drawImage(im, 0, 0, q.width, q.height); } this.tex.image = q; this.tex.needsUpdate = true; this.bereit = true; }
  /** Feste Obergrenze für große, durchsichtige Flächen: ist sie erreicht, fällt die neue weg. Hoch 8, mittel 4, niedrig 2 */
  platz(t, life) { return this.konto.nimm(clock.value, t + life, 1); }
  setQuality(n) { this.stufe = n === 'low' ? 0 : n === 'medium' ? 1 : 2; this.konto.max = [2, 4, 8][this.stufe]; this.hiebe.max = [10, 20, 34][this.stufe]; }
  leer() { this.konto.leer(); this.hiebe.leer(); }
  put(pool, t, x, y, z, life, b, art, w, h, o) {
    if (!this.bereit) return;
    const D = pool.d; let i = pool.alloc(t + life); D[i++] = x; D[i++] = y; D[i++] = z; D[i++] = t; D[i++] = o.vx || 0; D[i++] = o.vy || 0; D[i++] = o.vz || 0; D[i++] = life; D[i++] = w; D[i++] = h; D[i++] = o.rot || 0; D[i++] = o.spin || 0;
    D[i++] = b[0]; D[i++] = b[1]; D[i++] = b[2]; D[i++] = b[3]; D[i++] = art; D[i++] = o.a ?? 1; D[i++] = o.g ?? 1; D[i++] = o.add ?? 0; D[i++] = o.f0 || 0; D[i++] = o.f1 || 0; D[i++] = o.f2 || 0; D[i] = o.f3 || 0;
  }
  blitz(t, x, z, h, a = 1, life = .34) { this.put(this.hoch, t, x, heightAt(x, z), z, life, BILD.blitz[Math.random() * 3 | 0], A.BLITZ, h * .167 * (Math.random() < .5 ? -1 : 1), h * .5, { rot: rnd(-.16, .16), a, g: 1.7, add: .55, f0: Math.random() * 40 }); }
  /** flach über dem Boden: hoch = Abstand zum Boden, ein = Anfangsgröße, aus = Anteil der Dauer zum Verblassen */
  scheibe(t, x, z, bild, R, hoch, life, o = {}) { if (o.zweite && this.stufe < 2 || !this.platz(t, life)) return; this.put(this.flach, t, x, hoch, z, life, bild, A.SCHEIBE, R, R, { vx: o.voll ? 0 : bild === BILD.siegel ? .7 : .5, rot: o.rot ?? Math.random() * 6.283, spin: o.spin || 0, a: o.a, g: o.g, add: o.add, f0: o.zeiger || 0, f1: o.zucken || 0, f2: o.ein || 0, f3: o.aus ?? .15 }); }
  feder(t, x, y, z, h, vx, vy, vz, life) { if (this.stufe < 2 && Math.random() < .5) return; this.put(this.hoch, t, x, y, z, life, BILD.feder[Math.random() * 4 | 0], A.FREI, h * .25, h, { vx, vy, vz, rot: Math.random() * 6.283, spin: rnd(-2.2, 2.2), f0: -1.6, g: 1.15 }); }
  fluegel(t, x, y, z, dx, dz, seite, w, h, v, T, life, g = 1.4) { this.put(this.hoch, t, x, y, z, life, BILD.fluegel, A.FLUEGEL, w * .5, h * .5, { vx: v, rot: seite, f0: dx, f1: dz, f2: T, g, add: .15 }); }
  /** gemalter Hieb in der Ebene um einen Punkt; kx, kz = Neigung */
  sichel(t, x, y, z, R, rot, seite, kx, kz, life = .3, g = 1.15) { if (!this.hiebe.nimm(clock.value, t + life, R)) return; this.put(this.hoch, t, x, y, z, life, BILD.sichel[Math.random() * 6 | 0], A.HIEB, R, R, { rot, f0: kx, f1: kz, f2: seite, g, add: .1, a: .72 }); }
  schnitt(t, x, y, z, R, rot, life = .18, g = 1.7) { this.put(this.hoch, t, x, y, z, life, BILD.schnitt[Math.random() * 3 | 0], A.SCHNITT, R, R, { rot, f2: Math.random() < .5 ? 1 : -1, g, add: .35 }); }
  maske(t, x, y, z, R, life, brüllt, a = .9) { if (!this.platz(t, life)) return; this.put(this.hoch, t, x, y, z, life, BILD.maske, A.MASKE, R, R, { vy: 1.5, f0: brüllt, a, g: 1.1 }); }
  /** wächst aus dem Boden: Ranke, Kerze, Sargdeckel, Arm; h = Höhe in m */
  wachse(t, x, z, art, h, life, neigung = 0, dauer = .28, g = 1.15) { if (!this.hiebe.nimm(clock.value, t + life, .35)) return; const l = BILD[art], b = l[Math.random() * l.length | 0]; this.put(this.hoch, t, x, heightAt(x, z), z, life, b, A.WAECHST, h * .5 * b[2] / b[3] * (Math.random() < .5 ? -1 : 1), h * .5, { rot: neigung, f0: dauer, g }); }
  geist(t, x, y, z, bild, R, life, o = {}) { if (!this.platz(t, life)) return; this.put(this.hoch, t, x, y, z, life, bild, A.GEIST, R, R, { vx: o.vx, vy: o.vy, vz: o.vz, f0: o.seite || 1, a: o.a ?? .85, g: o.g ?? 1.35, add: .25 }); }
  /** steht frei in der Luft, zur Kamera gedreht: Krone, Blätter im Wind */
  schwebt(t, x, y, z, bild, R, life, o = {}) { this.put(this.hoch, t, x, y, z, life, bild, A.SCHWEBT, R, R * bild[3] / bild[2], { vx: o.vx, vy: o.vy, vz: o.vz, a: o.a, g: o.g ?? 1.2, add: o.add ?? .15 }); }
  /** Weidenkrone über einem gezeichneten Helden, jedes Bild neu gesetzt (kein Alter, folgt der Figur) */
  krone(x, y, z, R, a) { this.put(this.marke, clock.value - 1, x, y + .06 * Math.sin(clock.value * 1.6), z, 2.2, BILD.krone, A.SCHWEBT, R, R * .68, { a, g: .85, add: 0 }); }
  /** hängender Weidenzweig: y = Oberkante, h = Länge */
  zweig(t, x, y, z, h, life, a = .9) { if (!this.hiebe.nimm(clock.value, t + life, 1)) return; const b = BILD.zweig[Math.random() * 2 | 0]; this.put(this.hoch, t, x, y, z, life, b, A.HAENGT, h * .5 * b[2] / b[3] * (Math.random() < .5 ? -1 : 1), h * .5, { a, g: 1.1 }); }
  /** derselbe Speer waagrecht als Geschoss, ab t in Richtung dx, dz */
  pfeil(t, x, y, z, dx, dz, v, h, life) { this.put(this.hoch, t, x, y, z, life, BILD.speer, A.PFEIL, h * .165, h * .5, { vx: dx * v, vz: dz * v, g: 1.15, add: .1 }); }
  /** silberner Speer aus Abendlicht: fällt herab und bleibt stecken */
  speer(t, x, z, h, life, neigung = 0) { this.put(this.hoch, t, x, heightAt(x, z), z, life, BILD.speer, A.STECKT, h * .165, h * .5, { rot: neigung, g: 1.5, add: .1, f1: 1 }); }
  brocken(t, x, y, z, h, vx, vy, vz, life) { this.put(this.hoch, t, x, y, z, life, BILD.brocken[Math.random() * 2 | 0], A.FREI, h, h, { vx, vy, vz, rot: Math.random() * 6.283, spin: rnd(-5, 5), f0: -16, g: 1.1 }); }
  blatt(t, x, y, z, h, vx, vy, vz, life) { if (this.stufe < 2 && Math.random() < .5) return; const i = Math.random() * 3 | 0; this.put(this.hoch, t, x, y, z, life, BILD.blatt[i], A.FREI, h * .3, h * 1.25, { vx, vy, vz, rot: Math.random() * 6.283, spin: rnd(-2.2, 2.2), f0: -.5, g: i > 1 ? .6 : 1.25 }); }
  steckfeder(t, x, z, h, life, neigung) { this.put(this.hoch, t, x, heightAt(x, z), z, life, BILD.feder[Math.random() * 4 | 0], A.STECKT, h * .25 * .5 * 1.15, h * .5, { rot: neigung, g: 1.2 }); }
}
