// Karte „Amboss“: alle paar Minuten fällt der Hammer auf die Mitte. Regeln und Zahlen: match.hammer in data/browser_tuning.json.
// Ohne den Eintrag "an": true ändert sich am Spiel nichts. Rein und ohne Math.sin/cos, damit es im Online-Spiel auf allen Rechnern gleich läuft.
import { CORNERS } from '../shared/map.js';
export const HAMMER = { an: false, start: 180, abstand: 180, nachDrehung: 14, warnung: 12, radius: 13, held: 0.6, glut: 3, glutDauer: 40, bonus: 1.5, bonusDauer: 40, vorsicht: -0.6 };
export function createHammer(sim) {
  const R = { ...HAMMER, ...sim.M.hammer }; if (R.an) drehung(sim, R.start + R.nachDrehung);
  return { R, phase: 'ruhe', schlag: R.start, st: { schlaege: 0, tote: 0, helden: 0, glut: [0, 0, 0, 0] } };
}
// Der Schlag lockert die Ketten, danach schwenkt der Amboss mit seinen Brücken eine Stellung weiter (gewöhnliche Drehung samt Warnung)
function drehung(sim, t) { sim.bridge.nextAt = t; sim.bridge.warnAt = t - Math.min(sim.M.bridge.warning, 10); }
/** einmal je Takt, vor den Computergegnern */
export function hammerTakt(sim) {
  const H = sim.hammer, R = H.R; if (!R.an) return; if (sim.flut?.laeuft) { H.schlag += 1 / 20; return; } const t = sim.time, rest = H.schlag - t;
  if (sim.bridge.state !== 'idle' && H.phase !== 'warnung') { if (rest < R.warnung) H.schlag += 1 / 20; }
  else if (H.phase !== 'warnung' && rest <= R.warnung) { H.phase = 'warnung'; sim.ev({ type: 'hammer', state: 'warn', in: rest }); }
  if (H.phase === 'warnung' && rest <= 0) {
    H.phase = 'heiss'; H.fiel = t; H.schlag = t + R.abstand; H.st.schlaege++; sim.ev({ type: 'hammer', state: 'schlag' });
    for (const u of sim.list) { if (u.dead || u.fixed || u.dash?.fly || u.x * u.x + u.z * u.z >= R.radius * R.radius) continue;
      const weg = u.kind === 'hero' ? u.maxHp * R.held : 1e9; if (u.hp > weg) { u.hp -= weg; u.hitT = t; sim.ev({ type: 'hammerTreffer', id: u.id }); } else { H.st[u.kind === 'hero' ? 'helden' : 'tote']++; sim.kill(u, null); } if (sim.over) return; }
    sim.center.team = -1; drehung(sim, t + R.nachDrehung);
  }
  if (H.phase === 'heiss' && t >= H.fiel + R.glut) { H.phase = 'glut'; sim.center.team = -1; sim.ev({ type: 'hammer', state: 'glut' }); }
  else if (H.phase === 'glut') { const k = sim.center.team;
    if (k >= 0) { H.phase = 'ruhe'; H.st.glut[k]++; sim.ev({ type: 'hammer', state: 'sterneisen', team: k }); for (const u of sim.list) if (!u.dead && !u.fixed && u.team === k && u.x * u.x + u.z * u.z < 400) sim.addBuff(u, 'sterneisen', R.bonusDauer, { dmg: R.bonus }, null, true); }
    else if (t > H.fiel + R.glutDauer) { H.phase = 'ruhe'; sim.ev({ type: 'hammer', state: 'kalt' }); } }
}
const selbst = (sim, u) => u.kind === 'hero' ? !!sim.players[u.slot].ai : !u.order || !!sim.players[u.slot].ai; // Einheiten mit Befehl eines Menschen bleiben, wo sie sind
/** statt think(): wer von selbst handelt, verlässt rechtzeitig den Schatten. true = Einheit ist versorgt */
export function hammerEinheit(sim, u) {
  const H = sim.hammer, R = H.R; if (!R.an || H.phase !== 'warnung' || u.fixed || u.dash || !selbst(sim, u)) return false;
  const r = Math.sqrt(u.x * u.x + u.z * u.z); if (r > R.radius + 0.8) return false;
  const [a, b] = CORNERS[u.team], { c, s } = sim.bridge; let nx = c, nz = s, best = -9; // der Arm, der am ehesten nach Hause und vom Fleck weg führt
  for (const [x, z] of [[c, s], [-s, c], [-c, -s], [s, -c]]) { const w = (x * a + z * b) + (x * u.x + z * u.z) / R.radius; if (w > best + 1e-9) { best = w; nx = x; nz = z; } }
  const tempo = Math.max(1, u.speed * u.m.spd), gx = nx * 21, gz = nz * 21, dx = gx - u.x, dz = gz - u.z, weit = Math.sqrt(dx * dx + dz * dz) - (21 - R.radius) + 1;
  if (H.schlag - sim.time > weit / tempo * 1.25 + R.vorsicht + 1.5 * ((u.id * 0.6180339887498949) % 1)) return false; // so lange kämpfen wie möglich
  u.target = 0; u.swing = -1; u.casting = null; u.rest = false; u.state = 'move'; sim.go(u, gx - 3 * u.lane * nz, gz + 3 * u.lane * nx, 1); return true;
}
/** hält Einheiten auf, die von selbst in den Schatten laufen würden */
export function hammerSperre(sim, u) {
  const H = sim.hammer, R = H.R; if (!u.want || H.phase !== 'warnung' || H.schlag - sim.time > 7 || !selbst(sim, u)) return;
  const r2 = u.x * u.x + u.z * u.z, g = R.radius + 0.8; if (r2 > g * g && r2 < (g + 3) * (g + 3) && u.wx * u.x + u.wz * u.z < 0) { u.want = false; u.state = 'idle'; }
}
