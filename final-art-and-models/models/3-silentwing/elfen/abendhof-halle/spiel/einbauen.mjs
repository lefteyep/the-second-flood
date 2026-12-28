// Baut die Halle des Abendhofs (Elfen) in einen Quellstand ein: node einbauen.mjs <Ordner des Quellstands> [--alte-bilder-weg]
// Ersetzt Kaserne1 bis 3 und die Ruine in bau_elfen.json, ergänzt grobe Fassungen in lod.json und passt arena-modul.js an.
import fs from 'node:fs'; import path from 'node:path';
const hier = import.meta.dirname, wurzel = process.argv[2], A = path.join(wurzel, 'game/assets/arena'), M = path.join(wurzel, 'game/js/render/arena/arena-modul.js');
const lies = f => JSON.parse(fs.readFileSync(f, 'utf8')), namen = ['Kaserne1', 'Kaserne2', 'Kaserne3', 'KaserneR'];
let s = fs.readFileSync(M, 'utf8');
const ersetze = (alt, neu) => { if (s.split(alt).length !== 2) throw new Error('Stelle nicht genau einmal gefunden: ' + alt.slice(0, 90)); s = s.replace(alt, () => neu); };
if (s.includes("'elfa_c'") && !s.includes('float u_=max(0.,gl_FragColor.b')) throw new Error('Hier steckt schon eine frühere Fassung der Halle. Bitte in einen Quellstand ohne die Halle einbauen, oder arena-modul.js vorher zurücksetzen.');
if (!s.includes("'elfa_c'")) {
  ersetze("'elf1_c', 'elf1_n', 'elf1_x', 'elf2_c', 'elf2_n', 'elf2_x', 'elf3_c', 'elf3_n', 'elf3_x'", "'elfa_c', 'elfa_n', 'elfa_x'");
  // Farbe je Punkt: Eckenschatten und Ton der einzelnen Stücke
  const farbe = "if (q.c) g.setAttribute('color', new THREE.BufferAttribute(Float32Array.from(roh(q.c, Uint8Array), v => v / 204).reduce((a, v, i) => (a[i * 3] = a[i * 3 + 1] = a[i * 3 + 2] = v, a), new Float32Array(g.attributes.position.count * 3)), 3)); ";
  const stelle = ["if (q.ao) { const ao = roh(q.ao", "J.teile[n] = { g: q.g };"].find(t => s.split(t).length === 2);   // ab quellstand-14 steht hier die Farbe der Bronzehorn-Kaserne
  if (!stelle) throw new Error('Stelle zum Laden der Farbe je Punkt nicht gefunden'); ersetze(stelle, farbe + stelle);
  const auch = "vertexColors: g === 'bronzehorn', "; const mitBronze = s.includes(auch); if (mitBronze) ersetze(auch, "vertexColors: g === 'bronzehorn' || g === 'elfa', ");   // nicht ein zweites Mal setzen, sonst verliert Bronzehorn seine Eckenschatten
  ersetze("side: 2, metalness: 1, envMap: T.env, envMapIntensity: .6 }), { elf: T[g + '_x'], team: col(team) });", "side: 2, metalness: 1, envMap: T.env, envMapIntensity: .6" + (mitBronze ? "" : ", vertexColors: g === 'elfa'") + " }), { elf: T[g + '_x'], team: col(team), ...(g === 'elfa' ? { abend: 1 } : {}) });");
  ersetze("diffuseColor.rgb=mix(vec3(l_),diffuseColor.rgb,.80)*.62; } diffuseColor.rgb*=mix(vec3(1.),min(vec3(3.),uTeam*2.6),", "diffuseColor.rgb=mix(vec3(l_),diffuseColor.rgb,' + (o.abend ? '1.12' : '.80') + ')*.62; } diffuseColor.rgb*=mix(vec3(1.),min(vec3(3.),uTeam*' + (o.abend ? '1.75' : '2.6') + '),");
  ersetze("gl_FragColor.rgb+=vec3(3.2,1.35,.30)*smoothstep(.5,1.,x_.b)*(.9+.1*sin(uT*2.3+vW.x));'", "' + (o.abend ? '{ float u_=max(0.,gl_FragColor.b-dot(gl_FragColor.rg,vec2(.5)))*(1.-clamp(x_.b/.45,0.,1.)*step(x_.b,.475)); gl_FragColor.rgb+=u_*vec3(.84,.12,-1.02); } ' : '') + 'gl_FragColor.rgb+=' + (o.abend ? 'mix(vec3(1.9,.72,.17),vec3(2.05,1.10,.38),smoothstep(.55,1.,x_.b))*(.95+.05*sin(uT*1.1+vW.x*.8+vW.z))' : 'vec3(3.2,1.35,.30)*(.9+.1*sin(uT*2.3+vW.x))') + '*smoothstep(.5,1.,x_.b);'");
}
const bau = lies(path.join(A, 'bau_elfen.json')), lod = lies(path.join(A, 'lod.json')), neu = lies(path.join(hier, 'bau_elfen_kasernen.json')), grob = lies(path.join(hier, 'lod_kasernen.json'));
for (const n of namen) { if (!bau.teile[n]) throw new Error('fehlt in bau_elfen.json: ' + n); bau.teile[n] = neu[n]; lod[n] = grob[n]; }
fs.writeFileSync(path.join(A, 'bau_elfen.json'), JSON.stringify(bau)); fs.writeFileSync(path.join(A, 'lod.json'), JSON.stringify(lod)); fs.writeFileSync(M, s);
for (const k of 'cnx') fs.copyFileSync(path.join(hier, `elfa_${k}.webp`), path.join(A, `elfa_${k}.webp`));
if (process.argv.includes('--alte-bilder-weg')) for (const i of [1, 2, 3]) for (const k of 'cnx') fs.rmSync(path.join(A, `elf${i}_${k}.webp`), { force: true });
console.log('Halle des Abendhofs eingebaut.');
