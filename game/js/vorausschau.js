/** Alle Figuren, die in dieser Partie noch auftreten können. Eine Kaserne schickt nur die Einheiten der untersten und ihrer jetzigen Stufe, dazu ab Stufe 5 das Belagerungsgerät; die Stufen dazwischen kommen nie wieder.
 *  dazu = Figuren, die zu einer anderen gehören (render/ersatz.js), team = das eigene Team: seine Helden braucht die Schlussszene */
export function kannNochKommen(sim, helden, team, dazu = {}) {
  const N = new Set();
  for (const p of sim.players) {
    if (!p) continue; if (p.alive || p.team === team) { if (p.hero) N.add(p.hero); if (p.h2) N.add(p.h2.hero); }
    if (!p.alive) continue; const E = sim.data.race[p.race].units; N.add(E[0]); for (let i = Math.min(p.tier, 4); i < E.length; i++) N.add(E[i]);
    if (!p.h2) for (const n of helden(p.race) || []) N.add(n);
  }
  for (const r of sim.returns || []) N.add(r.type); for (const c of sim.corpses || []) if (sim.time - c.t < 15) N.add(c.type); for (const q of sim.glocke?.tote || []) N.add(q.type);
  for (const n of [...N]) for (const x of dazu[n] || []) N.add(x); return N;
}
// Welche Figuren stehen gleich zum ersten Mal auf dem Feld? Zweite Helden und die Einheiten höherer Kasernenstufen.
// Wer den Kauf in höchstens `vorlauf` Sekunden bezahlen kann, dessen Figur wird jetzt geladen. Einheiten kommen erst mit der nächsten Welle nach dem Ausbau, für sie reicht weniger Vorlauf (`ausbau`).
// Computerspieler legen ihre Wahl früh fest (brain.h2Wahl in sim/ai.js), bei Menschen kommen beide übrigen Helden des Volks in Frage.
export function createVorausschau(sim, helden, vorlauf, ausbau = 18) {
  const stand = new Map(), T = sim.T, waehlbar = p => (helden(p.race) || []).filter(n => n !== p.hero);
  return function absehbar() {
    const t = sim.time, soll = new Set();
    for (const p of sim.players) {
      if (!p?.alive) continue; let s = stand.get(p); if (!s) stand.set(p, s = { t, g: p.goldEarned, rate: 0 }); if (t - s.t >= 5) { s.rate = Math.max((p.goldEarned - s.g) / (t - s.t), s.rate * .8); s.t = t; s.g = p.goldEarned; }
      const in_ = kosten => kosten <= p.gold ? 0 : s.rate > 0 ? (kosten - p.gold) / s.rate : 1e9, E = sim.data.race[p.race].units; for (let i = 2; i <= p.tier; i++) soll.add(E[i]); if (p.tier > 0 && p.nextTierUnit && p.costs.Tier != null && in_(p.costs.Tier) < ausbau) soll.add(p.nextTierUnit);
      if (p.h2) { soll.add(p.h2.hero); continue; } if (!T.hero2 || p.ai && !p.brain?.h2Wahl) continue;      // auf Leicht kauft der Computer keinen zweiten Helden
      const ab = p.ai ? p.brain.h2At : T.hero2At, dauer = Math.max(ab - t, in_(T.hero2Cost));
      if (dauer < vorlauf) for (const n of p.ai ? [p.brain.h2Wahl] : waehlbar(p)) soll.add(n);
    }
    return soll;
  };
}
