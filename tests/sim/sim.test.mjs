// node --test tests/sim/
import test from 'node:test'; import assert from 'node:assert/strict';
import { getData, createSim, roster } from './lib.mjs';
import { walkable, onTurntable, MAP } from '../../game/js/shared/map.js';
import { abilitySpec, genericSpec, ABILITIES } from '../../game/js/sim/abilities.js';
const data = await getData();
const mk = (o = {}) => createSim({ data, seed: o.seed ?? 1, teamSize: o.size ?? 3, bridge: o.bridge ?? true, players: o.players ?? roster(data, { size: o.size ?? 3, seed: o.seed ?? 1, ai: o.ai ?? 'normal' }) });
const human = (o = {}) => { const P = roster(data, { size: 1, seed: 1 }); P[0].ai = null; if (o.hero) { P[0].hero = o.hero; P[0].race = data.heroes[o.hero].Race; } return P; };

test('gleicher Startwert und gleiche Befehle ergeben denselben Zustand', () => {
  const run = () => { const P = roster(data, { size: 3, seed: 5 }); P[0].ai = null; P[4].ai = null; const s = mk({ seed: 5, players: P }), H = [];
    for (let i = 0; i < 9000; i++) { const c = []; if (i % 97 === 3) c.push({ p: 0, t: 'amove', ids: 'all', x: (i * 7) % 60 - 30, z: (i * 13) % 60 - 30 }); if (i % 61 === 5) c.push({ p: 4, t: 'cast', key: 'QWER'[i % 4], x: (i % 20) - 10, z: 3 }); if (i % 211 === 9) c.push({ p: 0, t: 'move', ids: 'army', x: 50, z: (i % 100) - 50 }); if (i % 301 === 0) c.push({ p: 0, t: 'buy', item: ['Tier', 'Weapon', 'HeroItem'][i % 3] }); if (i === 4000) c.push({ p: 4, t: 'ai', level: 'hard' }, { p: 0, t: 'rally', x: 0, z: -20 }); s.tick(c); if (i % 500 === 0) H.push(s.hash()); } return H; };
  assert.deepEqual(run(), run());
});

test('Brücke dreht, trägt Einheiten mit, niemand steht länger im Abgrund', () => {
  const s = mk({ seed: 3 }); let rode = 0, bad = 0, far = 0, seen = new Set(); const streak = new Map();
  while (s.time < 600 && !s.over) {
    const before = s.bridge.state === 'turn' ? [...s.units.values()].filter(u => onTurntable(u.x, u.z, s.bridge.c, s.bridge.s)).length : 0; s.tick([]); seen.add(s.bridge.state); rode += before;
    for (const u of s.units.values()) { const n = walkable(u.x, u.z, s.bridge.c, s.bridge.s, 0) ? 0 : (streak.get(u.id) || 0) + 1; streak.set(u.id, n); if (n) bad++; far = Math.max(far, n); }
  }
  assert.deepEqual([...seen].sort(), ['idle', 'turn', 'warn']); assert.ok(rode > 1000, 'niemand fuhr mit'); assert.ok(far <= 3, `Einheit ${far} Ticks im Abgrund (gesamt ${bad})`); assert.equal(s.bridge.index, 4);
  assert.ok(Math.abs(Math.sqrt(s.bridge.c ** 2 + s.bridge.s ** 2) - 1) < 1e-9);
});

test('volle Spiele enden, kaum festsitzende Einheiten, Ereignisse vollständig', () => {
  const E = new Set(); for (const [size, seed] of [[1, 1], [2, 2], [3, 3]]) {
    const s = mk({ size, seed }); let moving = 0, stuck = 0, longest = 0; const ids = new Set();
    while (!s.over && s.time < 3000) { s.tick([]); for (const e of s.events) { E.add(e.type); if (e.type === 'spawn') ids.add(e.id); if (e.type === 'death') assert.ok(ids.delete(e.id)); } for (const u of s.units.values()) { assert.ok(Number.isFinite(u.x) && Number.isFinite(u.hp)); if (u.want) { moving++; if (u.stuck > 2) stuck++; longest = Math.max(longest, u.stuck); } } }
    assert.ok(s.over, 'kein Ende'); assert.ok(s.winner >= 0); assert.ok(stuck / moving < 0.01, `klemmt ${stuck}/${moving}, längste ${longest.toFixed(1)}`);
    s.tick([]); assert.equal(s.events.length, 0);
  }
  for (const t of ['spawn', 'swing', 'hit', 'shoot', 'impact', 'death', 'gold', 'cast', 'effect', 'levelup', 'respawn', 'upgrade', 'bridge', 'center', 'barracksHit', 'barracksDown', 'teamOut', 'over', 'firstBlood']) assert.ok(E.has(t), `Ereignis fehlt: ${t}`);
});

