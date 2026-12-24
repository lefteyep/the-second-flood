// Letzter Schritt nach tools/bauen.sh, vor auslagern.mjs und lager.mjs: spart Platz, ohne dass sich ein Punkt oder Bildpunkt ändert.
//   node tools/dichter.mjs <fertiger Bau, wird verkleinert> <Datei für das lesbare game.js, neu>
//  1. Figuren: gepackte Netze in Fassung 1 von meshoptimizer (bisher 0). Jeder Datenstrom wird nach dem Packen entpackt und Byte für Byte verglichen.
//  2. Zeichen, die in ui/icons und ui2/symbole gleich sind, nur einmal; die Liste steht als FW_GLEICH in game.js, siehe icon() in ui2/teile.js.
//  3. Bilder, die kein Code mehr lädt (OHNE). Im Quelltext bleiben sie liegen.
//  4. game.js ohne Leerraum. Namen und Rechnung bleiben, die lesbare Fassung geht in die zweite Datei.
// ?-Schalter gibt es keinen: zum Vergleichen den Bau davor nehmen.
import { MeshoptEncoder as E } from 'meshoptimizer/encoder'; import { MeshoptDecoder as D } from 'meshoptimizer/decoder'; import * as esbuild from 'esbuild';
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib';
const [,, B, lesbar] = process.argv; if (!lesbar || fs.existsSync(lesbar)) throw new Error('Aufruf: node tools/dichter.mjs <bau> <neue Datei für das lesbare game.js>');
const OHNE = /^elf[123]_[cnx]\.webp$/; await E.ready; await D.ready; const mb = n => (n / 1e6).toFixed(2) + ' MB';
const js = path.join(B, 'game.js'), alt = fs.readFileSync(js, 'utf8'); if (/^globalThis\.FW_(LAGER|GLEICH)/.test(alt)) throw new Error('Dieser Bau ist schon verdichtet oder ausgelagert');

function figur(r) {
  const u = r[0] === 0x1f ? zlib.gunzipSync(r) : r, n = u.readUInt32LE(12), j = JSON.parse(u.subarray(20, 20 + n)), o = 28 + n, aus = []; let p = 0; const voll = () => { while (p % 4) { aus.push(Buffer.alloc(1)); p++; } };
  for (const v of j.bufferViews) {
    const e = v.extensions?.EXT_meshopt_compression, w = e || v; if (w.buffer) throw new Error('mehr als ein Datenblock'); let d = u.subarray(o + (w.byteOffset || 0), o + (w.byteOffset || 0) + w.byteLength);
    if (e?.mode === 'ATTRIBUTES') {
      const roh = new Uint8Array(e.count * e.byteStride), probe = new Uint8Array(roh.length); D.decodeVertexBuffer(roh, e.count, e.byteStride, d);
      const neu = E.encodeVertexBufferLevel(roh, e.count, e.byteStride, 3, 1); D.decodeVertexBuffer(probe, e.count, e.byteStride, neu); if (Buffer.compare(roh, probe)) throw new Error('nicht verlustfrei'); if (neu.length < d.length) d = Buffer.from(neu);
    }
    voll(); w.byteOffset = p; w.byteLength = d.length; aus.push(d); p += d.length;
  }
  voll(); j.buffers[0].byteLength = p; let s = Buffer.from(JSON.stringify(j)); s = Buffer.concat([s, Buffer.alloc((4 - s.length % 4) % 4, 32)]);
  const a = Buffer.alloc(20), b = Buffer.alloc(8); a.write('glTF'); a.writeUInt32LE(2, 4); a.writeUInt32LE(28 + s.length + p, 8); a.writeUInt32LE(s.length, 12); a.write('JSON', 16); b.writeUInt32LE(p, 0); b.write('BIN\0', 4);
  const g = zlib.gzipSync(Buffer.concat([a, s, b, ...aus]), { level: 9 }); return g.length < r.length ? g : r;
}
let vor = 0, nach = 0; for (const d of ['assets/units', 'assets/units/voll']) for (const f of fs.existsSync(path.join(B, d)) ? fs.readdirSync(path.join(B, d)) : []) if (f.endsWith('.glb')) { const p = path.join(B, d, f), r = fs.readFileSync(p), g = figur(r); vor += r.length; nach += g.length; if (g !== r) { fs.rmSync(p); fs.writeFileSync(p, g); } }
console.log('Figuren', mb(vor), '->', mb(nach));
const S = path.join(B, 'assets/ui2/symbole'), I = path.join(B, 'assets/ui/icons'), gleich = []; let frei = 0;
for (const f of fs.readdirSync(S)) { const a = path.join(S, f), b = path.join(I, f); if (f.startsWith('WAPPEN_') || !fs.existsSync(b) || Buffer.compare(fs.readFileSync(a), fs.readFileSync(b))) continue; frei += fs.statSync(a).size; fs.rmSync(a); gleich.push(f.replace('.webp', '')); }
console.log(gleich.length, 'doppelte Zeichen', mb(frei)); frei = 0;
for (const f of fs.readdirSync(path.join(B, 'assets/arena'))) if (OHNE.test(f)) { const p = path.join(B, 'assets/arena', f); frei += fs.statSync(p).size; fs.rmSync(p); } console.log('ungenutzte Bilder', mb(frei));
const neu = `globalThis.FW_GLEICH = ${JSON.stringify(gleich)};\n` + alt; fs.writeFileSync(lesbar, neu);
const k = await esbuild.transform(neu, { minifyWhitespace: true, charset: 'utf8', legalComments: 'inline', format: 'esm' }); fs.rmSync(js); fs.writeFileSync(js, k.code); console.log('game.js', mb(Buffer.byteLength(alt)), '->', mb(Buffer.byteLength(k.code)));
