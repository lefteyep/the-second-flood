// Lädt game/data. fetchText(name) -> Promise<string>, name relativ zu game/data ('units.csv').
// Völker, Einheiten, Helden, Fähigkeiten und Volksfähigkeiten kommen aus den Dateien, nie aus festen Listen.
const num = v => { const n = Number(v); return v !== '' && !Number.isNaN(n) ? n : v; };
export function parseCSV(text) {
  const rows = []; let row = [''], q = false;
  text = text.replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n');
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"') { if (text[i + 1] === '"') { row[row.length - 1] += '"'; i++; } else q = false; } else row[row.length - 1] += c; }
    else if (c === '"') q = true; else if (c === ',') row.push(''); else if (c === '\n') { rows.push(row); row = ['']; } else row[row.length - 1] += c;
  }
  if (row.length > 1 || row[0]) rows.push(row);
  const head = rows.shift().map(s => s.trim());
  return rows.filter(r => r.length > 1 && r[0].trim()).map(r => { const o = {}; head.forEach((h, i) => { o[h] = num((r[i] ?? '').trim()); }); return o; });
}
// Kostenwachstum: Zahl = Faktor je Stufe; '+400 je Stufe' = Aufschlag; '+15% je Stueck' = Aufschlag in Prozent
function growth(v) {
  if (typeof v === 'number') return { mul: v, add: 0, pct: 0 };
  const m = /([+-]?[\d.]+)\s*(%?)/.exec(v || ''); if (!m) return { mul: 1, add: 0, pct: 0 };
  return m[2] ? { mul: 1, add: 0, pct: +m[1] / 100 } : { mul: 1, add: +m[1], pct: 0 };
}
const isObj = v => v && typeof v === 'object' && !Array.isArray(v);
export function merge(a, b) { const o = { ...a }; for (const k in b) o[k] = isObj(b[k]) && isObj(a[k]) ? merge(a[k], b[k]) : b[k]; return o; }

export async function loadData(fetchText) {
  fetchText ??= async n => { const r = await fetch(new URL('../../data/' + n, import.meta.url)); if (!r.ok) throw new Error('Datei fehlt: ' + n); return r.text(); };
  const opt = async n => { try { return JSON.parse(await fetchText(n)); } catch { return {}; } };
  const [u, h, a, up, dt, mj, tuning, ai] = await Promise.all([fetchText('units.csv'), fetchText('heroes.csv'), fetchText('abilities.csv'), fetchText('upgrades.csv'), fetchText('damage_table.csv'), fetchText('match.json'), opt('browser_tuning.json'), opt('ai.json')]);
  return buildData({ units: u, heroes: h, abilities: a, upgrades: up, damage: dt, match: JSON.parse(mj), tuning, ai });
}
export const NEUE_VOELKER = ['Bronzehorn', 'Tideshell', 'Dunefang'];
export const DRITTE_HELDEN = ['HE_Haldor', 'HE_Batur', 'HE_Varga']; // Schalter dritteHelden in browser_tuning.json: false nimmt sie überall heraus
// Schalter für einzelne Regeln: browser_tuning.json, Eintrag "regeln". false schaltet nur diese Regel aus.
export const REGELN = {
  mitte: { match: { centerHealPct: 0.0075, centerCooldownRate: 1.2 } }, // Einheiten in der Mitte heilen langsam, Helden laden dort 20 % schneller auf
  schlaege: { sim: { windupMin: 0.2, windupMax: 0.35, flightMin: 0.2, flightMax: 0.7 } }, // Hiebe und Geschosse treffen schneller
  warnung: { match: { bridge: { warning: 20 } } }, // Brücke warnt 20 statt 10 s vorher
};
export function buildData({ units, heroes, abilities, upgrades, damage, match, tuning = {}, ai = {} }) {
  for (const k in REGELN) if (tuning.regeln?.[k]) tuning = merge(REGELN[k], tuning); // eigene Einträge in match und sim gehen vor
  if (tuning.neueVoelker && tuning.sieben) tuning = { ...tuning, ...tuning.sieben, ...(tuning.dritteHelden ? tuning.siebenDritte : null) }; // Ausgleich für alle sieben Völker ersetzt den für die ersten vier (raceBySize, raceByMap, raceByAi); siebenDritte gilt nur mit den dritten Helden
  const d = { races: [], raceList: [], units: {}, heroes: {}, abilities: {}, upgrades: {}, damage: {}, match: merge({ finalPhaseGrowth: 0.10, ...match }, tuning.match || {}), tuning, ai };
  const byRace = {}, race = n => byRace[n] ??= (d.raceList.push(byRace[n] = { name: n, units: [], heroes: [], racial: null }), d.races.push(n), byRace[n]);
  for (const r of parseCSV(units)) { Object.assign(r, tuning.units?.['*'], tuning.units?.[r.Name]); d.units[r.Name] = r; race(r.Race).units[r.Tier] = r.Name; }
  for (const r of parseCSV(heroes)) { if (!tuning.dritteHelden && DRITTE_HELDEN.includes(r.Name)) continue; Object.assign(r, tuning.heroes?.['*'], tuning.heroes?.[r.Name]); r.Power ??= 1; if (r.Power !== 1) { const f = Math.sqrt(r.Power); for (const k of ['Health', 'HealthPerLevel', 'Damage']) r[k] = Math.round(r[k] * f); } d.heroes[r.Name] = r; race(r.Race).heroes.push(r.Name); }
  for (const l of d.raceList) l.heroes.sort((x, y) => d.heroes[x].BuildOrder - d.heroes[y].BuildOrder);
  for (const r of parseCSV(abilities)) { Object.assign(r, tuning.abilities?.[r.Hero + '_' + r.Key]); (d.abilities[r.Hero] ??= {})[r.Key] = r; }
  for (const r of parseCSV(upgrades)) { Object.assign(r, tuning.upgrades?.[r.Name]); r.growth = growth(r.CostGrowth); d.upgrades[r.Name] = r; const m = /^Racial(.+)$/.exec(r.Name); if (m && byRace[m[1]]) byRace[m[1]].racial = r; }
  for (const r of parseCSV(damage)) d.damage[r.DamageType] = r;
  if (!tuning.neueVoelker) { const alt = n => !NEUE_VOELKER.includes(n); d.races = d.races.filter(alt); d.raceList = d.raceList.filter(l => alt(l.name)); } // neueVoelker: true zeigt Bronzehorn, Tideshell und Dunefang; ihre Daten sind immer geladen
  d.race = byRace;
  return d;
}
export function upgradeCost(row, level) {
  if (!row || level >= row.MaxLevel) return null;
  let c = row.CostBase; for (let i = 0; i < level; i++) c *= row.growth.mul;
  return Math.round((c + row.growth.add * level) * (1 + row.growth.pct * level));
}
