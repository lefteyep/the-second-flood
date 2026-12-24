// Ein sehr einfacher Mensch gegen den Computer: node tools/sim/newbie.mjs [n] [groesse] [level]. Er schaut nur seinem Helden zu, zaubert selten und kauft gemächlich das Billigste.
import { getData, createSim, roster } from '../../tests/sim/lib.mjs';
const data = await getData(), [, , n = 20, size = 1, level = 'easy', skill = 'neu'] = process.argv; let won = 0, tm = 0, deaths = 0, out = 0; const good = skill === 'gut';
for (let i = 1; i <= +n; i++) {
  const P = roster(data, { heroCount: 1, size: +size, seed: i, ai: level }); P[0].ai = null; const s = createSim({ data, seed: i, teamSize: +size, players: P }), me = s.players[0]; let k = 0, dead = 0;
  while (!s.over && !s.teamOut[0]) { const c = [], h = s.units.get(me.heroId), t = s.tickCount;
    if (h && t % (good ? 10 : 50) === 0) { const E = s.query(h.x, h.z, 10).filter(u => u.team), low = h.hp < h.maxHp * (good ? 0.3 : 0.2); if (low) c.push({ p: 0, t: 'move', ids: [h.id], x: -62, z: -62 }); else if (E.length && t % (good ? 20 : 100) === 0) c.push({ p: 0, t: 'cast', key: 'QWR'[k++ % 3], x: E[0].x, z: E[0].z, target: E[0].id }); else if (!h.order) { const S = s.brain.teams[0], g = S.front; c.push({ p: 0, t: 'amove', ids: [h.id], x: g.x - 1, z: g.z - 1 }); } }
    if (t % (good ? 60 : 300) === 0) { const L = ['Tier', 'Weapon', 'Armor', 'Racial', 'HeroItem'].filter(x => me.costs[x] != null).sort((a, b) => me.costs[a] - me.costs[b]); if (good && me.costs.Tier != null && me.tier * 2 <= me.weapon + me.armor) L.unshift('Tier'); if (L[0] && me.gold >= me.costs[L[0]]) c.push({ p: 0, t: 'buy', item: L[0] }); }
    s.tick(c); }
  won += s.over && s.winner === 0; out += s.teamOut[0]; tm += s.time / 60; deaths += me.deaths;
}
console.log(`${skill} gegen ${level}, ${size} je Team: gewinnt ${(100 * won / n).toFixed(0)}% von ${n}, Ende im Mittel nach ${(tm / n).toFixed(1)} min, Heldentode ${(deaths / n).toFixed(1)}`);
