// Kontaktschatten: wo eine Figur den Boden berührt. Beim Laden sucht fuesse() im Netz die Stellen, die im Stand aufliegen (Füße, Pfoten, Hufe, Scherenbeine, Mantelsäume),
// und rechnet ihre Bahn durch alle Bewegungen mit. Im Spiel legt view.js an jede Stelle einen kleinen dunklen Fleck (overlay.js, Art 9); hebt sich der Fuß, wird er blass.
// Kein eigener Zeichenaufruf, keine Textur, kein neuer Shader: die Flecken liegen im Netz der Bodenringe. Abschaltbar mit ?ohnekontakt
import * as THREE from 'three';
export const KONTAKT = typeof location === 'undefined' || !/[?&]ohnekontakt/.test(location.search);
const VERSTECKT = -.5;                                  // tiefer liegt nur, was gerade nicht zu sehen sein soll (der Pfeil eines Bogenschützen, 6 m unter der Figur)
const NAH = .13, HOECHSTENS = 8, ZUSAMMEN = .30;      // m über dem Boden, Stellen je Figur, Abstand, ab dem zwei Knochen als ein Fuß gelten (Ferse und Zehen)

/** data: Halbfloat-Tafel aus bake() (Zeile je Bild, 3x4 je Knochen), n Knochen. Ergebnis { n, p: x, y, z je Zeile und Stelle, hx, hz } oder null */
export function* fuesse(root, skelett, data, clips, n, rows) {
  const F = THREE.DataUtils.fromHalfFloat, netze = []; root.traverse(o => { if (o.isSkinnedMesh && o.name !== 'GEIST' && o.parent?.name !== 'GEIST' && o.geometry.attributes.skinIndex) netze.push(o); });
  netze.sort((a, b) => a.geometry.attributes.position.count - b.geometry.attributes.position.count); const netz = netze.find(o => o.geometry.attributes.position.count > 1500) || netze.at(-1); if (!netz) return null;
  const { position: P, skinIndex: I, skinWeight: G } = netz.geometry.attributes, stand = clips.idle || Object.values(clips)[0], M = new Float32Array(n * 12), o0 = stand.start * n * 12; for (let i = 0; i < M.length; i++) M[i] = F(data[o0 + i]);
  const v = new THREE.Vector3(), g0 = new THREE.Matrix4(), hoehe = j => { v.setFromMatrixPosition(g0.copy(skelett.boneInverses[j]).invert()).applyMatrix4(netz.bindMatrixInverse); return M[j * 12 + 4] * v.x + M[j * 12 + 5] * v.y + M[j * 12 + 6] * v.z + M[j * 12 + 7]; }, je = new Map(); let unten = 1e9; const ort = new Float32Array(P.count * 3), fest = new Uint16Array(P.count);
  for (let i = 0; i < P.count; i++) { if (!(i % 1200)) yield; v.fromBufferAttribute(P, i); let x = 0, y = 0, z = 0, sum = 0, best = -1;
    for (let k = 0; k < 4; k++) { const w = G.getComponent(i, k); if (!(w > 0)) continue; const j = I.getComponent(i, k), m = j * 12; if (w > best) { best = w; fest[i] = j; } sum += w;
      x += w * (M[m] * v.x + M[m + 1] * v.y + M[m + 2] * v.z + M[m + 3]); y += w * (M[m + 4] * v.x + M[m + 5] * v.y + M[m + 6] * v.z + M[m + 7]); z += w * (M[m + 8] * v.x + M[m + 9] * v.y + M[m + 10] * v.z + M[m + 11]); }
    if (!sum) { ort[i * 3 + 1] = 1e9; continue; } ort[i * 3] = x / sum; ort[i * 3 + 1] = y / sum; ort[i * 3 + 2] = z / sum; if (y / sum < unten && y / sum > VERSTECKT) unten = y / sum; }
  if (unten > .4) return null; const boden = Math.max(unten, -.12) + NAH; let alle = 0;      // schwebende Figuren haben keinen Stand
  for (let i = 0; i < P.count; i++) { const x = ort[i * 3], y = ort[i * 3 + 1], z = ort[i * 3 + 2]; if (y > boden || y < VERSTECKT) continue; alle++; v.fromBufferAttribute(P, i); let s = je.get(fest[i]); if (!s) je.set(fest[i], s = { j: fest[i], m: 0, k: 0, x0: x, x1: x, z0: z, z1: z, bx: 0, by: 0, bz: 0 });
    s.k++; s.x0 = Math.min(s.x0, x); s.x1 = Math.max(s.x1, x); s.z0 = Math.min(s.z0, z); s.z1 = Math.max(s.z1, z); s.bx += v.x; s.by += v.y; s.bz += v.z; }
  let L = [...je.values()].filter(s => s.k >= Math.max(alle < 40 ? 1 : 3, alle * .02)).sort((a, b) => b.k - a.k); for (const s of L) { s.m = s.k; s.bx /= s.k; s.by /= s.k; s.bz /= s.k; }
  // Waffen, Bögen und Tuch hängen an hohen Knochen und schwingen mit: nur Knochen nahe am Boden zählen, außer dort liegt kaum etwas auf (Krabben, lange Röcke)
  { let oben = 0; for (let i = 0; i < P.count; i++) if (ort[i * 3 + 1] < 1e8) oben = Math.max(oben, ort[i * 3 + 1]); const tief = L.filter(s => hoehe(s.j) < .12 + .16 * oben); const auf = l => l.reduce((a, s) => a + s.k, 0); if (auf(tief) > auf(L) * .3) L = tief; }
  // Ein Bogen, der im Stand den Boden streift, ist beim Gehen und Kämpfen weit oben, ein Fuß dagegen immer wieder unten
  { const probe = Object.values(clips).filter(c => /^(walk|run|ready|attack)/.test(c.name)), F1 = (r, s) => { const m = (r * n + s.j) * 12 + 4; return F(data[m]) * s.bx + F(data[m + 1]) * s.by + F(data[m + 2]) * s.bz + F(data[m + 3]); };
    const bleibt = L.filter(s => { const y0 = F1(stand.start, s); let da = 0, von = 0; for (const c of probe) for (let r = c.start; r < c.start + c.frames; r += 3) { von++; if (F1(r, s) < y0 + .12) da++; } return da >= von * .25; }); if (bleibt.length) L = bleibt; }
  // Ferse, Ballen und Zehen eines Fußes zusammenlegen; es führt der Knochen mit den meisten Punkten
  const f = []; for (const s of L) { const x = (s.x0 + s.x1) / 2, z = (s.z0 + s.z1) / 2, g = f.find(g => Math.hypot(Math.max(g.x0 - x, 0, x - g.x1), Math.max(g.z0 - z, 0, z - g.z1)) < ZUSAMMEN * .5 && Math.hypot((g.x0 + g.x1) / 2 - x, (g.z0 + g.z1) / 2 - z) < ZUSAMMEN);
    if (g) { g.m += s.k; g.x0 = Math.min(g.x0, s.x0); g.x1 = Math.max(g.x1, s.x1); g.z0 = Math.min(g.z0, s.z0); g.z1 = Math.max(g.z1, s.z1); } else f.push(s); }
  f.sort((a, b) => b.m - a.m); f.length = Math.min(f.length, HOECHSTENS); const K = f.length; if (!K) return null;
  const p = new Float32Array(rows * K * 3), hx = new Float32Array(K), hz = new Float32Array(K);
  f.forEach((s, i) => { hx[i] = Math.min(1.1, Math.max(.07, (s.x1 - s.x0) / 2)); hz[i] = Math.min(1.1, Math.max(.07, (s.z1 - s.z0) / 2)); });
  for (let r = 0; r < rows; r++) { if (!(r % 80)) yield; for (let i = 0; i < K; i++) { const s = f[i], m = (r * n + s.j) * 12, a = q => F(data[m + q]) * s.bx + F(data[m + q + 1]) * s.by + F(data[m + q + 2]) * s.bz + F(data[m + q + 3]), o = (r * K + i) * 3; p[o] = a(0); p[o + 1] = a(4); p[o + 2] = a(8); } }
  // Mitte des Flecks auf die Mitte der Auflage schieben, Höhe ab dem Stand zählen
  f.forEach((s, i) => { const o = (stand.start * K + i) * 3, dx = (s.x0 + s.x1) / 2 - p[o], dz = (s.z0 + s.z1) / 2 - p[o + 2], y = p[o + 1]; for (let r = 0; r < rows; r++) { const q = (r * K + i) * 3; p[q] += dx; p[q + 1] -= y; p[q + 2] += dz; } });
  return { n: K, p, hx, hz };
}
