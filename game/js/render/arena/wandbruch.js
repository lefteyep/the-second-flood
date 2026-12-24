// Zerlegt ein Stück Seemauer beim Laden in unregelmäßige Steinblöcke (Voronoi-Zellen in einem Kasten, innen rau). Alle Blöcke sind ein Netz mit einem Zeichenaufruf;
// Ort und Drehung stehen je Block in zwei Uniform-Feldern. Bei t = 0 liegen die Blöcke genau in der Mauer.
import * as THREE from 'three';
export const BLOECKE = 34;
/** kasten = [x0, y0, z0, x1, y1, z1]. Rückgabe { geometrie, bloecke: [{ mitte, groesse, z: Zufallswerte }] } */
export function zerlege(kasten, saat = 91) {
  let s = saat; const f = () => (s = s * 16807 % 2147483647) / 2147483647, [x0, y0, z0, x1, y1, z1] = kasten, eps = 1e-4;
  const punkte = Array.from({ length: BLOECKE }, (_, i) => { const u = f(), v = i % 3 ? f() : f() * f(); return [x0 + (x1 - x0) * f(), y1 - (y1 - y0) * v, z0 + (z1 - z0) * u]; });
  // weiches Rauschen im Raum: gleiche Stelle, gleicher Versatz, darum passen Nachbarn aneinander
  const h = (a, b, c, k) => { const q = Math.sin(a * 127.1 + b * 311.7 + c * 74.7 + k * 53.3) * 43758.5453; return q - Math.floor(q); };
  const rau = (p, k, m) => { const [a, b, c] = p.map(v => v * m), i = Math.floor(a), j = Math.floor(b), l = Math.floor(c), w = t => t * t * (3 - 2 * t), u = w(a - i), v = w(b - j), t = w(c - l), L = (x, y, q) => x + (y - x) * q; return L(L(L(h(i, j, l, k), h(i + 1, j, l, k), u), L(h(i, j + 1, l, k), h(i + 1, j + 1, l, k), u), v), L(L(h(i, j, l + 1, k), h(i + 1, j, l + 1, k), u), L(h(i, j + 1, l + 1, k), h(i + 1, j + 1, l + 1, k), u), v), t) - .5; };
  const aussen = p => [Math.min(p[0] - x0, x1 - p[0]) < eps, Math.min(p[1] - y0, y1 - p[1]) < eps, Math.min(p[2] - z0, z1 - p[2]) < eps];
  const biege = p => { const a = aussen(p); return p.map((v, i) => a[i] ? v : v + (rau(p, i, .55) - .5) * .55 + (rau(p, i + 5, 1.7) - .5) * .22); };
  const pos = [], nr = [], innen = [], kante = [], bloecke = [];
  punkte.forEach((P, n) => {
    let F = [[0, 0], [0, 1], [1, 0], [1, 1], [2, 0], [2, 1]].map(([a, seite]) => { const b = (a + 1) % 3, c = (a + 2) % 3, lo = kasten.slice(0, 3), hi = kasten.slice(3), q = [[0, 0], [1, 0], [1, 1], [0, 1]].map(([u, v]) => { const r = []; r[a] = seite ? hi[a] : lo[a]; r[b] = u ? hi[b] : lo[b]; r[c] = v ? hi[c] : lo[c]; return r; }); return { p: seite ? q : q.reverse(), innen: 0 }; });
    for (let k = 0; k < punkte.length && F.length; k++) { if (k === n) continue; const Q = punkte[k], N = Q.map((v, i) => v - P[i]), M = Q.map((v, i) => (v + P[i]) / 2), d = p => (p[0] - M[0]) * N[0] + (p[1] - M[1]) * N[1] + (p[2] - M[2]) * N[2], neu = [], rand = [];
      for (const fl of F) { const aus = []; for (let i = 0; i < fl.p.length; i++) { const A = fl.p[i], B = fl.p[(i + 1) % fl.p.length], a = d(A), b = d(B); if (a <= 0) aus.push(A); if (a * b < 0) { const t = a / (a - b), S = A.map((v, j) => v + (B[j] - v) * t); aus.push(S); rand.push(S); } } if (aus.length > 2) neu.push({ p: aus, innen: fl.innen }); }
      if (rand.length > 2) { const m = [0, 1, 2].map(i => rand.reduce((a, r) => a + r[i], 0) / rand.length), l = Math.hypot(...N), e = N.map(v => v / l), u0 = rand[0].map((v, i) => v - m[i]), ul = Math.hypot(...u0) || 1, u = u0.map(v => v / ul), w = [e[1] * u[2] - e[2] * u[1], e[2] * u[0] - e[0] * u[2], e[0] * u[1] - e[1] * u[0]], win = r => { const q = r.map((v, i) => v - m[i]); return Math.atan2(q[0] * w[0] + q[1] * w[1] + q[2] * w[2], q[0] * u[0] + q[1] * u[1] + q[2] * u[2]); };
        const o = rand.map(r => [win(r), r]).sort((a, b) => a[0] - b[0]).map(r => r[1]).filter((r, i, L) => Math.hypot(...r.map((v, j) => v - L[(i + 1) % L.length][j])) > 1e-5); if (o.length > 2) neu.push({ p: o, innen: 1 }); }
      F = neu; }
    if (F.length < 4) return; const alle = F.flatMap(x => x.p), mitte = [0, 1, 2].map(i => alle.reduce((a, r) => a + r[i], 0) / alle.length), nummer = bloecke.length; let gr = 0; for (const p of alle) gr = Math.max(gr, Math.hypot(...p.map((v, i) => v - mitte[i])));
    bloecke.push({ mitte, groesse: gr, z: [f(), f(), f(), f(), f()] });
    const drei = (a, b, c, tief, inn) => { /* Punkte tragen als vierten Wert den Abstand zur Kante */ if (tief) { const m = (p, q) => p.map((v, i) => (v + q[i]) / 2), ab = m(a, b), bc = m(b, c), ca = m(c, a); drei(a, ab, ca, tief - 1, inn); drei(ab, b, bc, tief - 1, inn); drei(ca, bc, c, tief - 1, inn); drei(ab, bc, ca, tief - 1, inn); return; } for (const p of [a, b, c]) { const q = biege(p.slice(0, 3)); pos.push(q[0] - mitte[0], q[1] - mitte[1], q[2] - mitte[2]); nr.push(nummer); innen.push(inn); kante.push(p[3]); } };
    for (const fl of F) { const m = [0, 1, 2].map(i => fl.p.reduce((a, r) => a + r[i], 0) / fl.p.length); { const r = fl.p.reduce((a, q) => a + Math.hypot(...q.map((v, i) => v - m[i])), 0) / fl.p.length; m.push(r * .8); } for (let i = 0; i < fl.p.length; i++) drei(m, [...fl.p[i], 0], [...fl.p[(i + 1) % fl.p.length], 0], 1, fl.innen); }
  });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('nr', new THREE.Float32BufferAttribute(nr, 1)); g.setAttribute('innen', new THREE.Float32BufferAttribute(innen, 1)); g.setAttribute('kante', new THREE.Float32BufferAttribute(kante, 1)); g.computeVertexNormals(); return { geometrie: g, bloecke };
}
/** GLSL für den Eckpunkt: vor beginnormal_vertex / begin_vertex einsetzen */
export const BLOCK_KOPF = `attribute float nr,innen,kante; varying float vI,vK; varying vec3 vRad; uniform vec4 uOrt[${BLOECKE}],uDreh[${BLOECKE}]; vec3 qd(vec4 q,vec3 v){ return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v); }\n`;
export const blockStoff = (s, U) => { Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + BLOCK_KOPF).replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n objectNormal=qd(uDreh[int(nr+.5)],objectNormal);').replace('#include <begin_vertex>', '#include <begin_vertex>\n { int n_=int(nr+.5); vI=innen; vK=kante; transformed=qd(uDreh[n_],transformed); vRad=mat3(modelMatrix)*transformed; transformed+=uOrt[n_].xyz; }'); };
