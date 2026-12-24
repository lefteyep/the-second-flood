// Bilder auf den Nebenfäden des Browsers entpacken. Ein <img> wird erst beim Hochladen entpackt, auf dem Hauptfaden und eins nach dem anderen;
// createImageBitmap entpackt mehrere zugleich, und das Hochladen kopiert dann nur noch.
import * as THREE from 'three';
import { packbar } from './kompakt.js';

const ART = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' };   // Alpha ist Teammaske, Normalen sind keine Farben: nichts umrechnen
// Entpackte Bilder sind groß (4096 mal 4096 sind 64 MB): nur wenige zugleich im Speicher
let frei = 8, zuletzt = 0; const warten = []; const nimm = () => frei > 0 ? (frei--, Promise.resolve()) : new Promise(r => { warten.push(r); const uhr = () => { const i = warten.indexOf(r); if (i < 0) return; if (performance.now() - zuletzt < 60000) return setTimeout(uhr, 5000); warten.splice(i, 1); frei--; console.warn('Bilder: kein Platz wurde frei, es geht ohne weiter'); r(); }; setTimeout(uhr, 60000); }), gib = () => { zuletzt = performance.now(); const r = warten.shift(); if (r && frei >= 0) r(); else { if (r) warten.unshift(r); frei++; } };
const holen = async url => { const r = await fetch(url, { signal: AbortSignal.timeout?.(60000) }); if (!r.ok) throw new Error('Bild fehlt: ' + url); return r.blob(); };

export async function bitmap(blob, kippen = false) { return createImageBitmap(blob, kippen ? { ...ART, imageOrientation: 'flipY' } : ART); }
/** THREE.Texture aus einer Datei. Wird das Bild danach gepackt, dreht es erst der Packer um (userData.kopf), sonst steht es schon richtig */
export async function ladeTextur(R, url) {
  let blob; try { blob = await holen(url); } catch (e) { return ersatz(url, e); } await nimm(); let offen = true; const fertig = () => { if (offen) { offen = false; gib(); } };
  try {
    let b = await bitmap(blob), kopf = packbar(R, b.width, b.height); if (!kopf) { b.close(); b = await bitmap(blob, true); }
    const t = new THREE.Texture(b); t.flipY = false; t.userData = { kopf, frei: fertig }; t.needsUpdate = true; if (!kopf) fertig(); return t;
  } catch (e) { fertig(); return new THREE.TextureLoader().loadAsync(url).catch(e => ersatz(url, e)); }   // sehr alte Browser
}
/** Ein Bild, das nicht kommt, darf den Start nicht aufhalten: ein ruhiges Grau, bei Normalen eine glatte Fläche */
function ersatz(url, e) { console.warn('Bild ersetzt:', url, e?.message); const t = new THREE.DataTexture(new Uint8Array(/_n\.webp/.test(url) ? [128, 128, 255, 255] : [128, 128, 128, 255]), 1, 1); t.needsUpdate = true; return t; }
/** füllt eine vorhandene Textur; flipY wird schon beim Entpacken erledigt */
export async function bildIn(t, url) {
  try { t.image = await bitmap(await holen(url), t.flipY); t.flipY = false; } catch (e) { const im = new Image(); im.src = url; await im.decode(); t.image = im; } t.needsUpdate = true;
}
