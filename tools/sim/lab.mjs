// Regellabor: vergleicht Fassungen der Regeln oder Computergegner mit denselben Aufstellungen.
//   node tools/sim/lab.mjs <plan.json> [blöcke=20] [größe=3] [start=1] [ausgabe.jsonl]
// plan.json: { "name": { "over": {…Zusatz zu browser_tuning.json…}, "ai": "normal" | ["hard","alt","alt","alt"], "persona": [...4], "races": [...4] }, … }
// Ein Block sind vier Spiele: dieselben vier Teams wandern durch alle vier Ecken. Team k der Aufstellung steht im Spiel r in Ecke (k + r) % 4.
// Alle Fassungen bekommen je Block dieselben Aufstellungen und Startwerte, Unterschiede kommen also nur von der Änderung.
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { readFileSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { readData, createSim } from '../../tests/sim/lib.mjs';
import { vorsprung } from '../../game/js/sim/flut.js';
import { loadData, merge, NEUE_VOELKER } from '../../game/js/sim/data.js';

const PERSONAS = ['tech', 'weapons', 'hero', 'siege', 'balanced'];
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const pickOf = (r, a) => a[Math.floor(r() * a.length)];
export const loadWith = over => loadData(async n => { const t = await readData(n).catch(e => { if (n.endsWith('.json')) return '{}'; throw e; }); return n === 'browser_tuning.json' ? JSON.stringify(merge(JSON.parse(t), over || {})) : t; });
class Fields extends Map { get size() { return 0; } } // Wegfelder hängen nur von den Kasernenplätzen ab und gelten für alle Spiele gleicher Größe
const fields = {};

export function play(data, v, block, rot, size) { const cpu0 = performance.now(); let stuck = 0, moving = 0;
  const r = rng(block * 7919 + 13), lineup = [0, 1, 2, 3].map(() => pickOf(r, data.races)), cast = [], spare = [];
  if (!v.races && block % 2) { const s = [...data.races]; for (let i = 3; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [s[i], s[j]] = [s[j], s[i]]; } s.forEach((x, i) => { lineup[i] = x; }); } // jeder zweite Block: alle vier Völker
  if (v.mirror) lineup.fill(data.races[block % data.races.length]); // alle vier Ecken dasselbe Volk
  if (v.orders) { const [a, b, c, d] = data.races; [[b, c, d], [b, d, c], [c, b, d], [c, d, b], [d, b, c], [d, c, b]][block % 6].forEach((x, i) => { lineup[i + 1] = x; }); lineup[0] = a; } // alle 24 Sitzordnungen der vier Völker (6 Reihenfolgen, 4 Drehungen)
  const SO = v.sonderOrders ? [v.sonder[0], ...[[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]][block % 6].map(i => v.sonder[i])] : v.sonder; // vier Regeln in allen 24 Sitzordnungen
  if (v.auswahl) { const R = data.races, C = []; for (let a = 0; a < R.length; a++) for (let b = a + 1; b < R.length; b++) for (let c = b + 1; c < R.length; c++) for (let d = c + 1; d < R.length; d++) C.push([a, b, c, d]); const q = C[block * 11 % C.length].map(i => R[i]); for (let i = 3; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [q[i], q[j]] = [q[j], q[i]]; } q.forEach((x, i) => { lineup[i] = x; }); } // mehr als vier Völker: jede Viererauswahl gleich oft
  const P = []; for (let k = 0; k < 4; k++) { const race = v.races?.[k] ?? lineup[k], team = (k + rot) % 4, H = data.race[race].heroes, off = Math.floor(r() * 3);
    for (let i = 0; i < size; i++) { const p = pickOf(r, PERSONAS); const hero = v.heroes?.[k]?.[i] ?? (v.dritte && H.length > 2 && data.tuning.sieben && NEUE_VOELKER.includes(race) && r() < v.dritte ? H[2] : block % 3 ? pickOf(r, H) : H[(off + i) % H.length]), hat = i < (v.heroCount ?? 1); P.push({ slot: team * 3 + i, race, hero: hat ? hero : null, name: 'KI', ai: Array.isArray(v.ai) ? v.ai[k] : v.ai || 'normal', persona: v.persona?.[k] ?? p, plan: v.plan?.[k], opening: v.opening?.[k], ...(SO ? { sonder: SO[k] ?? null } : {}) }); if (!hat && i === 1) spare[team] = hero; cast[team] = k; } } // ein Held je Ecke, mit heroCount mehr
  P.sort((a, b) => a.slot - b.slot);
  const s = createSim({ data, seed: block * 4 + rot, teamSize: size, bridge: v.bridge ?? true, players: P, flut: v.flut }); s.nav.cache = fields[size] ??= new Fields();
  if (v.allyGold != null) for (const p of s.players) if (p && !p.hero) p.gold = v.allyGold;
  const T = s.players.filter(Boolean), worth = t => T.filter(p => p.team === t).reduce((a, p) => a + p.goldEarned, 0) + s.barracks.filter(b => b.team === t && b.alive).reduce((a, b) => a + 400 + 0.12 * b.hp, 0);
  const out = [0, 0, 0, 0], down = [], lead = {}; let leader = -1, swaps = 0, dC = 0, dH = 0, dA = 0, held = 0, contested = 0, secs = 0, units = 0, mx = 0, burnt = 0, heroDead = 0, heroN = 0, riders = 0, turnDeaths = 0;
  const vs = {}; let vorher = null, flutAt = 0;
  while (!s.over && s.time < 3000) {
    if (v.lateAt && s.tickCount === v.lateAt * 20) for (const p of T) if (p.index === 1 && !p.hero) { p.hero = spare[p.team]; s.refreshCosts(p); } // zweiter Held je Ecke ab diesem Zeitpunkt kaufbar, bezahlt aus dem Gold des zweiten Platzes
    s.tick([]);
    if (s.tickCount % 1200 === 0) { const m = s.tickCount / 1200; if (m >= 8 && m <= 14) vs[m] = [vorsprung(s), s.teamOut.filter(x => !x).length]; }
    for (const e of s.events) {
      if (e.type === 'flut' && e.phase === 'zeichen') { flutAt = s.time; vorher = [0, 1, 2, 3].map(t => s.teamOut[t] ? 0 : worth(t)); }
      if (e.type === 'barracksDown') { down.push([Math.round(s.time), e.team, e.by < 0 ? -1 : s.players[e.by].team]); if (e.by < 0 || s.burning) burnt++; }
      else if (e.type === 'teamOut') out[e.team] = s.time;
      else if (e.type === 'death' && e.kind !== 'summon' && e.killer) { const d = Math.sqrt(e.x * e.x + e.z * e.z); if (d < 20) dC++; else if (Math.abs(e.x) > 42 && Math.abs(e.z) > 42) dH++; else dA++; if (s.bridge.state !== 'idle' && d > 16 && d < 45) turnDeaths++; }
    }
    if (s.tickCount % 20 === 0) {
      secs++; units += s.units.size; mx = Math.max(mx, s.units.size); if (s.center.team >= 0) held++; if (s.center.share.filter(x => x > 0.15).length > 1) contested++;
      for (const p of T) if (p.alive && p.heroBought) { heroN++; if (!p.heroAlive) heroDead++; }
      if (s.time > 180 && secs % 10 === 0) { let b = -1, bw = 0, cur = leader >= 0 ? worth(leader) : 0; for (let t = 0; t < 4; t++) if (!s.teamOut[t]) { const w = worth(t); if (w > bw) { bw = w; b = t; } } if (b !== leader && (leader < 0 || s.teamOut[leader] || bw > cur * 1.03)) { if (leader >= 0) swaps++; leader = b; } } // Führungswechsel erst ab 3 % Vorsprung
      for (const m of [5, 8, 10, 12, 15]) if (secs === m * 60) { const w = [0, 1, 2, 3].map(t => s.teamOut[t] ? 0 : worth(t)), o = [0, 1, 2, 3].sort((a, b) => w[b] - w[a]); lead[m] = [o[0], o.findLast(t => w[t] > 0)]; }
    }
  }
  const W = s.over ? s.winner : -1;
  return { b: block, rot, t: s.time, win: W, winK: W < 0 ? -1 : cast[W], down, out, lead, swaps, dC, dH, dA, held: held / secs, contested: contested / secs, units: units / secs, mx, burnt, vs, flutAt, vorher, heroDead: heroDead / heroN, turnDeaths,
    p: T.map(p => ({ team: p.team, k: cast[p.team], race: p.race, hero: p.heroBought ? p.hero : null, h2: p.h2?.hero ?? null, persona: p.persona, plan: p.planName, ai: p.ai, lv: p.heroLevel, d: p.deaths, hk: p.heroKills, kills: p.kills, tier: p.tier, gold: Math.round(p.goldEarned), items: p.items, w: p.weapon, a: p.armor, r: p.racial, dmg: Math.round(p.stats.hero), hd: Math.round(p.stats.heroDamage), bd: Math.round(p.stats.barracksDamage) })) };
}

const avg = a => a.reduce((x, y) => x + y, 0) / Math.max(1, a.length), q = (a, f) => { const s = [...a].sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(s.length * f))]; };
export function rate(groups) { // Siegquote je Merkmal eines Teams, Schwankung nach Blöcken (Spiele eines Blocks hängen zusammen)
  return Object.entries(groups).sort().map(([k, l]) => { const p = avg(l.map(x => x[1])), B = {}; for (const [b, w] of l) (B[b] ??= []).push(w - p); const se = Math.sqrt(Object.values(B).reduce((a, x) => a + x.reduce((c, d) => c + d, 0) ** 2, 0)) / l.length; return `${k} ${(100 * p).toFixed(1)}±${(100 * se).toFixed(1)}`; }).join(' | ');
}
export function report(name, R, size) {
  const G = (f, w = (r, p) => p.team === r.win) => { const g = {}; for (const r of R) for (const p of r.p) (g[f(p, r)] ??= []).push([r.b, +w(r, p)]); return rate(g); }, min = R.map(r => r.t / 60), wait = R.flatMap(r => r.out.filter((t, k) => t && k !== r.win).map(t => (r.t - t) / 60));
  const comeback = m => { const l = R.filter(r => r.lead[m]); return l.length ? `${(100 * avg(l.map(r => +(r.lead[m][0] === r.win)))).toFixed(0)}/${(100 * avg(l.map(r => +(r.lead[m][1] === r.win)))).toFixed(0)}` : '-'; };
  console.log(`\n### ${name}: ${R.length} Spiele, ${size} je Team`);
  console.log(` Dauer ${avg(min).toFixed(1)} (10 % ${q(min, .1).toFixed(1)}, 90 % ${q(min, .9).toFixed(1)}) | erste Kaserne ${avg(R.map(r => (r.down[0]?.[0] ?? r.t) / 60)).toFixed(1)} | durch Feuer gefallen ${(100 * avg(R.map(r => r.burnt / Math.max(1, r.down.length)))).toFixed(0)} % | Wartezeit Ausgeschiedener Mittel ${avg(wait).toFixed(1)}, 90 % ${q(wait, .9)?.toFixed(1)}`);
  console.log(` Führungswechsel ${avg(R.map(r => r.swaps)).toFixed(2)} | Sieg des Ersten/Letzten nach 5: ${comeback(5)}  8: ${comeback(8)}  10: ${comeback(10)}  12: ${comeback(12)} % | Tode Mitte/Wege/Ecken ${['dC', 'dA', 'dH'].map(k => (100 * avg(R.map(r => r[k] / (r.dC + r.dA + r.dH)))).toFixed(0)).join('/')} % | Mitte umkämpft ${(100 * avg(R.map(r => r.contested))).toFixed(0)} %, gehalten ${(100 * avg(R.map(r => r.held))).toFixed(0)} % | Held tot ${(100 * avg(R.map(r => r.heroDead))).toFixed(0)} % der Zeit | Einheiten ${avg(R.map(r => r.units)).toFixed(0)}, höchstens ${Math.max(...R.map(r => r.mx))}`);
  { const f = R.filter(r => r.flutAt); if (f.length) { const g = r => { const o = [0, 1, 2, 3].sort((a, b) => r.vorher[b] - r.vorher[a]); return o.indexOf(r.win); }; console.log(` Flut in ${f.length} von ${R.length} Spielen (${(100 * f.length / R.length).toFixed(1)} %), Beginn ${(avg(f.map(r => r.flutAt)) / 60).toFixed(1)}; Sieger lag vorher auf Platz 1/2/3/4: ${[0, 1, 2, 3].map(k => (100 * avg(f.map(r => +(g(r) === k)))).toFixed(0)).join('/')} %`); } }
  console.log(' Ecke   ', G(p => 'NW NO SO SW'.split(' ')[p.team])); console.log(' Volk   ', G(p => p.race)); console.log(' Held   ', G(p => p.hero?.slice(3) ?? 'keiner')); console.log(' Ausgabe', G(p => p.persona)); if (new Set(R.flatMap(r => r.p.map(p => p.ai))).size > 1) console.log(' KI     ', G(p => p.ai)); if (R.some(r => r.p.some(p => p.plan))) console.log(' Plan   ', G(p => p.plan)); console.log(' Platz k', G(p => p.k));
}

