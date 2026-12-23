// Räumliche Lichtformen und Trümmer, alle instanziert, alle Bewegung im Shader.
import * as THREE from 'three';
import { Pool, grid, rnd, heightAt, WHITE } from './core.js';
const END = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n';
const HIDE = 'gl_Position = vec4(2., 2., 2., 1.); return;';

// ---------- Klingenbögen: Sichel, die über einen Winkel fegt ----------
class Arcs {
  constructor(scene, cap) {
    this.p = new Pool(scene, { name: 'klingen', geometry: grid(28, 2), capacity: cap, order: 30, layout: [['aA', 4], ['aB', 4], ['aC', 4], ['aD', 4], ['aE', 4], ['aF', 1]], // aF: Spirale (Anfang weiter innen)
      // aA: Ort, Geburt | aB: Drehung, Neigung, Radius, Breite | aC: Startwinkel, Schwung, Dauer, Leuchtstärke | aD: hot, Wachstum | aE: core, Rollwinkel
      vert: `varying vec2 vU; varying vec3 vH, vK; varying float vI;
      void main(){ float t = uT - aA.w, k = t / aC.z; if (t < 0. || k >= 1.) { ${HIDE} }
        float sweep = 1. - pow(1. - min(k * 1.7, 1.), 2.5), tail = smoothstep(.25, 1., k); float u = position.x; float a = aC.x + aC.y * mix(tail * .85, sweep, u);
        float w = aB.w * pow(sin(3.14159 * pow(u, 1.55)), .85) * (1. - tail * .6); float r = aB.z * (1. + aD.w * k) * (1. - aF * pow(1. - u, 1.3)) - w * (1. - position.y) + w * .15;
        vec3 q = vec3(sin(a) * r, 0., cos(a) * r); // Ebene xz, 0 = +z
        float cr = cos(aE.w), sr = sin(aE.w); q.xy = vec2(q.x * cr, q.x * sr); float ct = cos(aB.y), st = sin(aB.y); q = vec3(q.x, q.y * ct + q.z * st, q.z * ct - q.y * st);
        float c = cos(aB.x), s = sin(aB.x); q = vec3(q.x * c + q.z * s, q.y, q.z * c - q.x * s);
        vU = vec2(u, position.y); vH = aD.rgb; vK = aE.rgb; vI = aC.w * (1. - k * k); gl_Position = projectionMatrix * viewMatrix * vec4(aA.xyz + q, 1.); }`,
      frag: `varying vec2 vU; varying vec3 vH, vK; varying float vI;
      void main(){ float y = vU.y, e = smoothstep(.55, .97, y) , body = pow(y, 1.6), st = .65 + .35 * vn(vec2(vU.x * 5., y * 16.)); float a = max(body * .75 * st, e) * smoothstep(0., .1, vU.x) * smoothstep(1., .985, y);
        vec3 c = vH * body * st * .8 + mix(vH, vK, e) * e * 1.7 * smoothstep(.1, .8, vU.x); gl_FragColor = vec4(c * vI, min(1., a * .8 * min(vI, 1.)));${END}}` });
  }
  add(t, x, y, z, yaw, tilt, R, w, a0, sweep, dur, pal, I = 1.6, roll = 0, grow = 0, spiral = 0) {
    const d = this.p.d, o = this.p.alloc(t + dur), h = pal.hot, k = pal.core;
    d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = t; d[o + 4] = yaw; d[o + 5] = tilt; d[o + 6] = R; d[o + 7] = w; d[o + 8] = a0; d[o + 9] = sweep; d[o + 10] = dur; d[o + 11] = I; d[o + 12] = h[0]; d[o + 13] = h[1]; d[o + 14] = h[2]; d[o + 15] = grow; d[o + 16] = k[0]; d[o + 17] = k[1]; d[o + 18] = k[2]; d[o + 19] = roll; d[o + 20] = spiral;
  }
}

