// Jede Ecke ein Volk, jede Ecke gleich viele Helden, keiner davon gehört zum Spieler ohne steuerbar zu sein
import test from 'node:test'; import assert from 'node:assert/strict';
import { eckenVoelker, heldenVerteilen, heldFuer } from '../../game/js/shared/aufstellung.js';
import { getData, createSim, TICK } from './lib.mjs';
const data = await getData(), voelker = ['Human', 'Orc'], von = r => data.race[r].heroes; let r = 12345; const zufall = n => (r = (Math.imul(r, 1103515245) + 12345) >>> 0, (r >>> 8) % n), T = s => Math.floor(s / 3);
function partie(size, team, menschen = 1) {
  const race = voelker[zufall(2)], hero = von(race)[zufall(von(race).length)], me = team * 3, fest = { [team]: race }, pl = []; for (let t = 0; t < 4; t++) for (let i = 0; i < size; i++) pl.push({ slot: t * 3 + i, held: t === team && i < menschen ? hero : null });
  const e = eckenVoelker(voelker, fest, zufall), h = heldenVerteilen(pl, e, von, zufall); return { me, race, hero, e, P: pl.map(p => ({ slot: p.slot, race: e[T(p.slot)], hero: h[p.slot], name: 'x' + p.slot, ai: 'normal' })) };
}
test('5000 Aufstellungen: ein Volk je Ecke, gleich viele Helden je Ecke', () => {
  for (let i = 0; i < 5000; i++) { const size = 1 + i % 3, team = zufall(4), m = 1 + zufall(size), a = partie(size, team, m); assert.equal(a.e[team], a.race);
    for (let t = 0; t < 4; t++) { const l = a.P.filter(p => T(p.slot) === t); assert.equal(new Set(l.map(p => p.race)).size, 1); assert.equal(l.filter(p => p.hero).length, m); for (const p of l) if (p.hero) assert.equal(data.heroes[p.hero].Race, p.race); }
    assert.equal(a.P.find(p => p.slot === a.me).hero, a.hero); assert.ok(new Set(a.e).size === 2); }
  assert.equal(heldFuer({ Human: von('Human'), Orc: von('Orc') }, 'Orc', von('Human')[1]), von('Orc')[1]);
});
test('24 Partien: jede Einheit gehört zum Volk ihrer Ecke, höchstens ein Held je Ecke, ab 5:00 zwei', () => {
  let n = 0; for (let i = 0; i < 24; i++) { const size = 1 + i % 3, a = partie(size, i % 4), sim = createSim({ data, seed: i + 1, teamSize: size, players: a.P });
    for (let k = 0; k < 420 / TICK && !sim.over; k++) { sim.tick([]); if (k % 40) continue; const held = [0, 0, 0, 0]; for (const u of sim.units.values()) { n++; assert.equal(u.race, a.e[u.team], `${u.type} in Ecke ${u.team}`); if (u.kind === 'hero') held[u.team]++; if (u.kind === 'hero' && u.team === T(a.me)) assert.equal(u.slot, a.me); } assert.ok(held.every(v => v <= (sim.time < 300 ? 1 : 2))); for (const b of sim.barracks) assert.equal(b.race, a.e[b.team]); } }
  assert.ok(n > 10000);
});
