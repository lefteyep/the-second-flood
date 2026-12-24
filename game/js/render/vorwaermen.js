// Vorwärmen: übersetzt alle Shader und lädt alle Bilder und Netze hoch, solange der Ladebildschirm steht.
// Warum so: Eine Grafikkarte baut einen Shader erst beim ersten echten Zeichnen fertig, nicht schon beim Anlegen. Unsichtbares,
// leere Instanznetze und alles außerhalb des Bildes lässt three.js aus. Darum wird hier jedes Netz einmal wirklich gezeichnet,
// in kleinen Gruppen und winziger Auflösung, durch dieselben Durchgänge wie im Spiel (Schatten, Bild, Nachbearbeitung).
import * as THREE from 'three';
import { gepackt } from './kompakt.js';
import { luft } from './luft.js';
import { WARM } from './arena/sicht.js';

const kurz = () => new Promise(r => { let da = false; const ja = () => { if (!da) { da = true; r(); } }; requestAnimationFrame(ja); setTimeout(ja, 40); }); // setTimeout: läuft auch in verdeckten Fenstern weiter
const flink = () => new Promise(r => setTimeout(r, 3));   // zwischen den Gruppen: nicht jedes Mal auf das nächste Bild des Schirms warten
/** wartet, bis die Grafikkarte alles Bisherige erledigt hat, ohne die Seite anzuhalten */
export async function fertig(R, hoechstens = 8000, warte = kurz) {
  const gl = R.getContext(), s = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); if (!s) return kurz(); const t = performance.now();
  do await warte(); while (gl.clientWaitSync(s, 0, 0) === gl.TIMEOUT_EXPIRED && !gl.isContextLost() && performance.now() - t < hoechstens); gl.deleteSync(s);
}
const zeichenbar = o => (o.isMesh || o.isPoints || o.isLine || o.isSprite) && o.geometry && o.material;
const sammle = (scene, schon) => { const l = []; scene.traverse(o => { if (zeichenbar(o) && !schon?.has(o)) l.push(o); }); return l; };

// three.js nimmt für alle Schatten denselben Stoff und wechselt je Netz seine Fassung (Instanzen, Farbe, Bild). Welche Fassungen es gibt, hängt
// dann von der Reihenfolge ab, und eine neue taucht erst mitten im Spiel auf. Eigene Stoffe je Art machen das fest; das Schattenbild bleibt gleich.
const TIEFE = new Map();
function schattenstoff(o) {
  const m = o.material; if (!o.isMesh || !o.castShadow || o.customDepthMaterial || Array.isArray(m) || m.alphaTest > 0 || m.alphaToCoverage || m.displacementMap || o.isSkinnedMesh || o.morphTargetInfluences) return;
  const k = (o.isInstancedMesh ? 1 : 0) + (o.instanceColor ? 2 : 0) + (m.map ? 4 : 0); if (!TIEFE.has(k)) TIEFE.set(k, new THREE.MeshDepthMaterial()); o.customDepthMaterial = TIEFE.get(k);
}

/** Zeichnet die Netze `gruppe` allein, egal ob sie gerade sichtbar, leer oder außerhalb des Bildes sind; danach ist alles wie zuvor */
function einmal(alle, gruppe, zeichne) {
  const masken = new Map(alle.map(o => [o, o.layers.mask])), stand = [], an = new Map();
  for (const o of alle) o.layers.mask = 0;
  try {
    for (const o of gruppe) {
      const g = o.geometry; o.layers.mask = masken.get(o) || 1;
      stand.push([o, 'frustumCulled', o.frustumCulled]); o.frustumCulled = false;
      if (o.isInstancedMesh && !o.count) { stand.push([o, 'count', o.count]); o.count = 1; }
      if (g.isInstancedBufferGeometry && !g.instanceCount) { stand.push([g, 'instanceCount', 0]); g.instanceCount = 1; }
      if (!g.drawRange.count) { stand.push([g.drawRange, 'count', 0]); g.drawRange.count = 3; }
      for (let p = o; p; p = p.parent) if (!p.visible) { an.set(p, 1); p.visible = true; }
    }
    WARM.an = true; zeichne();
  } finally { WARM.an = false; for (let i = stand.length - 1; i >= 0; i--) stand[i][0][stand[i][1]] = stand[i][2]; for (const p of an.keys()) p.visible = false; for (const [o, m] of masken) o.layers.mask = m; }
}

