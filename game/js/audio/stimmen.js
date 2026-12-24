// Die Helden sprechen: Klänge HE_Name_start, move, attack, q, w, r, kill, die. Es spricht immer nur einer, der eigene Held geht vor.
import { ROLLE } from './sounds.js';
export function createStimmen({ play, man, now, dur, heard, de = () => false }) {
  let until = 0, rank = 0, fightAt = 0; const last = new Map();
  const has = t => !!man()?.sfx[`${ROLLE[t] || t}_move`];
  /** gibt die Länge zurück oder 0, wenn nichts gesprochen wird. o: { x, z, prio, vol, at } */
  function line(type, kind, o = {}) {
    let n = `${ROLLE[type] || type}_${kind}`; if (de() && man()?.sfx[n + '_de']) n += '_de'; const t = now(), p = o.prio ?? 7; if (!man()?.sfx[n] || t < until && p <= rank) return 0;
    play(n, { ...o, prio: p }); const d = dur(n) + (o.at || 0); until = t + d + .25; rank = p; last.set(`${type}_${kind}`, t); return d;
  }
  return {
    line, has, get busy() { return now() < until; }, reset() { until = 0; rank = 0; fightAt = 0; last.clear(); },
    /** Schlag eines Helden: ab und zu ein Kampfruf. true, wenn er gesprochen hat */
    fight(u, own) { const t = now(); if (t < fightAt || Math.random() > (own ? .1 : .04) || !own && !heard(u.x, u.z)) return false; const d = line(u.type, 'attack', own ? { x: u.x, z: u.z, prio: 5 } : { x: u.x, z: u.z, prio: 3, vol: -5 }); if (d) fightAt = t + (own ? 11 : 16); return !!d; },
    /** Zauber: der eigene Held fast immer, fremde nur beim großen Zauber und in Hörweite */
    cast(e, own) {
      const k = e.key.toLowerCase(), t = now(), n = `${e.hero}_${k}`; if (t - (last.get(n) ?? -99) < (k === 'r' ? 4 : own ? 7 : 14)) return;
      if (own) line(e.hero, k, { prio: k === 'r' ? 9 : 6 }); else if (heard(e.x, e.z) && (k === 'r' || Math.random() < .25)) line(e.hero, k, { x: e.x, z: e.z, prio: k === 'r' ? 6 : 3, vol: k === 'r' ? -1 : -5 });
    },
    /** Held gefallen: letzter Satz, danach ein Wort des Siegers */
    killed(e, by, own, me) {
      const near = own || heard(e.x, e.z), d = near ? line(e.utype, 'die', own ? { prio: 10 } : { x: e.x, z: e.z, prio: 7 }) : 0;
      if (by?.kind === 'hero' && (by.id === me || near)) { const w = Math.max(0, until - now()); if (w < 4) { until = 0; line(by.type, 'kill', by.id === me ? { prio: 9, at: w } : { x: by.x, z: by.z, prio: 6, vol: -3, at: w }); } }
    },
  };
}
