import test from 'node:test'; import assert from 'node:assert/strict';
import { getData, createSim } from './lib.mjs'; import { DRITTE_HELDEN } from '../../game/js/sim/data.js';
const data = await getData({ neueVoelker: true, dritteHelden: true });
// Held in Ecke 0 auf (0, 14) der Mitte, alle Kasernen fern, keine Computergegner
function feld(hero, stufe = 6, opts = {}) {
  const race = data.heroes[hero].Race, s = createSim({ data, seed: 3, teamSize: 1, bridge: false, players: [0, 3, 6, 9].map((slot, i) => ({ slot, race: i ? 'Human' : race, hero: i ? 'HE_Captain' : hero, name: 'x', ai: null })), ...opts });
  s.tick([{ p: 0, t: 'buy', item: 'Hero' }, { p: 3, t: 'buy', item: 'Hero' }]); s.tick([]); const p = s.players[0], q = s.players[3], h = s.units.get(p.heroId), e = s.units.get(q.heroId); assert.ok(h && e);
  for (const u of [h, e]) { u.level = stufe; s.heroStats(u, s.players[u.slot]); u.hp = u.maxHp; u.mana = u.maxMana = 2000; s.heroPassive(u); s.recalc(u); u.passiveLv = stufe; }
  s.teleport(h, 0, -6); s.teleport(e, -70, 70); s.buildGrid(); return { s, p, q, h, e };
}
const steh = (s, u) => { u.brainMove = true; u.speed = 0.001; u.dmgBase = 0; return u; };
const los = (s, h, key, x, z, target) => { h.cd[key] = 0; s.tick([{ p: 0, t: 'cast', key, x, z, target, id: h.id }]); };
const lauf = (s, sek, f) => { for (let i = 0; i < sek * 20; i++) { s.tick([]); f?.(); } };
const abstand = (a, b) => Math.sqrt((a.x - b.x) ** 2 + (a.z - b.z) ** 2);

