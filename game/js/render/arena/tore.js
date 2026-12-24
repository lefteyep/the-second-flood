// Flächen, die Tore und Türen der Kasernen von innen schließen: sonst sieht man durch Spalten am Bogen und zwischen Brettern den Himmel
// Je Bauteil: [x0, x1, y0, y1, z, Bildpunkt x, y im Feld „dunkel" des Kasernenbilds (2048), nur mit Nahsicht]. Vorn = +z
// Prüfen: python3 tools/loch.py <Bild.png> malt jede Kaserne von vorn, Durchblicke sind rosa
import * as THREE from 'three';
export const TORE = {
  "SC_1_Stein": [-2.5, 2.6, 0, 3.0, 1.75, 1824, 1760], "SC_2_Stein": [-2.5, 2.5, 0, 3.0, 1.75, 1824, 1760],
  "NS_1_Haus": [-2.5, 2.5, -0.3, 1.2, -3.76, 384, 1600], "NS_2_Haus": [-2.5, 2.5, -0.3, 1.2, -3.76, 384, 1600], "NS_3_Haus": [-2.5, 2.5, -0.3, 1.2, -3.76, 384, 1600],
  "TS_1_Wand": [-2.2, -0.1, -0.05, 2.7, 5.45, 896, 1280, 1], "TS_2_Wand": [-2.2, -0.1, -0.05, 2.7, 5.45, 896, 1280, 1], "TS_3_Wand": [-2.2, -0.1, -0.05, 2.7, 5.45, 896, 1280, 1],
  "DF_1_Wand": [-1.3, 1.3, -0.05, 3.75, 3.87, 1632, 1120], "DF_2_Wand": [-1.3, 1.3, -0.05, 3.75, 3.87, 1632, 1120], "DF_3_Wand": [-1.3, 1.3, -0.05, 3.75, 3.87, 1632, 1120]
};
/** Bekommt dieses Bauteil eine Torfläche? */
export const hatTor = name => name in TORE;
/** hängt die Fläche an die fertige Geometrie des Bauteils an */
export function torDicht(name, g, nah = true) {
  const T = TORE[name]; if (!T || (T[7] && !nah)) return g;
  const [x0, x1, y0, y1, z, u, v] = T, n = g.attributes.position.count;
  const an = (k, w) => { const a = g.attributes[k]; if (!a) return; const d = new a.array.constructor(a.array.length + w.length); d.set(a.array); d.set(w, a.array.length); g.setAttribute(k, new THREE.BufferAttribute(d, a.itemSize, a.normalized)); };
  an('position', [x0, y0, z, x1, y0, z, x1, y1, z, x0, y1, z]); an('normal', [0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1]); const p = [u / 2048, 1 - v / 2048]; an('uv', [...p, ...p, ...p, ...p]);
  if (g.attributes.color) an('color', Array(12).fill(g.attributes.color.normalized ? 255 : 1));
  const i = g.index.array, d = new (n + 4 > 65535 ? Uint32Array : i.constructor)(i.length + 6); d.set(i); d.set([n, n + 1, n + 2, n, n + 2, n + 3], i.length); g.setIndex(new THREE.BufferAttribute(d, 1)); return g;
}
