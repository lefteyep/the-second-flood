// Karte „The Wings of Falkenmark“: Das Feld liegt auf dem Rücken eines riesigen Stahlfalken. Alle paar Minuten breitet er die Schwingen über den Abgrund, dann führen im Westen und Osten
// zwei riesige Federflächen von der Mitte bis zum Rand; offen bleibt nur ein Spalt im Norden und Süden. Rückenwind macht dort schneller. Vor dem Ende rasseln die Federn, dann schlagen sie hoch und schleudern jeden herunter, der noch darauf steht.
// Zahlen: match.schwinge in data/browser_tuning.json. Ohne "an": true ändert sich am Spiel nichts. Rein und ohne Math.sin/cos/random, damit es im Online-Spiel auf allen Rechnern gleich läuft.
import { BODEN, FLUEGEL, MAP, aufFluegel, onArm } from '../shared/map.js';
export const SCHWINGE = { an: false, start: 90, abstand: 180, warnung: 6, dauer: 40, alarm: 7, wind: 1.2, schaden: 0.35, held: 0.25, flug: 0.9 };
const TICK = 1 / 20;
export function createSchwinge(sim) { const R = { ...SCHWINGE, ...sim.M.schwinge }; return { R, phase: 'ruhe', auf: R.start, zu: -999, st: { male: 0, drauf: 0, geworfen: 0, tote: 0, helden: 0 } }; }
/** Bodenzustand dieser Simulation einstellen (jeder Takt, weil mehrere Simulationen sich shared/map.js teilen) */
export function schwingeBoden(S) { BODEN.schwingen = S.R.an; BODEN.fluegel = S.phase === 'offen' || S.phase === 'schluss'; }
const frei = (sim, u, rand = 0) => aufFluegel(u.x, u.z, -rand) && !onArm(u.x, u.z, sim.bridge.c, sim.bridge.s, 0);
/** einmal je Takt, vor den Computergegnern */
export function schwingeTakt(sim) {
  const S = sim.schwinge, R = S.R; if (!R.an) return; const t = sim.time;
  if (sim.flut?.laeuft && S.phase === 'ruhe') { S.auf += TICK; return; }
  if (S.phase === 'ruhe' && t >= S.auf - R.warnung && sim.bridge.state === 'idle') { S.phase = 'warnung'; S.auf = Math.max(S.auf, t + R.warnung); sim.ev({ type: 'schwinge', state: 'ruf', in: S.auf - t }); }
  if (S.phase === 'warnung' && t >= S.auf) { S.phase = 'offen'; S.zu = t + R.dauer; S.st.male++; sim.ev({ type: 'schwinge', state: 'auf', dauer: R.dauer }); for (const u of sim.list) u.wpT = 0; }
  if (S.phase === 'offen' && t >= S.zu - R.alarm) { S.phase = 'schluss'; sim.ev({ type: 'schwinge', state: 'rasseln', in: S.zu - t }); for (const u of sim.list) u.wpT = 0; }
  if ((S.phase === 'offen' || S.phase === 'schluss') && sim.tickCount % 10 === 0) for (const u of sim.list) if (!u.dead && !u.fixed && frei(sim, u)) { S.st.drauf++; sim.addBuff(u, 'rueckenwind', 0.7, { spd: R.wind }, null, true); }
  if (S.phase !== 'schluss' || t < S.zu) return;
  S.phase = 'ruhe'; S.auf += R.abstand; sim.ev({ type: 'schwinge', state: 'schlag' });
  for (const u of sim.list) {
    if (u.dead || u.fixed || u.dash?.fly || !frei(sim, u, 0.3)) continue; const h = u.kind === 'hero', weg = u.maxHp * (h ? R.held : R.schaden);
    if (!u.m.invul) { if (u.hp <= weg) { S.st[h ? 'helden' : 'tote']++; sim.kill(u, null); if (sim.over) return; continue; } u.hp -= weg; } u.hitT = t; S.st.geworfen++;
    const r = Math.sqrt(u.x * u.x + u.z * u.z) || 1, aus = r > 30, g = aus ? MAP.canyonOuter + 4 : MAP.discRadius - 3, x = u.x * g / r, z = u.z * g / r, dx = x - u.x, dz = z - u.z, l = Math.sqrt(dx * dx + dz * dz) || 1;
    u.dash = { fly: true, vx: dx / R.flug, vz: dz / R.flug, left: R.flug, p: null, c: { dx: dx / l, dz: dz / l } }; u.swing = -1; u.casting = null; u.want = false; u.wpT = 0; sim.ev({ type: 'schwingeWurf', id: u.id });
  }
}
/** Zusatz zur Wegkarte: 0 ohne Flügel, 2 mit. Kurz vor dem Schluss plant niemand mehr darüber, wer darauf steht, findet noch herunter */
export function schwingeNetz(sim, u) { const S = sim.schwinge; return S.phase === 'offen' || S.phase === 'schluss' && frei(sim, u, 1) ? 2 : 0; }
const selbst = (sim, u) => u.kind === 'hero' ? !!sim.players[u.slot].ai : !u.order || !!sim.players[u.slot].ai; // Einheiten mit Befehl eines Menschen tun, was befohlen ist
/** statt think(): wer von selbst handelt, verlässt die Federn rechtzeitig. true = Einheit ist versorgt */
export function schwingeEinheit(sim, u) {
  const S = sim.schwinge, R = S.R; if (S.phase !== 'schluss' || u.fixed || u.dash || !frei(sim, u, 0.5) || !selbst(sim, u)) return false;
  const r = Math.sqrt(u.x * u.x + u.z * u.z) || 1, aus = r > 30, weit = aus ? MAP.canyonOuter + 1.5 - r : r - MAP.discRadius + 1.5;
  if (S.zu - sim.time > weit / Math.max(1, u.speed * u.m.spd) * 1.12 - 0.7 + 1.8 * ((u.id * 0.6180339887498949) % 1)) return false; // so lange kämpfen wie möglich
  const g = aus ? MAP.canyonOuter + 4 : MAP.discRadius - 4; u.target = 0; u.swing = -1; u.casting = null; u.rest = false; u.state = 'move'; sim.go(u, u.x * g / r, u.z * g / r, 1); return true;
}
/** nach think(): kurz vor dem Schluss tritt niemand mehr von selbst auf die Federn */
export function schwingeSperre(sim, u) {
  const S = sim.schwinge; if (!u.want || S.phase !== 'schluss' || u.fixed || !selbst(sim, u) || frei(sim, u)) return; const x = u.x + u.wx * 1.2, z = u.z + u.wz * 1.2;
  if (aufFluegel(x, z, 0) && !onArm(x, z, sim.bridge.c, sim.bridge.s, 0)) { u.want = false; u.state = 'idle'; }
}
