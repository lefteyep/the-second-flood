// Geschosse: Bolzen/Pfeil, Axt, Kugel, Magie. Je Art ein Draw Call; die Flugbahn kommt aus sim.projectiles.
import * as THREE from 'three';
import { Pool, heightAt, WHITE } from './core.js';
import { FX } from './particles.js';
import { LITE, END } from './shapes.js';

const C = h => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; };
// kleine Bauhilfe: Dreiecke mit Farbe und Metallanteil; Modell zeigt nach +Z
class Geo {
  v = []; c = [];
  tri(a, b, d, col, m) { this.v.push(...a, ...b, ...d); for (let i = 0; i < 3; i++) this.c.push(col[0], col[1], col[2], m); return this; }
  quad(a, b, c, d, col, m) { return this.tri(a, b, c, col, m).tri(a, c, d, col, m); }
  rod(z0, z1, r0, r1, col, m, n = 6, ox = 0) { for (let i = 0; i < n; i++) { const a = i / n * 6.2832, b = (i + 1) / n * 6.2832, p = (t, r, z) => [ox + Math.cos(t) * r, Math.sin(t) * r, z]; this.quad(p(a, r0, z0), p(b, r0, z0), p(b, r1, z1), p(a, r1, z1), col, m); } return this; }
  plate(pts, th, col, edge, m) { // Umriss in xz, dick in der Mitte, Schneide scharf
    const n = pts.length; let cx = 0, cz = 0; for (const p of pts) { cx += p[0] / n; cz += p[1] / n; }
    for (let i = 0; i < n; i++) { const a = pts[i], b = pts[(i + 1) % n], q = p => [cx + (p[0] - cx) * .72, th, cz + (p[1] - cz) * .72], r = p => { const k = q(p); return [k[0], -th, k[2]]; }, e = p => [p[0], 0, p[1]];
      this.tri([cx, th, cz], q(b), q(a), col, m).tri([cx, -th, cz], r(a), r(b), col, m).quad(q(a), q(b), e(b), e(a), edge, m).quad(e(a), e(b), r(b), r(a), edge, m); } return this; }
  done() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.v), 3)); g.setAttribute('col', new THREE.BufferAttribute(new Float32Array(this.c), 4)); g.computeVertexNormals(); return g; }
}
const wood = C('#6b4a2c'), dark = C('#4b4640'), steel = C('#aeb7c2'), edge = C('#e8edf2'), feather = C('#d8d2c2'), iron = C('#55565a'), leather = C('#4a2f1e'), klinge = C('#4b4847'), schneide = C('#948d84');
function bolt() { const g = new Geo().rod(-.62, .36, .030, .030, wood, 0).rod(.32, .40, .045, .045, iron, 1); for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + .78, b = a + Math.PI / 2, r = .085; g.tri([Math.cos(a) * r, Math.sin(a) * r, .40], [Math.cos(b) * r, Math.sin(b) * r, .40], [0, 0, .74], i % 2 ? edge : steel, 1); }
  for (let i = 0; i < 3; i++) { const a = i * 2.094 + 1.57, x = Math.cos(a), y = Math.sin(a); g.quad([x * .02, y * .02, -.30], [x * .15, y * .15, -.48], [x * .15, y * .15, -.68], [x * .02, y * .02, -.60], feather, 0); } return g.done(); }
function axe() { const g = new Geo().rod(-.55, .50, .038, .034, wood, 0).rod(-.56, -.30, .050, .050, leather, 0).rod(.18, .46, .058, .058, iron, 1);
  const bl = s => [[s * .04, .12], [s * .20, .16], [s * .36, -.02], [s * .47, .14], [s * .50, .34], [s * .44, .54], [s * .30, .66], [s * .20, .46], [s * .04, .48]]; g.plate(bl(1), .035, klinge, schneide, 1); g.plate([[-.04, .20], [-.26, .16], [-.36, .30], [-.22, .38], [-.04, .44]].reverse(), .035, klinge, schneide, 1); return g.done(); }
