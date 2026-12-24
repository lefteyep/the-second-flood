// Bilder auf den Nebenfäden des Browsers entpacken. Ein <img> wird erst beim Hochladen entpackt, auf dem Hauptfaden und eins nach dem anderen;
// createImageBitmap entpackt mehrere zugleich, und das Hochladen kopiert dann nur noch.
import * as THREE from 'three';
import { packbar } from './kompakt.js';

const ART = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' };   // Alpha ist Teammaske, Normalen sind keine Farben: nichts umrechnen
// Entpackte Bilder sind groß (4096 mal 4096 sind 64 MB): nur wenige zugleich im Speicher
let frei = 8; const warten = []; const nimm = () => frei > 0 ? (frei--, Promise.resolve()) : new Promise(r => warten.push(r)), gib = () => { const r = warten.shift(); if (r) r(); else frei++; };
const holen = async url => { const r = await fetch(url); if (!r.ok) throw new Error('Bild fehlt: ' + url); return r.blob(); };

export async function bitmap(blob, kippen = false) { return createImageBitmap(blob, kippen ? { ...ART, imageOrientation: 'flipY' } : ART); }
/** THREE.Texture aus einer Datei. Wird das Bild danach gepackt, dreht es erst der Packer um (userData.kopf), sonst steht es schon richtig */
export async function ladeTextur(R, url) {
  const blob = await holen(url); await nimm(); let offen = true; const fertig = () => { if (offen) { offen = false; gib(); } };
  try {
    let b = await bitmap(blob), kopf = packbar(R, b.width, b.height); if (!kopf) { b.close(); b = await bitmap(blob, true); }
    const t = new THREE.Texture(b); t.flipY = false; t.userData = { kopf, frei: fertig }; t.needsUpdate = true; if (!kopf) fertig(); return t;
  } catch (e) { fertig(); return new THREE.TextureLoader().loadAsync(url); }   // sehr alte Browser
}
/** füllt eine vorhandene Textur; flipY wird schon beim Entpacken erledigt */
export async function bildIn(t, url) {
  try { t.image = await bitmap(await holen(url), t.flipY); t.flipY = false; } catch (e) { const im = new Image(); im.src = url; await im.decode(); t.image = im; } t.needsUpdate = true;
}
