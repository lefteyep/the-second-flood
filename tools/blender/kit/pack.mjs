// node tools/blender/kit/pack.mjs FILE.glb   -> same file with EXT_meshopt_compression (lossless; geometry and clips become about a third). Called by the export.
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions'; import { reorder } from '@gltf-transform/functions'; import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer'; import fs from 'node:fs';
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
for (const f of process.argv.slice(2)) {
  const a = fs.statSync(f).size, doc = await io.read(f);
  await doc.transform(reorder({ encoder: MeshoptEncoder, target: 'size' }));
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  const b = await io.writeBinary(doc); fs.writeFileSync(f + '.tmp', b); fs.renameSync(f + '.tmp', f); console.log(`${f}: ${(a / 1024) | 0} -> ${(b.length / 1024) | 0} KB`);
}