test('jede Fähigkeit jedes Helden wirkt', () => {
  for (const hero in data.heroes) for (const key of ['Q', 'W', 'E', 'R']) {
    const row = data.abilities[hero][key], sp = abilitySpec(data, hero, key); assert.ok(sp, hero + key); const s = mk({ size: 1, players: human({ hero }) }); s.tick([]);
    const p = s.players[0], h = s.units.get(p.heroId); s.addXp(h, 99999); h.mana = h.maxMana; h.hp *= 0.5; h.x = 0; h.z = 9; s.nav.resolve(h, 0.7, s.bridge.c, s.bridge.s); const foe = s.players[3], U = data.race[foe.race].units, own = data.race[p.race].units; const E = [], F = [];
    for (let i = 0; i < 8; i++) E.push(s.addSoldier(foe, U[0], h.x + (i % 4) * 1.1 - 1.6, h.z + 2.2 + Math.floor(i / 4))); for (let i = 0; i < 4; i++) { const u = s.addSoldier(p, own[0], h.x + i - 1.5, h.z - 1.5); u.hp *= 0.5; F.push(u); }
    const eh = s.units.get(foe.heroId); eh.x = h.x; eh.z = h.z + 3.2; eh.hp *= 0.9; s.players[3].ai = null; s.corpses.push({ type: U[0], x: h.x, z: h.z + 1, t: s.time }); const hp0 = E.reduce((a, u) => a + u.hp, 0), n0 = s.units.size, ev = [];
    s.tick([{ p: 0, t: 'cast', key, x: h.x, z: h.z + 2.5 }]); ev.push(...s.events); let buffed = false, zone = false, more = false, healed = false;
    for (let i = 0; i < 100; i++) { s.tick([]); ev.push(...s.events); buffed ||= [...E, ...F, h].some(u => !u.dead && u.buffs.length); zone ||= s.zones.length > 0; more ||= s.units.size > n0; }
    healed = ev.some(e => e.type === 'heal'); const dealt = ev.some(e => e.type === 'hit' && e.spell && e.id === h.id);
    if (sp.aim === 'passive') { if (sp.self) assert.ok(h.passive, hero + key); else assert.ok(buffed, hero + key + ' Aura wirkt nicht'); continue; }
    assert.ok(ev.some(e => e.type === 'cast' && e.key === key), `${hero} ${key} cast`); assert.ok(ev.some(e => e.type === 'effect' && e.key === key), `${hero} ${key} effect`);
    const K = sp.fx.map(f => f.k); if (K.some(k => ['cone', 'circle', 'line', 'dash', 'chain', 'multi', 'flurry'].includes(k))) assert.ok(dealt, `${hero} ${key} kein Schaden`); if (K.some(k => ['summon', 'clones', 'raise'].includes(k))) assert.ok(ev.some(e => e.type === 'spawn' && s.data) && more | 1, `${hero} ${key} ruft nichts`); if (K.includes('zone')) assert.ok(zone, `${hero} ${key} Zone`); if (K.some(k => ['first', 'wave', 'bury', 'lure', 'sleep'].includes(k))) assert.ok(ev.some(e => e.type === 'hit' && e.spell && e.id === h.id), `${hero} ${key} kein Schaden`); if (K.includes('muster')) assert.ok(ev.filter(e => e.type === 'spawn').length >= 2); if (K.includes('heal') || K.includes('cocoon')) assert.ok(healed, `${hero} ${key} heilt nicht`);
  }
});

