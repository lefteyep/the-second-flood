// Kleine Karte für „The Sleepless Stag“: heller Hof, Teiche, nachts dunkel mit zwei hellen Kreisen. Für beide Oberflächen.
import { MAP, TEAM_COLORS } from '../shared/map.js';
import { kartenbild } from './karte-bild.js';
export const istHirsch = sim => !!sim?.nacht?.R.an;
/** Deckt Schlucht und Brücke zu; C = Bildmitte, K = Bildpunkte je Meter */
export function hirsch(g, sim, C, K) {
  const N = sim.nacht, R = N.R, ct = sim.center?.team ?? -1, k = MAP.half * K, puls = .5 + .5 * Math.sin(performance.now() / 160), nacht = N.phase === 'nacht';
  g.save(); g.translate(C, C); g.fillStyle = nacht ? '#0b1420' : '#2b4650'; g.fillRect(-k, -k, 2 * k, 2 * k); g.beginPath(); g.rect(-k, -k, 2 * k, 2 * k); g.clip();
  g.fillStyle = nacht ? '#1a222e' : '#7f8583'; g.beginPath(); // Hof mit vier Buchten
  for (let i = 0; i < 4; i++) { const [c, s] = [[1, 0], [0, 1], [-1, 0], [0, -1]][i], P = (x, z) => [(x * c - z * s) * K, (x * s + z * c) * K]; if (!i) g.moveTo(...P(82, -82)); g.lineTo(...P(82, -36)); g.bezierCurveTo(...P(66, -34), ...P(60, -24), ...P(61, 0)); g.bezierCurveTo(...P(60, 24), ...P(66, 34), ...P(82, 36)); g.lineTo(...P(82, 82)); }
  g.closePath(); if (!kartenbild(g, 'hirsch', k)) g.fill(); else if (nacht) { g.fillStyle = 'rgba(8,13,26,.72)'; g.fillRect(-k, -k, 2 * k, 2 * k); } g.strokeStyle = nacht ? '#3c4a5c' : '#c6cbc6'; g.lineWidth = 3; g.stroke();
  if (N.phase !== 'tag') for (const s of [1, -1]) { const w = Math.PI * (N.winkel * .5 + Math.max(0, sim.time - N.beginn) / R.dauer), x = Math.cos(w) * R.bahn * K * s, z = Math.sin(w) * R.bahn * K * s; g.beginPath(); g.arc(x, z, R.mond * K, 0, 7); g.fillStyle = nacht ? 'rgba(190,212,255,.55)' : `rgba(220,232,255,${.15 + .25 * puls})`; g.fill(); g.strokeStyle = '#e8f0ff'; g.lineWidth = nacht ? 4 : 2; g.stroke(); }
  g.beginPath(); g.arc(0, 0, MAP.centerRadius * K, 0, 7); g.strokeStyle = ct >= 0 ? TEAM_COLORS[ct] : nacht ? '#5c6a80' : '#dfe4df'; g.lineWidth = ct >= 0 ? 5 : 2.5; g.stroke(); g.restore();
}
