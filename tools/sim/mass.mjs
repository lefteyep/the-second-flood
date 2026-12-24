// Massentest: node tools/sim/mass.mjs [anzahl=60] [groesse=3] [test=mix|persona|race|ai|'hard>normal' (ein Team gegen drei)] [json-Überschreibung für browser_tuning] [arbeiter=3]
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { getData, readData, createSim, roster } from '../../tests/sim/lib.mjs'; import { merge } from '../../game/js/sim/data.js';
import { loadData } from '../../game/js/sim/data.js';
process.stdout.on('error', () => {});
const PS = ['tech', 'weapons', 'hero', 'siege', 'balanced'];
if (!isMainThread) {
  const { size, test, over } = workerData; 
  const data = await loadData(async n => { const t = await readData(n).catch(e => { if (n.endsWith('.json')) return '{}'; throw e; }); return n === 'browser_tuning.json' ? JSON.stringify(merge(JSON.parse(t), over)) : t; });
  parentPort.on('message', seed => {
    const R = data.races, k = Math.floor(seed / 4); let races = [0, 1, 2, 3].map(t => R[(t + seed) % R.length]); if (R.length > 2 && test === 'race') { const a = seed % R.length, b = (a + 1 + k % (R.length - 1)) % R.length; races = [R[a], R[b], R[a], R[b]]; }
    const personas = test === 'persona' ? [0, 1, 2, 3].map(t => PS[(seed + t + (t >= seed % 5 ? 0 : 0)) % 5]) : [0, 1, 2, 3].map(t => PS[(seed * 7 + t * 3 + k) % 5]);
    const s = createSim({ data, seed, teamSize: size, players: roster(data, { heroCount: 1, size, seed, races, personas: test === 'persona' ? personas : undefined, ai: test.includes('>') ? [0, 1, 2, 3].map(t => test.split('>')[(t + k) % 4 ? 1 : 0]) : test === 'ai' ? [0, 1, 2, 3].map(t => ['easy', 'normal', 'hard', 'normal'][(t + k) % 4]) : 'normal' }) });
    const lead = {}; let first = 0, down = 0, mx = 0, stuck = 0, moving = 0, sw = 0, last = -1, wm = 0; const T = s.players.filter(Boolean), w = t => T.filter(p => p.team === t).reduce((a, p) => a + p.goldEarned, 0) + s.barracks.filter(b => b.team === t && b.alive).reduce((a, b) => a + 400 + 0.12 * b.hp, 0);
    let quiet = 0;
    while (!s.over && s.time < 3000) { s.tick([]); let hit = false; for (const e of s.events) { if (e.type === 'hit') hit = true; if (e.type === 'barracksDown' && !down) down = s.time; } if (hit && !first) first = s.time; if (hit) last = s.time; if (first && s.time - last > 5) quiet++; mx = Math.max(mx, s.units.size); if (s.tickCount % 20 === 0) for (const u of s.units.values()) { if (u.want) moving++; if (u.stuck > 2) stuck++; }
      for (const m of [5, 10, 15]) if (s.tickCount === m * 1200) lead[m] = [0, 1, 2, 3].filter(t => !s.teamOut[t]).sort((a, b) => w(b) - w(a))[0]; }
    parentPort.postMessage({ t: s.time, win: s.winner, open: !s.over, lead, first, down, mx, stuck, moving, quiet: quiet / s.tickCount, p: T.map(p => ({ team: p.team, race: p.race, hero: p.hero, persona: p.persona, ai: p.ai, lost: p.lost, lv: p.heroLevel, d: p.deaths, hk: p.heroKills, min: s.time / 60, k: p.kills, tier: p.tier, gold: p.goldEarned, dmg: p.stats, items: p.items, w: p.weapon })) });
  });
} else {
  const [, , n = 60, size = 3, test = 'mix', over = '{}', W = +process.env.FW_W || 3] = process.argv, res = []; let next = 1; const t0 = Date.now();
  await Promise.all(Array.from({ length: +W }, () => new Promise(ok => { const w = new Worker(new URL(import.meta.url), { workerData: { size: +size, test, over: JSON.parse(over) } }); const go = () => next <= +n ? w.postMessage(next++ + (+process.env.FW_SEED || 0)) : (w.terminate(), ok()); w.on('message', r => { res.push(r); go(); }); w.on('error', e => { console.log(e); go(); }); go(); })));
  if (process.env.FW_OUT) (await import('node:fs')).writeFileSync(process.env.FW_OUT, JSON.stringify(res));
  const q = (a, f) => { const s = [...a].sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(s.length * f))]; }, avg = a => a.reduce((x, y) => x + y, 0) / Math.max(1, a.length), t = res.map(r => r.t / 60), P = res.flatMap(r => r.p.map(p => ({ ...p, won: p.team === r.win && !r.open }))), pct = x => (100 * x).toFixed(1);
  const grp = k => Object.entries(P.reduce((o, p) => { (o[p[k]] ??= []).push(p.won); return o; }, {})).sort().map(([a, l]) => `${a} ${pct(avg(l.map(Number)))}% (${l.length / size})`).join(' | ');
  console.log(`${n}x${size} ${test} ${over} [${((Date.now() - t0) / 1000).toFixed(0)}s] Dauer Mittel ${avg(t).toFixed(1)} (10% ${q(t, .1).toFixed(1)}, 90% ${q(t, .9).toFixed(1)}) offen ${res.filter(r => r.open).length} | erster Treffer ${q(res.map(r => r.first), .9)}s | erste Kaserne ${(avg(res.map(r => r.down)) / 60).toFixed(1)}`);
  console.log(' Führung gewinnt', [5, 10, 15].map(m => { const l = res.filter(r => r.lead[m] !== undefined); return `${m}: ${pct(avg(l.map(r => +(r.lead[m] === r.win))))}%/${l.length}`; }).join('  '), '| ruhig', pct(avg(res.map(r => r.quiet))), '% | klemmt', (1000 * res.reduce((a, r) => a + r.stuck, 0) / res.reduce((a, r) => a + r.moving, 0)).toFixed(2), 'Promille | max Einheiten', Math.max(...res.map(r => r.mx)));
  console.log(' Volk', grp('race'), '\n Held', grp('hero'), '\n Ausgaben', grp('persona'), test === 'ai' || test.includes('>') ? '\n KI ' + grp('ai') : '');
  console.log(' Held je Minute:', Object.entries(P.reduce((o, p) => { (o[p.hero] ??= []).push(p); return o; }, {})).sort().map(([h, l]) => `${h} Schaden ${avg(l.map(p => p.dmg.hero / p.min)).toFixed(0)} an Helden ${avg(l.map(p => p.dmg.heroDamage / p.min)).toFixed(0)} Tode ${avg(l.map(p => p.d)).toFixed(1)} Heldenkills ${avg(l.map(p => p.hk)).toFixed(1)}`).join('\n   '));
  if (test === 'ai' || test.includes('>')) console.log(' KI je Minute:', Object.entries(P.reduce((o, p) => { (o[p.ai] ??= []).push(p); return o; }, {})).sort().map(([h, l]) => `${h} Held ${avg(l.map(p => p.dmg.hero / p.min)).toFixed(0)} gesamt ${avg(l.map(p => p.dmg.damage / p.min)).toFixed(0)} Tode ${avg(l.map(p => p.d)).toFixed(1)} HK ${avg(l.map(p => p.hk)).toFixed(1)} Gold ${avg(l.map(p => p.gold / p.min)).toFixed(0)} Kills ${avg(l.map(p => p.k / p.min)).toFixed(1)} verloren ${avg(l.map(p => p.lost / p.min)).toFixed(1)} Stufe ${avg(l.map(p => p.lv)).toFixed(1)}`).join('\n   '));
  console.log(' je Spieler: Heldenstufe', avg(P.map(p => p.lv)).toFixed(1), 'Tode', avg(P.map(p => p.d)).toFixed(1), 'Kills', avg(P.map(p => p.k)).toFixed(0), 'Gold', avg(P.map(p => p.gold)).toFixed(0), 'Kasernenstufe', avg(P.map(p => p.tier)).toFixed(1), 'Items', avg(P.map(p => p.items)).toFixed(1), 'Waffen', avg(P.map(p => p.w)).toFixed(1));
}
