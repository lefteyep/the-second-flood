// Hilfen für kopflose Spiele in Node
import { readFile } from 'node:fs/promises';
import { loadData } from '../../game/js/sim/data.js';
import { createSim, TICK } from '../../game/js/sim/sim.js';
const own = new URL('../../game/data/', import.meta.url);
const alt = process.env.FW_DATA ? new URL('file://' + process.env.FW_DATA.replace(/\/?$/, '/')) : null; // FW_DATA=/ordner: CSV-Dateien von dort, Feinwerte weiter aus game/data
export const readData = n => { const o = n === 'browser_tuning.json' || n === 'ai.json' || !alt; return readFile(new URL(n, o ? own : alt), 'utf8'); };
export const getData = over => loadData(over ? async n => n === 'browser_tuning.json' ? JSON.stringify({ ...JSON.parse(await readData(n)), ...over }) : readData(n) : readData); // over: oberste Einträge von browser_tuning.json
export { createSim, TICK };
export function roster(data, { size = 3, races, heroes, ai = 'normal', personas, seed = 1, heroCount = 3 } = {}) {
  const P = []; let r = (seed * 7919) >>> 0; const rnd = n => { r = (Math.imul(r, 1103515245) + 12345) >>> 0; return (r >>> 8) % n; };
  for (let t = 0; t < 4; t++) for (let i = 0; i < size; i++) { const race = races?.[t] ?? data.races[(t + seed) % data.races.length], H = data.race[race].heroes; P.push({ slot: t * 3 + i, race, hero: heroes?.[t]?.[i] ?? H[size === 1 ? rnd(H.length) : (i + rnd(H.length)) % H.length], name: 'KI ' + (t * 3 + i), ai: Array.isArray(ai) ? ai[t] : ai, persona: personas?.[t] }); if (i >= heroCount) P.at(-1).hero = null; }
  return P;
}
