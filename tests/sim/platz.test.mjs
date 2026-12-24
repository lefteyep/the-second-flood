// Kämpfer stehen nicht ineinander: viele Angreifer um einen Helden bilden einen Ring, der Rest wartet dahinter
import test from 'node:test'; import assert from 'node:assert/strict'; import { getData, createSim, roster } from './lib.mjs';
const data = await getData();
const kampf = (typ, n) => {
  const s = createSim({ data, seed: 5, teamSize: 1, bridge: false, players: roster(data, { size: 1, ai: null, seed: 5, heroCount: 1 }) }); s.waveAt = 1e9; for (const u of [...s.list]) s.kill(u, null, true);
  const [a, b] = s.players.filter(Boolean), z = s.addSoldier(b, 'OR_Ogre', 0, 60); z.hp = z.maxHp = 1e7; z.order = { k: 'hold', x: 0, z: 60 };
  const L = []; for (let i = 0; i < n; i++) { const u = s.addSoldier(a, typ, -9 - i % 3 * 1.6, 54 + i * 0.9); u.hp = u.maxHp = 1e6; u.order = { k: 'attack', target: z.id, x: 0, z: 60 }; L.push(u); }
  let paare = 0, eng = 0, dran = 0, k = 0, weg = 0; for (let i = 0; i < 300; i++) { s.tick([]); if (i < 200) continue; k++; for (const u of L) { if (u.state === 'attack') dran++; weg += Math.abs(u.x - u.px) + Math.abs(u.z - u.pz); for (const o of [...L, z]) if (o.id > u.id || o === z) { const d = Math.sqrt((u.x - o.x) ** 2 + (u.z - o.z) ** 2) / (u.radius + o.radius); if (d < 1.4) { paare++; if (d < 0.85) eng++; } } } }
  return { eng: eng / Math.max(1, paare), dran: dran / k, weg: weg / k / n, wo: L.map(u => [u.id, u.x, u.z]) };
};
test('Ring um ein Ziel: niemand steht im anderen, genug kommen heran, der Rest wartet ruhig', () => {
  for (const [typ, n, min] of [['HU_Footman', 16, 8], ['OR_Warrior', 14, 6], ['HU_Knight', 8, 5]]) { const r = kampf(typ, n); assert.ok(r.eng < 0.05, `${typ} eng ${r.eng}`); assert.ok(r.dran >= min, `${typ} kämpfen ${r.dran}`); assert.ok(r.weg < 0.06, `${typ} unruhig ${r.weg}`); assert.deepEqual(kampf(typ, n).wo, r.wo); }
});
