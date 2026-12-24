// Bodenzeichen: ein Draw Call. Kanten werden im Shader gerechnet und sind in jeder Zoomstufe scharf.
import { SANFT, SANFT_GLSL } from '../bild/sanft.js';
import { Pool, Konto, clock, grid, reif, FRIEND, ENEMY, WHITE } from './core.js';
export const K = { CIRCLE: 0, CONE: 1, LINE: 2, RUNE: 3, CRACK: 4, SCORCH: 5, SHOCK: 6, FLOOR: 7, FROST: 8, AURA: 9, SPLASH: 10, GOLDPATH: 11, SPIRAL: 12 };
const LAYOUT = [['dA', 4], ['dB', 4], ['dC', 4], ['dD', 4], ['dE', 4], ['dF', 4]];
const VERT = /* glsl */`
varying vec2 vW, vP; varying vec4 vC, vD, vE, vF; varying vec2 vExt; varying float vT, vL;
void main(){
  float t = uT - dB.z; vT = t; vL = dB.w; if (t < 0. || t >= dB.w) { gl_Position = vec4(2., 2., 2., 1.); return; }
  vec2 e = dB.xy; vP = (position.xy * 2. - 1.) * e; vExt = e; vC = dC; vD = dD; vE = dE; vF = dF;
  float s = sin(dA.w), c = cos(dA.w); vec2 w = dA.xz + vec2(vP.x * c + vP.y * s, vP.y * c - vP.x * s); // +y = Blickrichtung
  vec4 mv = viewMatrix * vec4(w.x, heightAt(w) + dA.y, w.y, 1.); mv.z += .10; gl_Position = projectionMatrix * mv; vW = w;
}`;
// vC: Farbe hell, Art | vD: Farbe satt, Leuchtstärke | vE: Zelle/Winkel, Einblenden, Ausblenden, Zusatz | vF: Randfarbe, Feind(1)/Freund(0)
const FRAG = /* glsl */`
uniform sampler2D uDecals; varying vec2 vW, vP; varying vec4 vC, vD, vE, vF; varying vec2 vExt; varying float vT, vL;
float ln(float d, float w){ float a = fwidth(d); return smoothstep(w + a, w - a * .4, abs(d)); }
vec4 tex(float cell, vec2 p){ p = clamp(p, -.998, .998); vec2 dx = dFdx(p) * vec2(.125, .25), dy = dFdy(p) * vec2(.125, .25); vec2 uv = (vec2(mod(cell, 4.), 1. - floor(cell / 4.)) + vec2(-p.x, p.y) * .5 + .5) / vec2(4., 2.); return textureGrad(uDecals, uv, vec2(-dx.x, dx.y), vec2(-dy.x, dy.y)); }
// Rand der Gefahrenfläche: d = Abstand (innen negativ), s = Bogenlänge. Feind: Zähne nach innen. Freund: ruhige Doppellinie.
vec2 rim(float d, float s, float foe){
  float w = .055, a = ln(d + w, w); float fw = fwidth(d); if (d > fw) return vec2(0.);
  float glow = exp(d * 2.6) * .5;
  if (foe > .5) { float n = abs(fract(s / .85) - .5) * 2.; float tooth = smoothstep(fw, -fw, -d - .10 - .34 * (1. - n * 1.35)) * step(n, .74); a = max(a, tooth * .8 * step(.09, -d)); }
  else a = max(a, ln(d + .26, .018) * .55);
  return vec2(a, glow);
}
// Feindlicher Rand: glühender Riss genau auf der Grenze, dahinter Eisenzähne im Boden, jeder etwas anders. Liefert Farbe (vormultipliziert) und Deckung
vec4 glutrand(float d, float s){
  float fw = fwidth(d); if (d > fw || d < -.95) return vec4(0.);
  float brand = vn(vec2(s * 1.35, 3.7)) * .55 + vn(vec2(s * 3.9, 11.3)) * .45, rau = vn(vW * 6.) - .5, alt = vn(vW * 2.1 + uT * .5); // verkohlter, ungleichmäßiger Saum, bewusst ohne Zähne
  float z = -d - .05 - .62 * brand * brand + rau * .18, innen = smoothstep(fw, -.10, z) * step(.05, -d), kante = exp(-abs(z) * 16.) * step(-d, .8) * step(.05, -d);
  float riss = ln(d + .05 + rau * .05, .035 + .03 * alt) * (.35 + 1.05 * alt); vec3 glut = vec3(.92, .17, .03);
  vec3 c = vec3(.040, .030, .027) * (1. + rau) * innen + glut * (riss * 1.9 + kante * (.18 + .5 * alt)) + vec3(1., .75, .35) * riss * riss * .35 + glut * exp(d * 4.) * .16; return vec4(c, clamp(max(innen * .85, riss * .9) + kante * .2, 0., .95)); }
void main(){
  int k = int(vC.w + .5); vec3 hot = vC.rgb, mid = vD.rgb; float I = vD.w, f = vT / vL, l = length(vP), ang = atan(vP.x, vP.y);
  float in_ = vE.y > 0. ? smoothstep(0., vE.y, vT) : 1., out_ = vE.z > 0. ? smoothstep(0., vE.z, vL - vT) : 1., A = in_ * out_;
  vec3 c = vec3(0.); float a = 0.;
  if (k <= 2) { // Vorwarnung: Rand steht sofort exakt, Füllung läuft bis zum Einschlag zum Rand
    float R = vExt.y / 1.04, d, s, g; float wipe = clamp(vT / max(vE.w, .05), 0., 1.);
    if (k == 0) { d = l - R; s = ang * R; g = l / R; }
    else if (k == 1) { float e = l * sin(min(abs(ang) - vE.x, 1.5708)); if (abs(ang) - vE.x > 1.5708) e = l; d = max(l - R, e); s = l > R - .5 ? ang * R : l; g = l / R; }
    else { float w = vE.x; vec2 q = vec2(abs(vP.x) - w, abs(vP.y) - (vExt.y - .5)); d = max(q.x, q.y); s = q.x > q.y ? vP.y : vP.x; g = (vP.y + vExt.y - .5) / (2. * vExt.y - 1.); }
    vec2 r = rim(d, s, vF.w); float in2 = step(d, 0.);
    float front = in2 * (exp(-abs(g - wipe) * 26.) * .8 + step(g, wipe) * (.10 + .20 * pow(clamp(g / max(wipe, .01), 0., 1.), 3.)));
    if (vF.w < .5) { r.x *= .25 + .75 * smoothstep(.25, .7, vn(vW * 1.4)); front *= smoothstep(0., -.9, d); } /* eigene Zauber: gepinselter Saum, weiche Füllung statt eines Rechtecks */ front *= 1. - smoothstep(vE.w, vE.w + .07, vT); c = (vF.rgb * r.y * .55 + mix(vF.rgb, vec3(1.), .18 - .16 * vF.w) * r.x * 1.9) + mix(mid, hot, .5) * front * I; a = clamp(r.x * .9 + r.y * .28 + front * .30, 0., .92); if (vF.w > .5) { vec4 z = glutrand(d, s); c = z.rgb + mix(mid, hot, .5) * front * I * .8; a = clamp(z.a + front * .30, 0., .95); } a *= A; c *= A;
    float flash = 1. + 1.2 * vF.w * smoothstep(.85, 1., wipe) * step(vT, vE.w + .02); c *= flash;
  } else if (k == 3) { // Zauberkreis: ein gemalter Pinselring ohne Speichen, Strahlen und Runenscheibe (Regel im ganzen Spiel), wird von innen nach außen gezeichnet
    vec2 p = vP / vExt; float r = length(p); if (r > 1.) discard; float kn = vn(p * 3.1 + vE.x * 5.), kf = vn(p * 9. + 2.3), rr = r - .90 + (kn - .5) * .07;
    float strich = smoothstep(.055 * (.35 + kf), 0., abs(rr)) * smoothstep(.12, .45, kn + kf * .35), fein = smoothstep(.014, 0., abs(rr + .075 + (kf - .5) * .03)) * smoothstep(.45, .6, kn);
    vec4 t = vec4(strich * (.45 + .55 * kf), 0., 0., max(strich, fein * .7)); float open = smoothstep(r - .06, r + .02, vE.y > 0. ? vT / vE.y * 1.1 : 2.); float edge = exp(-abs(r - vT / max(vE.y, .01) * 1.1) * 24.) * step(vT, vE.y * 1.2);
    float fl = .86 + .14 * sin(vT * 9. + r * 14.); float body = t.a * open * out_ * fl * (.65 + .5 * vn(p * 5. + 3.)); c = mix(mid * .85, mix(hot, vF.rgb, .35), t.r) * body * I + hot * t.a * edge * 2. * I; a = clamp(t.a * open, 0., 1.) * out_ * mix(.28, .6, t.r) + .22 * open * out_ * vE.w * (1. - r * .3);
  } else if (k == 4) { // Risse: laufen vom Ursprung los, glühen, kühlen ab, bleiben als dunkle Fuge
    vec2 p = vP / vExt; vec4 t = vE.x > 5.5 ? tex(6., vec2(-p.y, p.x)) : tex(5., p); float run = vT / vE.w; float on = smoothstep(t.r - .02, t.r + .05, run * 1.05);
    float age = max(0., vT - t.r * vE.w), heat = exp(-age * vF.w), core = smoothstep(.45, .85, t.a), edge = smoothstep(.02, .5, t.a); float fl = .8 + .4 * vn(vP * 3. + vT * 2.);
    c = (mix(mid, hot, clamp(heat * 1.3 - .2, 0., 1.)) * edge * edge * heat * fl + vF.rgb * core * heat * heat * .7) * I * on * out_; a = on * out_ * max(core * .92, edge * .34) ;
  } else if (k == 5) { vec2 p = vP / vExt; vec4 t = tex(7., p); a = t.a * .72 * A * vE.w; float gl = exp(-vT * vF.w) * smoothstep(.45, .95, t.r + .25 * vn(vP * 5.)); c = mid * gl * I * t.a * 2. * A + vec3(.012, .010, .009) * a; }
  else if (k == 6) { // Druckwelle: scharfe Vorderkante, dahinter ein wolkiger Schleier. Bewusst keine Striche nach außen, sonst liest sie sich als Rad
    vec2 cs = vec2(cos(ang), sin(ang)); float e = 1. - pow(1. - f, 2.6), wob = vn(cs * 3.4 + 4.) - .5, R = vExt.x * mix(vE.x, .97, e) * (1. + wob * .022), d = l - R; if (d > fwidth(d)) discard; float w = min(vE.w, .5 + vExt.x * .10) * (1. - f * .6);
    float seed = vExt.x * 3.7, st = vn(vP * 1.7 + seed) * .55 + vn(vP * 4.3 - seed) * .45; st = pow(smoothstep(.34, .80, st), 1.6); float tail = exp(d / (w * (.25 + st * 1.5))) * st; float br = smoothstep(.30, .66, vn(cs * 2.6 + seed + f * .8)); float front = ln(d + .03 + .05 * br, .012 + .06 * br) * (.10 + br * 1.1); float q = (1. - f) * (1. - f * .4);
    c = (mix(vF.rgb * 1.8, hot * 1.5, smoothstep(.0, .4, f)) * front + hot * tail * tail * .8 + mid * tail * .55) * I * q; a = (front * .7 + tail * .25) * q; if (vF.w > .5) { c *= .35 + smoothstep(.3, .7, vn(cs * 2.1 + seed) * .7 + st * .4); }
  } else if (k == 7) { // brennender Boden: Glutadern, bleibt dunkel genug für die Figuren
    float r = l / vExt.x; if (r > 1.) discard; vec2 q = vP * .55; float n = fbm(q + vec2(vT * .05, 0.)), v = abs(fbm(q * 1.7 + 9.) - .5) * 2.; float vein = pow(1. - v, 9.); float pulse = .6 + .5 * sin(vT * 2.6 + n * 12.); float m = smoothstep(1., .86, r);
    float open = smoothstep(r - .1, r, vT * 2.6); c = (mid * vein * 1.2 * pulse + hot * pow(vein, 4.) * 1.6 * pulse) * I * m * open * out_; a = (.34 + .22 * n) * m * open * out_; c += mid * .05 * m * open * out_; }
  else if (k == 8) { // Eisfläche: Bruchkanten (Zellen)
    float r = l / vExt.x; vec2 q = vP * .62 + .35 * vec2(vn(vP * 1.7), vn(vP * 1.7 + 5.)), g = floor(q), fr = fract(q); float d1 = 9., d2 = 9.; for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 o = vec2(float(i), float(j)); vec2 h = vec2(hash2(g + o), hash2(g + o + 17.3)); float d = length(o + h - fr); if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d; }
    float e = d2 - d1, cr = smoothstep(.055, .0, e) * smoothstep(.2, .75, vn(vP * .9 + 3.) + r * .35), jag = 1. - .16 * vn(vec2(ang * 7., 3.)) - .05 * vn(vec2(ang * 23., 1.)); float m = smoothstep(jag, jag - .05, r), rimI = smoothstep(jag - .16, jag, r) * m; float open = smoothstep(r - .15, r, vT * 7.);
    float fz = vn(vP * 9.) * .5 + vn(vP * 21.) * .5; c = (mid * (.05 + .10 * d1 + .07 * fz) + hot * cr * .42 + hot * rimI * (.25 + .5 * fz)) * I * m * open * out_; a = (.30 + .3 * cr + .3 * rimI) * m * open * out_; }
  else if (k == 9) { float R = vExt.x * .96, d = l - R; float n = vE.x; float dash = smoothstep(.22, .42, vn(vP * 1.3 + n) + .3 * vn(vP * 5.)); float b = ln(d, .035) * dash + ln(l - R * .90, .012) * .5; float g = exp(-abs(d) * 5.) * .22; c = (hot * b * 1.15 + mid * g) * I * A; a = (b * .6 + g * .3) * A; }
  else if (k == 10) { float R = vExt.x, r = l / R; float sp = .55 + .45 * vn(vec2(ang * 6., vE.x)) ; float m = smoothstep(sp, sp - .25, r); a = m * .5 * A; c = mid * .06 * a; }
  else if (k == 11) { // Sturmspur: Federstriche entlang der Bahn, Kopf läuft voraus
    float L = vExt.y - .5, y = (vP.y + L) / (2. * L), x = vP.x / (vExt.x - .3); if (abs(x) > 1. || y < 0. || y > 1.) discard; float head = min(1.02, vT / vE.w) * 1.16; float age = head - y - .10 * x * x - .12 * vn(vec2(x * 2.6 + 5., y * 5.)) - .04 * vn(vP * 4.); if (age < 0.) discard;
    float lane = vn(vec2(x * 7., y * 1.2 + 3.)), st = pow(vn(vec2(x * 26., y * 3.)), 2.2); float e = pow(1. - abs(x), .5); float ch = abs(fract(y * L * .55 + abs(x) * 1.1) - .5) * 2.; float fe = smoothstep(.55, .9, vn(vec2(x * 13., y * 5. + 2.))) * smoothstep(1., .6, abs(x)) * .55; float q = exp(-age * 3.4) * out_; if (vExt.x < .6) q *= smoothstep(0., .14, age - abs(x) * .05); else q *= smoothstep(0., .13, age); // die Front läuft als weicher, zerrissener Bogen, nicht als gerade Linie; schmale Bahn läuft vorn spitz aus
    c = (hot * fe * 1.5 + mid * st * 1.5 * e + hot * exp(-age * 24.) * 1.6 * e) * q * I; a = (fe * .35 + st * .25) * q; float saum = smoothstep(1., .62, abs(x) + (vn(vW * 1.1) - .5) * .3) * smoothstep(0., .08, y) * smoothstep(1., .9, y); c *= saum; a *= saum; } // Rand weich und unregelmäßig, keine gerade Kante auf dem Boden
  else { // Wirbel: Pinselbögen im Kreis herum, ohne gezählte Klingen
    float r = l / vExt.x; if (r > 1.) discard; float an = ang + vE.w * vT + r * 1.6; vec2 cw = vec2(cos(an), sin(an)); float b = smoothstep(.42, .75, vn(cw * 1.5 + r * 4.)) * smoothstep(.30, .75, vn(cw * .7 + vec2(r * 19., 3.))); float m = smoothstep(.12, .45, r) * smoothstep(1., .93, r); b = pow(b, 3.) * m;
    c = (mid * b * .9 + hot * pow(b, 4.) * 1.4) * I * A; a = b * .45 * A; }
  { float gd = ground(vW); a *= gd; c *= gd; }
  if (a + c.r + c.g + c.b < .004) discard;
  // Farbe ist schon vormultipliziert; Tonwert erst danach (nur beim direkten Zeichnen auf den Schirm aktiv)
  gl_FragColor = vec4(c, a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

export class Decals {
  constructor(scene, tex, cap) { this.p = new Pool(scene, { name: 'boden', geometry: grid(12, 12), layout: LAYOUT, capacity: cap, vert: VERT, frag: FRAG, uniforms: { uDecals: { value: tex } }, order: 12 });
    this.ring = new Pool(scene, { name: 'reif', geometry: reif(.82), layout: LAYOUT, capacity: 40, vert: VERT, frag: FRAG, uniforms: { uDecals: { value: tex } }, order: 12 }); this.konto = new Konto(420); }
  put(kind, x, z, yaw, ex, ez, birth, life, c0, c1, I, a, fin, fout, extra, edge, flag, y = .04) {
    if (kind > K.LINE && kind !== K.AURA && ex * ez > 2 && !this.konto.nimm(clock.value, birth + life, ex * ez)) return -1; // Schmuck hat eine Obergrenze (m²), Gefahrenflächen nie
    const q = kind === K.AURA || kind === K.CIRCLE && !flag ? this.ring : this.p, d = q.d, o = q.alloc(birth + life); // dünner Rand: nur den Ring zeichnen
    d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = yaw; d[o + 4] = ex; d[o + 5] = ez; d[o + 6] = birth; d[o + 7] = life;
    d[o + 8] = c0[0]; d[o + 9] = c0[1]; d[o + 10] = c0[2]; d[o + 11] = kind; d[o + 12] = c1[0]; d[o + 13] = c1[1]; d[o + 14] = c1[2]; d[o + 15] = I;
    d[o + 16] = a; d[o + 17] = fin; d[o + 18] = fout; d[o + 19] = extra; d[o + 20] = edge[0]; d[o + 21] = edge[1]; d[o + 22] = edge[2]; d[o + 23] = flag; return o;
  }
  // --- Gefahrenflächen, Rand = exakte Grenze ---
  circle(t, x, z, R, dur, pal, foe, hold = .12) { return this.put(K.CIRCLE, x, z, 0, R * 1.04, R * 1.04, t, dur + hold, pal.hot, pal.mid, .8, 0, .05, hold, dur, foe ? ENEMY : FRIEND, foe ? 1 : 0, .06); }
  cone(t, x, z, yaw, R, half, dur, pal, foe, hold = .12) { return this.put(K.CONE, x, z, yaw, R * 1.04, R * 1.04, t, dur + hold, pal.hot, pal.mid, .9, half, .04, hold, dur, foe ? ENEMY : FRIEND, foe ? 1 : 0, .06); }
  line(t, x, z, dx, dz, L, half, dur, pal, foe, hold = .12) { return this.put(K.LINE, x + dx * L / 2, z + dz * L / 2, Math.atan2(dx, dz), half + .5, L / 2 + .5, t, dur + hold, pal.hot, pal.mid, .9, half, .04, hold, dur, foe ? ENEMY : FRIEND, foe ? 1 : 0, .06); }
  rune(t, x, z, R, life, pal, I = 1.4, spin = .25, open = .2, fade = .4, dark = .6, cell = pal.circle, yaw = Math.random() * 6.28) { if (cell < 0) return this.shock(t, x, z, R, Math.min(.7, life), pal, I * .7, R * .2); return this.put(K.RUNE, x, z, yaw, R, R, t, life, pal.hot, pal.mid, I, cell, open, fade, dark, pal.core, spin, .05); }
  cracks(t, x, z, R, life, pal, I = 2, run = .12, cool = 1.4) { return this.put(K.CRACK, x, z, Math.random() * 6.28, R, R, t, life, pal.hot, pal.mid, I, 5, 0, Math.min(1.2, life * .5), run, pal.core, cool, .03); }
  rift(t, x, z, dx, dz, L, half, life, pal, I, run, cool) { return this.put(K.CRACK, x + dx * L / 2, z + dz * L / 2, Math.atan2(dx, dz), half, L / 2, t, life, pal.hot, pal.mid, I, 6, 0, 1.2, run, pal.core, cool, .035); }
  scorch(t, x, z, R, life, pal, I = 1.4, dark = 1, cool = 2.2) { return this.put(K.SCORCH, x, z, Math.random() * 6.28, R, R, t, life, pal.hot, pal.mid, I, 0, .05, life * .5, dark, pal.core, cool, .025); }
  shock(t, x, z, R, life, pal, I = 1.2, width = 1.6, from = .1, jag = 0) { return this.put(K.SHOCK, x, z, Math.random() * 6.28, R * 1.03, R * 1.03, t, life, pal.hot, pal.mid, I, from, 0, 0, width, pal.core, jag, .07); }
  floor(t, x, z, R, life, pal, I = 1.3) { return this.put(K.FLOOR, x, z, 0, R, R, t, life, pal.hot, pal.mid, I, 0, 0, .7, 0, pal.core, 0, .03); }
  ice(t, x, z, R, life, pal, I = 1) { return this.put(K.FROST, x, z, Math.random() * 6.28, R, R, t, life, pal.hot, pal.mid, I, 0, 0, .8, 0, pal.core, 0, .03); }
  path(t, x, z, dx, dz, L, half, life, pal, I, run) { return this.put(K.GOLDPATH, x + dx * L / 2, z + dz * L / 2, Math.atan2(dx, dz), half + .3, L / 2 + .5, t, life, pal.hot, pal.mid, I, 0, 0, .3, run, pal.core, 0, .05); }
  spiral(t, x, z, R, life, pal, I, n, w) { return this.put(K.SPIRAL, x, z, 0, R, R, t, life, pal.hot, pal.mid, I, n, .08, life * .4, w, pal.core, 0, .05); }
  dustRing(t, x, z, R, life) { return this.put(K.SPLASH, x, z, Math.random() * 6, R, R, t, life, WHITE, WHITE, 1, Math.random() * 9, .03, life * .6, 0, WHITE, 0, .02); }
}

// Kurz gehaltene Marken unter Einheiten (jedes Bild neu): Helden-Aura, Verstärkungen, Schwächungen
const MV = /* glsl */`
varying vec2 vW, vP; varying vec4 vC, vQ; varying float vH;
void main(){ vP = (position.xy * 2. - 1.); vC = mB; vQ = mC; vH = mA.y; float R = mA.w; vec2 w = mA.xz + vP * R; vec4 mv = viewMatrix * vec4(w.x, heightAt(w) + mA.y, w.y, 1.); mv.z += .06; gl_Position = projectionMatrix * mv; vW = w; }`;
// vQ.x Form: 0 Aurasaum, 1 Klammern (Verstärkung), 2 Dornen nach innen (Schwächung), 3 Eis, 4 Schild-Achteck, 5 Wurzel
const MF = /* glsl */`
varying vec2 vW, vP; varying vec4 vC, vQ; varying float vH;
${SANFT_GLSL}
void main(){ float l = length(vP), an = atan(vP.x, vP.y), a = 0., g = 0.; int k = int(vQ.x + .5); float fw = fwidth(l) * 1.2, sp = vQ.y; if (l > 1.) discard;
  // Regel im ganzen Spiel: keine Räder, Speichen, Strahlen, Zacken im Kreis. Darum gemalte Pinselringe, still, mit unregelmäßigem Rand statt gezählter Teile
  float na = vn(vP * 2.7 + 3.1), nb = vn(vP * 8.3 + 1.7);
  if (k == 0) { float d = l - .965; a = smoothstep(fw + vQ.w, vQ.w, abs(d)) * smoothstep(.18, .42, na + nb * .3); g = exp(-abs(d) * 26.) * .18; }
  else if (k == 1) { float d = l - .80 + (na - .5) * .05; a = smoothstep(fw + .10 * smoothstep(.25, .75, na), 0., abs(d)) * smoothstep(.25, .5, na + nb * .25); g = exp(-abs(d) * 9.) * .30; }
  else if (k == 2) { float d = l - .76 + (na - .5) * .34 + (nb - .5) * .16; a = smoothstep(fw + .02, -fw, abs(d) - .045 * nb) * smoothstep(.2, .45, nb); g = (1. - l) * .16; }
  else if (k == 3) { a = smoothstep(.10, -.02, l - .95 + na * .35 + nb * .25) * smoothstep(.2, .7, l) * .5 * (.4 + nb); g = .18 * (1. - l); }
  else if (k == 4) { float d = l - .88; a = smoothstep(fw + .035, .02, abs(d)) * (.55 + .45 * nb); g = exp(-abs(d) * 7.) * .4 * step(d, .04); }
  else { float q = vn(vec2(an * 5., l * 4.)); a = smoothstep(.55, .7, q) * smoothstep(1., .7, l) * smoothstep(.3, .5, l); }
  { float gd = ground(vW); a *= gd; g *= gd; } if (a + g < .004) discard; if (k == 0 || k == 4) { float f = sanft(vec3(vW.x, heightAt(vW) + vH, vW.y)); a *= f; g *= f; } float I = a + g; if (I < .004) discard; gl_FragColor = vec4(vC.rgb * (a * 1.5 + g) * vC.a, (a * .55 + g * .25) * min(1., vC.a));
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
export class Marks {
  constructor(scene, cap) { this.p = new Pool(scene, { name: 'marken', geometry: grid(4, 4), layout: [['mA', 4], ['mB', 4], ['mC', 4]], capacity: cap, vert: MV, frag: MF, uniforms: SANFT, order: 14, live: true }); }
  add(form, x, z, R, col, alpha, spin = 0, n = 0, w = .01, y = .05) { const d = this.p.d, o = this.p.alloc(0); d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = R; d[o + 4] = col[0]; d[o + 5] = col[1]; d[o + 6] = col[2]; d[o + 7] = alpha; d[o + 8] = form; d[o + 9] = spin; d[o + 10] = n; d[o + 11] = w; }
}

// Falsches Licht: hellt den Boden auf (multipliziert), statt einen Schleier darüberzulegen
export class Lights {
  constructor(scene, cap) {
    this.p = new Pool(scene, { name: 'licht', geometry: grid(6, 6), layout: [['lA', 4], ['lB', 4], ['lC', 4]], capacity: cap, order: 10, blending: 'light',
      vert: `varying vec2 vW, vP; varying vec3 vC; varying float vK; void main(){ float t = uT - lB.x, k = t / lB.y; if (t < 0. || k >= 1.) { gl_Position = vec4(2.,2.,2.,1.); return; } vP = position.xy * 2. - 1.; vC = lC.rgb; vK = lC.w * (lB.z > .5 ? smoothstep(0., .1, k) * smoothstep(1., .7, k) * (.88 + .12 * sin(uT * 17. + lA.x)) : pow(1. - k, 1.8)); vec2 w = lA.xz + vP * lA.w; vec4 mv = viewMatrix * vec4(w.x, heightAt(w) + .02, w.y, 1.); mv.z += .04; gl_Position = projectionMatrix * mv; vW = w; }`,
      frag: `varying vec2 vW, vP; varying vec3 vC; varying float vK; void main(){ float r = dot(vP, vP); if (r > 1.) discard; float a = (1. - r); a = a * a * (.35 + .65 * a * a) * vK * ground(vW); gl_FragColor = vec4(vC * a, 0.); }` });
  }
  flash(t, x, z, R, col, I, life, steady = 0) { const d = this.p.d, o = this.p.alloc(t + life); d[o] = x; d[o + 1] = 0; d[o + 2] = z; d[o + 3] = R; d[o + 4] = t; d[o + 5] = life; d[o + 6] = steady; d[o + 7] = 0; d[o + 8] = col[0]; d[o + 9] = col[1]; d[o + 10] = col[2]; d[o + 11] = I; }
}
