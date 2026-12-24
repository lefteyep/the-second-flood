// Computergegner und automatischer Vormarsch. Drei Ebenen: Team (Ziel wählen), Held (steuern), Kasse (ausgeben).
// Kein Schummeln: gleiche Einkommen, gleiche Sicht wie ein Mensch (es gibt keinen Nebel).
import { MAP, CORNERS, barracksPos } from '../shared/map.js';
import { abilitySpec } from './abilities.js';
import { merge } from './data.js';
import { sin, cos } from './detmath.js';
import { imDunkeln } from './nacht.js';

export const AI_DEFAULTS = {
  levels: {
    easy: { react: 1.4, low: 0.12, back: 0.55, cast: 0.18, cluster: 2, lastHit: 0, hunt: 0.15, kite: false, buyDelay: 55, waste: 0.45, army: 1.7, defend: 0.5, outnumbered: 9, spareHumans: 2.5 },
    normal: { hero2: 180, react: 0.6, low: 0.2, back: 0.7, cast: 0.55, cluster: 3, lastHit: 0.35, hunt: 0.4, kite: false, buyDelay: 14, waste: 0.25, army: 1.1, defend: 1, outnumbered: 2.4, stand: true, mobile: true, sharp: true, dodge: 0.6, plans: ['mitte', 'mitte', 'mitte', 'flanke'], openings: ['frei', 'held', 'kaserne', 'waffen'] },
    hard: { hero2: 60, team: false, smart: false, personas: ['balanced', 'tech', 'balanced', 'hero'], react: 0.2, low: 0.31, back: 0.8, cast: 1, cluster: 3, lastHit: 1, hunt: 0.6, kite: true, thrift: 0, buyDelay: 0.5, waste: 0, army: 1.4, defend: 1, outnumbered: 2.2, stand: true, mobile: true, sharp: true, dodge: 0.9, plans: ['mitte', 'mitte', 'mitte', 'flanke'], openings: ['frei', 'held', 'kaserne', 'waffen'] },
  },
  // Vorhaben eines Teams: mitte = gemeinsam aus der Mitte, flanke = zweite Gruppe über die Seitenstraße, jagd = Mitte auslassen und die schwächste Kaserne angreifen
  // Eröffnungen: feste Käufe am Anfang, danach entscheidet die Spielweise. 'warten' = bis 3:00 sparen
  openings: { held: ['HeroItem', 'HeroItem'], kaserne: ['Tier'], waffen: ['Weapon', 'Weapon', 'Armor'], sparen: ['warten', 'Tier', 'Tier'] },
  flankSize: 7, flankPause: 45, huntSize: 9,
  // Anteil der Ausgaben je Bereich
  personas: {
    tech: { Tier: 0.70, Weapon: 0.10, Armor: 0.06, Racial: 0.06, HeroItem: 0.08 },
    weapons: { Tier: 0.36, Weapon: 0.32, Armor: 0.18, Racial: 0.10, HeroItem: 0.04 },
    hero: { Tier: 0.36, Weapon: 0.13, Armor: 0.06, Racial: 0.05, HeroItem: 0.40 },
    siege: { Tier: 0.76, Weapon: 0.14, Armor: 0.06, Racial: 0.04, HeroItem: 0 },
    balanced: { Tier: 0.45, Weapon: 0.17, Armor: 0.13, Racial: 0.10, HeroItem: 0.15 },
  },
};
const ITEMS = ['Tier', 'Weapon', 'Armor', 'Racial', 'HeroItem'], KEYS = ['R', 'Q', 'W'];
const worth = u => u.kind === 'hero' ? (4 + 0.5 * u.level) * (0.3 + 0.7 * u.hp / u.maxHp) : u.kind === 'summon' ? 0.7 : (u.def.Bounty / 35) * (0.4 + 0.6 * u.hp / u.maxHp);

