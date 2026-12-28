// Baut die neue Kaserne der Tideshell in einen Quellstand ein: node einbauen.mjs <Ordner des Quellstands>
// Legt bau_see.json und die drei Bilder an, ergänzt grobe Fassungen in lod.json und passt arena-modul.js und arena/index.js an.
// Mehrfach aufrufbar; vor oder nach dem einbauen.mjs der Dunefang-Kaserne (die Stellen, die jenes sucht, bleiben erhalten).
import fs from 'node:fs'; import path from 'node:path';
const hier = import.meta.dirname, wurzel = process.argv[2]; if (!wurzel) throw new Error('Aufruf: node einbauen.mjs <Ordner des Quellstands>');
const A = path.join(wurzel, 'game/assets/arena'), M = path.join(wurzel, 'game/js/render/arena/arena-modul.js'), X = path.join(wurzel, 'game/js/render/arena/index.js'), lies = f => JSON.parse(fs.readFileSync(f, 'utf8'));
let s = fs.readFileSync(M, 'utf8'), x = fs.readFileSync(X, 'utf8');
const ersetze = (t, alt, neu) => { if (t.split(alt).length !== 2) throw new Error('Stelle nicht genau einmal gefunden: ' + alt.slice(0, 90)); return t.replace(alt, () => neu); };
if (!s.includes("'tideshell_c'")) {
  s = ersetze(s, "...(ecken.includes('bronzehorn') ? [", "...(ecken.includes('see') ? ['tideshell_c', 'tideshell_n', 'tideshell_x'] : []), ...(ecken.includes('bronzehorn') ? [");
  const w = s.includes("if (v === 'see' || v === 'duene') continue;") ? "if (v === 'see' || v === 'duene') continue;" : "if (v === 'see') continue;"; s = ersetze(s, w, "if (v !== 'see') " + w);
  const re = /\/\^\(elf\|team\|bronzehorn(?:\|\w+)*\)\/\.test\(grp\)/g; if ((s.match(re) || []).length !== 2) throw new Error('baue() sieht anders aus als erwartet'); s = s.replace(re, t => `(grp === 'tideshell' || ${t})`);
  // eigener Stoff: Farbe je Punkt (Eckenschatten mal Ton, 1/1.25 gespeichert); heller Stein gedämpft, damit er in der Sonne nicht ausbrennt
  s = ersetze(s, "const elfStoff = (g, team, volk) => MAT[`${g}|${team}|${volk}`] ||= ", "const elfStoff = (g, team, volk) => MAT[`${g}|${team}|${volk}`] ||= g === 'tideshell' ? patch(std({ map: T.tideshell_c, normalMap: T.tideshell_n, color: new THREE.Color(1.25, 1.25, 1.25), vertexColors: true, side: THREE.FrontSide, shadowSide: THREE.DoubleSide, metalness: 1, envMap: T.env, envMapIntensity: .6 }), { elf: T.tideshell_x, team: col(team), tide: 1 }) : ");
  s = ersetze(s, "    if (o.kant) f = f.replace(", "    if (o.tide) f = f.replace('diffuseColor.rgb,.80)*.62;', 'diffuseColor.rgb,1.06)*vec3(.66,.64,.615);').replace('uTeam*2.6', 'uTeam*1.65');\n    if (o.kant) f = f.replace(");
}
if (!x.includes("race === 'Tideshell' ||")) x = ersetze(x, "hatHalle: race => !!ECKE[race] && !OHNE_HALLE.has(race)", "hatHalle: race => !!ECKE[race] && (race === 'Tideshell' || !OHNE_HALLE.has(race))");
const lod = lies(path.join(A, 'lod.json')); Object.assign(lod, lies(path.join(hier, 'lod_see.json')));
fs.copyFileSync(path.join(hier, 'bau_see.json'), path.join(A, 'bau_see.json')); for (const k of 'cnx') fs.copyFileSync(path.join(hier, `tideshell_${k}.webp`), path.join(A, `tideshell_${k}.webp`));
fs.writeFileSync(path.join(A, 'lod.json'), JSON.stringify(lod)); fs.writeFileSync(M, s); fs.writeFileSync(X, x); console.log('Kaserne der Tideshell eingebaut.');
