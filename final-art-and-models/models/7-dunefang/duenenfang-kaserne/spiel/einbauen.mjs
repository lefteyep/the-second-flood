// Baut die Kaserne der Dünenfänge (Dunefang) in einen Quellstand ein: node einbauen.mjs <Ordner des Quellstands>
// Legt bau_duene.json und die drei Bilder an, ergänzt grobe Fassungen in lod.json und passt arena-modul.js und arena/index.js an. Mehrfach aufrufbar.
import fs from 'node:fs'; import path from 'node:path';
const hier = import.meta.dirname, wurzel = process.argv[2]; if (!wurzel) throw new Error('Aufruf: node einbauen.mjs <Ordner des Quellstands>');
const A = path.join(wurzel, 'game/assets/arena'), M = path.join(wurzel, 'game/js/render/arena/arena-modul.js'), X = path.join(wurzel, 'game/js/render/arena/index.js'), lies = f => JSON.parse(fs.readFileSync(f, 'utf8'));
let s = fs.readFileSync(M, 'utf8'), x = fs.readFileSync(X, 'utf8');
const ersetze = (t, alt, neu) => { if (t.split(alt).length !== 2) throw new Error('Stelle nicht genau einmal gefunden: ' + alt.slice(0, 90)); return t.replace(alt, () => neu); };
if (!s.includes("'duenefang_c'")) {
  s = ersetze(s, "...(ecken.includes('bronzehorn') ? [", "...(ecken.includes('duene') ? ['duenefang_c', 'duenefang_n', 'duenefang_x'] : []), ...(ecken.includes('bronzehorn') ? [");
  s = ersetze(s, "if (v === 'see' || v === 'duene') continue;", "if (v === 'see') continue;");
  if (s.split('/^(elf|team|bronzehorn)/').length !== 3) throw new Error('baue() sieht anders aus als erwartet'); s = s.replaceAll('/^(elf|team|bronzehorn)/', '/^(elf|team|bronzehorn|duenefang)/');
  // eigener Stoff: Farbe je Punkt (Eckenschatten mal Ton, 1/1.25 gespeichert), Farben kräftiger und Teamfarbe ruhiger als bei den Elfen
  s = ersetze(s, "const elfStoff = (g, team, volk) => MAT[`${g}|${team}|${volk}`] ||= ", "const elfStoff = (g, team, volk) => MAT[`${g}|${team}|${volk}`] ||= g === 'duenefang' ? patch(std({ map: T.duenefang_c, normalMap: T.duenefang_n, color: new THREE.Color(1.25, 1.25, 1.25), vertexColors: true, side: THREE.FrontSide, shadowSide: THREE.DoubleSide, metalness: 1, envMap: T.env, envMapIntensity: .6 }), { elf: T.duenefang_x, team: col(team), duene: 1 }) : ");
  s = ersetze(s, "    if (o.kant) f = f.replace(", "    if (o.duene) f = f.replace('diffuseColor.rgb,.80)*.62;', 'diffuseColor.rgb,1.04)*vec3(.70,.685,.665);').replace('uTeam*2.6', 'uTeam*1.65');\n    if (o.kant) f = f.replace(");
}
if (x.includes("new Set(['Tideshell', 'Dunefang'])")) x = x.replace("new Set(['Tideshell', 'Dunefang'])", "new Set(['Tideshell'])"); else if (/OHNE_HALLE = new Set\([^)]*Dunefang/.test(x)) throw new Error('OHNE_HALLE sieht anders aus als erwartet');
const lod = lies(path.join(A, 'lod.json')); Object.assign(lod, lies(path.join(hier, 'lod_duene.json')));
fs.copyFileSync(path.join(hier, 'bau_duene.json'), path.join(A, 'bau_duene.json')); for (const k of 'cnx') fs.copyFileSync(path.join(hier, `duenefang_${k}.webp`), path.join(A, `duenefang_${k}.webp`));
fs.writeFileSync(path.join(A, 'lod.json'), JSON.stringify(lod)); fs.writeFileSync(M, s); fs.writeFileSync(X, x); console.log('Kaserne der Dünenfänge eingebaut.');
