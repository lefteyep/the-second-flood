// Wasser und Staubtiere der Völker Tideshell, Bronzehorn und Dunefang: zwei Zeichenaufrufe, alles gerechnet. Bildbogen herde.webp: Ochse und Hyäne im Lauf, gezeichnet aus den eigenen Figuren.
// Die Listen sind gedeckelt (setQuality); ist die Grenze erreicht, fällt das Neue weg. Der Bogen wird erst geladen, wenn eines der Völker mitspielt.
import * as THREE from 'three';
import { Pool, Konto, clock, grid, quad, rnd, heightAt } from './core.js';
import { kompaktIn } from '../kompakt.js';

/** FRONT gerade Welle, RING läuft als Kreis hinaus oder herein, KRONE Aufschlag im Wasser, KRATZER gerissener Boden, SPUR Hufspur, TEICH stehendes Wasser im Kreis */
export const W = { FRONT: 0, RING: 1, KRONE: 2, KRATZER: 3, SPUR: 4, TEICH: 5 };
export const TIER = { OCHSE: 0, HYAENE: 1 };

// wA Ort x z, Alter, Art | wB Richtung, halbe Breite oder Halbmesser, Höhe | wC Länge des Auslaufs, Deckung, Zufall, Anteil der Dauer
const VERT = /* glsl */`
varying vec3 vN, vW; varying vec4 vS, vK; varying vec2 vB;
vec3 profil(float v, float H, float L){ vec3 z = vec3(0.); // x = nach vorn, y = hoch: Fuß, hohle Stirn, überhängende Lippe, langer Rücken
  if (v < .4) { float s = v / .4, i = 1. - s; vec2 p = i*i*i*vec2(.46, 0.) + 3.*i*i*s*vec2(-.10, .02) + 3.*i*s*s*vec2(-.20, .72) + s*s*s*vec2(.34, 1.); z = vec3(p * H, 0.); }
  else { float s = (v - .4) / .6, i = 1. - s; vec2 p = i*i*i*vec2(.34*H, H) + 3.*i*i*s*vec2(-.10*H, 1.16*H) + 3.*i*s*s*vec2(-.9*H, .10*H) + s*s*s*vec2(-L, 0.); z = vec3(p, 0.); }
  return z; }
vec3 ort(float u, float v){
  vec2 c = wA.xy; float H = wB.w, m = wA.w; vec3 z = vec3(c.x, 0., c.y); // ein einziges return: sonst meldet Direct3D "möglicherweise nicht gesetzt"
  if (m < .5) { vec2 d = wB.xy, q = vec2(-d.y, d.x); float s = u * 2. - 1., e = 1. - pow(abs(s), 3.5); vec2 b = c + q * s * wB.z * (1. + .05 * sin(uT * 5. + s * 7.)); float n = .74 + .52 * vn(b * .75 - d * uT * 1.3 + wC.z); vec3 p = profil(v, H * e * n + .02, wC.x * (.55 + .45 * e)); vec2 w = b + d * (p.x - .42 * wB.z * s * s); z = vec3(w.x, p.y, w.y); }
  else if (m < 1.5) { float a = u * 6.28318; vec2 d = vec2(cos(a), sin(a)); float n = .55 + .9 * vn(d * 2.6 + wC.z + uT * .5); vec3 p = profil(v, H * n + .02, wC.x); float r = max(.05, wB.z * (.95 + .13 * vn(d * 2.1 + wC.z * 1.7) + .05 * vn(d * 7. + wC.z)) + p.x * wB.x); vec2 w = c + d * r; z = vec3(w.x, p.y, w.y); }
  else if (m < 2.5) { float a = u * 6.28318; vec2 d = vec2(cos(a), sin(a)); float n = vn(d * 4.5 + wC.z), k = wC.w, h = H * (.45 + 1.1 * n) * 3.6 * k * (1. - k) * 1.1; float r = wB.z * (.35 + .65 * sqrt(k)) * (1. + v * v * (.30 + .5 * k)); vec2 w = c + d * r; z = vec3(w.x, v * h - .05, w.y); }
  else if (m > 4.5) { float a = u * 6.28318; vec2 d = vec2(cos(a), sin(a)); float r = wB.z * (1. - v) * (.95 + .09 * vn(d * 2.3 + wC.z) + .03 * sin(uT * 2.1 + a * 5.)); vec2 w = c + d * r; float s = smoothstep(0., .16, v), n = vn(w * .9 + uT * .8 + wC.z) * .6 + vn(w * 2.3 - uT * 1.3) * .4; z = vec3(w.x, H * s * (.62 + .62 * n) + .02, w.y); }
  else { vec2 p = vec2(u, v) * 2. - 1.; vec2 d = wB.xy, q = vec2(-d.y, d.x); vec2 w = c + q * p.x * wB.z + d * p.y * (m > 3.5 ? wC.x : wB.z); z = vec3(w.x, 0., w.y); }
  return z; }
void main(){
  float u = position.x, v = position.y, m = wA.w; vec3 p = ort(u, v); float g = heightAt(p.xz); bool flach = m > 2.5 && m < 4.5;
  if (!flach) { vec3 a = ort(u + .012, v) - ort(u - .012, v), b = ort(u, min(v + .02, 1.)) - ort(u, max(v - .02, 0.)); vN = normalize(cross(a, b) + vec3(0., 1e-5, 0.)); } else vN = vec3(0., 1., 0.);
  p.y += g + (flach ? .02 : 0.); vW = p; vec4 mv = viewMatrix * vec4(p, 1.); mv.z += flach ? .05 : .08; gl_Position = projectionMatrix * mv;
  vS = vec4(u, v, m, wC.y); vK = vec4(wA.z, wC.z, wC.w, m < .5 ? wB.z * 2. : wB.z * 6.28); vB = vec2(p.y - g, wB.w); }`;
