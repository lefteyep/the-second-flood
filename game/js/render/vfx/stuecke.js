// Modelle der dritten Helden: Zeltpflock aus Bronze, geknüpftes Netz mit Widerhaken, Lagerseite (Seil mit rotem Tuch), Speer. Vorn = +Z, oben = +Y; Geo kommt aus projectiles.js.
import { Color } from 'three';
const C = h => { const c = new Color(h); return [c.r, c.g, c.b]; };
const minus = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], kreuz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], eins = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l); };
/** Strang von a nach b */
function strang(g, a, b, r0, r1, col, m = 0, n = 4) { const f = eins(minus(b, a)), u = eins(kreuz(f, Math.abs(f[1]) > .8 ? [1, 0, 0] : [0, 1, 0])), v = kreuz(f, u), p = (o, r, k) => { const w = k / n * 6.2832, c = Math.cos(w) * r, s = Math.sin(w) * r; return [o[0] + u[0] * c + v[0] * s, o[1] + u[1] * c + v[1] * s, o[2] + u[2] * c + v[2] * s]; }; for (let i = 0; i < n; i++) g.quad(p(a, r0, i), p(a, r0, i + 1), p(b, r1, i + 1), p(b, r1, i), col, m); }

/** sechskantiger Pflock, Spitze vorn, Ring am Kopf */
export function pflock(Geo) {
  const g = new Geo(), bronze = C('#4f3c28'), hell = C('#7a6246'), patina = C('#34493f'), dunkel = C('#2c2118');
  g.rod(-.78, -.70, .10, .17, hell, 1).rod(-.70, -.56, .17, .165, hell, 1).rod(-.56, -.48, .165, .115, dunkel, 1).rod(-.48, .10, .115, .125, bronze, 1).rod(.10, .18, .145, .145, patina, 1).rod(.18, .30, .125, .12, bronze, 1).rod(.30, .95, .12, .008, hell, 1).rod(-.785, -.78, .001, .10, hell, 1);
  let alt = null; for (let i = 0; i <= 8; i++) { const w = i / 8 * 6.2832, p = [.17 + .13 + Math.cos(w) * .13, 0, -.60 + Math.sin(w) * .13]; if (alt) strang(g, alt, p, .028, .028, patina, 1); alt = p; } return g.done();
}
/** Netz als Haube, Öffnung vorn. Viereckig geknüpft, die Zipfel hängen tiefer, am Rand eiserne Haken */
export function netz(Geo) {
  const g = new Geo(), seil = C('#6e5838'), rand = C('#4c3a24'), knoten = C('#3a2c1a'), rost = C('#6a3f26'), eisen = C('#7d6f64'), N = 9, wackel = (i, j, k) => (Math.sin(i * 12.9 + j * 78.2 + k * 37.7) * 43758.5 % 1) * .035;
  const ort = (i, j) => { let x = i / N * 2 - 1, y = j / N * 2 - 1; const r = x * x + y * y, eng = 1 - .20 * r * .5; x = x * eng + wackel(i, j, 0); y = y * eng + wackel(i, j, 1); return [x * .95, y * .95, -.95 + 1.55 * Math.min(1.25, Math.pow(r, 1.25)) * .72 + .09 * Math.sin(Math.atan2(y, x) * 7 + 1) * Math.min(1, r) + wackel(i, j, 2) * 1.4]; };
  for (let i = 0; i <= N; i++) for (let j = 0; j <= N; j++) { const a = ort(i, j), kante = i === 0 || j === 0 || i === N || j === N; if (i < N) { const b = j === 0 || j === N; strang(g, a, ort(i + 1, j), b ? .024 : .0125, b ? .024 : .0125, b ? rand : seil); } if (j < N) { const b = i === 0 || i === N; strang(g, a, ort(i, j + 1), b ? .024 : .0125, b ? .024 : .0125, b ? rand : seil); }
    const k = kante ? .040 : .026; g.rod(a[2] - k, a[2] + k, k, k * .6, knoten, 0, 4, a[0]); for (let q = g.v.length - 4 * 2 * 9; q < g.v.length; q += 3) g.v[q + 1] += a[1];
    if (kante && (i + j) % 2 === 0) { const l = Math.hypot(a[0], a[1]) || 1, ux = a[0] / l, uy = a[1] / l, s = [a[0], a[1], a[2]], m = [a[0] + ux * .03, a[1] + uy * .03, a[2] + .24], b = [a[0] - ux * .07, a[1] - uy * .07, a[2] + .33], e = [a[0] - ux * .17, a[1] - uy * .17, a[2] + .20]; strang(g, s, m, .034, .032, rost, 1); strang(g, m, b, .032, .030, rost, 1); strang(g, b, e, .030, .003, eisen, 1); } }
  return g.done();
}
/** eine Seite des Lagers: Seil der Länge 1 mit hängenden Tuchstücken, Saum mit hellem Zickzack. Breite und Höhe werden in m gemessen, die Länge streckt der Shader */
export function seite(Geo) {
  const g = new Geo(), seil = C('#8a7048'), rot = C('#7a1a14'), tief = C('#4c0f0d'), saum = C('#cdbf9f'), n = 11, y = z => -.16 * 4 * z * (1 - z);
  for (let i = 0; i < 12; i++) { const a = i / 12, b = (i + 1) / 12; for (let k = 0; k < 5; k++) { const p = (q, z) => [Math.cos(q / 5 * 6.2832) * .028, y(z) + Math.sin(q / 5 * 6.2832) * .028, z]; g.quad(p(k, a), p(k + 1, a), p(k + 1, b), p(k, b), seil, 0); } }
  for (let i = 0; i < n; i++) { const m = (i + .5) / n, h = .40 + .07 * Math.sin(i * 5.3), b = .30 / n, x = o => -.30 * o + .05 * Math.sin(i * 2.7 + o * 3), z0 = m - b, z1 = m + b, st = 3; let o0 = 0; for (let s = 1; s <= st; s++) { const o1 = s / st * .78; g.quad([x(o0), y(z0) - o0 * h, z0], [x(o0) + .02, y(z1) - o0 * h, z1], [x(o1) + .02, y(z1) - o1 * h, z1], [x(o1), y(z0) - o1 * h, z0], s === 1 ? tief : rot, 0); o0 = o1; }
    for (let k = 0; k < 3; k++) { const a = z0 + (z1 - z0) * k / 3, e = z0 + (z1 - z0) * (k + 1) / 3, c = (a + e) / 2, X = x(.8) + .012, Y = q => y(m) - q * h; g.tri([X, Y(.76), a], [X, Y(.76), e], [X, Y(.98), c], saum, 0); } }
  return g.done();
}
/** Vargas Speer: Schaft mit Riemen, schartiges rostiges Blatt mit Widerhaken */
export function speer(Geo) {
  const g = new Geo(), holz = C('#54402b'), riemen = C('#2f2018'), rost = C('#6b3d25'), eisen = C('#6e6259'), blank = C('#a39a90');
  g.rod(-1.5, .42, .030, .034, holz, 0).rod(-1.5, -1.42, .042, .042, rost, 1).rod(-.55, -.18, .042, .042, riemen, 0).rod(.26, .44, .050, .046, riemen, 0).rod(.40, .62, .044, .030, rost, 1);
  g.plate([[0, 1.18], [.045, 1.02], [.105, .86], [.082, .80], [.135, .68], [.19, .52], [.075, .60], [.03, .56], [-.03, .56], [-.06, .62], [-.17, .50], [-.12, .70], [-.10, .74], [-.115, .84], [-.05, 1.00]].reverse(), .030, rost, blank, 1).rod(.58, 1.02, .034, .006, eisen, 1, 4); return g.done();
}