// ---------- Säulen, Wälle, Druckringe (offener Zylinder) ----------
export const TUBE = { BEAM: 0, WALL: 1, GUST: 2, FIREWALL: 3 };
class Tubes {
  constructor(scene, tex, cap) {
    this.p = new Pool(scene, { name: 'säulen', geometry: grid(40, 3), capacity: cap, order: 28, uniforms: { uS: { value: tex } }, layout: [['tA', 4], ['tB', 4], ['tC', 4], ['tD', 4]],
      // tA Ort, Geburt | tB r0, r1, Höhe, Dauer | tC hot, Leuchtstärke | tD mid, Art
      vert: `varying vec2 vU; varying vec3 vH, vM; varying float vK, vT, vI, vS, vF;
      void main(){ float t = uT - tA.w, k = t / tB.w; if (t < 0. || k >= 1.) { ${HIDE} } float kind = tD.w; float e = 1. - pow(1. - k, 3.);
        float a = position.x * 6.2831853, R = mix(tB.x, tB.y, kind < .5 ? k : e), h = tB.z; float y = position.y;
        if (kind < .5) h *= smoothstep(0., .10, k); else if (kind < 1.5) h *= smoothstep(0., .35, t) * (1. - .8 * smoothstep(tB.w - .3, tB.w, t)); else if (kind < 2.5) { h *= sin(min(k * 1.25, 1.) * 3.1416) * .9 + .1; R += y * h * .35; }
        if (kind > .5 && kind < 1.5) a += t * .12;
        vec2 dir = vec2(cos(a), sin(a)); vec3 p = tA.xyz + vec3(dir.x * R, 0., dir.y * R); p.y = max(p.y, heightAt(p.xz)) + y * h;
        vec3 vd = normalize(cameraPosition - p); vS = dir.x * vd.x + dir.y * vd.z; vF = vS; vU = vec2(position.x, y); vH = tC.rgb; vM = tD.rgb; vI = tC.w; vK = k; vT = t; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); vS = R; vU.x = position.x; vT = kind + min(t, 90.) * .01; }`,
      frag: `uniform sampler2D uS; varying vec2 vU; varying vec3 vH, vM; varying float vK, vT, vI, vS, vF;
      void main(){ float kind = floor(vT + .0001), t = fract(vT) * 100.; float y = vU.y, a = 0.; vec3 c = vec3(0.); float back = vF < 0. ? .55 : 1.;
        if (kind < .5) { vec4 s = texture2D(uS, vec2(fract(vU.x * 2. + t * .05), .06 + .14 * y)); float edge = pow(1. - abs(vF), 1.5); float up = pow(1. - y, 1.35); float q = s.r * .75 + .12 + edge * .30; a = q * up * (vK < .15 ? 1. : pow(1. - (vK - .15) / .85, 1.4)); c = (mix(vM, vH, s.r) * 1.2 + vH * pow(1. - y, 9.) * 1.2) * a * vI; a *= .22; }
        else if (kind < 1.5) { float n = max(2., floor(vS * .5 + .5)); vec2 uv = vec2(vU.x * n, y); vec4 s = textureGrad(uS, vec2(fract(uv.x), .252 + .246 * y), dFdx(vec2(uv.x, .246 * y)), dFdy(vec2(uv.x, .246 * y))); float life = smoothstep(0., .25, t) * smoothstep(1., .9, vK); float sh = .7 + .5 * smoothstep(.12, .0, abs(fract(vU.x * 2. - t * .35) - .5 + y * .06)); a = s.a * life; c = mix(vM * .7, vH, s.r) * a * vI * sh * back; a *= .4; }
        else if (kind < 2.5) { float st = vn(vec2(vU.x * 46., y * 1.4 - t * 3.)) * .6 + vn(vec2(vU.x * 130., y * 2.)) * .4; float q = smoothstep(.30, .75, st) * pow(1. - y, 1.6) * pow(1. - vK, 1.3); a = q; c = mix(vM, vH, st) * q * vI; a *= .4; }
        else { a = 0.; }
        if (a + c.r + c.b < .004) discard; gl_FragColor = vec4(c, a);${END}}` });
  }
  add(kind, t, x, z, r0, r1, h, life, pal, I = 1.2, y = 0) {
    const d = this.p.d, o = this.p.alloc(t + life), a = pal.hot, b = pal.mid; d[o] = x; d[o + 1] = heightAt(x, z) + y; d[o + 2] = z; d[o + 3] = t; d[o + 4] = r0; d[o + 5] = r1; d[o + 6] = h; d[o + 7] = life; d[o + 8] = a[0]; d[o + 9] = a[1]; d[o + 10] = a[2]; d[o + 11] = I; d[o + 12] = b[0]; d[o + 13] = b[1]; d[o + 14] = b[2]; d[o + 15] = kind;
  }
}

