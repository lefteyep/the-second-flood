// Kleine Karte für „The Anvil of Noon“: Schlacke statt Wasser, Ambossform statt Scheibe, Gefahrenzone des Hammers. Für beide Oberflächen.
import { MAP, TEAM_COLORS } from '../shared/map.js';
export const istAmboss = sim => !!sim?.hammer?.R.an;
/** Schlackesee unter den Brücken; C = Bildmitte, K = Bildpunkte je Meter */
export function schlacke(g, C, K) {
  const w = g.createRadialGradient(C, C, 14 * K, C, C, MAP.canyonOuter * K); w.addColorStop(0, '#7a2508'); w.addColorStop(.55, '#a8380c'); w.addColorStop(1, '#3a1409'); g.fillStyle = w; g.beginPath(); g.arc(C, C, MAP.canyonOuter * K, 0, 7); g.fill();
}
/** Amboss samt Mitte über den Brückenarmen; ersetzt die runde Scheibe */
export function amboss(g, sim, C, K) {
  const H = sim.hammer, ct = sim.center?.team ?? -1, B = 16.5 * K, form = p => { g.beginPath(); p.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](x * K, y * K)); g.closePath(); g.fill(); g.stroke(); };
  g.save(); g.translate(C, C); g.rotate((sim.bridge?.angle || 0) - Math.PI / 4); g.lineWidth = 2.5; g.strokeStyle = 'rgba(12,10,9,.85)'; // 45 Grad = Arme in den Ecken, dann zeigt das Horn nach Westen
  g.fillStyle = '#4a4848'; form([[-16, -6.4], [-26, -4], [-33, 0], [-26, 4], [-16, 6.4]]); form([[16, -6.6], [25.5, -6.6], [25.5, 6.6], [16, 6.6]]);
  g.fillStyle = '#857f78'; g.fillRect(-B, -B, 2 * B, 2 * B); g.strokeStyle = ct >= 0 ? TEAM_COLORS[ct] : 'rgba(12,10,9,.85)'; g.lineWidth = ct >= 0 ? 5 : 2.5; g.strokeRect(-B, -B, 2 * B, 2 * B);
  g.fillStyle = H.phase === 'glut' ? '#ffc46a' : H.phase === 'heiss' ? '#ff7a2a' : '#c9c2b8'; g.fillRect(-2.6 * K, -2.6 * K, 5.2 * K, 5.2 * K); g.restore();
  if (H.phase === 'warnung') { const k = Math.max(0, Math.min(1, 1 - (H.schlag - sim.time) / H.R.warnung)), acht = r => { g.beginPath(); for (let i = 0; i < 8; i++) { const a = (i + .5) * Math.PI / 4, q = r * K / Math.cos(Math.PI / 8); g[i ? 'lineTo' : 'moveTo'](C + Math.cos(a) * q, C + Math.sin(a) * q); } g.closePath(); };
    g.fillStyle = 'rgba(8,6,6,.72)'; acht(3 + 9.4 * k); g.fill(); g.strokeStyle = '#ff7a2a'; g.lineWidth = 4; acht(12.4); g.stroke(); }
}
