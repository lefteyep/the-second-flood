// GPU-Partikel: einmal geschrieben, dann rechnet der Shader Bahn, Größe, Farbe und Bildfolge.
import { Pool, quad, rnd, heightAt } from './core.js';

const LAYOUT = [['aPos', 4], ['aVel', 4], ['aSize', 4], ['aC0', 4], ['aC1', 4], ['aPhys', 4], ['aTex', 4]];
const VERT = /* glsl */`
varying vec2 vUv, vUv2; varying vec4 vC0, vC1; varying vec3 vK; varying float vH, vMix;
vec2 cell(float i){ return vec2(mod(i, 8.), 9. - floor(i / 8.)); }
void main(){
  float t = uT - aPos.w, life = aVel.w, k = t / max(life, 1e-4);
  if (t < 0. || k >= 1. || life <= 0.) { gl_Position = vec4(2., 2., 2., 1.); return; }
  float drag = aPhys.x, g = aPhys.y, mode = aTex.w;
  vec3 p = aPos.xyz, v = aVel.xyz; float e = drag > .001 ? (1. - exp(-drag * t)) / drag : t;
  if (mode > 1.5) { // Umlauf: aVel = Winkelgeschwindigkeit, Steigen, Radiuswachstum; aPhys.w = Startwinkel, aSize.w = Radius
    float R = aSize.w + aVel.z * t, a = aPhys.w + aVel.x * t; vec3 c = p; p = c + vec3(cos(a) * R, aVel.y * t, sin(a) * R); v = vec3(-sin(a), 0., cos(a)) * aVel.x * R + vec3(0., aVel.y, 0.);
  } else { p += v * e; p.y += .5 * g * t * t; v = v * exp(-drag * t) + vec3(0., g * t, 0.); }
  float gy = heightAt(p.xz);
  float s = mix(aSize.x, aSize.y, 1. - pow(1. - k, 2.2)), stretch = aPhys.z;
  if (mode < .5 || mode > 1.5) { if (p.y < gy + .03 && g < 0.) p.y = gy + .03; }
  vec2 c = position.xy; vec4 mv = viewMatrix * vec4(p, 1.);
  if (mode > .5 && mode < 1.5) { mv.xyz += (viewMatrix * vec4(0., 1., 0., 0.)).xyz * s * (c.y + .82) + vec3(c.x * s, 0., 0.); } // aufrecht, steht am Boden
  else if (stretch > 0.) { vec3 vv = (viewMatrix * vec4(v, 0.)).xyz; float l = length(vv.xy); vec2 d = l > 1e-4 ? vv.xy / l : vec2(1., 0.); float len = s * (1. + stretch * l); mv.xy += d * (c.x * len - len * .7) + vec2(-d.y, d.x) * c.y * s; }
  else { float a = (mode > 1.5) ? 0. : aSize.z + aSize.w * t; mv.xy += rot2(a) * c * s; }
  mv.z += min(s * .5, 1.2); // Richtung Kamera, damit Rauch nicht hart im Boden schneidet
  gl_Position = projectionMatrix * mv;
  // weiche Bodenkante ohne Tiefenbild: Welthöhe des Bildpunkts über dem Gelände
  vec3 off = mv.xyz - (viewMatrix * vec4(p, 1.)).xyz; vH = (mode > .5 && mode < 1.5) ? 1. : clamp((p.y - gy + dot(viewMatrix[1].xyz, off) + .02) / max(.45 * s, .02), -.2, 1.2);
  float fr = aTex.y, f = 0.; vec2 uv = c * .5 + .5; uv = clamp(uv, .004, .996);
  float cl = aTex.x; vMix = 0.;
  if (fr > 1.) { float ff = aTex.z > 0. ? t * aTex.z + hash1(aPos.w + aPos.x) * fr : k * (fr - 1.); float a = floor(ff); vMix = ff - a; float A = mod(a, fr), B = aTex.z > 0. ? mod(a + 1., fr) : min(a + 1., fr - 1.); vUv = (cell(cl + A) + uv) / vec2(8., 10.); vUv2 = (cell(cl + B) + uv) / vec2(8., 10.); }
  else { vUv = (cell(cl) + uv) / vec2(8., 10.); vUv2 = vUv; }
  float ramp = floor(aC1.w), al = fract(aC1.w) * 1.0101; float fin = ramp > 1.5 ? smoothstep(0., .12, k) : 1.;
  float fade = fin * (1. - smoothstep(ramp > .5 && ramp < 1.5 ? .72 : .45, 1., k)) * al;
  vC0 = vec4(aC0.rgb, 1.); vC1 = vec4(aC1.rgb, fade); vK = vec3(fract(aC0.w) * 1.0101, ramp, floor(aC0.w) * .1);
}`;
// aC0.w = floor(Leuchtstärke*10) + additiv(0..0.99); aC1.w = Rampe(0 Rauch,1 Feuer,2 weich einblenden/zweifarbig) + Deckung(0..0.99)
const FRAG = /* glsl */`
uniform sampler2D uAtlas; varying vec2 vUv, vUv2; varying vec4 vC0, vC1; varying vec3 vK; varying float vH, vMix;
void main(){
  vec4 t0 = texture2D(uAtlas, vUv); if (vMix > 0.) t0 = mix(t0, texture2D(uAtlas, vUv2), vMix);
  float L = t0.r, a = t0.a * vC1.a; a *= smoothstep(0., 1., vH); if (a < .003) discard; vec3 c;
  if (vK.y > .5 && vK.y < 1.5) { float h = smoothstep(.34, .95, L); c = vC1.rgb * min(L / .36, 1.) * (1. - h) * (1. - h) + (mix(vC1.rgb * .0 + vC0.rgb * vec3(1., .45, .35), vC0.rgb, smoothstep(.1, .6, h)) * h * vK.z * 1.2 + vec3(1., .85, .6) * pow(h, 6.) * vK.z * .22); a *= mix(1., .9, h); }
  else if (vK.y > 1.5) c = mix(vC1.rgb, vC0.rgb, L) * vK.z;
  else c = vC0.rgb * mix(.28, 1.15, L) * vK.z;
  gl_FragColor = vec4(c, 1.);
  ${'#include <tonemapping_fragment>\n#include <colorspace_fragment>'}
  gl_FragColor = vec4(gl_FragColor.rgb * a, a * (1. - vK.x));
}`;

