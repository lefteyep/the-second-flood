// Winzige deterministische Attrappe mit derselben Schnittstelle wie js/sim (jeder Befehl verändert den Zustand).
export function createMock({ seed = 1, players, length = 6000 }) {
  let s = seed >>> 0; const mix = v => { s = Math.imul(s ^ (v | 0), 0x01000193) >>> 0; s = ((s << 7) | (s >>> 25)) >>> 0; };
  const sim = { tickCount: 0, time: 0, over: false, winner: -1, events: [], players: [], log: [],
    tick(cmds) {
      if (sim.over) return;                               // Ausklang ändert den Endstand nicht
      sim.events = [];
      for (const c of cmds) {
        const str = JSON.stringify(c); for (let i = 0; i < str.length; i++) mix(str.charCodeAt(i));
        sim.events.push({ type: 'cmd', c });
        if (c.t === 'ai') { sim.players[c.p].ai = c.level; sim.log.push([sim.tickCount, c.p]); }
      }
      mix(sim.tickCount); sim.tickCount++; sim.time = sim.tickCount / 20;
      if (sim.tickCount >= length) { sim.over = true; sim.winner = 0; }
    }, hash: () => s };
  for (const p of players) sim.players[p.slot] = { ...p, team: Math.floor(p.slot / 3) };
  return sim;
}
