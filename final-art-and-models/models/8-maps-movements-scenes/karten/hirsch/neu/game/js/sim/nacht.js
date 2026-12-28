// Karte „Hirsch“ (The Sleepless Stag): offener Hof. Alle paar Minuten schließt der große Hirsch die Augen und es wird Nacht.
// Im Dunkeln sieht ein Team einen Gegner nur, wenn eine eigene Einheit nah genug steht. Zwei Kegel Mondlicht wandern über den Hof: Wer darin steht,
// ist für alle zu sehen und wird aus größerer Entfernung getroffen. Zauber auf eine Fläche treffen auch Ungesehene. Kasernen sieht man immer.
// Regeln und Zahlen: match.nacht in data/browser_tuning.json. Ohne den Eintrag "an": true ändert sich am Spiel nichts. Rein, für das Online-Spiel auf allen Rechnern gleich.
import { sin, cos, PI } from './detmath.js';
export const NACHT = { an: false, start: 170, abstand: 170, warnung: 10, dauer: 20, sicht: 8, kaserne: 12, mond: 11.5, bahn: 27, hell: 1.5 };
export function createNacht(sim) {
  const R = { ...NACHT, ...sim.M.nacht }; if (R.an) sim.bridge.enabled = false;
  return { R, phase: 'tag', beginn: R.start, winkel: R.an ? Math.floor(sim.rng.next() * 4) : 0, kegel: [{ x: 1e4, z: 1e4 }, { x: 1e4, z: 1e4 }], st: { naechte: 0, tote: 0 } };
}
/** Stellt die beiden Kegel für den Zeitpunkt t. Sie liegen sich gegenüber und laufen in einer Nacht eine halbe Runde; der Beginn rückt jede Nacht eine Vierteldrehung weiter. */
export function kegelAn(N, t) {
  const a = PI * (N.winkel * 0.5 + (t - N.beginn) / N.R.dauer), x = cos(a) * N.R.bahn, z = sin(a) * N.R.bahn; N.kegel[0].x = x; N.kegel[0].z = z; N.kegel[1].x = -x; N.kegel[1].z = -z; return N.kegel;
}
export const imLicht = (N, x, z) => { if (N.phase !== 'nacht') return false; const r = N.R.mond * N.R.mond; for (const k of N.kegel) if ((x - k.x) * (x - k.x) + (z - k.z) * (z - k.z) < r) return true; return false; };
const hellWerden = sim => { for (const k of sim.nacht.kegel) k.x = k.z = 1e4; for (const u of sim.list) { u.gesehen = 15; u.licht = false; } }; // auch die Anzeige liest u.gesehen (ui/sicht.js)
/** einmal je Takt, nachdem das Suchgitter steht und bevor jemand denkt */
export function nachtTakt(sim) {
  const N = sim.nacht, R = N.R; if (!R.an) return; const t = sim.time;
  if (sim.flut?.laeuft) { if (N.phase !== 'tag') { N.phase = 'tag'; hellWerden(sim); sim.ev({ type: 'nacht', state: 'ende' }); } N.beginn = Math.max(N.beginn, t + 30); return; } // die große Flut geht vor
  if (N.phase === 'tag' && t >= N.beginn - R.warnung) { N.phase = 'daemmerung'; sim.ev({ type: 'nacht', state: 'warn', in: N.beginn - t }); }
  if (N.phase === 'daemmerung' && t >= N.beginn) { sim.brain.merken?.(); N.phase = 'nacht'; N.st.naechte++; sim.ev({ type: 'nacht', state: 'nacht' }); }
  if (N.phase !== 'nacht') return;
  if (t >= N.beginn + R.dauer) { N.phase = 'tag'; N.beginn += R.abstand; N.winkel = (N.winkel + 1) % 4; hellWerden(sim); sim.ev({ type: 'nacht', state: 'ende' }); return; }
  kegelAn(N, t); if (sim.tickCount % 4 && t - N.beginn > 0.04) return;
  for (const u of sim.list) { u.licht = imLicht(N, u.x, u.z); u.gesehen = u.licht ? 15 : 1 << u.team; }
  for (const u of sim.list) if (!u.dead) for (const o of sim.query(u.x, u.z, R.sicht)) o.gesehen |= 1 << u.team;
  for (const b of sim.barracks) if (b.alive) for (const o of sim.query(b.x, b.z, R.kaserne)) o.gesehen |= 1 << b.team;
}
/** Verbirgt die Nacht die Einheit u vor diesem Team? */
export const imDunkeln = (N, u, team) => N.phase === 'nacht' && u.team !== team && !(u.gesehen & 1 << team);
