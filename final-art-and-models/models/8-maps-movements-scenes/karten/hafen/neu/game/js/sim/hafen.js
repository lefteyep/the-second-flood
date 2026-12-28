// Karte „Hafen“ (The Harbour of the Tide King): offener Boden ohne Schlucht. Alle paar Minuten reißt der Krebs die Seemauer neben einer Ecke auf,
// ein Strom schießt quer über das Feld bis neben die Ecke gegenüber und nimmt alle mit. Regeln und Zahlen: match.hafen in data/browser_tuning.json.
// Ohne den Eintrag "an": true ändert sich am Spiel nichts. Rein und ohne Math.sin/cos, damit es im Online-Spiel auf allen Rechnern gleich läuft.
export const HAFEN = { an: false, start: 150, abstand: 140, warnung: 10, dauer: 12, breite: 9, front: 34, zug: 16, steuern: 4, perle: true, mitfahrt: 35 };
const TICK = 1 / 20, L = 80; // L = halbe Länge des Stroms
/** Fließrichtung für das Leck neben Ecke t; vier gleiche Lagen, je 90 Grad gedreht. 12/13 und 5/13: der Strom läuft durch die Mitte, aber an allen Kasernen vorbei */
export const RICHTUNG = [[12 / 13, 5 / 13], [-5 / 13, 12 / 13], [-12 / 13, -5 / 13], [5 / 13, -12 / 13]];
export function createHafen(sim) {
  const R = { ...HAFEN, ...sim.M.hafen }; if (R.an) sim.bridge.enabled = false;
  return { R, phase: 'ruhe', bruch: R.start, quelle: 0, reihe: R.an ? Math.floor(sim.rng.next() * 4) : 0, dx: 1, dz: 0, kopf: -1e3, ende: -1e3, st: { stroeme: 0, mit: 0, weit: 0, tote: 0 } };
}
/** einmal je Takt, vor den Computergegnern */
export function hafenTakt(sim) {
  const H = sim.hafen, R = H.R; if (!R.an) return; const t = sim.time;
  if (sim.flut?.laeuft) { H.bruch += H.phase === 'strom' ? 0 : TICK; if (H.phase === 'warnung') { H.phase = 'ruhe'; H.bruch = t + 30; sim.ev({ type: 'strom', state: 'zu' }); } }
  else if (H.phase === 'ruhe' && t >= H.bruch - R.warnung) {
    const k = R.perle ? sim.center.team : -1; H.quelle = k >= 0 ? k : H.reihe; if (k < 0) H.reihe = (H.reihe + 1) % 4; // wer die Perle hält, dem öffnet der Krebs das Tor; sonst reihum
    [H.dx, H.dz] = RICHTUNG[H.quelle]; H.phase = 'warnung'; sim.ev({ type: 'strom', state: 'warn', quelle: H.quelle, in: H.bruch - t });
  }
  if (H.phase === 'warnung' && t >= H.bruch) { H.phase = 'strom'; H.st.stroeme++; sim.ev({ type: 'strom', state: 'bruch', quelle: H.quelle }); }
  if (H.phase !== 'strom') return;
  H.kopf = -L + (t - H.bruch) * R.front; H.ende = -L + (t - H.bruch - R.dauer) * R.front;
  if (H.ende > L) { H.phase = 'ruhe'; H.bruch += R.abstand; H.kopf = H.ende = -1e3; sim.ev({ type: 'strom', state: 'zu' }); }
}
const selbst = (sim, u) => u.kind === 'hero' ? !!sim.players[u.slot].ai : !u.order || !!sim.players[u.slot].ai; // Einheiten mit Befehl eines Menschen bleiben, wo sie sind
const will = (H, u) => (u.wgx - u.x) * H.dx + (u.wgz - u.z) * H.dz > H.R.mitfahrt; // das eigene Ziel liegt weit stromab: mitfahren lohnt sich
/** Steht hier gerade Wasser? */
export function imStrom(H, x, z) { if (H.phase !== 'strom') return false; const s = x * H.dx + z * H.dz, q = -x * H.dz + z * H.dx; return s < H.kopf && s > H.ende && q < H.R.breite && q > -H.R.breite; }
/** statt think(). true = Einheit ist versorgt */
export function hafenEinheit(sim, u) {
  const H = sim.hafen, R = H.R; if (!R.an) return false; if (H.phase === 'ruhe' || u.fixed || u.dash) { u.treibt = false; return false; }
  const s = u.x * H.dx + u.z * H.dz, q = -u.x * H.dz + u.z * H.dx, aq = q < 0 ? -q : q, seite = q > 0 ? 1 : q < 0 ? -1 : u.id & 1 ? 1 : -1;
  if (imStrom(H, u.x, u.z) && s < 72) {
    if (!u.treibt) { u.treibt = true; H.st.mit++; } H.st.weit += R.zug * TICK; u.want = false; u.target = 0; u.swing = -1; u.casting = null; u.rest = false; u.state = 'idle'; u.hitT = sim.time; u.wpT = 0;
    let k = 0; if (u.kind === 'hero') { const g = u.order && Number.isFinite(u.order.x) ? -(u.order.x) * H.dz + u.order.z * H.dx : will(H, u) ? 0 : seite * 99; k = g > q + 1 ? 1 : g < q - 1 ? -1 : 0; } // Helden schwimmen zum Ufer, das zu ihrem Ziel gehört
    u.vx = 0; u.vz = 0; u.x += (H.dx * R.zug - H.dz * k * R.steuern) * TICK; u.z += (H.dz * R.zug + H.dx * k * R.steuern) * TICK; u.dx = H.dx; u.dz = H.dz; return true;
  }
  u.treibt = false; if (!selbst(sim, u) || aq > R.breite + 0.8 || s < H.ende || s > 72 || will(H, u)) return false;
  const rest = H.bruch + (s + L) / R.front - sim.time, tempo = Math.max(1, u.speed * u.m.spd); if (rest < 0) return false;
  if (rest > (R.breite + 1.5 - aq) / tempo * 1.25 + 0.4 + 1.4 * ((u.id * 0.6180339887498949) % 1)) return false; // so lange kämpfen wie möglich
  const ziel = seite * (R.breite + 4); u.target = 0; u.swing = -1; u.casting = null; u.rest = false; u.state = 'move'; sim.go(u, s * H.dx - ziel * H.dz, s * H.dz + ziel * H.dx, 1); return true;
}
/** hält Einheiten auf, die von selbst ins Wasser oder kurz vorher in seine Bahn laufen würden */
export function hafenSperre(sim, u) {
  const H = sim.hafen, R = H.R; if (!u.want || H.phase === 'ruhe' || !selbst(sim, u) || will(H, u)) return;
  const s = u.x * H.dx + u.z * H.dz, q = -u.x * H.dz + u.z * H.dx, aq = q < 0 ? -q : q; if (aq < R.breite || aq > R.breite + 2.5 || s < H.ende - 4 || s > 72) return;
  if (H.bruch + (s + L) / R.front - sim.time < 2 * R.breite / Math.max(1, u.speed) + 0.5 && (-u.wx * H.dz + u.wz * H.dx) * q < 0) { u.want = false; u.state = 'idle'; }
}