// ---------- Bänder: Blitze, Schnitte, Leuchtspuren (Abschnitte mit Gehrung) ----------
const RIB = [['rA', 4], ['rB', 4], ['rC', 4], ['rD', 4], ['rE', 4], ['rF', 4], ['rG', 4]];
// rA prev,w0 | rB a,w1 | rC b,Geburt | rD next,Dauer | rE hot, Leuchtstärke | rF core, Art | rG u0,u1,Laufzeit,-
const RV = `varying vec2 vU; varying vec3 vH, vK; varying float vI, vA;
  vec2 px(vec3 p){ return p.xy / -p.z; }
  void main(){ float t = uT - rC.w, k = t / rD.w; if (t < 0. || k >= 1.) { ${HIDE} }
    vec3 a = (viewMatrix * vec4(rB.xyz, 1.)).xyz, b = (viewMatrix * vec4(rC.xyz, 1.)).xyz, p = (viewMatrix * vec4(rA.xyz, 1.)).xyz, n = (viewMatrix * vec4(rD.xyz, 1.)).xyz;
    float e = position.x * .5 + .5; vec2 d1 = normalize(px(b) - px(a) + 1e-7), d0 = normalize(px(a) - px(p) + d1 * 1e-5), d2 = normalize(px(n) - px(b) + d1 * 1e-5);
    vec2 m = normalize(e < .5 ? d0 + d1 : d1 + d2 + 1e-6); vec2 nr = vec2(-m.y, m.x); float ml = 1. / max(.45, dot(nr, vec2(-d1.y, d1.x))); float w = mix(rA.w, rB.w, e);
    vec3 q = mix(a, b, e); q.xy += nr * position.y * w * ml; vU = vec2(mix(rG.x, rG.y, e), position.y); vH = rE.rgb; vK = rF.rgb; vA = rF.w; float run = rG.z > 0. ? step(vU.x * rG.z, t) : 1.;
    vI = rE.w * run * (vA < .5 ? (1. - k) * (.72 + .28 * sin(t * 190.)) : vA < 1.5 ? pow(1. - k, 1.4) : 1.); q.z += .15; gl_Position = projectionMatrix * vec4(q, 1.); }`;
const RF = `varying vec2 vU; varying vec3 vH, vK; varying float vI, vA;
  void main(){ float y = abs(vU.y), a; vec3 c; if (vA < .5) { float core = smoothstep(.17, .10, y), g = pow(1. - y, 2.6); c = vK * core * 3.2 + vH * g * .75; a = core * .9 + g * .12; }
    else { float t = vA < 1.5 ? 1. : vU.x; float core = smoothstep(.45, .15, y) * t, g = pow(1. - y, 1.5) * t; c = mix(vH, vK, core) * (core * 1.5 + g * .55); a = core * .55 + g * .15; }
    gl_FragColor = vec4(c, a) * vI; gl_FragColor.a = min(gl_FragColor.a, 1.); if (vI < .003) discard;${END}}`;
