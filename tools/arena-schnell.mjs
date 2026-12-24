// Setzt die Ansatzpunkte für render/arena/schnell.js in arena-modul.js und index.js. Aufruf: node tools/arena-schnell.mjs [Ordner des Spiels]
// Nach arena-holen und arena-anpassen ausführen. Jede Stelle muss genau so oft vorkommen wie angegeben, sonst bricht es ab, ohne etwas zu schreiben.
import fs from 'node:fs';
const G = process.argv[2] || new URL('../game', import.meta.url).pathname, D = G + '/js/render/arena/', F = D + 'arena-modul.js', I = D + 'index.js';
let s = fs.readFileSync(F, 'utf8'), x = fs.readFileSync(I, 'utf8'); if (s.includes("from './schnell.js'")) { console.log('schon eingebaut'); process.exit(); }
const um = (t, was, alt, neu, n = 1) => { const c = t.split(alt).length - 1; if (c !== n) { console.error(`ACHTUNG ${was}: ${c} statt ${n} Fundstellen`); process.exit(1); } return t.replaceAll(alt, () => neu); };
s = um(s, 'Einfuhr', "import * as THREE from 'three';\n", "import * as THREE from 'three';\nimport * as SCHNELL from './schnell.js';\n");
s = um(s, 'Rauschen Anfang', 'const NOISE = `', 'const NOISE = SCHNELL.rauschen(`');
s = um(s, 'Rauschen Ende', 'vn(p*8.2)*.07; }`;', 'vn(p*8.2)*.07; }`);');
s = um(s, 'Rauschen in Stoffen', 's.uniforms.uT = U.t; s.uniforms.uWarn = U.warn;', 's.uniforms.uT = U.t; s.uniforms.uWarn = U.warn; s.uniforms.uRausch = SCHNELL.uRausch;');
{ const m = s.match(/f = f\.replace\('#include <common>', '#include <common>\\nuniform vec4 uVt\[4\];'\).*? \}'\); \}\n/); if (!m) { console.error('ACHTUNG Felsfarbe: nicht gefunden'); process.exit(1); } s = s.replace(m[0], () => 'SCHNELL.felsEckpunkt(s, NOISE); f = SCHNELL.felsfarbe(s, f); }\n'); }
s = um(s, 'Tiefe zuletzt', 'd.position.y = -30; welt.add(d);', 'd.position.y = -30; if (SCHNELL.AN.ordnung) d.renderOrder = SCHNELL.STUFE.tiefe; welt.add(d);');
s = um(s, 'Netze benennen', 'g.setIndex(new THREE.BufferAttribute(V(Uint32Array, q.i), 1));', 'g.name = k; g.setIndex(new THREE.BufferAttribute(V(Uint32Array, q.i), 1));');
s = um(s, 'Ordnen', '// Alles wieder freigeben:', 'SCHNELL.ordne(R, welt); { const l = [...BILD.stoffe]; welt.traverse(o => { if (o.material) l.push(o.material); }); SCHNELL.binde(l); }\n// Alles wieder freigeben:');
s = um(s, 'Dunst nur wo sichtbar', 'float n=fb(q+fb(q*.7+5.)*1.3); gl_FragColor=', "float n=fb(q+fb(q*.7+5.)*1.3); ${SCHNELL.AN.schichten ? 'if(n<.425) discard;' : ''} gl_FragColor=");
if (x.includes('schnell.js')) { fs.writeFileSync(F, s); console.log('schnelles Zeichnen im Baustein eingebaut'); process.exit(); } // Spiel und Kasernen sind schon angeschlossen
x = um(x, 'Himmel zuletzt', 'himmel.renderOrder = -10;', 'himmel.renderOrder = SCHNELL.AN.ordnung ? SCHNELL.STUFE.himmel : -10;');
x = um(x, 'Einfuhr', "import { ladeArena } from './arena-modul.js';", "import { ladeArena } from './arena-modul.js';\nimport * as SCHNELL from './schnell.js';");
// Kasernen: Rauschen aus der Tafel, Schutzsaum als Ring, Bodenfleck ohne leere Punkte
const B = G + '/js/render/buildings.js'; let b = fs.readFileSync(B, 'utf8');
b = um(b, 'Kasernen Einfuhr', "import { TEAM_CLOTH } from './materials.js';\n", "import { TEAM_CLOTH } from './materials.js'; import * as SCHNELL from './arena/schnell.js';\n");
b = um(b, 'Kasernen Rauschen Anfang', 'const NOISE = `', 'const NOISE = SCHNELL.bauRauschen(`');
b = um(b, 'Kasernen Rauschen Ende', 'fwH( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }`;', 'fwH( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }`);');
b = um(b, 'Mauern Tafel', '    s.uniforms.uTime = time;\n', '    s.uniforms.uTime = time; s.uniforms.uBauRausch = SCHNELL.uBauRausch;\n');
b = um(b, 'Kasernen Tafel', 'uniforms: { uTime: time }', 'uniforms: { uTime: time, uBauRausch: SCHNELL.uBauRausch }', 3);
b = um(b, 'Bodenfleck Tafel', 'blending: THREE.MultiplyBlending, premultipliedAlpha: true,', 'blending: THREE.MultiplyBlending, premultipliedAlpha: true, uniforms: { uBauRausch: SCHNELL.uBauRausch },');
b = um(b, 'Bodenfleck leer', 'float a = smoothstep( 1., .52, r ) * vK.x;', 'if ( r > 1. ) discard; float a = smoothstep( 1., .52, r ) * vK.x;');
b = um(b, 'Schutzsaum Ring', "function createShield(scene, time) {\n  const g = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2),", "function createShield(scene, time) {\n  const g = SCHNELL.AN.schichten ? SCHNELL.ring(.62, .985) : new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2),");
fs.writeFileSync(F, s); fs.writeFileSync(I, x); fs.writeFileSync(B, b); console.log('schnelles Zeichnen eingebaut');
