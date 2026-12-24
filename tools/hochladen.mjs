// Vergleicht einen fertigen Bau mit dem Stand der Spielseite und teilt das Hochladen in Pakete. node tools/hochladen.mjs <bau> <kopie der seite> <ziel.json>
import fs from 'node:fs'; import path from 'node:path'; import { createHash } from 'node:crypto';
const [neu, alt, ziel] = process.argv.slice(2), MB = 1e6, PAKET = 60 * MB, DATEI = 32 * MB, ANZAHL = 250;
const liste = d => new Map(fs.readdirSync(d, { recursive: true, withFileTypes: true }).filter(e => e.isFile()).map(e => { const p = path.join(e.parentPath, e.name), b = fs.readFileSync(p); return [path.relative(d, p).split(path.sep).join('/'), { p, n: b.length, h: createHash('md5').update(b).digest('hex') }]; }));
const N = liste(neu), A = liste(alt), hoch = [...N].filter(([k, v]) => A.get(k)?.h !== v.h), weg = [...A.keys()].filter(k => !N.has(k)), zuGross = hoch.filter(([, v]) => v.n > DATEI).map(([k]) => k);
// Bilder und Figuren zuerst, was das Spiel startet zuletzt: bis dahin läuft auf der Seite das alte Spiel weiter
const spaet = k => !k.startsWith('assets/') ? 2 : A.has(k) ? 1 : 0;      // erst neue Dateien, dann geänderte Bilder, zuletzt das Spiel selbst
const pakete = []; let p = null, s = 0;
for (const [k, v] of hoch.sort((a, b) => spaet(a[0]) - spaet(b[0]) || (a[0] < b[0] ? -1 : 1))) { if (!p || s + v.n > PAKET || p.length >= ANZAHL) { pakete.push(p = []); s = 0; } p.push({ as: k, path: path.resolve(v.p) }); s += v.n; }
fs.writeFileSync(ziel, JSON.stringify({ pakete, remove: weg })); const summe = l => (l.reduce((a, v) => a + v.n, 0) / MB).toFixed(1);
console.log(`Bau ${N.size} Dateien ${summe([...N.values()])} MB, Seite ${A.size} Dateien ${summe([...A.values()])} MB, hochladen ${hoch.length} Dateien ${summe(hoch.map(x => x[1]))} MB in ${pakete.length} Paketen, entfernen ${weg.length}, zu groß: ${zuGross.join(' ') || 'keine'}`);
const geaendert = hoch.filter(([k]) => A.has(k) && k.startsWith('assets/')); console.log(`davon Bilder und Figuren, die es auf der Seite schon gibt und die sich ändern: ${geaendert.length}`);
