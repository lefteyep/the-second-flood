// Karte „The Howling Jaw“: offener Wüstenboden im Unterkiefer eines Riesenwolfs. Alle paar Minuten heult der Schädel, dann fahren die Fangzähne rund um die Quelle aus dem Sand.
// Wer innen steht, kommt nicht heraus, wer außen steht, nicht hinein; Pfeile und Zauber gehen darüber. Beute im Maul zählt mehrfach Gold, und das Team mit der meisten Beute geht danach mit Kraft und Tempo auf die Jagd. Zahlen: match.kiefer in data/browser_tuning.json.
// Ohne "an": true ändert sich am Spiel nichts. Rein und ohne Math.sin/cos/random, damit es im Online-Spiel auf allen Rechnern gleich läuft.
import { CORNERS } from '../shared/map.js';
export const KIEFER = { an: false, start: 150, abstand: 150, warnung: 8, dauer: 15, radius: 17, dicke: 1.3, beute: 2, mut: 0.3, jagd: 25, jagdSchaden: 1.25, jagdTempo: 1.15 };
/** Die Lücken im Kiefer sind Absicht: Standen die Backenzähne dicht (2,5 m Abstand), dauerten die Partien über eine Minute länger. Fest stehende Zähne [x, z, Radius, Art]: 0 Backenzahn, 1 Eckzahn, 2 Schneidezahn. Spiegelgleich nach Ost/West und Nord/Süd, also für alle vier Ecken gleich */
export const ZAEHNE = [];
for (const [x, z, r, art] of [[38.4, 0, 2.2, 0], [37.8, 11, 2.3, 0], [35.6, 21.6, 1.9, 0], [13.5, 45, 2.3, 1], [4.6, 48, 1.4, 2]])
  for (const a of [1, -1]) for (const b of z ? [1, -1] : [1]) ZAEHNE.push({ x: x * a, z: z * b, r, art });