test('Schalter: dritte Helden nur mit neueVoelker und dritteHelden, sonst bleiben zwei', async () => {
  for (const r of ['Bronzehorn', 'Tideshell', 'Dunefang']) assert.equal(data.race[r].heroes.length, 3);
  const aus = await getData({ neueVoelker: true, dritteHelden: false }); for (const r of ['Bronzehorn', 'Tideshell', 'Dunefang']) assert.equal(aus.race[r].heroes.length, 2); for (const h of DRITTE_HELDEN) assert.equal(aus.heroes[h], undefined);
  assert.ok(!(await getData()).races.some(r => ['Bronzehorn', 'Tideshell', 'Dunefang'].includes(r)));
});
test('Haldor: Hornstoß und Tiefer Ruf ziehen bei Ebbe heran und stoßen bei Flut weg', () => {
  for (const key of ['Q', 'R']) for (const flood of [false, true]) {
    const { s, q, h } = feld('HE_Haldor'), u = steh(s, s.addSoldier(q, 'HU_Footman', 5, -6)); s.sonder.tide[0].flood = flood; s.sonder.tide[0].next = 1e9; h.brainMove = true; h.dmgBase = 0; s.buildGrid(); const a = abstand(h, u), hp = u.maxHp = u.hp = 5000; los(s, h, key, 5, -6); lauf(s, 3); const b = abstand(h, u);
    assert.ok(u.hp < hp, key + ' trifft nicht'); assert.ok(flood ? b > a + 1.5 : b < a - 1.5, `${key} ${flood ? 'Flut' : 'Ebbe'}: ${a.toFixed(1)} -> ${b.toFixed(1)}`); assert.ok(b > h.radius + u.radius - 0.15, 'steckt im Helden');
  }
});
test('Haldor: Tiefer Ruf schlägt dreimal, die Richtung folgt dem Wechsel dazwischen', () => {
  const { s, h } = feld('HE_Haldor'); let n = 0; los(s, h, 'R'); lauf(s, 4, () => { n += s.events.filter(e => e.type === 'effect' && e.key === 'R' && e.radius === 8).length; }); assert.equal(n, 3 + 1, 'Wellen: ' + n); // ein Zeichen beim Wirken, dann drei Wellen
  const f = feld('HE_Haldor'), S = f.s, u = steh(S, S.addSoldier(f.q, 'HU_Footman', 5, -6)); u.hp = u.maxHp = 9000; f.h.brainMove = true; f.h.dmgBase = 0; S.sonder.tide[0].flood = false; S.sonder.tide[0].next = 1e9; S.buildGrid(); const D = []; let hp = u.hp; los(S, f.h, 'R'); lauf(S, 4, () => { if (u.hp < hp - 20) { hp = u.hp; D.push(abstand(f.h, u)); S.sonder.tide[0].flood = true; } }); assert.equal(D.length, 3); assert.ok(D[0] < 4 && D[1] > D[0] + 1 && D[2] > D[1] + 1, D.join(' '));
});
test('Haldor: Springflut bremst und schadet, Alte Seebeine wirkt nur 8 s nach dem Wechsel', () => {
  const { s, q, h, p } = feld('HE_Haldor'), u = steh(s, s.addSoldier(q, 'HU_Footman', 6, -6)); u.hp = u.maxHp = 5000; h.brainMove = true; s.buildGrid(); los(s, h, 'W', 6, -6); lauf(s, 1.5); assert.ok(u.m.spd <= 0.61 && u.hp < 5000); lauf(s, 6); const hp = u.hp; lauf(s, 1); assert.equal(u.hp, hp);
  s.sonder.tide[0].next = 1e9; assert.ok(!h.m.flutkraft); const d0 = s.hurt(u, 100, 'Magic', h, { spell: true }); s.tick([{ p: 0, t: 'tide' }]); s.tick([]); assert.ok(h.m.flutkraft > 0.1); const d1 = s.hurt(u, 100, 'Magic', h, { spell: true }); assert.ok(Math.abs(d1 / d0 - 1 - h.passive.seebeine) < 1e-6); lauf(s, 8.2); assert.ok(!h.m.flutkraft); assert.ok(p.alive);
});
test('Batur: Pflock nagelt nur den ersten Gegner fest', () => {
  const { s, q, h } = feld('HE_Batur'), a = steh(s, s.addSoldier(q, 'HU_Footman', 4, -6)), b = steh(s, s.addSoldier(q, 'HU_Footman', 8, -6)); h.brainMove = true; s.buildGrid(); los(s, h, 'Q', 9, -6); lauf(s, 0.6); assert.ok(a.m.root && a.hp < a.maxHp); assert.ok(!b.m.root && b.hp === b.maxHp); /* 4 m daneben: nichts */ lauf(s, 1.6); assert.ok(!a.m.root);
});
test('Batur: Lagerplatz heilt nur im Viereck, auch in den Ecken, und keine Gegner', () => {
  const { s, p, q, h } = feld('HE_Batur'); h.brainMove = true; const t = 'BH_MaskWarrior', mk = (pl, ty, x, z) => { const u = steh(s, s.addSoldier(pl, ty, x, z)); u.maxHp = 5000; u.hp = 1000; return u; }; s.teleport(h, 0, -6);
  const mitte = mk(p, t, 0, -10), ecke = mk(p, t, 4.8, -14.8), aus = mk(p, t, 6.8, -10), gegner = mk(q, t, -2.5, -11); s.buildGrid(); const soll = s.amount(h, 'W'); los(s, h, 'W', 0, -10); lauf(s, 7.5);
  const ohne = aus.hp; assert.ok(Math.abs(mitte.hp - ohne - soll) < soll * 0.05, `${mitte.hp - ohne} statt ${soll}`); assert.ok(Math.abs(ecke.hp - 1000 - soll) < soll * 0.05, 'Ecke heilt nicht'); assert.equal(gegner.hp, ohne, 'Gegner geheilt'); // die Mitte der Karte heilt alle außer der Ecke zusätzlich
});
test('Batur: Dickes Zelt mindert nur Fernkampf', () => {
  const { s, p, q, h } = feld('HE_Batur'); h.brainMove = true; const u = s.addSoldier(p, 'BH_MaskWarrior', 1, -8), f = s.addSoldier(q, 'HU_Footman', 60, 60); u.hp = u.maxHp = 9000; s.buildGrid(); lauf(s, 0.6); assert.ok(u.m.fern > 0.09);
  const nah = s.hurt(u, 100, 'Normal', f), fern = s.hurt(u, 100, 'Normal', f, { fern: true }); assert.ok(Math.abs(fern / nah - 1 + u.m.fern) < 1e-6);
});
test('Batur: Die Herde rennt durch, trifft jeden einmal', () => {
  const { s, q, h } = feld('HE_Batur'); h.brainMove = true; const l = [[5, -6], [9, -3], [9, -9]].map(([x, z]) => { const u = steh(s, s.addSoldier(q, 'HU_Footman', x, z)); u.hp = u.maxHp = 5000; return u; }), n = new Map(); let stun = 0; s.buildGrid(); los(s, h, 'R', 20, -6);
  lauf(s, 3, () => { for (const e of s.events) if (e.type === 'hit' && e.id === h.id) n.set(e.target, (n.get(e.target) || 0) + 1); if (l.some(u => u.m.stun)) stun++; }); for (const u of l) assert.equal(n.get(u.id), 1); assert.ok(stun > 5);
});
test('Varga: Hakennetz hält markierte Beute länger', () => {
  const dauer = beute => { const { s, q, h } = feld('HE_Varga'), u = steh(s, s.addSoldier(q, 'HU_Footman', 5, -6)); u.hp = u.maxHp = 9000; h.brainMove = true; s.buildGrid(); if (beute) { s.tick([{ p: 0, t: 'prey', target: u.id }]); assert.equal(s.sonder.preyOf(0), u.id); } los(s, h, 'Q', 5, -6, u.id); let n = 0; lauf(s, 4, () => { if (u.m.root) n++; }); return n / 20; };
  assert.ok(Math.abs(dauer(false) - 1.2) < 0.15); assert.ok(Math.abs(dauer(true) - 2) < 0.15);
});
test('Varga: Sprung landet hinter dem Ziel und trifft; festgewurzelt bleibt sie stehen', () => {
  for (const wurzel of [false, true]) { const { s, q, h } = feld('HE_Varga'), u = steh(s, s.addSoldier(q, 'HU_Footman', wurzel ? 2 : 6, -6)); u.hp = u.maxHp = 5000; h.dmgBase = 0; s.buildGrid(); if (wurzel) s.addBuff(h, 'root', 3, { root: 1 }, u); s.tick([]); const x0 = h.x; los(s, h, 'W', u.x, u.z, u.id); lauf(s, 0.8); assert.ok(u.hp < 5000, 'kein Stoß'); if (wurzel) assert.ok(Math.abs(h.x - x0) < 0.6); else assert.ok(h.x > u.x, 'nicht dahinter'); }
});
test('Varga: Witterung nur beim Lauf auf verwundete Helden zu', () => {
  const { s, h, e } = feld('HE_Varga'); steh(s, e); s.teleport(e, 14, -6); e.brainMove = true; s.buildGrid(); s.tick([{ p: 0, t: 'move', ids: [h.id], x: 12, z: -6 }]); lauf(s, 0.6); assert.ok(!h.buffs.some(b => b.id === 'witterung')); e.hp = e.maxHp * 0.4; lauf(s, 0.4); assert.ok(h.m.spd > 1.1); s.tick([{ p: 0, t: 'move', ids: [h.id], x: -12, z: -6 }]); lauf(s, 1); assert.ok(h.m.spd < 1.05);
});
test('Varga: Beute erlegen trifft fünfmal; fällt der Held, ist sie sofort wieder bereit', () => {
  const { s, h, e } = feld('HE_Varga'); steh(s, e); e.def = { ...e.def }; s.teleport(e, 3, -6); h.dmgBase = 0; e.maxHp = e.hp = 9000; s.buildGrid(); let n = 0; los(s, h, 'R', 3, -6, e.id); lauf(s, 2.5, () => { n += s.events.filter(x => x.type === 'hit' && x.spell && x.id === h.id).length; }); assert.equal(n, 5); assert.ok(h.cd.R > 70);
  e.hp = 60; los(s, h, 'R', 3, -6, e.id); lauf(s, 1.5); assert.ok(e.dead); assert.equal(h.cd.R, 0);
});
test('Computergegner setzen jede Fähigkeit der dritten Helden ein, zwei Läufe sind gleich', () => {
  const n = {}; for (const seed of [11]) { const mk = () => createSim({ data, seed, teamSize: 2, players: DRITTE_HELDEN.concat('HE_Rauk').flatMap(h => [h, h]).map((hero, i) => ({ slot: (i >> 1) * 3 + i % 2, race: data.heroes[hero].Race, hero, name: 'x', ai: 'normal' })) }), a = mk(), b = mk(); for (let i = 0; i < 20 * 60 * 14 && !a.over; i++) { a.tick([]); b.tick([]); for (const e of a.events) if (e.type === 'cast') n[e.hero + e.key] = (n[e.hero + e.key] || 0) + 1; } assert.equal(a.hash(), b.hash()); }
  console.log(JSON.stringify(n)); for (const h of DRITTE_HELDEN) for (const k of h === 'HE_Batur' || h === 'HE_Haldor' || h === 'HE_Varga' ? 'QWR' : '') assert.ok(n[h + k] > 0, h + ' ' + k + ' nie benutzt');
});
test('heldBySize ändert nur den genannten Helden und nur bei dieser Teamgröße', () => {
  const kraft = (hero, teamSize) => { const s = createSim({ data, seed: 1, teamSize, players: [0, 3, 6, 9].map((slot, i) => ({ slot, race: i ? 'Human' : data.heroes[hero].Race, hero: i ? 'HE_Captain' : hero, name: 'x', ai: null })) }); s.players[0].gold = 9999; s.tick([{ p: 0, t: 'buy', item: 'Hero' }]); s.tick([]); return s.power(s.units.get(s.players[0].heroId)); };
  const W = data.tuning.sim.heldBySize; for (const h of DRITTE_HELDEN) for (const n of [2, 3]) assert.ok(Math.abs(kraft(h, n) / kraft(h, 1) - (W[h][n] ?? 1) / (W[h][1] ?? 1)) < 1e-9, h + n); assert.equal(kraft('HE_Rauk', 3), kraft('HE_Rauk', 1));
});
