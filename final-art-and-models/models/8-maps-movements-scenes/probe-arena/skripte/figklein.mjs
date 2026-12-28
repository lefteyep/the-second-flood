import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { prune, dequantize } from '@gltf-transform/functions'; import { MeshoptDecoder } from 'meshoptimizer'; import fs from 'fs';
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const d = await io.read(process.argv[2]), r = d.getRoot();
for (const n of r.listNodes()) if (/^LOD[02]$/.test(n.getName())) n.dispose(); for (const m of r.listMeshes()) if (m.getName() !== 'LOD1') m.dispose();
for (const a of r.listAnimations()) if (!/^(ready\d?|attack\d?|block1|hit1)$/.test(a.getName())) { a.listChannels().forEach(c => c.dispose()); a.listSamplers().forEach(c => c.dispose()); a.dispose(); }
for (const m of r.listMaterials()) { m.setEmissiveTexture(null).setEmissiveFactor([0, 0, 0]); }
for (const e of r.listExtensionsUsed()) if (e.extensionName === 'EXT_meshopt_compression') e.dispose();
await d.transform(prune({ keepExtras: true })); const b = await io.writeBinary(d); fs.writeFileSync('/tmp/fig.glb', b); fs.writeFileSync('/root/w/site/a/figur2.json', JSON.stringify([Buffer.from(b).toString('base64')])); console.log(b.length, r.listAnimations().map(a => a.getName()).join(), r.listExtensionsUsed().map(e => e.extensionName));