class Ribbons {
  constructor(scene, cap, liveCap) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    this.p = new Pool(scene, { name: 'blitze', geometry: g, capacity: cap, order: 36, layout: RIB, vert: RV, frag: RF });
    this.l = new Pool(scene, { name: 'spuren', geometry: g, capacity: liveCap, order: 35, layout: RIB, vert: RV, frag: RF, live: true });
    this.tmp = new Float32Array(3 * 40);
  }
  seg(pool, t, life, px, py, pz, ax, ay, az, bx, by, bz, nx, ny, nz, w0, w1, hot, core, I, kind, u0, u1, run) {
    const d = pool.d, o = pool.alloc(t + life); d[o] = px; d[o + 1] = py; d[o + 2] = pz; d[o + 3] = w0; d[o + 4] = ax; d[o + 5] = ay; d[o + 6] = az; d[o + 7] = w1; d[o + 8] = bx; d[o + 9] = by; d[o + 10] = bz; d[o + 11] = t; d[o + 12] = nx; d[o + 13] = ny; d[o + 14] = nz; d[o + 15] = life;
    d[o + 16] = hot[0]; d[o + 17] = hot[1]; d[o + 18] = hot[2]; d[o + 19] = I; d[o + 20] = core[0]; d[o + 21] = core[1]; d[o + 22] = core[2]; d[o + 23] = kind; d[o + 24] = u0; d[o + 25] = u1; d[o + 26] = run; d[o + 27] = 0;
  }
  poly(t, life, n, w0, w1, pal, I, kind, run) { // Punkte liegen in this.tmp
    const q = this.tmp; for (let i = 0; i < n - 1; i++) { const a = i * 3, b = a + 3, p = i ? a - 3 : a, m = i < n - 2 ? b + 3 : b, f = i / (n - 1), g = (i + 1) / (n - 1); this.seg(this.p, t, life, q[p], q[p + 1], q[p + 2], q[a], q[a + 1], q[a + 2], q[b], q[b + 1], q[b + 2], q[m], q[m + 1], q[m + 2], w0 + (w1 - w0) * f, w0 + (w1 - w0) * g, pal.hot, pal.core, I, kind, f, g, run); }
  }
  /** Blitz von a nach b mit Ästen; zuckt in drei Stößen */
  bolt(t, ax, ay, az, bx, by, bz, w, pal, I = 1, jag = .16, forks = 4, pulses = 3, life = .13) {
    const L = Math.hypot(bx - ax, by - ay, bz - az), n = Math.max(6, Math.min(22, (L * 1.3) | 0)), q = this.tmp;
    for (let s = 0; s < pulses; s++) {
      const T = t + s * life * .62, J = L * jag * (1 - s * .12); let ox = 0, oy = 0, oz = 0;
      for (let i = 0; i < n; i++) { const f = i / (n - 1), e = Math.min(1, Math.min(f, 1 - f) * 5); ox = ox * .62 + rnd(-1, 1) * J * .34; oy = oy * .62 + rnd(-1, 1) * J * .16; oz = oz * .62 + rnd(-1, 1) * J * .34; q[i * 3] = ax + (bx - ax) * f + ox * e; q[i * 3 + 1] = ay + (by - ay) * f + oy * e; q[i * 3 + 2] = az + (bz - az) * f + oz * e; }
      const I2 = I * (1 - s * .22); this.poly(T, life * (s === pulses - 1 ? 1.5 : 1), n, w, w * .8, pal, I2, 0, 0);
      const F = s === 0 ? forks : forks >> 1;
      for (let k = 0; k < F; k++) { // Ast: startet auf dem Stamm, läuft schräg nach außen
        const i0 = 2 + ((Math.random() * (n - 4)) | 0); let x = q[i0 * 3], y = q[i0 * 3 + 1], z = q[i0 * 3 + 2], dx = (bx - ax) / L + rnd(-1, 1), dy = (by - ay) / L * .8, dz = (bz - az) / L + rnd(-1, 1) * .8; const m = 5, sl = L * rnd(.05, .09); let px = x, py = y, pz = z, qx, qy, qz;
        let nx = x + dx * sl, ny = y + dy * sl, nz = z + dz * sl;
        for (let j = 0; j < m; j++) { dx += rnd(-.7, .7); dy += rnd(-.35, .2); dz += rnd(-.7, .7); qx = nx + dx * sl; qy = Math.max(ny + dy * sl, .05); qz = nz + dz * sl; this.seg(this.p, T, life, px, py, pz, x, y, z, nx, ny, nz, qx, qy, qz, w * .5 * (1 - j / m), w * .5 * (1 - (j + 1) / m), pal.hot, pal.core, I2 * .8, 0, 0, 0, 0); px = x; py = y; pz = z; x = nx; y = ny; z = nz; nx = qx; ny = qy; nz = qz; }
      }
    }
  }
  /** gerade Leuchtspur dieses Bildes, hinten dünn (nur live) */
  streak(ax, ay, az, bx, by, bz, w, hot, core, I) { this.seg(this.l, -1e6, 1e9, ax, ay, az, ax, ay, az, bx, by, bz, bx, by, bz, w * .15, w, hot, core, I, 2, 0, 1, 0); }
  /** Bogen (Sprungbahn) */
  arc(t, life, ax, ay, az, bx, by, bz, h, w0, w1, pal, I, run) { const n = 18, q = this.tmp; for (let i = 0; i < n; i++) { const f = i / (n - 1); q[i * 3] = ax + (bx - ax) * f; q[i * 3 + 1] = ay + (by - ay) * f + h * 4 * f * (1 - f); q[i * 3 + 2] = az + (bz - az) * f; } this.poly(t, life, n, w0, w1, pal, I, 1, run); }
}