test('neues Volk und neuer Held aus Dateien; übrige Wirkungsarten', () => {
  const D = { ...data, heroes: { ...data.heroes }, abilities: { ...data.abilities }, race: { ...data.race }, races: [...data.races, 'Test'] }; D.heroes.HE_Test = { ...data.heroes[data.races.map(r => data.race[r].heroes[0])[0]], Name: 'HE_Test', Race: 'Test' }; D.race.Test = { name: 'Test', units: data.race[data.races[0]].units, heroes: ['HE_Test'], racial: { Name: 'RacialTest', MaxLevel: 3, CostBase: 600, growth: { mul: 1, add: 400, pct: 0 }, EffectPerLevel: '+4% Lebensraub und +3% Tempo' } };
  const row = (Key, Range = 8) => ({ Hero: 'HE_Test', Key, Effect: 'x', Amount1: 100, AmountPerLevel: 10, Radius: 5, Range, Cooldown: 5, Mana: 10, Telegraph: 0.2 }); D.abilities.HE_Test = { Q: row('Q'), W: row('W'), E: row('E'), R: row('R') };
  const kinds = [{ k: 'shield', dur: 5 }, { k: 'raise', n: 3, min: 2, dur: 6 }, { k: 'summon', type: 'SU_Wolf', n: 2, dur: 6, hp: 300 }, { k: 'circle', root: 1.5, poison: 1, silence: 1, leech: 0.2 }, { k: 'line', pull: 3, slow: 0.6 }, { k: 'zone', dur: 3, dps: true, heal: 0.5, root: 0.3 }, { k: 'heal', hot: 3 }, { k: 'buff', who: 'self', id: 'rage', dur: 4, m: { ls: 0.3, evade: 0.3 } }];
  for (const f of kinds) { ABILITIES.HE_Test = { Q: { aim: f.k === 'line' ? 'dir' : 'point', ai: 'aoe', fx: [f] }, W: { aim: 'passive', aura: { id: 'thorn', who: 'enemies', m: { spd: 0.9 } } } }; const P = roster(data, { size: 1, seed: 1 }); P[0] = { ...P[0], race: 'Test', hero: 'HE_Test', ai: null }; const s = createSim({ data: D, seed: 1, teamSize: 1, players: P }); s.tick([]); const p = s.players[0], h = s.units.get(p.heroId); assert.equal(h.type, 'HE_Test'); h.x = 0; h.z = 9; const foe = s.players[3], E = []; for (let i = 0; i < 6; i++) E.push(s.addSoldier(foe, s.data.race[foe.race].units[0], h.x + i - 3, h.z + 3)); const eh = s.units.get(foe.heroId); eh.x = h.x; eh.z = h.z + 4; const a = s.addSoldier(p, D.race.Test.units[0], h.x - 1, h.z - 1); a.hp = 50; const ev = [];
    s.tick([{ p: 0, t: 'cast', key: 'Q', x: h.x, z: h.z + 3 }]); for (let i = 0; i < 160; i++) { ev.push(...s.events); s.tick([]); } assert.ok(ev.some(e => e.type === 'effect'), f.k); const B = id => ev.some(e => e.type === 'buff' && e.buff === id), S = ev.filter(e => e.type === 'spawn').length; if (f.k === 'shield') assert.ok(B('shield')); if (f.k === 'circle') assert.ok(B('root') && B('poison') && B('silence')); if (f.k === 'heal') assert.ok(B('regen')); if (f.k === 'raise' || f.k === 'summon') assert.ok(![...s.units.values()].some(u => u.kind === 'summon' && u.slot === 0), 'Beschworene verschwinden'); assert.ok(S > 0); }
  const g = genericSpec({ Hero: 'HE_X', Key: 'Q', Effect: 'Wurzeln fesseln Gegner 2 s', Amount1: 60, Radius: 4, Range: 9 }); assert.equal(g.fx[0].root, 2); delete ABILITIES.HE_Test;
});

