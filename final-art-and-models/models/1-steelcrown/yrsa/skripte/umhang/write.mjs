// node write.mjs IN.glb OUT.glb bank.json [lodsToKeep e.g. 1]  : puts the movements into a Footman file (24 flat joints), whatever its mesh.
import fs from 'node:fs'; import { createRequire } from 'node:module'; import { pathToFileURL } from 'node:url';
const root = process.env.FW || process.cwd(), rq = createRequire(root + '/package.json'), im = async n => import(pathToFileURL(rq.resolve(n)).href);
const { NodeIO } = await im('@gltf-transform/core'), { ALL_EXTENSIONS } = await im('@gltf-transform/extensions'), { MeshoptDecoder, MeshoptEncoder } = await im('meshoptimizer'); await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const [src, out, bank, keep] = process.argv.slice(2), io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(src), R = doc.getRoot(), B = JSON.parse(fs.readFileSync(bank)), raw = fs.readFileSync(bank.replace(/json$/, 'bin')), D = new Float32Array(raw.buffer, raw.byteOffset, raw.length / 4), buf = R.listBuffers()[0];
for (const a of R.listAnimations()) { for (const c of a.listChannels()) c.dispose(); for (const s of a.listSamplers()) { s.getInput()?.dispose(); s.getOutput()?.dispose(); s.dispose(); } a.dispose(); }
const skin = R.listSkins()[0], J = skin.listJoints(), ib = skin.getInverseBindMatrices().getArray(), nb = J.length, Q = J.map((_, j) => [-ib[j * 16 + 12], -ib[j * 16 + 13], -ib[j * 16 + 14]]);
if (nb !== B.joints) throw new Error(`${nb} joints, movements are made for ${B.joints}`);
if (keep !== undefined) for (const n of R.listNodes()) if (/^LOD/.test(n.getName()) && n.getName() !== 'LOD' + keep) { const m = n.getMesh(); n.dispose(); m?.listPrimitives().forEach(p => { p.listAttributes().forEach(a => a.dispose()); p.getIndices()?.dispose(); }); m?.dispose(); }
const quat = m => { const [a, b, c, d, e, f, g, h, i] = m, t = [1 + a - e - i, 1 - a + e - i, 1 - a - e + i, 1 + a + e + i], k = t.indexOf(Math.max(...t)); const q = k === 3 ? [h - f, c - g, d - b, t[3]] : k === 0 ? [t[0], b + d, c + g, h - f] : k === 1 ? [b + d, t[1], f + h, c - g] : [c + g, f + h, t[2], d - b], l = Math.hypot(...q); return q.map(x => x / l); };
let first = null; const skal = new Set();   // joints whose columns are longer than 1 (Yrsa's cloak and braid grow in flight) also get a scale track
for (const c of B.clips) for (let f = 0; f < c.frames; f++) for (let j = 0; j < nb; j++) { if (skal.has(j)) continue; const o = (c.start + f) * nb * 12 + j * 12; for (let k = 0; k < 3; k++) if (Math.abs(Math.hypot(D[o + k], D[o + 4 + k], D[o + 8 + k]) - 1) > .004) skal.add(j); }
for (const c of B.clips) {
  const A = doc.createAnimation(c.name), time = doc.createAccessor().setType('SCALAR').setArray(Float32Array.from({ length: c.frames }, (_, i) => i / B.fps)).setBuffer(buf); if (c.speed) A.setExtras({ speed: c.speed });
  for (let j = 0; j < nb; j++) {
    const q = new Int16Array(c.frames * 4), t = new Float32Array(c.frames * 3), sk = new Float32Array(c.frames * 3); let p = null, h = Q[j];
    for (let f = 0; f < c.frames; f++) { const o = (c.start + f) * nb * 12 + j * 12, m = D.subarray(o, o + 12), g = [0, 1, 2].map(k => Math.hypot(m[k], m[4 + k], m[8 + k])); for (let k = 0; k < 3; k++) sk[f * 3 + k] = g[k]; let z = quat([m[0] / g[0], m[1] / g[1], m[2] / g[2], m[4] / g[0], m[5] / g[1], m[6] / g[2], m[8] / g[0], m[9] / g[1], m[10] / g[2]]); if (p && z[0] * p[0] + z[1] * p[1] + z[2] * p[2] + z[3] * p[3] < 0) z = z.map(x => -x); p = z; for (let k = 0; k < 4; k++) q[f * 4 + k] = Math.round(z[k] * 32767); for (let r = 0; r < 3; r++) t[f * 3 + r] = m[r * 4] * h[0] + m[r * 4 + 1] * h[1] + m[r * 4 + 2] * h[2] + m[r * 4 + 3]; }
    for (const [path, arr, type, norm] of [['rotation', q, 'VEC4', true], ['translation', t, 'VEC3', false], ...(skal.has(j) ? [['scale', sk, 'VEC3', false]] : [])]) { const s = doc.createAnimationSampler().setInput(time).setOutput(doc.createAccessor().setType(type).setArray(arr).setNormalized(norm).setBuffer(buf)).setInterpolation('LINEAR'); A.addSampler(s).addChannel(doc.createAnimationChannel().setTargetNode(J[j]).setTargetPath(path).setSampler(s)); }
    if (c === B.clips[0]) { J[j].setRotation(Array.from(q.subarray(0, 4), x => x / 32767)).setTranslation(Array.from(t.subarray(0, 3))); if (skal.has(j)) J[j].setScale(Array.from(sk.subarray(0, 3))); }
  }
}
await io.write(out, doc); console.log(out, (fs.statSync(out).size / 1024 | 0) + ' KB', B.clips.length, 'clips');
