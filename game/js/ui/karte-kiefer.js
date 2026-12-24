// Kleine Karte für „The Howling Jaw“: Sand, Kieferknochen, feste Zähne, Quelle und der Ring der Fangzähne mit Warnung. Für beide Oberflächen.
import { TEAM_COLORS } from '../shared/map.js';
import { ZAEHNE } from '../sim/kiefer.js';
export const istKiefer = sim => !!sim?.kiefer?.R.an;
const BOGEN = [[36, -80], [38.4, -40], [38.5, 0], [37, 15], [33, 28], [22, 40], [12.5, 45.3], [0, 48.4]];
/** Boden: C = Bildmitte, K = Bildpunkte je Meter */
export function wueste(g, C, K) {
  g.fillStyle = '#a77a41'; g.fillRect(0, 0, C * 2, C * 2); g.lineCap = g.lineJoin = 'round'; g.strokeStyle = '#d9c39a'; g.lineWidth = 8.4 * K;
  g.beginPath(); BOGEN.forEach(([x, z], i) => g[i ? 'lineTo' : 'moveTo'](C + x * K, C + z * K)); [...BOGEN].reverse().forEach(([x, z]) => g.lineTo(C - x * K, C + z * K)); g.stroke();
  g.fillStyle = '#fff4d8'; g.strokeStyle = '#5b3d1e'; g.lineWidth = Math.max(1, .5 * K); for (const q of ZAEHNE) { g.beginPath(); g.arc(C + q.x * K, C + q.z * K, q.r * 1.15 * K, 0, 7); g.fill(); g.stroke(); }
  g.fillStyle = '#3f8f8a'; g.beginPath(); g.arc(C, C, 3.6 * K, 0, 7); g.fill(); g.lineCap = 'butt';
}
/** Fangring: in der Warnung schließt er sich, geschlossen stehen die Zähne */
export function kiefer(g, sim, C, K) {
  const Z = sim.kiefer, R = Z.R, ct = sim.center?.team ?? -1, r = R.radius * K; g.save(); g.beginPath(); g.arc(C, C, 49 * K, 0, 7); g.clip(); wueste(g, C, K); g.restore(); // die Brücken sind schon gezeichnet, hier gibt es keine
  g.save(); g.translate(C, C);
  g.strokeStyle = ct >= 0 ? TEAM_COLORS[ct] : 'rgba(70,42,18,.75)'; g.lineWidth = ct >= 0 ? 4 : 2; g.beginPath(); g.arc(0, 0, r, 0, 7); g.stroke();
  if (Z.phase === 'warnung') { const k = Math.min(1, 1 - (Z.biss - sim.time) / R.warnung) * Math.PI; g.strokeStyle = '#ffd23c'; g.lineWidth = 5; g.beginPath(); g.arc(0, 0, r, -Math.PI / 2 - k, -Math.PI / 2 + k); g.stroke(); }
  if (Z.phase === 'zu') { g.fillStyle = '#fff4d8'; g.strokeStyle = '#3a2410'; g.lineWidth = 1; for (let i = 0; i < 16; i++) { const w = i / 16 * 2 * Math.PI, c = Math.cos(w), s = Math.sin(w), d = 2.1 * K; g.beginPath(); g.moveTo(c * r - s * d, s * r + c * d); g.lineTo(c * r + s * d, s * r - c * d); g.lineTo(c * (r - 5 * K), s * (r - 5 * K)); g.closePath(); g.fill(); g.stroke(); } }
  g.restore();
}
