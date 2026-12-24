// Netz nur für die Schattenkarte: gleiche Dreiecke, aber Punkte, die sich nur in Normale oder Bildkoordinate unterscheiden, zusammengelegt.
// Der Schatten bleibt genau gleich, die Grafikkarte bewegt etwa ein Drittel bis die Hälfte weniger Punkte.
import * as THREE from 'three';
import { amStueck } from './luft.js';

const raw = a => a.isInterleavedBufferAttribute ? { v: a.data.array, s: a.data.stride, o: a.offset, n: a.itemSize, a } : { v: a.array, s: a.itemSize, o: 0, n: a.itemSize, a };

export const schattenNetz = geo => amStueck(schattenNetzTeile(geo));
/** dasselbe in Stücken, siehe luft.js */
export function* schattenNetzTeile(geo) {
  const src = ['position', 'skinIndex', 'skinWeight'].map(k => geo.attributes[k] && raw(geo.attributes[k])); if (!geo.index || src.includes(undefined)) return geo;
  const ix = geo.index.array, count = geo.attributes.position.count, neu = new Int32Array(count).fill(-1), first = [], out = new Uint32Array(ix.length);
  let size = 1024; while (size < ix.length) size *= 2; const table = new Int32Array(size).fill(-1), f = new Float32Array(1), bits = new Int32Array(f.buffer);
  const same = (a, b) => { for (const q of src) for (let c = 0; c < q.n; c++) if (q.v[a * q.s + q.o + c] !== q.v[b * q.s + q.o + c]) return false; return true; };
  for (let i = 0; i < ix.length; i++) { const p = ix[i]; if (!(i % 24000)) yield;
    if (neu[p] < 0) { let h = 0; for (const q of src) for (let c = 0; c < q.n; c++) { f[0] = q.v[p * q.s + q.o + c]; h = Math.imul(h ^ bits[0], 0x9e3779b1); h ^= h >>> 15; }
      let k = h & (size - 1); while (table[k] >= 0 && !same(first[table[k]], p)) k = (k + 1) & (size - 1);
      if (table[k] < 0) { table[k] = first.length; first.push(p); } neu[p] = table[k]; }
    out[i] = neu[p]; }
  const g = new THREE.BufferGeometry(), n = first.length;
  for (const [j, name] of ['position', 'skinIndex', 'skinWeight'].entries()) { yield; const q = src[j], d = new q.v.constructor(n * 4 * (q.v.BYTES_PER_ELEMENT < 4) || n * q.n), w = d.length / n; for (let i = 0; i < n; i++) for (let c = 0; c < q.n; c++) d[i * w + c] = q.v[first[i] * q.s + q.o + c];
    if (w === q.n) g.setAttribute(name, new THREE.BufferAttribute(d, q.n, q.a.normalized)); else g.setAttribute(name, new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(d, w), q.n, 0, q.a.normalized)); }
  g.setIndex(new THREE.BufferAttribute(n < 65535 ? Uint16Array.from(out) : out, 1)); return g;
}
const NUMMERN = new WeakMap();
/** ?ohnegelenke: wie früher als ganze Zahlen, nur zum Vergleichen */
export const GELENKE = !/[?&]ohnegelenke/.test(globalThis.location?.search || '');
/** Gelenknummern als Bruchteile von 255 (der Shader rechnet zurück). Ganze Zahlen kennt der Shaderbau unter Windows (ANGLE, Direct3D) nicht als Regelfall:
 *  er übersetzt den Shader dafür ein zweites Mal, und zwar erst beim ersten Zeichnen und am Stück. So stockte das Spiel, wenn eine Figur mit neuer Shaderfassung auftrat */
export function gelenke(a) {
  if (!GELENKE || !a || a.normalized) return a; let n = NUMMERN.get(a); if (n) return n;
  if (a.isGLBufferAttribute) { if (a.type !== 5121) throw new Error('Gelenknummern: nur Uint8 erwartet, nicht ' + a.type); n = Object.assign(new THREE.GLBufferAttribute(a.buffer, a.type, a.itemSize, a.elementSize, a.count, true), { name: a.name }); }      // volle Modelle der Szenen, liegen schon auf der Karte
  else if (a.isInterleavedBufferAttribute && a.data.array instanceof Uint8Array) n = new THREE.InterleavedBufferAttribute(a.data, a.itemSize, a.offset, true);
  else if (!a.isInterleavedBufferAttribute && a.array instanceof Uint8Array) n = new THREE.BufferAttribute(a.array, a.itemSize, true);
  else { const l = a.count * a.itemSize, d = new Float32Array(l); let m = 0; for (let i = 0; i < l; i++) { const v = a.getComponent(Math.floor(i / a.itemSize), i % a.itemSize); d[i] = v / 255; m = Math.max(m, v); } n = m < 256 ? new THREE.BufferAttribute(Uint8Array.from(d, v => Math.round(v * 255)), a.itemSize, true) : new THREE.BufferAttribute(d, a.itemSize); }
  NUMMERN.set(a, n); return n;
}
/** 16-Bit-Nummern, wo sie reichen: halber Speicher für alle Stufen, die nur die ersten 65.534 Punkte benutzen */
export function kurz(geo) { const a = geo.index?.array; if (!(a instanceof Uint32Array)) return; let m = 0; for (let i = 0; i < a.length; i++) if (a[i] > m) m = a[i]; if (m < 65535) geo.setIndex(new THREE.BufferAttribute(Uint16Array.from(a), 1)); }
