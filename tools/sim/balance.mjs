// Gleicht Völker (raceBySize) und Helden (heroes.*.Power) in browser_tuning.json schrittweise an: node tools/sim/balance.mjs [runden=6] [spiele3=80] [spiele1=140]
import { execFileSync } from 'node:child_process'; import { readFileSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os';
const F = new URL('../../game/data/browser_tuning.json', import.meta.url), M = new URL('./mass.mjs', import.meta.url).pathname, [, , R = 6, N3 = 80, N1 = 140, K = 1] = process.argv, lg = p => Math.log(p / (1 - p));
for (let r = 0; r < +R; r++) {
  const t = JSON.parse(readFileSync(F, 'utf8')), H = {}, k = K * 0.75 ** r;
  for (const [size, n] of [[3, N3], [1, N1]]) {
    const out = `${tmpdir()}/fw_bal_${process.pid}.json`; const txt = execFileSync('node', [M, n, size], { env: { ...process.env, FW_OUT: out }, encoding: 'utf8' }); console.log(`-- Runde ${r + 1} Größe ${size}`, txt.split('\n').slice(0, 5).join('\n'));
    const res = JSON.parse(readFileSync(out, 'utf8')), race = {}, hero = {}; for (const m of res) for (const p of m.p) { for (const [o, key] of [[race, p.race], [hero, p.hero]]) { (o[key] ??= [0, 0]); o[key][0] += p.team === m.win; o[key][1]++; } (hero[p.hero].race = p.race); }
    const w = ([a, b]) => (a / size + 1) / (b / size + 4); t.raceBySize[size] ??= {}; for (const x in race) t.raceBySize[size][x] = +((t.raceBySize[size][x] ?? 1) * Math.exp(-0.085 * k * (lg(w(race[x])) - lg(0.25)))).toFixed(3); // mittelt sich über 1
    for (const h in hero) (H[h] ??= []).push(lg(w(hero[h])) - lg(w(race[hero[h].race])));
  }
  for (const s of ['1', '3']) { const v = Object.values(t.raceBySize[s]), a = v.reduce((x, y) => x + y) / v.length; for (const x in t.raceBySize[s]) t.raceBySize[s][x] = +(t.raceBySize[s][x] / a).toFixed(3); }
  t.raceBySize[2] = Object.fromEntries(Object.keys(t.raceBySize[1]).map(x => [x, +((t.raceBySize[1][x] + t.raceBySize[3][x]) / 2).toFixed(3)]));
  for (const h in H) { const d = H[h].reduce((a, b) => a + b, 0) / H[h].length, q = (t.heroes[h] ??= {}); q.Power = +Math.min(1.7, Math.max(0.65, (q.Power ?? 1) * Math.exp(-0.16 * k * d))).toFixed(3); }
  writeFileSync(F, JSON.stringify(t, null, 1)); console.log(JSON.stringify(t.raceBySize), JSON.stringify(Object.fromEntries(Object.entries(t.heroes).map(([a, b]) => [a.slice(3), b.Power]))));
}
