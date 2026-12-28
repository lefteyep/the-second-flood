// Baut die Kaserne der Nightsworn (Untote) in einen Quellstand ein: node einbauen.mjs <Ordner des Quellstands>
// Ersetzt in bau_untote.json nur halle1 bis halle3 und ruine (Kerze, Gräber und Zypressen bleiben), legt drei Bilder an, ergänzt lod.json und passt arena-modul.js an.
// Mehrfach aufrufbar, vor oder nach den Einbauten der Silentwing-Halle, der Dunefang- der Steelcrown- und der Greentusk-Kaserne.
import fs from 'node:fs'; import path from 'node:path';
const hier = import.meta.dirname, wurzel = process.argv[2]; if (!wurzel) throw new Error('Aufruf: node einbauen.mjs <Ordner des Quellstands>');
const VOLK = 'untote', NAME = 'nightsworn', FLAGGE = 'gruft', KUERZEL = 'NS_';
const A = path.join(wurzel, 'game/assets/arena'), M = path.join(wurzel, 'game/js/render/arena/arena-modul.js'), lies = f => JSON.parse(fs.readFileSync(f, 'utf8'));
let s = fs.readFileSync(M, 'utf8');
const ersetze = (t, alt, neu) => { if (t.split(alt).length !== 2) throw new Error('Stelle nicht genau einmal gefunden: ' + alt.slice(0, 90)); return t.replace(alt, () => neu); };
if (!s.includes(`'${NAME}_c'`)) {
  s = ersetze(s, "...(ecken.includes('bronzehorn') ? [", `...(ecken.includes('${VOLK}') ? ['${NAME}_c', '${NAME}_n', '${NAME}_x'] : []), ...(ecken.includes('bronzehorn') ? [`);
  // Der Gruppenname beginnt mit "team", damit baue() ihn ohne weitere Änderung an elfStoff gibt. Farbe je Punkt = Eckenschatten mal Ton, 1/1.25 gespeichert.
  s = ersetze(s, "const elfStoff = (g, team, volk) => MAT[`${g}|${team}|${volk}`] ||= ", `const elfStoff = (g, team, volk) => MAT[\`\${g}|\${team}|\${volk}\`] ||= g === 'team-${NAME}' ? patch(std({ map: T.${NAME}_c, normalMap: T.${NAME}_n, color: new THREE.Color(1.25, 1.25, 1.25), vertexColors: true, side: THREE.FrontSide, shadowSide: THREE.DoubleSide, metalness: 1, envMap: T.env, envMapIntensity: .6 }), { elf: T.${NAME}_x, team: col(team), ${FLAGGE}: 1 }) : `);
  s = ersetze(s, "    if (o.kant) f = f.replace(", `    if (o.${FLAGGE}) f = f.replace('diffuseColor.rgb,.80)*.62;', 'diffuseColor.rgb,1.10)*vec3(.77,.76,.77);').replace('uTeam*2.6', 'uTeam*1.2').replace('vec3(3.2,1.35,.30)', 'vec3(2.6,1.25,.34)');\n    if (o.kant) f = f.replace(`);
}
// Die alte Kaserne hatte drei eigene Bildsätze (elfu1 bis elfu3), die nichts anderes braucht: sie werden nicht mehr geladen.
s = s.replace("...['elfu1', 'elfu2', 'elfu3'].flatMap(n => ['_c', '_n', '_x'].map(k => n + k))", '');
const alt = lies(path.join(A, `bau_${VOLK}.json`)), neu = lies(path.join(hier, `bau_${NAME}.json`));
for (const n of Object.keys(alt.teile)) if (n.startsWith(KUERZEL)) delete alt.teile[n];
Object.assign(alt.teile, neu.teile); Object.assign(alt.bauten, neu.bauten);
const gebraucht = new Set(Object.values(alt.bauten).flatMap(b => Object.keys(b))), fort = Object.keys(alt.teile).filter(n => /^(KaserneU|Bruchstein|Scheibe)/.test(n) && !gebraucht.has(n)); for (const n of fort) delete alt.teile[n];
const lod = lies(path.join(A, 'lod.json')); for (const n of Object.keys(lod)) if (n.startsWith(KUERZEL) || fort.includes(n)) delete lod[n];
 Object.assign(lod, lies(path.join(hier, `lod_${NAME}.json`)));
fs.writeFileSync(path.join(A, `bau_${VOLK}.json`), JSON.stringify(alt)); fs.writeFileSync(path.join(A, 'lod.json'), JSON.stringify(lod));
for (const k of 'cnx') fs.copyFileSync(path.join(hier, `${NAME}_${k}.webp`), path.join(A, `${NAME}_${k}.webp`));
fs.writeFileSync(M, s); console.log('Kaserne der Nightsworn eingebaut.');