export function createBrain(sim) {
  const D = merge(merge(AI_DEFAULTS, sim.data.ai || {}), sim.data.tuning.ai || {}), names = Object.keys(D.personas), T = sim.T, M = sim.M;
  const withHuman = t => sim.players.some(p => p && p.team === t && !p.ai); // Verbündete eines Menschen spielen mindestens normal
  const lvl = p => D.levels[p.ai === 'easy' && withHuman(p.team) ? 'normal' : p.ai] || D.levels.normal;
  const teams = [0, 1, 2, 3].map(t => ({ t, mode: 'center', foe: -1, tb: null, since: 0, think: 0.5 + t * 0.4, group: 0, startPow: 0, power: 0, front: { x: CORNERS[t][0] * 40, z: CORNERS[t][1] * 40 }, n: 0, threat: null, guards: null, plan: 'mitte', flank: null, flankAt: 0, muster: null }));
  for (const p of sim.players) if (p) { const own = lvl(p).personas ?? names; p.persona = D.personas[p.persona] ? p.persona : own[Math.floor(sim.rng.next() * own.length)]; p.brain = { think: sim.rng.next(), retreat: false, buyAt: 3 + sim.rng.next() * 3, queue: null };
    const L = lvl(p); if (p.opening || L.openings) p.brain.queue = [...(D.openings[p.opening ?? L.openings[Math.floor(sim.rng.next() * L.openings.length)]] || [])];
    const S = teams[p.team]; if (p.plan) S.plan = p.plan; else if (L.plans && !S.drawn) { S.drawn = true; S.plan = L.plans[Math.floor(sim.rng.next() * L.plans.length)]; } p.planName = S.plan; }
  // Nacht der Hirschkarte: Was ein Team nicht sieht, weiß es nicht. Die Heere der anderen schätzt es wie zuletzt am Abend.
  const nachts = () => sim.nacht.phase === 'nacht', dunkel = (u, t) => imDunkeln(sim.nacht, u, t), abend = { pw: null, heim: new Map() };
  function merken() { abend.pw = [0, 0, 0, 0]; for (const u of sim.list) if (!u.dead && u.kind !== 'summon') abend.pw[u.team] += worth(u) * (1 + 0.1 * sim.players[u.slot].weapon); abend.heim.clear(); for (const b of sim.barracks) if (b.alive) abend.heim.set(b.id, homeStrength(b.team, b)); }
  const home = t => ({ x: CORNERS[t][0] * 56, z: CORNERS[t][1] * 56 });

  function teamThink(S) {
    const t = S.t, now = sim.time; S.think = now + 1.4 + sim.rng.next() * 0.8; if (sim.teamOut[t]) return;
    const pw = [0, 0, 0, 0]; let near = []; for (const u of sim.list) if (!u.dead && u.kind !== 'summon') { const w = worth(u) * (1 + 0.1 * sim.players[u.slot].weapon); pw[u.team] += w; }
    if (nachts() && abend.pw) for (let j = 0; j < 4; j++) if (j !== t) pw[j] = abend.pw[j];
    S.power = pw[t]; const bs = sim.barracks.filter(b => b.alive && b.team === t); let threat = null, tw = 0;
    for (const b of bs) { let w = 0; for (const u of sim.query(b.x, b.z, T.homeRadius)) if (u.team !== t && !dunkel(u, t)) w += worth(u); if (w > tw) { tw = w; threat = b; } }
    let L = 0, nL = 0; for (const p of sim.players) if (p && p.team === t) { L += lvl(p).army; nL++; } const army = L / nL, spare = Math.min(...sim.players.filter(p => p && p.team === t).map(p => p.ai ? lvl(p).spareHumans || 0 : 0)), smart = sim.players.some(p => p && p.team === t && lvl(p).smart), def = Math.max(...sim.players.filter(p => p && p.team === t).map(p => lvl(p).defend));
    S.threat = threat && tw > 2.5 / def && !(now < M.barracksInvulnerableUntil - 40 && tw < 6) ? threat : null;
    const A0 = sim.players.find(p => p && p.team === t && p.ai) && lvl(sim.players.find(p => p && p.team === t && p.ai)); S.tw = tw; S.guards = null; S.hunt = null;
    // Ein einzelner Störer darf nicht das ganze Heer zu Hause festhalten: Nach 10 s wird er gejagt statt nur bewacht, und ist er schwach, darf der Rest angreifen
    if (!S.threat) S.threatAt = 0; else S.threatAt ||= now; const lang = S.threat && now - S.threatAt > 10, klein = lang && tw < pw[t] * T.pinned;
    if (lang && tw < pw[t]) { let bw = 0; for (const u of sim.query(S.threat.x, S.threat.z, T.homeRadius)) if (u.team !== t && !u.m.invis && worth(u) > bw) { bw = worth(u); S.hunt = u; } }
    if (S.threat && (A0?.measured || klein)) { // nur so viele Soldaten zurückrufen, wie der Angriff verlangt, die nächsten zuerst
      const b = S.threat, l = []; for (const u of sim.list) if (!u.dead && u.team === t && u.kind === 'soldier' && u.group !== S.group) { const d = (u.x - b.x) * (u.x - b.x) + (u.z - b.z) * (u.z - b.z); if (d < 90 * 90) l.push([d, u]); }
      l.sort((x, y) => x[0] - y[0] || x[1].id - y[1].id); let need = tw * 2 + 2; S.guards = new Set(); for (const [, u] of l) { if (need <= 0) break; S.guards.add(u.id); need -= worth(u); }
    }
    // Gegner wählen: schwach, nah, angeschlagen; der Führende wird etwas eher angegriffen
    const wa = sim.worth ?? [1, 1, 1, 1]; let sum = 0, n = 0; for (let j = 0; j < 4; j++) if (!sim.teamOut[j]) { sum += wa[j]; n++; }
    let foe = -1, bv = -1e9; for (let j = 0; j < 4; j++) if (j !== t && !sim.teamOut[j]) { let bh = 0; for (const b of sim.barracks) if (b.team === j && b.alive) bh += b.hp / 9000; let loc = 0; if (smart) for (const b of sim.barracks) if (b.team === j && b.alive) loc = Math.max(loc, homeStrength(j, b)); const v = (smart ? -(loc * 1.6 + pw[j] * 0.4) : -pw[j]) / Math.max(4, pw[t]) * 3 - bh * (smart ? 1.6 : 1.2) + T.leaderHate * (wa[j] * n / Math.max(1, sum) - 1) + sim.rng.next() * 2 + (j === S.foe ? 1.6 : 0) - (A0?.near ? A0.near * reachCost(S, j) : (j - t + 4) % 4 === 2 ? 0.5 : 0) - (spare && sim.players.some(p => p && p.team === j && !p.ai) ? spare : 0); if (v > bv) { bv = v; foe = j; } }
    if (A0?.measured || S.plan !== 'mitte') flankThink(S, now); if (S.plan === 'jagd') return huntThink(S, now);
    const open = now > M.barracksInvulnerableUntil + T.pushStart, ratio = foe >= 0 ? pw[t] / Math.max(1, smart ? pw[foe] * 0.45 + 0.55 * Math.min(pw[foe], homeStrength(foe, sim.barracks.find(b => b.team === foe && b.alive)) * 1.6) : pw[foe]) : 1; S.foe = foe;
    if (S.mode === 'attack') {
      let mine = 0; for (const u of sim.list) if (!u.dead && u.team === t && u.group === S.group) mine += worth(u);
      if (!S.tb?.alive || sim.teamOut[S.tb.team]) pick(S, foe); else if (now - S.since > 12 && (mine < 3 || (mine < S.startPow * 0.4 && mine < T.abort * strength(t, S.tb.x, S.tb.z, 34)))) { S.mode = 'center'; S.since = now; }
    } else if (open && foe >= 0) {
      const wait = now - S.since; const need = T.attackBase * army - Math.min(0.5, wait * 0.006); const sturm = sim.flut?.laeuft && sim.M.flut?.sturm; const ready = sim.list.filter(u => !u.dead && u.team === t && u.kind === 'soldier' && Math.abs(u.x) + Math.abs(u.z) < 60).length >= (sim.finalPhase || sturm ? 5 : 7) + 3 * bs.length; // Die Flut kommt: das Heer ist ohnehin verloren, also ein letzter Sturm
      if (ready && (ratio > need || sturm || (sim.finalPhase && !sim.burning) || (sim.burning && sim.center.team === t)) && (!S.threat || klein)) { pick(S, foe); S.mode = 'attack'; S.since = now; S.group = now; S.startPow = 0; for (const u of sim.list) if (!u.dead && u.team === t && u.kind === 'soldier' && Math.abs(u.x) + Math.abs(u.z) < 95 && !(klein && S.guards?.has(u.id))) { u.group = S.group; S.startPow += worth(u); } }
    }
    // Nachzügler sammeln sich in der Mitte und stoßen als Gruppe nach
    if (S.mode === 'attack') { const w = sim.list.filter(u => !u.dead && u.team === t && u.kind === 'soldier' && u.group !== S.group && u.x * u.x + u.z * u.z < 20 * 20); if (w.length >= (sim.finalPhase ? 3 : 5) + 2 * bs.length) for (const u of w) { u.group = S.group; S.startPow += worth(u) * 0.3; } }
    // Schwerpunkt der vordersten Truppen, daran orientieren sich die Helden
    frontOf(S);
  }
  function frontOf(S) {
    const t = S.t, g = goalOf(S), l = sim.list.filter(u => !u.dead && u.team === t && u.kind === 'soldier').map(u => ({ u, d: (u.x - g.x) * (u.x - g.x) + (u.z - g.z) * (u.z - g.z) })).sort((a, b) => a.d - b.d || a.u.id - b.u.id); S.n = l.length;
    if (l.length) { const k = Math.max(1, Math.ceil(l.length * 0.45)); let x = 0, z = 0; for (let i = 0; i < k; i++) { x += l[i].u.x; z += l[i].u.z; } S.front.x = x / k; S.front.z = z / k; S.frontN = k; } else { const h = home(t); S.front.x = h.x; S.front.z = h.z; S.frontN = 0; }
  }
  // Weg vom Schwerpunkt der eigenen Truppen bis zur nächsten Kaserne des Gegners, 0 = nah, 1 = weit. Über Eck geht es nur durch die Mitte.
  function reachCost(S, j) { let b = 1e9; for (const q of sim.barracks) if (q.alive && q.team === j) { const dx = q.x - S.front.x, dz = q.z - S.front.z, d = Math.sqrt(dx * dx + dz * dz); if (d < b) b = d; } return Math.min(1.5, b / 100); }
  const alive = l => l.filter(id => { const u = sim.units.get(id); return u && !u.dead; });
  // Zweite Gruppe: sammelt sich zu Hause und geht über die Seitenstraße, wenn die Mitte umkämpft und der Nachbar daheim schwach ist
  function flankThink(S, now) {
    const t = S.t; if (S.plan !== 'flanke' || now < M.barracksInvulnerableUntil - 20) return; const F = S.flank, size = Math.round(D.flankSize * Math.max(1, sim.teamSize * 0.6)), c = CORNERS[t];
    if (F) { F.ids = alive(F.ids); if (!F.tb.alive || sim.teamOut[F.tb.team] || F.ids.length < 2) { S.flank = null; S.flankAt = now + D.flankPause; } return; }
    if (now < S.flankAt || S.threat || S.mode === 'attack') { S.muster = null; return; }
    const sh = sim.center.share, busy = sh.filter(x => x > 0.15).length > 1; if (!busy && !S.muster) return; // sonst lohnt sich die Mitte mehr
    let tb = null, bv = 1e9; for (const j of [(t + 1) % 4, (t + 3) % 4]) if (!sim.teamOut[j]) for (const b of sim.barracks) if (b.alive && b.team === j) { const v = homeStrength(j, b) + b.hp / 1500; if (v < bv) { bv = v; tb = b; } } if (!tb) { S.muster = null; return; }
    const o = CORNERS[tb.team], gx = c[0] * 60 + (o[0] - c[0]) * 7, gz = c[1] * 60 + (o[1] - c[1]) * 7; if (!S.muster) S.muster = { x: gx, z: gz, from: now }; S.muster.x = gx; S.muster.z = gz;
    const l = sim.list.filter(u => !u.dead && u.team === t && u.kind === 'soldier' && u.group !== S.group && u.spawnT >= S.muster.from - 6 && (u.x - gx) * (u.x - gx) + (u.z - gz) * (u.z - gz) < 26 * 26); let w = 0; for (const u of l) w += worth(u);
    if (l.length >= size && w > homeStrength(tb.team, tb) * 0.9) { S.flank = { tb, ids: l.map(u => u.id), at: now }; for (const u of l) u.group = -1; S.muster = null; } else if (now - S.muster.from > 50) { S.muster = null; S.flankAt = now + D.flankPause; }
  }
  // Nur zum Messen und als seltener Gegnertyp: nie um die Mitte kämpfen, immer zur schwächsten Kaserne
  function huntThink(S, now) {
    const t = S.t, c = CORNERS[t]; if (S.mode === 'attack') { if (!S.tb?.alive || sim.teamOut[S.tb.team]) { S.mode = 'center'; S.since = now; S.group = 0; } } S.foe = -1;
    if (S.mode !== 'attack') { let tb = null, bv = 1e9; for (const b of sim.barracks) if (b.alive && b.team !== t) { const v = homeStrength(b.team, b) + b.hp / 700; if (v < bv) { bv = v; tb = b; } } const l = sim.list.filter(u => !u.dead && u.team === t && u.kind === 'soldier'); S.muster = { x: c[0] * 46, z: c[1] * 46, from: 0 };
      if (tb && now > M.barracksInvulnerableUntil - 25 && !S.threat && l.length >= D.huntSize * Math.max(1, sim.teamSize * 0.6)) { S.tb = tb; S.foe = tb.team; S.mode = 'attack'; S.since = now; S.group = now; for (const u of l) u.group = S.group; } }
    else for (const u of sim.list) if (!u.dead && u.team === t && u.kind === 'soldier' && now - u.spawnT > 1) u.group = S.group;
    frontOf(S);
  }
  function homeStrength(j, b) { if (nachts() && abend.heim.has(b.id)) return abend.heim.get(b.id); let w = 0; for (const u of sim.query(b.x, b.z, 38)) if (u.team === j) w += worth(u); return w; }
  function strength(t, x, z, r) { let w = 0; for (const u of sim.query(x, z, r)) if (u.team !== t && !dunkel(u, t)) w += worth(u); return w; }
  function pick(S, foe) { let b = null, bd = 1e9; for (const q of sim.barracks) if (q.alive && q.team === foe) { const d = Math.abs(q.x - S.front.x) + Math.abs(q.z - S.front.z) + q.hp * 0.004; if (d < bd) { bd = d; b = q; } } S.tb = b; if (!b) S.mode = 'center'; }
  function goalOf(S) { if (S.mode === 'attack' && S.tb) return S.tb; if (S.plan === 'jagd' && S.muster) return S.muster; return { x: CORNERS[S.t][0] * 4, z: CORNERS[S.t][1] * 4 }; }

  // Vormarsch eines Soldaten ohne Befehl
  function focus(u) { const S = teams[u.team]; if (u.group === -1) return S.flank ? T.marchAggro : T.aggro; if (S.mode !== 'attack' || !S.tb || u.group !== S.group) return T.aggro; const dx = u.x - S.tb.x, dz = u.z - S.tb.z; return dx * dx + dz * dz < 26 * 26 ? T.assaultAggro : T.marchAggro; } // Sturmgruppen lassen sich weniger ablenken
  function push(u) {
    const S = teams[u.team]; let gx, gz, stop = 1.2; const h = (u.id * 0.6180339887498949) % 1;
    if (u.group === -1) { const F = S.flank; if (!F) u.group = 0; else { const dx = u.x - F.tb.x, dz = u.z - F.tb.z; if (dx * dx + dz * dz < 14 * 14 && !F.tb.invulnerable) { u.target = F.tb.id; sim.approach(u, F.tb); u.state = 'move'; return; } sim.go(u, F.tb.x, F.tb.z, stop); u.rest = false; u.state = 'move'; return; } }
    if (S.muster && u.group !== S.group && u.spawnT >= S.muster.from - 6 && !(S.guards?.has(u.id))) { const there = sim.go(u, S.muster.x + 4 * (h - 0.5), S.muster.z + 5 * u.lane, 2.5); if (there || (u.stuck > 1 && u.near < 60)) { u.want = false; u.rest = true; u.state = 'idle'; } else { u.rest = false; u.state = 'move'; } return; }
    if (S.threat && (!S.guards || S.guards.has(u.id)) && u.group !== S.group && (u.x - S.threat.x) * (u.x - S.threat.x) + (u.z - S.threat.z) * (u.z - S.threat.z) < 75 * 75) { const c = CORNERS[u.team]; gx = S.threat.x - c[0] * (7 + 3 * h); gz = S.threat.z - c[1] * (7 + 3 * h); gx += u.lane * 5 * c[1]; gz -= u.lane * 5 * c[0]; stop = 2; if (S.hunt && !S.hunt.dead) { gx = S.hunt.x; gz = S.hunt.z; } }
    else if (S.mode === 'attack' && S.tb && u.group === S.group) {
      const dx = u.x - S.tb.x, dz = u.z - S.tb.z, d = Math.sqrt(dx * dx + dz * dz); gx = S.tb.x; gz = S.tb.z;
      if (d < 14 && S.tb.alive && !S.tb.invulnerable) { u.target = S.tb.id; sim.approach(u, S.tb); u.state = 'move'; return; } if (S.tb.invulnerable) { gx -= CORNERS[S.tb.team][0] * 20; gz -= CORNERS[S.tb.team][1] * 20; stop = 4; }
    } else { const c = CORNERS[u.team], r = 5.6 + 5.4 * h, a = u.lane * 1.15, q = Math.sqrt(0.5), x = c[0] * q, z = c[1] * q, k = cos(a), s = sin(a); gx = (x * k - z * s) * r; gz = (x * s + z * k) * r; stop = 1; } // Sammelbogen auf der eigenen Seite der Mitte
    const there = sim.go(u, gx, gz, u.rest ? stop + 1.5 : stop); if (there || (u.stuck > 1 && u.near < 16)) { u.want = false; u.rest = true; u.state = 'idle'; } else { u.rest = false; u.state = 'move'; }
  }

  // Wann ein Computerspieler seinen zweiten Helden will und welchen, steht früh fest: so kann das Spiel dessen Figur rechtzeitig laden (main.js, nachladen)
  function zweiter(p, A, B) { if (B.h2At === undefined) { const L = sim.data.race[p.race].heroes.filter(x => x !== p.hero); B.h2At = T.hero2At + A.hero2 * sim.rng.next(); B.h2Wahl = L.length ? L[Math.floor(sim.rng.next() * L.length)] : null; } return B.h2At; }
  function spend(p) {
    const A = lvl(p), now = sim.time, B = p.brain; if (now < B.buyAt) return; B.buyAt = now + 1 + sim.rng.next();
    if (!p.heroBought && p.costs.Hero != null) { if (p.gold >= p.costs.Hero) sim.buy(p, 'Hero'); return; }
    // Zweiter Held: ab der eigenen Zeit darauf sparen und einen der beiden anderen Helden des Volks kaufen
    if (A.hero2 && p.costs.Hero2 != null && !p.h2 && now >= Math.max(T.hero2At, zweiter(p, A, B)) && !(teams[p.team].threat && p.tier < 1)) { if (p.gold < p.costs.Hero2) return; if (B.h2Wahl) sim.buy(p, 'Hero2', B.h2Wahl); return; }
    const W = D.personas[p.persona], sp = p.spent; let best = null, bv = 1e9; for (const i of ITEMS) { if (p.costs[i] == null || !(W[i] > 0)) continue; const v = (sp[i] + p.costs[i] * 0.5) / W[i]; if (v < bv) { bv = v; best = i; } }
    if (!best) for (const i of ITEMS) if (p.costs[i] != null && (!best || p.costs[i] < p.costs[best])) best = i;
    // Rückkauf, wenn die eigene Kaserne in Gefahr ist
    if (A.lastHit && p.costs.Hero != null && p.heroRespawnAt - now > 9 && teams[p.team].threat && p.gold > p.costs.Hero * 1.5) { sim.buy(p, 'Hero'); return; }
    if (B.queue?.length) { if (B.queue[0] === 'warten') { if (now < 180) return; B.queue.shift(); } const q = B.queue[0]; if (q) { if (p.costs[q] == null) B.queue.shift(); else { if (p.gold < p.costs[q]) return; sim.buy(p, q); B.queue.shift(); } return; } }
    if (!best) return; if (B.wasteItem !== undefined) best = p.costs[B.wasteItem] != null ? B.wasteItem : best; if (p.gold < p.costs[best]) return;
    if (!B.wait) { B.wait = true; B.buyAt = now + A.buyDelay * (0.5 + sim.rng.next()); return; } B.wait = false; sim.buy(p, best); B.wasteItem = sim.rng.next() < A.waste ? ITEMS[Math.floor(sim.rng.next() * 5)] : undefined;
  }

  const setOrder = (h, k, x, z, target = 0) => { const o = h.order; if (o && o.k === k && o.target === target && (target || (o.x - x) * (o.x - x) + (o.z - z) * (o.z - z) < 2.2)) return; if (o?.k === 'cast' && k !== 'move') return; h.order = { k, x, z, sx: x, sz: z, target }; h.idleT = 0; h.stuck = 0; if (target) { h.target = target; h.slotDir = -1; } else if (k === 'move') { h.target = 0; if (h.swing >= 0 && sim.time - h.swingT < h.attackHit) h.swing = -1; } };
  function bestCluster(h, E, R, reach) { // bester Mittelpunkt für einen Kreis
    let b = null, bs = 0; for (const c of E) { const d = Math.sqrt((c.x - h.x) * (c.x - h.x) + (c.z - h.z) * (c.z - h.z)); if (d > reach) continue; let s = 0; for (const u of E) if ((u.x - c.x) * (u.x - c.x) + (u.z - c.z) * (u.z - c.z) < R * R * 0.8) s += u.kind === 'hero' ? 2.6 : u.def.Bounty / 40; if (s > bs) { bs = s; b = c; } } if (!b) return null; let x = 0, z = 0, w = 0; if (h.sharp) { for (const u of E) if ((u.x - b.x) * (u.x - b.x) + (u.z - b.z) * (u.z - b.z) < R * R * 1.4) { const q = weigh(u); x += (u.x + (u.x - u.px) * 6) * q; z += (u.z + (u.z - u.pz) * 6) * q; w += q; } x /= w; z /= w; const d = Math.sqrt((x - h.x) * (x - h.x) + (z - h.z) * (z - h.z)); let s = 0; for (const u of E) if ((u.x - x) * (u.x - x) + (u.z - z) * (u.z - z) < R * R * 0.8) s += weigh(u); if (s >= bs && d <= reach) return { x, z, id: 0, s }; }
    return { x: b.x, z: b.z, id: b.id, s: bs };
  }
  const weigh = u => u.kind === 'hero' ? 2.6 : u.def.Bounty / 40;
  function bestDir(h, E, s, R, rg) { // beste Richtung für Linie, Kegel, Sturmlauf
    const cone = s.fx.find(f => f.k === 'cone'), L = cone ? Math.max(R, rg) : rg; let b = null, bs = 0;
    for (const c of E) { let x = c.x - h.x, z = c.z - h.z; const l = Math.sqrt(x * x + z * z); if (l < 0.3 || l > L) continue; x /= l; z /= l; let q = 0, far = 0; for (const u of E) { const a = (u.x - h.x) * x + (u.z - h.z) * z, w = Math.abs(-(u.x - h.x) * z + (u.z - h.z) * x); if (a < 0 || a > L) continue; if (cone ? a * a + w * w < L * L && a >= Math.sqrt(a * a + w * w) * (cone.cos ?? 0.5) : w < R + u.radius) { q += weigh(u); if (a > far) far = a; } } if (q > bs) { bs = q; b = { x: h.x + x * Math.max(5, far + 1), z: h.z + z * Math.max(5, far + 1), id: 0, s: q }; } } return b;
  }
  function cast(h, p, A, E, F, ePow) {
    for (const k of KEYS) {
      if (sim.canCast(h, k)) continue; const r = sim.data.abilities[h.type][k], s = abilitySpec(sim.data, h.type, k), R = +r.Radius || 3, rg = +r.Range; let c = null;
      if (sim.rng.next() > A.cast) continue;
      const self = s.aim === 'self', dir = s.aim === 'dir';
      if (s.ai === 'aoe' || s.ai === 'ult') { const need = A.cluster + (s.ai === 'ult' ? 2.2 : -0.4) + (A.thrift && h.mana < h.maxMana * 0.6 ? A.thrift : 0) + (A.thrift && s.ai !== 'ult' && !h.cd.R && h.abilityLevel.R && h.mana - r.Mana < (h.manaCost.R || 0) ? 1.5 : 0); if (self) { let q = 0; for (const u of E) if ((u.x - h.x) * (u.x - h.x) + (u.z - h.z) * (u.z - h.z) < R * R) q += u.kind === 'hero' ? 2.6 : u.def.Bounty / 40; if (q >= need) c = { x: h.x, z: h.z }; } else if (dir && A.sharp) { c = bestDir(h, E, s, R, rg); if (c && c.s < need) c = null; } else { h.sharp = !!A.sharp; c = bestCluster(h, E, dir ? Math.max(3, R) : R, (dir && s.ai === 'aoe' ? Math.max(R, rg) : rg) * (dir ? 0.95 : 1)); if (c && c.s < need) c = null; } }
      else if (s.ai === 'nuke') { let b = null, bs = 0; for (const u of E) { const d = Math.sqrt((u.x - h.x) * (u.x - h.x) + (u.z - h.z) * (u.z - h.z)); if (d > rg) continue; const q = (u.kind === 'hero' ? 3 : u.kind === 'summon' ? 2 : 1); if (q > bs) { bs = q; b = u; } } if (b && (bs >= 2 || E.length >= 3) && !(A.thrift && bs < 3 && h.mana < h.maxMana * 0.6)) c = { x: b.x, z: b.z, id: b.id }; }
      else if (s.ai === 'dispel') { let b = null, bs = 0; for (const u of [...E, ...F]) { if ((u.x - h.x) * (u.x - h.x) + (u.z - h.z) * (u.z - h.z) > rg * rg) continue; let q = 0; for (const v of [...E, ...F]) if ((u.x - v.x) * (u.x - v.x) + (u.z - v.z) * (u.z - v.z) < R * R) { const own = v.team === h.team; if (!own && v.kind === 'summon') q += 2; for (const f of v.buffs) if (!f.aura && f.bad === own && f.id !== 'leash') { q += v.kind === 'hero' ? 2 : 0.6; break; } } if (q > bs) { bs = q; b = u; } } if (b && bs >= A.cluster) c = { x: b.x, z: b.z }; }
      else if (s.ai === 'gap') { let b = null, bs = 0; for (const u of E) { const d = Math.sqrt((u.x - h.x) * (u.x - h.x) + (u.z - h.z) * (u.z - h.z)); if (d > rg) continue; const q = u.kind === 'hero' ? 2 + 3 * (1 - u.hp / u.maxHp) : u.hp < sim.amount(h, k) ? 1.2 : 0; if (q > bs) { bs = q; b = u; } } if (b && bs > 1 && ePow < 14) c = { x: b.x, z: b.z, id: b.id }; }
      else if (s.ai === 'heal' || s.ai === 'save') { let b = null, bs = 0; const L = s.aim === 'self' ? [h] : F; for (const u of L) { if ((u.x - h.x) * (u.x - h.x) + (u.z - h.z) * (u.z - h.z) > (rg + 2) * (rg + 2)) continue; let q = 0; for (const v of F) if ((u.x - v.x) * (u.x - v.x) + (u.z - v.z) * (u.z - v.z) < R * R) q += Math.min(s.ai === 'save' ? 300 : sim.amount(h, k), v.maxHp - v.hp) * (v.kind === 'hero' ? 1.5 : 1); if (q > bs) { bs = q; b = u; } } if (b && bs > (s.ai === 'save' ? 1500 : sim.amount(h, k) * 2.5) && (s.ai !== 'save' || E.length > 4)) c = { x: b.x, z: b.z }; }
      else if (s.ai === 'guard') { let q = 0; for (const u of E) if (u.target === h.id) q += u.melee ? 1 : 0; if (q >= 3) c = { x: h.x, z: h.z }; }
      else if (s.ai === 'snipe') { let b = null, bs = 0; for (const u of E) if (u.kind === 'hero' && !u.clone) { const x = u.x - h.x, z = u.z - h.z, d = Math.sqrt(x * x + z * z) || 1; if (d > rg * 0.95 || d < 3) continue; let clear = true; if (s.fx[0].hook) for (const v of E) if (v !== u) { const a = ((v.x - h.x) * x + (v.z - h.z) * z) / d, w = Math.abs(-(v.x - h.x) * z + (v.z - h.z) * x) / d; if (a > 0 && a < d && w < R + v.radius) { clear = false; break; } } const q = 1 + (1 - u.hp / u.maxHp); if (clear && q > bs) { bs = q; b = u; } } if (b) c = { x: b.x + (b.x - b.px) * 6, z: b.z + (b.z - b.pz) * 6 };
        else if (r.Group && A.cast >= 0.5) { if (s.fx[0].hook) { let n = 0, f = null; for (const u of E) { const d = Math.sqrt((u.x - h.x) * (u.x - h.x) + (u.z - h.z) * (u.z - h.z)); if (d < 4 && u.kind !== 'hero') n++; if (!u.fixed && d < rg * 0.8 && !f) f = u; } if (n >= A.cluster && f) c = { x: f.x, z: f.z }; } else { const q = bestDir(h, E, s, R, rg); if (q && q.s >= A.cluster) c = q; } } }
      else if (s.ai === 'pflock') { let b = null, bs = 1.9; for (const u of E) { if (u.fixed) continue; const x = u.x - h.x, z = u.z - h.z, d = Math.sqrt(x * x + z * z) || 1, q = u.kind === 'hero' ? 3 + (1 - u.hp / u.maxHp) : u.siege ? 2.2 : u.def.Bounty / 40; if (d > rg * 0.95 || q <= bs) continue; let frei = true; for (const v of E) if (v !== u) { const a = ((v.x - h.x) * x + (v.z - h.z) * z) / d, w = Math.abs(-(v.x - h.x) * z + (v.z - h.z) * x) / d; if (a > 0 && a < d && w < R + v.radius) { frei = false; break; } } if (frei) { bs = q; b = u; } } if (b) c = { x: b.x + (b.x - b.px) * 6, z: b.z + (b.z - b.pz) * 6 }; }
      else if (s.ai === 'netz') { const beute = sim.sonder?.preyOf(h.team); let b = null, bs = 1.9; for (const u of E) { if (u.fixed || (u.x - h.x) * (u.x - h.x) + (u.z - h.z) * (u.z - h.z) > rg * rg) continue; const q = (u.kind === 'hero' ? 3 + 2 * (1 - u.hp / u.maxHp) : u.siege ? 1 : u.def.Bounty / 60) + (u.id === beute ? 1.5 : 0); if (q > bs) { bs = q; b = u; } } if (b) c = { x: b.x, z: b.z, id: b.id }; }
      else if (s.ai === 'mark') { let b = null, bs = 0; for (const u of E) if (u.kind === 'hero' && !u.clone && (u.x - h.x) * (u.x - h.x) + (u.z - h.z) * (u.z - h.z) <= rg * rg) { const q = 1.3 - u.hp / u.maxHp; if (q > bs) { bs = q; b = u; } } if (b && (bs > (k === 'R' ? 0.55 : 0.35)) && F.length >= 2) c = { x: b.x, z: b.z, id: b.id }; }
      else if (s.ai === 'rescue') { let b = null, bs = 0; for (const u of F) if (!u.fixed && (u.x - h.x) * (u.x - h.x) + (u.z - h.z) * (u.z - h.z) <= rg * rg) { const q = (u.kind === 'hero' ? 3 : u.def.Bounty / 60) * (1 - u.hp / u.maxHp); if (q > bs) { bs = q; b = u; } } if (b && bs > (h.mana > h.maxMana * 0.75 ? 0.8 : 1.7)) c = { x: b.x, z: b.z, id: b.id }; }
      else if (s.ai === 'buff') { if (F.length >= 5 && E.length >= 4) { let x = 0, z = 0; for (const u of F) { x += u.x; z += u.z; } c = { x: x / F.length, z: z / F.length }; const d = Math.sqrt((c.x - h.x) * (c.x - h.x) + (c.z - h.z) * (c.z - h.z)); if (rg && d > rg) { c.x = h.x + (c.x - h.x) / d * rg; c.z = h.z + (c.z - h.z) / d * rg; } } }
      else if (s.ai === 'summon') { if (E.length >= 3) { const q = bestCluster(h, E, 5, 14); if (q) { const d = Math.sqrt((q.x - h.x) * (q.x - h.x) + (q.z - h.z) * (q.z - h.z)) || 1, l = Math.min(rg, Math.max(0, d - 4)); c = { x: h.x + (q.x - h.x) / d * l, z: h.z + (q.z - h.z) / d * l }; } } }
      if (c) { const o = h.order; if (sim.tryCast(h, k, c.x, c.z, c.id)) { if (h.order?.k === 'cast') h.back = o?.k === 'cast' ? null : o; return true; } }
    }
    return false;
  }
  function needsHero(S, h) { // bei kleinen Angriffen genügt der nächste Held
    if (S.tw > 9) return true; let b = null, bd = 1e9; for (const q of sim.players) if (q && q.team === S.t) for (const e of q.heroIds) { const u = sim.units.get(e); if (!u) continue; const d = (u.x - S.threat.x) * (u.x - S.threat.x) + (u.z - S.threat.z) * (u.z - S.threat.z); if (d < bd) { bd = d; b = u; } } return b === h; }
  function flee(h, E, F, hx, hz) { // Sprünge auch zur Flucht: Sturmlauf nach Hause, Klingensprung zu einem Ziel in Richtung Heimat
    let dx = hx - h.x, dz = hz - h.z; const l = Math.sqrt(dx * dx + dz * dz); if (l < 14) return false; dx /= l; dz /= l;
    for (const k of KEYS) { if (sim.canCast(h, k)) continue; const s = abilitySpec(sim.data, h.type, k), rg = +sim.data.abilities[h.type][k].Range; if (s.fx.some(f => f.k === 'dash')) return sim.tryCast(h, k, h.x + dx * rg, h.z + dz * rg);
      if (s.fx.some(f => f.k === 'blink')) { let b = null, bs = 4; for (const u of E) { const a = (u.x - h.x) * dx + (u.z - h.z) * dz, d = Math.sqrt((u.x - h.x) * (u.x - h.x) + (u.z - h.z) * (u.z - h.z)); if (u.fixed || d > rg) continue; let n = 0; for (const v of E) if ((v.x - u.x) * (v.x - u.x) + (v.z - u.z) * (v.z - u.z) < 9) n++; if (a - n * 0.8 > bs) { bs = a - n * 0.8; b = u; } } if (b) return sim.tryCast(h, k, b.x, b.z, b.id); } }
    return false;
  }
  function sidestep(h, p, A, B) { // aus gegnerischen Flächenzaubern heraustreten, solange es noch reicht
    if (h.swing >= 0 || h.m.root || h.m.stun) return false; const v = h.speed * h.m.spd;
    const out = (x, z, r, left) => { let dx = h.x - x, dz = h.z - z; const d = Math.sqrt(dx * dx + dz * dz), need = r + h.radius + 0.4 - d; if (need <= 0 || need > v * left) return false; if (d < 0.2) { dx = CORNERS[h.team][0]; dz = CORNERS[h.team][1]; } const l = Math.sqrt(dx * dx + dz * dz); B.dodgeT = sim.time + 0.4; if (sim.rng.next() > A.dodge) return false; setOrder(h, 'move', x + dx / l * (r + 1.6), z + dz / l * (r + 1.6)); return true; };
    for (const z of sim.zones) if (z.team !== h.team && z.p.dtype && !z.vx && !z.vz && out(z.x, z.z, z.radius, 1.6)) return true;
    for (const t of sim.tasks) if (t.fn === 'multiStrike' && t.h.team !== h.team && t.left > 1 && out(t.c.tx, t.c.tz, t.c.radius, 1.6)) return true;
    for (const q of sim.players) if (q && q.team !== h.team) for (const i of q.heroIds) { const e = sim.units.get(i), c = e?.casting; if (!c || c.until - sim.time < 0.1) continue; if (c.spec.aim === 'point' && c.spec.ai !== 'heal' && c.spec.ai !== 'buff' && out(c.tx, c.tz, c.radius, c.until - sim.time)) return true; }
    return false;
  }
  function hero(p, R = p) {
    const A = lvl(p), h = sim.units.get(R.heroId), B = R.brain, S = teams[p.team]; B.think = sim.time + A.react * (0.7 + 0.6 * sim.rng.next()); if (!h || h.casting || h.dash) return; h.ai = true;
    const Q = sim.query(h.x, h.z, 14), E = [], F = []; let ePow = 0, aPow = 0; for (const u of Q) if (u.team === p.team) { F.push(u); aPow += worth(u); } else if (!u.m.invul && !sim.hidden(u, p.team)) { E.push(u); ePow += worth(u); }
    const hp = h.hp / h.maxHp, own = sim.bById.get(p.barracksId), base = own.alive ? own : sim.barracks.find(b => b.team === p.team && b.alive); let tower = null; for (const b of sim.barracks) if (b.alive && b.team !== p.team && (b.x - h.x) * (b.x - h.x) + (b.z - h.z) * (b.z - h.z) < 16.5 * 16.5) tower = b;
    if (!base) return; const c = CORNERS[p.team], hx = base.x - c[0] * 7, hz = base.z - c[1] * 7;
    if (A.dodge && sim.time >= (B.dodgeT || 0) && sidestep(h, p, A, B)) return;
    const stand = A.stand && S.threat && hp > A.low * 0.45 && (S.threat.x - h.x) * (S.threat.x - h.x) + (S.threat.z - h.z) * (S.threat.z - h.z) < 26 * 26 && S.threat.hp < S.threat.maxHp * 0.7; // die eigene Kaserne fällt: weiterkämpfen
    if (stand) B.retreat = false; else if (B.retreat) { if (hp > A.back || (hp > 0.5 && ePow < 1 && h.kind && sim.time - h.fightT > 12)) B.retreat = false; }
    else if ((hp < A.low && (ePow > 0.5 || hp < A.low * 0.7)) || (ePow > aPow * A.outnumbered && ePow > 6 && hp < 0.75) || (tower && hp < A.low + 0.15)) B.retreat = true;
    if (B.retreat && A.mobile && hp < 0.45 && E.length >= 2 && !h.m.leash && flee(h, E, F, hx, hz)) return;
    if (B.retreat) { const near = E.find(u => u.kind === 'hero' && u.hp / u.maxHp < 0.15 && (u.x - h.x) * (u.x - h.x) + (u.z - h.z) * (u.z - h.z) < 9); if (!near) { if (hp < 0.5 && E.length >= 3 && A.cast > 0.7) { for (const k of ['R', 'Q', 'W']) if (!sim.canCast(h, k)) { const s = abilitySpec(sim.data, h.type, k); if (s.ai === 'escape') { let x = 0, z = 0; for (const u of E) { x += u.x - h.x; z += u.z - h.z; } if (sim.tryCast(h, k, h.x + x, h.z + z)) return; } if ((s.ai === 'heal' || s.ai === 'save' || s.ai === 'rescue' || (s.aim === 'self' && s.ai !== 'buff' && !(s.fx[0].tide && !sim.sonder?.tide[h.team]?.flood))) && sim.tryCast(h, k, h.x, h.z)) return; } } return setOrder(h, 'move', hx, hz); } }
    if (sim.sonder) sim.sonder.think(p, h, A, S, E, F); if (sim.over) return;
    if (E.length && cast(h, p, A, E, F, ePow)) return;
    if (!E.length) { const r = sim.data.abilities[h.type]; for (const k of ['Q', 'W']) if (r[k] && !sim.canCast(h, k) && abilitySpec(sim.data, h.type, k).ai === 'heal') { let miss = 0; for (const v of F) miss += v.maxHp - v.hp; if (miss > 900 && h.mana > h.maxMana * 0.6) { sim.tryCast(h, k, h.x, h.z); return; } } }
    const reach = h.range + 0.9, ranged = !h.melee; let tgt = null, bs = 1e9;
    for (const u of E) { const d = Math.sqrt((u.x - h.x) * (u.x - h.x) + (u.z - h.z) * (u.z - h.z)); let s = d - reach; if (s < 0) s = 0; const est = h.dmgBase * h.m.dmg * 0.8; if (u.kind === 'hero') { const q = u.hp / u.maxHp; s += q < A.hunt ? -6 : 0.3; if (d > 11 && q > 0.25) s += 6; } else if (u.hp < est && sim.rng.next() < A.lastHit) s -= 3.5; else s += u.hp / 900; if (u.id === h.target) s -= 0.6; if (A.team && u.id === S.prey) s -= 3.5; if (u.fixed) s += 1; if (d > 9 && !(u.kind === 'hero')) s += 3; if (s < bs) { bs = s; tgt = u; } }
    // Schwer: Helden jagen gemeinsam, nahe Schützen und Nahkämpfer helfen mit
    if (A.team) {
      let q = null, bs2 = 1e9; for (const u of E) if (u.kind === 'hero') { let n = 0; for (const v of F) if (v.kind === 'hero') n++; const w = u.hp / Math.max(1, n); if (w < bs2) { bs2 = w; q = u; } } const old = S.prey && sim.units.get(S.prey); if (q && (!old || old.hp > q.hp || S.preyT < sim.time)) { S.prey = q.id; S.preyT = sim.time + 2; }
      if (q && q.hp < q.maxHp * 0.6 && !(B.callT > sim.time)) { B.callT = sim.time + 2.5; let n = 0; for (const u of F) if (n < 7 && u.kind === 'soldier' && u.slot === p.slot && !u.order && !u.siege && (u.x - q.x) * (u.x - q.x) + (u.z - q.z) * (u.z - q.z) < 81) { u.order = { k: 'attack', target: q.id, x: q.x, z: q.z, until: sim.time + 3 }; u.target = q.id; u.slotDir = -1; n++; } }
    }
    const solo = F.length < 3; if (tower && !tower.invulnerable && F.filter(u => u.kind === 'soldier').length < 3 && tower.hp > 700) { const d = Math.sqrt((h.x - tower.x) * (h.x - tower.x) + (h.z - tower.z) * (h.z - tower.z)) || 1; return setOrder(h, 'move', tower.x + (h.x - tower.x) / d * 20, tower.z + (h.z - tower.z) / d * 20); }
    if (tgt && !(solo && ePow > 5 + h.level * 0.7 && A.outnumbered < 5)) {
      if (ranged && A.kite && h.acd > 0.45) { let t = null, bd = 3.6 * 3.6; for (const u of E) if (u.melee && !u.fixed) { const d = (u.x - h.x) * (u.x - h.x) + (u.z - h.z) * (u.z - h.z); if (d < bd) { bd = d; t = u; } } if (t && h.swing < 0) { const x = h.x - t.x, z = h.z - t.z, l = Math.sqrt(x * x + z * z) || 1; return setOrder(h, 'move', h.x + (x / l + c[0] * 0.4) * 2.4, h.z + (z / l + c[1] * 0.4) * 2.4); } }
      return setOrder(h, 'attack', tgt.x, tgt.z, tgt.id);
    }
    if (S.threat && (!S.guards || needsHero(S, h)) && (S.threat.x - h.x) * (S.threat.x - h.x) + (S.threat.z - h.z) * (S.threat.z - h.z) < 80 * 80 && A.defend > 0.6) { if (Math.abs(S.threat.x - c[0] * 6 - h.x) + Math.abs(S.threat.z - c[1] * 6 - h.z) > 6) setOrder(h, 'amove', S.threat.x - c[0] * 6, S.threat.z - c[1] * 6); return; }
    if (S.mode === 'attack' && S.tb && tower === S.tb && !tower.invulnerable && !tgt) return setOrder(h, 'attack', S.tb.x, S.tb.z, S.tb.id);
    const back = ranged ? 3.5 : 0.5; let x = S.front.x, z = S.front.z; const g = S.mode === 'attack' && S.tb ? S.tb : { x: 0, z: 0 }; let ex = x - g.x, ez = z - g.z; const el = Math.sqrt(ex * ex + ez * ez) || 1; x += ex / el * back; z += ez / el * back + 0; x += (p.index - 1) * 1.6 * ez / el; z -= (p.index - 1) * 1.6 * ex / el;
    if (!S.frontN) { x = hx; z = hz; } if (x * x + z * z < 36) { x = c[0] * 5; z = c[1] * 5; }
    if ((x - h.x) * (x - h.x) + (z - h.z) * (z - h.z) > 9) setOrder(h, solo && ePow > 5 ? 'move' : 'amove', x, z);
  }
  return {
    teams, push, focus, D, merken,
    /** Nach der Flut: alle Pläne vergessen, jedes Team sammelt sich neu */
    neu() { for (const S of teams) { S.mode = 'center'; S.foe = -1; S.tb = S.threat = S.guards = S.flank = S.muster = null; S.group = 0; S.since = sim.time; S.think = sim.time + S.t * 0.1; S.flankAt = sim.time + D.flankPause; } for (const p of sim.players) if (p) { p.brain.retreat = false; p.brain.think = sim.time; } },
    update() {
      const now = sim.time; for (const S of teams) if (now >= S.think) teamThink(S);
      for (const p of sim.players) if (p && p.ai && p.alive) { spend(p); if (p.heroAlive && now >= p.brain.think) hero(p); if (p.h2?.heroAlive && now >= p.h2.brain.think) hero(p, p.h2); }
    },
  };
}
