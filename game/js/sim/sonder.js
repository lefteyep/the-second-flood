// Sonderregeln der neuen Völker. Sie hängen am Volk (SONDER_VOLK); players[].sonder = 'lager' | 'flut' | 'beute' | 'saeulen' | null geht vor (Versuche).
// Ohne sonder ändert sich am Spiel nichts. Alle Zahlen sind Startwerte und lassen sich in browser_tuning.json unter "sonder" ändern.
import { MAP, CORNERS, OBSTACLES } from '../shared/map.js';
import { inCanyon } from './nav.js';
import { merge } from './data.js';

export const SONDER_VOLK = { Bronzehorn: 'lager', Tideshell: 'flut', Dunefang: 'beute' };
export const SONDER = {
  lager: { hp: 700, armor: 4, cooldown: 40, range: 6, foe: 25, center: false, team: true, heal: 0, healRadius: 9, spawn: true, bounty: 90, when: 'angriff', walk: true, walkHp: 900, walkSpeed: 3, behind: 9, walkHeal: 0.006, back: 60 }, // walk = das Lager zieht auf einem Riesenochsen mit dem Heer; aufgebaut (camp) steht es und schickt die Wellen
  sturm: { on: true, cooldown: 35, radius: 10, dur: 3, speed: 1.6, bonus: 1, shove: 0.8 }, // Ochsensturm: erster Treffer jedes Reiters
  wand: { on: true, cooldown: 40, radius: 9, dur: 5, take: 0.8, speed: 0.6 }, // Schildwall der Seeleute // foe = Mindestabstand zu fremden Kasernen, team = auch Wellen der Mitspieler, heal = Leben je s als Anteil
  saeulen: { life: 8, max: 12, radius: 0.5, block: true, gap: 1.6, damage: 10, perLevel: 2, splash: 2.4, range: 10, area: 4, cooldown: 12 },
  flut: { period: 30, push: 0.3, heavy: 1 / 3, perSecond: 0.9, call: true, callCd: 45, carry: 1, flood: true, ebb: true, ranged: true, beine: 8 },
  beute: { bonus: 0.24, sides: 5, near: 3.4, time: 12, heal: 0.02, healRadius: 9, slow: 0.85, slowDur: 4, cooldown: 6, range: 16, pull: 3 },
};
const d2 = (a, b) => (a.x - b.x) * (a.x - b.x) + (a.z - b.z) * (a.z - b.z);

