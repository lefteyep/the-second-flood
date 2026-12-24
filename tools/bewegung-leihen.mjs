// node tools/bewegung-leihen.mjs <figur.glb> <geber.glb> <ziel.glb>: überträgt die Bewegungen einer fertigen Menschenfigur auf eine andere mit demselben Gelenkplan (b0 bis b24 gleich belegt, alle Gelenke liegen nebeneinander).
// Behelf, solange eine Figur nur steht. Danach die Datei durch die echte Lieferung ersetzen.
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer'; import * as THREE from 'three';
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]); const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const [ziel, geber, nach] = process.argv.slice(2), A = await io.read(ziel), B = await io.read(geber), V = THREE.Vector3, Q = THREE.Quaternion;
// Eltern im Sinn des Körpers; [Eltern, Vorbild, Anteil] für Gelenke, die nur die Zielfigur hat
const ELTERN = [-1, 0, 1, 2, 24, 4, 3, 6, 1, 1, 3, 10, 11, 12, 1, 14, 15, 3, 17, 18, 19, 1, 21, 22, 3], ZEIGT = { 1: 2, 2: 3, 3: 24, 24: 4, 10: 11, 11: 12, 12: 13, 14: 15, 15: 16, 17: 18, 18: 19, 19: 20, 21: 22, 22: 23 }, EXTRA = { 25: [3, 10, .55], 26: [3, 17, .55], 27: [1, 14, .45], 28: [1, 21, .45], 29: [1, 1, 1], 30: [1, 1, 1], 31: [4, 4, 1] }, REIHE = [0, 1, 2, 3, 24, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 25, 26, 27, 28, 29, 30, 31];
const gel = D => { const J = D.getRoot().listSkins()[0].listJoints(); return J.map(j => ({ j, p: new V(...j.getTranslation()), q: new Q(...j.getRotation()) })); }, a = gel(A), b = gel(B), maß = a[1].p.y / b[1].p.y;
const K = a.map((x, i) => { const c = ZEIGT[i]; if (!c) return new Q(); return new Q().setFromUnitVectors(a[c].p.clone().sub(x.p).normalize(), b[c].p.clone().sub(b[i].p).normalize()); });      // dreht die Ruhehaltung der Zielfigur in die des Gebers
for (const i of [4, 5, 13, 16, 20, 23]) K[i] = i === 13 ? K[12].clone() : i === 20 ? K[19].clone() : new Q();
const puffer = A.getRoot().listBuffers()[0], neu = []; for (const x of A.getRoot().listAnimations()) x.dispose();
for (const an of B.getRoot().listAnimations()) {
  const kan = new Map(); let D = 0; for (const c of an.listChannels()) { const i = b.findIndex(x => x.j === c.getTargetNode()); if (i < 0) continue; const s = c.getSampler(), T = s.getInput().getArray(), o = s.getOutput(), W = []; for (let k = 0; k < o.getCount(); k++) W.push(...o.getElement(k, [])); D = Math.max(D, T.at(-1)); const rot = c.getTargetPath() === 'rotation'; if (!rot && c.getTargetPath() !== 'translation') continue; kan.set(i + (rot ? 'q' : 'p'), rot ? new THREE.QuaternionLinearInterpolant(T, W, 4) : new THREE.LinearInterpolant(T, W, 3)); }
  const N = Math.max(1, Math.round(D * 30)), P = a.map(() => []), R = a.map(() => []);
  for (let f = 0; f <= N; f++) {
    const t = D * f / N, bq = b.map((x, i) => { const k = kan.get(i + 'q'); return (k ? new Q().fromArray(k.evaluate(t)) : x.q.clone()).multiply(x.q.clone().invert()); }), bp = b.map((x, i) => { const k = kan.get(i + 'p'); return k ? new V().fromArray(k.evaluate(t)) : x.p.clone(); }), d = [], p = [];
    for (const i of REIHE) { if (!a[i]) continue; const X = EXTRA[i], e = X ? X[0] : ELTERN[i];
      if (X) d[i] = d[e].clone().slerp(d[X[1]], X[2]); else d[i] = bq[i].clone().multiply(K[i]);
      if (e < 0) p[i] = bp[i].clone().multiplyScalar(maß); else if (i === 1) p[i] = a[1].p.clone().add(bp[1].clone().sub(b[1].p).multiplyScalar(maß)); else p[i] = a[i].p.clone().sub(a[e].p).applyQuaternion(d[e]).add(p[e]);
      const q = d[i].clone().multiply(a[i].q), v = R[i]; if (v.length && v.at(-4) * q.x + v.at(-3) * q.y + v.at(-2) * q.z + v.at(-1) * q.w < 0) q.set(-q.x, -q.y, -q.z, -q.w); v.push(q.x, q.y, q.z, q.w); P[i].push(p[i].x, p[i].y, p[i].z); }
  }
  const zeit = A.createAccessor().setType('SCALAR').setArray(Float32Array.from({ length: N + 1 }, (_, f) => D * f / N)).setBuffer(puffer), z = A.createAnimation(an.getName());
  a.forEach((x, i) => { for (const [pfad, W, typ] of [['rotation', R[i], 'VEC4'], ['translation', P[i], 'VEC3']]) { const s = A.createAnimationSampler().setInput(zeit).setOutput(A.createAccessor().setType(typ).setArray(new Float32Array(W)).setBuffer(puffer)); z.addSampler(s).addChannel(A.createAnimationChannel().setTargetNode(x.j).setTargetPath(pfad).setSampler(s)); } }); neu.push(an.getName());
}
await io.write(nach, A); console.log(nach.split('/').pop(), neu.length, 'Bewegungen:', neu.join(' '));