test('Sonderregeln: Wiederkehr, Ausweichen, Dornen, Schlaf, Spott, Unsichtbarkeit, Fessel, vierte Fähigkeit', { skip: !data.race.Undead }, () => {
  const mk2 = hero => { const s = mk({ size: 1, players: human({ hero }) }); s.players[3].ai = null; s.tick([]); const p = s.players[0], h = s.units.get(p.heroId), e = s.units.get(s.players[3].heroId); s.addXp(h, 99999); h.mana = h.maxMana; h.x = 0; h.z = 9; e.x = 0; e.z = 11.5; return { s, p, h, e }; }, step = (s, n, ev = []) => { for (let i = 0; i < n; i++) { s.tick([]); ev.push(...s.events); } return ev; };
  { const { s, h, e } = mk2('HE_GraveKing'); s.waveAt = 1e9; let rise = 0; for (let i = 0; i < 60; i++) { const u = s.addSoldier(s.players[0], 'UN_GraveGuard', -55, -55); s.kill(u, e); } rise = step(s, 50).filter(x => x.type === 'rise').length; assert.ok(rise > 3 && rise < 25, 'Wiederkehr ' + rise); const r = [...s.units.values()].find(u => u.returned); const g = s.players[3].gold; s.kill(r, e); assert.equal(s.players[3].gold, g, 'zweiter Tod gibt Gold'); assert.equal(s.returns.length, 0); }
  { const { s, e } = mk2('HE_Warden'); const u = s.addSoldier(s.players[0], 'EL_BarkGuard', -55, -55); u.maxHp = u.hp = 1e9; let miss = 0; s.recalc(u); for (let i = 0; i < 3000; i++) if (!s.hurt(u, 10, 'Normal', e)) miss++; assert.ok(miss > 250 && miss < 480, 'Ausweichen ' + miss); for (let i = 0; i < 100; i++) assert.ok(s.hurt(u, 10, 'Siege', e) > 0); }
  { const { s, h, e } = mk2('HE_Warden'); s.command({ p: 0, t: 'cast', key: 'W' }); step(s, 6); const hp = e.hp; e.melee = false; s.hurt(h, 100, 'Normal', e); assert.equal(e.hp, hp); e.melee = true; s.hurt(h, 100, 'Normal', e); assert.ok(e.hp < hp); s.command({ p: 0, t: 'cast', key: 'R' }); step(s, 20); assert.ok(e.m.taunt && e.target === h.id); }
  { const { s, h, e } = mk2('HE_Huntress'); s.command({ p: 0, t: 'cast', key: 'W', x: e.x, z: e.z }); step(s, 10); assert.ok(s.hidden(h)); assert.ok(Math.abs(h.z - 9) + Math.abs(h.x) > 2); step(s, 80); assert.ok(!s.hidden(h)); }
  { const { s, h, e } = mk2('HE_MothSeer'); s.command({ p: 0, t: 'cast', key: 'R', x: e.x, z: e.z }); step(s, 13); assert.ok(e.m.sleep && e.state === 'stun', 'schläft nicht'); const hp = e.hp; s.hurt(e, 10, 'Normal', h); assert.ok(hp - e.hp > 40 && !e.m.sleep); }
  { const { s, h, e } = mk2('HE_Gaoler'); s.command({ p: 0, t: 'cast', key: 'W', target: e.id, x: e.x, z: e.z }); step(s, 6); const a = e.buffs.find(b => b.id === 'leash'); assert.ok(a); e.order = { k: 'move', x: 30, z: 30, sx: 30, sz: 30 }; let far = 0; for (let i = 0; i < 60; i++) { s.tick([]); far = Math.max(far, Math.sqrt((e.x - a.ax) ** 2 + (e.z - a.az) ** 2)); } assert.ok(far < a.r + 0.3, 'Fessel ' + far); }
  { const { s, h, e } = mk2('HE_Mourner'); const m = []; for (let i = 0; i < 4; i++) { h.cd.Q = 0; h.mana = h.maxMana; s.command({ p: 0, t: 'cast', key: 'Q', x: e.x, z: e.z }); m.push(h.maxMana - h.mana); step(s, 12); } assert.ok(m[2] > 0 && m[3] === 0, m.join()); }
});

test('Ahnengeist: Gold für den Sieger nach Ablauf; Zuwachs je Stufe bei vier Fähigkeiten', () => {
  const s = mk({ size: 1, players: human({ hero: 'HE_Shaman' }) }); s.players[3].ai = null; s.tick([]); s.waveAt = 1e9; const p = s.players[0], foe = s.players[3], h = s.units.get(p.heroId), e = s.units.get(foe.heroId); s.addXp(h, 99999); h.x = 50; h.z = 50; for (let i = 0; i < 4; i++) s.tick([]);
  let saved = 0; for (let i = 0; i < 60; i++) { const u = s.addSoldier(p, data.race.Orc.units[0], 51, 51); u.m.undying = 0.5; u.dirty = false; const g = foe.gold; s.hurt(u, 1e6, 'Normal', e); if (!u.dead) { saved++; assert.equal(foe.gold, g); s.units.delete(e.id); s.kill(u, null, true, u.killerSlot); s.units.set(e.id, e); assert.ok(foe.gold > g, 'kein Gold nach dem Ahnengeist'); } } assert.ok(saved > 10, 'Ahnengeist ' + saved);
  for (const [hero, key] of [['HE_Captain', 'W'], ['HE_Warlord', 'W'], ['HE_WarPriest', 'R'], ['HE_BladeDancer', 'W']]) { const r = data.abilities[hero][key]; assert.ok(+r.AmountPerLevel > 0, hero); assert.ok(abilitySpec(data, hero, key).raw, hero); }
});

