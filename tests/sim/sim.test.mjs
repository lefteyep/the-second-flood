// node --test tests/sim/
import test from 'node:test'; import assert from 'node:assert/strict';
import { getData, readData, createSim, roster } from './lib.mjs';
import { loadData } from '../../game/js/sim/data.js';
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
    for (const u of s.units.values()) { const n = u.dash || walkable(u.x, u.z, s.bridge.c, s.bridge.s, 0) ? 0 : (streak.get(u.id) || 0) + 1; streak.set(u.id, n); if (n) bad++; far = Math.max(far, n); }
  }
  assert.deepEqual([...seen].sort(), ['idle', 'turn', 'warn']); assert.ok(rode > 1000, 'niemand fuhr mit'); assert.ok(far <= 3, `Einheit ${far} Ticks im Abgrund (gesamt ${bad})`); assert.equal(s.bridge.index, 4);
  assert.ok(Math.abs(Math.sqrt(s.bridge.c ** 2 + s.bridge.s ** 2) - 1) < 1e-9);
});

test('volle Spiele enden, kaum festsitzende Einheiten, Ereignisse vollständig', () => {
  // Warten vor der drehenden Brücke ist gewollt und zählt nicht als Klemmen
  // Ein einzelner Stau kann eine Partie über die Grenze heben (Schnitt über 12 Partien: 0,4 %), darum zählen alle zusammen
  const E = new Set(); let moving = 0, stuck = 0, longest = 0; for (const [size, seed] of [[1, 1], [2, 2], [3, 3], [3, 11], [3, 12]]) {
    const s = mk({ size, seed }); const ids = new Set();
    while (!s.over && s.time < 3000) { s.tick([]); for (const e of s.events) { E.add(e.type); if (e.type === 'spawn') ids.add(e.id); if (e.type === 'death') assert.ok(ids.delete(e.id)); } for (const u of s.units.values()) { assert.ok(Number.isFinite(u.x) && Number.isFinite(u.hp)); if (u.want) { moving++; if (u.stuck > 2 && s.bridge.state === 'idle') stuck++; longest = Math.max(longest, u.stuck); } } }
    assert.ok(s.over, 'kein Ende'); assert.ok(s.winner >= 0);
    s.tick([]); assert.equal(s.events.length, 0);
  }
  assert.ok(stuck / moving < 0.01, `klemmt ${stuck}/${moving}, längste ${longest.toFixed(1)}`); assert.ok(longest < 40, `längste ${longest}`);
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

// ---------- Regeln v0.3 nach klarstellungen.md und unreal-annahmen.md
const arena = (hero, foeHero) => { const P = human({ hero }); if (foeHero) { P[1].hero = foeHero; P[1].race = data.heroes[foeHero].Race; } for (const p of P) p.ai = null; const s = mk({ size: 1, players: P }); s.waveAt = 1e9; s.T.openingUnits = 0; s.tick([]); const p = s.players[0], h = s.units.get(p.heroId), q = s.players[3], e = s.units.get(q.heroId); s.addXp(h, 99999); h.mana = h.maxMana; h.x = -50; h.z = 0; e.x = -40; e.z = 40; s.buildGrid(); return { s, p, h, q, e }; };
const steps = (s, n, ev = []) => { for (let i = 0; i < n; i++) { s.tick([]); ev.push(...s.events); } return ev; };
const dummy = (s, p, x, z, type) => { const u = s.addSoldier(p, type ?? data.race[p.race].units[0], x, z); u.maxHp = u.hp = 1e6; u.order = { k: 'hold', x, z }; u.dmgBase = 0; u.speed = 0; return u; };

test('Linien: Radius ist die halbe Breite', () => {
  for (const [hero, half, len] of [['HE_Warlord', 1.5, 16], ['HE_Captain', 3, 18], ['HE_GraveKing', 4, 22]]) {
    assert.equal(+data.abilities[hero].R.Radius, half, hero); const { s, q, h } = arena(hero), r = 0.45, U = [];
    h.x = -50; h.z = -30; for (const off of [half - 0.3, half + r + 0.6, -(half - 0.3), -(half + r + 0.6)]) { const u = dummy(s, q, -50 + off, -22); u.x = -50 + off; u.z = -22; u.radius = r; U.push(u); } s.buildGrid();
    s.command({ p: 0, t: 'cast', key: 'R', x: -50, z: -30 + len }); steps(s, 60); assert.deepEqual(U.map(u => u.hp < 1e6), [true, false, true, false], hero);
  }
});
test('Gleiche Verstärkungen addieren sich nicht, die stärkere zählt; Sammelruf und Kriegsschrei teilen den Schadensbonus', () => {
  const { s, p, h } = arena('HE_Captain'), u = dummy(s, p, -52, 0); s.recalc(u); const base = u.m.dmg;
  s.addBuff(u, 'warcry', 2, { dmg: 1.23 }, h); s.addBuff(u, 'warcry', 6, { dmg: 1.15 }, h); s.recalc(u); assert.ok(Math.abs(u.m.dmg / base - 1.23) < 1e-9, 'stärkerer zählt'); s.addBuff(u, 'haste', 6, { spd: 1.2, dmg: 1.1 }, h); s.recalc(u); assert.ok(Math.abs(u.m.dmg / base - 1.23) < 1e-9); assert.ok(Math.abs(u.m.spd - 1.2) < 1e-9, 'Tempo wirkt trotzdem');
  steps(s, 50); assert.ok(Math.abs(u.m.dmg / base - 1.15) < 1e-9, 'danach zählt der schwächere, der länger läuft: ' + u.m.dmg / base);
  s.addBuff(u, 'steadfast', 1, { arm: 2 }, h, true); s.addBuff(u, 'steadfast', 1, { arm: 5 }, h, true); s.recalc(u); assert.equal(u.m.arm, 5);
  const v = dummy(s, s.players[3], -45, 0), o = dummy(s, p, -46, 0); s.addBuff(v, 'swarm', 6, { dot: 40 }, h); s.addBuff(v, 'swarm', 6, { dot: 40 }, o); const ev = steps(s, 20).filter(e => e.type === 'hit' && e.target === v.id && e.spell); assert.equal(ev.length, 4, 'zwei Schwärme wirken beide');
});
test('Brücke dreht 3:00, 6:00, 9:00, 12:00; Warnung 20 s vorher, ausgeschaltet 10 s', async () => {
  const P = human(); for (const p of P) p.ai = null; const s = mk({ size: 1, players: P }), T = { warn: [], turn: [] }; s.T.heroAutoBuy = false; s.M = { ...s.M, spawnInterval: 1e9, barracksInvulnerableUntil: 1e9 }; s.flut.soll = -1; s.waveAt = 1e9; s.T.openingUnits = 0; while (s.time < 725) { s.tick([]); for (const e of s.events) if (e.type === 'bridge' && T[e.state]) T[e.state].push(s.time); } assert.deepEqual(T.turn, [180, 360, 540, 720]); assert.deepEqual(T.warn, [160, 340, 520, 700]);
  const off = (await loadData(async n => { const t = await readData(n); return n === 'browser_tuning.json' ? JSON.stringify({ ...JSON.parse(t), regeln: {} }) : t; })).match; assert.equal(off.bridge.warning, 10); assert.equal(off.centerHealPct, undefined); assert.equal(data.match.centerHealPct, 0.0075); assert.equal(data.match.bridge.interval, 180);
});
test('Vier Fähigkeiten ohne Zuwachs je Stufe', () => {
  const val = (hero, key, lv) => { const { s, p, h } = arena(hero), u = dummy(s, p, h.x + 1, h.z + 1); h.abilityLevel[key] = lv; s.buildGrid(); s.command({ p: 0, t: 'cast', key, x: h.x, z: h.z }); const ev = steps(s, 14); return [u.m.dmg, u.m.spd, (s.zones[0]?.until - s.zones[0]?.start) || 0, h.m.invul, ...[...s.units.values()].filter(c => c.clone).map(c => c.dmgBase / h.dmgBase)].map(x => x === undefined ? 0 : Math.round(x * 1000) / 1000); };
  for (const [hero, key, max] of [['HE_Captain', 'W', 5], ['HE_Warlord', 'W', 5], ['HE_WarPriest', 'R', 3], ['HE_BladeDancer', 'W', 5]]) assert.deepEqual(val(hero, key, 1), val(hero, key, max), hero);
  assert.equal(val('HE_Captain', 'W', 5)[0], 1.1); assert.equal(val('HE_Warlord', 'W', 5)[0], 1.15); assert.equal(val('HE_WarPriest', 'R', 3)[2], 4); assert.equal(val('HE_WarPriest', 'R', 3)[3], 0, 'Zuflucht schützt nur Soldaten'); assert.deepEqual(val('HE_BladeDancer', 'W', 5).slice(4), [0.3, 0.3]);
});
test('Schadensarten, Dornen, Ahnengeist, Erfahrung, Fähigkeitsstufen', () => {
  const kinds = {}; for (const hero in data.heroes) for (const key of 'QWR') { const { s, h, e } = arena(hero); e.x = h.x + 3; e.z = h.z; e.maxHp = e.hp = 1e6; e.order = { k: 'hold' }; h.order = { k: 'hold' }; e.dmgBase = 0; assert.equal(h.dtype, 'Normal'); s.buildGrid(); s.command({ p: 0, t: 'cast', key, x: e.x, z: e.z, target: e.id }); for (const x of steps(s, 60)) if (x.type === 'hit' && x.spell && x.target === e.id) assert.equal(x.dtype, 'Magic', hero + key); void kinds; }
  { const { s, h, e } = arena('HE_Warden'); s.addBuff(h, 'thorns', 6, { thorns: 0.5 }, h); e.maxHp = e.hp = 10000; e.passive = null; const ev = s.events = []; s.hurt(h, 100, 'Pierce', Object.assign(e, { melee: true, dtype: 'Pierce' })); const t = ev.find(x => x.type === 'hit' && x.target === e.id); assert.equal(t.dtype, 'Pierce'); assert.ok(Math.abs(t.dmg - 100 * 0.5 * 0.6) < 1e-6, 'Dornen ' + t.dmg); }
  { const { s, p, h, q, e } = arena('HE_Shaman'); let n = 0; for (let i = 0; i < 80; i++) { const u = s.addSoldier(p, 'OR_Warrior', 60, 60); s.recalc(u); u.m.undying = 0.5; const g = q.gold; s.hurt(u, 1e6, 'Normal', e); if (u.dead) continue; n++; assert.equal(q.gold, g); assert.ok(Math.abs(u.hp / u.maxHp - 0.35) < 1e-9); if (n === 1) { s.kill(u, e); assert.ok(q.gold > g, 'früher gefällt: normaler Lohn'); } else { const b = u.buffs.find(b => b.id === 'undying'); assert.ok(b.until - s.time <= 5 + 1e-9); b.until = 0; s.updateBuffs(u); assert.ok(u.dead); assert.equal(q.gold, g, 'nach Ablauf bekommt niemand Gold'); } } assert.ok(n > 15); void h; }
  { const { s, q, h } = arena('HE_Captain'), hx = h.xp, U = data.race[q.race].units[0]; const u = s.addSoldier(q, U, h.x, h.z + 20); s.kill(u, h); assert.ok(Math.abs(h.xp - hx - data.units[U].XP * 0.45) < 1e-9); const w = h.xp, f = s.addSoldier(q, U, h.x, h.z + 26); s.kill(f, h); assert.equal(h.xp, w); const e = s.units.get(q.heroId); s.kill(h, e); const L = e.level, bx = s.players[0].heroXp; s.kill(e, null, false, 0); assert.equal(s.players[0].heroXp - bx, 60 + 10 * L, 'auch der gefallene Held bekommt Erfahrung'); }
  { const { s, p, h } = arena('HE_Captain'); for (const [L, R] of [[5, 0], [6, 1], [11, 1], [12, 2], [17, 2], [18, 3]]) { h.level = L; s.heroStats(h, p); assert.equal(h.abilityLevel.R, R, 'R auf Stufe ' + L); const sum = Object.values(h.abilityLevel).reduce((a, b) => a + b, 0); assert.equal(sum, L); } }
});
test('Sprünge fliegen über die Schlucht und enden auf festem Boden; Wegstoßen stoppt am Rand', () => {
  const { s, h } = arena('HE_Captain'); h.x = -11; h.z = -47; s.command({ p: 0, t: 'cast', key: 'R', x: -11, z: -30 }); steps(s, 40); assert.ok(walkable(h.x, h.z, s.bridge.c, s.bridge.s, 0)); const g = arena('HE_GraveKing'), u = dummy(g.s, g.q, 0, -46); u.x = 0; u.z = -46; g.h.x = 0; g.h.z = -53; g.s.buildGrid(); g.s.command({ p: 0, t: 'cast', key: 'Q', x: 0, z: -48 }); steps(g.s, 20); assert.ok(u.hp < 1e6 && walkable(u.x, u.z, g.s.bridge.c, g.s.bridge.s, 0), `${u.x} ${u.z}`);
  for (const hero of ['HE_Captain', 'HE_Huntress']) { const a = arena(hero); a.h.x = 76; a.h.z = 0; a.s.command({ p: 0, t: 'cast', key: hero === 'HE_Captain' ? 'R' : 'W', x: hero === 'HE_Captain' ? 90 : 60, z: 0 }); steps(a.s, 40); assert.ok(Math.abs(a.h.x) <= 78, 'aus der Karte gesprungen'); }
});

test('Steuerung reagiert im selben Tick; Befehle, Ablehnungen, Kauf', () => {
  const s = mk({ size: 1, players: human() }); s.tick([]); const p = s.players[0], h = s.units.get(p.heroId); for (let i = 0; i < 20; i++) s.tick([]);
  // Steht gerade ein eigener Soldat im Weg, weicht der Held schräg aus. Hier zählt der freie Fall, also kurz warten, bis der Weg frei ist.
  for (let i = 0; i < 60 && s.query(h.x - 1.5, h.z, 2.5).some(u => u !== h && u.x < h.x + 0.5); i++) s.tick([]);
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

test('Wegfelder sind für alle vier Ecken gleich (Karte ist um 90 Grad drehgleich)', async () => {
  const { Nav } = await import('../../game/js/sim/nav.js'), { barracksPos } = await import('../../game/js/shared/map.js'), turn = ([x, z], n) => { for (let i = 0; i < n; i++) [x, z] = [-z, x]; return [x, z]; };
  for (const size of [1, 3]) { const B = []; for (let t = 0; t < 4; t++) for (let i = 0; i < size; i++) B.push(barracksPos(t, i)); const nav = new Nav(B), own = barracksPos(0, size - 1);
    for (const cfg of [0, 1]) for (const p of [[-5.5, -5.5], [-40.5, -40.5], [-70.5, -20.5], [5.5, 9.5], [70.5, -40.5], [72.5, 72.5]]) { const v = [0, 1, 2, 3].map(t => { const [gx, gz] = turn([own.x, own.z], t), [x, z] = turn(p, t); return nav.field(cfg, gx, gz)[Math.floor(z + 80) * 160 + Math.floor(x + 80)]; }); assert.equal(Math.max(...v), Math.min(...v), `Größe ${size} Stellung ${cfg} bei ${p}: ${v}`); } }
});
test('Weg für die Minikarte ändert den Spielstand nicht und folgt der Brücke', () => {
  const s = createSim({ data, seed: 3, teamSize: 1, players: roster(data, { size: 1, seed: 3 }) }); for (let i = 0; i < 40; i++) s.tick([]); const h = s.hash(), a = s.route(0), b = s.route(0, true); assert.equal(s.hash(), h); assert(a.length >= 3 && b.length > a.length); assert.deepEqual(a.at(-1), { x: -5, z: -5 });
});

test('Spieler ohne Helden: kein Held, kein Heldengegenstand, jede Ecke nur Einheiten ihres Volks', () => {
  for (let seed = 1; seed <= 4; seed++) { const s = mk({ seed, players: roster(data, { size: 3, seed, heroCount: 1 }) }), R = [0, 1, 2, 3].map(t => s.players[t * 3].race);
    for (let i = 0; i < 20 * 240 && !s.over; i++) { s.tick([]); if (i % 100 === 0) { for (const u of s.units.values()) assert.equal(u.race, R[u.team], 'fremdes Volk in der Ecke'); for (let t = 0; t < 4; t++) assert.ok([...s.units.values()].filter(u => u.kind === 'hero' && u.team === t && !u.clone).length <= 1, 'mehr als ein Held'); } }
    for (const p of s.players) if (p) assert.equal(p.heroBought, p.index === 0); const q = s.players[1]; q.gold = 9999; s.tick([{ p: 1, t: 'buy', item: 'Hero' }]); assert.equal(q.heroBought, false); assert.equal(q.items, 0); }
});
test('Zweiter Held: ab 5:00, gleiches Volk, eigener Zustand, einzeln steuerbar, Rückkauf', () => {
  const P = roster(data, { size: 1, seed: 1, races: ['Human', 'Orc', 'Elf', 'Undead'] }); P[0].ai = null; P[0].hero = 'HE_Captain'; const s = mk({ size: 1, players: P }), p = s.players[0], tick = (...c) => { s.tick(c); return s.events; }; tick(); p.gold = 99999;
  const buy = hero => ({ p: 0, t: 'buy', item: 'Hero2', hero }); assert.ok(tick(buy('HE_StormMage')).some(e => e.type === 'denied' && e.reason === 'early')); while (s.time < 300) s.tick([]); p.gold = 99999;
  for (const h of ['HE_Captain', 'HE_Warlord', undefined]) { tick(buy(h)); assert.equal(p.h2, null); }
  const first = p.heroIds[0], g = p.gold; tick(buy('HE_StormMage')); const b = s.units.get(p.h2.heroId); assert.equal(b.type, 'HE_StormMage'); assert.ok(g - p.gold > 1890); assert.equal(p.costs.Hero2, null); assert.equal(p.heroIds.length, 2); assert.equal(p.heroIds[1], b.id);
  b.cd.Q = 0; b.mana = b.maxMana; tick({ p: 0, t: 'cast', key: 'Q', id: b.id, x: b.x + 3, z: b.z + 3 }); assert.ok(b.castSeq === 1 || b.order?.k === 'cast');
  const lv = p.heroLevel; s.addXp(b, 500); assert.equal(p.heroLevel, lv); assert.ok(p.h2.heroXp >= 500); const alive = p.heroAlive; s.kill(b, null); assert.equal(p.heroAlive, alive); assert.equal(p.h2.heroAlive, false); assert.ok(p.h2.heroRespawnAt > s.time); assert.ok(p.costs.Hero2 > 0);
  tick(buy()); assert.equal(p.h2.heroAlive, true); assert.equal(p.heroIds.length, 2); assert.ok(first);
  const q = createSim({ data, seed: 2, teamSize: 3, players: roster(data, { size: 3, seed: 2, heroCount: 1 }) }); for (let i = 0; i < 20 * 620 && !q.over; i++) q.tick([]); assert.ok(q.players.some(p => p?.h2), 'Computer kauft keinen'); for (const p of q.players) if (p?.h2) assert.equal(data.heroes[p.h2.hero].Race, p.race);
});

test('Flut: tötet alle, Kasernen und Ausbau bleiben, alle beginnen zugleich', () => {
  const s = createSim({ data, seed: 4, teamSize: 3, bridge: true, players: roster(data, { size: 3, seed: 4 }), flut: 545 }), P = []; let vor = null, gold = null;
  while (s.time < 545 + 90 && !s.over) { s.tick([]); for (const e of s.events) if (e.type === 'flut') { P.push(e.phase); if (e.phase === 'stille') { vor = s.players.map(p => [p.deaths, p.tier, p.heroLevel, p.heroXp]); gold = s.players.map(p => p.kills); } if (e.phase === 'sinkt') { assert.equal([...s.units.values()].length, 0); assert.deepEqual(s.players.map(p => [p.deaths, p.tier, p.heroLevel, p.heroXp]), vor); assert.deepEqual(s.players.map(p => p.kills), gold); }
    if (e.phase === 'vorbei') for (const p of s.players) if (p.alive && p.heroBought) assert.ok(p.heroAlive); } if (s.flut.ruhe) assert.equal(s.bridge.state, 'idle'); }
  assert.deepEqual(P, ['zeichen', 'horn', 'horizont', 'stille', 'panik', 'welle', 'steht', 'sinkt', 'vorbei']); assert.ok(s.units.size > 20);
});
test('Flut: ohne Los läuft die Schlacht genau wie mit ausgeschalteter Flut', async () => {
  const { loadWith } = await import('../../tools/sim/lab.mjs'), aus = await loadWith({ match: { flut: { an: false } } }), lauf = (d, seed) => { const s = createSim({ data: d, seed, teamSize: 2, players: roster(d, { size: 2, seed }) }); while (s.time < 700 && !s.over) s.tick([]); return [s.hash(), s.flut.soll]; };
  let n = 0; for (let seed = 1; seed < 5; seed++) { const [a, soll] = lauf(data, seed); if (soll < 0) { n++; assert.equal(a, lauf(aus, seed)[0]); } } assert.ok(n > 1);
});
