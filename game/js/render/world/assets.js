// Lädt Netze (world.bin), Kachelstapel (Textur-Arrays) und Platzierung.
import * as THREE from 'three';
const base = new URL('../../../assets/world/', import.meta.url);
const get = async f => { const r = await fetch(new URL(f, base)); if (!r.ok) throw new Error(f + ' ' + r.status); return r; };
export const json = async f => (await get(f)).json();

const u16planes = (b, o, n, k) => { // k Spalten, je Spalte erst Nieder-, dann Hochbytes als Differenzen
  const out = new Uint16Array(n * k), hi = o + n * k; for (let c = 0; c < k; c++) { let a = 0; for (let i = 0, p = c * n; i < n; i++, p++) { a = (a + b[o + p] + (b[hi + p] << 8)) & 65535; out[i * k + c] = a; } } return out; };
const u8planes = (b, o, n, k, T) => { const out = new T(n * k); for (let c = 0; c < k; c++) { let a = 0; for (let i = 0, p = o + c * n; i < n; i++, p++) { a = (a + b[p]) & 255; out[i * k + c] = a; } } return out; };
/** -> { name: BufferGeometry } mit position, normal, uv, aCol (rgb Faktor, a Umgebungsschatten), aMat (Lage, Glut, Metall, Wind) */
export async function loadMeshes(file) {
  const raw = await new Response((await get(file)).body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), b = new Uint8Array(raw), hl = new DataView(raw).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + hl))), o = 4 + hl, res = {};
  for (const [name, m] of Object.entries(head.meshes)) {
    const n = m.nv, q = u16planes(b, o + m.p, n, 3), pos = new Float32Array(n * 3), uq = u16planes(b, o + m.u, n, 2), uv = new Float32Array(n * 2); for (let i = 0; i < n * 3; i++) pos[i] = m.lo[i % 3] + q[i] / 65535 * m.sz[i % 3]; for (let i = 0; i < n * 2; i++) uv[i] = uq[i] * m.us;
    const ix = n > 65535 ? new Uint32Array(m.ni) : new Uint16Array(m.ni); { let a = 0; const s = o + m.i, k = m.ni; for (let i = 0; i < k; i++) { const d = b[s + i] | b[s + k + i] << 8 | b[s + 2 * k + i] << 16; a += d & 1 ? -(d + 1 >> 1) : d >> 1; ix[i] = a; } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(u8planes(b, o + m.n, n, 4, Int8Array), 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    g.setAttribute('aCol', new THREE.BufferAttribute(u8planes(b, o + m.c, n, 4, Uint8Array), 4, true)); g.setAttribute('aMat', new THREE.BufferAttribute(u8planes(b, o + m.m, n, 4, Uint8Array), 4)); g.setIndex(new THREE.BufferAttribute(ix, 1)); g.computeBoundingSphere(); g.computeBoundingBox(); res[name] = g;
  }
  return res;
}
const bitmap = async f => createImageBitmap(await (await get(f)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
export async function loadTexture(f, { srgb = false, repeat = false, aniso = 4 } = {}) {
  const t = new THREE.Texture(await bitmap(f)); t.flipY = false; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t;
}
/** Streifenbild (layers x 1024 untereinander) -> Array-Textur. planes = 3: drei Graustufen nebeneinander (Normale x, y, Höhe). */
export async function loadArray(f, layers, { planes = 1, size = 1024, srgb = false, aniso = 8 } = {}) {
  const img = await bitmap(f), c = document.createElement('canvas'), w = size * planes; c.width = w; c.height = size; const g = c.getContext('2d', { willReadFrequently: true, alpha: false }), data = new Uint8Array(size * size * 4 * layers); g.imageSmoothingQuality = 'high';
  for (let l = 0; l < layers; l++) {
    g.drawImage(img, 0, l * 1024, 1024 * planes, 1024, 0, 0, w, size); const d = g.getImageData(0, 0, w, size).data, o = l * size * size * 4;
    if (planes === 1) data.set(d, o); else for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) { const p = o + (y * size + x) * 4, s = y * w * 4; data[p] = d[s + x * 4]; data[p + 1] = d[s + (x + size) * 4]; data[p + 2] = d[s + (x + 2 * size) * 4]; data[p + 3] = 255; }
    await new Promise(r => setTimeout(r));
  }
  img.close(); const t = new THREE.DataArrayTexture(data, size, size, layers); t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true;
  t.onUpdate = () => { t.image.data = null; t.onUpdate = null; }; return t;      // Speicher nach dem Hochladen freigeben
}
