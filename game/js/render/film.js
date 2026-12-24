// Kamerafahrten: Anflug zu Beginn, Umkreisen am Ende. Eine Fahrt ist eine Reihe von Punkten { t, x, z, d, p, w }:
// Blickpunkt am Boden, Abstand, Neigung und Drehung in Grad (0 = Spielkamera), dazu h = Höhe des Blickpunkts.
const KEYS = ['x', 'z', 'd', 'p', 'w', 'h'];

/** Weiche Kurve durch alle Punkte, am Anfang und Ende steht die Kamera still. */
export function filmAt(path, t, out = {}) {
  const n = path.length; if (t <= path[0].t) return Object.assign(out, path[0]); if (t >= path[n - 1].t) return Object.assign(out, path[n - 1]);
  let i = 0; while (path[i + 1].t < t) i++; const a = path[i], b = path[i + 1], L = b.t - a.t, u = (t - a.t) / L, u2 = u * u, u3 = u2 * u;
  for (const k of KEYS) {
    const va = a[k] ?? 0, vb = b[k] ?? 0, s = j => j <= 0 || j >= n - 1 ? 0 : ((path[j + 1][k] ?? 0) - (path[j - 1][k] ?? 0)) / (path[j + 1].t - path[j - 1].t);
    out[k] = (2 * u3 - 3 * u2 + 1) * va + (u3 - 2 * u2 + u) * L * s(i) + (3 * u2 - 2 * u3) * vb + (u3 - u2) * L * s(i + 1);
  }
  return out;
}

/** Anflug: über die Sonnenuhr in die eigene Ecke, kurz vor dem Helden, dann hoch in die Spielkamera. end = { x, z, d, p } der Spielkamera */
export function introPath(hero, end) {
  const side = hero.x < 0 ? 1 : -1;
  return [
    { t: 0, x: 0, z: 0, d: 44, p: 30, w: side * 55, h: 2 },
    { t: 2.4, x: hero.x * .35, z: hero.z * .35, d: 34, p: 32, w: side * 26, h: 2 },
    { t: 4.3, x: hero.x, z: hero.z, d: 7.6, p: 14, w: side * 14, h: 1.5 },
    { t: 5.8, x: hero.x, z: hero.z, d: 6.4, p: 12, w: side * 4, h: 1.5 },
    { t: 7.2, x: end.x, z: end.z, d: end.d, p: end.p, w: 0, h: 0 },
  ];
}

/** Ende: von der Spielkamera hinunter und langsam um den Punkt herum */
export function endPath(at, from, d = 9) {
  return [
    { t: 0, x: from.x, z: from.z, d: from.d, p: from.p, w: 0, h: 0 },
    { t: 2, x: at.x, z: at.z, d, p: 20, w: 18, h: 1.4 },
    { t: 7, x: at.x, z: at.z, d: d * 1.15, p: 17, w: 62, h: 1.6 },
    { t: 30, x: at.x, z: at.z, d: d * 1.9, p: 26, w: 150, h: 1.6 },
  ];
}

// ---------- Die zweite Flut. Kamera an festem Ort (cx, cy, cz) mit Neigung p (negativ = Blick nach oben) und Drehung w
const D = 20, ort = (t, cx, cy, cz, p, w = 0) => { const a = p * Math.PI / 180, b = w * Math.PI / 180; return { t, x: cx - Math.sin(b) * Math.cos(a) * D, z: cz - Math.cos(b) * Math.cos(a) * D, d: D, p, w, h: cy - Math.sin(a) * D }; };
/** Hoch über der Südseite, Blick nach Norden: erst der Horizont mit der Welle, dann von oben, wie sie über das ganze Feld läuft, zuletzt hinunter zur eigenen Kaserne.
 *  Zeit 0 = die Waffen sinken (s 45), end = Spielkamera, T = Zeit bis alle zurück sind */
export function flutFahrt(end, T) {
  const s = end.x < 0 ? 1 : -1;
  return [ort(0, 12, 34, 84, 20, 4), ort(7, 6, 52, 94, 27, 2), ort(12, 0, 68, 100, 33.5, 0), ort(18, -3, 78, 103, 38, -1), ort(23, -s * 6, 76, 100, 39, -s * 3), ort(29, -s * 14, 64, 84, 41, -s * 8),
    { t: T - 5, x: end.x * .3, z: end.z * .3, d: 58, p: 46, w: -s * 5, h: 1 }, { t: T, x: end.x, z: end.z, d: end.d, p: end.p, w: 0, h: 0 }];
}
