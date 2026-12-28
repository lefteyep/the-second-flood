// Baut die Kaserne der Greentusk (Orcs) in einen Quellstand ein: node einbauen.mjs <Ordner des Quellstands>
// Ersetzt in bau_orcs.json nur halle1 bis halle3 und ruine (die Schmiede bleibt), legt drei Bilder an, ergänzt lod.json und passt arena-modul.js an.
// Mehrfach aufrufbar, vor oder nach den Einbauten der Silentwing-Halle, der Dunefang- und der Steelcrown-Kaserne.
import fs from 'node:fs'; import path from 'node:path';
const hier = import.meta.dirname, wurzel = process.argv[2]; if (!wurzel) throw new Error('Aufruf: node einbauen.mjs <Ordner des Quellstands>');
const VOLK = 'orcs', NAME = 'greentusk', FLAGGE = 'schmiede', KUERZEL = 'GT_';
const A = path.join(wurzel, 'game/assets/arena'), M = path.join(wurzel, 'game/js/render/arena/arena-modul.js'), lies = f => JSON.parse(fs.readFileSync(f, 'utf8'));
let s = fs.readFileSync(M, 'utf8');
const ersetze = (t, alt, neu) => { if (t.split(alt).length !== 2) throw new Error('Stelle nicht genau einmal gefunden: ' + alt.slice(0, 90)); return t.replace(alt, () => neu); };
if (!s.includes(`'${NAME}_c'`)) {
  s = ersetze(s, "...(ecken.includes('bronzehorn') ? [", `...(ecken.includes('${VOLK}') ? ['${NAME}_c', '${NAME}_n', '${NAME}_x'] : []), ...(ecken.includes('bronzehorn') ? [`);
  // Der Gruppenname beginnt mit "team", damit baue() ihn ohne weitere Änderung an elfStoff gibt. Farbe je Punkt = Eckenschatten mal Ton, 1/1.25 gespeichert.
  s = ersetze(s, "const elfStoff = (g, team, volk) => MAT[`${g}|${team}|${volk}`] ||= ", `const elfStoff = (g, team, volk) => MAT[\`\${g}|\${team}|\${volk}\`] ||= g === 'team-${NAME}' ? patch(std({ map: T.${NAME}_c, normalMap: T.${NAME}_n, color: new THREE.Color(1.25, 1.25, 1.25), vertexColors: true, side: THREE.FrontSide, shadowSide: THREE.DoubleSide, metalness: 1, envMap: T.env, envMapIntensity: .6 }), { elf: T.${NAME}_x, team: col(team), ${FLAGGE}: 1 }) : `);
  s = ersetze(s, "    if (o.kant) f = f.replace(", `    if (o.${FLAGGE}) f = f.replace('diffuseColor.rgb,.80)*.62;', 'diffuseColor.rgb,1.10)*vec3(.80,.765,.735);').replace('uTeam*2.6', 'uTeam*1.2').replace('vec3(3.2,1.35,.30)', 'vec3(2.5,.66,.10)');\n    if (o.kant) f = f.replace(`);
}
const alt = lies(path.join(A, `bau_${VOLK}.json`)), neu = lies(path.join(hier, `bau_${NAME}.json`));
for (const n of Object.keys(alt.teile)) if (n.startsWith(KUERZEL)) delete alt.teile[n];
Object.assign(alt.teile, neu.teile); Object.assign(alt.bauten, neu.bauten);
const lod = lies(path.join(A, 'lod.json')); Object.assign(lod, lies(path.join(hier, `lod_${NAME}.json`)));
fs.writeFileSync(path.join(A, `bau_${VOLK}.json`), JSON.stringify(alt)); fs.writeFileSync(path.join(A, 'lod.json'), JSON.stringify(lod));
for (const k of 'cnx') fs.copyFileSync(path.join(hier, `${NAME}_${k}.webp`), path.join(A, `${NAME}_${k}.webp`));
fs.writeFileSync(M, s); console.log('Kaserne der Greentusk eingebaut.');
