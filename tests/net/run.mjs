// node tests/net/run.mjs [filter]     Netztests mit der Attrappe
import assert from 'node:assert/strict';
import { World, startMatch, rng } from './world.mjs'; import { createMock } from './mocksim.mjs';
import { encodeCommand, decodeCommand, decodeFrame, encodeIds, decodeIds, FRAME_MAX, CommandQueue } from '../../game/js/net/codec.js';
import { RoomTransport } from '../../game/js/net/transport.js'; import { Lobby } from '../../game/js/net/lobby.js'; import { CATALOG } from './world.mjs';
import { LocalSession } from '../../game/js/net/session.js'; import { cleanText } from '../../game/js/net/util.js';
const only = process.argv[2]; let fails = 0;
const test = async (name, fn) => { if (only && !name.includes(only)) return; const t = Date.now(); try { const info = await fn(); console.log('ok   ', name, info ?? '', `(${Date.now() - t} ms)`); } catch (e) { fails++; console.log('FAIL ', name, '\n', e.stack); } };
const pct = (a, p) => { const s = [...a].sort((x, y) => x - y); return Math.round(s[Math.min(s.length - 1, Math.floor(s.length * p))] ?? 0); };
export function busy(tab, rand, perSec = 1.5) {        // Spieler, der klickt
  if (rand() > perSec / 60) return; const r = rand(), x = rand() * 150 - 75, z = rand() * 150 - 75, s = tab.session;
  if (r < .45) s.submit({ t: 'move', ids: 'army', x, z }); else if (r < .8) { const ids = []; let id = Math.floor(rand() * 9000); for (let i = 0; i < 40; i++) ids.push(id += 1 + Math.floor(rand() * 12)); s.submit({ t: 'amove', ids, x, z }); }
  else if (r < .9) s.submit({ t: 'cast', key: 'QWER'[Math.floor(rand() * 4)], x, z }); else s.submit({ t: 'buy', item: 'Weapon' });
}
function summary(tabs, secs) {
  const lag = tabs.flatMap(t => t.stats.inputLag), S = tabs.map(t => t.stats);
  return `Eingabe ms Median ${pct(lag, .5)} / 95% ${pct(lag, .95)}, Stillstände ${S.map(s => s.stalls).reduce((a, b) => Math.max(a, b))} (${Math.round(Math.max(...S.map(s => s.stallMs)))} ms), Spitze ${Math.max(...S.map(s => s.peakBytes))} B, max delay ${Math.max(...S.map(s => s.delayMax))}, Sendungen/s ${Math.max(...tabs.map(t => t.sends / secs)).toFixed(1)}, Byte/s ${Math.round(Math.max(...tabs.map(t => t.bytes / secs)))}`;
}
const roomOf = t => [...t.t._rooms.values()][0];
async function match(n, net, { length = 6000, during, options, perSec, check = true, seed = 1, max = 3 } = {}) {
  const w = new World(seed), tabs = []; for (let i = 0; i < n; i++) tabs.push(w.add('Spieler' + i, typeof net === 'function' ? net(i) : net));
  await startMatch(w, tabs, m => createMock({ ...m, length }), { options, ai: 'none' });
  for (const t of tabs) { t.S = t.session; t.stats = t.session.stats; const r = rng(77 + tabs.indexOf(t)); t.onFrame = x => busy(x, r, perSec); t.room = roomOf(t); t.s0 = t.room.stats.sent; t.b0 = t.room.stats.bytes; }
  const t0 = w.time; await during?.(w, tabs);
  const live = () => tabs.filter(t => !t.closed && !['surrender', 'removed', 'desync', 'connection'].includes(t.S.ended?.reason));
  w.run(length * 50 * max, () => live().every(t => t.sim.over));
  const secs = (w.time - t0) / 1000; for (const t of tabs) { t.sends = t.room.stats.sent - t.s0; t.bytes = t.room.stats.bytes - t.b0; }
  if (check) { const L = live(); assert(L.every(t => t.sim.over), 'nicht alle fertig: ' + tabs.map(t => t.sim.tickCount + '/' + t.S.ended?.reason)); assert.equal(new Set(L.map(t => t.sim.hash())).size, 1, 'Prüfsummen ungleich'); assert(L.every(t => !t.S.status.desync)); }
  return { w, tabs, secs, info: `${secs.toFixed(0)} s, ` + summary(tabs, secs) };
}

