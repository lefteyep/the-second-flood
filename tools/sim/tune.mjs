// Gleicht Völker (raceBySize) und Helden (heroes.*.Power) aus.
//   node tools/sim/tune.mjs <blöcke> <größe> <start> <ausgabe.json> [zusatz.json]   spielt mit zufällig leicht verstellten Werten
//   node tools/sim/tune.mjs fit <ausgabe1.json> [ausgabe2.json …] [--write]          rechnet daraus die neuen Werte, --write trägt sie ein
// --alle: alle sieben Völker angleichen
// --neue: die ersten vier Völker und ihre Helden bleiben, wie sie sind; nur die danach werden angeglichen
// Statt einzelne Quoten zu vergleichen, werden alle Aufstellungen gemeinsam ausgewertet (Plackett-Luce). Zählt vor allem der Sieg, die Plätze dahinter nur wenig. Alte Ausgaben lassen sich weiter mitverwenden, solange die Regeln gleich sind.
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { readFileSync, writeFileSync } from 'node:fs';
import { play, loadWith } from './lab.mjs';
import { merge } from '../../game/js/sim/data.js';
const FILE = new URL('../../game/data/browser_tuning.json', import.meta.url);
const LATE = 0.15; // Gewicht der Plätze 2 bis 4. Volles Gewicht verzerrt: Manche Völker werden oft Zweite, gewinnen aber selten
const mul = s => () => { s = Math.imul(s ^ s >>> 15, 0x2c1b3c6d) + 0x9e3779b9 | 0; return ((s ^ s >>> 13) >>> 0) / 4294967296; };
if (!isMainThread && workerData?.tune) {
  const { size, extra } = workerData, base = await loadWith(extra), H = Object.keys(base.heroes), R = base.races;
  parentPort.on('message', async ([b, rot]) => {
    const r = mul(b * 104729 + 17), x = {}, y = {}; for (let i = 0; i < 5; i++) r(); for (const h of H) x[h] = (r() - 0.5) * 0.4; for (const q of R) y[q] = (r() - 0.5) * 0.12;
    const over = merge(extra, { heroes: Object.fromEntries(H.map(h => [h, { Power: (base.heroes[h].Power ?? 1) * Math.exp(x[h]) }])), raceBySize: { [size]: Object.fromEntries(R.map(q => [q, (base.tuning.raceBySize?.[size]?.[q] ?? 1) * Math.exp(y[q])])) } });
    const g = play(await loadWith(over), { ai: extra._ai || 'normal', auswahl: R.length > 4 }, b, rot, size); for (const h of H) x[h] += Math.log(base.heroes[h].Power ?? 1); for (const q of R) y[q] += Math.log(base.tuning.raceBySize?.[size]?.[q] ?? 1); // gespeichert wird der wirklich gespielte Wert
    parentPort.postMessage({ size, b, rot, x, y, win: g.win, out: g.out, t: g.t, teams: [0, 1, 2, 3].map(t => { const p = g.p.filter(p => p.team === t); return { race: p[0].race, heroes: p.filter(q => q.hero).map(q => q.hero) }; }) });
  });
} else if (process.argv[2] === 'fit') {
  const files = process.argv.slice(3).filter(f => !f.startsWith('--')), G = files.flatMap(f => JSON.parse(readFileSync(f, 'utf8'))), data = await loadWith(process.argv.includes('--neue') || process.argv.includes('--alle') ? { neueVoelker: true } : {}), H = Object.keys(data.heroes), RC = data.races, sizes = [...new Set(G.map(g => g.size))].sort();
  const T0 = JSON.parse(readFileSync(FILE, 'utf8')); for (const g of G) { g.x = Object.fromEntries(H.map(h => [h, g.x[h] - Math.log(T0.heroes[h]?.Power ?? 1)])); g.y = Object.fromEntries(RC.map(q => [q, g.y[q] - Math.log(T0.raceBySize?.[g.size]?.[q] ?? 1)])); } // Abstand zu den Werten, die jetzt eingetragen sind
  const avgH = {}; for (const g of G) { const a = avgH[g.size] ??= []; for (const t of g.teams) a.push(t.heroes.length); } for (const s in avgH) avgH[s] = avgH[s].reduce((a, b) => a + b, 0) / avgH[s].length; // Helden je Ecke
  const names = [], ix = k => { let i = names.indexOf(k); if (i < 0) i = names.push(k) - 1; return i; };
  for (const s of sizes) { for (const h of H) ix(`h${s}${h}`); for (const q of RC) ix(`r${s}${q}`); ix(`bh${s}`); ix(`br${s}`); for (const e of [1, 2, 3]) ix(`e${s}${e}`); }
  const obs = G.filter(g => g.win >= 0).map(g => ({ order: [0, 1, 2, 3].sort((a, b) => (b === g.win ? 1e9 : g.out[b]) - (a === g.win ? 1e9 : g.out[a])), f: g.teams.map((t, i) => { const v = new Map(), add = (k, w) => v.set(ix(k), (v.get(ix(k)) || 0) + w); for (const h of t.heroes) { add(`h${g.size}${h}`, 1); add(`bh${g.size}`, g.x[h]); } add(`r${g.size}${t.race}`, 1); add(`br${g.size}`, g.y[t.race]); if (i) add(`e${g.size}${i}`, 1); return [...v]; }) }));
  const n = names.length, w = new Float64Array(n), prior = names.map(k => k[0] === 'h' ? 4 : k[0] === 'r' ? 4 : k[0] === 'e' ? 4 : 0.01); let HS;
  for (let it = 0; it < 25; it++) { const g = new Float64Array(n); HS = Array.from({ length: n }, () => new Float64Array(n)); for (let i = 0; i < n; i++) { g[i] -= prior[i] * w[i]; HS[i][i] += prior[i]; }
    for (const o of obs) for (let k = 0; k < 3; k++) { const c = k ? LATE : 1, set = o.order.slice(k), u = set.map(t => Math.exp(o.f[t].reduce((a, [i, v]) => a + w[i] * v, 0))), S = u.reduce((a, b) => a + b), m = new Map(); set.forEach((t, j) => { for (const [i, v] of o.f[t]) m.set(i, (m.get(i) || 0) + v * u[j] / S); }); for (const [i, v] of o.f[set[0]]) g[i] += c * v; for (const [i, v] of m) g[i] -= c * v; set.forEach((t, j) => { for (const [a, x] of o.f[t]) for (const [b, y] of o.f[t]) HS[a][b] += c * x * y * u[j] / S; }); for (const [a, x] of m) for (const [b, y] of m) HS[a][b] -= c * x * y; }
    const d = solve(HS, g); let mx = 0; for (let i = 0; i < n; i++) { w[i] += d[i]; mx = Math.max(mx, Math.abs(d[i])); } if (mx < 1e-6) break; }
  const cov = inv(HS), W = k => w[ix(k)], se = k => Math.sqrt(cov[ix(k)][ix(k)]);
  console.log(`${obs.length} Spiele`); for (const s of sizes) console.log(`Größe ${s}: Wirkung Heldenstärke ${W('bh' + s).toFixed(2)}±${se('bh' + s).toFixed(2)}, Volk ${W('br' + s).toFixed(1)}±${se('br' + s).toFixed(1)} | Ecken gegen NW: ${[1, 2, 3].map(e => `${['', 'NO', 'SO', 'SW'][e]} ${W(`e${s}${e}`).toFixed(2)}±${se(`e${s}${e}`).toFixed(2)}`).join(' ')}`);
  const t = JSON.parse(readFileSync(FILE, 'utf8')), bar = q => sizes.reduce((a, s) => a + (s === 3 ? 1 : 1) * q(s), 0) / sizes.length;
  // Held: Abstand zum Schnitt des eigenen Volks, gemittelt über die Teamgrößen; Rest gleicht das Volk je Größe aus
  for (const q of RC) { const l = data.race[q].heroes, dH = {}; const mean = s => l.reduce((a, h) => a + W(`h${s}${h}`), 0) / l.length;
    for (const h of l) { const d = bar(s => (W(`h${s}${h}`) - mean(s)) / Math.max(0.4, W('bh' + s))), old = t.heroes[h]?.Power ?? 1, neu = process.argv.includes('--neue') && RC.indexOf(q) < 4 ? old : Math.min(2, Math.max(0.55, old * Math.exp(-0.9 * Math.max(-0.45, Math.min(0.45, d))))); dH[h] = Math.log(neu / old); console.log(` ${h.slice(3).padEnd(12)} ${sizes.map(s => `${s}: ${(W(`h${s}${h}`) - mean(s)).toFixed(2)}±${se(`h${s}${h}`).toFixed(2)}`).join('  ')}   Stärke ${old} -> ${neu.toFixed(3)}`); (t.heroes[h] ??= {}).Power = +neu.toFixed(3); }
    for (const s of sizes) { const nH = avgH[s], u = W(`r${s}${q}`) + nH * mean(s) + nH * W('bh' + s) * l.reduce((a, h) => a + dH[h], 0) / l.length; (t._u ??= {})[s + q] = u; } }
  for (const s of sizes) { const alt = RC.slice(0, 4), m = alt.reduce((a, q) => a + t._u[s + q], 0) / 4; for (const q of RC) { if (process.argv.includes('--neue') && alt.includes(q)) continue; const old = t.raceBySize[s][q] ?? 1, neu = old * Math.exp(-0.9 * (t._u[s + q] - m) / Math.max(4, W('br' + s))); console.log(` ${s} je Team ${q.padEnd(7)} ${(t._u[s + q] - m).toFixed(2)}  Faktor ${old} -> ${neu.toFixed(3)}`); t.raceBySize[s][q] = +neu.toFixed(3); } }
  delete t._u; if (t.raceBySize[1] && t.raceBySize[3] && !sizes.includes(2)) t.raceBySize[2] = Object.fromEntries(RC.map(q => [q, +Math.sqrt(t.raceBySize[1][q] * t.raceBySize[3][q]).toFixed(3)]));
  if (process.argv.includes('--write')) { writeFileSync(FILE, JSON.stringify(t, null, 1)); console.log('eingetragen'); }
} else {
  const [, , n = 40, size = 3, start = 1, out, ex] = process.argv, extra = ex ? JSON.parse(readFileSync(ex, 'utf8')) : {}, jobs = [], res = [], t0 = Date.now(); for (let b = 0; b < +n; b++) for (let r = 0; r < 4; r++) jobs.push([+start + b, r]);
  await Promise.all(Array.from({ length: +(process.env.FW_WORKERS || 4) }, () => new Promise((ok, bad) => { const w = new Worker(new URL(import.meta.url), { workerData: { tune: true, size: +size, extra } }), go = () => jobs.length ? w.postMessage(jobs.shift()) : (w.terminate(), ok()); w.on('message', r => { res.push(r); go(); }); w.on('error', bad); go(); })));
  writeFileSync(out, JSON.stringify(res)); console.log(`${res.length} Spiele in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
}
function solve(A, b) { const n = b.length, M = A.map((r, i) => [...r, b[i]]); for (let i = 0; i < n; i++) { let p = i; for (let j = i + 1; j < n; j++) if (Math.abs(M[j][i]) > Math.abs(M[p][i])) p = j; [M[i], M[p]] = [M[p], M[i]]; for (let j = i + 1; j < n; j++) { const f = M[j][i] / M[i][i]; if (f) for (let k = i; k <= n; k++) M[j][k] -= f * M[i][k]; } } const x = new Float64Array(n); for (let i = n - 1; i >= 0; i--) { let s = M[i][n]; for (let k = i + 1; k < n; k++) s -= M[i][k] * x[k]; x[i] = s / M[i][i]; } return x; }
function inv(A) { const n = A.length; return Array.from({ length: n }, (_, j) => solve(A, Array.from({ length: n }, (_, i) => +(i === j)))).map(c => c); }
