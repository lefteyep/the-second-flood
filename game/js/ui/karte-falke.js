// Kleine Karte für „The Wings of Falkenmark“: Wolken in der Schlucht, die Schwingen im Westen und Osten (gefaltet, Ruf, offen, Alarm). Für beide Oberflächen, vor den Brücken gezeichnet.
import { FLUEGEL } from '../shared/map.js';
export const istFalke = sim => !!sim?.schwinge?.R.an;
/** C = Bildmitte, K = Bildpunkte je Meter */
export function falke(g, sim, C, K) {
  const S = sim.schwinge, R = S.R, r = 45 * K, offen = S.phase === 'offen' || S.phase === 'schluss', warn = S.phase === 'warnung' ? Math.min(1, 1 - (S.auf - sim.time) / R.warnung) : 0, alarm = S.phase === 'schluss';
  g.save(); g.translate(C, C); g.beginPath(); g.arc(0, 0, r, 0, 7); g.fillStyle = '#5d6480'; g.fill(); g.clip();
  for (const s of [-1, 1]) { g.save(); g.scale(s, 1); g.beginPath(); g.rect(FLUEGEL.ab * K, -r, offen ? r : 9 * K, 2 * r); g.clip(); // Federn als schräge, gleichlaufende Streifen
    g.fillStyle = alarm ? '#d9852c' : offen ? '#aab4c4' : '#39425a'; g.fillRect(0, -r, r, 2 * r); g.strokeStyle = alarm ? '#5a2c08' : offen ? '#4b566e' : '#1f2639'; g.lineWidth = Math.max(1, .7 * K); for (let i = -16; i < 16; i++) { g.beginPath(); g.moveTo(0, i * 6.5 * K); g.lineTo(r, (i * 6.5 + 60) * K); g.stroke(); } g.restore();
    if (warn > 0) { const x = FLUEGEL.ab * K, b = (45 - FLUEGEL.ab) * K * warn; g.fillStyle = 'rgba(255,210,60,.75)'; g.fillRect(s > 0 ? x : -x - b, -r, b, 2 * r); } }
  g.fillStyle = '#2d3448'; g.beginPath(); g.ellipse(0, -29 * K, 7 * K, 10 * K, 0, 0, 7); g.fill(); g.fillStyle = '#ffb52e'; for (const s of [-1, 1]) { g.beginPath(); g.arc(s * 5 * K, -26 * K, 1.9 * K, 0, 7); g.fill(); }
  g.restore();
}
