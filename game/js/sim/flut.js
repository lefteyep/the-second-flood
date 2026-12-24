// Die zweite Flut: höchstens einmal je Schlacht, in den meisten Schlachten nie. Alle Einheiten sterben, Kasernen und Ausbau bleiben.
// Regeln und Zahlen: match.flut in data/browser_tuning.json (fehlt der Eintrag oder ist "an" falsch, gibt es keine Flut).
//   an        Schalter
//   chance    Anteil der Schlachten, denen das Los eine Flut zuteilt (ob sie dann kommt, hängt von der Lage ab)
//   von, bis  Spielzeit in Sekunden, in der die ersten Zeichen kommen dürfen
//   teams     so viele Teams müssen noch stehen
//   vorsprung höchstens so weit darf das reichste Team vor dem zweiten liegen (1.15 = 15 Prozent). Wer klar führt, verliert also nie sein Heer an die Flut.
// Das Los fällt mit einem eigenen Zufall aus dem Startwert. Schlachten ohne Flut laufen deshalb Schritt für Schritt wie ohne diese Datei.
import { CORNERS } from '../shared/map.js';
import { makeRng } from './detmath.js';

export const FLUT = {
  horn: 18, horizont: 32,        // Zeichen: das Wasser zieht sich zurück (0), Hörner (18), Linie am Horizont (32). Bis hier wird normal gespielt.
  stille: 45, panik: 50,         // die Waffen sinken, dann laufen alle
  kante: 57, tempo: 19,          // die Wellenfront erreicht den Nordrand (z = -80) und läuft nach Süden, Meter je Sekunde
  steht: 67, sinkt: 72,          // das Wasser steht über dem Land, dann läuft es ab
  ende: 86,                      // alle kommen im selben Augenblick zurück
};
const TICK = 1 / 20, RAND = 80, MUT = { Human: 0.2, Orc: 0.5, Elf: 0.25, Undead: 1 };   // Anteil, der stehen bleibt (welt/flut-im-spiel.md)
/** Nur Bild und Ton: Sekunde, Stärke, wo (x), Donner (1 nah, 2 mittel, 3 fern) */
export const BLITZE = [[20.4, .35, -90, 3], [38.6, .6, 70, 2], [47.8, 1, -62, 1], [52.4, .8, 48, 2], [55.6, 1, -14, 1], [59.2, .9, 38, 2]];
export const frontZ = s => -RAND + (s - FLUT.kante) * FLUT.tempo;   // s = Sekunden seit dem ersten Zeichen
const NAMEN = [['zeichen', 0], ['horn', FLUT.horn], ['horizont', FLUT.horizont], ['stille', FLUT.stille], ['panik', FLUT.panik], ['welle', FLUT.kante], ['steht', FLUT.steht], ['sinkt', FLUT.sinkt], ['vorbei', FLUT.ende]];

