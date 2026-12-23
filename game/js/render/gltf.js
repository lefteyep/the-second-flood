// GLTF-Lader für die veröffentlichte Seite: Bilder über <img> statt fetch(blob:), das die Sicherheitsregeln dort sperren können.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
export function gltfLoader() {
  const l = new GLTFLoader(); l.setMeshoptDecoder(MeshoptDecoder);
  l.register(parser => { parser.textureLoader = new THREE.TextureLoader(parser.options.manager); return { name: 'bilder_ohne_fetch' }; });
  return l;
}