const FRAG = /* glsl */`
varying vec3 vN, vW; varying vec4 vS, vK; varying vec2 vB;
float netz(vec2 p){ float a = abs(vn(p) * 2. - 1.), b = abs(vn(p * 2.1 + 4.3) * 2. - 1.); return 1. - min(a, b * 1.15); } // Schaumfäden zwischen Blasen
void main(){
  float u = vS.x, v = vS.y, m = vS.z, a = vS.w, z = vK.y, k = vK.z; vec3 c;
  bool teich = m > 4.5, krone = m > 1.5 && m < 2.5;
  if (m > 2.5 && !teich) { a *= ground(vW.xz); vec2 p = vec2(u, v) * 2. - 1.; float d = 0., hell = 0.;
    if (m < 3.5) { for (int i = 0; i < 4; i++) { float f = float(i), x = (f - 1.5) * .42 + .16 * p.y * p.y - .08 + .05 * (vn(vec2(p.y * 6. + f * 9., z)) - .5), l = .92 - .17 * abs(f - 1.4), y = clamp((p.y + l) / (2. * l), 0., 1.), w = .085 * sqrt(max(y * (1. - y) * 4., 0.)) * (.55 + .8 * y) * (.7 + .6 * vn(vec2(p.y * 11., f * 5. + z))); float e = abs(p.x - x), da = smoothstep(-.02, .06, vK.x * 7. - (1. - y) - f * .22); d = max(d, smoothstep(w, w * .45, e) * da * step(.002, w)); hell = max(hell, smoothstep(w * 2.1, w, e) * smoothstep(w * .6, w, e) * da * step(.02, w)); }
      c = mix(vec3(.030, .010, .006), vec3(.62, .13, .035) * (1.1 + .5 * sin(uT * 3.1)), smoothstep(.55, 1., d) * smoothstep(.35, .8, vn(vW.xz * 6. + z))); c = mix(vec3(.52, .40, .27), c, smoothstep(.1, .5, d)); a *= max(d * .92, hell * .55); }
    else { float L = vK.w; float y = v, da = smoothstep(0., .06, k * 6. - y); vec2 q = vec2(p.x * 1.0, y * L * 1.1); float n = fbm(vW.xz * 3.4 + z); float s = 0.; vec2 hm = vec2(p.x * vK.w / 6.283, y * L * 2.) / vec2(.55, .80); hm.y += .5 * mod(floor(hm.x), 2.) + hash1(floor(hm.x) + z); vec2 zl = floor(hm), h = (fract(hm) - .5) * vec2(.55, .80) + (vec2(hash2(zl), hash2(zl + 7.)) - .5) * vec2(.22, .3); s = smoothstep(.17, .10, length(h * vec2(1.25, 1.))) * smoothstep(.008, .022, abs(h.x)) * step(.3, hash2(zl + 3.)); // Paarhufe
      float w = smoothstep(1., .45, abs(p.x) + (n - .5) * .9); c = mix(vec3(.30, .235, .165), vec3(.055, .04, .028), max(s, .5 * smoothstep(.5, .3, n))); a *= w * da * (.10 + .42 * s) * smoothstep(0., .08, y) * smoothstep(1., .85, y); }
    if (a < .01) discard; gl_FragColor = vec4(c * a, a); }
  else {
    vec3 V = normalize(cameraPosition - vW), L = normalize(vec3(-.457, .812, .355)), N = normalize(vN); if (dot(N, V) < 0.) N = -N;
    float lauf = v < .4 ? v * 2.2 : .88 + (v - .4) * 3.2; vec2 q = vec2(u * vK.w, lauf * vB.y);
    vec2 r = vW.xz * 2.6 + N.xz * .4; float t = uT; float n1 = vn(r + t * 1.6), n2 = vn(r * 3.1 - t * 2.1); vec2 w1 = vec2(n1 - vn(r + t * 1.6 + vec2(.22, 0.)), n1 - vn(r + t * 1.6 + vec2(0., .22))), w2 = vec2(n2 - vn(r * 3.1 - t * 2.1 + vec2(.3, 0.)), n2 - vn(r * 3.1 - t * 2.1 + vec2(0., .3)));
    if (teich) { float n3 = vn(vW.xz * 1.1 + vec2(t * .9, -t * .6)), n4 = vn(vW.xz * 1.1 + vec2(t * .9 + .25, -t * .6)), n5 = vn(vW.xz * 1.1 + vec2(t * .9, -t * .6 + .25)); N = normalize(N + vec3(n3 - n4, 0., n3 - n5) * 1.6); }
    N = normalize(N + vec3(w1.x, 0., w1.y) * 1.3 + vec3(w2.x, 0., w2.y) * .45);
    float nv = max(dot(N, V), 0.), F = .03 + .97 * pow(1. - nv, 5.), dick = teich ? mix(.12, .72, smoothstep(.02, .45, v)) : krone ? .45 * (1. - v) : v < .4 ? 1. - .75 * v / .4 : mix(.25, 1., smoothstep(.4, .62, v)) * (1. - smoothstep(.75, 1., v) * .8);
    vec3 R = reflect(-V, N), himmel = mix(vec3(.50, .46, .40), vec3(.42, .55, .68), smoothstep(-.1, .7, R.y)); vec3 tief = vec3(.010, .050, .062), klar = vec3(.060, .200, .205);
    c = mix(klar, tief, clamp(dick * 1.1, 0., 1.)) * (.55 + .75 * max(dot(N, L), 0.)); if (teich) c *= .62; float durch = (teich ? .10 : 1.) * pow(clamp(1. - dick, 0., 1.), 1.5) * smoothstep(.15, .9, vB.x / max(vB.y, .1)); c += vec3(.10, .34, .29) * durch * .8;
    c = mix(c, himmel, F * .85) + vec3(1., .88, .70) * (pow(max(dot(R, L), 0.), 220.) * 1.5 + pow(max(dot(R, L), 0.), 24.) * .16);
    float s1 = mix(netz(vec2(q.x * 1.5, q.y * .85 - t * 2.4) + z), netz(vW.xz * vec2(1.35, 1.5) + z + w1 * .8), teich ? 1. : smoothstep(.36, .5, v)), s2 = netz(vW.xz * 2.3 + z), sf = vn(q * 7. + t); float schaum;
    if (teich) schaum = .40 * smoothstep(.11, .01, v) + .50 * smoothstep(.42, .85, vn(vW.xz * .55 + z + vec2(t * .22, -t * .17))) + .10; else if (krone) schaum = .35 + .65 * smoothstep(.2, .8, v); // Krone
    else { float lv = (v - .41) / (v < .41 ? .10 : .105), lippe = exp(-lv * lv), fuss = smoothstep(.12, .0, v), ruck = smoothstep(.45, .7, v); schaum = lippe * (.26 + .86 * vn(vW.xz * 1.1 + z + t * .6)) + fuss * .55 + ruck * .20 + .24 + (v < .4 ? .22 : 0.); }
    float f = smoothstep(1.24 - schaum, 1.44 - schaum, s1 * .72 + s2 * .20 + sf * .10); f *= smoothstep(.05, .62, .55 * vn(vW.xz * 13. + z) + .45 * vn(vW.xz * 27. + t * .5) + f * .22); vec3 weiss = vec3(.74, .77, .76) * (.38 + .62 * max(dot(normalize(vN * sign(dot(vN, V)) + vec3(w2.x, 0., w2.y) * 1.6), L), 0.)) * (.82 + .3 * sf); c = mix(c, weiss, f);
    float d = mix(.80, .97, dick); if (teich) d = mix(mix(.46, .74, dick) + .22 * F, .96, f) * smoothstep(0., .03, v); else if (krone) { float n = .62 * vn(vec2(cos(u * 6.283), sin(u * 6.283)) * 9. + z) + .38 * vn(vec2(u * 60., v * 5. - k * 7.)); d = .85 * smoothstep(v * .95 + k * .35 - .12, v * .95 + k * .35, n + .10) * (1. - smoothstep(.7, 1., k)); }
    else { float aus = smoothstep(.62, 1., v); d = mix(d, .25 + f * .6, aus) * (1. - smoothstep(.86, 1., v)) * smoothstep(0., .03, v); if (m < .5) d *= smoothstep(.10, .24, min(u, 1. - u) + .16 * (vn(vW.xz * 1.6 + z) - .3)); }
    a *= d; if (a > .006) a *= ground(vW.xz); if (a < .006) discard; gl_FragColor = vec4(c * a, a); }
}`;
// hA Ort, halbe Bildbreite | hB Feld Spalte Zeile, Spiegelung, Zufall | hC Farbe, Deckung | hD Laufrichtung im Bild, Auflösung, Alter
const TV = /* glsl */`varying vec2 vUv, vP; varying vec4 vC, vD; varying float vZ;
void main(){ vec2 ecke = position.xy * vec2(.87, 1.); vec4 mv = viewMatrix * vec4(hA.xyz, 1.); mv.xy += ecke * hA.w; mv.z += .25; gl_Position = projectionMatrix * mv; vP = ecke; vec2 q = vec2(ecke.x * hB.z, -ecke.y) * .5 + .5; vUv = (hB.xy + clamp(q, .012, .988)) / vec2(12., 9.); vC = hC; vD = hD; vZ = hB.w; }`;
const TF = /* glsl */`uniform sampler2D uAtlas; varying vec2 vUv, vP; varying vec4 vC, vD; varying float vZ;
void main(){ float h = dot(vP, vD.xy); vec2 st = vP * 3.2 + vD.xy * vD.w * 3.4; float n = fbm(st + vZ), n2 = vn(vP * 9. + vD.xy * vD.w * 7. + vZ);
  vec2 zug = (vec2(n, n2) - .5) * .008 * smoothstep(.10, -.7, h) / vec2(1., .75); vec4 t = texture2D(uAtlas, vUv + zug); float L = dot(t.rgb, vec3(.35, .5, .15));
  float weg = vD.z * 1.25 + smoothstep(-.35, -1., h) * .55; float a = t.a * smoothstep(weg - .16, weg + .22, n * .8 + n2 * .28); if (a * vC.a < .01) discard;
  vec3 c = vC.rgb * (.05 + 3.3 * pow(L, 1.7)) * (.86 + .28 * n2); a *= vC.a * mix(.84, 1., smoothstep(.3, .7, n)); gl_FragColor = vec4(c * a, a * .94); }`;
