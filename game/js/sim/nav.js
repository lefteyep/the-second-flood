// Wegfindung: 1-m-Raster, zwei Ruhestellungen der Brücke, ein Flussfeld je Ziel (gecacht), Sichtlinien und Kollision mit der Karte.
import { MAP, OBSTACLES, BODEN, FLUEGEL, walkable, onArm, ausBecken, aufFluegel } from '../shared/map.js';
export const N = 160, H = 80, INF = 65535, FELDER = 240;
const S2 = Math.sqrt(0.5);
export const REST = [[S2, S2], [1, 0]]; // cfg 0: Arme in die Ecken, cfg 1: Arme in die Himmelsrichtungen
const DX = [1, -1, 0, 0, 1, 1, -1, -1], DZ = [0, 0, 1, -1, 1, -1, 1, -1];
const OFF = DX.map((x, i) => x + DZ[i] * N);
const cellOf = (x, z) => { let i = Math.floor(x + H), j = Math.floor(z + H); i = i < 0 ? 0 : i >= N ? N - 1 : i; j = j < 0 ? 0 : j >= N ? N - 1 : j; return j * N + i; };
export const inCanyon = (x, z) => { if (BODEN.offen || BODEN.fluegel && aufFluegel(x, z)) return false; const r = x * x + z * z; return r > MAP.discRadius * MAP.discRadius && r < MAP.canyonOuter * MAP.canyonOuter; };

const snap = v => { const a = v < 0 ? -v : v, r = Math.floor(a / 4 + 0.5) * 4; return (v < 0 ? -(r > 76 ? 76 : r) : r > 76 ? 76 : r) + H; }; // Ziel auf Rasterecken im Abstand 4 m, spiegelgleich für alle vier Ecken

