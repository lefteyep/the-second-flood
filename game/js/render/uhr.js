// Rechenzeit der Grafikkarte je Bild (EXT_disjoint_timer_query_webgl2). Ohne die Erweiterung bleibt ms = 0.
export function createUhr(R) {
  const gl = R.getContext(), x = gl.getExtension('EXT_disjoint_timer_query_webgl2'), offen = [], frei = []; let q = null;
  const u = { ms: 0, n: 0, leer() { u.n = 0; for (const o of offen) o.alt = true; },
    an() { if (!x || q || offen.length > 6) return; q = frei.pop() || gl.createQuery(); gl.beginQuery(x.TIME_ELAPSED_EXT, q); },
    aus() {
      if (!x) return; if (q) { gl.endQuery(x.TIME_ELAPSED_EXT); offen.push({ q, alt: false }); q = null; }
      const gestoert = gl.getParameter(x.GPU_DISJOINT_EXT);
      while (offen.length && gl.getQueryParameter(offen[0].q, gl.QUERY_RESULT_AVAILABLE)) { const o = offen.shift(), ms = gl.getQueryParameter(o.q, gl.QUERY_RESULT) / 1e6; frei.push(o.q); if (gestoert || o.alt || !(ms > .05) || ms > 400) continue; u.n++; u.ms = u.n < 2 ? ms : u.ms + (ms - u.ms) * .08; }
    } }; return u;
}
