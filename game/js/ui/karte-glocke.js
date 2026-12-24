// Kleine Karte für „The First King“: dunkles Grab unter den Brücken, zwölf Kerzen am Deckel als Schlagzähler, helle Punkte für die Gefallenen. Für beide Oberflächen.
import { MAP, TEAM_COLORS } from '../shared/map.js';
export const istGlocke = sim => !!sim?.glocke?.R.an;
/** Grab unter den Brücken; C = Bildmitte, K = Bildpunkte je Meter */
export function grab(g, C, K) {
  g.fillStyle = '#161722'; g.beginPath(); g.arc(C, C, MAP.canyonOuter * K, 0, 7); g.fill(); g.lineCap = 'round'; g.strokeStyle = '#6d675b'; g.lineWidth = 2.6 * K; // Rippen
  for (const s of [-1, 1]) for (const [z, b] of [[-4, 37], [3, 39], [10, 38], [18, 35]]) { g.beginPath(); g.moveTo(C + s * 12 * K, C + z * K); g.quadraticCurveTo(C + s * b * K, C + (z - 1) * K, C + s * b * K, C + (z + 9) * K); g.stroke(); }
  g.fillStyle = '#7c7567'; g.beginPath(); g.ellipse(C, C - 29 * K, 13 * K, 13 * K, 0, 0, 7); g.fill(); g.fillStyle = '#0c0d14'; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(C + s * 6.5 * K, C - 28 * K, 3.8 * K, 3.2 * K, s * -.3, 0, 7); g.fill(); }
  g.fillStyle = '#7f6a3f'; g.beginPath(); g.arc(C, C + 31 * K, 8.5 * K, 0, 7); g.fill(); g.lineCap = 'butt';
}
/** Deckel samt Kerzen über den Brückenarmen; ersetzt die runde Scheibe */
export function glocke(g, sim, C, K) {
  const G = sim.glocke, ct = sim.center?.team ?? -1, wach = G.phase === 'wach', n = G.phase === 'laeuten' ? Math.floor(G.R.laeuten - (G.schlag - sim.time) + 1e-4) : wach ? 12 : 0, w = sim.bridge?.angle || 0;
  g.save(); g.translate(C, C); g.fillStyle = wach ? '#a9bfdc' : '#6f727c'; g.beginPath(); g.arc(0, 0, MAP.discRadius * K, 0, 7); g.fill(); g.strokeStyle = ct >= 0 ? TEAM_COLORS[ct] : 'rgba(12,12,18,.85)'; g.lineWidth = ct >= 0 ? 5 : 2.5; g.stroke();
  g.fillStyle = '#d6f4ff'; for (const q of G.tote) { g.beginPath(); g.arc(q.x * K, q.z * K, 1.1 * K, 0, 7); g.fill(); }
  if (n) for (let i = 0; i < 12; i++) { const a = w - Math.PI / 4 + (Math.floor(i / 3) * Math.PI / 2) + (i % 3 - 1) * .29 - Math.PI / 2; g.fillStyle = i < n ? '#ffc861' : '#3a3530'; g.beginPath(); g.arc(Math.cos(a) * 18.5 * K, Math.sin(a) * 18.5 * K, 1.5 * K, 0, 7); g.fill(); }
  g.restore();
}
