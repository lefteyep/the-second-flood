// Ganze Partien mit zufälligen Befehlen, gibt je Partie eine laufende Prüfsumme aus. Start über pruefe.mjs
import texte from 'fw-daten';
import { loadData } from '../../game/js/sim/data.js';
import { createSim } from '../../game/js/sim/sim.js';
import * as karte from '../../game/js/shared/map.js';
import { decodeFrame, encodeCommand } from '../../game/js/net/codec.js';
const out = typeof console !== 'undefined' && console.log ? s => console.log(s) : s => print(s);
const args = globalThis.__args || [1, 4];
loadData(async n => { if (!(n in texte)) throw new Error(n); return texte[n]; }).then(data => {
  const max = args[2] || 30000; let alle = 0, ticks = 0, H = 2166136261;
  for (let seed = args[0]; seed < args[0] + args[1]; seed++) {
    let r = seed * 7919 >>> 0; const rnd = n => { r = (Math.imul(r, 1103515245) + 12345) >>> 0; return (r >>> 8) % n; };
    const size = 1 + seed % 3, P = []; for (let t = 0; t < 4; t++) for (let i = 0; i < size; i++) { const race = data.races[(t + seed) % data.races.length], h = data.race[race].heroes; P.push({ slot: t * 3 + i, race, hero: h[(i + rnd(h.length)) % h.length], name: 'x', ai: rnd(2) ? 'normal' : null }); }
    const s = createSim({ data, seed, teamSize: size, bridge: true, players: P, flut: seed % 2 ? 200 : undefined }), m = P.filter(p => !p.ai); let becken = 0, held2 = 0, flut = 0;
    while (!s.over && s.tickCount < max) {
      const c = []; if (m.length && rnd(4) === 0) { const p = m[rnd(m.length)], x = rnd(1500) / 10 - 75, z = rnd(1500) / 10 - 75, k = rnd(8);
        const w = k < 3 ? { t: 'amove', ids: 'all', x, z } : k === 3 ? { t: 'move', ids: 'army', x, z } : k < 6 ? { t: 'cast', key: 'QWER'[rnd(4)], x, z, id: s.players[p.slot].heroIds?.[rnd(2)] } : k === 6 ? (i => i === 'Hero2' ? { t: 'buy', item: i, hero: data.race[p.race].heroes.find(h => h !== s.players[p.slot].hero) } : { t: 'buy', item: i })(['Tier', 'Weapon', 'Armor', 'Racial', 'HeroItem', 'Hero', 'Hero2'][rnd(7)]) : { t: 'rally', x, z };
        for (const q of encodeCommand(w) || []) c.push(...decodeFrame(q, p.slot)); }
      if (m.length && rnd(3000) === 0) { const p = m[rnd(m.length)]; c.push({ p: p.slot, t: 'ai', level: s.players[p.slot].ai ? null : 'normal' }); }
      s.tick(c); if (s.flut?.phase === 'vorbei') flut = 1; if (s.tickCount % 20 === 0 && karte.imBecken) for (const u of s.list) if (!u.dead && karte.imBecken(u.x, u.z, s.bridge.c, s.bridge.s, 1.5)) becken++; if (s.tickCount % 100 === 0) { H = Math.imul(H ^ s.hash(), 16777619) >>> 0; alle++; }
    }
    for (const p of s.players) if (p?.h2) held2++; ticks += s.tickCount; out(`seed ${seed} size ${size} ticks ${s.tickCount} winner ${s.winner} flut ${flut} held2 ${held2} becken ${becken} hash ${H}`);
  }
  out(`GESAMT ticks ${ticks} pruefsummen ${alle} hash ${H}`);
}).catch(e => out('FEHLER ' + e + e.stack));
