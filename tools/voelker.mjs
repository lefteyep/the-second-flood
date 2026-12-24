// node tools/voelker.mjs <quelle.glb> <ziel.glb>: macht aus einer Lieferung der Figuren-Threads eine Spieldatei.
// Packt die Netze (EXT_meshopt_compression, Punkte bleiben unverändert), ergänzt fehlende grobe Stufen (8.000 und 3.000 Dreiecke) und schreibt fehlerMm. Bilder und Bewegungen bleiben, wie sie sind.
import { execFileSync } from 'node:child_process'; import path from 'node:path'; import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { quantize, reorder, simplifyPrimitive, weldPrimitive, prune, dedup, resample } from '@gltf-transform/functions'; import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const [von, nach] = process.argv.slice(2), doc = await io.read(von), W = doc.getRoot(), tri = n => n.getMesh().listPrimitives()[0].getIndices().getCount() / 3;
const stufen = () => W.listNodes().filter(n => /^LOD\d/.test(n.getName()) && n.getMesh()).sort((a, b) => tri(b) - tri(a));
for (const ziel of [8000, 3000]) {
  const S = stufen(), l = S.at(-1); if (tri(l) < ziel * 1.5) continue;
  const p = l.getMesh().listPrimitives()[0].clone(); for (const s of p.listSemantics()) p.setAttribute(s, p.getAttribute(s).clone()); p.setIndices(p.getIndices().clone());
  weldPrimitive(p); simplifyPrimitive(p, { simplifier: MeshoptSimplifier, ratio: ziel / tri(l), error: .05, lockBorder: false });
  const n = doc.createNode('LOD' + S.length).setMesh(doc.createMesh('LOD' + S.length).addPrimitive(p)).setSkin(l.getSkin()).setMatrix(l.getMatrix()); if (tri(n) > tri(l) * .8) { n.getMesh().dispose(); n.dispose(); continue; }
  const eltern = l.getParentNode(); eltern ? eltern.addChild(n) : W.listScenes()[0].addChild(n);
}
await doc.transform(dedup(), resample(), prune({ keepLeaves: true, keepExtras: true }), quantize({ pattern: /^(NORMAL|TANGENT|TEXCOORD_\d|WEIGHTS_\d|JOINTS_\d)$/, quantizeNormal: 10, quantizeTexcoord: 14, quantizeWeight: 8 }), reorder({ encoder: MeshoptEncoder, target: 'size' }));
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER });
await io.write(nach, doc); console.log(execFileSync('node', [path.join(import.meta.dirname, 'fehlermm.mjs'), nach]).toString().trim());