await test('codec', () => {
  const r = rng(5);
  for (let i = 0; i < 20000; i++) {
    const ids = [...new Set(Array.from({ length: 1 + Math.floor(r() * 60) }, () => Math.floor(r() * (r() < .5 ? 100 : 60000))))].sort((a, b) => a - b);
    assert.deepEqual(decodeIds(encodeIds(ids)), ids);
    const c = { p: 3, t: 'move', ids, x: r() * 156 - 78, z: r() * 156 - 78 }, e = encodeCommand(c), back = e.map(s => decodeCommand(s, 3));
    assert.deepEqual(back.flatMap(b => b.ids), ids); assert(Math.abs(back[0].x - c.x) <= .0201 && Math.abs(back[0].z - c.z) <= .0201); assert(e.every(s => s.length < FRAME_MAX));
  }
  const big = Array.from({ length: 500 }, (_, i) => i * 37); assert.deepEqual(encodeCommand({ t: 'stop', ids: big }).flatMap(s => decodeCommand(s, 0).ids), big);
  for (const c of [{ t: 'cast', key: 'Q', x: 0, z: -80 }, { t: 'cast', key: 'R', target: 55 }, { t: 'cast', key: 'E', x: 80, z: 1, target: 'b3' }, { t: 'cast', key: 'W' }, { t: 'rally', x: 1, z: 2 }, { t: 'buy', item: 'HeroItem' }, { t: 'attack', ids: 'all', target: 9 }, { t: 'hold', ids: 'army' }]) assert.deepEqual(decodeCommand(encodeCommand(c)[0], 1), { p: 1, ...c });
  for (const c of [null, 5, {}, { t: 'move', ids: [1], x: NaN, z: 0 }, { t: 'move', ids: [], x: 1, z: 1 }, { t: 'move', ids: [-1], x: 1, z: 1 }, { t: 'buy', item: '__proto__' }, { t: 'cast', key: 'QQ' }, { t: 'attack', ids: 'all', target: '<b>' }]) assert.equal(encodeCommand(c), null);
  const alpha = 'matshcbrqQWERHT019zAZ-_~.,;*+!| ü<'; for (let i = 0; i < 100000; i++) { let s = ''; for (let j = r() * 30; j > 0; j--) s += alpha[Math.floor(r() * alpha.length)]; for (const c of decodeFrame(s, 7)) { assert.equal(c.p, 7); if (Array.isArray(c.ids)) assert(c.ids.length <= 96 && c.ids.every(Number.isInteger)); if ('x' in c) assert(Math.abs(c.x) <= 80); } }
  const q = new CommandQueue(); for (let i = 0; i < 50; i++) q.push(encodeCommand({ t: 'move', ids: 'all', x: i, z: 0 }), i); assert.equal(q.items.length, 1);
  assert.equal(cleanText('\u202EA\u0000b\u200B  c<b>', 16), 'A b c<b>');
});
await test('solo', () => {
  const sim = createMock({ players: [{ slot: 0 }], length: 400 }), s = new LocalSession({ sim, localSlot: 0 }); let fb = null; s.onFeedback(f => fb = f);
  let n = 0; for (let i = 0; i < 600; i++) n += s.update(1000 / 60); assert(n >= 199 && n <= 200); assert(s.alpha >= 0 && s.alpha <= 1);
  assert(s.submit({ t: 'move', ids: 'all', x: 1, z: 1 })); assert.equal(fb.x, 1); s.takeEvents(); s.update(60); assert.equal(s.takeEvents()[0].c.t, 'move');
  s.pause(true); assert.equal(s.update(1000), 0); assert.equal(s.submit({ t: 'stop', ids: 'all' }), false); s.pause(false); s.setSpeed(2); const a = sim.tickCount; for (let i = 0; i < 60; i++) s.update(1000 / 60); assert(Math.abs(sim.tickCount - a - 40) <= 1);
  assert(s.update(60000) <= 10); for (let i = 0; i < 2000; i++) s.update(16); assert.equal(s.ended.reason, 'over');
});
await test('lobby', async () => {
  const w = new World(3), T = Array.from({ length: 5 }, (_, i) => w.add('T' + i)); const [a, b, c, d, e] = T; let r;
  r = await w.act(b.lobby.join('ABCDE')); assert.equal(r.code, 'notfound'); assert.equal((await w.act(b.lobby.join('x'))).code, 'code');
  await w.act(a.lobby.create({ teamSize: 1, ai: 'none' })); w.run(1200); assert.equal(b.lobby.state.games.length, 1); const code = b.lobby.state.games[0].code; assert.equal(b.lobby.state.games[0].host, 'T0');
  for (const x of [b, c, d]) { r = await w.act(x.lobby.join(code.toLowerCase())); assert(r.ok, JSON.stringify(r)); } w.run(1000);
  r = await w.act(e.lobby.join(code)); assert.equal(r.code, 'full'); assert.equal(e.lobby.state.room, null);
  assert.deepEqual(a.lobby.state.room.slots.map(s => s.name), ['T0', 'T1', 'T2', 'T3']);
  assert(!a.lobby.start().ok); assert.match(a.lobby.state.room.blockedText, /bereit/); assert.equal(b.lobby.setSettings({ teamSize: 3 }), false);
  a.lobby.setSettings({ teamSize: 2 }); w.run(500); b.lobby.setSlot(10); b.lobby.setRace('Orc'); b.lobby.setHero('HE_Shaman'); b.lobby.setHero('HE_Captain'); b.lobby.sendChat('Hallo <b>'); w.run(500);
  const s = c.lobby.state.room.slots.find(s => s.name === 'T1'); assert.equal(s.slot, 10); assert.equal(s.race, 'Human'); assert.equal(s.hero, 'HE_Captain'); assert.equal(b.lobby.state.room.me.volkFrei, false); d.lobby.setRace('Orc'); w.run(500); { const l = c.lobby.state.room.slots.filter(s => s.team === 3); assert.deepEqual(l.map(s => s.race), ['Orc', 'Orc']); assert(l.every(s => !['HE_Captain', 'HE_StormMage', 'HE_WarPriest'].includes(s.hero))); } // der erste Platz bestimmt das Volk des Teams
  assert.equal(c.lobby.state.room.chat[0].text, 'Hallo <b>'); assert.equal(c.lobby.state.room.chat[0].slot, 10);
  for (const x of [b, c, d]) x.lobby.setReady(true); w.run(500); a.lobby.setSettings({ ai: 'hard' }); w.run(500); assert(!b.lobby.state.room.me.ready); // Änderung hebt "bereit" auf
  // Gastgeber stürzt ab -> der Nächste übernimmt
  w.kill(a); w.run(12000); assert(b.lobby.state.room.isHost); assert(c.lobby.state.room.slots.find(s => s.isHost).name === 'T1'); assert.equal(c.lobby.state.room.slots.filter(s => s.kind === 'human').length, 3); assert.equal(e.lobby.state.games[0].host, 'T1');
  // alter Gastgeber kommt zurück: die Mehrheit folgt dem neuen
  a.frozen = false; a.t.setConnected(true); w.run(8000); assert.equal([a, b, c, d].filter(x => x.lobby.r?.isHost).length, 1); assert(b.lobby.state.room.isHost);
  b.lobby.kick(d.lobby.state.room.me.slot); w.run(1000); assert.equal(d.lobby.state.error.code, 'kicked');
  // zwei Gastgeber-Abgänge nacheinander, dann Start
  await w.act(b.lobby.leave()); w.run(8000); const host = [a, c].find(x => x.lobby.state.room?.isHost), other = host === a ? c : a; assert(host); w.run(500);
  if (other.lobby.state.room) { other.lobby.setReady(true); w.run(500); } assert(host.lobby.start().ok, host.lobby.state.room.blockedText); w.run(1000); assert.equal(host.lobby.state.room.phase, 'countdown'); host.lobby.cancelStart(); w.run(500); assert.equal(host.lobby.state.room.phase, 'open');
  r = host.lobby.start(); assert(r.ok, r.text); w.run(4000); assert(host.match && other.match, JSON.stringify([host.lobby.state.room, other.lobby.state, other.lobby.r?.h, host.lobby.r?.h])); assert.equal(host.match.seed, other.match.seed); assert.deepEqual(host.match.players, other.match.players); assert.equal(host.match.players.length, 8); for (let t = 0; t < 4; t++) { const l = host.match.players.filter(p => Math.floor(p.slot / 3) === t); assert.equal(new Set(l.map(p => p.race)).size, 1); assert.equal(l.filter(p => p.hero).length, 1); }
  r = await w.act(e.lobby.join(code)); assert.equal(r.code, 'running');
  const f = w.add('alt', { version: 'alt' }); await w.act(f.lobby.create({})); w.run(1200); r = await w.act(e.lobby.join(f.lobby.state.room.code)); assert.equal(r.code, 'version'); assert(!e.lobby.state.games.some(g => g.host === 'alt'));
});
await test('2 Spieler 30 ms', async () => (await match(2, { lag: 30, jitter: 10 })).info);
await test('2 Spieler 400 ms', async () => (await match(2, { lag: 400, jitter: 60 })).info);
await test('4 Spieler 30-400 ms, Verlust 3%', async () => (await match(4, i => ({ lag: [30, 90, 200, 400][i], jitter: 30, loss: .03 }))).info);
await test('12 Spieler 60 ms', async () => (await match(12, { lag: 60, jitter: 30 }, { length: 4000 })).info);
await test('12 Spieler 30-400 ms, Verlust 2%', async () => (await match(12, i => ({ lag: 30 + i * 33, jitter: 40, loss: .02 }), { length: 4000 })).info);
await test('12 Spieler Dauerfeuer', async () => { const r = await match(12, { lag: 150, jitter: 80, loss: .05 }, { length: 2000, perSec: 30 }); assert(r.tabs.every(t => t.stats.peakBytes < 4096)); return r.info; });
await test('Pause 10 s', async () => {
  const r = await match(4, { lag: 80, jitter: 20 }, { during(w, T) {
    w.run(20000); const k = T[0].sim.tickCount; T[2].frozen = true; w.run(5000); assert.deepEqual(T[0].session.status.waitingFor, ['Spieler2']); assert.match(T[0].session.status.waitingText, /Warten auf Spieler2/); w.run(5000); T[2].frozen = false; w.run(2500);
    assert.deepEqual(T[0].session.status.waitingFor, []); assert(T[0].sim.tickCount - k > 40, 'läuft nicht weiter ' + (T[0].sim.tickCount - k)); } });
  assert(r.tabs.every(t => t.sim.log.length === 0)); return r.info;
});
await test('Tab verdeckt', async () => { const r = await match(3, { lag: 60, jitter: 20 }, { during(w, T) { w.run(10000); T[1].hidden = true; const k = T[1].sim.tickCount, st = T[0].stats.stallMs; w.run(60000); assert(T[1].sim.tickCount - k > 1150); T[1].hidden = false; const n = T[1].session._ev.length; assert(n <= 40); assert(T[0].stats.stallMs - st < 400); } }); return r.info; });
await test('Leitung 6 s weg', async () => { const r = await match(4, { lag: 80, jitter: 20, loss: .02 }, { during(w, T) { w.run(15000); T[1].t.setConnected(false); w.run(3000); assert.match(T[1].session.status.waitingText, /Verbindung/); w.run(3000); T[1].t.setConnected(true); } }); assert(r.tabs.every(t => t.sim.log.length === 0)); return r.info; });
const sameAI = (r, slots) => { const L = r.tabs.filter(t => t.sim.over).map(t => JSON.stringify(t.sim.log)); assert.equal(new Set(L).size, 1, L.join(' ')); assert.deepEqual(JSON.parse(L[0]).map(e => e[1]).sort((a, b) => a - b), slots.sort((a, b) => a - b)); };
await test('einer stürzt ab', async () => { let s; const r = await match(4, i => ({ lag: 40 + 90 * i, jitter: 60, loss: .1 }), { during(w, T) { w.run(20000); s = T[2].match.localSlot; w.kill(T[2]); w.run(12000); assert(T[0].session.status.dropIn !== null); w.run(20000); assert(T[0].session.status.notices.some(n => /Computer übernimmt/.test(n.text))); } }); sameAI(r, [s]); return r.info; });
await test('Leitender und zwei weitere stürzen gleichzeitig ab', async () => { let s; const r = await match(8, i => ({ lag: 40 + 40 * i, jitter: 80, loss: .1 }), { seed: 9, during(w, T) { w.run(20000); s = [0, 3, 5].map(i => T[i].match.localSlot); for (const i of [0, 3, 5]) w.kill(T[i]); } }); sameAI(r, s); return r.info; });
await test('nacheinander alle weg bis auf einen', async () => { const r = await match(4, { lag: 60, jitter: 60, loss: .05 }, { during(w, T) { for (const i of [0, 2, 1]) { w.run(9000); w.kill(T[i]); w.run(7000); } } }); assert.equal(r.tabs[3].sim.log.length, 3); return r.info; });
await test('viele Abstürze mit Verlust (60 Startwerte)', async () => {
  for (let seed = 1; seed <= 60; seed++) { const r = rng(seed), n = 3 + Math.floor(r() * 5), k = 1 + Math.floor(r() * (n - 1)); let gone = [];
    const res = await match(n, i => ({ lag: 30 + r() * 300, jitter: r() * 150, loss: r() * .25 }), { seed, length: 1600, during(w, T) { w.run(3000 + r() * 4000); for (let i = 0; i < k; i++) { const t = T.filter(t => !t.closed)[Math.floor(r() * (n - i))]; gone.push(t.match.localSlot); w.kill(t); w.run(r() * 9000); } } , max: 5 }).catch(e => { e.message += ' Startwert ' + seed; throw e; }); 
    const L = new Set(res.tabs.filter(t => t.sim.over).map(t => JSON.stringify(t.sim.log))); assert.equal(L.size, 1, 'Startwert ' + seed); }
});
await test('Tab zu und Aufgabe', async () => { let s; const r = await match(4, { lag: 80, jitter: 20 }, { during(w, T) { w.run(10000); s = [T[1].match.localSlot, T[3].match.localSlot]; T[1].session.surrender(); assert.equal(T[1].S.ended.reason, 'surrender'); w.run(3000); T[1].session.leave(); w.run(6000); assert.equal(T[1].lobby.session, null); assert.equal(T[1].lobby.state.room, null); assert(T[0].session.status.notices.some(n => /aufgegeben/.test(n.text))); w.close(T[3]); const k = T[0].sim.tickCount; w.run(20000); assert(T[0].sim.tickCount > k + 60); } }); sameAI(r, s); return r.info; });
await test('lange weg -> ersetzt', async () => { const r = await match(3, { lag: 60, jitter: 10 }, { length: 3000, during(w, T) { w.run(5000); T[1].t.setConnected(false); w.run(40000); T[1].t.setConnected(true); w.run(8000); assert.equal(T[1].S.ended.reason, 'removed'); assert(T[1].session.continueAlone()); const k = T[1].sim.tickCount; w.run(5000); assert(T[1].sim.tickCount > k + 80, 'allein'); T[1].closed = true; } }); return r.info; });
await test('Spielstand weicht ab', async () => {
  let r = await match(4, { lag: 60, jitter: 10 }, { during(w, T) { w.run(8000); T[2].sim.tick([{ p: 0, t: 'x' }]); w.run(20000); assert.equal(T[2].S.ended.reason, 'desync'); assert.match(T[2].S.ended.text, /stimmen nicht/); } }); sameAI(r, [r.tabs[2].match.localSlot]);
  r = await match(2, { lag: 60, jitter: 10 }, { check: false, max: 1, during(w, T) { w.run(8000); T[1].sim.tick([{ p: 0, t: 'x' }]); w.run(20000); for (const t of T) assert.equal(t.S.ended.reason, 'desync'); } });
});
await test('Störer schickt Unsinn', async () => {
  const r = rng(4), junk = d => { const k = r(); return k < .2 ? r() * 1e9 - 5e8 : k < .3 ? null : k < .45 ? 'x'.repeat(r() * 50) + '|' + '|;~' : k < .5 ? NaN : k < .6 ? '__proto__' : d > 3 ? 0 : k < .8 ? Array.from({ length: r() * 6 }, () => junk(d + 1)) : Object.fromEntries(['g', 'n', 'x', 'w', 'b', 'v', 'L', 'c', 'r', 'q', 'm', 'h', 'k', '__proto__', '3'].filter(() => r() < .4).map(k => [k, junk(d + 1)])); };
  const res = await match(4, { lag: 60, jitter: 20 }, { length: 3000, during(w, T) {
    const spy = w.add('Fremder'), id = T[0].match.id; let room; spy.t.join('fw.' + T[0].lobby.r.code.toLowerCase()).then(x => room = x);
    return (async () => { await null; await null; for (let i = 0; i < 300; i++) { w.run(40); room.setState({ l: junk(0), h: junk(0), f: { ...Object(junk(0)), g: id, n: i + 1, x: 1e6, L: [[0, 3], [1, 5]], v: { 0: [1, 1] }, w: 'q|q|q', b: Math.floor(r() * 400) } }); }
      // Mitspieler (gültiger Platz) fälscht einzelne Felder zusätzlich zu seinen echten Frames
      const evil = T[3], set = evil.room.setState.bind(evil.room); evil.room.setState = p => set(p.f ? { f: { ...p.f, L: [[T[0].match.localSlot, 100]], v: { [T[1].match.localSlot]: [5, 1] }, c: { 1: 3 }, k: 1e9, x: 1e8, d: 99, m: 'zz'.repeat(12), q: [[r() * 100 | 0, '\u202e<img src=x>']], junk: junk(0) } } : p); w.run(30000); evil.room.setState = set; w.run(3000);
      assert(T.slice(0, 3).every(t => !t.S.ended), T.map(t => t.S.ended?.reason).join()); })(); } });
  return res.info;
});
await test('einer geht beim Laden', async () => { const r = await match(5, { lag: 60, jitter: 10 }, { length: 1000, options: { goneMs: 5000 }, during(w, T) { w.kill(T[1]); w.run(12000); } }); return r.info; });
// Nachbau der Plattform-Schnittstelle (docs/room.d.ts) über dem Test-Bus: gleiche Form, gleiche Fehler
function fakeRoom(bus, isRoot = true) {
  const errs = new Set(), cache = new Map(); let dead = null, snap = [], src = null;
  const room = {
    presence: async patch => { if (dead) throw { code: dead }; for (const k in patch) if (patch[k] === undefined || !/^[A-Za-z_][\w-]*$/.test(k)) throw { code: 'invalid_argument' }; if (!bus.setState(patch)) throw { code: 'invalid_argument' }; },
    peers: () => { const l = bus.peers(); if (l !== src) { src = l; snap = Object.freeze([{ peer: 'agent1', by: null, isMe: false, sameTab: false, kind: 'agent', guest: false, presence: { g: 5 }, updatedAt: 0 }, ...l.map(p => { let q = cache.get(p); if (!q) cache.set(p, q = Object.freeze({ peer: p.id, by: null, isMe: true, sameTab: p.id === bus.me, kind: 'viewer', guest: false, presence: Object.freeze(p.state), updatedAt: p.at })); return q; })]); } return snap; },
    onPeers: (f, e) => { errs.add(e); const off = bus.onPeers(() => f({ peers: room.peers(), joined: [], left: [], updated: [] })); return () => { errs.delete(e); off(); }; },
    onConnection: (f, e) => { errs.add(e); const off = bus.onConnection(f); return () => { errs.delete(e); off(); }; }, connected: () => !dead && bus.connected,
    kill(code) { dead = code; bus.leave(); for (const e of [...errs]) e?.({ code, message: '' }); },
  };
  if (isRoot) { room.rooms = []; room.join = async n => { if (!/^[a-z0-9][a-z0-9_.-]{0,47}$/.test(n)) throw { code: 'invalid_argument' }; const r = fakeRoom(await bus.join(n), false); room.rooms.push(r); return r; }; } else room.leave = async () => bus.leave();
  return room;
}
await test('Plattform-Raum (Nachbau)', async () => {
  const w = new World(8), T = [0, 1].map(i => { const t = w.add('R' + i, { lag: 70, jitter: 20 }); t.lobby.close = () => {}; t.fake = fakeRoom(t.t); t.lobby._closed = true; t.lobby = new Lobby({ transport: new RoomTransport(t.fake), version: 'r', catalog: CATALOG, nickname: 'R' + i, clock: { now: () => w.time, manual: true } }); t.lobby.onStart(m => { t.match = m; }); return t; });
  assert.notEqual(T[0].lobby.t.me, T[1].lobby.t.me); await startMatch(w, T, m => createMock({ ...m, length: 2400 })); w.run(5000);
  T[1].fake.rooms[0].kill('upstream_error'); const at = Date.now(); while (Date.now() - at < 2200) { await new Promise(r => setTimeout(r, 20)); w.run(20); }   // Plattform beendet den Raum: neu beitreten
  const S = T.map(t => t.session), k = T[0].sim.tickCount; w.run(4000); assert(T[0].sim.tickCount > k + 60, 'nach Neubeitritt weiter: ' + JSON.stringify(S.map(s => s?.status))); w.run(200000, () => T.every(t => t.sim.over)); assert.equal(T[0].sim.hash(), T[1].sim.hash()); assert(T.every(t => t.sim.over));
  T[1].match = null; for (const s of S) s.leave(); w.run(6000); assert(T.every(t => t.lobby.state.room === null));
});
console.log(fails ? fails + ' FEHLER' : 'alles in Ordnung'); process.exitCode = fails ? 1 : 0;
