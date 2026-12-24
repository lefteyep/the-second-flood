// node tools/fehlermm.mjs <figur.glb> ...: misst an jeder Stufe LODn die Abweichung von LOD0 und schreibt sie als fehlerMm in die Datei (nur in den JSON-Teil, Netze bleiben unberührt).
// Erst damit wählt render/crowd.js die Stufe nach sichtbarem Fehler und hält die gemeinsame Obergrenze ein. Stufen unter 4.000 Dreiecken gelten nur für Schatten (fehlerMm 100).
// Maß: Punkte auf LOD0, Abstand zur nächsten Fläche der Stufe, größter Wert von 99,5 % der Punkte.
import fs from 'node:fs'; import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { MeshoptDecoder } from 'meshoptimizer';
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder }), PUNKTE = 6000, ANTEIL = .995;
const netz = n => { const p = n.getMesh().listPrimitives()[0], a = p.getAttribute('POSITION'), P = new Float32Array(a.getCount() * 3), e = [], s = n.getWorldScale()[0]; for (let i = 0; i < a.getCount(); i++) { a.getElement(i, e); for (let j = 0; j < 3; j++) P[i * 3 + j] = e[j] * s; } return { P, I: p.getIndices().getArray() }; };
function abstand2(p, a, b, c) { // Punkt zu Dreieck (Ericson)
  const s = (u, v) => [u[0] - v[0], u[1] - v[1], u[2] - v[2]], d = (u, v) => u[0] * v[0] + u[1] * v[1] + u[2] * v[2], ab = s(b, a), ac = s(c, a), ap = s(p, a), d1 = d(ab, ap), d2 = d(ac, ap), L = (o, u, t) => { const q = [p[0] - o[0] - u[0] * t, p[1] - o[1] - u[1] * t, p[2] - o[2] - u[2] * t]; return d(q, q); };
  if (d1 <= 0 && d2 <= 0) return d(ap, ap); const bp = s(p, b), d3 = d(ab, bp), d4 = d(ac, bp); if (d3 >= 0 && d4 <= d3) return d(bp, bp); const vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) return L(a, ab, d1 / (d1 - d3) || 0);
  const cp = s(p, c), d5 = d(ab, cp), d6 = d(ac, cp); if (d6 >= 0 && d5 <= d6) return d(cp, cp); const vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) return L(a, ac, d2 / (d2 - d6) || 0); const va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) return L(b, s(c, b), (d4 - d3) / (d4 - d3 + d5 - d6) || 0);
  const k = 1 / (va + vb + vc), v = vb * k, w = vc * k, q = [ap[0] - ab[0] * v - ac[0] * w, ap[1] - ab[1] * v - ac[1] * w, ap[2] - ab[2] * v - ac[2] * w]; return d(q, q);
}
function abweichung(A, B) {
  const Z = .06, G = new Map(), key = (x, y, z) => (x + 512) * 1048576 + (y + 512) * 1024 + z + 512, z = v => Math.floor(v / Z), pt = (M, i) => [M.P[i * 3], M.P[i * 3 + 1], M.P[i * 3 + 2]], T = [];
  for (let t = 0; t < B.I.length; t += 3) { const q = [pt(B, B.I[t]), pt(B, B.I[t + 1]), pt(B, B.I[t + 2])], n = T.push(q) - 1, lo = [0, 1, 2].map(k => z(Math.min(q[0][k], q[1][k], q[2][k]))), hi = [0, 1, 2].map(k => z(Math.max(q[0][k], q[1][k], q[2][k]))); for (let x = lo[0]; x <= hi[0]; x++) for (let y = lo[1]; y <= hi[1]; y++) for (let w = lo[2]; w <= hi[2]; w++) { const k = key(x, y, w), l = G.get(k); l ? l.push(n) : G.set(k, [n]); } }
  const D = [], schritt = Math.max(1, Math.floor(A.I.length / 3 / PUNKTE)); for (let t = 0; t < A.I.length / 3; t += schritt) { const a = pt(A, A.I[t * 3]), b = pt(A, A.I[t * 3 + 1]), c = pt(A, A.I[t * 3 + 2]), p = [0, 1, 2].map(k => (a[k] + b[k] + c[k]) / 3), m = p.map(z); let best = 1e9; for (let r = 1; r < 9 && best > ((r - 1) * Z) ** 2; r += r) { best = 1e9; for (let x = -r; x <= r; x++) for (let y = -r; y <= r; y++) for (let w = -r; w <= r; w++) for (const n of G.get(key(m[0] + x, m[1] + y, m[2] + w)) || []) { const d = abstand2(p, ...T[n]); if (d < best) best = d; } } D.push(Math.sqrt(Math.min(best, .25))); }
  D.sort((x, y) => x - y); return D[Math.floor(D.length * ANTEIL)] * 1000;
}
for (const f of process.argv.slice(2)) {
  const doc = await io.read(f), N = doc.getRoot().listNodes().filter(n => /^LOD\d/.test(n.getName()) && n.getMesh()).sort((a, b) => a.getName().localeCompare(b.getName())), A = netz(N[0]), w = {}; let vor = 0;
  for (const [i, n] of N.entries()) { const B = netz(n), tri = B.I.length / 3; w[n.getName()] = { fehlerMm: !i ? 0 : tri < 4000 && i > 1 ? 100 : +(vor = Math.min(99, Math.max(vor + .1, abweichung(A, B)))).toFixed(2), dreiecke: tri }; }
  const b = fs.readFileSync(f), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n)); for (const k of j.nodes) if (w[k.name]) k.extras = { ...k.extras, ...w[k.name] };
  let t = Buffer.from(JSON.stringify(j)); t = Buffer.concat([t, Buffer.alloc((4 - t.length % 4) % 4, 32)]); const kopf = Buffer.from(b.subarray(0, 20)); kopf.writeUInt32LE(t.length, 12); const o = Buffer.concat([kopf, t, b.subarray(20 + n)]); o.writeUInt32LE(o.length, 8); fs.writeFileSync(f, o);
  console.log(f.split('/').pop(), Object.values(w).map(x => `${x.dreiecke}: ${x.fehlerMm} mm`).join(', '), N[0].getMesh().listPrimitives()[0].getMaterial()?.getDoubleSided() ? 'doppelseitig' : '');
}
