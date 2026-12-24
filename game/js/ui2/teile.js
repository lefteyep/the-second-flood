// Bausteine der neuen Oberfläche: Pfade, Bilder, Größe.
import { h, img, bildUrl } from '../ui/dom.js';
import { settings } from '../ui/settings.js';
import { raceOf } from './texte.js';
export const A = new URL('../../assets/ui2/', import.meta.url).href;
export const ALT = new URL('../../assets/ui/', import.meta.url).href;
export const crest = (data, r) => `${A}symbole/WAPPEN_${raceOf(data, r).crest}.webp`;
export const faceUrl = id => bildUrl(`art/portrait_${id}.webp`); // dieselben gemalten Köpfe wie in der Heldenwahl
export const face = (id, big, c = '') => img(faceUrl(id, big), c, `${A}teile/helm.webp`);
/** FW_GLEICH: Zeichen, die im fertigen Bau nur einmal liegen (tools/dichter.mjs) */
export const icon = n => `${globalThis.FW_GLEICH?.includes(n) ? ALT + 'icons' : A + 'symbole'}/${n}.webp`;
export const skillIcon = (hero, k) => img(icon(hero + '_' + k), '', `${A}teile/platz_matt.webp`);
/** Größe: 1rem = 10 Punkte der Vorlage (1920 x 1080). Kleine Fenster schrumpfen weniger als das Bild, damit Zahlen lesbar bleiben. */
export function fit() {
  const w = innerWidth, H = innerHeight, narrow = w / 1270 < .8 || w / H < 1.25, room = narrow ? Math.min(w / 890, H / 700) : Math.min(w / 1310, H / 720);
  const s = Math.max(.6, Math.min(room, Math.max(Math.min(w / 1920, H / 1080), Math.min(.82, room)) * (settings.uiSize || 1)));
  document.documentElement.style.fontSize = (10 * s).toFixed(3) + 'px'; document.documentElement.classList.toggle('schmal', narrow);
}
export const link = (text, onclick, c = '') => h('button.link' + (c ? '.' + c : ''), { type: 'button', onclick }, text);
/** Kreisbogen im Runenring: Mitte 92/92, 0 Grad oben, im Uhrzeigersinn */
const pol = (r, a) => (92 + r * Math.sin(a * Math.PI / 180)).toFixed(2) + ' ' + (92 - r * Math.cos(a * Math.PI / 180)).toFixed(2);
export const arc = (r0, r1, a, b) => { const g = b - a > 180 ? 1 : 0; return `M${pol(r1, a)}A${r1} ${r1} 0 ${g} 1 ${pol(r1, b)}L${pol(r0, b)}A${r0} ${r0} 0 ${g} 0 ${pol(r0, a)}Z`; };
const NS = 'http://www.w3.org/2000/svg';
export function s(tag, at = {}, ...kids) { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); e.append(...kids); return e; }