// Vorlagen. [min,max]. c0/c1 = Palettenfarbe. mode: 0 frei, 1 aufrecht am Boden, ramp siehe oben
const D = { cell: 48, frames: 1, fps: 0, life: [.4, .6], s0: [.2, .3], s1: null, speed: [0, 0], up: [0, 0], spread: 0, g: 0, drag: 0, stretch: 0, add: 1, alpha: .99, c0: 'hot', c1: 'mid', power: 1.5, ramp: 2, mode: 0, spin: 0, back: false, any: false };
const F = o => ({ ...D, ...o });
export const FX = {
  spark:   F({ cell: 50, life: [.18, .42], s0: [.045, .09], s1: [.01, .02], speed: [4, 10], up: [1, 6], g: -16, drag: 1.6, stretch: .55, c0: 'core', c1: 'hot', power: 3 }),
  sparkBig:F({ cell: 50, life: [.3, .7], s0: [.07, .14], s1: [.01, .03], speed: [5, 15], up: [3, 10], g: -18, drag: 1.4, stretch: .5, c0: 'core', c1: 'hot', power: 3.4 }),
  ember:   F({ cell: 51, life: [.7, 1.6], s0: [.05, .11], s1: [.02, .04], speed: [.4, 2.2], up: [1.2, 3.6], g: .6, drag: .8, spin: 5, c0: 'core', c1: 'hot', power: 3 }),
  glow:    F({ cell: 48, life: [.18, .22], s0: [1, 1], s1: [1.5, 1.5], c0: 'hot', c1: 'mid', power: 1.3, alpha: .8 }),
  core:    F({ cell: 48, life: [.12, .16], s0: [.8, .8], s1: [.4, .4], c0: 'core', c1: 'hot', power: 3 }),
  flare:   F({ cell: 49, life: [.12, .18], s0: [.7, .9], s1: [.2, .3], c0: 'core', c1: 'hot', power: 3, any: true }),
  burst:   F({ cell: 70, life: [.10, .14], s0: [.4, .5], s1: [.9, 1.1], c0: 'core', c1: 'hot', power: 2.6, any: true }),
  hit:     F({ cell: 70, life: [.08, .12], s0: [.22, .32], s1: [.42, .6], c0: 'core', c1: 'hot', power: 2.6, any: true }),
  fire:    F({ cell: 0, frames: 16, life: [.55, .75], s0: [.9, 1.1], s1: [1.5, 1.9], speed: [.2, 1], up: [.4, 1.2], drag: 2, add: .2, c0: 'hot', c1: 'dust', power: 1.15, ramp: 1, any: true, back: true, spin: .5 }),
  flame:   F({ cell: 16, frames: 16, fps: 20, life: [.55, .8], s0: [.7, .9], s1: [.55, .7], add: .6, c0: 'hot', c1: 'deep', power: 1.25, ramp: 1, mode: 1 }),
  smoke:   F({ cell: 32, frames: 16, life: [1, 1.6], s0: [.5, .8], s1: [1.3, 2], speed: [.3, 1.1], up: [.7, 1.6], drag: 1.2, add: 0, alpha: .5, c0: 'dust', power: .45, ramp: 0, any: true, back: true, spin: .4 }),
  dust:    F({ cell: 32, frames: 16, life: [.5, .95], s0: [.3, .5], s1: [.9, 1.5], speed: [1, 3.4], up: [.1, .7], drag: 3, add: 0, alpha: .62, c0: 'dust', power: .85, ramp: 0, any: true, back: true, spin: .5 }),
  chip:    F({ cell: 62, life: [.5, .9], s0: [.05, .11], s1: [.05, .10], speed: [1.5, 5], up: [2.5, 6], g: -15, add: 0, c0: 'dust', power: .8, ramp: 0, any: true, back: true, spin: 9 }),
  shard:   F({ cell: 52, life: [.45, .9], s0: [.12, .24], s1: [.05, .1], speed: [3, 8], up: [2, 7], g: -15, drag: .7, add: .5, c0: 'core', c1: 'mid', power: 1.7, any: true, spin: 10 }),
  mote:    F({ cell: -1, life: [.8, 1.5], s0: [.10, .19], s1: [.05, .09], speed: [.2, 1.1], up: [1.2, 3.2], drag: .5, add: .7, c0: 'core', c1: 'hot', power: 2, any: true, spin: 3 }),
  rune:    F({ cell: -2, life: [.7, 1.1], s0: [.28, .36], s1: [.22, .30], speed: [.1, .5], up: [1.2, 2.2], drag: .8, add: .8, c0: 'core', c1: 'hot', power: 1.8 }),
  wisp:    F({ cell: 64, life: [.6, 1], s0: [.5, .8], s1: [.9, 1.4], speed: [.2, .8], up: [1.2, 2.6], drag: .6, add: .15, alpha: .65, c0: 'hot', c1: 'deep', power: .9, back: true }),
  slash:   F({ cell: 67, life: [.13, .2], s0: [1.1, 1.5], s1: [1.5, 2], c0: 'core', c1: 'hot', power: 3.2, any: true }),
  coin:    F({ cell: 57, life: [.55, .7], s0: [.13, .16], s1: [.09, .11], speed: [.3, .9], up: [3.2, 4.2], g: -9, add: .1, c0: 'core', c1: 'mid', power: 1.25, any: true, spin: 3 }),
};
/** Umfärbungen (gleiches Bild, andere Rolle) */
FX.mask = F({ cell: 56, add: .0, alpha: .99, c0: 'hot', c1: 'iron', power: 3.2, ramp: 1 });
FX.blackSmoke = F({ ...FX.smoke, life: [1.4, 2.4], s1: [1.7, 2.6], c0: 'deep', power: .35, alpha: .5 });
FX.fireBig = F({ ...FX.fire, life: [.7, 1], s0: [1.8, 2.1], s1: [3, 3.6] });

