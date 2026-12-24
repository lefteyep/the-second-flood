// GLTF-Lader für die veröffentlichte Seite: Bilder nicht über fetch(blob:), das die Sicherheitsregeln dort sperren können,
// sondern direkt aus den Daten entpackt, auf Nebenfäden (bilder.js). Geht das nicht, über <img>.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { bitmap } from './bilder.js';
import { entpackt, luft } from './luft.js';
// Netzteile nacheinander entpacken und dazwischen Luft lassen: three stößt sonst alle einer Figur in einem Zug an
let kette = Promise.resolve();
const PACKER = { supported: MeshoptDecoder.supported, ready: MeshoptDecoder.ready, decodeGltfBufferAsync: (n, groesse, quelle, modus, filter) => { const p = kette.then(luft).then(() => { const z = new Uint8Array(n * groesse); MeshoptDecoder.decodeGltfBuffer(z, n, groesse, quelle, modus, filter); return z; }); kette = p.catch(() => {}); return p; } };
export function gltfLoader() {
  const l = new GLTFLoader(); l.setMeshoptDecoder(PACKER);
  // In der veröffentlichten Fassung sind die Figuren zusätzlich mit gzip gepackt (tools/schlank.mjs)
  l.loadAsync = async url => { const r = await fetch(url); if (!r.ok) throw new Error(url + ': ' + r.status); return l.parseAsync(await entpackt(r), url.slice(0, url.lastIndexOf('/') + 1)); };
  l.register(parser => {
    parser.textureLoader = new THREE.TextureLoader(parser.options.manager); const alt = parser.loadImageSource.bind(parser), quellen = new Map();
    parser.loadImageSource = (i, lader) => {
      const d = parser.json.images[i]; if (d.bufferView === undefined || lader !== parser.textureLoader) return alt(i, lader);
      if (quellen.has(i)) return quellen.get(i).then(t => { t.source.geteilt = true; return t.clone(); });   // ein Bild, zwei Texturen: keine darf es allein schließen
      const p = parser.getDependency('bufferView', d.bufferView).then(b => bitmap(new Blob([b], { type: d.mimeType }))).then(b => { const t = new THREE.Texture(b); t.needsUpdate = true; t.userData.mimeType = d.mimeType; return t; }).catch(() => alt(i, lader));
      quellen.set(i, p); return p;
    };
    return { name: 'bilder_ohne_fetch' };
  });
  return l;
}
