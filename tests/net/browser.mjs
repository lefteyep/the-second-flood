// Zwei bzw. drei echte Chrome-Tabs über BroadcastChannel: node tests/net/browser.mjs
import assert from 'node:assert/strict'; import { open } from '../../tools/browser.mjs';
const Q = 'dev/net.html?net=local&lag=100&jitter=40&loss=0.03', { page: first, port, close } = await open('dev/net.html?net=aus', { w: 1280, h: 1100 }), ctx = await first.context().browser().newContext({ viewport: { width: 1280, height: 1100 } });
await first.close();
const sleep = ms => new Promise(r => setTimeout(r, ms)), add = async () => { const p = await ctx.newPage(); p.on('pageerror', e => console.log('[Tab-Fehler]', e.message)); await p.goto(`http://localhost:${port}/${Q}`); await p.waitForFunction(() => window.T?.lobby); return p; };
const wait = async (p, fn, arg, ms = 30000) => { const end = Date.now() + ms; while (Date.now() < end) { if (await p.evaluate(fn, arg)) return true; await sleep(100); } throw new Error('Zeit um: ' + fn); };   // ohne Bildtakt, geht auch im verdeckten Tab
const cmp = async (...P) => { const H = await Promise.all(P.map(p => p.evaluate(() => T.hashes))); let n = 0; for (const k in H[0]) if (H.every(h => k in h)) { assert(H.every(h => h[k] === H[0][k]), 'ungleich ' + k); n++; } return n; };
let A;
try {
  A = await add(); const B = await add();
  console.log('Sichtbarkeit A/B', await A.evaluate(() => document.visibilityState), await B.evaluate(() => document.visibilityState));
  await A.evaluate(() => { T.lobby.setNickname('Mira'); return T.lobby.create({ teamSize: 1, ai: 'normal' }); }); await wait(B, () => T.lobby.state.games.length === 1);
  const r = await B.evaluate(() => { T.lobby.setNickname('Jörg'); return T.lobby.join(T.lobby.state.games[0].code); }); assert(r.ok, JSON.stringify(r));
  await B.evaluate(() => { T.lobby.setRace('Orc'); T.lobby.setReady(true); T.lobby.sendChat('Los geht’s'); }); await wait(A, () => T.lobby.state.room.canStart && T.lobby.state.room.chat.length === 1);
  await A.bringToFront(); await A.screenshot({ path: 'shots/net/lobby.png' });
  await A.evaluate(() => T.lobby.start()); for (const p of [A, B]) await wait(p, () => T.sim?.tickCount > 60);
  const s0 = Date.now(), k0 = await A.evaluate(() => T.sim.tickCount);
  for (const p of [A, B]) await p.evaluate(() => { window.iv = setInterval(() => T.session.submit({ t: 'amove', ids: 'all', x: Math.random() * 60 - 30, z: Math.random() * 60 - 30 }), 700); });
  assert(await A.evaluate(() => { T.session.submit({ t: 'move', ids: 'all', x: 3, z: 4 }); return T.feedback.x === 3; }));
  await sleep(20000); const k1 = await A.evaluate(() => T.sim.tickCount); console.log('Schritte/s', ((k1 - k0) / ((Date.now() - s0) / 1000)).toFixed(1), 'Vergleiche gleich', await cmp(A, B));
  const info = p => p.evaluate(() => { const l = T.session.stats.inputLag.slice().sort((a, b) => a - b); return { schritt: T.sim.tickCount, delay: T.session.delay, turnMs: T.session.turnMs, median: Math.round(l[l.length >> 1]), p95: Math.round(l[Math.floor(l.length * .95)]), still: T.session.stats.stalls, stillMs: Math.round(T.session.stats.stallMs), ping: T.session.status.ping, bild: T.frames, vis: document.visibilityState }; });
  console.log('A', await info(A)); console.log('B', await info(B)); await A.screenshot({ path: 'shots/net/spiel.png' });
  // B verdeckt: läuft B weiter?
  const f0 = await B.evaluate(() => [T.frames, T.sim.tickCount]); await A.bringToFront(); await sleep(15000); const f1 = await B.evaluate(() => [T.frames, T.sim.tickCount, document.visibilityState]); console.log('B im Hintergrund: Bilder', f1[0] - f0[0], 'Schritte', f1[1] - f0[1], f1[2]);
  // Bildtakt in B ganz abschalten (wie verdeckter Tab): der Worker muss die Sitzung tragen
  await B.evaluate(() => { window.requestAnimationFrame = () => 0; }); await sleep(300); const g0 = await B.evaluate(() => [T.frames, T.sim.tickCount]); await sleep(10000); const g1 = await B.evaluate(() => [T.frames, T.sim.tickCount]); console.log('B ohne Bildtakt: Bilder', g1[0] - g0[0], 'Schritte in 10 s', g1[1] - g0[1]); assert(g1[1] - g0[1] > 170);
  console.log('Vergleiche gleich', await cmp(A, B));
  await B.close(); const c0 = Date.now(); await wait(A, () => T.sim.players[T.match.players.find(p => p.name === 'Jörg').slot].ai === 'normal', null, 40000); console.log('B zugemacht, Computer übernimmt nach', Date.now() - c0, 'ms'); console.log(await A.evaluate(() => T.session.status.notices.map(n => n.text)));
  const C = await add(); await sleep(1500); const j = await C.evaluate(() => T.lobby.join(T.lobby.state.games[0].code)); console.log('Beitritt zu laufendem Spiel:', j.text); assert.equal(j.code, 'running');
  await A.evaluate(() => { clearInterval(iv); T.session.leave(); }); await wait(A, () => T.lobby.state.room === null && T.lobby.session === null); console.log('fertig');
} finally { await close(); }