if (!isMainThread && workerData?.lab) {
  const { plan, size } = workerData, data = {};
  parentPort.on('message', async ([name, b, r]) => { data[name] ??= await loadWith(plan[name].over); parentPort.postMessage([name, play(data[name], plan[name], b, r, size)]); });
} else if (import.meta.url === pathToFileURL(process.argv[1] || '').href) {
  const [, , file, n = 20, size = 3, start = 1, outFile] = process.argv, plan = JSON.parse(readFileSync(file, 'utf8')), names = Object.keys(plan), res = Object.fromEntries(names.map(k => [k, []])), jobs = [], t0 = Date.now();
  for (let b = 0; b < +n; b++) for (let r = 0; r < 4; r++) for (const k of names) jobs.push([k, +start + b, r]);
  await Promise.all(Array.from({ length: +(process.env.FW_WORKERS || 4) }, () => new Promise((ok, bad) => { const w = new Worker(new URL(import.meta.url), { workerData: { lab: true, plan, size: +size } }), go = () => jobs.length ? w.postMessage(jobs.shift()) : (w.terminate(), ok()); w.on('message', ([k, r]) => { res[k].push(r); go(); }); w.on('error', bad); go(); })));
  if (outFile) writeFileSync(outFile, JSON.stringify({ plan, size: +size, res }));
  console.log(`${names.length * n * 4} Spiele in ${((Date.now() - t0) / 1000).toFixed(0)} s`); for (const k of names) report(k, res[k], +size);
}
