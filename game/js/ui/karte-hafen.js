// Kleine Karte für „The Harbour of the Tide King“: offener Hafenboden, Mauer, Meer, Bahn des Stroms. Für beide Oberflächen.
import { MAP, TEAM_COLORS } from '../shared/map.js';
import { RICHTUNG } from '../sim/hafen.js';
import { kartenbild } from './karte-bild.js';
export const istHafen = sim => !!sim?.hafen?.R.an;
/** Deckt Schlucht und Brücke zu; C = Bildmitte, K = Bildpunkte je Meter */
export function hafen(g, sim, C, K) {
  const H = sim.hafen, R = H.R, ct = sim.center?.team ?? -1, k = MAP.half * K, puls = .5 + .5 * Math.sin(performance.now() / 160);
  g.save(); g.translate(C, C); g.fillStyle = '#123b44'; g.fillRect(-k, -k, 2 * k, 2 * k); g.beginPath(); g.roundRect(-k * .955, -k * .955, k * 1.91, k * 1.91, k * .2); if (!kartenbild(g, 'hafen', k)) { g.fillStyle = '#6d716e'; g.fill(); } g.strokeStyle = '#b9b7ae'; g.lineWidth = 5; g.stroke(); g.save(); g.clip();
  // Bahn: in der Warnung leuchtet sie mit Pfeilen in Fließrichtung, danach läuft das Wasser vom Tor aus durch
  if (H.phase !== 'ruhe') { const seit = sim.time - H.bruch, strom = H.phase === 'strom', B = R.breite * K, b = strom ? Math.max(-86, -80 + (seit - R.dauer) * R.front) : -86, e = strom ? Math.min(86, -80 + seit * R.front) : 86; g.save(); g.rotate(Math.atan2(H.dz, H.dx));
    if (!strom || e < 86) { g.fillStyle = `rgba(60,225,240,${strom ? .3 : .22 + .22 * puls})`; g.fillRect(-90 * K, -B, 180 * K, 2 * B); g.strokeStyle = '#7ff2ff'; g.lineWidth = 3; g.beginPath(); for (const s of [-B, B]) { g.moveTo(-90 * K, s); g.lineTo(90 * K, s); } g.stroke(); g.lineWidth = 5; g.beginPath(); for (let i = -2; i <= 2; i++) { const x = (i * 28 + 4) * K; g.moveTo(x - 4 * K, -4.5 * K); g.lineTo(x, 0); g.lineTo(x - 4 * K, 4.5 * K); } g.stroke(); }
    if (strom && e > b) { g.fillStyle = '#1c8f9c'; g.fillRect(b * K, -B, (e - b) * K, 2 * B); g.fillStyle = '#e6f6f4'; if (e < 86) g.fillRect(e * K - 6, -B, 9, 2 * B); } g.restore(); }
  g.restore(); g.beginPath(); g.arc(0, 0, MAP.centerRadius * K, 0, 7); g.fillStyle = 'rgba(28,66,72,.55)'; g.fill(); g.strokeStyle = ct >= 0 ? TEAM_COLORS[ct] : '#a89a6c'; g.lineWidth = ct >= 0 ? 5 : 2.5; g.stroke(); g.beginPath(); g.arc(0, 0, 3.2 * K, 0, 7); g.fillStyle = '#ece6ea'; g.fill();
  if (H.phase !== 'ruhe') { const [x, z] = RICHTUNG[H.quelle], q = 76 * K; g.beginPath(); g.arc(-x * q, -z * q, 11 + 4 * puls, 0, 7); g.fillStyle = '#ff7350'; g.fill(); g.strokeStyle = '#2a0d08'; g.lineWidth = 3; g.stroke(); } // hier bricht die Mauer
  g.restore();
}
