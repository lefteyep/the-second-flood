// Entsteht beim ersten Auftritt einer späten Figur noch ein neuer Shader? node tests/render/fassungen.mjs   (Ordner über FW_ROOT)
// 1. Listen LEUCHTET und DOPPELT in crowd.js gegen die Dateien  2. im Browser: alle späten Figuren laden und zeigen, die Zahl der Programme darf nicht steigen
import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path'; import { open } from '../../tools/browser.mjs';
const G = path.resolve(import.meta.dirname, '../../game'), U = G + '/assets/units/', q = fs.readFileSync(G + '/js/render/crowd.js', 'utf8'), liste = n => new RegExp(q.match(new RegExp(`const ${n} = /(.*)/;`))[1]), L = liste('LEUCHTET'), D = liste('DOPPELT'), GE = liste('GEISTER'); let schlecht = 0;
for (const f of fs.readdirSync(U).filter(f => f.endsWith('.glb') && !/_alt/.test(f))) {
  const n = f.slice(0, -4); let b = fs.readFileSync(U + f); if (b[0] === 0x1f) b = zlib.gunzipSync(b); const j = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12))), m = j.materials[0]; let d = {}; try { d = JSON.parse(fs.readFileSync(U + n + '.json')); d = d[n] || d; } catch { /* ohne Beiblatt */ }
  const l = 'emissiveTexture' in m, dd = !!m.doubleSided && !(JSON.stringify(j).includes('fehlerMm') && !d.doppelseitig);
  const ge = j.nodes.some(x => x.name === 'GEIST'); if (GE.test(n) !== ge) { schlecht++; console.log('SCHLECHT', n, 'Netz GEIST', ge); }
  if (L.test(n) !== l || D.test(n) !== dd) { schlecht++; console.log('SCHLECHT', n, 'Leuchtbild', l, 'doppelseitig', dd); }
}
console.log(schlecht ? 'Listen passen nicht' : 'Listen passen zu den Dateien'); if (process.argv[2] === 'listen') process.exit(schlecht ? 1 : 0);
const { page, close } = await open('index.html?lang=en&ohnevorladen', { w: 480, h: 270 }); page.on('pageerror', e => { schlecht++; console.log('FEHLER', e.message); });
try {
  const r = await page.evaluate(async spaet => {
    await __fwStart({ manual: true, seed: 7, teamSize: 1, race: 'Human', hero: 'HE_Captain', races: ['Human', 'Human', 'Human', 'Orc', 'Orc', 'Orc', 'Elf', 'Elf', 'Elf', 'Undead', 'Undead', 'Undead'] }); const f = __fw, v = f.view, R = v.renderer, s = f.sim, namen = () => new Map(R.info.programs.map(p => [p.id, p.name + ' ' + p.cacheKey.length]));
    for (let i = 0; i < 4; i++) f.step(50, true); const vor = namen(), o = [], da = [...v.crowd.types.keys()], u0 = [...s.units.values()][0]; v.cam.focus(0, 8, true);
    for (const n of spaet) { if (da.includes(n)) continue; const a = R.info.programs.length; await v.crowd.loadType(n); const b = R.info.programs.length, u = Object.assign(Object.create(Object.getPrototypeOf(u0)), u0, { id: 90000 + o.length, type: n, x: 0, z: 8, px: 0, pz: 8, kind: n.startsWith('HE_') ? 'hero' : 'unit' }); s.units.set(u.id, u); for (let i = 0; i < 3; i++) v.frame(0, .04, []); o.push([n, b - a, R.info.programs.length - b]); s.units.delete(u.id); v.frame(0, .04, []); }
    return { start: vor.size, da, o, neu: [...namen()].filter(([k]) => !vor.has(k)).map(x => x[1]) };
  }, process.argv[2]?.split(',') || ['UN_GraveGhoul', 'UN_CoffinThrower', 'HU_Halberdier', 'HU_Cannon', 'OR_Berserker', 'EL_ThornWeaver', 'HE_WarPriest', 'HE_GraveKing', 'HE_BladeDancer', 'HE_Huntress', 'SU_FireTotem']);
  console.log(JSON.stringify(r)); for (const [n, laden, bild] of r.o) if (laden || bild) { schlecht++; console.log('SCHLECHT', n, 'neue Programme beim Laden', laden, 'beim ersten Bild', bild); }
} finally { await close(); }
console.log(schlecht ? schlecht + ' schlecht' : 'alles gut'); process.exit(schlecht ? 1 : 0);