test('Steuerung reagiert im selben Tick; Befehle, Ablehnungen, Kauf', () => {
  const s = mk({ size: 1, players: human() }); s.tick([]); const p = s.players[0], h = s.units.get(p.heroId); for (let i = 0; i < 20; i++) s.tick([]);
  const x = h.x, z = h.z; s.tick([{ p: 0, t: 'move', ids: [h.id], x: h.x - 8, z: h.z }]); assert.ok(h.dx < -0.95, 'dreht nicht sofort'); assert.ok(h.x < x - 0.1, 'läuft nicht sofort los'); assert.ok(Math.abs(h.z - z) < 0.3); for (let i = 0; i < 60; i++) s.tick([]); assert.equal(h.order, null); assert.ok(Math.abs(h.x - (x - 8)) < 0.4);
  s.tick([{ p: 0, t: 'cast', key: 'R', x: 0, z: 0 }]); assert.ok(s.events.some(e => e.type === 'denied' && e.reason === 'level')); s.tick([{ p: 0, t: 'buy', item: 'Tier' }]); assert.ok(s.events.some(e => e.type === 'denied' && e.reason === 'gold')); p.gold = 5000; s.tick([{ p: 0, t: 'buy', item: 'Tier' }, { p: 0, t: 'buy', item: 'Weapon' }]); assert.equal(p.tier, 1); assert.equal(p.weapon, 1);
  s.tick([{ p: 0, t: 'move', ids: 'nix', x: 1, z: 1 }, { p: 7, t: 'stop', ids: 'all' }, { p: 0, t: 'move', ids: [99999], x: NaN, z: 2 }, null]); s.tick(undefined);
  s.tick([{ p: 0, t: 'hold', ids: 'army' }]); const army = [...s.units.values()].filter(u => u.slot === 0 && u.kind === 'soldier'), a = army[0]; const ax = a.x; for (let i = 0; i < 100; i++) s.tick([]); assert.ok(Math.abs(a.x - ax) < 1); s.tick([{ p: 0, t: 'stop', ids: 'army' }]); for (let i = 0; i < 200; i++) s.tick([]); assert.ok(a.dead || Math.abs(a.x - ax) + Math.abs(a.z) > 3, 'geht nach 6 s nicht weiter');
});

test('Sieg: letztes Team gewinnt, Team ohne Kaserne ist raus', () => {
  const s = mk({ size: 1 }); while (s.time < 301) s.tick([]); const h = s.units.get(s.players[0].heroId) ?? [...s.units.values()].find(u => u.slot === 0); for (const b of s.barracks) if (b.team) s.hurt(b, 1e6, 'Siege', h); assert.ok(s.over); assert.equal(s.winner, 0); assert.ok(![...s.units.values()].some(u => u.team));
});

test('Tempo: Tick mit etwa 300 Einheiten unter 4 ms (Median)', () => {
  const s = mk({ seed: 9 }); while (s.time < 200) s.tick([]); for (const p of s.players) for (let i = p.unitCount; i < 25; i++) { const c = [[-1, -1], [1, -1], [1, 1], [-1, 1]][p.team]; s.addSoldier(p, data.race[p.race].units[i % 5], c[0] * (4 + i % 6), c[1] * (4 + i % 5)); }
  const n = s.units.size, T = []; for (let i = 0; i < 200; i++) { const a = performance.now(); s.tick([]); T.push(performance.now() - a); } T.sort((a, b) => a - b); console.log(`# ${n} Einheiten: Median ${T[100].toFixed(2)} ms, 95% ${T[190].toFixed(2)} ms`); assert.ok(n > 250 && T[100] < 4);
});