// ---------- Trümmer und Kristalle (deckend, mit eigener Beleuchtung) ----------
function rockGeo(seed) {
  const g = new THREE.IcosahedronGeometry(1, 0), p = g.attributes.position; const h = (x, y, z) => { const s = Math.sin(x * 12.9 + y * 78.2 + z * 37.7 + seed) * 43758.5; return s - Math.floor(s); };
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = .55 + .7 * h(Math.round(x * 50) / 50, Math.round(y * 50) / 50, Math.round(z * 50) / 50); p.setXYZ(i, x * k, y * k * .8, z * k * 1.15); }
  g.computeVertexNormals(); g.deleteAttribute('uv'); return g;
}
function crystalGeo() { // sechsseitiger Splitter, Fuß bei y=0, Spitze bei y=1, schief geschliffen
  const v = [], ring = (y, r, o, tx) => { const a = []; for (let i = 0; i < 6; i++) { const t = (i + o) * Math.PI / 3; a.push([Math.cos(t) * r * (i % 2 ? .82 : 1) + tx, y + (i % 3) * .03, Math.sin(t) * r]); } return a; };
  const A = ring(0, .17, 0, 0), B = ring(.42, .20, .15, .01), C = ring(.70, .13, .3, .03), tip = [.06, 1, .01], tri = (a, b, c) => v.push(...a, ...b, ...c);
  for (let i = 0; i < 6; i++) { const j = (i + 1) % 6; tri(A[i], B[i], A[j]); tri(A[j], B[i], B[j]); tri(B[i], C[i], B[j]); tri(B[j], C[i], C[j]); tri(C[i], tip, C[j]); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(v), 3)); g.computeVertexNormals(); return g;
}
const LITE = `vec3 lit(vec3 n, vec3 al){ float s = max(dot(n, vec3(-.457, .812, .355)), 0.); return al * (vec3(1., .85, .64) * s * 3. + mix(vec3(.16, .13, .11), vec3(.42, .55, .82), n.y * .5 + .5)); }`;
class Solids {
  constructor(scene, cap) {
    // gA Ort, Geburt | gB Geschw., Dauer | gC Größe, Achse xy, Drehtempo | gD Farbe, Glut | gE Glutfarbe, Art (0 fliegt, 1 schießt aus dem Boden)
    this.rock = new Pool(scene, { name: 'brocken', geometry: rockGeo(3), capacity: cap, order: 0, blending: '', transparent: false, depthWrite: true, side: THREE.FrontSide, layout: [['gA', 4], ['gB', 4], ['gC', 4], ['gD', 4], ['gE', 4]],
      vert: `varying vec3 vN, vC, vG; varying float vE; varying vec3 vL;
      void main(){ float t = uT - gA.w, k = t / gB.w; if (t < 0. || k >= 1.) { ${HIDE} } vec3 p = gA.xyz; float s = gC.x; float ang = gC.w * t; vec3 ax = normalize(vec3(gC.y, .3, gC.z)); vec3 q = position;
        if (gE.w < .5) { float g = 17., T = (gB.y + sqrt(max(gB.y * gB.y + 2. * g * max(p.y - heightAt(p.xz), 0.), 0.))) / g; float tt = min(t, T); p += gB.xyz * tt; p.y -= .5 * g * tt * tt; float t2 = clamp(t - T, 0., .5); p.xz += gB.xz * .22 * (1. - exp(-t2 * 6.)); p.y += abs(sin(min(t2 / .28, 1.) * 3.14)) * gB.y * .035; ang = gC.w * (tt + t2 * .25); s *= smoothstep(1., .72, k); }
        else { float up = 1. - pow(1. - min(t / .13, 1.), 3.); float dn = smoothstep(.55, 1., k); p.y += s * (-1.1 + 1.2 * up - 1.5 * dn); q.y *= 1.9; q.xz *= .75; ang = gC.w; }
        vec4 r = vec4(ax * sin(ang * .5), cos(ang * .5)); vec3 n = normal; if (gE.w > .5) n = normalize(n * vec3(1.33, .53, 1.33)); q += 2. * cross(r.xyz, cross(r.xyz, q) + r.w * q); n += 2. * cross(r.xyz, cross(r.xyz, n) + r.w * n);
        vN = n; vC = gD.rgb; vG = gE.rgb * gD.w * exp(-t * 2.2); vE = position.y; vL = position * 2.3 + gA.x; gl_Position = projectionMatrix * viewMatrix * vec4(p + q * s, 1.); }`,
      frag: `varying vec3 vN, vC, vG; varying float vE; varying vec3 vL; ${LITE}
      void main(){ vec3 n = normalize(vN); float g = fbm(vL.xz * 1.4 + vL.y); vec3 c = lit(n, vC * (.35 + 1.0 * g * g + .25 * step(.55, vn(vL.xy * 6.)))); float cr = pow(1. - abs(fbm(vL.xy * .8 + vL.z) - .5) * 2., 26.); c += vG * (cr * .9 + smoothstep(.05, -.75, vE) * .55); gl_FragColor = vec4(c, 1.);${END}}` });
    this.ice = new Pool(scene, { name: 'kristalle', geometry: crystalGeo(), capacity: cap >> 1, order: 20, depthWrite: true, side: THREE.FrontSide, layout: [['gA', 4], ['gB', 4], ['gC', 4], ['gD', 4]],
      // gA Ort, Geburt | gB Neigung x,z, Höhe, Dauer | gC hot, Drehung | gD mid, Dicke
      vert: `varying vec3 vN, vH, vM, vV; varying float vY, vK;
      void main(){ float t = uT - gA.w, k = t / gB.w; if (t < 0. || k >= 1.) { ${HIDE} } float up = min(t / .09, 1.); up = up * (1. + .18 * sin(up * 3.1416)); float dn = smoothstep(.62, 1., k); float s = gB.z * up; vec3 q = position; q.xz = rot2(gC.w) * q.xz * gD.w; q.y -= dn * 1.05; q.xz *= 1. - dn * .25; vec3 n = normal; n.xz = rot2(gC.w) * n.xz;
        q.xz += gB.xy * q.y; q *= s; vec3 p = gA.xyz + q; vN = normalize(n + vec3(0., -dot(n.xz, gB.xy), 0.)); vH = gC.rgb; vM = gD.rgb; vY = position.y; vK = k; vV = normalize(cameraPosition - p); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`,
      frag: `varying vec3 vN, vH, vM, vV; varying float vY, vK;
      void main(){ vec3 n = normalize(vN); float f = pow(1. - max(dot(n, vV), 0.), 2.2), sp = pow(max(dot(reflect(-vec3(-.457, .812, .355), n), vV), 0.), 22.), s = max(dot(n, vec3(-.457, .812, .355)), 0.); float fl = exp(-vK * 9.);
        vec3 c = vM * (.05 + .75 * s * s) + vH * (f * .55 + .30 * vY * vY * vY + s * s * .45) + vec3(.85, .95, 1.) * (sp * 2.2 + pow(s, 10.) * .5) + vH * fl * 1.1 + vH * smoothstep(.20, .0, vY) * .8; float vein = vn(vec2(n.x * 5. + n.z * 9., vY * 7.)) * .6 + vn(vec2(n.z * 11., vY * 19. + n.x * 7.)) * .4; c *= .55 + .9 * vein; float a = .92; gl_FragColor = vec4(c * a, a);${END}}` });
  }
  fly(t, x, y, z, vx, vy, vz, s, col, glow, pal, life) { this._r(t, x, y, z, vx, vy, vz, s, rnd(-1, 1), rnd(-1, 1), rnd(4, 13), col, glow, pal, life, 0); }
  slab(t, x, z, s, ax, az, tilt, col, glow, pal, life) { this._r(t, x, heightAt(x, z), z, 0, 0, 0, s, ax, az, tilt, col, glow, pal, life, 1); }
  _r(t, x, y, z, vx, vy, vz, s, ax, az, w, col, glow, pal, life, kind) { const d = this.rock.d, o = this.rock.alloc(t + life), h = pal.hot; d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = t; d[o + 4] = vx; d[o + 5] = vy; d[o + 6] = vz; d[o + 7] = life; d[o + 8] = s; d[o + 9] = ax; d[o + 10] = az; d[o + 11] = w; d[o + 12] = col[0]; d[o + 13] = col[1]; d[o + 14] = col[2]; d[o + 15] = glow; d[o + 16] = h[0]; d[o + 17] = h[1]; d[o + 18] = h[2]; d[o + 19] = kind; }
  spike(t, x, z, lx, lz, h, fat, pal, life) { const d = this.ice.d, o = this.ice.alloc(t + life), a = pal.hot, b = pal.mid; d[o] = x; d[o + 1] = heightAt(x, z) - .05; d[o + 2] = z; d[o + 3] = t; d[o + 4] = lx; d[o + 5] = lz; d[o + 6] = h; d[o + 7] = life; d[o + 8] = a[0]; d[o + 9] = a[1]; d[o + 10] = a[2]; d[o + 11] = Math.random() * 6.28; d[o + 12] = b[0]; d[o + 13] = b[1]; d[o + 14] = b[2]; d[o + 15] = fat; }
}

