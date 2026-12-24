// Reste früherer Schlachten: Schwerter, Äxte, Speere und Schilde, verrostet und angeschlagen. Alles in einem Netz.
// Die Bildpunkte der Oberfläche richten sich nach der wahren Größe jeder Fläche (rau), nichts wird gestreckt.
import * as THREE from 'three';

const STAHL = [.30, .32, .35], SCHNEIDE = [.62, .65, .70], ROST = [.34, .185, .105], EISEN = [.22, .215, .21], HOLZ = [.27, .185, .12], LEDER = [.15, .095, .065];
let z = 77; const r = () => (z = z * 16807 % 2147483647) / 2147483647;

/** Teil einfärben: f(x, y, z) gibt die Farbe am Punkt, sonst feste Farbe; dazu Rostflecken und leichte Schwankung */
function teil(g, farbe, rost = 0) {
  const q = g.index ? g.toNonIndexed() : g, P = q.attributes.position, C = new Float32Array(P.count * 3), k = r() * 9;
  for (let i = 0; i < P.count; i++) {
    const x = P.getX(i), y = P.getY(i), w = P.getZ(i), f = typeof farbe === 'function' ? farbe(x, y, w) : farbe;
    const a = Math.min(1, Math.max(0, (Math.sin(x * 23 + k) + Math.sin(y * 17 + k * 2.1) + Math.sin((x + y) * 41 + k)) * .4 + .1)) * rost, t = .88 + .24 * (.5 + .5 * Math.sin(y * 31 + x * 19 + k));
    for (let j = 0; j < 3; j++) C[i * 3 + j] = (f[j] * (1 - a) + ROST[j] * a) * t;
  }
  q.setAttribute('color', new THREE.BufferAttribute(C, 3)); q.computeVertexNormals(); return q;
}
/** Bildkoordinaten je Dreieck von der Seite, die am meisten zu ihm zeigt, in Metern. Das Felsbild wiederholt sich nicht, jedes Teil muss also ganz in 0 bis 1 passen */
function rau(q) {
  const P = q.attributes.position, U = new Float32Array(P.count * 2), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3(); q.computeBoundingBox(); const { min, max } = q.boundingBox, lang = Math.max(max.x - min.x, max.y - min.y, max.z - min.z), je = Math.min(1.6, .96 / lang), o = .02 + r() * (.96 - lang * je), e = .02 + r() * (.96 - lang * je);
  for (let i = 0; i < P.count; i += 3) {
    a.fromBufferAttribute(P, i); b.fromBufferAttribute(P, i + 1); c.fromBufferAttribute(P, i + 2); n.copy(b).sub(a).cross(c.clone().sub(a)); const x = Math.abs(n.x), y = Math.abs(n.y), w = Math.abs(n.z);
    [a, b, c].forEach((v, k) => { const [s, t] = w >= x && w >= y ? [v.x - min.x, v.y - min.y] : x >= y ? [v.z - min.z, v.y - min.y] : [v.x - min.x, v.z - min.z]; U.set([s * je + o, t * je + e], (i + k) * 2); });
  }
  q.setAttribute('uv', new THREE.BufferAttribute(U, 2)); return q;
}
const schieb = (g, x, y, w) => g.translate(x, y, w);
const form = (P, tiefe, kante) => schieb(new THREE.ExtrudeGeometry(new THREE.Shape(P.map(q => new THREE.Vector2(...q))), { depth: tiefe, bevelEnabled: true, bevelSize: kante, bevelThickness: kante * .8, bevelSegments: 1 }), 0, 0, -tiefe / 2);

/** Klinge mit Grat in der Mitte, Scharten an den Schneiden, manchmal abgebrochen */
function klinge(l, b, bruch) {
  const n = 10, V = [], ende = bruch ? .45 + r() * .3 : 1; let vor = null;
  for (let i = 0; i <= n; i++) {
    const t = i / n * ende, y = -l / 2 + l * t, w = b * (1 - .28 * t) * (t > .86 ? Math.max(.02, (1 - t) / .14) : 1), s = () => w * (r() < .22 ? .74 + r() * .12 : 1), d = .016 * (t > .86 ? Math.max(.1, (1 - t) / .14) : 1);
    const Q = [[-s(), y, 0], [0, y, d], [s(), y + (bruch && i === n ? .05 : 0), 0], [0, y, -d]];
    if (vor) for (let k = 0; k < 4; k++) { const m = (k + 1) % 4; V.push(...vor[k], ...vor[m], ...Q[k], ...Q[k], ...vor[m], ...Q[m]); }
    vor = Q;
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(V.map((v, i) => i % 3 === 0 ? -v : v), 3)); return teil(g, x => Math.abs(x) > b * .45 ? SCHNEIDE : STAHL, .55);
}
const stab = (l, d, f = HOLZ) => teil(new THREE.CylinderGeometry(d * .92, d, l, 7, 3), f);
const ring = (y, d, h) => schieb(teil(new THREE.CylinderGeometry(d, d, h, 7), EISEN, .5), 0, y, 0);