/**
 * scene, camera; zeichne() = ein ganzes Bild in kleiner Auflösung; schon = WeakSet der bereits gewärmten Netze (wird ergänzt)
 * vorher() = Arbeit, die vor dem ersten Zeichnen in kleinen Stücken fertig werden soll; je = höchstens so viele Netze auf einmal
 * weiter() liefert false, wenn das Laden abgebrochen wurde. fortschritt(0..1)
 */
export async function waerme({ renderer: R, scene, camera, zeichne, schon = new WeakSet(), je = 24, weiter = () => true, fortschritt = () => {}, vorher = null }) {
  const alle = sammle(scene), neu = alle.filter(o => !schon.has(o) && o.userData.schicht?.da !== false);   // Netzstufen, die crowd.js erst bei Bedarf hochlädt, bleiben draußen
  if (!neu.length) { await gepackt(); return 0; } neu.forEach(schattenstoff);
  // 1. Alle Shader anstoßen, bevor auf den ersten gewartet wird: der Treiber übersetzt sie nebeneinander statt nacheinander. In kleinen Stücken, damit das Menü davor weiterläuft. Das Ziel zählt mit (ein Bildpuffer, nicht der Schirm)
  const rt = new THREE.WebGLRenderTarget(4, 4), alt = R.getRenderTarget();
  try {
    const m = new Set(); let n = 0; const stueck = { traverse(f) { const t = performance.now(); do f(neu[n++]); while (n < neu.length && performance.now() - t < 5); }, traverseVisible() {} };   // compile() fragt nur nach den Netzen; Lichter und Nebel kommen aus der ganzen Szene
    await luft(); while (n < neu.length && weiter()) { const ziel = R.getRenderTarget(); R.setRenderTarget(rt); try { for (const x of R.compile(stueck, camera, scene)) m.add(x); } finally { R.setRenderTarget(ziel); } await luft(); }
    const t = performance.now(), offen = new Set(m);
    while (offen.size && performance.now() - t < 20000 && weiter()) { for (const x of offen) { const p = R.properties.get(x).currentProgram; if (!p || p.isReady()) offen.delete(x); } fortschritt(.5 * (1 - offen.size / Math.max(1, m.size))); await kurz(); }
  } catch (e) { console.warn('Vorwärmen, Übersetzen:', e); } finally { R.setRenderTarget(alt); rt.dispose(); }
  await gepackt(); if (!weiter()) return 0;   // das Packen lief neben dem Übersetzen weiter; gezeichnet wird erst mit fertigen Bildern
  // Bilder einzeln hochladen und dazwischen Luft lassen: mehrere große in einem Zug halten sonst das Menü an, hinter dem vorgeladen wird
  const bilder = new Set(); for (const o of neu) for (const x of [o.material].flat()) for (const t of [...Object.values(x), ...Object.values(x.uniforms || {}).map(u => u?.value)]) if (t?.isTexture && !t.isRenderTargetTexture && t.version > 0) bilder.add(t);
  // Ein kaputtes Bild darf die Partie nicht aufhalten: Mit version 0 lässt three es aus und nimmt sein leeres Bild, sonst würfe es bei jedem Zeichnen wieder
  let klein = 0; for (const t of bilder) { if (!weiter()) return 0; try { R.initTexture(t); } catch (e) { console.warn('Vorwärmen, Bild fehlt:', t.name || t.uuid, e); t.version = 0; } if (t.image?.width >= 512 || !(++klein % 16)) await new Promise(r => setTimeout(r)); }
  try { await vorher?.(); } catch (e) { console.warn('Vorwärmen, Schattennetze:', e); }
  // 2. Jedes Netz einmal wirklich zeichnen. Gleiche Stoffe nebeneinander, damit je Gruppe wenig Neues dazukommt
  neu.sort((a, b) => ([a.material].flat()[0].id - [b.material].flat()[0].id) || a.id - b.id);
  for (let i = 0, n = Math.min(4, je); i < neu.length && weiter();) {   // klein anfangen: in den ersten Gruppen steckt fast alles Neue
    const g = neu.slice(i, i + n); i += n; try { einmal(alle, g, zeichne); } catch (e) { console.warn('Vorwärmen:', e); } for (const o of g) schon.add(o);
    n = Math.min(je, n * 2);
    fortschritt(.5 + .5 * Math.min(1, i / neu.length)); await fertig(R, 8000, flink);
  }
  return neu.length;
}
