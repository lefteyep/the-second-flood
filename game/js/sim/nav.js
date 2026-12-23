// Wegfindung: 1-m-Raster, zwei Ruhestellungen der Brücke, ein Flussfeld je Ziel (gecacht), Sichtlinien und Kollision mit der Karte.
import { MAP, OBSTACLES, walkable, onArm } from '../shared/map.js';
export const N = 160, H = 80, INF = 65535;
const S2 = Math.sqrt(0.5);
export const REST = [[S2, S2], [1, 0]]; // cfg 0: Arme in die Ecken, cfg 1: Arme in die Himmelsrichtungen
const DX = [1, -1, 0, 0, 1, 1, -1, -1], DZ = [0, 0, 1, -1, 1, -1, 1, -1];
const OFF = DX.map((x, i) => x + DZ[i] * N);
const cellOf = (x, z) => { let i = Math.floor(x + H), j = Math.floor(z + H); i = i < 0 ? 0 : i >= N ? N - 1 : i; j = j < 0 ? 0 : j >= N ? N - 1 : j; return j * N + i; };
export const inCanyon = (x, z) => { const r = x * x + z * z; return r > MAP.discRadius * MAP.discRadius && r < MAP.canyonOuter * MAP.canyonOuter; };

export class Nav {
  constructor(buildings) {
    this.buildings = buildings; this.cache = new Map(); this.built = 0;
    this.grids = REST.map(([c, s]) => {
      const g = new Uint8Array(N * N); // 0 frei, 1 am Rand (teurer), 2 gesperrt
      for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
        const x = i - H + 0.5, z = j - H + 0.5; let b = !walkable(x, z, c, s, 0.75);
        for (const q of buildings) { const dx = x - q.x, dz = z - q.z, r = MAP.barracksRadius + 0.75; if (dx * dx + dz * dz < r * r) b = true; }
        if (b) g[j * N + i] = 2;
      }
      for (let j = 1; j < N - 1; j++) for (let i = 1; i < N - 1; i++) { const k = j * N + i; if (!g[k] && (g[k - 1] === 2 || g[k + 1] === 2 || g[k - N] === 2 || g[k + N] === 2)) g[k] = 1; }
      return g;
    });
  }
  free(cfg, x, z) { return this.grids[cfg][cellOf(x, z)] !== 2; }
  field(cfg, gx, gz) {
    const goal = cellOf(Math.round(gx / 4) * 4, Math.round(gz / 4) * 4), key = goal * 2 + cfg; let f = this.cache.get(key);
    if (f) { this.cache.delete(key); this.cache.set(key, f); return f; }
    f = this.build(this.grids[cfg], goal); this.cache.set(key, f); this.built++;
    if (this.cache.size > 160) this.cache.delete(this.cache.keys().next().value);
    return f;
  }
  build(g, goal) { // Dial-Algorithmus mit Kosten 5/7 (+3 am Rand). Die äußersten Zellen sind immer gesperrt, deshalb keine Randprüfung.
    const d = new Uint16Array(N * N).fill(INF), Q = this.Q ??= new Int32Array(16 * 8192), C = this.C ??= new Int32Array(16); let left = 0; C.fill(0);
    const seed = k => { d[k] = 0; Q[C[0]++] = k; left++; };
    if (g[goal] !== 2) seed(goal);
    else { // Ziel in Hindernis oder Kaserne: alle freien Zellen im nächsten Ring sind Ziel
      const gi = goal % N, gj = (goal - gi) / N; let found = 0;
      for (let r = 1; r < 40 && !found; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) {
        if ((i < 0 ? -i : i) !== r && (j < 0 ? -j : j) !== r) continue; const a = gi + i, b = gj + j; if (a < 0 || b < 0 || a >= N || b >= N) continue;
        if (i * i + j * j <= (r + 0.5) * (r + 0.5) && g[b * N + a] !== 2) { seed(b * N + a); found = r; }
      }
    }
    for (let v = 0; left > 0; v++) {
      const h = v & 15, o = h * 8192;
      for (let n = 0; n < C[h]; n++) {
        const k = Q[o + n]; left--; if (d[k] !== v) continue;
        for (let e = 0; e < 8; e++) {
          const m = k + OFF[e], w = g[m]; if (w === 2) continue; const c = v + (e > 3 ? 7 : 5) + (w === 1 ? 3 : 0); if (c >= d[m]) continue;
          if (e > 3 && (g[k + DX[e]] === 2 || g[k + DZ[e] * N] === 2)) continue;
          d[m] = c; const b = c & 15; Q[b * 8192 + C[b]++] = m; left++;
        }
      }
      C[h] = 0;
    }
    return d;
  }
  los(cfg, x0, z0, x1, z1) {
    const g = this.grids[cfg], dx = x1 - x0, dz = z1 - z0, L = Math.sqrt(dx * dx + dz * dz), n = Math.floor(L / 0.7) + 1;
    for (let i = 2; i < n; i++) { const t = i / n; if (g[cellOf(x0 + dx * t, z0 + dz * t)] === 2) return false; }
    return true;
  }
  // nächster Wegpunkt: Feld hinabsteigen und den weitesten sichtbaren Punkt nehmen (glatte Wege statt 45-Grad-Zickzack)
  waypoint(cfg, x, z, gx, gz, out) {
    const f = this.field(cfg, gx, gz); let k = cellOf(x, z);
    if (f[k] === INF) { // am Rand: nächste erreichbare Zelle
      const i = k % N, j = (k - i) / N; let b = -1, bd = 1e9;
      for (let r = 1; r <= 5 && b < 0; r++) for (let q = -r; q <= r; q++) for (let p = -r; p <= r; p++) { const a = i + p, c = j + q; if (a < 0 || c < 0 || a >= N || c >= N) continue; const m = c * N + a; if (f[m] === INF) continue; const e = p * p + q * q; if (e < bd) { bd = e; b = m; } }
      if (b < 0) return false; out.x = b % N - H + 0.5; out.z = Math.floor(b / N) - H + 0.5; return true;
    }
    const P = this._p ??= new Int32Array(26); let n = 0;
    while (n < 26 && f[k] > 0) {
      const i = k % N, j = (k - i) / N; let b = -1, bv = f[k];
      for (let e = 0; e < 8; e++) { const a = i + DX[e], c = j + DZ[e]; if (a < 0 || c < 0 || a >= N || c >= N) continue; const m = c * N + a; if (f[m] >= bv) continue; if (e > 3 && (f[j * N + a] === INF || f[c * N + i] === INF)) continue; bv = f[m]; b = m; }
      if (b < 0) break; P[n++] = k = b;
    }
    if (!n) { out.x = gx; out.z = gz; return true; }
    for (let t = n - 1; ; t = t > 3 ? t - 4 : 0) { const m = P[t], a = m % N - H + 0.5, b = Math.floor(m / N) - H + 0.5; if (t === 0 || this.los(cfg, x, z, a, b)) { out.x = a; out.z = b; return true; } }
  }
  // schiebt einen Punkt auf den nächsten begehbaren Boden; c,s = echter Brückenwinkel
  resolve(p, m, c, s) {
    let x = p.x, z = p.z; const W = MAP.walkHalf; x = x < -W ? -W : x > W ? W : x; z = z < -W ? -W : z > W ? W : z;
    let r2 = x * x + z * z; const f = MAP.fountainRadius + m;
    if (r2 < f * f) { const r = Math.sqrt(r2) || 1; if (r2 < 1e-9) x = f; else { x *= f / r; z *= f / r; } }
    else {
      const inn = MAP.discRadius - m, out = MAP.canyonOuter + m;
      if (r2 > inn * inn && r2 < out * out) {
        if (!onArm(x, z, c, s, m)) {
          const r = Math.sqrt(r2), w = MAP.armHalfWidth - m, u = x * c + z * s, v = -x * s + z * c, au = u < 0 ? -u : u, av = v < 0 ? -v : v;
          const di = r - inn, dou = out - r, dv = av - w, du = au - w, b = Math.min(di, dou, dv, du);
          if (b === di) { x *= inn / r; z *= inn / r; } else if (b === dou) { x *= out / r; z *= out / r; }
          else { let U = u, V = v; if (b === dv) V = v < 0 ? -w : w; else U = u < 0 ? -w : w; x = U * c - V * s; z = U * s + V * c; }
        }
      } else if (r2 > 1600) {
        for (const o of OBSTACLES) { const dx = x - o.x, dz = z - o.z, R = o.r + m, q = dx * dx + dz * dz; if (q < R * R) { const l = Math.sqrt(q) || 1; x = o.x + (q ? dx / l : 1) * R; z = o.z + dz / l * R; } }
        for (const o of this.buildings) { const dx = x - o.x, dz = z - o.z, R = MAP.barracksRadius + m * 0.6, q = dx * dx + dz * dz; if (q < R * R) { const l = Math.sqrt(q) || 1; x = o.x + (q ? dx / l : 1) * R; z = o.z + dz / l * R; } }
      }
    }
    p.x = x; p.z = z;
  }
}
