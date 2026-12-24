// Ein einzelner gegnerischer Held in der Nähe der Ecke darf nicht das ganze Heer eines Computergegners zu Hause festhalten.
import test from 'node:test'; import assert from 'node:assert/strict';
import { getData, createSim, roster } from './lib.mjs';
test('ein einzelner Held hält kein Heer zu Hause fest', async () => {
  const data = await getData();
  for (const seed of [1, 3]) {
    const sim = createSim({ data, seed, teamSize: 3, players: roster(data, { size: 3, ai: 'hard', seed, heroCount: 1 }) }); let still = 0, max = 0;
    while (!sim.over && sim.time < 780) {
      sim.tick([]); if (sim.time < 240) continue; const b = sim.barracks.find(b => b.team === 1 && b.alive); if (!b) break;
      const held = [...sim.units.values()].find(u => u.kind === 'hero' && u.team === 0 && !u.dead); if (!held) { still = 0; continue; }
      held.x = Math.sign(b.x) * 29; held.z = Math.sign(b.z) * 55; held.order = null; held.m.stun = 1; // steht reglos außerhalb der Reichweite der Wachen
      if (sim.tickCount % 20) continue; let n = 0, weg = 0; for (const u of sim.units.values()) if (u.team === 1 && u.kind === 'soldier') { n++; if (Math.abs(u.x - b.x) + Math.abs(u.z - b.z) > 70) weg++; }
      still = n >= 15 && weg < n * 0.15 ? still + 1 : 0; if (still > max) max = still;
    }
    assert.ok(max < 45, `Startwert ${seed}: Heer ${max} s zu Hause`);
  }
});