const HOCH = [.93, .73], HALB = [1.75, 1.25], TAKT = [10.6, 12.8];

export class Natur {
  constructor(root) {
    this.root = root; this.tex = new THREE.Texture(); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.flipY = false; this.tex.anisotropy = 2; this.tex.minFilter = THREE.LinearMipmapLinearFilter; this.stand = 0; this.halb = false; this.max = 16; this.maxTier = 30;
    this.w = new Pool(root, { name: 'natur-wasser', geometry: grid(56, 16), layout: [['wA', 4], ['wB', 4], ['wC', 4]], capacity: 24, live: true, order: 12, vert: VERT, frag: FRAG, uniforms: { uGain: { value: 1 } } });
    this.h = new Pool(root, { name: 'natur-tiere', geometry: quad(), layout: [['hA', 4], ['hB', 4], ['hC', 4], ['hD', 4]], capacity: 44, live: true, order: 32, vert: TV, frag: TF, uniforms: { uAtlas: { value: this.tex }, uGain: { value: 1 } } });
    this.pools = [this.w, this.h]; this.wellen = []; this.tiere = []; this.rx = 1; this.rz = 0; this.staub = new Konto(48);
  }
  setQuality(n) { const i = n === 'low' ? 0 : n === 'medium' ? 1 : 2; this.halb = i === 0; this.max = [6, 11, 18][i]; this.maxTier = [6, 12, 20][i]; this.staub.max = [8, 24, 48][i]; }
  /** Bogen holen, einmal je Spiel */
  async laden(url, renderer) { if (this.stand) return; this.stand = 1; const im = new Image(); im.src = url; try { await im.decode(); } catch { console.warn('Bogen der Staubtiere fehlt'); return; } let q = im; if (this.halb) { q = document.createElement('canvas'); q.width = im.naturalWidth >> 1; q.height = im.naturalHeight >> 1; q.getContext('2d').drawImage(im, 0, 0, q.width, q.height); } this.tex.image = q; this.tex.needsUpdate = true; this.tex = kompaktIn(this.root, this.tex); renderer?.initTexture(this.tex); this.stand = 2; }
  neu(o) { if (this.wellen.length >= this.max) return null; o.z0 = Math.random() * 50; this.wellen.push(o); return o; }
  /** gerade Welle: läuft mit v m/s in Richtung dx, dz. R halbe Breite, H Höhe */
  front(t, x, z, dx, dz, v, R, H, life, L = 3.2) { return this.neu({ m: W.FRONT, t, x, z, dx, dz, v, R, H, life, L, a: 1 }); }
  /** Ringwelle von r0 nach r1: wächst sie, schlägt sie nach außen, sonst nach innen */
  ring(t, x, z, r0, r1, H, life, L = 1.8, a = 1) { return this.neu({ m: W.RING, t, x, z, r0, r1, H, life, L, a }); }
  /** stehendes Wasser: steigt, bleibt, läuft ab */
  teich(t, x, z, R, H, life, auf = .5, ab = .7) { return this.neu({ m: W.TEICH, t, x, z, R, H, life: life + ab * .4, L: 0, a: 1, auf, ab }); }
  krone(t, x, z, R, H, life = .7, a = 1) { return this.neu({ m: W.KRONE, t, x, z, R, H, life, L: 0, a }); }
  kratzer(t, x, z, w, R, life, a = 1) { return this.neu({ m: W.KRATZER, t, x, z, dx: Math.sin(w), dz: Math.cos(w), R, H: 0, life, L: 0, a }); }
  spur(t, x, z, dx, dz, L, B, life) { return this.neu({ m: W.SPUR, t, x: x + dx * L / 2, z: z + dz * L / 2, dx, dz, R: B, H: 0, life, L: L / 2, a: .9 }); }
  /** Staubtier läuft geradeaus; bremse > 0 = wird langsamer */
  tier(t, art, x, z, dx, dz, v, size, life, col, a = .85) { if (this.tiere.length >= this.maxTier) return null; const o = { t, art, x, z, dx, dz, v, size, life, col, a, z0: Math.random() * 40, f: Math.random() * 6 }; this.tiere.push(o); return o; }
  zeichne(art, x, y, z, dx, dz, size, col, a, weg, alter, z0, rx, rz) { // rx, rz = Bildrechts in der Welt
    if (this.stand < 2) return; const qx = dx * rx + dz * rz, qz = -dx * rz + dz * rx, w = Math.atan2(qx, qz), k = Math.round(Math.abs(w) / Math.PI * 8), f = (alter * TAKT[art] / Math.sqrt(size) + z0) % 6 | 0, p = this.h, D = p.d; let i = p.alloc(0); const sx = qx, sy = -qz * .766, l = Math.hypot(sx, sy) || 1;
    D[i++] = x; D[i++] = y + HOCH[art] * size; D[i++] = z; D[i++] = HALB[art] * size; D[i++] = art * 6 + f; D[i++] = k; D[i++] = w < 0 ? -1 : 1; D[i++] = z0; D[i++] = col[0]; D[i++] = col[1]; D[i++] = col[2]; D[i++] = a; D[i++] = sx / l; D[i++] = sy / l; D[i++] = weg; D[i] = alter; }
  /** Krallenspuren, die einer Figur folgen: jedes Bild neu */
  marke(x, z, w, R, a, z0, alter) { const D = this.w.d; let j = this.w.alloc(0); D[j++] = x; D[j++] = z; D[j++] = alter; D[j++] = W.KRATZER; D[j++] = Math.sin(w); D[j++] = Math.cos(w); D[j++] = R; D[j++] = 0; D[j++] = 0; D[j++] = a; D[j++] = z0; D[j] = 0; }
  begin() { this.w.begin(); this.h.begin(); }
  /** a = Werkzeuge der Effekte: Staub hinter den Tieren, Gischt von den Kämmen */
  update(a, dt, FX, P) {
    const t = clock.value, e = a.camera.matrixWorld.elements, rl = Math.hypot(e[0], e[2]) || 1, rx = this.rx = e[0] / rl, rz = this.rz = e[2] / rl, T = P.tide;
    for (let i = this.wellen.length; i--;) { const o = this.wellen[i], s = t - o.t, k = s / o.life; if (k >= 1) { this.wellen[i] = this.wellen[this.wellen.length - 1]; this.wellen.length--; continue; } if (s < 0) continue; const D = this.w.d; let x = o.x, z = o.z, R = o.R, H = o.H, al = o.a, dx = o.dx || 0, dz = o.dz || 0;
      if (o.m === W.FRONT) { x += dx * o.v * s; z += dz * o.v * s; const auf = Math.min(1, s / .28), ab = Math.min(1, (o.life - s) / .55); H *= auf * (2 - auf) * ab; R *= .55 + .45 * auf; al *= Math.min(1, ab * 1.6); if (o.eng) R *= 1 - o.eng * k; this.gischt(a, FX, T, dt, x, z, R, H, dx, dz, o.v); }
      else if (o.m === W.RING) { const raus = o.r1 > o.r0, q = raus ? 1 - (1 - k) * (1 - k) : k * k * (3 - 2 * k); R = o.r0 + (o.r1 - o.r0) * q; dx = raus ? 1 : -1; H *= Math.min(1, s / .16) * (raus ? 1 - k * .75 : .55 + .6 * k) * Math.min(1, (o.life - s) / .22); al *= Math.min(1, (o.life - s) / .3) * Math.min(1, s / .08); for (let n = a.count(H * R * 7, dt); n--;) { const w = Math.random() * 6.283, c = Math.cos(w), d = Math.sin(w), px = x + c * R, pz = z + d * R; this.tropfen(a, t, px, heightAt(px, pz) + H * .9, pz, 1, c * dx, d * dx, 3); } }
      else if (o.m === W.TEICH) { const q = Math.min(1, s / o.auf), r = Math.min(1, (o.life - s) / o.ab); H *= q * (2 - q) * r; R *= (.25 + .75 * q * (2 - q)) * (.86 + .14 * r); al *= Math.min(1, r * 1.5); }
      else if (o.m === W.KRATZER || o.m === W.SPUR) al *= Math.min(1, (1 - k) * 3);
      if (!a.visible(x, z) && !a.visible(x + R, z) && !a.visible(x - R, z)) continue; let j = this.w.alloc(0); D[j++] = x; D[j++] = z; D[j++] = s; D[j++] = o.m; D[j++] = dx; D[j++] = dz; D[j++] = R; D[j++] = H; D[j++] = o.L; D[j++] = al; D[j++] = o.z0; D[j] = k; }
    for (let i = this.tiere.length; i--;) { const o = this.tiere[i], s = t - o.t, k = s / o.life; if (k >= 1) { this.tiere[i] = this.tiere[this.tiere.length - 1]; this.tiere.length--; continue; } if (s < 0) continue; const x = o.x + o.dx * o.v * s, z = o.z + o.dz * o.v * s; if (!a.visible(x, z)) continue; const g = heightAt(x, z), weg = Math.max(0, 1 - s / .22) + Math.max(0, (k - .55) / .45);
      this.zeichne(o.art, x, g + Math.abs(Math.sin(s * 11 + o.f)) * .08 * o.size, z, o.dx, o.dz, o.size, o.col, o.a, weg, s, o.z0, rx, rz);
      for (let n = a.count(o.art ? 5 : 8, dt); n--;) if (this.staub.nimm(t, t + .6, o.size * o.size)) a.p.one(FX.smoke, x - o.dx * o.size * rnd(1., 1.9) + rnd(-.5, .5) * o.size, g + rnd(.1, .7) * o.size, z - o.dz * o.size * rnd(1., 1.9) + rnd(-.5, .5) * o.size, o.pal || P.amber, .5 * o.size, 1.1 * o.size, .6, t, Math.random() * 6, 0, o.dx * o.v * .3, rnd(.2, .9), o.dz * o.v * .3); }
  }
  tropfen(a, t, x, y, z, n, dx, dz, v) { a.w?.wasser?.(t, x, y, z, n, dx, dz, v); }
  gischt(a, FX, T, dt, x, z, R, H, dx, dz, v) { const t = clock.value, qx = -dz, qz = dx; for (let n = a.count(70 * H, dt); n--;) { const s = rnd(-1, 1), px = x + qx * s * R - dx * .42 * R * s * s, pz = z + qz * s * R - dz * .42 * R * s * s, y = heightAt(px, pz); this.tropfen(a, t, px + dx * H * .3, y + H * rnd(.75, 1.1), pz + dz * H * .3, 1, dx, dz, v * .9); if (Math.random() < .2) a.p.one(FX.smoke, px + dx * .3, y + rnd(.1, H), pz + dz * .3, T, .5, 1.2, .5, t, Math.random() * 6, 0, dx * v * .6, rnd(.4, 1.6), dz * v * .6); } }
  leer() { this.wellen.length = this.tiere.length = 0; this.staub.leer(); }
}
