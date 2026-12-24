// Holt den Arena-Stand ohne Räder ins Spiel und schließt ihn an: node tools/arena-neu.mjs <ordner mit arena-modul.js und a/>
// Jede Stelle muss genau so oft vorkommen wie angegeben, sonst bricht es ab, ohne etwas zu schreiben.
import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process';
const Q = process.argv[2], G = path.resolve(import.meta.dirname, '..'), A = G + '/game/assets/arena/', F = G + '/game/js/render/arena/arena-modul.js';
let s = fs.readFileSync(Q + '/arena-modul.js', 'utf8');
const um = (was, alt, neu, n = 1) => { const c = s.split(alt).length - 1; if (c !== n) { console.error(`ACHTUNG ${was}: ${c} statt ${n} Fundstellen`); process.exit(1); } s = s.replaceAll(alt, () => neu); };
const laufe = f => execFileSync('node', [G + '/tools/' + f], { stdio: 'inherit' });
// Völker hinter den vier Ecken: nur ihre Kasernen laden, keinen Boden und kein Beiwerk
s = s.replace(/new Set\(ecken\.flatMap\(v => \[`land_/, 'new Set(ecken.slice(0, 4).flatMap(v => [`land_').replace("new Set(ecken.map(v => 'land_'", "new Set(ecken.slice(0, 4).map(v => 'land_'").replace(/^ecken\.forEach\(/gm, 'ecken.slice(0, 4).forEach(');
const n = s.split('ecken.slice(0, 4)').length - 1; if (n !== 5) { console.error('ACHTUNG Ecken: ' + n + ' statt 5'); process.exit(1); }
um('Packen', 'packen(t) : t', 'packen(t, n) : t');
// Schatten: grobe Netze baut der Baustein (Werfer), Ausschnitt und Vorrat führt render/lichtsparen.js
um('Schattennetze', 'function festeSchatten() {', `let schattenKamera = null, netzNeu = true;
function schattenNetze() { const fest_ = []; scene.traverse(o => { if (!o.isMesh || o === kopf || o.name === 'Werfer' || !istFest(o)) return; if (o.castShadow) o.userData.wirft = true; fest_.push(o); }); FESTE = fest_; werfer = fest_.filter(o => o.userData.wirft); const { einzeln } = werferNetze(werfer); for (const o of werfer) o.castShadow = false; for (const o of einzeln) o.castShadow = true; stufe(C.d > 44 ? 2 : C.d > 29 ? 1 : 0); netzNeu = false; }
function festeSchatten() {`);
um('Schattenkamera', 'function sonne() { const n', 'function sonne(cam) { if (schattenKamera) { if (netzNeu) { scene.updateMatrixWorld(); schattenNetze(); } schattenKamera.passe(cam, C, dirty); dirty = false; return; } const n');
um('Aufruf', 'cam.updateMatrixWorld(); sonne(); {', 'cam.updateMatrixWorld(); sonne(cam); {');
um('Ausgabe', 'neu: () => { dirty = true; }, ZIEL', 'neu: () => { dirty = netzNeu = true; }, schattenVon: f => { schattenKamera = f; dirty = true; }, schattenStand: () => schattenKamera?.stand, ZIEL');
um('Freigeben', 'function weg() { welt', 'function weg() { schattenKamera?.weg(); welt');
for (const f of fs.readdirSync(A)) fs.rmSync(A + f); for (const f of fs.readdirSync(Q + '/a')) if (!/^figur/.test(f)) fs.copyFileSync(`${Q}/a/${f}`, A + f);
fs.writeFileSync(F, s); laufe('arena-schnell.mjs'); laufe('bild-anpassen.mjs'); laufe('arena-vorrat.mjs'); execFileSync('node', ['--check', F], { stdio: 'inherit' });