function ball() { const g = new THREE.IcosahedronGeometry(.27, 2); g.deleteAttribute('uv'); const n = g.attributes.position.count, a = new Float32Array(n * 4); for (let i = 0; i < n; i++) { a[i * 4] = iron[0] * .7; a[i * 4 + 1] = iron[1] * .7; a[i * 4 + 2] = iron[2] * .7; a[i * 4 + 3] = 1; } g.setAttribute('col', new THREE.BufferAttribute(a, 4)); g.computeVertexNormals(); return g; }
// Die fliegende Axt ist aus der Handaxt des Axtwerfers geschnitten (assets/fx/wurfaxt.json); bis sie geladen ist, und falls sie fehlt, fliegt die einfache.
const WURFAXT = new URL('../../../assets/fx/wurfaxt.json', import.meta.url).href;
function echteAxt(pool) { fetch(WURFAXT).then(r => r.ok ? r.json() : Promise.reject(r.status)).then(j => { const g = new Geo(); g.v = j.pos; g.c = j.col; const f = g.done(); for (const k in f.attributes) pool.geometry.setAttribute(k, f.attributes[k]); pool.echt = true; }).catch(e => console.warn('Wurfaxt:', e)); }
function orb() { const g = new THREE.OctahedronGeometry(1, 0); g.scale(.15, .15, .40); const n = g.attributes.position.count, a = new Float32Array(n * 4).fill(1); for (let i = 0; i < n; i++) a[i * 4 + 3] = 2; g.deleteAttribute('uv'); g.setAttribute('col', new THREE.BufferAttribute(a, 4)); return g; }

const VERT = `attribute vec4 col; varying vec3 vN, vV, vG; varying vec4 vC;
void main(){ vec3 f = normalize(pB.xyz), r = normalize(cross(vec3(0., 1., 0.), f) + vec3(1e-5, 0., 0.)), u = cross(f, r); vec3 q = position * pB.w, n = normal; float a = pA.w; if (pD > .5) { q.yz = rot2(a) * q.yz; n.yz = rot2(a) * n.yz; float t = 1.25; q.xy = rot2(t) * q.xy; n.xy = rot2(t) * n.xy; } else { q.xy = rot2(a) * q.xy; n.xy = rot2(a) * n.xy; }
  vec3 p = pA.xyz + r * q.x + u * q.y + f * q.z; vN = r * n.x + u * n.y + f * n.z; vV = normalize(cameraPosition - p); vC = col; vG = pC.rgb * pC.w; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`;
