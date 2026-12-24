// Welche zweiten Helden stehen gleich auf dem Feld? Wer den Kauf in höchstens `vorlauf` Sekunden bezahlen kann, dessen Figur wird jetzt geladen.
// Computerspieler legen ihre Wahl früh fest (brain.h2Wahl in sim/ai.js), bei Menschen kommen beide übrigen Helden des Volks in Frage.
export function createVorausschau(sim, helden, vorlauf) {
  const stand = new Map(), T = sim.T, waehlbar = p => (helden(p.race) || []).filter(n => n !== p.hero);
  return function absehbar() {
    const t = sim.time, soll = new Set();
    for (const p of sim.players) {
      if (!p?.alive) continue; if (p.h2) { soll.add(p.h2.hero); continue; }
      let s = stand.get(p); if (!s) stand.set(p, s = { t, g: p.goldEarned, rate: 0 }); if (t - s.t >= 5) { s.rate = Math.max((p.goldEarned - s.g) / (t - s.t), s.rate * .8); s.t = t; s.g = p.goldEarned; }
      if (p.ai && !p.brain?.h2Wahl) continue;      // auf Leicht kauft der Computer keinen zweiten Helden
      const ab = p.ai ? p.brain.h2At : T.hero2At, fehlt = T.hero2Cost - p.gold, dauer = Math.max(ab - t, fehlt <= 0 ? 0 : s.rate > 0 ? fehlt / s.rate : 1e9);
      if (dauer < vorlauf) for (const n of p.ai ? [p.brain.h2Wahl] : waehlbar(p)) soll.add(n);
    }
    return soll;
  };
}
