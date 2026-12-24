// node tools/texte.mjs: sammelt alle Texte aus dem Quelltext und den Daten in game/js/texte/de.js und zeigt, was in en.js fehlt oder übrig ist
import fs from 'node:fs'; import path from 'node:path';
const W = path.resolve(import.meta.dirname, '..'), G = W + '/game/js/', keys = new Map(), add = (k, wo) => { if (k && !keys.has(k)) keys.set(k, wo); };
const lies = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? (['texte', 'ui2', 'render', 'sim', 'audio'].includes(e.name) ? [] : lies(d + e.name + '/')) : e.name.endsWith('.js') ? [d + e.name] : []);
for (const f of [...lies(G), G + 'render/view.js']) { const s = fs.readFileSync(f, 'utf8'), wo = path.relative(G, f);
  for (const m of s.matchAll(/\bT\('((?:[^'\\]|\\.)*)'\)/g)) add(m[1].replace(/\\(.)/g, '$1'), wo);
  for (let i = s.search(/\bT`/); i >= 0;) { let j = i + 2, k = '', n = 0; while (s[j] !== '`') { if (s[j] === '$' && s[j + 1] === '{') { let t = 1; j += 2; while (t) { if (s[j] === '`') { j++; while (s[j] !== '`') { if (s[j] === '$' && s[j + 1] === '{') { let q = 1; j += 2; while (q) { if (s[j] === '{') q++; if (s[j] === '}') q--; j++; } } else j++; } } if (s[j] === '{') t++; if (s[j] === '}') t--; j++; } k += '{' + n++ + '}'; } else k += s[j++]; } add(k, wo); const r = s.slice(i + 2).search(/\bT`/); i = r < 0 ? -1 : i + 2 + r; } }
const { schluessel: de } = await import(G + 'ui/texts.js');
for (const f of ['units', 'heroes', 'abilities', 'upgrades']) { const [kopf, ...z] = fs.readFileSync(`${W}/game/data/${f}.csv`, 'utf8').trim().split(/\r?\n/).map(l => l.match(/("([^"]|"")*"|[^,]*)(,|$)/g).map(x => x.replace(/,$/, '').replace(/^"|"$/g, '').replace(/""/g, '"')));
  for (const r of z) kopf.forEach((n, i) => { if (/^(DisplayDE|Role|Note|TextDE|EffectPerLevel)$/.test(n) && r[i] && !(f === 'units' && n === 'Role')) add(de(r[i]), 'data/' + f); }); }
const alt = (await import(G + 'texte/de.js')).default, en = (await import(G + 'texte/en.js')).default; let wo = '';
const schreib = (wert) => 'export default {\n' + [...keys].map(([k, w]) => (w === wo ? '' : `  // ${wo = w}\n`) + `  ${JSON.stringify(k)}: ${JSON.stringify(wert(k))},`).join('\n') + '\n};\n';
const uebrig = Object.keys(alt).filter(k => !keys.has(k)); // Texte für Bausteine, die noch nicht im Spiel sind (Elfen, Flut), bleiben am Ende stehen
fs.writeFileSync(G + 'texte/de.js', schreib(k => alt[k] ?? k).replace(/};\n$/, () => (uebrig.length ? '  // noch nicht im Quelltext\n' + uebrig.map(k => `  ${JSON.stringify(k)}: ${JSON.stringify(alt[k])},\n`).join('') : '') + '};\n')); const fehlt = [...keys.keys()].filter(k => !(k in en)), zuviel = Object.keys(en).filter(k => !keys.has(k));
console.log(keys.size, 'Texte, in en.js fehlen', fehlt.length, 'überflüssig', zuviel.length); if (process.argv.includes('-v')) console.log(fehlt.join('\n'), '\n---', zuviel.join('\n'));
