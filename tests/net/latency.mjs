// Vergleich der Zuglängen: node tests/net/latency.mjs
import { World, startMatch, rng } from './world.mjs'; import { createMock } from './mocksim.mjs';
const pct = (a, p) => { const s = [...a].sort((x, y) => x - y); return Math.round(s[Math.floor(s.length * p)] ?? 0); };
for (const [name, net] of [['30 ms', { lag: 30, jitter: 10 }], ['80 ms', { lag: 80, jitter: 30 }], ['150 ms', { lag: 150, jitter: 50 }], ['250 ms', { lag: 250, jitter: 60 }], ['80 ms, 3% Verlust', { lag: 80, jitter: 30, loss: .03 }]])
  for (const turnTicks of [2, 3, 4]) {
    const w = new World(2), T = Array.from({ length: 6 }, (_, i) => w.add('S' + i, net)); await startMatch(w, T, m => createMock({ ...m, length: 3600 }), { options: { turnTicks, ...{ 2: { maxDelay: 6, panicDelay: 10 }, 3: { maxDelay: 4, panicDelay: 8 }, 4: { maxDelay: 3, panicDelay: 6 } }[turnTicks] } });
    const S = T.map(t => t.session), R = T.map((_, i) => rng(i)); T.forEach((t, i) => { t.room = [...t.t._rooms.values()][0]; t.n0 = t.room.stats.sent; t.onFrame = () => { if (R[i]() < .03) t.session.submit({ t: 'move', ids: 'army', x: 0, z: R[i]() * 50 }); }; });
    w.run(30000); for (const s of S) s.stats.inputLag.length = s.stats.stalls = s.stats.stallMs = 0; const t0 = w.time; w.run(120000);
    const lag = S.flatMap(s => s.stats.inputLag); console.log(`${name}, Zug ${turnTicks * 50} ms: Median ${pct(lag, .5)}, 95% ${pct(lag, .95)}, Stillstand ${Math.round(Math.max(...S.map(s => s.stats.stallMs)))} ms in 120 s, ${((T[0].room.stats.sent - T[0].n0) / ((w.time - t0) / 1000 + 30)).toFixed(1)}/s`);
  }
