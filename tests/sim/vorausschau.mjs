// node tests/sim/vorausschau.mjs [Partien]: Werden die Figuren der zweiten Helden und der Einheiten ab Kasernenstufe 2 rechtzeitig vor ihrem ersten Auftritt geladen, und wie viele werden umsonst geladen?
import { getData } from './lib.mjs';
import { createSim } from '../../game/js/sim/sim.js';
import { createVorausschau } from '../../game/js/vorausschau.js';
const data = await getData(), V = (process.env.VOELKER || 'Human,Orc,Elf,Undead').split(','), N = +process.argv[2] || 6, vor = [], vorE = [], arten = []; let umsonst = 0, spaet = 0, geladen480 = 0, alle = 0;
for (let k = 0; k < N; k++) {
  const players = Array.from({ length: 12 }, (_, i) => { const race = V[Math.floor(i / 3)]; return { slot: i, team: Math.floor(i / 3), race, hero: data.race[race].heroes[(k + (k % 2 ? 0 : i)) % 3], ai: ['easy', 'normal', 'hard'][k % 3] }; });
  const sim = createSim({ data, seed: 100 + k, teamSize: 3, players }), da = new Set(players.map(p => p.hero)), schau = createVorausschau(sim, r => data.race[r].heroes, 20), seit = new Map(), gekauft = new Set(), feld = new Set(), stufe = new Map(V.flatMap(r => data.race[r].units.map((n, i) => [n, i]))); let naechste = 1;
  while (sim.time < 900 && !sim.over) {
    sim.tick(); if (sim.time >= naechste) { naechste += 1; for (const n of schau()) if (!da.has(n) && !seit.has(n)) seit.set(n, sim.time); }
    for (const p of sim.players) if (p.h2 && !gekauft.has(p.h2.hero)) { gekauft.add(p.h2.hero); if (da.has(p.h2.hero)) continue; const s = sim.time - (seit.get(p.h2.hero) ?? sim.time); vor.push(s); if (s < 6) spaet++; }
    for (const u of sim.units.values()) if (stufe.get(u.type) >= 2 && !feld.has(u.type)) { feld.add(u.type); vorE.push(+(sim.time - (seit.get(u.type) ?? sim.time)).toFixed(1)); }
    if (Math.abs(sim.time - 480) < .026) { geladen480 += [...seit.keys()].filter(n => !stufe.has(n)).length; arten.push([...seit.keys()].filter(n => stufe.has(n)).length); }
  }
  for (const n of seit.keys()) if (!gekauft.has(n) && !feld.has(n)) { umsonst++; if (process.env.LAUT) console.log(k, n, seit.get(n).toFixed(0), sim.time.toFixed(0), sim.players.filter(p => p.brain?.h2Wahl === n).map(p => [p.slot, p.alive, p.brain.h2At.toFixed(0), Math.round(p.gold), p.tier].join(":")).join(" ")); } alle += seit.size;
}
vor.sort((a, b) => a - b); vorE.sort((a, b) => a - b); console.log(JSON.stringify({ partien: N, kaeufe: vor.length, vorlaufSek: { min: vor[0]?.toFixed(1), mitte: vor[vor.length >> 1]?.toFixed(1) }, unter6s: spaet, geladenJePartieBis480: geladen480 / N, geladenJePartie: alle / N, umsonst, einheiten: { auftritte: vorE.length, kuerzester: vorE.slice(0, 5), mitte: vorE[vorE.length >> 1], unter5s: vorE.filter(x => x < 5).length, artenBis480: arten } }));
