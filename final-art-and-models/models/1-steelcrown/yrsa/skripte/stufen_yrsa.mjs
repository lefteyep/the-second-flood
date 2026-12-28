// node stufen_yrsa.mjs IN-roh.glb OUT-roh.glb  : adds the levels between the three built ones (95,000 and 30,000 triangles) and writes extras.fehlerMm on every level
import fs from 'node:fs'; import { createRequire } from 'node:module'; import { pathToFileURL } from 'node:url';
const root = process.env.FW || '/home/claude/g7', rq = createRequire(root + '/package.json'), im = async n => import(pathToFileURL(rq.resolve(n)).href);
const { NodeIO } = await im('@gltf-transform/core'), { ALL_EXTENSIONS } = await im('@gltf-transform/extensions'), { MeshoptSimplifier: S } = await im('meshoptimizer'); await S.ready;
const [src, out] = process.argv.slice(2), io = new NodeIO().registerExtensions(ALL_EXTENSIONS), doc = await io.read(src), R = doc.getRoot(), buf = R.listBuffers()[0];
const N = n => R.listNodes().find(x => x.getName() === n && x.getMesh()), L = [0, 1, 2, 3, 4].map(i => N('LOD' + i)), tri = n => n.getMesh().listPrimitives().reduce((a, p) => a + p.getIndices().getCount() / 3, 0);
function finer(node, target, name) {
  const p = node.getMesh().listPrimitives()[0], P = p.getAttribute('POSITION').getArray(), nv = P.length / 3, el = (a, n) => { const A = p.getAttribute(a), o = new Float32Array(nv * n), t = []; for (let i = 0; i < nv; i++) { A.getElement(i, t); for (let k = 0; k < n; k++) o[i * n + k] = t[k]; } return o; };
  const nor = el('NORMAL', 3), uv = el('TEXCOORD_0', 2), at = new Float32Array(nv * 5); for (let i = 0; i < nv; i++) { at.set(nor.subarray(i * 3, i * 3 + 3), i * 5); at.set(uv.subarray(i * 2, i * 2 + 2), i * 5 + 3); }
  const lock = new Uint8Array(nv); for (let i = 0; i < nv; i++) lock[i] = uv[i * 2 + 1] > .8 ? 1 : 0; // head and hair stay as they are: reduced locks turn into splinters
  const pos = P instanceof Float32Array ? P : el('POSITION', 3), [idx, err] = S.simplifyWithAttributes(new Uint32Array(p.getIndices().getArray()), pos, 3, at, 5, [.35, .35, .35, 1, 1], lock, target * 3, .05, []);
  // compact
  const m = new Int32Array(nv).fill(-1), keep = []; const I = new Uint32Array(idx.length); idx.forEach((v, i) => { if (m[v] < 0) { m[v] = keep.length; keep.push(v); } I[i] = m[v]; });
  const q = doc.createPrimitive().setMaterial(p.getMaterial()).setIndices(doc.createAccessor().setType('SCALAR').setArray(I).setBuffer(buf));
  for (const s of p.listSemantics()) { const A = p.getAttribute(s), n = A.getElementSize(), a = A.getArray(), o = new a.constructor(keep.length * n); keep.forEach((v, i) => { for (let k = 0; k < n; k++) o[i * n + k] = a[v * n + k]; }); q.setAttribute(s, doc.createAccessor().setType(A.getType()).setNormalized(A.getNormalized()).setArray(o).setBuffer(buf)); }
  const me = doc.createMesh(name).addPrimitive(q), nd = doc.createNode(name).setMesh(me).setSkin(node.getSkin()); console.log(name, I.length / 3, 'meshopt', (err * S.getScale(pos, 3) * 1000).toFixed(1), 'mm'); return nd;
}
const a = finer(L[1], 95000, 'LODa'), b = finer(L[3], 30000, 'LODb'), all = [L[0], a, L[2], b, L[4]], sc = R.listScenes()[0], par = L[0].getParentNode?.();
for (const n of [L[1], L[3]]) { const me = n.getMesh(); me.listPrimitives().forEach(p => { p.listAttributes().forEach(x => x.dispose()); p.getIndices().dispose(); p.dispose(); }); me.dispose(); n.dispose(); }
for (const n of [a, b]) par ? par.addChild(n) : sc.addChild(n);
// the blade is thin: wider in the game levels, more so in the coarse ones, or it flickers as a dotted line
all.forEach((n, lv) => { const p = n.getMesh().listPrimitives()[0], A = p.getAttribute('POSITION'), Jn = p.getAttribute('JOINTS_0'), Wt = p.getAttribute('WEIGHTS_0'), id = [], t = [], w = []; for (let i = 0; i < A.getCount(); i++) { Jn.getElement(i, t); Wt.getElement(i, w); if (t.some((j, k) => j === 20 && w[k] > .9)) id.push(i); }
  const X = id.map(i => A.getElement(i, [])), c = [0, 1, 2].map(k => { let a = 1e9, b = -1e9; for (const x of X) { a = Math.min(a, x[k]); b = Math.max(b, x[k]); } return (a + b) / 2; }); let u = [.3, -.9, .3]; for (let q = 0; q < 40; q++) { const v = [0, 0, 0]; for (const x of X) { const d = x.map((y, k) => y - c[k]), s = d[0] * u[0] + d[1] * u[1] + d[2] * u[2]; for (let k = 0; k < 3; k++) v[k] += s * d[k]; } const l = Math.hypot(...v); u = v.map(y => y / l); }
  const T = X.map(x => x.reduce((a, y, k) => a + (y - c[k]) * u[k], 0)), R = X.map((x, i) => Math.hypot(...x.map((y, k) => y - c[k] - T[i] * u[k]))), gi = R.indexOf(Math.max(...R)), lo = Math.min(...T), hi = Math.max(...T), dir = hi - T[gi] > T[gi] - lo ? 1 : -1, g = T[gi], f = [1.2, 1.3, 1.45, 1.65, 1.9][lv];
  // line of the blade itself: mean of the points beyond the guard
  const B = X.map((x, i) => i).filter(i => (T[i] - g) * dir > .06), m = [0, 1, 2].map(k => B.reduce((a, i) => a + X[i][k] - T[i] * u[k], 0) / B.length); for (const i of B) { const e = Math.min(1, ((T[i] - g) * dir - .06) / .03), s = 1 + (f - 1) * e; A.setElement(id[i], X[i].map((y, k) => { const a = m[k] + T[i] * u[k]; return a + (y - a) * s; })); } console.log('blade', lv, id.length, B.length, (hi - lo).toFixed(2), dir); });
const E = (process.env.MM || '0.9,2.0,5.3,8.0,15').split(',').map(Number); all.forEach((n, i) => { n.setName('LOD' + i); n.getMesh().setName('LOD' + i).setExtras({ fehlerMm: E[i], dreiecke: tri(n) }); console.log(n.getName(), tri(n), E[i]); });
await io.write(out, doc);
