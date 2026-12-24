// Fertige Bilder der Arena bleiben für die nächste Partie auf der Karte liegen, entpackt wird auf Nebenfäden (render/bilder.js). Läuft am Ende von arena-neu.mjs.
import fs from 'node:fs'; const F = new URL('../game/js/render/arena/arena-modul.js', import.meta.url); let s = fs.readFileSync(F, 'utf8');
const um = (alt, neu) => { if (s.split(alt).length !== 2) { console.error('ACHTUNG Vorrat: ' + alt.slice(0, 60)); process.exit(1); } s = s.replace(alt, () => neu); };
if (s.includes('const VORRAT')) process.exit(0);
um("import * as SCHNELL from './schnell.js';\n", "import * as SCHNELL from './schnell.js';\nimport { ladeTextur } from '../bilder.js';\n");
um('export async function ladeArena(', 'const VORRAT = new WeakMap();   // je Renderer: Name -> Bild\nexport async function ladeArena(');
um(', tl = new THREE.TextureLoader();\nconst loadT = n => tl.loadAsync(`${basis}${n}.webp`)', `;
// Fertige Bilder bleiben für die nächste Arena liegen (Noch einmal, anderes Volk). Was die neue nicht braucht, geht von der Karte
const VOR = VORRAT.get(R) || VORRAT.set(R, new Map()).get(R); for (const [n, p] of VOR) if (!TEX.includes(n)) { VOR.delete(n); p.then(t => t.dispose(), () => {}); }
const loadT = n => { if (!VOR.has(n)) VOR.set(n, hole(n).catch(e => { VOR.delete(n); throw e; })); return VOR.get(n).then(t => { T[n] = t; tick(); }); };
const hole = n => ladeTextur(R, \`\${basis}\${n}.webp\`)`);
um('T[n] = packen ? packen(t, n) : t; tick(); });', 'return packen ? packen(t, n) : t; });');
um('for (const t of Object.values(T)) t?.dispose?.();', 'for (const [n, t] of Object.entries(T)) if (!TEX.includes(n)) t?.dispose?.();');
fs.writeFileSync(F, s);
