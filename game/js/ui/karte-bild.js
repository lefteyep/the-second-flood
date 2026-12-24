// Bild einer Heimatkarte von oben für die kleine Karte, aufgenommen mit KARTE=<name> node tools/karte.mjs; lädt erst, wenn die Karte gespielt wird
import { bildUrl } from './dom.js';
const bilder = {};
/** zeichnet das Bild von -k bis k um die Mitte; false, solange es fehlt */
export function kartenbild(g, name, k) { const i = bilder[name] ||= Object.assign(new Image(), { src: bildUrl(`karte-${name}.webp`) }); if (!i.complete || !i.naturalWidth) return false; g.drawImage(i, -k, -k, 2 * k, 2 * k); return true; }
