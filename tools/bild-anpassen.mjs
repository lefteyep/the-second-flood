// Ersetzt die Nachbearbeitung im Arena-Baustein durch js/render/bild/bild.js. Läuft nach tools/arena-holen.sh (und nach arena-anpassen.mjs, falls vorhanden).
// Jede Stelle muss genau einmal vorkommen, sonst bricht es ab, ohne etwas zu schreiben.
import fs from 'node:fs';
const F = new URL('../game/js/render/arena/arena-modul.js', import.meta.url).pathname; let s = fs.readFileSync(F, 'utf8'); if (s.includes("from '../bild/bild.js'")) { console.log('schon angepasst'); process.exit(); }
const eins = (was, r) => { const c = [...s.matchAll(new RegExp(r.source, r.flags + 'g'))].length; if (c !== 1) { console.error(`ACHTUNG ${was}: ${c} statt 1 Fundstelle`); process.exit(1); } return r; };
const um = (was, r, neu) => { s = s.replace(eins(was, r), () => neu); };
um('Einfuhr', /import \* as THREE from 'three';/, "import * as THREE from 'three';\nimport { createBild } from '../bild/bild.js';");
um('Nachbearbeitung', /\/\/ -+ Nachbearbeitung[^\n]*\n[\s\S]*?(?=\/\/ -+ Größe, Schatten, Brücke, Bild)/, '// ---------- Nachbearbeitung: js/render/bild/bild.js ----------\nconst BILD = createBild(R, { sun, U, NOISE, TON, lite: LITE }), main = BILD.main;\n');
um('Größe', /function groesse\(W, H, fov = 38\) \{ seiten = W \/ H; [\s\S]*?dirty = true; \}/, 'function groesse(W, H, fov = 38, ...mehr) { seiten = W / H; BILD.groesse(W, H, ...mehr); U.px.value = H / (2 * Math.tan(fov * Math.PI / 360)); dirty = true; }');
um('Bild', /R\.setRenderTarget\(main\); R\.render\(scene, cam\); post\(cam\); \}/, 'R.setRenderTarget(main); R.render(scene, cam); BILD.zeichne(cam); }');
um('Freigeben', /main\.depthTexture\.dispose\(\); for \(const t of \[main[\s\S]*?quad\.geometry\.dispose\(\);/, 'BILD.dispose();');
um('Ausgabe', /(?:ZIEL, )?nebel: patch, bild \}/, 'nebel: patch, bild, BILD }');
fs.writeFileSync(F, s); console.log('Nachbearbeitung im Arena-Baustein ersetzt');
