// Shader anstoßen und warten, ohne die Seite anzuhalten. Ein Programm, das gezeichnet wird, bevor der Treiber es fertig hat, hält die Seite fest,
// bis es fertig ist; hinter dem Vorladen steht dann das Menü. Darum: erst alle anstoßen (der Treiber baut sie nebeneinander), dann nachfragen, dann zeichnen.
import * as THREE from 'three';
import { luft } from './luft.js';
const leer = new THREE.Scene(), blick = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), tuch = new THREE.PlaneGeometry(2, 2);
const kurz = () => new Promise(r => setTimeout(r, 8));
/** ein Netz, das nur sagt, wie der Stoff gebraucht wird */
export const flaeche = m => new THREE.Mesh(tuch, m);
/** dasselbe Netz mit anderem Stoff (für scene.overrideMaterial) */
export const verkleidet = (o, m) => Object.create(o, { material: { value: m } });
/** wartet, bis alle Fassungen dieser Stoffe fertig übersetzt sind; false = Zeit um oder abgebrochen */
export async function bereit(R, stoffe, { weiter = () => true, hoechstens = 20000 } = {}) {
  const offen = new Set(), t = performance.now(); for (const m of stoffe) { const p = R.properties.get(m).programs; if (p) for (const x of p.values()) offen.add(x); }
  for (;;) { for (const p of offen) if (p.isReady()) offen.delete(p); if (!offen.size) return true; if (!weiter() || performance.now() - t > hoechstens) return false; await kurz(); }
}
/** netze anstoßen und abwarten. scene = Szene, in der sie gezeichnet werden (ihre Lichter zählen mit); schirm = Ziel ist die Leinwand, sonst ein Bildpuffer */
export async function uebersetzt(R, netze, { scene = leer, camera = blick, schirm = false, weiter = () => true } = {}) {
  const rt = schirm ? null : new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false }), m = new Set();
  try {
    for (const n of netze) { await luft(); if (!weiter()) return false; const alt = R.getRenderTarget(); R.setRenderTarget(rt); try { for (const x of R.compile({ traverse(f) { f(n); }, traverseVisible() {} }, camera, scene)) m.add(x); } finally { R.setRenderTarget(alt); } }
    return await bereit(R, m, { weiter });
  } catch (e) { console.warn('Shader vorab:', e); return false; } finally { rt?.dispose(); }
}
/** f() zeichnet einmal alles, was es braucht. Erst läuft es trocken (nichts wird gezeichnet, nur gemerkt), dann entstehen die Shader, dann läuft es wirklich. f muss zweimal hintereinander gehen */
export async function vorgezeichnet(R, f, { weiter = () => true } = {}) {
  const l = [[], []], echt = R.render; R.render = (s, c) => { const i = R.getRenderTarget() === null ? 1 : 0; s.traverseVisible(o => { if (o.material) l[i].push([o, s, c]); }); };
  try { f(); } catch (e) { console.warn('Shader vorab:', e); } finally { R.render = echt; }
  await Promise.all(l.flatMap((q, i) => [...new Set(q.map(x => x[1]))].map(s => uebersetzt(R, q.filter(x => x[1] === s).map(x => x[0]), { scene: s.isScene ? s : leer, camera: q.find(x => x[1] === s)[2], schirm: i === 1, weiter }))));
  if (weiter()) f();
}
/** Spiegelung aus einer Szene (PMREM). Die Stoffe des Generators entstehen erst beim Rechnen; ein Trockenlauf holt sie vorher heraus. Klappt das nicht, geht es wie immer */
export async function spiegelung(R, scene, sigma) {
  const g = new THREE.PMREMGenerator(R);
  try {
    const l = new Set(), w = g._cubeMapGenerator, echt = w.render; g._setSize(256); const ziel = g._allocateTarget(); g._getSourceTarget(true); w.render = (t, lod, m) => { l.add(m); }; try { g._blur(ziel, sigma); g._applyPMREM(ziel); } finally { w.render = echt; }
    const n = [...l].map(m => new THREE.Mesh(w._boxMesh.geometry, m)); scene.traverse(o => { if (o.isMesh) n.push(o); }); await uebersetzt(R, n); await luft();
  } catch (e) { console.warn('Spiegelung vorab:', e); }
  try { return g.fromScene(scene, sigma); } finally { g.dispose(); }
}
