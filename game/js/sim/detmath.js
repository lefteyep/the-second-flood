// Deterministische Mathematik: nur + - * / und Math.sqrt/floor/abs (überall bitgleich). Keine Math.sin/cos/pow usw.
export const PI = 3.141592653589793, TAU = 6.283185307179586;
export function sin(a) {
  a -= Math.floor(a / TAU + 0.5) * TAU; // -PI..PI
  if (a > PI / 2) a = PI - a; else if (a < -PI / 2) a = -PI - a;
  const q = a * a;
  return a * (1 + q * (-1 / 6 + q * (1 / 120 + q * (-1 / 5040 + q * (1 / 362880 + q * (-1 / 39916800 + q / 6227020800))))));
}
export const cos = a => sin(a + PI / 2);
export function powInt(b, n) { let r = 1; for (let i = 0; i < n; i++) r *= b; return r; }
export function dist(ax, az, bx, bz) { const x = ax - bx, z = az - bz; return Math.sqrt(x * x + z * z); }
export const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
// mulberry32, Zustand in einem Objekt, damit er in den Hash eingeht
export function makeRng(seed) {
  const g = { s: seed >>> 0 };
  g.next = () => {
    g.s = (g.s + 0x6D2B79F5) >>> 0; let t = g.s;
    t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  return g;
}