const schwert = () => [klinge(.98, .052, r() < .4), schieb(teil(form([[-.17, -.02], [-.15, .03], [0, .022], [.15, .03], [.17, -.02], [0, -.028]], .03, .008), EISEN, .5), 0, -.50, 0), schieb(teil(new THREE.CylinderGeometry(.021, .024, .21, 7, 4), (x, y) => Math.sin(y * 150) > 0 ? LEDER : LEDER.map(q => q * .55)), 0, -.62, 0), schieb(teil(new THREE.SphereGeometry(.036, 7, 5), EISEN, .5), 0, -.75, 0)];
const axt = () => [stab(1.15, .025), ring(.52, .034, .05), ring(.34, .034, .05), schieb(teil(form([[-.09, -.05], [.02, -.055], [.13, -.15], [.21, -.17], [.245, -.05], [.245, .06], [.20, .17], [.12, .12], [.02, .055], [-.09, .05]], .016, .012), x => x > .19 ? SCHNEIDE : EISEN, .6), .03, .43, 0)];
const speer = () => { const l = .9 + r() * .7; return [stab(l, .019), ring(l / 2 - .03, .026, .09), schieb(teil(form([[-.018, 0], [-.052, .085], [-.03, .19], [0, .31], [.03, .19], [.052, .085], [.018, 0]], .004, .009), x => Math.abs(x) > .03 ? SCHNEIDE : STAHL, .5), 0, l / 2, 0)]; };
function schild() {
  const L = [], n = 5, b = .60 / n, halb = x => -.50 + .52 * Math.pow(Math.abs(x) / .31, 1.7), fehlt = r() < .5 ? (r() * n | 0) : -1;      // Bretter mit Fugen, eines ist oft abgebrochen
  for (let i = 0; i < n; i++) { const x = -.30 + i * b, u = x + .006, o = x + b - .006, h = .40 - (i === fehlt ? .25 + r() * .2 : r() * .015), t = .75 + r() * .4; L.push(teil(form([[u, halb(u)], [o, halb(o)], [o, h], [(u + o) / 2, h - (i === fehlt ? .07 : 0)], [u, h - (i === fehlt ? -.02 : 0)]], .022, .005), HOLZ.map(q => q * t))); }
  for (const y of [.24, -.10]) L.push(schieb(teil(new THREE.BoxGeometry(.62 * (y > 0 ? 1 : .86), .05, .012, 3, 1, 1), EISEN, .6), 0, y, .026));
  L.push(schieb(teil(new THREE.SphereGeometry(.10, 10, 3, 0, 6.2832, 0, 1.4).rotateX(Math.PI / 2).scale(1, 1, .7), STAHL, .6), 0, .07, .018)); for (const y of [.24, -.10]) for (const x of [-.23, -.12, .12, .23]) L.push(schieb(teil(new THREE.SphereGeometry(.013, 4, 2), STAHL), x * (y > 0 ? 1 : .8), y, .034));
  return L;
}

export function reste() {
  z = 77; const L = [];
  const setze = (T, x, y, steckt) => { const e = new THREE.Euler(steckt ? Math.PI - .25 - r() * .3 : (T.length > 8 ? -1 : 1) * Math.PI / 2 + (r() - .5) * .07, r() * 6.3, 0, 'YXZ'), m = new THREE.Matrix4().makeRotationFromEuler(e).scale(new THREE.Vector3(1.15, 1.15, 1.15)).setPosition(x, steckt ? .46 : .075, y); for (const g of T) { rau(g); L.push(g.applyMatrix4(m)); } };
  for (let i = 0; i < 34; i++) { const m = i % 4 * Math.PI / 2 + (r() - .5) * .62, R = 13.3 + r() * 1.4, w = [schwert, axt, speer, schild, speer][i % 5](); setze(w, Math.sin(m) * R, Math.cos(m) * R, i % 5 === 0 && r() < .5); }
  for (let i = 0; i < 36; i++) { const a = Math.PI / 4 + (i % 4) * Math.PI / 2, t = 18 + r() * 26, v = (r() < .5 ? -1 : 1) * (4.3 + r() * .6), w = [speer, schild, schwert, axt, speer, speer][i % 6](); setze(w, Math.sin(a) * t + Math.cos(a) * v, Math.cos(a) * t - Math.sin(a) * v, false); }
  const g = new THREE.BufferGeometry();
  for (const [k, w] of [['position', 3], ['normal', 3], ['uv', 2], ['color', 3]]) { const a = new Float32Array(L.reduce((s, q) => s + q.attributes[k].array.length, 0)); let o = 0; for (const q of L) { a.set(q.attributes[k].array, o); o += q.attributes[k].array.length; } g.setAttribute(k, new THREE.BufferAttribute(a, w)); }
  L.forEach(q => q.dispose()); return g;
}