// ---------- Falke aus Licht ----------
class Falcons {
  constructor(scene, tex, cap) {
    this.p = new Pool(scene, { name: 'falke', geometry: grid(24, 6), capacity: cap, order: 32, uniforms: { uS: { value: tex } }, layout: [['fA', 4], ['fB', 4], ['fC', 4], ['fD', 4]],
      // fA Start, Geburt | fB Richtung xz, Strecke, Dauer | fC hot, Leuchtstärke | fD mid, Spannweite; fA.y = Flughöhe
      vert: `varying vec2 vU; varying vec3 vH, vM; varying float vI, vK;
      void main(){ float t = uT - fA.w, k = t / fB.w; if (t < 0. || k >= 1.) { ${HIDE} } float s = fD.w * (.55 + .45 * smoothstep(0., .18, k)); vec2 q = position.xy * 2. - 1.; float w = abs(q.x);
        float flap = sin(t * 10. + .8) * .42 * (1. - .5 * k); float y = w * w * .62 * flap + w * .10; vec3 p = vec3(q.x * s * .5 * (1. - .12 * abs(flap)), y * s * .5, -q.y * s * .25 - w * w * s * .05);
        float run = fB.z * (1. - pow(1. - k, 1.5)); vec2 d = fB.xy; vec3 b = vec3(fA.x + d.x * run, 0., fA.z + d.y * run); b.y = heightAt(b.xz) + fA.y + sin(k * 3.14) * .5; float pit = -.18; p = vec3(p.x, p.y * cos(pit) - p.z * sin(pit) * 1., p.z);
        vec3 W = b + vec3(d.y * p.x + d.x * p.z, p.y, -d.x * p.x + d.y * p.z); vU = vec2(1. - position.x, position.y); vH = fC.rgb; vM = fD.rgb; vK = k; vI = fC.w * smoothstep(0., .06, k) * smoothstep(1., .72, k); gl_Position = projectionMatrix * viewMatrix * vec4(W, 1.); }`,
      frag: `uniform sampler2D uS; varying vec2 vU; varying vec3 vH, vM; varying float vI, vK;
      void main(){ vec4 s = texture2D(uS, vec2(vU.x, 1. - .5 * vU.y)); float dis = smoothstep(vK * 1.5 - .75, vK * 1.5 - .55, vn(vU * vec2(26., 13.)) + (1. - vU.y) * .3); float a = s.a * dis; vec3 c = mix(vM * .55, vH * 1.25, s.r) * a + vec3(1., .95, .8) * pow(s.r, 6.) * a * .8; gl_FragColor = vec4(c * vI, min(1., a * .45 * vI)); if (a < .01) discard;${END}}` });
  }
  add(t, x, z, dx, dz, y, L, dur, span, pal, I) { const d = this.p.d, o = this.p.alloc(t + dur), a = pal.hot, b = pal.mid; d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = t; d[o + 4] = dx; d[o + 5] = dz; d[o + 6] = L; d[o + 7] = dur; d[o + 8] = a[0]; d[o + 9] = a[1]; d[o + 10] = a[2]; d[o + 11] = I; d[o + 12] = b[0]; d[o + 13] = b[1]; d[o + 14] = b[2]; d[o + 15] = span; }
}
export class Shapes {
  constructor(scene, tex, k) { this.arcs = new Arcs(scene, 96); this.tubes = new Tubes(scene, tex, 64); this.rib = new Ribbons(scene, 1024, 256); this.solid = new Solids(scene, Math.round(220 * k)); this.falcon = new Falcons(scene, tex, 12); this.pools = [this.arcs.p, this.tubes.p, this.rib.p, this.solid.rock, this.solid.ice, this.falcon.p]; }
}
export { LITE, END };
