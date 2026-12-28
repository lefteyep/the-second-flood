// Unveränderter Auszug aus footmen/wasser/bild.js (createKacheln, Stand 2 vom 24.12.2026): Wellen, Schaum und Tropfen für alles fließende Wasser.
// Sobald das neue Flutwasser im Spiel ist (render/flut/bild.js), diese Datei löschen und createKacheln von dort holen.
import * as THREE from 'three';

/** Kachelbilder: w = Wellen (Neigung x, Neigung z, Höhe), l = Schaum (Netz, Bläschen, Klumpen), t = Tropfenwolke */
export function createKacheln() {
  const n = 512; let z = 12345; const rnd = () => (z = (z * 16807) % 2147483647) / 2147483647;
  const tex = (d, w = n) => { const t = new THREE.DataTexture(d, w, w, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t; };
  // Wellen: viele Richtungen, spitze Kämme durch waagrechtes Schieben
  const m = 256, W = []; for (let i = 0; i < 54; i++) { const k = 2 + 34 * Math.pow(rnd(), 1.7), a = rnd() * 6.283, x = Math.round(k * Math.cos(a)), y = Math.round(k * Math.sin(a)), l = Math.hypot(x, y); if (l < 1) continue; W.push([x, y, l, 1 / Math.pow(l, 1.15), rnd() * 6.283]); }
  const h = new Float32Array(m * m); for (const [x, y, l, a, p] of W) for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) { const f = (x * i + y * j) / m * 6.28319 + p, s = Math.sin(f); h[j * m + i] += a * (1 - Math.abs(s) * 1.3 + .35 * s); }
  let lo = 1e9, hi = -1e9; for (const v of h) { lo = Math.min(lo, v); hi = Math.max(hi, v); } for (let i = 0; i < h.length; i++) h[i] = (h[i] - lo) / (hi - lo);
  const wd = new Uint8Array(m * m * 4), at = (i, j) => h[((j + m) % m) * m + (i + m) % m];
  for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) { const k = (j * m + i) * 4, c = v => Math.max(0, Math.min(255, 127.5 + v * 1100)); wd[k] = c(at(i + 1, j) - at(i - 1, j)); wd[k + 1] = c(at(i, j + 1) - at(i, j - 1)); wd[k + 2] = at(i, j) * 255; wd[k + 3] = 255; }
  // Rauschen und Zellen, kachelbar
  const gitter = (g, s) => { let y = s; const r = () => (y = (y * 48271) % 2147483647) / 2147483647; return Float32Array.from({ length: g * g * 2 }, r); };
  const rausch = (g, s) => { const G = gitter(g, s); return (x, y) => { x = (x % 1 + 1) % 1 * g; y = (y % 1 + 1) % 1 * g; const i = x | 0, j = y | 0, a = x - i, b = y - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b), q = (p, r) => G[((r % g) * g + p % g) * 2]; return (q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - v) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * v; }; };
  const zelle = (g, s) => { const G = gitter(g, s); return (x, y) => { x = (x % 1 + 1) % 1 * g; y = (y % 1 + 1) % 1 * g; const i = x | 0, j = y | 0; let a = 9, b = 9; for (let v = -1; v < 2; v++) for (let u = -1; u < 2; u++) { const k = (((j + v + g) % g) * g + (i + u + g) % g) * 2, d = Math.hypot(i + u + G[k] - x, j + v + G[k + 1] - y); if (d < a) { b = a; a = d; } else if (d < b) b = d; } return b - a; }; };
  const N1 = rausch(5, 11), N2 = rausch(11, 23), N3 = rausch(23, 37), N4 = rausch(47, 41), N5 = rausch(97, 43), fb = (x, y) => .42 * N1(x, y) + .27 * N2(x, y) + .16 * N3(x, y) + .1 * N4(x, y) + .05 * N5(x, y);
  const NZ = new Float32Array(n * n), KL = new Float32Array(n * n);
  const Z1 = zelle(9, 51), Z2 = zelle(21, 61), Z3 = zelle(48, 71), ld = new Uint8Array(n * n * 4), sm = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const x = i / n, y = j / n, wx = .11 * (N2(x, y) - .5) + .035 * (N3(x, y) - .5), wy = .11 * (N2(x + .37, y + .61) - .5) + .035 * (N3(x + .21, y + .83) - .5), f = fb(x + wx, y + wy);
    const a = 1 - sm(0, .34, Z1(x + wx, y + wy)), b = 1 - sm(0, .42, Z2(x + wx * .7, y + wy * .7)), c = 1 - sm(0, .5, Z3(x, y));
    const netz = Math.min(1, Math.max(a * .95, b * .72 * (.55 + .9 * f)) * (.62 + .75 * f) + .16 * c * f + .28 * sm(.5, .72, f)), k = (j * n + i) * 4;
    NZ[j * n + i] = netz; ld[k + 2] = (KL[j * n + i] = sm(.24, .76, f)) * 255;
  }
  // r Netz, b Klumpen, g und a Neigung der Schaumdecke (Klumpen und Netz zusammen)
  { const q = (i, j) => { const k = ((j + n) % n) * n + (i + n) % n; return KL[k] * 1.6 + NZ[k] * .55; }, c = v => Math.max(0, Math.min(255, 127.5 + v * 500)); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const k = j * n + i; ld[k * 4] = NZ[k] * 255; ld[k * 4 + 1] = c(q(i + 1, j) - q(i - 1, j)); ld[k * 4 + 3] = c(q(i, j + 1) - q(i, j - 1)); } }
  // Tropfenwolke: viele kleine Tropfen, dichter in der Mitte
  const tn = 128, td = new Uint8Array(tn * tn * 4), A = new Float32Array(tn * tn); for (let q = 0; q < 1100; q++) { const r = Math.pow(rnd(), .8) * .46, w = rnd() * 6.283, cx = (.5 + r * Math.cos(w)) * tn, cy = (.5 + r * Math.sin(w)) * tn, g = .45 + 1.9 * Math.pow(rnd(), 4), st = .35 + .65 * rnd(); for (let y = Math.max(0, cy - g * 2 | 0); y < Math.min(tn, cy + g * 2 + 1); y++) for (let x = Math.max(0, cx - g * 2 | 0); x < Math.min(tn, cx + g * 2 + 1); x++) { const d = Math.hypot(x - cx, y - cy) / g; A[y * tn + x] = Math.max(A[y * tn + x], st * Math.max(0, 1 - d * d * .8)); } }
  const N6 = rausch(9, 77); for (let j = 0; j < tn; j++) for (let i = 0; i < tn; i++) { const r = Math.hypot(i / tn - .5, j / tn - .5) * 2, k = (j * tn + i) * 4, d = Math.max(0, 1 - r); td[k] = td[k + 1] = td[k + 2] = 255; td[k + 3] = 255 * Math.min(1, A[j * tn + i] * Math.min(1, d * 3) + .15 * d * d * N6(i / tn, j / tn)); }
  const t = tex(td, tn); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; return { w: tex(wd, m), l: tex(ld), t };
}
