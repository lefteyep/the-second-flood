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
// GLTFLoader gleicht gleich nach dem Entpacken die Gelenkgewichte jedes Netzes ab, Punkt für Punkt über Vector4 und am Stück: bei einem Helden 45 bis 60 ms, mitten in der Partie.
// Dasselbe direkt in den Bytes, mit gleichem Ergebnis. Gewichte, die schon aufgehen (fast alle), kosten nur eine Summe
const langsam = THREE.SkinnedMesh.prototype.normalizeSkinWeights;
THREE.SkinnedMesh.prototype.normalizeSkinWeights = function () {
  const w = this.geometry.attributes.skinWeight, d = w?.isInterleavedBufferAttribute ? w.data : w, a = d?.array, voll = a instanceof Uint8Array ? 255 : a instanceof Uint16Array ? 65535 : 0;
  if (!voll || !w.normalized || w.itemSize !== 4) return langsam.call(this);
  const s = w.isInterleavedBufferAttribute ? d.stride : 4;
  for (let i = 0, o = w.isInterleavedBufferAttribute ? w.offset : 0; i < w.count; i++, o += s) {
    if (a[o] + a[o + 1] + a[o + 2] + a[o + 3] === voll) continue;
    const x = a[o] / voll, y = a[o + 1] / voll, z = a[o + 2] / voll, u = a[o + 3] / voll, k = 1 / (x + y + z + u);
    if (k === Infinity) { a[o] = voll; a[o + 1] = a[o + 2] = a[o + 3] = 0; } else { a[o] = Math.round(x * k * voll); a[o + 1] = Math.round(y * k * voll); a[o + 2] = Math.round(z * k * voll); a[o + 3] = Math.round(u * k * voll); }
  }
};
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
