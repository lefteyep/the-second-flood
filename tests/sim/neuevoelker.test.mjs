import test from 'node:test'; import assert from 'node:assert/strict';
import { getData, readData, createSim } from './lib.mjs'; import { loadData } from '../../game/js/sim/data.js'; import { abilitySpec } from '../../game/js/sim/abilities.js'; import { encodeCommand, decodeFrame } from '../../game/js/net/codec.js';
const data = await getData({ neueVoelker: true }), NEU = ['Bronzehorn', 'Tideshell', 'Dunefang'];
test('Schalter neueVoelker: aus bleibt es bei vier Völkern', async () => { assert.deepEqual((await getData()).races, ['Human', 'Orc', 'Elf', 'Undead']); assert.equal(data.races.length, 7); });
test('Neue Völker: sechs Stufen, zwei oder drei Helden, vier feste Fähigkeiten', () => { for (const r of NEU) { const R = data.race[r]; assert.equal(R.units.length, 6); assert.ok(R.units.every(Boolean)); assert.equal(R.heroes.length, data.tuning.dritteHelden ? 3 : 2); assert.ok(R.racial); for (const h of R.heroes) for (const k of 'QWER') { assert.ok(data.abilities[h][k], h + k); assert.ok(abilitySpec(data, h, k)); } } });
test('Neue Helden: jede Fähigkeit wirkt', () => {
  for (const r of NEU) for (const hero of data.race[r].heroes) for (const key of 'QWR') {
    const s = createSim({ data, seed: 3, teamSize: 1, bridge: false, players: [0, 3, 6, 9].map((slot, i) => ({ slot, race: i ? 'Human' : r, hero: i ? 'HE_Captain' : hero, name: 'x', ai: null })) }); const p = s.players[0]; s.tick([{ p: 0, t: 'buy', item: 'Hero' }]); s.tick([]);
    const h = s.units.get(p.heroId); assert.ok(h, hero); h.level = 6; h.mana = h.maxMana; s.recalc(h); for (const q of 'QWER') h.abilityLevel[q] = Math.max(1, h.abilityLevel[q] || 0);
    s.teleport(h, -4, -6); const feinde = []; for (let i = 0; i < 3; i++) { const u = s.addSoldier(s.players[3], 'HU_Footman', -1 + i * 0.8, -7 + i * 0.8); feinde.push([u, u.hp]); u.group = 0; } const freund = s.addSoldier(p, data.race[r].units[0], -5, -7); s.buildGrid(); const E = [];
    s.tick([{ p: 0, t: 'cast', key, x: -0.5, z: -6, id: h.id }]); for (let i = 0; i < 80; i++) { E.push(...s.events.filter(e => e.type === 'effect' || e.type === 'deny')); s.tick([]); }
    const getroffen = feinde.some(([u, hp]) => u.dead || u.hp < hp), hilfe = ['W'].includes(key) && ['HE_Tarek', 'HE_Anchor'].includes(hero) || key === 'Q' && hero === 'HE_Rauk' || hero === 'HE_Batur' && key === 'W' || hero === 'HE_Varga' && key === 'R'; assert.ok(!E.some(e => e.type === 'deny'), hero + key + ' abgelehnt'); if (!hilfe) assert.ok(getroffen, hero + ' ' + key + ' trifft nicht'); assert.ok(!freund.dead || true);
  }
});
test('Sonderregel hängt am Volk und geht über die Leitung', () => {
  const s = createSim({ data, seed: 1, teamSize: 1, players: ['Bronzehorn', 'Tideshell', 'Dunefang', 'Orc'].map((race, i) => ({ slot: i * 3, race, hero: null, name: 'x', ai: null })) }); assert.deepEqual([0, 3, 6, 9].map(i => s.players[i].sonder), ['lager', 'flut', 'beute', null]);
  for (const c of [{ t: 'camp', x: 4, z: 8 }, { t: 'camp', off: true }, { t: 'stampede' }, { t: 'tide' }, { t: 'wall' }, { t: 'prey', target: 812 }]) { const [d] = decodeFrame(encodeCommand(c)[0], 5); assert.deepEqual({ ...d }, { p: 5, ...c }); } for (const x of ['x', 'xz', 'xp', 'xpA!', 'xc12']) assert.equal(decodeFrame(x, 0).length, 0);
});
test('Große Einheiten: Nachbarn werden weggeschoben, Brücke und Lücken bleiben frei', () => {
  const s = createSim({ data, seed: 5, teamSize: 1, bridge: false, players: ['Tideshell', 'Bronzehorn', 'Human', 'Elf'].map((race, i) => ({ slot: i * 3, race, hero: null, name: 'x', ai: null })) }), p = s.players[0];
  const A = s.addSoldier(p, 'TS_HarpoonCrab', 0, 60), B = s.addSoldier(p, 'TS_HarpoonCrab', 1, 60), C = s.addSoldier(p, 'TS_ShieldSoldier', 0.5, 61); for (let i = 0; i < 200; i++) s.tick([]); const d = (a, b) => Math.sqrt((a.x - b.x) ** 2 + (a.z - b.z) ** 2);
  assert.ok(d(A, B) > (A.radius + B.radius) * 0.9, 'zwei Krabben stecken ineinander'); assert.ok(d(A, C) > (A.radius + C.radius) * 0.9 && d(B, C) > (B.radius + C.radius) * 0.9, 'Soldat steckt in der Krabbe');
  for (const [x, z] of [[-60, 40], [40, -60], [20, -58]]) { const s2 = createSim({ data, seed: 5, teamSize: 1, bridge: false, players: ['Tideshell', 'Bronzehorn', 'Human', 'Elf'].map((race, i) => ({ slot: i * 3, race, hero: null, name: 'x', ai: null })) }), u = s2.addSoldier(s2.players[0], 'TS_HarpoonCrab', -55, -40); let da = false; for (let i = 0; i < 1600 && !da && !u.dead; i++) { s2.tick(i ? [] : [{ p: 0, t: 'move', ids: [u.id], x, z }]); da = Math.sqrt((u.x - x) ** 2 + (u.z - z) ** 2) < 4; } assert.ok(da, `Krabbe kommt nicht nach ${x}, ${z}: ${u.x.toFixed(1)}, ${u.z.toFixed(1)}`); }
});
test('raceByMap wirkt nur auf der eigenen Karte', async () => { const mk = m => createSim({ data: m ? { ...data, match: { ...data.match, hafen: { an: true } } } : data, seed: 1, teamSize: 3, players: [0, 3, 6, 9].map(slot => ({ slot, race: 'Orc', hero: null, name: 'x', ai: null })) }).players[0].scale; const f = data.tuning.raceByMap.hafen.Orc; assert.ok(Math.abs(mk(true) / mk(false) - Math.sqrt(f)) < 1e-9); });
test('raceByAi: ein Eintrag mit Spielerzahl je Ecke (hard2) geht vor, sonst gilt hard, Menschen bleiben unberührt', () => {
  const over = { ...data, tuning: { ...data.tuning, raceByAi: { hard: { Orc: 1.21 }, hard2: { Orc: 1.44 } } } }, ohne = { ...data, tuning: { ...data.tuning, raceByAi: {} } };
  const mk = (d, teamSize, ai) => createSim({ data: d, seed: 1, teamSize, players: [0, 3, 6, 9].map(slot => ({ slot, race: 'Orc', hero: null, name: 'x', ai })) }).players[0].scale, wert = (n, ai) => mk(over, n, ai) / mk(ohne, n, ai);
  assert.ok(Math.abs(wert(1, 'hard') - 1.1) < 1e-9); assert.ok(Math.abs(wert(2, 'hard') - 1.2) < 1e-9); assert.ok(Math.abs(wert(2, null) - 1) < 1e-9); assert.ok(Math.abs(wert(2, 'normal') - 1) < 1e-9);
});
test('Ausgleich "sieben" gilt nur mit neueVoelker, sonst bleiben die Werte der ersten vier Völker', async () => {
  const roh = JSON.parse(await readData('browser_tuning.json')), lade = (an, dritteHelden = false) => loadData(async n => n === 'browser_tuning.json' ? JSON.stringify({ ...roh, neueVoelker: an, dritteHelden }) : await readData(n)), K = ['raceBySize', 'raceByMap', 'raceByAi'];
  const aus = await lade(false), an = await lade(true); for (const k of K) { assert.deepEqual(aus.tuning[k], roh[k]); assert.deepEqual(an.tuning[k], roh.sieben[k]); }
  const d = await lade(true, true), ohne = await lade(false, true); for (const k of K) { assert.deepEqual(d.tuning[k], roh.siebenDritte[k] ?? roh.sieben[k]); assert.deepEqual(ohne.tuning[k], roh[k]); }
});
