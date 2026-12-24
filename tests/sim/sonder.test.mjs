// Versuch: Sonderregeln der vier neuen Völker (game/js/sim/sonder.js)
import test from 'node:test'; import assert from 'node:assert/strict';
import { getData, createSim } from './lib.mjs';
import { walkable } from '../../game/js/shared/map.js';
const data = await getData();
const mk = (so, seed = 3, size = 1) => { const P = []; for (let t = 0; t < 4; t++) for (let i = 0; i < size; i++) P.push({ slot: t * 3 + i, race: 'Human', hero: i ? null : 'HE_Captain', name: '', ai: 'normal', persona: 'balanced', sonder: so[t] ?? null }); return createSim({ data, seed, teamSize: size, bridge: true, players: P }); };
const run = (s, t, f) => { while (!s.over && s.time < t) { s.tick([]); f?.(s); } return s; };

test('gleicher Startwert ergibt denselben Zustand, mit allen vier Regeln', () => { const f = () => run(mk(['lager', 'saeulen', 'flut', 'beute'], 7), 420).hash(); assert.equal(f(), f()); });
test('ohne Sonderregel gibt es das Modul nicht', () => assert.equal(mk([]).sonder, null));
test('Lager: nur eins, nie in der Schlucht, nie näher als 25 m an fremden Kasernen, Wellen kommen dort heraus', () => {
  const s = mk(['lager']); s.sonder.P.lager.walk = false; s.players[0].ai = null; run(s, 3); const p = s.players[0], h = s.units.get(p.heroId), go = (x, z) => { h.x = x; h.z = z; h.order = null; s.sonder.ready[0] = 0; s.tick([{ p: 0, t: 'camp', x, z }]); return s.list.filter(u => u.camp && !u.dead); };
  assert.equal(go(50, 60).length, 0, 'zu nah'); assert.equal(go(-22, -22).length, 0, 'Brücke'); assert.equal(go(-40, -40).length, 1); const a = go(0, -60); assert.equal(a.length, 1); assert.ok(Math.abs(a[0].z + 60) < 1);
  s.events = []; let near = 0; run(s, s.time + 13, () => { for (const e of s.events) if (e.type === 'spawn') { const u = s.units.get(e.id); if (u?.slot === 0 && u.kind === 'soldier' && Math.hypot(u.x, u.z + 60) < 6) near++; } }); assert.ok(near >= 1, 'keine Welle am Lager');
  s.tick([{ p: 0, t: 'camp', off: true }]); assert.equal(s.list.filter(u => u.camp && !u.dead).length, 0);
});
test('Säulen: höchstens 12 je Spieler, höchstens 8 s, eine Lücke bleibt auf jedem Arm frei', () => {
  const s = mk(['saeulen', 'saeulen', 'saeulen', 'saeulen'], 5, 3), born = new Map(); let mx = 0, shut = 0, seen = 0;
  run(s, 600, () => { for (const e of s.events) { if (e.type === 'pillar') { born.set(e.id, s.time); assert.ok(e.utype && Number.isFinite(e.dx)); } if (e.type === 'pillarGone') { assert.ok(s.time - born.get(e.id) <= 8.06, `${s.time} ${born.get(e.id)} ${e.why}`); born.delete(e.id); } }
    const n = {}; for (const q of s.sonder.pillars) if (!q.gone) n[q.slot] = (n[q.slot] || 0) + 1; mx = Math.max(mx, ...Object.values(n), 0);
    if (s.tickCount % 40 === 0 && s.bridge.state === 'idle') { const { c, s: d } = s.bridge; for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (let r = 18; r < 44; r += 1) { seen++; let free = false; for (let v = -5.4; v <= 5.4 && !free; v += 0.2) { const U = i ? i * r : v, V = i ? v : j * r, x = U * c - V * d, z = U * d + V * c; if (s.sonder.pillars.every(q => q.gone || Math.hypot(q.x - x, q.z - z) > 0.5 + 0.6)) free = true; } if (!free) shut++; } } });
  assert.ok(mx > 3 && mx <= 12, `höchstens ${mx}`); assert.ok(seen > 1000); assert.equal(shut, 0);
});
test('Gezeiten: wechseln alle 30 s, niemand landet durch Schieben im Abgrund', () => {
  const s = mk(['flut', 'flut', 'flut', 'flut'], 4); s.sonder.P.flut.call = false; const T = [], streak = new Map(); let far = 0;
  run(s, 400, () => { for (const e of s.events) if (e.type === 'tide' && e.team === 0) T.push(Math.round(s.time)); for (const u of s.list) { const n = u.dash || u.dead || walkable(u.x, u.z, s.bridge.c, s.bridge.s, 0) ? 0 : (streak.get(u.id) || 0) + 1; streak.set(u.id, n); far = Math.max(far, n); } });
  assert.deepEqual(T.slice(0, 4), [30, 60, 90, 120]); assert.ok(far <= 3, `${far} Ticks im Abgrund`);
});
test('Beute: Zuschlag wächst mit den Seiten bis 24 %, verfehlte Beute macht langsamer', () => {
  const s = mk(['beute']); s.players[0].ai = null; run(s, 3); const foe = s.list.find(u => u.team === 1 && u.kind === 'soldier'), own = s.list.filter(u => u.team === 0 && u.kind === 'soldier'); foe.x = -50; foe.z = -30; foe.maxHp = foe.hp = 1e6; own[0].x = -48; own[0].z = -30; s.buildGrid();
  s.command({ p: 0, t: 'prey', target: foe.id }); assert.equal(s.sonder.preyOf(0), foe.id); const q = s.sonder.prey[0]; q.bonus = 0.24; assert.ok(Math.abs(s.sonder.amount(foe, own[0], 100) - 124) < 1e-9); assert.equal(s.sonder.amount(own[1], own[0], 100), 100);
  let slow = 0; run(s, s.time + 13, () => { for (const u of own) if (u.m.spd < 0.9) slow++; }); assert.equal(s.sonder.preyOf(0), 0); assert.ok(slow > 0);
});
test('Zeltochse: zieht mit dem Heer, steht aufgebaut still, kommt nach dem Tod wieder', () => {
  const s = mk(['lager'], 1, 3); const b = s.barracks[0]; let far = 0; run(s, 30, () => { const o = s.sonder.ox[0]; if (o) far = Math.max(far, Math.hypot(o.x - b.x, o.z - b.z)); }); const o = s.sonder.ox[0]; assert.ok(o && !o.dead); assert.ok(far > 25, 'läuft nicht mit');
  const p = s.players[0], h = s.units.get(p.heroId); p.ai = null; o.x = h.x = -40; o.z = h.z = -40; h.order = null; s.sonder.ready[0] = 0; s.tick([{ p: 0, t: 'camp', x: -40, z: -40 }]); assert.ok(o.pitched); const x = o.x; run(s, s.time + 2); assert.ok(o.dead || Math.abs(o.x - x) < 0.2); s.tick([{ p: 0, t: 'camp', off: true }]); assert.ok(!o.pitched);
  if (!o.dead) s.kill(o, null); run(s, s.time + 62); assert.ok(s.sonder.ox[0] && s.sonder.ox[0] !== o);
});
test('Ochsensturm wirkt nur auf den ersten Treffer, Schildwall senkt Schaden für 5 s', () => {
  const s = mk(['lager', 'flut']); s.players[0].ai = s.players[1 * 3].ai = null; run(s, 3); const h = s.units.get(s.players[0].heroId), u = s.list.find(v => v.team === 0 && v.kind === 'soldier'), f = s.list.find(v => v.team === 1 && v.kind === 'soldier'); u.x = h.x + 1; u.z = h.z; s.buildGrid(); s.command({ p: 0, t: 'stampede' });
  assert.ok(u.rush > s.time); assert.ok(Math.abs(s.sonder.amount(f, u, 100) - 200) < 1e-9); assert.equal(s.sonder.amount(f, u, 100), 100);
  const g = s.units.get(s.players[3].heroId); f.x = g.x + 1; f.z = g.z; s.buildGrid(); s.command({ p: 3, t: 'wall' }); s.recalc(f); assert.ok(f.m.take < 0.85); run(s, s.time + 5.2); assert.ok(f.dead || f.m.take === 1);
});