const FRAG = `varying vec3 vN, vV, vG; varying vec4 vC; ${LITE}
void main(){ vec3 n = normalize(vN); if (!gl_FrontFacing) n = -n; vec3 c; if (vC.a > 1.5) { float f = pow(1. - max(dot(n, vV), 0.), 1.5); c = mix(vec3(1.) , vG, .25 + .6 * f) * 2.6; } else { float sp = pow(max(dot(reflect(-vec3(-.457, .812, .355), n), vV), 0.), 18.) * vC.a; c = lit(n, vC.rgb * mix(1., .75, vC.a)) + vec3(1., .9, .75) * sp * 1.3 + vC.rgb * vC.a * .18 * pow(1. - max(dot(n, vV), 0.), 2.) + vG; } gl_FragColor = vec4(c, 1.);${END}}`;
const N = 2048;
export class Projectiles {
  constructor(scene, api) {
    this.api = api; const mk = (name, geometry, cap) => new Pool(scene, { name, geometry, capacity: cap, live: true, order: 0, blending: '', transparent: false, depthWrite: true, layout: [['pA', 4], ['pB', 4], ['pC', 4], ['pD', 1]], vert: VERT, frag: FRAG });
    this.bolt = mk('bolzen', bolt(), 160); this.axe = mk('aexte', axe(), 96); this.ball = mk('kugeln', ball(), 48); this.orb = mk('magie', orb(), 128); this.pools = [this.bolt, this.axe, this.ball, this.orb];
    echteAxt(this.axe); this.off = new Float32Array(N * 4); this.key = new Int32Array(N).fill(-1); this.v = new THREE.Vector3(); this.each = this.each.bind(this); this.alpha = 0; this.dt = 0;
  }
  launched(e, sim) { // Versatz zwischen Sim-Start (Einheitenmitte) und Mündung merken
    const q = sim.projectiles.get(e.proj); if (!q) return null; const i = (e.proj % N) * 4, sx = q.sx ?? q.x, sz = q.sz ?? q.z, m = this.api.muzzle?.(e.id, this.v); this.key[e.proj % N] = e.proj;
    const tower = q.tower || q.kind === 'towerbolt'; let x = sx, z = sz, y;
    if (m) { x = m.x; y = m.y; z = m.z; } else { const l = Math.hypot(q.tx - sx, q.tz - sz) || 1, k = tower ? 3.4 : .7; x = sx + (q.tx - sx) / l * k; z = sz + (q.tz - sz) / l * k; y = heightAt(sx, sz) + (tower ? 6 : q.kind === 'fire' ? 2.4 : 1.35); }
    this.off[i] = x - sx; this.off[i + 1] = y; this.off[i + 2] = z - sz; this.v.set(x, y, z); return q;
  }
  each(q) {
    if (q.done && q.ph >= 1) return; const a = this.alpha, api = this.api, h0 = q.ph ?? q.h, h = Math.min(1, h0 + (q.h - h0) * a), x0 = q.px + (q.x - q.px) * a, z0 = q.pz + (q.z - q.pz) * a; if (!api.visible(x0, z0)) return;
    const i = (q.id % N) * 4, known = this.key[q.id % N] === q.id, k = 1 - h, ox = known ? this.off[i] * k : 0, oz = known ? this.off[i + 2] * k : 0, ys = known ? this.off[i + 1] : heightAt(q.px, q.pz) + 1.4, yt = heightAt(q.tx, q.tz) + 1.15 + (q.target?.kind === 'barracks' ? 1.6 : 0), arc = q.arc || 0;
    const x = x0 + ox, z = z0 + oz, y = ys * k + yt * h + arc * 4 * h * k, dur = q.dur || .5; let dx = q.tx - x, dz = q.tz - z; const rem = Math.max(.05, k * dur), dl = Math.hypot(dx, dz) || 1, sp = Math.max(8, dl / rem); dx = dx / dl * sp; dz = dz / dl * sp; const dy = (yt - ys + arc * 4 * (1 - 2 * h)) / dur, L = Math.hypot(dx, dy, dz), fx = dx / L, fy = dy / L, fz = dz / L;
    const kind = q.kind, pal = api.palOf(q.type, q.team, kind), t = api.t; let pool, spin = 0, s = 1, glow = 0, mode = 0;
    if (kind === 'axe') { pool = this.axe; spin = t * 21 + q.id; mode = 1; s = pool.echt ? 1.2 : .72; api.s.rib.streak(x - fx * .9, y - fy * .9, z - fz * .9, x, y, z, .08, pal.hot, WHITE, .26); }
    else if (kind === 'cannonball') { pool = this.ball; spin = t * 6; s = 1.15; glow = .12; api.s.rib.streak(x - fx * 2.2, y - fy * 2.2, z - fz * 2.2, x, y, z, .24, pal.hot, pal.core, .9); if (Math.random() < this.dt * 34) api.p.burst(FX.smoke, x, y, z, 1, pal, .45, 0, 0, 0, 1, 0, t); if (Math.random() < this.dt * 26) api.p.burst(FX.ember, x, y, z, 1, pal, 1, 0, 0, 0, 1, 0, t); }
    else if (kind === 'bolt' || kind === 'arrow') { pool = this.bolt; spin = q.id; s = .74; api.s.rib.streak(x - fx * 1.5, y - fy * 1.5, z - fz * 1.5, x, y, z, .055, WHITE, WHITE, .5); }
    else if (kind === 'towerbolt') { pool = this.bolt; spin = q.id; s = 1.6; const T = api.teamPal[q.team] || pal; glow = .25; api.s.rib.streak(x - fx * 2.6, y - fy * 2.6, z - fz * 2.6, x, y, z, .15, T.hot, T.core, 1.2); }
    else { pool = this.orb; spin = t * 9; s = kind === 'fire' ? 1.25 : 1; glow = 1; api.s.rib.streak(x - fx * 1.8, y - fy * 1.8, z - fz * 1.8, x, y, z, .22 * s, pal.mid, pal.core, 1.5); api.icon(x, y, z, .55 * s, pal.mid, .55, 48, 0);
      if (kind === 'fire' && Math.random() < this.dt * 22) api.p.one(FX.flame, x, y - .3, z, pal, .34, .15, .3, t); if (Math.random() < this.dt * 26) api.p.burst(FX.ember, x, y, z, 1, pal, .8, 0, 0, 0, 1, .05, t); }
    const d = pool.d, o = pool.alloc(0); d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = spin; d[o + 4] = fx; d[o + 5] = fy; d[o + 6] = fz; d[o + 7] = s; d[o + 8] = pal.mid[0]; d[o + 9] = pal.mid[1]; d[o + 10] = pal.mid[2]; d[o + 11] = glow; d[o + 12] = mode;
  }
  update(sim, alpha, dt) { this.alpha = alpha; this.dt = dt; for (let i = 0; i < 4; i++) this.pools[i].begin(); sim?.projectiles?.forEach(this.each); for (let i = 0; i < 4; i++) this.pools[i].flush(); }
}