/** erzwungen = Spielzeit in Sekunden, zu der die Zeichen auf jeden Fall beginnen (Prüfung) */
export function createFlut(sim, seed, erzwungen) {
  const R = sim.M.flut, z = makeRng((Math.imul(seed | 0, 1597334677) ^ 0x0f100d) >>> 0); z.next(); const los = z.next(), wann = z.next();
  const F = { t0: -1, phase: '', schritt: 0, laeuft: false, ruhe: false, front: -1e3, soll: -1, zwang: false };
  if (Number.isFinite(erzwungen)) { F.soll = Math.max(1, erzwungen); F.zwang = true; } else if (R?.an && los < R.chance) F.soll = R.von + (R.bis - R.von) * wann;
  return F;
}
/** Vorsprung des reichsten Teams vor dem zweiten, gemessen an verdientem Gold und stehenden Kasernen */
export function vorsprung(sim) {
  const w = [0, 0, 0, 0]; for (const p of sim.players) if (p) w[p.team] += p.goldEarned; for (const b of sim.barracks) if (b.alive) w[b.team] += 400 + 0.12 * b.hp;
  let a = 0, b = 0; for (let t = 0; t < 4; t++) if (!sim.teamOut[t]) { if (w[t] > a) { b = a; a = w[t]; } else if (w[t] > b) b = w[t]; } return b > 0 ? a / b : 9;
}
function darf(sim, F) {
  if (sim.bridge.state !== 'idle') return false; if (F.zwang) return true; const R = sim.M.flut; if (sim.time > R.bis) { F.soll = -1; return false; }
  for (const b of sim.barracks) if (b.alive && (sim.time - b.lastHit < 6 || b.hp < b.maxHp * 0.4) && sim.query(b.x, b.z, 26).some(u => u.team !== b.team)) return false; // nie jemandem den verdienten Sieg über eine Kaserne nehmen
  let n = 0; for (let t = 0; t < 4; t++) if (!sim.teamOut[t]) n++; return n >= R.teams && vorsprung(sim) <= R.vorsprung;
}
/** Vor Brücke und Wirtschaft, einmal je Takt */
export function flutTakt(sim) {
  const F = sim.flut, now = sim.time; if (F.t0 < 0) { if (F.soll < 0 || now < F.soll || sim.tickCount % 20 || !darf(sim, F)) return; F.t0 = now; F.laeuft = true; }
  if (!F.laeuft) return; const s = now - F.t0; F.front = frontZ(s);
  while (F.schritt < NAMEN.length && s >= NAMEN[F.schritt][1] - 1e-9) {
    F.phase = NAMEN[F.schritt++][0]; if (F.phase === 'stille') waffenruhe(sim, F); if (F.phase === 'vorbei') neubeginn(sim, F); sim.ev({ type: 'flut', phase: F.phase });
  }
  sim.bridge.nextAt += TICK; sim.bridge.warnAt += TICK;                      // ohne Wasser dreht die Brücke nicht
  if (F.ruhe) { sim.waveAt += TICK; sim.siegeAt += TICK; }
}
/** Gefallene Helden kommen erst nach dem Wasser zurück, ihre Zahl zählt bis dahin (sonst stünde dort lange eine 0) */
function wartet(p, F) { for (const R of [p, p.h2]) if (R?.heroBought && !R.heroAlive && p.alive) R.heroRespawnAt = F.t0 + FLUT.ende; }
function waffenruhe(sim, F) {
  F.ruhe = true; for (const p of sim.players) if (p) wartet(p, F); sim.projectiles.clear(); sim.zones.length = 0; sim.tasks.length = 0; sim.returns.length = 0; sim.corpses.length = 0;
  for (const u of sim.list) if (!u.dead) { u.buffs.length = 0; u.dirty = true; u.order = u.back = u.queue = u.casting = u.dash = null; u.swing = -1; u.target = 0; u.hitBy = 0; u.wpT = 0; u.sideT = 0; u.want = false; u.brainMove = false; }
}
/** Während der Ruhe statt think(): erst starren alle nach Norden, dann laufen sie nach Süden, dann holt sie die Welle */
export function flutEinheit(sim, u) {
  const F = sim.flut, s = sim.time - F.t0; u.want = false; u.gate = false; u.state = 'idle'; u.hurry = 1;
  if (u.z < F.front - 1.5 - 1.5 * u.lane) { const p = sim.players[u.slot], d = p.deaths, k = p.streak; sim.kill(u, null, true); p.deaths = d; p.streak = k; wartet(p, F); return; }
  if (u.fixed) return; const mut = u.id * 0.6180339887498949 % 1 < (MUT[u.race] ?? 0.2);
  if (s < FLUT.panik + 0.9 + 0.8 * u.lane || mut) { sim.turnTo(u, 0.12 * u.lane, -1, 0.12); return; }
  u.hurry = Math.max(1, 5.5 / Math.max(1, u.speed)); if (!sim.go(u, u.x * 0.8 + 8 * u.lane, 76, 1.5)) u.state = 'flucht';
}
function neubeginn(sim, F) {
  F.laeuft = F.ruhe = false; F.front = -1e3; for (const u of sim.list) if (!u.dead) sim.kill(u, null, true); sim.projectiles.clear(); sim.corpses.length = 0;
  for (const p of sim.players) if (p && p.alive) {
    for (const R of [p, p.h2]) if (R?.heroBought && !R.heroAlive) { const u = sim.spawnHero(p, R); sim.heroPassive(u); u.hp = u.maxHp; u.mana = u.maxMana; sim.ev({ type: 'respawn', id: u.id }); }
    const b = sim.bById.get(p.barracksId), R = sim.data.race[p.race].units; if (b.alive) for (let i = 0; i < sim.T.openingUnits; i++) { const q = sim.spawnPos(p, i); sim.addSoldier(p, R[i ? Math.min(p.tier, 4) : 0], q.x, q.z); }
  }
  sim.brain.neu?.(CORNERS);
}
