/** Packt ein Krustenbild (oben Glut, unten Relief) samt kleinerer Stufen in Blöcke für die Grafikkarte (RGTC, 1 statt 2 Byte je Bildpunkt) */
function dichtPacken(d, m, f, F, stufen) {
  let a = new Uint8Array(m * m), b = new Uint8Array(m * m); for (let i = 0, n = m * m; i < n; i++) { a[i] = d[i * 4]; b[i] = d[(i + n) * 4]; }
  for (let w = m, l = 0; w >= 3; l++) {
    const B = Math.ceil(w / 4), S = stufen[l] ||= { data: new Uint8Array(B * B * 16 * F), width: w, height: w }, z = S.data; let o = f * B * B * 16;
    for (let y = 0; y < B; y++) for (let x = 0; x < B; x++) for (const q of [a, b]) {
      let hi = 0, lo = 255; for (let j = 0; j < 4; j++) { const r = Math.min(y * 4 + j, w - 1) * w; for (let i = 0; i < 4; i++) { const v = q[r + Math.min(x * 4 + i, w - 1)]; if (v > hi) hi = v; if (v < lo) lo = v; } }
      z[o] = hi; z[o + 1] = lo; if (hi > lo) { const s = 7 / (hi - lo); for (let h = 0; h < 2; h++) { let bits = 0; for (let k = 0; k < 8; k++) { const v = q[Math.min(y * 4 + h * 2 + (k >> 2), w - 1) * w + Math.min(x * 4 + (k & 3), w - 1)], g = ((hi - v) * s + .5) | 0; bits |= (g === 0 ? 0 : g === 7 ? 1 : g + 1) << (k * 3); } const p = o + 2 + h * 3; z[p] = bits; z[p + 1] = bits >> 8; z[p + 2] = bits >> 16; } }
      o += 8; }
    const h = w >> 1; if (h < 3) break; const halb = q => { const n = new Uint8Array(h * h); for (let y = 0; y < h; y++) for (let x = 0; x < h; x++) { const i = y * 2 * w + x * 2; n[y * h + x] = (q[i] + q[i + 1] + q[i + w] + q[i + w + 1] + 2) >> 2; } return n; }; a = halb(a); b = halb(b); w = h; }
}

