// Künstliche Schlacht für die Darstellung: Reihen aus vier Ecken treffen sich in der Mitte, kämpfen, sterben, kommen nach.
const T = { Human: ['HU_Footman', 'HU_Crossbow', 'HU_Halberdier', 'HU_RuneGuard', 'HU_Knight', 'HU_Cannon'], Orc: ['OR_Warrior', 'OR_AxeThrower', 'OR_Berserker', 'OR_BoarRider', 'OR_Ogre', 'OR_WarBeast'] };
const HE = ['HE_Captain', 'HE_Warlord', 'HE_StormMage', 'HE_BladeDancer', 'HE_WarPriest', 'HE_Shaman'], RAD = { HU_Knight: .8, HU_Cannon: 1.2, OR_BoarRider: .8, OR_Ogre: .9, OR_WarBeast: 1.6 };
const N = ['Yrsa Falkenhall', 'Gorrak Eberschädel', 'Orvell Sturmrune', 'Shezra Zwillingsklinge', 'Tamrin Lichthammer', 'Urmok Rauchmaske'];
export function fakeSim(n = 288, seed = 5, only = null) {
  let s = seed, id = 1; const rnd = () => (s = (s * 48271) % 2147483647) / 2147483647;
  const sim = { tickCount: 0, time: 0, units: new Map(), barracks: [], players: [], projectiles: new Map(), zones: [], events: [], bridge: { angle: Math.PI / 4, c: Math.SQRT1_2, s: Math.SQRT1_2, state: 'idle', enabled: true }, center: { team: -1, share: [0, 0, 0, 0] } };
  const add = (type, race, team, kind, x, z) => { const slot = team * 3 + (rnd() * 3 | 0), hero = kind === 'hero', d = Math.hypot(x, z) || 1, u = { id: id++, kind, type, race, slot, team, x, z, px: x, pz: z, dx: -x / d, dz: -z / d, radius: hero ? .7 : RAD[type] || .47, hp: 400, maxHp: hero ? 1900 : 400, mana: 260, maxMana: 420, state: 'idle', attackSeq: 0, attackInterval: hero ? 1.6 : 1.4, attackHit: .55, castSeq: 0, castKey: '', buffs: [], level: 7, cool: rnd() * 20 }; u.hp = u.maxHp; sim.units.set(u.id, u); return u; };
  for (let i = 0; i < 12; i++) sim.players[i] = { slot: i, team: i / 3 | 0, name: N[i % 6], hero: HE[i % 6], heroId: 0 };
  for (let t = 0; t < 4; t++) for (let i = 0; i < 3; i++) { const c = [[-1, -1], [1, -1], [1, 1], [-1, 1]][t], p = [[68, 68], [54, 68], [68, 54]][i]; sim.barracks.push({ id: 1e6 + t * 3 + i, slot: t * 3 + i, team: t, race: t & 1 ? 'Orc' : 'Human', x: c[0] * p[0], z: c[1] * p[1], hp: 1, maxHp: 1, tier: i * 2, alive: true }); }
  const ANG = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  const spot = t => { const f = 5 + rnd() * 21, l = (rnd() - .5) * 9, c = ANG[t], k = Math.SQRT1_2; return [c[0] * f * k - c[1] * l * k, c[1] * f * k + c[0] * l * k]; };
  const soldier = t => { const race = t & 1 ? 'Orc' : 'Human', r = rnd(), type = only ? only[t % only.length] : T[race][r < .36 ? 0 : r < .56 ? 1 : r < .74 ? 2 : r < .87 ? 3 : r < .97 ? 4 : 5], [x, z] = spot(t); return add(type, race, t, 'soldier', x, z); };
  for (let i = 0; i < n; i++) soldier(i % 4);
  for (let i = 0; i < 12; i++) { const t = i / 3 | 0, a = (t * 90 + 225 + (i % 3 - 1) * 24) * Math.PI / 180, u = add(HE[t & 1 ? (i % 3) * 2 + 1 : (i % 3) * 2], t & 1 ? 'Orc' : 'Human', t, 'hero', Math.cos(a) * 9, Math.sin(a) * 9); u.slot = i; sim.players[i].heroId = u.id; sim.players[i].hero = u.type; u.hp *= .45 + rnd() * .5; }
  sim.tick = () => {
    sim.tickCount++; sim.time += .05; const ev = sim.events = [], us = [...sim.units.values()];
    for (const u of us) { u.px = u.x; u.pz = u.z; let b = null, bd = 1e9; for (const o of us) if (o.team !== u.team && o.hp > 0) { const d = (o.x - u.x) ** 2 + (o.z - u.z) ** 2; if (d < bd) { bd = d; b = o; } }
      if (!b) continue; const d = Math.sqrt(bd), dx = (b.x - u.x) / d, dz = (b.z - u.z) / d, reach = u.radius + b.radius + .7 + (/Cross|Thrower|Mage|Shaman|Cannon/.test(u.type) ? 7 : 0); u.dx = dx; u.dz = dz; u.cool -= .05;
      if (d > reach) { u.state = 'move'; u.x += dx * .2; u.z += dz * .2; } else { u.state = 'attack'; if (u.cool <= 0) { u.cool = u.attackInterval * (1 + rnd() * .2); u.attackSeq++; u.hitAt = sim.time + u.attackHit; u.tgt = b; ev.push({ type: 'swing', id: u.id, target: b.id }); } }
      if (u.hitAt && sim.time >= u.hitAt) { u.hitAt = 0; const t = u.tgt; if (t.hp > 0) { const crit = u.kind === 'hero' && rnd() < .2, dmg = (u.kind === 'hero' ? 70 : 26) * (crit ? 2 : 1); t.hp -= dmg; ev.push({ type: 'hit', id: u.id, target: t.id, x: t.x, z: t.z, dmg, crit }); if (t.hp <= 0) { if (t.kind === 'hero') t.hp = t.maxHp; else { sim.units.delete(t.id); ev.push({ type: 'death', id: t.id, utype: t.type, race: t.race, team: t.team, slot: t.slot, kind: t.kind, x: t.x, z: t.z, dx: t.dx, dz: t.dz, killer: u.id }); if (u.slot === 0) ev.push({ type: 'gold', slot: 0, amount: 35, x: t.x, z: t.z, reason: 'kill' }); soldier(t.team); } } } }
      for (const o of us) if (o !== u) { const ox = u.x - o.x, oz = u.z - o.z, q = ox * ox + oz * oz, m = u.radius + o.radius; if (q < m * m && q > 1e-6) { const l = Math.sqrt(q), k = (m - l) * .12; u.x += ox / l * k; u.z += oz / l * k; } } }
  };
  return sim;
}
