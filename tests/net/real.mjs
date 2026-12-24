// Volles Spiel mit der echten Simulation: node tests/net/real.mjs <Spieler> <Minuten> [absturz]; NEU=1 spielt mit Tideshell, Bronzehorn, Dunefang und ihren Volksbefehlen
import assert from 'node:assert/strict'; import { readFile } from 'node:fs/promises';
import { World, startMatch, rng, CATALOG } from './world.mjs'; import { loadData } from '../../game/js/sim/data.js'; import { createSim } from '../../game/js/sim/sim.js';
const n = +process.argv[2] || 4, minutes = +process.argv[3] || 40, crash = process.argv[4] === 'absturz', pct = (a, p) => { const s = [...a].sort((x, y) => x - y); return Math.round(s[Math.floor(s.length * p)] ?? 0); };
const NEU = process.env.NEU ? ['Tideshell', 'Bronzehorn', 'Dunefang', 'Human'] : null;
const data = await loadData(async f => { const s = await readFile(new URL('../../game/data/' + f, import.meta.url), 'utf8'); return NEU && f.endsWith('browser_tuning.json') ? JSON.stringify({ ...JSON.parse(s), neueVoelker: true }) : s; });
const w = new World(n), T = Array.from({ length: n }, (_, i) => w.add('S' + i, { lag: 30 + (370 / Math.max(1, n - 1)) * i, jitter: 30, loss: .01 }));
await startMatch(w, T, m => createSim({ data, seed: m.seed, teamSize: m.teamSize, bridge: m.bridge, players: NEU ? m.players.map(p => { const race = NEU[p.slot / 3 | 0], hs = data.race[race].heroes; return { ...p, race, hero: p.hero && hs[p.slot % hs.length] }; }) : m.players }), { teamSize: n > 8 ? 3 : 2, ai: 'normal' });
console.log(`${n} Menschen, ${T[0].match.players.length} Plätze, Zug ${T[0].session.turnMs} ms`);
T.forEach((t, i) => {
  const r = rng(i + 5), s = t.S = t.session, me = t.match.localSlot; t.room = [...t.t._rooms.values()][0]; t.hash = new Map(); const H = t.sim.hash.bind(t.sim); t.sim.hash = () => { const h = H(); t.hash.set(t.sim.tickCount, h); return h; }; t.ev = 0;
  t.onFrame = () => { t.ev += s.takeEvents().length; if (r() > 2 / 60) return; if (NEU && r() < .25) { const h = t.sim.units.get(t.sim.players[me].heroId), g = [...t.sim.units.values()].find(u => u.team !== Math.floor(me / 3) && !u.dead); s.submit([{ t: 'camp', x: h?.x ?? 0, z: h?.z ?? 0 }, { t: 'camp', off: true }, { t: 'stampede' }, { t: 'tide' }, { t: 'wall' }, { t: 'prey', target: g?.id ?? 0 }, { t: 'buy', item: 'Hero2', hero: data.race[t.sim.players[me].race].heroes[1] }][Math.floor(r() * 7)]); return; } const mine = [...t.sim.units.values()].filter(u => u.slot === me), k = r(), foe = t.sim.barracks.find(b => b.alive && b.team !== Math.floor(me / 3)), x = r() * 100 - 50, z = r() * 100 - 50;
    if (k < .3) s.submit({ t: 'amove', ids: mine.filter(() => r() < .7).map(u => u.id), x: foe?.x ?? 0, z: foe?.z ?? 0 }); else if (k < .4) s.submit({ t: 'move', ids: 'all', x, z }); else if (k < .7) s.submit({ t: 'cast', key: 'QWER'[Math.floor(r() * 4)], x, z }); else if (k < .75 && foe) s.submit({ t: 'attack', ids: 'army', target: foe.id }); else s.submit({ t: 'buy', item: ['Hero', 'Tier', 'Weapon', 'Armor', 'Racial', 'HeroItem'][Math.floor(r() * 6)] }); };
});
const t0 = w.time, c0 = Date.now(), live = () => T.filter(t => !t.closed); let killed = !crash;
w.run(minutes * 60000, () => { if (!killed && w.time - t0 > 60000) { killed = true; w.kill(T[1]); if (n > 4) w.kill(T[4]); } return live().every(t => t.sim.over); });
const L = live(), secs = (w.time - t0) / 1000; w.run(3000);
let compared = 0; for (const [k, h] of L[0].hash) if (L.every(t => t.hash.has(k))) { compared++; assert(L.every(t => t.hash.get(k) === h), 'ungleich bei Schritt ' + k); }
if (L.every(t => t.sim.over)) { assert.equal(new Set(L.map(t => t.sim.hash())).size, 1); assert.equal(new Set(L.map(t => t.sim.winner)).size, 1); }
assert(L.every(t => !['desync', 'removed'].includes(t.S.ended?.reason)));
console.log(`gleich: ${compared} Vergleiche, Schritte ${L[0].sim.tickCount}, vorbei ${L[0].sim.over}, Sieger ${L[0].sim.winner}; ${secs.toFixed(0)} s Spielzeit in ${((Date.now() - c0) / 1000).toFixed(0)} s gerechnet`);
for (const t of L) console.log(`  Verzögerung ${Math.round(t.t.lag)}: Eingabe Median ${pct(t.S.stats.inputLag, .5)} / 95% ${pct(t.S.stats.inputLag, .95)} ms, Ping-Anzeige ${t.S.status.ping}, Stillstände ${t.S.stats.stalls} (${Math.round(t.S.stats.stallMs)} ms), Spitze ${t.S.stats.peakBytes} B, ${(t.room.stats.sent / secs).toFixed(1)}/s, ${Math.round(t.room.stats.bytes / secs)} B/s`);
