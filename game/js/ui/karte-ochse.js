// Kleine Karte für „The Walking Mountain“: Bohlendeck im Balkenrahmen, Seilring um die Mitte, beim Straucheln Pfeile bergab. Für beide Oberflächen.
import { TEAM_COLORS } from '../shared/map.js';
import { kartenbild } from './karte-bild.js';
export const istOchse = sim => !!sim?.ochse?.R.an;
/** Deckt Schlucht und Brücke zu; C = Bildmitte, K = Bildpunkte je Meter */
function deck(g, C, K) {
  g.save(); g.translate(C, C); const da = kartenbild(g, 'ochse', 80 * K); g.restore(); if (da) return;
  const R = 88 * K; g.fillStyle = '#4f3f2f'; g.fillRect(C - R, C - R, 2 * R, 2 * R); g.strokeStyle = 'rgba(24,17,11,.55)'; g.lineWidth = 1;
  g.beginPath(); for (let i = -4; i < 5; i++) { const q = C + (i * 18 + 9) * K; g.moveTo(q, C - R); g.lineTo(q, C + R); g.moveTo(C - R, q); g.lineTo(C + R, q); } g.stroke();
}
/** Deck, Seilring und Neigung */
export function ochse(g, sim, C, K) {
  deck(g, C, K); const O = sim.ochse, ct = sim.center?.team ?? -1, s = sim.time - O.fall; g.save(); g.translate(C, C);
  g.strokeStyle = ct >= 0 ? TEAM_COLORS[ct] : '#c2a26a'; g.lineWidth = ct >= 0 ? 5 : 3; g.beginPath(); g.arc(0, 0, 14 * K, 0, 7); g.stroke(); g.fillStyle = '#f0a13a'; g.beginPath(); g.arc(0, 0, 3 * K, 0, 7); g.fill();
  if (O.phase !== 'ruhe') { const kippt = O.phase === 'kippt', lauf = (s * (kippt ? 12 : 5) % 17 + 17) % 17; g.rotate(Math.atan2(O.dz, O.dx)); g.lineJoin = 'miter';
    for (const [farbe, b] of [['#0b1330', 9], [kippt ? '#ff7a2a' : '#ffb43c', 5]]) { g.strokeStyle = farbe; g.lineWidth = b; g.beginPath(); for (let i = -2; i < 3; i++) { const x = (i * 17 + lauf) * K, a = 7 * K; g.moveTo(x - a, -a * 1.5); g.lineTo(x, 0); g.lineTo(x - a, a * 1.5); } g.stroke(); } }
  g.restore();
}
