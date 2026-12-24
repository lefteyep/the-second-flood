// Figurendateien kleiner machen, ohne sichtbare Änderung:  node tools/kleiner.mjs [--probe] [Datei.glb ...]   (ohne Namen: alle in game/assets/units)
// Punkte werden auf 1/32768 m gerundet, Normalen und Gewichte von 32 auf 16 Bit, Bildkoordinaten auf 1/65535, Bilder ohne Stoff fallen weg, danach meshopt ohne Filter.
// Reihenfolge der Punkte und Dreiecke, Stufen, extras (fehlerMm), Knochen, Bewegungen und Bilder bleiben, wie sie sind. Was schon klein ist, wird nicht angefasst.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS, EXTMeshoptCompression, KHRMeshQuantization } from '@gltf-transform/extensions'; import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
const dir = path.join(path.dirname(fileURLToPath(import.meta.url)), '../game/assets/units'), arg = process.argv.slice(2), probe = arg.includes('--probe'), namen = arg.filter(a => !a.startsWith('--'));
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = () => new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
export async function kleiner(bytes) {
  const d = await io().readBinary(bytes), r = d.getRoot(), schon = new Set(); let anders = false;
  const f32 = a => a.getArray() instanceof Float32Array, setz = (a, x, norm) => { a.setArray(x).setNormalized(norm); anders = true; };
  for (const m of r.listMeshes()) for (const p of m.listPrimitives()) for (const s of p.listSemantics()) {
    const a = p.getAttribute(s); if (schon.has(a)) continue; schon.add(a); if (!f32(a)) continue; const x = a.getArray(), n = x.length;
    if (s === 'POSITION') { for (let i = 0; i < n; i++) x[i] = Math.round(x[i] * 32768) / 32768; a.setArray(x); }
    else if (s === 'NORMAL') { const y = new Int16Array(n); for (let i = 0; i < n; i += 3) { const l = Math.hypot(x[i], x[i + 1], x[i + 2]) || 1; for (let k = 0; k < 3; k++) y[i + k] = Math.round(x[i + k] / l * 32767); } setz(a, y, true); }
    else if (s.startsWith('TEXCOORD')) { let ok = true; for (let i = 0; i < n; i++) if (!(x[i] >= 0 && x[i] <= 1)) { ok = false; break; } if (ok) { const y = new Uint16Array(n); for (let i = 0; i < n; i++) y[i] = Math.round(x[i] * 65535); setz(a, y, true); } }
    else if (s.startsWith('WEIGHTS')) { const y = new Uint16Array(n); for (let i = 0; i < n; i += 4) { const S = x[i] + x[i + 1] + x[i + 2] + x[i + 3]; if (!(S > 0)) { y[i] = 65535; continue; } let rest = 65535, g = 0; for (let k = 0; k < 4; k++) { y[i + k] = Math.round(x[i + k] / S * 65535); rest -= y[i + k]; if (y[i + k] > y[i + g]) g = k; } y[i + g] += rest; } setz(a, y, true); }
  }
  if (anders) d.createExtension(KHRMeshQuantization).setRequired(true);
  for (const t of r.listTextures()) if (t.listParents().length < 2) t.dispose();      // nur die Datei selbst kennt das Bild, kein Stoff
  d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  return Buffer.from(await io().writeBinary(d));
}
if (process.argv[1] === fileURLToPath(import.meta.url)) { let vor = 0, nach = 0;
  for (const f of namen.length ? namen : fs.readdirSync(dir).filter(f => f.endsWith('.glb'))) { const p = path.isAbsolute(f) ? f : path.join(dir, f), b = fs.readFileSync(p); let k = await kleiner(b); if (k.length > b.length * .97) k = b; else if (!probe) fs.writeFileSync(p, k); vor += b.length; nach += k.length; console.log(path.basename(f).padEnd(24), (b.length / 1048576).toFixed(1), k === b ? 'bleibt' : '-> ' + (k.length / 1048576).toFixed(1) + ' MB'); }
  console.log('zusammen', (vor / 1048576).toFixed(1), '->', (nach / 1048576).toFixed(1), 'MB'); }