const TICK = 1 / 20;
export function createKiefer(sim) {
  const R = { ...KIEFER, ...sim.M.kiefer }; if (R.an) sim.bridge.enabled = false;
  return { R, phase: 'ruhe', biss: R.start, auf: -999, mut: [true, true, true, true], fang: [0, 0, 0, 0], st: { bisse: 0, innen: 0, teams: 0, tote: 0, gold: [0, 0, 0, 0] } };
}
const drin = (K, u) => u.x * u.x + u.z * u.z < K.R.radius * K.R.radius;
const wert = u => u.kind === 'hero' ? 5 : (u.def?.Bounty ?? 20) / 20;
/** einmal je Takt, vor den Computergegnern */
export function kieferTakt(sim) {
  const K = sim.kiefer, R = K.R; if (!R.an) return; const t = sim.time;
  if (sim.flut?.laeuft) { if (K.phase !== 'ruhe') { K.phase = 'ruhe'; K.biss = t + R.abstand; sim.ev({ type: 'kiefer', state: 'auf' }); } else K.biss += TICK; return; }
  if (K.phase === 'ruhe' && t >= K.biss - R.warnung) {
    K.phase = 'warnung'; sim.ev({ type: 'kiefer', state: 'heulen', in: K.biss - t });
    const n = [0, 0, 0, 0]; for (const u of sim.list) if (!u.dead && !u.fixed && u.x * u.x + u.z * u.z < 900) n[u.team] += wert(u); // Computergegner: Wer hier deutlich schwächer ist als der Stärkste, lässt sich nicht einsperren
    const m = Math.max(n[0], n[1], n[2], n[3]); for (let i = 0; i < 4; i++) K.mut[i] = n[i] >= m * R.mut;
  }
  if (K.phase === 'warnung' && t >= K.biss) {
    K.phase = 'zu'; K.auf = t + R.dauer; K.fang = [0, 0, 0, 0]; K.st.bisse++; const da = [0, 0, 0, 0]; for (const u of sim.list) if (!u.dead) { u.maul = drin(K, u); if (u.maul) { K.st.innen++; da[u.team] = 1; } }
    K.st.teams += da[0] + da[1] + da[2] + da[3]; sim.ev({ type: 'kiefer', state: 'zu', dauer: R.dauer });
  }
  if (K.phase === 'zu' && t >= K.auf) { K.phase = 'ruhe'; K.biss += R.abstand; for (const u of sim.list) u.maul = undefined; const f = K.fang, m = Math.max(f[0], f[1], f[2], f[3]), team = m > 0 && f.indexOf(m) === f.lastIndexOf(m) ? f.indexOf(m) : -1;
    if (team >= 0 && R.jagd > 0) for (const u of sim.list) if (!u.dead && !u.fixed && u.team === team) sim.addBuff(u, 'jagd', R.jagd, { dmg: R.jagdSchaden, spd: R.jagdTempo }); // die beste Meute im Maul geht auf die Jagd
    sim.ev({ type: 'kiefer', state: 'auf', team }); }
}
/** Zwischen Nahkämpfer u und Ziel o stehen die Zähne */
export function getrennt(K, u, o) { return K.phase === 'zu' && u.melee && !u.dash && drin(K, u) !== drin(K, o); }
/** Goldfaktor für einen Gefallenen */
export function kieferBeute(sim, u, k) { const K = sim.kiefer; if (K.phase !== 'zu' || !drin(K, u)) return 1; K.st.tote++; K.st.gold[k.team]++; K.fang[k.team] += wert(u); return K.R.beute; }
const selbst = (sim, u) => u.kind === 'hero' ? !!sim.players[u.slot].ai : !u.order || !!sim.players[u.slot].ai; // Einheiten mit Befehl eines Menschen tun, was befohlen ist
/** statt think(): schwache Computerheere verlassen das Maul rechtzeitig. true = Einheit ist versorgt */
export function kieferEinheit(sim, u) {
  const K = sim.kiefer, R = K.R; if (K.phase !== 'warnung' || K.mut[u.team] || u.fixed || u.dash || !selbst(sim, u)) return false;
  const r = Math.sqrt(u.x * u.x + u.z * u.z), aus = R.radius + 4; if (r > aus) return false;
  const c = CORNERS[u.team], q = Math.sqrt(0.5); let x = u.x / (r || 1) + c[0] * q, z = u.z / (r || 1) + c[1] * q; const l = Math.sqrt(x * x + z * z); if (l < 0.3) { x = c[0] * q; z = c[1] * q; } else { x /= l; z /= l; }
  if (K.biss - sim.time > (aus - r) / Math.max(1, u.speed * u.m.spd) * 1.3 + 0.5 + 1.5 * ((u.id * 0.6180339887498949) % 1)) return false; // so lange kämpfen wie möglich
  u.target = 0; u.swing = -1; u.casting = null; u.rest = false; u.state = 'move'; sim.go(u, x * (aus + 2), z * (aus + 2), 1); return true;
}
/** nach think(): Wege führen um die geschlossenen Zähne herum; wer hinein will, wartet davor */
export function kieferWeg(sim, u) {
  const K = sim.kiefer, R = K.R; if (!u.want || u.fixed) return; const zu = K.phase === 'zu';
  if (!zu && !(K.phase === 'warnung' && !K.mut[u.team] && selbst(sim, u))) return;
  const r = Math.sqrt(u.x * u.x + u.z * u.z) || 1, nx = u.x / r, nz = u.z / r, k = u.wx * nx + u.wz * nz, gz = u.wgx * u.wgx + u.wgz * u.wgz < R.radius * R.radius;
  if (r > R.radius) { const d = r - R.radius; if (d > 6 || k >= 0) return;
    if (gz) { if (d < 2.6 + 2 * ((u.id * 0.6180339887498949) % 1)) { u.want = false; u.state = 'idle'; } return; }
    const s = -u.wgx * nz + u.wgz * nx >= 0 ? 1 : -1, a = d < 3 ? 0.35 : 0; let x = -nz * s + nx * a, z = nx * s + nz * a; const l = Math.sqrt(x * x + z * z); u.wx = x / l; u.wz = z / l; }
  else if (zu && !gz && R.radius - r < 3 && k > 0) { u.want = false; u.state = 'idle'; }
}
/** am Ende des Takts: niemand geht durch die Zähne. Sprünge und Teleports dürfen darüber */
export function kieferWand(sim, u) {
  const K = sim.kiefer, R = K.R; if (K.phase !== 'zu' || u.fixed) return;
  const a = u.x - u.px, b = u.z - u.pz; if (u.dash?.fly || u.maul === undefined || a * a + b * b > 9) { u.maul = u.dash?.fly ? undefined : drin(K, u); if (u.maul === undefined) return; }
  const r = Math.sqrt(u.x * u.x + u.z * u.z) || 1, g = u.maul ? R.radius - R.dicke - u.radius * 0.5 : R.radius + R.dicke + u.radius * 0.5; if (u.maul ? r <= g : r >= g) return; u.x *= g / r; u.z *= g / r;
}
