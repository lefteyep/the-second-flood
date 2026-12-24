// Nur zeichnen, was im Bild liegt: Steine, Felsen, Rasen und Ketten der Arena stehen in großen Netzen aus vielen gleichen Stücken. three.js zeichnet ein solches Netz ganz,
// sobald eine Ecke davon im Bild ist. Hier bekommt jedes Netz je Bild nur die Stücke, die die Kamera sieht. Das Bild bleibt gleich, es fehlen nur Dreiecke außerhalb.
// Die Netze selbst bleiben unverändert (Schatten und Heimatkarten lesen sie weiter): getauscht wird nur für die Dauer von R.render().
import * as THREE from 'three';
import { AN } from './schnell.js';

const RAND = .4, ZELLE = 8, VIEL = 240;   // Luft in Metern für Wind und Druckwellen; ab VIEL Stücken wird nach Zellen statt einzeln geprüft
/** Beim Vorwärmen (vorwaermen.js) gilt jedes Stück als sichtbar. Sonst blieben Netze außerhalb des Bildes ungezeichnet, und ihre Shader entstünden erst mitten im Spiel */
export const WARM = { an: false };
const M = new THREE.Matrix4(), K = new THREE.Sphere(), F = new THREE.Frustum(), V = new THREE.Vector3(), P = new Float32Array(24);

function erfasse(o) {
  const m = o.material, a = o.instanceMatrix, n = a?.count | 0; if (!o.isInstancedMesh || n < 3 || o.userData.sicht === false || !m || Array.isArray(m) || m.transparent || a.usage !== THREE.StaticDrawUsage || o.morphTexture || /gl_InstanceID/.test(m.vertexShader || '')) return null;
  for (const q of Object.values(o.geometry.attributes)) if (q.isInstancedBufferAttribute) return null;
  if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere();
  // Kugel je Stück oder je Zelle, im Raum des Netzes
  const topf = new Map(), kugel = [], alt = o.count; o.count = n;
  for (let i = 0; i < n; i++) { o.getMatrixAt(i, M); K.copy(o.geometry.boundingSphere).applyMatrix4(M); const k = n > VIEL ? Math.floor(K.center.x / ZELLE) + ',' + Math.floor(K.center.z / ZELLE) : i; let t = topf.get(k); if (!t) topf.set(k, t = []); t.push(i); kugel.push(K.clone()); }
  o.count = alt; const zellen = [...topf.values()], S = new Float32Array(zellen.length * 4);
  zellen.forEach((z, j) => { const b = new THREE.Box3(); for (const i of z) { const q = kugel[i]; b.expandByPoint(V.copy(q.center).addScalar(q.radius)); b.expandByPoint(V.copy(q.center).addScalar(-q.radius)); } const c = z.length > 1 ? b.getCenter(new THREE.Vector3()) : kugel[z[0]].center; let r = 0; for (const i of z) r = Math.max(r, c.distanceTo(kugel[i].center) + kugel[i].radius); S.set([c.x, c.y, c.z, r + RAND], j * 4); });
  const neu = q => q && new THREE.InstancedBufferAttribute(new Float32Array(q.array.length), q.itemSize).setUsage(THREE.DynamicDrawUsage);
  return { o, a, f: o.instanceColor, stand: a.version, zellen, S, da: new Uint8Array(zellen.length), voll: -1, A: neu(a), C: neu(o.instanceColor), an: false, weg: false, kult: true, vorher: 0, zahl: 0 };
}