export function createSonder(sim) {
  const P = merge(Object.fromEntries(Object.entries(SONDER).map(([k, v]) => [k, { ...v }])), sim.data.tuning.sonder || {}), L = P.lager, S = P.saeulen, F = P.flut, B = P.beute, R = P.sturm, W = P.wand;
  const pl = sim.players.filter(p => p?.sonder), any = k => pl.some(p => p.sonder === k), of = (p, k) => p?.sonder === k; if (!pl.length) return null;
  const st = {}; for (const p of pl) st[p.slot] = { use: 0, waves: 0, campWaves: 0, campTime: 0, campLost: 0, walk: 0, pillars: 0, forced: 0, shatter: 0, dmg: 0, shoves: 0, hits: 0, fell: 0, missed: 0, bonus: 0, bonusN: 0, healed: 0 };
  const camps = {}, ox = {}, oxAt = {}, ready = {}, ready2 = {}, pillars = [], prey = {}, tide = {}; for (const p of pl) { ready[p.slot] = 0; ready2[p.slot] = 0; oxAt[p.slot] = 5; if (of(p, 'flut')) tide[p.team] ??= { flood: false, next: F.period }; }
  const hasP = any('saeulen') && S.block, heroOf = p => p.heroAlive ? sim.units.get(p.heroId) : null;

  // ---- Lager ----
  function campOk(p, x, z) { const r2 = x * x + z * z; if (inCanyon(x, z)) return false; if (!L.center && r2 < MAP.canyonOuter * MAP.canyonOuter) return false; for (const b of sim.barracks) if (b.alive && b.team !== p.team && d2(b, { x, z }) < L.foe * L.foe) return false; return true; }
  function placeCamp(p, x, z) {
    const h = heroOf(p); if (!h) return sim.deny(p.slot, 'dead'); if (sim.time < ready[p.slot]) return sim.deny(p.slot, 'cd'); if (d2(h, { x, z }) > L.range * L.range || !campOk(p, x, z)) return sim.deny(p.slot, 'target');
    if (L.walk) { const o = ox[p.slot]; if (!o || o.dead) return sim.deny(p.slot, 'dead'); if (d2(o, h) > 400 || !campOk(p, o.x, o.z)) return sim.deny(p.slot, 'target'); camps[p.slot] = o; o.fixed = true; o.pitched = true; ready[p.slot] = sim.time + L.cooldown; st[p.slot].use++; sim.ev({ type: 'campPitch', id: o.id, slot: p.slot, x: o.x, z: o.z }); return true; }
    const old = camps[p.slot]; if (old && !old.dead) sim.kill(old, null, true);
    const u = sim.base('summon', 'SU_Lager', p, x, z, { Name: 'SU_Lager', Radius: 1.4, Range: 0, Bounty: L.bounty, XP: 20, DamageType: 'Normal' }); u.maxHp = u.hp = L.hp * (1 + 0.25 * p.tier); u.armor = L.armor; u.armorType = 'Fortified'; u.fixed = true; u.melee = false; u.camp = true; u.owner = h.id;
    sim.put(u); camps[p.slot] = u; ready[p.slot] = sim.time + L.cooldown; st[p.slot].use++; return true;
  }
  function fold(p) { const c = camps[p.slot]; if (!c || c.dead) return; if (L.walk) { c.fixed = false; c.pitched = false; sim.ev({ type: 'campPack', id: c.id, slot: p.slot }); } else sim.kill(c, null, true); camps[p.slot] = null; st[p.slot].folds = (st[p.slot].folds || 0) + 1; return true; } // Lager abbrechen: Wellen kommen wieder zu Hause heraus
  const campFor = p => { let c = camps[p.slot]; if (!c && L.team) for (const q of sim.players) if (q && q.team === p.team && camps[q.slot]) c = camps[q.slot]; return c && !c.dead ? c : null; };
  function spawn(p, i) { // null = wie immer an der Kaserne
    if (!of(p, 'lager') || !L.spawn) return null; const c = campFor(p); if (!c) return null; const l = Math.sqrt(c.x * c.x + c.z * c.z) || 1, nx = -c.x / l, nz = -c.z / l, s = (i % 4 - 1.5) * 1.5; return { x: c.x + nx * 2.8 - nz * s, z: c.z + nz * 2.8 + nx * s };
  }

  function newOx(p) { const h = heroOf(p); if (!h) return; const q = sim.spawnPos(p, 5), u = sim.base('summon', 'SU_Zeltochse', p, q.x, q.z, { Name: 'SU_Zeltochse', Radius: 1.9, Range: 0, Bounty: L.bounty, XP: 20, DamageType: 'Normal' }); u.maxHp = u.hp = L.walkHp * (1 + 0.25 * p.tier); u.armor = L.armor; u.armorType = 'Heavy'; u.speed = L.walkSpeed; u.melee = false; u.camp = true; u.owner = h.id; sim.put(u); ox[p.slot] = u; }
  function walk(u) { // zieht hinter der eigenen Front her, bleibt nie auf der Brücke stehen, wenn sie warnt
    if (u.fixed) { u.want = false; u.state = 'idle'; return; } const f = sim.brain.teams[u.team].front, h = sim.units.get(sim.players[u.slot].heroId) ?? f, c = CORNERS[u.team], l = Math.sqrt(0.5), x = (f.x + h.x) / 2 + c[0] * l * L.behind, z = (f.z + h.z) / 2 + c[1] * l * L.behind; u.state = sim.go(u, x, z, 3) ? 'idle' : 'move'; if (u.state === 'idle') u.want = false; }

  // ---- Ochsensturm und Schildwall ----
  function rush(p) { const h = heroOf(p); if (!h) return sim.deny(p.slot, 'dead'); if (sim.time < ready2[p.slot]) return sim.deny(p.slot, 'cd'); ready2[p.slot] = sim.time + R.cooldown; st[p.slot].rush = (st[p.slot].rush || 0) + 1; const ids = []; for (const u of sim.query(h.x, h.z, R.radius)) if (u.team === p.team && u.kind === 'soldier' && u.melee && !u.siege) { u.rush = sim.time + R.dur; ids.push(u.id); sim.addBuff(u, 'stampede', R.dur, { spd: R.speed }, h); } sim.ev({ type: 'stampede', slot: p.slot, ids, x: h.x, z: h.z }); return true; }
  function wall(p) { const h = heroOf(p); if (!h) return sim.deny(p.slot, 'dead'); if (sim.time < ready2[p.slot]) return sim.deny(p.slot, 'cd'); ready2[p.slot] = sim.time + W.cooldown; st[p.slot].wall = (st[p.slot].wall || 0) + 1; const ids = []; for (const u of sim.query(h.x, h.z, W.radius)) if (u.team === p.team && u.kind === 'soldier' && u.melee && !u.siege) { ids.push(u.id); sim.addBuff(u, 'shieldwall', W.dur, { take: W.take, spd: W.speed }, h); } sim.ev({ type: 'shieldwall', slot: p.slot, ids, x: h.x, z: h.z, until: sim.time + W.dur }); return true; }

  // ---- Salzsäulen ----
  function walls(q) { const w = [], g = S.gap + S.radius, r = Math.sqrt(q.x * q.x + q.z * q.z); // was neben einer Säule den Weg begrenzt
    if (r > MAP.discRadius && r < MAP.canyonOuter) { const b = sim.bridge, u = q.x * b.c + q.z * b.s, v = -q.x * b.s + q.z * b.c, k = Math.abs(u) > Math.abs(v) ? v : u; if (MAP.armHalfWidth - k < g) w.push('a'); if (MAP.armHalfWidth + k < g) w.push('b'); }
    else { if (r <= MAP.discRadius) { if (r - MAP.fountainRadius < g) w.push('brunnen'); if (MAP.discRadius - r < g) w.push('rand'); } else { if (r - MAP.canyonOuter < g) w.push('schlucht'); if (MAP.walkHalf - Math.abs(q.x) < g) w.push('x'); if (MAP.walkHalf - Math.abs(q.z) < g) w.push('z'); for (let i = 0; i < OBSTACLES.length; i++) { const o = OBSTACLES[i], R = o.r + g; if (d2(o, q) < R * R) w.push('o' + i); } for (const o of sim.barracks) { const R = MAP.barracksRadius + g; if (d2(o, q) < R * R) w.push('k' + o.id); } } }
    return w; }
  function chainBlocks(q) { // hängt q mit Säulen zusammen, die zwei Begrenzungen verbinden oder einen Ring schließen? Dann Kette zurückgeben
    const seen = [q], W = new Set(walls(q)), g = (S.gap + 2 * S.radius) * (S.gap + 2 * S.radius); let links = 0; for (let i = 0; i < seen.length; i++) for (const o of pillars) if (!o.gone && o !== seen[i] && d2(o, seen[i]) < g) { links++; if (!seen.includes(o)) { seen.push(o); for (const w of walls(o)) W.add(w); } }
    return W.size > 1 || (seen.length > 7 && links / 2 >= seen.length * 1.5) ? seen : null; }
  const drop = (q, why = 'time') => { if (q.gone) return; q.gone = true; sim.ev({ type: 'pillarGone', id: q.id, x: q.x, z: q.z, why }); }; // why: time, limit, gap, shatter
  function fallen(u, p) {
    if (!of(p, 'saeulen') || u.kind !== 'soldier' || u.siege) return; const own = pillars.filter(q => q.slot === p.slot && !q.gone); if (own.length >= S.max) drop(own[0], 'limit');
    const q = { id: sim.nextId++, slot: p.slot, team: p.team, x: u.x, z: u.z, dx: u.dx, dz: u.dz, utype: u.type, until: sim.time + S.life, gone: false }; pillars.push(q); st[p.slot].pillars++; sim.ev({ type: 'pillar', id: q.id, unit: u.id, utype: u.type, slot: p.slot, x: q.x, z: q.z, dx: q.dx, dz: q.dz, until: q.until });
    if (S.block) for (let n = 0; n < 40; n++) { const c = chainBlocks(q); if (!c) break; let o = c[0]; for (const x of c) if (x.until < o.until || (x.until === o.until && x.id < o.id)) o = x; drop(o, 'gap'); st[p.slot].forced++; if (o === q) break; }
  }
  function collide(u) { // sanft aus Säulen schieben
    if (!hasP || u.fixed) return; for (const q of pillars) { if (q.gone) continue; const dx = u.x - q.x, dz = u.z - q.z, R = S.radius + u.radius * 0.9, k = dx * dx + dz * dz; if (k >= R * R) continue; const l = Math.sqrt(k), m = Math.min(R - l, 0.16); if (l < 0.02) { u.x += u.id & 1 ? m : -m; } else { u.x += dx / l * m; u.z += dz / l * m; } } }
  function shatter(p, x, z) {
    const h = heroOf(p); if (!h) return sim.deny(p.slot, 'dead'); if (sim.time < ready[p.slot]) return sim.deny(p.slot, 'cd'); if (d2(h, { x, z }) > S.range * S.range) return sim.deny(p.slot, 'target');
    const l = pillars.filter(q => !q.gone && q.team === p.team && d2(q, { x, z }) < S.area * S.area); if (!l.length) return sim.deny(p.slot, 'target'); ready[p.slot] = sim.time + S.cooldown; st[p.slot].use++; const dmg = (S.damage + S.perLevel * h.level) * sim.power(h);
    for (const q of l) { if (q.gone) continue; drop(q, 'shatter'); st[p.slot].shatter++; for (const o of sim.query(q.x, q.z, S.splash)) if (o.team !== p.team) { st[p.slot].dmg += sim.hurt(o, dmg, 'Magic', h, { spell: true }); if (sim.over) return true; } } return true;
  }

  // ---- Gezeiten ----
  function flow(u, src) { const p = sim.players[src.slot]; if (!of(p, 'flut') || u.fixed || u.kind === 'barracks' || u.dead) return; const t = tide[p.team], x = u.x - src.x, z = u.z - src.z, l = Math.sqrt(x * x + z * z); st[p.slot].hits++; if (l < 0.3) return;
    if (t.flood ? !F.flood : !F.ebb) return; if (t.flood && F.ranged && src.melee && src.kind !== 'hero') return; // Flut: nur Fernkämpfer und Held schieben, sonst schlägt der Nahkampf ins Leere
    if (!t.flood && l < u.radius + src.radius + 0.5) return; const now = sim.time; if (!(u.flowT > now - 1)) { u.flowT = now; u.flowN = 0; } const n = Math.min(F.push * (u.kind === 'hero' || u.siege ? F.heavy : 1), F.perSecond - u.flowN); if (n <= 0.01) return; u.flowN += n; st[p.slot].shoves += n; const s = t.flood ? n / l : -Math.min(n, l - u.radius - src.radius) / l; sim.shove(u, x * s, z * s); if (t.flood && F.carry && src.melee && src.kind !== 'hero' && !src.fixed && !src.dead) sim.shove(src, x * s * F.carry, z * s * F.carry); } // die Strömung trägt den eigenen Nahkämpfer mit, sonst verliert er sein Ziel
  const gewendet = team => { for (const h of sim.heroes(team)) if (h.passive?.seebeine) sim.addBuff(h, 'flutkraft', F.beine, { flutkraft: h.passive.seebeine }, h); }; // Alte Seebeine: nach jedem Wechsel kurz mehr Schaden
  function callTide(p) { if (!F.call) return; if (sim.time < ready[p.slot]) return sim.deny(p.slot, 'cd'); const t = tide[p.team]; t.flood = !t.flood; t.next = sim.time + F.period; ready[p.slot] = sim.time + F.callCd; st[p.slot].use++; sim.ev({ type: 'tide', team: p.team, flood: t.flood }); gewendet(p.team); return true; }

  // ---- Beute ----
  function mark(p, id) { const t = sim.units.get(id); if (!t || t.dead || t.team === p.team || t.fixed || t.m.invul || sim.hidden(t)) return sim.deny(p.slot, 'target'); if (sim.time < ready[p.slot]) return sim.deny(p.slot, 'cd'); if (!sim.list.some(u => !u.dead && u.team === p.team && d2(u, t) < B.range * B.range)) return sim.deny(p.slot, 'target');
    prey[p.team] = { id, slot: p.slot, until: sim.time + B.time, bonus: 0, sides: 0 }; ready[p.slot] = sim.time + B.cooldown; st[p.slot].use++; sim.ev({ type: 'prey', team: p.team, target: id, until: sim.time + B.time }); return true; }
  function sidesOf(t, team) { let m = 0; for (const u of sim.query(t.x, t.z, B.near)) if (u.team === team && !u.fixed) { const x = u.x - t.x, z = u.z - t.z, a = Math.abs(x), b = Math.abs(z); m |= 1 << (a > b * 2.414 ? (x > 0 ? 0 : 4) : b > a * 2.414 ? (z > 0 ? 2 : 6) : x > 0 ? (z > 0 ? 1 : 7) : z > 0 ? 3 : 5); } let n = 0; for (; m; m &= m - 1) n++; return n; }

  return {
    P, st, ox, walk, rush, wall, pillars, prey, camps, tide, ready, ready2, campOk, placeCamp, spawn, fallen, collide, flow, sidesOf, hasP,
    preyOf: team => prey[team]?.id ?? 0,
    command(p, c) { if (!p.sonder) return; const ok = Number.isFinite(c.x) && Number.isFinite(c.z); if (c.t === 'camp' && of(p, 'lager') && ok) placeCamp(p, c.x, c.z); else if (c.t === 'camp' && of(p, 'lager') && c.off) fold(p); else if (c.t === 'shatter' && of(p, 'saeulen') && ok) shatter(p, c.x, c.z); else if (c.t === 'tide' && of(p, 'flut')) callTide(p); else if (c.t === 'stampede' && of(p, 'lager') && R.on) rush(p); else if (c.t === 'wall' && of(p, 'flut') && W.on) wall(p); else if (c.t === 'prey' && of(p, 'beute')) mark(p, c.target); },
    amount(u, src, amt, spell) { if (src.rush && !spell) { if (src.rush > sim.time && u.kind !== 'barracks') { const s = st[src.slot]; if (s) { s.dmg += amt * R.bonus; s.rushHits = (s.rushHits || 0) + 1; } amt *= 1 + R.bonus; const x = u.x - src.x, z = u.z - src.z, l = Math.sqrt(x * x + z * z) || 1, k = R.shove * (u.kind === 'hero' || u.siege ? F.heavy : 1) / l; if (!u.fixed) { sim.shove(u, x * k, z * k); sim.shove(src, x * k, z * k); } } src.rush = 0; } const q = prey[src.team]; if (!q || q.id !== u.id || src.kind === 'barracks') return amt; const f = 1 + q.bonus; st[q.slot].dmg += amt * (f - 1); return amt * f; },
    dead(u, k) { const p = sim.players[u.slot]; fallen(u, p); for (const t in prey) { const q = prey[t]; if (!q || q.id !== u.id) continue; prey[t] = null; if (k && k.team === +t) { st[q.slot].fell++; for (const v of sim.query(u.x, u.z, B.healRadius)) if (v.team === +t && !v.fixed) { const h = Math.min(v.maxHp - v.hp, v.maxHp * B.heal * (v.kind === 'hero' ? 0.5 : 1)); st[q.slot].healed += h; sim.heal(v, h, null, true); } } } if (u.camp) st[u.slot].campLost++; },
    rotate(rot, dir, on) { for (const q of pillars) if (on(q)) { rot(q); dir(q); } },
    update() {
      const now = sim.time;
      for (const t in tide) if (now >= tide[t].next) { tide[t].flood = !tide[t].flood; tide[t].next += F.period; sim.ev({ type: 'tide', team: +t, flood: tide[t].flood }); gewendet(+t); }
      let k = 0; for (const q of pillars) { if (!q.gone && q.until <= now) drop(q); if (!q.gone) pillars[k++] = q; } pillars.length = k;
      for (const t in prey) { const q = prey[t]; if (!q) continue; const u = sim.units.get(q.id); if (!u || u.dead) { prey[t] = null; continue; } if (sim.tickCount % 5 === 0) { q.sides = sidesOf(u, +t); q.bonus = B.bonus * Math.min(1, Math.max(0, q.sides - 1) / (B.sides - 1)); st[q.slot].bonus += q.bonus; st[q.slot].bonusN++; }
        if (now >= q.until) { prey[t] = null; st[q.slot].missed++; for (const v of sim.query(u.x, u.z, 14)) if (v.team === +t && v.kind !== 'hero') sim.addBuff(v, 'slow', B.slowDur, { spd: B.slow }, u); } }
      if (L.walk) for (const p of pl) if (of(p, 'lager') && p.hero && p.alive) { const o = ox[p.slot]; if (o && !o.dead) { if (sim.tickCount % 10 === 0) { const rate = o.pitched ? L.walkHeal * 2 : L.walkHeal; for (const u of sim.query(o.x, o.z, L.healRadius)) if (u.team === o.team && u !== o) { const h = Math.min(u.maxHp - u.hp, u.maxHp * rate * 0.5); st[p.slot].healed += h; sim.heal(u, h, null, true); } } } else { if (o) { ox[p.slot] = null; camps[p.slot] = null; oxAt[p.slot] = now + L.back; } else if (now >= oxAt[p.slot]) newOx(p); } }
      for (const s in camps) { const c = camps[s]; if (!c || c.dead) continue; st[s].campTime += 1 / 20; if (L.heal && sim.tickCount % 10 === 0) for (const u of sim.query(c.x, c.z, L.healRadius)) if (u.team === c.team && !u.fixed) { const h = Math.min(u.maxHp - u.hp, u.maxHp * L.heal * 0.5); st[s].healed += h; sim.heal(u, h, null, true); } }
    },
    // Computergegner: benutzt dieselben Befehle wie ein Mensch
    think(p, h, A, S1, E, FF) {
      if (!p.sonder || sim.rng.next() > A.cast) return; const r = p.sonder;
      if (r === 'lager') { const c = camps[p.slot]; if (c && !c.dead && (S1.threat || (S1.mode !== 'attack' && L.when === 'angriff'))) return fold(p); if (S1.threat || (L.when === 'angriff' && S1.mode !== 'attack')) return; }
      if (sim.time >= ready2[p.slot]) { let a = 0, w = 0, e = 0, mel = 0, far = 0; for (const u of FF) { if (u.kind === 'soldier' && u.melee) a++; w += u.def.Bounty || 40; } for (const u of E) if (!u.fixed) { e += u.def.Bounty || 40; if (u.melee) mel++; const d = d2(u, h); if (d > 9 && d < 144) far++; }
        if (r === 'lager' && R.on && a >= 4 && far >= 3) rush(p); else if (r === 'flut' && W.on && a >= 4 && E.length >= 5 && e > w * 0.8) wall(p); }
      if (sim.time < ready[p.slot]) return;
      if (r === 'lager' && L.walk) { const o = ox[p.slot]; if (!o || o.dead || o.pitched || !S1.tb || S1.mode !== 'attack' || d2(o, S1.tb) > 46 * 46 || h.hp < h.maxHp * 0.35 || !campOk(p, o.x, o.z)) return; placeCamp(p, h.x, h.z); }
      else if (r === 'lager') { let foes = 0; for (const u of E) if (!u.fixed) foes++; if (foes > 2 || h.hp < h.maxHp * 0.35) return; const goal = S1.mode === 'attack' && S1.tb ? S1.tb : { x: 0, z: 0 }, q = { x: h.x, z: h.z }; if (!campOk(p, q.x, q.z)) return;
        const c = camps[p.slot], b = sim.bById.get(p.barracksId), from = c && !c.dead ? c : b, gain = Math.sqrt(d2(from, goal)) - Math.sqrt(d2(q, goal)); // lohnt sich nur, wenn die Wellen deutlich näher am Ziel stehen
        const best = S1.mode === 'attack' ? Math.sqrt(d2(q, goal)) < 44 : Math.sqrt(d2(q, goal)) < MAP.canyonOuter + 6; if (gain > (c && !c.dead ? 25 : 18) && best) placeCamp(p, q.x, q.z); }
      else if (r === 'saeulen') { let b = null, bs = 0; for (const q of pillars) { if (q.gone || q.team !== p.team || d2(q, h) > S.range * S.range) continue; let s = 0; for (const o of pillars) if (!o.gone && o.team === p.team && d2(o, q) < S.area * S.area) for (const u of E) if (d2(u, o) < (S.splash + u.radius) * (S.splash + u.radius)) s += u.kind === 'hero' ? 2 : 1; if (s > bs) { bs = s; b = q; } } if (b && bs >= A.cluster + 1) shatter(p, b.x, b.z); }
      else if (r === 'flut' && F.call) { const t = tide[p.team]; if (t.next - sim.time < 10 || E.length < 4) return; let shot = 0, mel = 0, w = 0, e = 0; for (const u of E) { if (u.melee) mel++; else shot++; e += u.def.Bounty || 40; } for (const u of FF) w += u.def.Bounty || 40; const flood = w < e * 0.7; /* unterlegen: Feinde auf Abstand halten, sonst heranziehen */ if (flood !== t.flood) callTide(p); }
      else if (r === 'beute' && !prey[p.team]) { if (sim.time < (p.brain.mark || 0)) return; p.brain.mark = sim.time + 2.5 + 3 * sim.rng.next(); /* Bedenkzeit wie bei einem Menschen */ let b = null, bs = 0; for (const u of E) { if (u.fixed || u.camp) continue; let n = 0; for (const v of FF) if (v.melee && d2(v, u) < 49) n++; if (n < 3) continue; const s = (u.kind === 'hero' ? 4 : u.def.Bounty / 40) * Math.min(1, n * 330 / u.hp) * (0.6 + 0.4 * sidesOf(u, p.team) / 5); if (s > bs) { bs = s; b = u; } } if (b) mark(p, b.id); }
    },
  };
}
