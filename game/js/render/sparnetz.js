// Netze sparsam ablegen: gleiche Punkte, gleiche Dreiecke, kleinere Zahlen. Spart Speicher auf der Grafikkarte, und sie liest je Ecke ein Drittel weniger.
// Alle Zahlen bleiben "normalized": ganze Zahlen ließen ANGLE unter Windows den Shader ein zweites Mal bauen (siehe gelenke() in schattennetz.js).
// itemSize bleibt 3, nur der Schritt ist 4: So sehen Shader und three.js dieselben Attribute wie vorher.
import * as THREE from 'three';
import { amStueck } from './luft.js';

/** ?vollenetze: alles wie früher, nur zum Vergleichen */
export const SPARNETZ = !/[?&]vollenetze\b/.test(globalThis.location?.search || '');
/** Figuren: Ort in Bruchteilen von MASS Metern (Schritt 0,24 mm), der Shader rechnet zurück. Ein Wert für alle, damit volle Modelle und Kampfmodelle denselben Stoff tragen können. Die größte Figur (Zeltochse) reicht 6,5 m weit */
export const MASS = SPARNETZ ? 8 : 1;
const NEU = new WeakMap(), STUECK = 12000;

function* packe(a, Feld, voll, n, mal = 1) {      // n Werte je Ecke, gerundet, im Schritt 4
  const d = new Feld(a.count * 4), unten = Feld === Uint8Array || Feld === Uint16Array ? 0 : -voll; let raus = 0;
  for (let i = 0; i < a.count; i++) { if (!(i % STUECK)) yield; for (let c = 0; c < n; c++) { const v = Math.round(a.getComponent(i, c) * mal * voll); d[i * 4 + c] = v > voll ? (raus++, voll) : v < unten ? (raus++, unten) : v; } }
  const b = new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(d, 4), n, 0, true); b.raus = raus; return b;
}
/** Gewichte: Höchstens drei Gelenke je Ecke, also genügen zwei Zahlen in 16 Bit, die dritte ist der Rest auf 1. So bleiben sie genau und brauchen halb so viel (8 Bit je Gewicht verschob Haare und Fell sichtbar).
 *  Fehlende Werte füllt WebGL mit (0, 1) auf: w = 1 sagt dem Shader, dass z auszurechnen ist. Benutzt eine Ecke vier Gelenke, bleibt das Netz, wie es ist */
function* gewichte(a) {
  const d = new Uint16Array(a.count * 2);
  for (let i = 0; i < a.count; i++) { if (!(i % STUECK)) yield; if (a.getComponent(i, 3) > 0) return null; d[i * 2] = Math.round(a.getComponent(i, 0) * 65535); d[i * 2 + 1] = Math.round(a.getComponent(i, 1) * 65535); }
  return new THREE.BufferAttribute(d, 2, true);
}
/** Gewicht c der Ecke i, in beiden Formen lesbar */
export const gewicht = (a, i, c) => a.itemSize === 4 ? a.getComponent(i, c) : c < 2 ? a.getComponent(i, c) : c === 2 ? Math.max(0, 1 - a.getComponent(i, 0) - a.getComponent(i, 1)) : 0;
const klein = a => (a.isInterleavedBufferAttribute ? a.data.array : a.array).BYTES_PER_ELEMENT;
/** Netz einer Figur. Attribute, die sich mehrere Stufen teilen, bleiben geteilt */
export function* figurKlein(geo) {
  if (!SPARNETZ || geo.userData.fwKlein) return; geo.userData.fwKlein = true; const A = geo.attributes;
  for (const [k, f] of [['position', a => packe(a, Int16Array, 32767, 3, 1 / MASS)], ['normal', a => klein(a) > 1 ? packe(a, Int8Array, 127, 3) : null], ['skinWeight', a => klein(a) > 1 ? gewichte(a) : null]]) {
    const a = A[k]; if (!a) continue; let n = NEU.get(a); if (!n) { const g = f(a); if (!g) continue; n = yield* g; if (!n) { NEU.set(a, a); continue; } if (n.raus) console.warn('Figur größer als ' + MASS + ' m, ' + n.raus + ' Werte beschnitten'); NEU.set(a, n); NEU.set(n, n); } geo.setAttribute(k, n);
  }
}
export const figurKleinSofort = geo => amStueck(figurKlein(geo));
/** Feste Bauten: Normale in 8, Bildort und Farbe in 16 Bit, wo die Werte zwischen 0 und 1 liegen. Der Ort bleibt genau */
export function* bauKlein(geo) {
  if (!SPARNETZ) return; const A = geo.attributes; if (A.normal && klein(A.normal) > 2) geo.setAttribute('normal', yield* packe(A.normal, Int8Array, 127, 3));
  if (A.uv && klein(A.uv) > 2) { const d = new Uint16Array(A.uv.count * 2); let gut = true; for (let i = 0; i < d.length && gut; i++) { if (!(i % STUECK)) yield; const v = A.uv.getComponent(i >> 1, i & 1); gut = v >= 0 && v <= 1; d[i] = Math.round(v * 65535); } if (gut) geo.setAttribute('uv', new THREE.BufferAttribute(d, 2, true)); }
  if (A.color && klein(A.color) > 2 && A.color.itemSize === 3) { const n = yield* packe(A.color, Uint16Array, 65535, 3); if (!n.raus) geo.setAttribute('color', n); }
}
/** Festes Netz ohne eigenen Shader: Ort in 16 Bit um die Mitte, das Objekt trägt Ort und Größe. P = Float32Array. Liefert { attribut, mitte, mass }; mass ist in allen Richtungen gleich, damit Umkugeln stimmen */
export function* ortKlein(P) {
  const a = [Infinity, Infinity, Infinity], b = [-Infinity, -Infinity, -Infinity]; for (let i = 0; i < P.length; i++) { if (!(i % 60000)) yield; const c = i % 3, v = P[i]; if (v < a[c]) a[c] = v; if (v > b[c]) b[c] = v; }
  const m = a.map((x, c) => (x + b[c]) / 2), mass = Math.max(1e-3, ...a.map((x, c) => (b[c] - x) / 2)), n = P.length / 3, d = new Int16Array(n * 4), k = 32767 / mass;
  for (let i = 0; i < n; i++) { if (!(i % STUECK)) yield; for (let c = 0; c < 3; c++) d[i * 4 + c] = Math.round((P[i * 3 + c] - m[c]) * k); }
  return { attribut: new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(d, 4), 3, 0, true), mitte: m, mass };
}
/** Voller Ort (Float32, Schritt 12 Bytes oder mehr) aus einer Datei in denselben Bruchteilen wie figurKlein */
export function ortBytes(roh, schritt) { const v = new Float32Array(roh.buffer, roh.byteOffset, roh.byteLength / 4), s = schritt / 4, n = v.length / s | 0, d = new Int16Array(n * 4), k = 32767 / MASS; for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) d[i * 4 + c] = Math.round(v[i * s + c] * k); return new Uint8Array(d.buffer); }
/** Bauteile, deren Datei schon kleine Zahlen enthält: so übernehmen, wie sie sind (Ort Int16, Normale Int8, Bildort Uint16), nur im Schritt 4. Verlustfrei */
export function vierer(g, p, n, uv) {
  for (const [k, a] of [['position', p], ['normal', n]]) { const m = a.length / 3, d = new a.constructor(m * 4); for (let i = 0; i < m; i++) for (let c = 0; c < 3; c++) d[i * 4 + c] = a[i * 3 + c]; g.setAttribute(k, new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(d, 4), 3, 0, true)); }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2, true));
}
