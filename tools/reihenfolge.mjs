// Ordnet die Dreiecke der Figuren so, dass die Grafikkarte weniger Punkte doppelt rechnet. Form, Punkte und Bilder bleiben gleich, nur die Reihenfolge der Dreiecke ändert sich.
// node tools/reihenfolge.mjs <ordner mit .glb> <zielordner> [mindestgewinn=0.1]: schreibt nur die Dateien, bei denen es sich lohnt. Braucht das Paket meshoptimizer (liegt es woanders: MESHOPT=<pfad zu index.js>).
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { pathToFileURL } from 'node:url';
const { MeshoptDecoder, MeshoptEncoder } = await import(process.env.MESHOPT ? pathToFileURL(process.env.MESHOPT).href : 'meshoptimizer'); await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const [,, von, nach, min = .1] = process.argv; if (!von || !nach || path.resolve(von) === path.resolve(nach)) throw new Error('Zwei verschiedene Ordner angeben'); fs.mkdirSync(nach, { recursive: true });
const rechnet = (ix, n) => { const t = new Int32Array(n).fill(-1e9); let c = 0, m = 0; for (const v of ix) if (c - t[v] >= 16) { t[v] = c++; m++; } return m; };      // Punkte, die eine Karte mit 16 gemerkten Punkten rechnet
const dreiecke = ix => { const l = []; for (let i = 0; i < ix.length; i += 3) { const [a, b, c] = [ix[i], ix[i + 1], ix[i + 2]]; l.push(a <= b && a <= c ? `${a},${b},${c}` : b <= c ? `${b},${c},${a}` : `${c},${a},${b}`); } return l.sort().join(' '); };
for (const f of fs.readdirSync(von).filter(f => f.endsWith('.glb'))) {
  let b = fs.readFileSync(path.join(von, f)); const gz = b[0] === 0x1f; if (gz) b = zlib.gunzipSync(b); const L = b.readUInt32LE(12), J = JSON.parse(b.subarray(20, 20 + L)), bin = b.subarray(28 + L), neu = new Map(); let vor = 0, danach = 0;
  const komp = v => v.extensions?.EXT_meshopt_compression || v.extensions?.KHR_meshopt_compression;
  const gruppen = new Map(); for (const m of J.meshes) for (const p of m.primitives) { const a = J.accessors[p.indices]; if (!a || !komp(J.bufferViews[a.bufferView])) continue; if ((p.mode ?? 4) !== 4) throw new Error(f + ': keine Dreiecke'); (gruppen.get(a.bufferView) || gruppen.set(a.bufferView, new Map()).get(a.bufferView)).set(p.indices, J.accessors[p.attributes.POSITION].count); }
  for (const [i, netze] of gruppen) { const x = komp(J.bufferViews[i]); if (x.buffer || !/^(TRIANGLES|INDICES)$/.test(x.mode)) throw new Error(f + ': unerwarteter Aufbau');
    const d = new Uint8Array(x.count * x.byteStride); MeshoptDecoder.decodeGltfBuffer(d, x.count, x.byteStride, new Uint8Array(bin.subarray(x.byteOffset || 0, (x.byteOffset || 0) + x.byteLength)), x.mode, x.filter); const T = x.byteStride === 4 ? Uint32Array : Uint16Array; let anders = false;
    for (const [k, n] of netze) { const a = J.accessors[k], teil = new T(d.buffer, a.byteOffset || 0, a.count), alt = Uint32Array.from(teil), r = alt.slice(), [karte] = MeshoptEncoder.reorderMesh(r, true, false), rueck = new Uint32Array(karte.length); karte.forEach((z, i) => { if (z !== 0xffffffff) rueck[z] = i; });
      const ix = r.map(i => rueck[i]); if (dreiecke(ix) !== dreiecke(alt)) throw new Error(f + ': Dreiecke haben sich geändert'); const q = rechnet(alt, n), w = rechnet(ix, n); vor += q; danach += Math.min(q, w); if (w < q) { teil.set(ix); anders = true; } }
    if (anders) { neu.set(i, MeshoptEncoder.encodeGltfBuffer(d, x.count, x.byteStride, 'TRIANGLES')); x.mode = 'TRIANGLES'; } }
  const gewinn = vor ? 1 - danach / vor : 0; if (!(gewinn >= +min)) continue;
  // Datei neu zusammensetzen: jeder gepackte Teil bekommt seinen neuen Platz
  const teile = []; let o = 0; J.bufferViews.forEach((v, i) => { const x = komp(v), z = x || v, d = neu.get(i) || bin.subarray(z.byteOffset || 0, (z.byteOffset || 0) + z.byteLength); if (!x && v.buffer !== 0) throw new Error(f + ': Teil außerhalb der Datei'); z.byteOffset = o; z.byteLength = d.length; teile.push(d); o += d.length; const r = (4 - o % 4) % 4; teile.push(Buffer.alloc(r)); o += r; });
  J.buffers[0].byteLength = o; let j = Buffer.from(JSON.stringify(J)); j = Buffer.concat([j, Buffer.alloc((4 - j.length % 4) % 4, 32)]); const k = Buffer.alloc(20), h = Buffer.alloc(8); k.write('glTF'); k.writeUInt32LE(2, 4); k.writeUInt32LE(28 + j.length + o, 8); k.writeUInt32LE(j.length, 12); k.write('JSON', 16); h.writeUInt32LE(o); h.write('BIN\0', 4);
  const alles = Buffer.concat([k, j, h, ...teile]), raus = gz ? zlib.gzipSync(alles, { level: 9 }) : alles; fs.writeFileSync(path.join(nach, f), raus);
  console.log(f.padEnd(22), `${Math.round(gewinn * 100)} % weniger gerechnete Punkte, ${(b.length / 1e6).toFixed(2)} > ${(alles.length / 1e6).toFixed(2)} MB`);
}