export class Particles {
  constructor(scene, atlas, cap) {
    const geometry = quad(), u = { uAtlas: { value: atlas } };
    this.backP = new Pool(scene, { name: 'rauch', geometry, layout: LAYOUT, capacity: cap >> 1, vert: VERT, frag: FRAG, uniforms: u, order: 25 });
    this.front = new Pool(scene, { name: 'funken', geometry, layout: LAYOUT, capacity: cap, vert: VERT, frag: FRAG, uniforms: u, order: 40 });
    this.density = 1;
  }
  /** n Teilchen der Vorlage f. dir (dx,dz) + spread 0..1 (1 = rundum) */
  burst(f, x, y, z, n, pal, scale = 1, delay = 0, dx = 0, dz = 0, spread = 1, r = 0, clk) { if (f === FX.dust && this.w) { this.w.dust(clk + delay, x, z, n * .8, dx, dz, 3.2, .62 * scale, .5, Math.max(r, .2)); return; }
    if (n > 2) n = Math.max(2, Math.round(n * this.density));
    const pool = f.back ? this.backP : this.front, d = pool.d, base = Math.atan2(dz, dx);
    for (let k = 0; k < n; k++) {
      const life = rnd(f.life[0], f.life[1]), birth = clk + delay, o = pool.alloc(birth + life), a = spread >= 1 ? Math.random() * 6.2832 : base + (Math.random() - .5) * 6.2832 * spread, sp = rnd(f.speed[0], f.speed[1]) * scale, ca = Math.cos(a), sa = Math.sin(a), rr = r * Math.sqrt(Math.random());
      d[o] = x + ca * rr; d[o + 1] = y; d[o + 2] = z + sa * rr; d[o + 3] = birth;
      d[o + 4] = ca * sp; d[o + 5] = rnd(f.up[0], f.up[1]) * (scale > 1 ? Math.sqrt(scale) : scale); d[o + 6] = sa * sp; d[o + 7] = life;
      d[o + 8] = rnd(f.s0[0], f.s0[1]) * scale; const s1 = f.s1 || f.s0; d[o + 9] = rnd(s1[0], s1[1]) * scale; d[o + 10] = f.any ? Math.random() * 6.2832 : 0; d[o + 11] = f.spin * (Math.random() - .5) * 2;
      this.look(d, o, f, pal);
      d[o + 20] = f.drag; d[o + 21] = f.g; d[o + 22] = f.stretch; d[o + 23] = 0;
    }
  }
  look(d, o, f, pal) {
    const c0 = pal[f.c0], c1 = pal[f.c1];
    d[o + 12] = c0[0]; d[o + 13] = c0[1]; d[o + 14] = c0[2]; d[o + 15] = Math.floor(f.power * 10) + f.add * .99;
    d[o + 16] = c1[0]; d[o + 17] = c1[1]; d[o + 18] = c1[2]; d[o + 19] = f.ramp + f.alpha * .99;
    d[o + 24] = f.cell === -1 ? pal.mote : f.cell === -2 ? pal.rune + ((Math.random() * pal.runes) | 0) : f.cell; d[o + 25] = f.frames; d[o + 26] = f.fps; d[o + 27] = f.mode;
  }
  /** ein Teilchen mit genauer Vorgabe (Größe, Drehung, Geschwindigkeit) */
  one(f, x, y, z, pal, s0, s1, life, clk, rot = 0, spin = 0, vx = 0, vy = 0, vz = 0, cell = -9) {
    const pool = f.back ? this.backP : this.front, d = pool.d, o = pool.alloc(clk + life);
    d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = clk; d[o + 4] = vx; d[o + 5] = vy; d[o + 6] = vz; d[o + 7] = life; d[o + 8] = s0; d[o + 9] = s1; d[o + 10] = rot; d[o + 11] = spin;
    this.look(d, o, f, pal); d[o + 20] = f.drag; d[o + 21] = f.g; d[o + 22] = f.stretch; d[o + 23] = 0; if (cell !== -9) d[o + 24] = cell;
  }
  /** Teilchen auf einer Kreisbahn: Winkelgeschw. w, Steigen vy, Radiuswachstum vr */
  orbit(f, x, y, z, pal, R, a, w, vy, vr, size, life, clk, cell = -9) {
    const pool = f.back ? this.backP : this.front, d = pool.d, o = pool.alloc(clk + life);
    d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = clk; d[o + 4] = w; d[o + 5] = vy; d[o + 6] = vr; d[o + 7] = life; d[o + 8] = size; d[o + 9] = size; d[o + 10] = 0; d[o + 11] = R;
    this.look(d, o, f, pal); d[o + 20] = 0; d[o + 21] = 0; d[o + 22] = f.stretch; d[o + 23] = a; d[o + 27] = 2; if (cell !== -9) d[o + 24] = cell;
  }
  flush() { this.backP.flush(); this.front.flush(); }
  clear() { this.backP.clear(); this.front.clear(); }
}
export { heightAt };
