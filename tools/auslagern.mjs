// Volle Modelle der Heldenauftritte (assets/units/voll/) von der Spielseite ins Lager legen, damit die Heimatkarten Platz haben:
//   node tools/auslagern.mjs <fertiger Bau, wird verkleinert> <Ordner für die Lagerdateien, neu> <kennung der lagerseite> HE_Huntress HE_Warden …
// Danach steht in game.js die Liste (Datei, Länge, SHA-256, Gruppe „voll“), und game/js/lager.js holt sie. Fehlt das Lager, zeigt der Auftritt das Kampfmodell.
// Die neuen Dateien (f/<prüfsumme>.bin) kommen zu denen dazu, die schon auf der Lagerseite liegen.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto';
const [,, B, L, slug, ...namen] = process.argv; if (!namen.length || !/^[0-9a-f-]{36}$/.test(slug)) throw new Error('Aufruf: node tools/auslagern.mjs <bau> <lagerdateien> <kennung> <Name> …'); if (fs.existsSync(L)) throw new Error(L + ' gibt es schon');
const js = path.join(B, 'game.js'), alt = fs.readFileSync(js, 'utf8'); if (alt.startsWith('globalThis.FW_LAGER')) throw new Error('Dieser Bau hat schon ein Lager');
const liste = {}; let mb = 0; fs.mkdirSync(path.join(L, 'f'), { recursive: true });
for (const n of namen) { const p = `assets/units/voll/${n}.glb`, b = fs.readFileSync(path.join(B, p)), h = crypto.createHash('sha256').update(b).digest('hex'), f = h.slice(0, 10) + '.bin'; liste[p] = [f, b.length, h, 'voll']; fs.writeFileSync(path.join(L, 'f', f), b); mb += b.length / 1e6; }
fs.writeFileSync(js, `globalThis.FW_LAGER = ${JSON.stringify({ slug, liste })};\n` + alt); for (const p in liste) fs.rmSync(path.join(B, p));
let n = 0, s = 0; (function geh(d) { for (const e of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, e.name); if (e.isDirectory()) geh(p); else { n++; s += fs.statSync(p).size; } } })(B);
console.log(namen.length, 'Modelle ins Lager,', mb.toFixed(1), 'MB; Spielseite', n, 'Dateien', s, 'Bytes', n > 512 || s > 268435456 ? 'PASST NICHT' : 'passt');