/** scene = gezeichnete Szene, welt = Wurzel der Arena. vor(cam) unmittelbar vor R.render, nach() unmittelbar danach */
export function createSicht(scene, welt) {
  let L = null, selbst = false; const stand = { netze: 0, stuecke: 0, gezeichnet: 0 };
  function suche() { L = []; welt.traverse(o => { const e = o.isInstancedMesh && erfasse(o); if (e) L.push(e); }); stand.netze = L.length; }
  const offen = o => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
  function vor(cam) {
    if (!AN.sicht) return; if (!L) suche();
    // Lagen jetzt schon auf den Stand dieses Bildes bringen: three.js tut das erst in render(), sonst fehlte bei schneller Fahrt oder drehender Brücke für ein Bild etwas am Rand. render() lässt es dafür aus
    if (cam.parent === null) cam.updateMatrixWorld(); if (scene.matrixWorldAutoUpdate) { scene.updateMatrixWorld(); scene.matrixWorldAutoUpdate = false; selbst = true; }
    M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); F.setFromProjectionMatrix(M, cam.coordinateSystem, cam.reversedDepth); stand.stuecke = stand.gezeichnet = 0;
    for (const e of L) {
      const o = e.o; e.an = false; if (e.weg || o.castShadow || !offen(o)) continue;
      if (o.instanceMatrix !== e.a || o.instanceColor !== e.f || e.a.version !== e.stand) { e.weg = true; continue; }   // jemand bewegt die Stücke: Finger weg
      const w = o.matrixWorld.elements; if (Math.abs(w[0] * w[0] + w[1] * w[1] + w[2] * w[2] - 1) > .01 || Math.abs(w[4] * w[4] + w[5] * w[5] + w[6] * w[6] - 1) > .01) continue;
      F.planes.forEach((p, i) => { const { x, y, z } = p.normal; P[i * 4] = x * w[0] + y * w[1] + z * w[2]; P[i * 4 + 1] = x * w[4] + y * w[5] + z * w[6]; P[i * 4 + 2] = x * w[8] + y * w[9] + z * w[10]; P[i * 4 + 3] = x * w[12] + y * w[13] + z * w[14] + p.constant; });
      const S = e.S, D = e.da, voll = Math.min(o.count, e.a.count); let neu = voll !== e.voll; e.voll = voll;
      for (let j = 0, s = 0; j < D.length; j++, s += 4) { let k = 1; const x = S[s], y = S[s + 1], z = S[s + 2], r = -S[s + 3]; if (!WARM.an) for (let q = 0; q < 24; q += 4) if (P[q] * x + P[q + 1] * y + P[q + 2] * z + P[q + 3] < r) { k = 0; break; } if (D[j] !== k) { D[j] = k; neu = true; } }
      if (neu) { // sichtbare Stücke nach vorn packen
        const a = e.a.array, A = e.A.array, f = e.f?.array, C = e.C?.array; let n = 0;
        for (let j = 0; j < D.length; j++) if (D[j]) for (const i of e.zellen[j]) { if (i >= voll) continue; const u = i * 16, v = n * 16; for (let q = 0; q < 16; q++) A[v + q] = a[u + q]; if (f) { C[n * 3] = f[i * 3]; C[n * 3 + 1] = f[i * 3 + 1]; C[n * 3 + 2] = f[i * 3 + 2]; } n++; }
        e.zahl = n; if (n) for (const [q, g] of [[e.A, 16], [e.C, 3]]) if (q) { q.clearUpdateRanges(); q.addUpdateRange(0, n * g); q.needsUpdate = true; }
      }
      e.an = true; e.kult = o.frustumCulled; e.vorher = o.count; o.count = e.zahl; if (e.zahl) { o.instanceMatrix = e.A; if (e.C) o.instanceColor = e.C; o.frustumCulled = false; } else o.visible = false; stand.stuecke += voll; stand.gezeichnet += e.zahl;
    }
  }
  function nach() { if (selbst) { selbst = false; scene.matrixWorldAutoUpdate = true; } if (L) for (const e of L) if (e.an) { const o = e.o; e.an = false; o.count = e.vorher; o.instanceMatrix = e.a; o.instanceColor = e.f; o.frustumCulled = e.kult; o.visible = true; } }
  function weg() { if (L) for (const e of L) { const o = e.o, a = o.instanceMatrix, f = o.instanceColor; o.instanceMatrix = e.A; if (e.C) o.instanceColor = e.C; o.dispose(); o.instanceMatrix = a; o.instanceColor = f; } L = []; }   // dispose() gibt die Puffer frei, die gerade am Netz hängen
  return { vor, nach, stand, weg };
}
