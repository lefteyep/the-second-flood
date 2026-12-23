// Schreibt die Liste der Dateien, die das Spiel braucht (nur benutzte three-Zusätze), nach stdout als JSON
import fs from 'node:fs'; import path from 'node:path';
const G = path.resolve(import.meta.dirname, '../game'), out = new Set(['index.html']);
const walk = d => fs.readdirSync(path.join(G, d), { withFileTypes: true }).forEach(e => e.isDirectory() ? walk(d + '/' + e.name) : out.add(d + '/' + e.name));
['js', 'css', 'assets'].forEach(walk); for (const f of fs.readdirSync(G + '/data')) if (/\.(csv|json)$/.test(f)) out.add('data/' + f);
out.add('vendor/three.module.js'); out.add('vendor/three.core.js');
const seen = new Set(), dep = f => { if (seen.has(f)) return; seen.add(f); out.add(f); for (const m of fs.readFileSync(path.join(G, f), 'utf8').matchAll(/from\s*['"](\.[^'"]+)['"]/g)) dep(path.posix.join(path.posix.dirname(f), m[1])); };
for (const f of [...out]) if (f.startsWith('js/')) for (const m of fs.readFileSync(path.join(G, f), 'utf8').matchAll(/three\/addons\/([\w/.]+)/g)) dep('vendor/jsm/' + m[1]);
const list = [...out].filter(f => !/\.md$/.test(f)).map(f => ({ as: f, path: path.join(G, f) })); console.log(JSON.stringify(list));
console.error(list.length, 'Dateien', (list.reduce((a, f) => a + fs.statSync(f.path).size, 0) / 1e6).toFixed(1), 'MB', [...new Set(list.map(f => path.extname(f.as)))].join(' '));
