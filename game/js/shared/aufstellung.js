// Wer kämpft in welcher Ecke? Gilt für Partien gegen den Computer und online:
// Eine Ecke hat genau ein Volk. Jede Ecke hat gleich viele Helden: so viele, wie im größten Team Menschen sitzen, mindestens einen.
// Computer ohne Helden führen nur ihr Heer.

/** Völker der vier Ecken. fest = { Team: Volk }, zufall(n) = ganze Zahl unter n */
export function eckenVoelker(voelker, fest, zufall) {
  const out = [0, 1, 2, 3].map(t => fest[t] ?? null), zahl = r => out.filter(x => x === r).length;
  for (const t of [0, 1, 2, 3]) if (!out[t]) { const min = Math.min(...voelker.map(zahl)), wahl = voelker.filter(r => zahl(r) === min); out[t] = wahl[zufall(wahl.length)]; }
  return out;
}
/** plaetze = [{ slot, held }], held = gewählter Held eines Menschen, sonst null. Gibt { slot: Held oder null } */
export function heldenVerteilen(plaetze, ecken, heldenVon, zufall) {
  const team = s => Math.floor(s / 3), menschen = [0, 1, 2, 3].map(t => plaetze.filter(p => team(p.slot) === t && p.held).length), n = Math.max(1, ...menschen), out = {};
  for (let t = 0; t < 4; t++) {
    const l = plaetze.filter(p => team(p.slot) === t).sort((a, b) => !!b.held - !!a.held || a.slot - b.slot), schon = new Set(l.map(p => p.held).filter(Boolean));
    l.forEach((p, i) => { if (p.held) { out[p.slot] = p.held; return; } if (i >= n) { out[p.slot] = null; return; } const alle = heldenVon(ecken[t]), frei = alle.filter(x => !schon.has(x)), pool = frei.length ? frei : alle, w = pool[zufall(pool.length)]; schon.add(w); out[p.slot] = w; });
  }
  return out;
}
/** Held eines anderen Volks auf denselben Platz in der Reihe des neuen Volks legen */
export const heldFuer = (katalog, volk, held) => { if (katalog[volk].includes(held)) return held; const alt = Object.values(katalog).find(l => l.includes(held)); return katalog[volk][Math.max(0, alt ? alt.indexOf(held) : 0) % katalog[volk].length]; };
