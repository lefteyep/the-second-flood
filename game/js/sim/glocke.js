// Karte „The First King“: alle paar Minuten schlägt die Mitternachtsglocke zwölfmal. Mit dem zwölften Schlag öffnet der König die Augen, und die auf dem Deckel
// Gefallenen stehen für das Team auf, das dann die meisten Kämpfer in der Mitte hat. Zahlen: match.glocke in data/browser_tuning.json. Ohne "an": true ändert sich am Spiel nichts.
// Rein und ohne Math.sin/cos/random, damit es im Online-Spiel auf allen Rechnern gleich läuft.
import { MAP } from '../shared/map.js';
export const GLOCKE = { an: false, start: 180, abstand: 180, laeuten: 12, nachDrehung: 10, hoechstens: 12, dauer: 30, leben: 0.6, radius: 20 };
export function createGlocke(sim) {
  const R = { ...GLOCKE, ...sim.M.glocke }; if (R.an) drehung(sim, R.start + R.nachDrehung);
  return { R, phase: 'ruhe', schlag: R.start, fiel: -999, team: -1, tote: [], st: { schlaege: 0, leer: 0, auf: [0, 0, 0, 0] } };
}
// Nach dem zwölften Schlag schwenkt der Deckel an seinen Ketten eine Stellung weiter (gewöhnliche Drehung samt Warnung)
function drehung(sim, t) { sim.bridge.nextAt = t; sim.bridge.warnAt = t - Math.min(sim.M.bridge.warning, 10); }
/** Team mit den meisten Kämpfern in der Mitte, -1 bei zu wenigen oder Gleichstand */
export function meiste(sim) {
  const n = [0, 0, 0, 0], C = MAP.centerRadius * MAP.centerRadius; for (const u of sim.list) if (!u.dead && !u.fixed && u.x * u.x + u.z * u.z <= C) n[u.team]++;
  let k = -1, m = sim.M.centerHoldMinUnits - 1, gleich = false; for (let i = 0; i < 4; i++) if (n[i] > m) { m = n[i]; k = i; gleich = false; } else if (n[i] === m && k >= 0) gleich = true; return gleich ? -1 : k;
}
/** merkt sich, wer seit dem letzten Läuten auf dem Deckel gefallen ist (Aufruf in kill, nur Soldaten ohne Belagerungsgerät) */
export function glockeTod(sim, u) {
  const G = sim.glocke, R = G.R; if (!R.an || u.x * u.x + u.z * u.z > R.radius * R.radius) return;
  G.tote.push({ type: u.type, x: u.x, z: u.z }); if (G.tote.length > R.hoechstens) G.tote.shift();
}
/** einmal je Takt, nach der Brücke und vor den Computergegnern */
export function glockeTakt(sim) {
  const G = sim.glocke, R = G.R; if (!R.an) return; if (sim.flut?.laeuft) { G.schlag += 1 / 20; G.phase = 'ruhe'; G.tote.length = 0; return; }
  const t = sim.time, rest = G.schlag - t;
  if (G.phase !== 'laeuten') { if (sim.bridge.state !== 'idle' && rest < R.laeuten) G.schlag += 1 / 20; else if (rest <= R.laeuten) { G.phase = 'laeuten'; sim.ev({ type: 'glocke', state: 'laeuten', in: rest }); } }
  if (G.phase === 'laeuten' && rest <= 0) {
    const k = meiste(sim), ids = []; G.fiel = t; G.schlag = t + R.abstand; G.team = k; G.st.schlaege++;
    if (k >= 0) { G.phase = 'wach'; const P = sim.players.filter(p => p && p.team === k && p.alive); let i = 0;
      for (const q of G.tote) { const p = P[i++ % P.length], u = sim.addRaised({ slot: p.slot, id: 0, team: k }, q.type, q.x, q.z, R.dauer, R.leben); ids.push(u.id); } G.st.auf[k] += ids.length; G.tote.length = 0; }
    else { G.phase = 'ruhe'; G.st.leer++; } // die Mitte ist leer oder es steht unentschieden: die Augen bleiben zu, die Toten warten auf das nächste Läuten
    sim.ev({ type: 'glocke', state: k >= 0 ? 'blick' : 'zu', team: k, ids }); drehung(sim, t + R.nachDrehung);
  }
  if (G.phase === 'wach' && t >= G.fiel + R.dauer) { G.phase = 'ruhe'; sim.ev({ type: 'glocke', state: 'ende' }); }
}
/** die Gefallenen liegen auf dem Deckel und drehen sich mit */
export function glockeDreht(sim, rot, auf) { for (const q of sim.glocke.tote) if (auf(q.x, q.z)) rot(q); }
