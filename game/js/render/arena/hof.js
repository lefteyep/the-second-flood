// Bausteine für Karten auf offenem Boden: Muster, Körper aus Ringen, Räumen der vorhandenen Arena. Erste Nutzung: hirsch.js.
import * as THREE from 'three';
export const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), glatt = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
/** Körper aus Ringen: ringe = Liste von Punktlisten [x,y,z] gleicher Länge, harte Kanten, vorn und hinten geschlossen */
export function koerper(ringe, umdrehen = false) {
  const p = [], N = ringe[0].length, tri = (a, b, c) => p.push(...(umdrehen ? [a, c, b] : [a, b, c]).flat()), mitte = r => r.reduce((m, q) => m.map((v, i) => v + q[i] / N), [0, 0, 0]);
  for (let i = 0; i < ringe.length - 1; i++) for (let j = 0; j < N; j++) { const a = ringe[i][j], b = ringe[i][(j + 1) % N], c = ringe[i + 1][j], d = ringe[i + 1][(j + 1) % N]; tri(a, b, c); tri(b, d, c); }
  const A = mitte(ringe[0]), Z = mitte(ringe.at(-1)); for (let j = 0; j < N; j++) { tri(A, ringe[0][(j + 1) % N], ringe[0][j]); tri(Z, ringe.at(-1)[j], ringe.at(-1)[(j + 1) % N]); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); return g;
}
/** Liegt der Punkt in einer der vier Ecken der Völker? */
export const ecke = (x, z) => Math.max(0, 50 - Math.abs(x)) + Math.max(0, 50 - Math.abs(z)) < 1;
/** Räumt die vorhandene Arena bis auf die vier Ecken. boden = Stoff, der die Böden der Viertel ersetzt */
export function raeume(a, welt, boden) {
  a.dreh.visible = a.fest.visible = false; const PFLANZE = /^(Tanne|Laubbaum|Busch|Gras|Klippe|Brocken)/, mat = new THREE.Matrix4();
  for (const m of a.welt.children) { if (m === welt || m === a.root) continue; if (m.isInstancedMesh || m.geometry?.parameters?.width === 420) m.visible = false; else if (m.isGroup && (!ecke(m.position.x, m.position.z) || Math.max(Math.abs(m.position.x), Math.abs(m.position.z)) > 79)) m.visible = false; }
  // Rasen und Korn: Zahl und Sichtbarkeit stellt die Arena je Bild neu, darum über die Ebenen ausblenden
  const fertig = new Map(); // die vier Viertel teilen sich ihre Plätze, darum jede Liste nur einmal kürzen
  for (const viertel of a.lands) for (const m of viertel.children) { if (!m.isInstancedMesh) { if (m.name === 'Beiwerk') m.visible = false; if (m.renderOrder === 2) m.material = boden; continue; } if (/^(Rasen|Korn)$/.test(m.name)) { m.layers.disableAll(); continue; } const im = m.instanceMatrix;
    if (!fertig.has(im)) { let n = 0; if (!PFLANZE.test(m.name)) for (let i = 0; i < m.count; i++) { m.getMatrixAt(i, mat); const x = mat.elements[12], z = mat.elements[14]; if (ecke(x, z) && Math.max(Math.abs(x), Math.abs(z)) < 79) m.setMatrixAt(n++, mat); } im.needsUpdate = true; m.count = n; if (n) m.computeBoundingSphere(); fertig.set(im, [n, m.boundingSphere]); }
    const [n, kugel] = fertig.get(im); m.count = n; m.visible = n > 0; m.boundingSphere = kugel; }
  for (const f of a.FEUER) if (!a.lands.includes(f.p) || !ecke(f.l.x, f.l.z)) f.l.y = -60; // Feuer und Funken der verschwundenen Schalen
  const quelle = a.welt.children.find(m => m.isPointLight && m.position.x === 0 && m.position.z === 0); if (quelle) quelle.intensity = 0;
}
