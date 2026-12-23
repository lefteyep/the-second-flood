// Gleiche Truppen gegeneinander, ohne Helden: node tools/sim/duel.mjs [n]. Zeigt Überlebende in Prozent (positiv = erstes Volk siegt)
import { getData, createSim, roster } from '../../tests/sim/lib.mjs';
const data = await getData(), n = +(process.argv[2] || 12), R = data.races, reps = 10;
for (let a = 0; a < R.length; a++) for (let b = a + 1; b < R.length; b++) { const line = [];
  for (let t = 0; t < 5; t++) { let sum = 0; for (let k = 0; k < reps; k++) { const s = createSim({ data, seed: k + 1, teamSize: 1, bridge: false, players: roster(data, { size: 1, races: [R[a], R[b], R[a], R[b]] }) }); s.M = { ...s.M, spawnInterval: 1e9, startGold: 0, barracksInvulnerableUntil: 1e9 }; s.waveAt = 1e9; s.T.openingUnits = 0; s.T.heroAutoBuy = false; for (const p of s.players) if (p) { p.gold = 0; p.ai = null; } s.tick([]);
      const [x, y] = k % 2 ? [0, 1] : [1, 0], V = [0, 0]; for (let i = 0; i < n; i++) for (const [w, p] of [[0, x], [1, y]]) { const P = s.players[p * 3 + 0]; const race = w === 0 ? R[a] : R[b]; if (P.race !== race) { P.race = race; P.spec = s.players.find(q => q && q.race === race && q !== P)?.spec ?? P.spec; } const u = s.addSoldier(P, data.race[race].units[i % 2 ? t : 0], (p ? 6 : -6) + (p ? 1 : -1) * Math.floor(i / 6) * 1.2, -11.5 + (i % 6 - 2.5) * 1.1); V[w] += 0; u.order = { k: 'amove', x: p ? -5 : 5, z: -10, sx: p ? -5 : 5, sz: -10 }; }
      const c0 = s.list.length; let g = 0; const own = w => s.list.filter(u => !u.dead && u.kind === 'soldier' && u.race === (w ? R[b] : R[a])).length; while (g++ < 2400 && own(0) && own(1)) s.tick([]); sum += (own(0) - own(1)) / n; }
    line.push((100 * sum / reps).toFixed(0)); }
  console.log(R[a], 'gegen', R[b], 'Stufe 0..4:', line.join('  ')); }
