// Karte „The Walking Mountain“: offener Bohlenboden auf dem Rücken eines riesigen Moschusochsen. Alle paar Minuten strauchelt er, der Rücken neigt sich zu einer Ecke,
// und alle, die darauf stehen, rutschen bergab. Regeln und Zahlen: match.ochse in data/browser_tuning.json. Ohne "an": true ändert sich am Spiel nichts.
// Rein und ohne Math.sin/cos/random, damit es im Online-Spiel auf allen Rechnern gleich läuft.
import { CORNERS } from '../shared/map.js';
// wahl: 'last' = zur Ecke, in deren Viertel die meisten stehen (das Gewicht zieht ihn um); 'mitte' = weg von dem Team, das die Mitte hält; 'reihe' = reihum
export const OCHSE = { an: false, start: 160, abstand: 160, warnung: 10, dauer: 10, zug: 4.5, held: 0.7, halt: 62, sanft: 18, bergauf: 0.5, wahl: 'mitte' };
const TICK = 1 / 20, W = Math.sqrt(0.5), weich = t => { t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t); };
export function createOchse(sim) {
  const R = { ...OCHSE, ...sim.M.ochse }; if (R.an) sim.bridge.enabled = false;
  return { R, phase: 'ruhe', fall: R.start, ecke: 0, reihe: R.an ? Math.floor(sim.rng.next() * 4) : 0, dx: W, dz: W, st: { mal: 0, je: [0, 0, 0, 0], weit: 0, n: 0 } };
}
/** Neigung zur Zeit t: 0 = eben, 1 = ganz gekippt. In der Warnung schwankt er schon ein wenig. Auch das Bild rechnet damit. */
export function neigung(O, t) {
  if (O.phase === 'ruhe') return 0; const s = t - O.fall;
  return s < 0 ? 0.12 * weich(1 + s / O.R.warnung) : weich(0.12 + s / 1.4) * weich((O.R.dauer - s) / 1.8);
}
function schwer(sim) { // Viertel mit den meisten Kämpfern, bei Gleichstand -1
  const n = [0, 0, 0, 0]; for (const u of sim.list) if (!u.dead && !u.fixed) for (let k = 0; k < 4; k++) if (u.x * CORNERS[k][0] > 0 && u.z * CORNERS[k][1] > 0) n[k] += u.kind === 'hero' ? 3 : 1;
  let k = -1, m = 0; for (let i = 0; i < 4; i++) if (n[i] > m) { m = n[i]; k = i; } else if (n[i] === m) k = -1; return k;
}
/** einmal je Takt, vor den Computergegnern */
export function ochseTakt(sim) {
  const O = sim.ochse, R = O.R; if (!R.an) return; const t = sim.time;
  if (sim.flut?.laeuft) { if (O.phase !== 'ruhe') { O.phase = 'ruhe'; O.fall = t + 30; sim.ev({ type: 'ochse', state: 'steht' }); } else O.fall += TICK; return; } // in der Flut schwimmt er
  if (O.phase === 'ruhe' && t >= O.fall - R.warnung) {
    let k = R.wahl === 'last' ? schwer(sim) : R.wahl === 'mitte' && sim.center.team >= 0 ? (sim.center.team + 2) % 4 : -1; if (k < 0) { k = O.reihe; O.reihe = (O.reihe + 1) % 4; }
    O.ecke = k; O.dx = CORNERS[k][0] * W; O.dz = CORNERS[k][1] * W; O.phase = 'warnung'; sim.ev({ type: 'ochse', state: 'warn', ecke: k, in: O.fall - t });
  }
  if (O.phase === 'warnung' && t >= O.fall) { O.phase = 'kippt'; O.st.mal++; O.st.je[O.ecke]++; sim.ev({ type: 'ochse', state: 'kippt', ecke: O.ecke }); }
  if (O.phase === 'kippt' && t >= O.fall + R.dauer) { O.phase = 'ruhe'; O.fall += R.abstand; sim.ev({ type: 'ochse', state: 'steht' }); }
}
/** nach den eigenen Schritten: alle rutschen bergab und kommen bergauf nur halb voran. Kurz vor der Ecke läuft das Rutschen aus, dort hält der Balkenrand. */
export function ochseRutscht(sim) {
  const O = sim.ochse, R = O.R; if (O.phase !== 'kippt') return; const a = neigung(O, sim.time) * TICK;
  for (const u of sim.list) {
    if (u.dead || u.fixed || u.dash || u.m.invul) continue; const s = u.x * O.dx + u.z * O.dz, v = u.vx * O.dx + u.vz * O.dz, f = weich((R.halt - s) / R.sanft) * (u.kind === 'hero' ? R.held : 1);
    let w = R.zug * f; if (v < 0) w += -v * R.bergauf * f; w *= a; u.x += O.dx * w; u.z += O.dz * w; O.st.weit += w; u.wpT = 0;
  }
}