export class Nav {
  constructor(buildings) {
    this.buildings = buildings; this.cache = new Map(); this.built = 0;
    this.grids = (BODEN.schwingen ? [...REST, ...REST] : REST).map(([c, s], lage) => { const vorher = BODEN.fluegel; BODEN.fluegel = lage > 1; // Lage 2 und 3: Brücke wie 0 und 1, dazu die offenen Schwingen
      const g = new Uint8Array(N * N); // 0 frei, 1 am Rand (teurer), 2 gesperrt
      for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
        const x = i - H + 0.5, z = j - H + 0.5; let b = !walkable(x, z, c, s, 0.75);
        for (const q of buildings) { const dx = x - q.x, dz = z - q.z, r = MAP.barracksRadius + 0.75; if (dx * dx + dz * dz < r * r) b = true; }
        if (b) g[j * N + i] = 2;
      }
      for (let j = 1; j < N - 1; j++) for (let i = 1; i < N - 1; i++) { const k = j * N + i; if (!g[k] && (g[k - 1] === 2 || g[k + 1] === 2 || g[k - N] === 2 || g[k + N] === 2)) g[k] = 1; }
      BODEN.fluegel = vorher; return g;
    });
    this.netze = this.grids.map((_, i) => this.netz(i)); for (const q of buildings) this.bis(this.feld(0, q.x, q.z), -1);   // die ersten Ziele der Soldaten, noch hinter dem Ladebildschirm
  }
  free(cfg, x, z) { return this.grids[cfg][cellOf(x, z)] !== 2; }
  /** ganzes Feld als Liste der Entfernungen (Prüfungen, Werkzeuge) */
  field(cfg, gx, gz) { const f = this.feld(cfg, gx, gz); this.bis(f, -1); return f.d; }
  feld(cfg, gx, gz) {
    const goal = snap(gz) * (N + 1) + snap(gx), key = goal * 4 + cfg; let f = this.cache.get(key);
    if (f) { if (f !== this.last) { this.cache.delete(key); this.cache.set(key, f); this.last = f; } return f; }
    let d; if (this.cache.size >= FELDER) { const alt = this.cache.keys().next().value; d = this.cache.get(alt).d.fill(INF); this.cache.delete(alt); } else d = new Uint16Array(N * N).fill(INF);
    f = this.last = this.start(cfg, goal, d); this.cache.set(key, f); this.built++; return f;
  }
  /** Nachbarn jeder freien Zelle mit Kosten (5 gerade, 7 schräg, +3 am Rand, nie über Ecken) und zusammenhängende Gebiete; einmal je Brückenstellung */
  netz(cfg) {
    const g = this.grids[cfg], von = new Uint32Array(N * N + 1), nach = new Uint16Array(N * N * 8), kosten = new Uint8Array(N * N * 8), gebiet = new Uint16Array(N * N), S = []; let n = 0, teil = 0;
    for (let k = 0; k < N * N; k++) { von[k] = n; if (g[k] === 2) continue; for (let e = 0; e < 8; e++) { const m = k + OFF[e], w = g[m]; if (w === 2 || e > 3 && (g[k + DX[e]] === 2 || g[k + DZ[e] * N] === 2)) continue; nach[n] = m; kosten[n++] = (e > 3 ? 7 : 5) + (w === 1 ? 3 : 0); } } von[N * N] = n;
    for (let k = 0; k < N * N; k++) { if (g[k] === 2 || gebiet[k]) continue; gebiet[k] = ++teil; S.push(k); while (S.length) { const q = S.pop(); for (let e = von[q]; e < von[q + 1]; e++) if (!gebiet[nach[e]]) { gebiet[nach[e]] = teil; S.push(nach[e]); } } }
    return { von, nach: nach.slice(0, n), kosten: kosten.slice(0, n), gebiet };
  }
  // Ein Feld wächst nur so weit wie nötig: d gilt für alle Entfernungen unter v, rand sind die Zellen, bei denen es weitergeht.
  start(cfg, goal, d) {
    const g = this.grids[cfg], netz = this.netze[cfg], rand = [], ziele = []; const seed = k => { d[k] = 0; rand.push(k); if (!ziele.includes(netz.gebiet[k])) ziele.push(netz.gebiet[k]); };
    const I = goal % (N + 1), J = (goal - I) / (N + 1);
    // Das Ziel ist eine Rasterecke mit vier Nachbarzellen. Liegt sie in Hindernis oder Kaserne, gilt der ganze freie Ring darum als Ziel.
    // Beides muss spiegelgleich sein: Früher zählte nur eine Zelle, dadurch griffen alle die Ecke unten rechts von hinten an.
    for (const k of [(J - 1) * N + I - 1, (J - 1) * N + I, J * N + I - 1, J * N + I]) if (g[k] !== 2) seed(k);
    if (!rand.length) { let m = 1e9; const L = [];
      for (let j = Math.max(0, J - 14); j < Math.min(N, J + 14); j++) for (let i = Math.max(0, I - 14); i < Math.min(N, I + 14); i++) if (g[j * N + i] !== 2) { const x = i + 0.5 - I, z = j + 0.5 - J, q = Math.sqrt(x * x + z * z); L.push(q, j * N + i); if (q < m) m = q; }
      for (let n = 0; n < L.length; n += 2) if (L[n] <= m + 1) seed(L[n + 1]); }
    return { d, g, netz, ziele, rand, v: 0 };
  }
  erreichbar(f, k) { const t = f.netz.gebiet[k]; return t > 0 && f.ziele.includes(t); }
  /** Dial-Algorithmus, bis die Entfernung von k feststeht (k muss erreichbar sein; k = -1: bis zur Entfernung grenze). Die äußersten Zellen sind immer gesperrt, deshalb keine Randprüfung */
  bis(f, k, grenze = INF) {
    const d = f.d; if (k < 0 ? f.v >= grenze : d[k] < f.v) return; const Q = this.Q ??= new Uint16Array(16 * 8192), C = this.C ??= new Int32Array(16), { von, nach, kosten } = f.netz; let left = 0, v = f.v, ende = grenze; C.fill(0);
    for (const m of f.rand) { const h = d[m] & 15; Q[h * 8192 + C[h]++] = m; left++; }
    for (; left > 0 && v < ende; v++) {
      const h = v & 15, o = h * 8192;
      for (let n = 0; n < C[h]; n++) {
        const q = Q[o + n]; left--; if (d[q] !== v) continue; if (q === k) ende = v + 24;      // etwas weiter, damit die Nachbarn im Trupp nicht gleich wieder anfangen
        for (let e = von[q], E = von[q + 1]; e < E; e++) { const m = nach[e], c = v + kosten[e]; if (c >= d[m]) continue; d[m] = c; const b = c & 15; Q[b * 8192 + C[b]++] = m; left++; }
      }
      C[h] = 0;
    }
    f.v = left > 0 ? v : INF; f.rand.length = 0; if (left > 0) for (let i = 0; i < 16; i++) { const h = v + i & 15; for (let n = 0; n < C[h]; n++) { const m = Q[h * 8192 + n]; if (d[m] === v + i) f.rand.push(m); } }
  }
  /** Kurz bevor die Brücke dreht, je Aufruf ein Feld für die neue Stellung bauen, zuletzt gebrauchte Ziele zuerst. Ändert nur, wann gerechnet wird, nie das Ergebnis */
  vorbauen(cfg) {
    const l = [...this.cache.keys()]; for (let i = l.length - 1, n = 0; i >= 0 && n < 60; i--) {
      const key = l[i]; if ((key & 3) !== cfg) continue; n++; if (this.cache.has(key ^ 1)) continue; const alt = this.cache.get(key), goal = key >> 2;
      if (this.cache.size >= FELDER) this.cache.delete(this.cache.keys().next().value); const f = this.start(cfg ^ 1, goal, new Uint16Array(N * N).fill(INF)); this.cache.set(key ^ 1, f); this.built++; this.bis(f, -1, alt.v); return;
    }
  }
  los(cfg, x0, z0, x1, z1) {
    const g = this.grids[cfg], dx = x1 - x0, dz = z1 - z0, L = Math.sqrt(dx * dx + dz * dz), n = Math.floor(L / 0.7) + 1;
    for (let i = 2; i < n; i++) { const t = i / n; if (g[cellOf(x0 + dx * t, z0 + dz * t)] === 2) return false; }
    return true;
  }
  // nächster Wegpunkt: Feld hinabsteigen und den weitesten sichtbaren Punkt nehmen (glatte Wege statt 45-Grad-Zickzack)
  waypoint(cfg, x, z, gx, gz, out) {
    const F = this.feld(cfg, gx, gz), f = F.d, g = F.g; let k = cellOf(x, z);
    if (!this.erreichbar(F, k)) { // am Rand: die nahe erreichbare Zelle, die dem Ziel am nächsten ist (die bloß nächste kann hinter der Einheit liegen, dann pendelt sie)
      const i = k % N, j = (k - i) / N; let b = -1, bd = 1e9;
      for (let r = 1; r <= 5 && b < 0; r++) for (let q = -r; q <= r; q++) for (let p = -r; p <= r; p++) { const a = i + p, c = j + q; if (a < 0 || c < 0 || a >= N || c >= N) continue; const m = c * N + a; if (!this.erreichbar(F, m)) continue; this.bis(F, m); const e = f[m] + 6 * Math.sqrt(p * p + q * q); if (e < bd) { bd = e; b = m; } }
      if (b < 0) return false; out.x = b % N - H + 0.5; out.z = Math.floor(b / N) - H + 0.5; return true;
    }
    this.bis(F, k); const P = this._p ??= new Int32Array(26); let n = 0;
    while (n < 26 && f[k] > 0) {
      const i = k % N, j = (k - i) / N; let b = -1, bv = f[k];
      for (let e = 0; e < 8; e++) { const a = i + DX[e], c = j + DZ[e]; if (a < 0 || c < 0 || a >= N || c >= N) continue; const m = c * N + a; if (f[m] >= bv) continue; if (e > 3 && (g[j * N + a] === 2 || g[c * N + i] === 2)) continue; bv = f[m]; b = m; }
      if (b < 0) break; P[n++] = k = b;
    }
    if (!n) { out.x = gx; out.z = gz; return true; }
    for (let t = n - 1; ; t = t > 3 ? t - 4 : 0) { const m = P[t], a = m % N - H + 0.5, b = Math.floor(m / N) - H + 0.5; if (t === 0 || this.los(cfg, x, z, a, b)) { out.x = a; out.z = b; return true; } }
  }
  // schiebt einen Punkt auf den nächsten begehbaren Boden; c,s = echter Brückenwinkel
  // mo = Abstand zu Bäumen und Felsen: Große Einheiten halten an Schlucht und Brücke mehr Abstand (m), passen aber durch jede Lücke, durch die der Weg führt
  resolve(p, m, c, s, mo = m) {
    let x = p.x, z = p.z; const W = MAP.walkHalf; x = x < -W ? -W : x > W ? W : x; z = z < -W ? -W : z > W ? W : z;
    let r2 = x * x + z * z; const f = MAP.fountainRadius + m;
    if (BODEN.offen) { if (BODEN.steine && r2 > 900) for (const o of BODEN.steine) { const dx = x - o.x, dz = z - o.z, R = o.r + mo, q = dx * dx + dz * dz; if (q < R * R) { const l = Math.sqrt(q) || 1; x = o.x + (q ? dx / l : 1) * R; z = o.z + dz / l * R; } } if (r2 > 1600) for (const o of this.buildings) { const dx = x - o.x, dz = z - o.z, R = MAP.barracksRadius + m * 0.6, q = dx * dx + dz * dz; if (q < R * R) { const l = Math.sqrt(q) || 1; x = o.x + (q ? dx / l : 1) * R; z = o.z + dz / l * R; } } }
    else if (r2 < f * f) { const r = Math.sqrt(r2) || 1; if (r2 < 1e-9) x = f; else { x *= f / r; z *= f / r; } }
    else {
      const inn = MAP.discRadius - m, out = MAP.canyonOuter + m;
      if (r2 > inn * inn && r2 < out * out) {
        const F = BODEN.fluegel, fx = x < 0 ? -x : x, FA = FLUEGEL.ab + m; if (!onArm(x, z, c, s, m) && !(F && fx >= FA)) {
          const r = Math.sqrt(r2), w = MAP.armHalfWidth - m, u = x * c + z * s, v = -x * s + z * c, au = u < 0 ? -u : u, av = v < 0 ? -v : v;
          const di = r - inn, dou = out - r, dv = av - w, du = au - w, b = Math.min(di, dou, dv, du);
          if (F && FA - fx < b) x = x < 0 ? -FA : FA; else if (b === di) { x *= inn / r; z *= inn / r; } else if (b === dou) { x *= out / r; z *= out / r; }
          else { let U = u, V = v; if (b === dv) V = v < 0 ? -w : w; else U = u < 0 ? -w : w; x = U * c - V * s; z = U * s + V * c; }
        }
      } else if (r2 > 1600) {
        for (const o of OBSTACLES) { const dx = x - o.x, dz = z - o.z, R = o.r + mo, q = dx * dx + dz * dz; if (q < R * R) { const l = Math.sqrt(q) || 1; x = o.x + (q ? dx / l : 1) * R; z = o.z + dz / l * R; } }
        for (const o of this.buildings) { const dx = x - o.x, dz = z - o.z, R = MAP.barracksRadius + mo * 0.6, q = dx * dx + dz * dz; if (q < R * R) { const l = Math.sqrt(q) || 1; x = o.x + (q ? dx / l : 1) * R; z = o.z + dz / l * R; } }
      }
    }
    p.x = x; p.z = z;
    r2 = x * x + z * z; const inn = MAP.discRadius - m; if (!BODEN.offen && r2 > 121 && r2 < inn * inn + 1e-6) ausBecken(p, c, s, m, inn);
  }
}
