// Wiederverwendbare Wirkungen. Jede Funktion: (sim, held, teil, ctx) -> getroffene ids.
// ctx = { key, hero, x,z (Held), tx,tz (Ziel), dx,dz, amount, radius, range, target, clone }
import { sin, cos, TAU } from './detmath.js';
import { walkable } from '../shared/map.js';
const val = (v, a) => typeof v === 'function' ? v(a) : v;
export function mods(m, a) { const o = {}; for (const k in m) o[k] = val(m[k], a); return o; }
const who = { allies: (h, u) => u.team === h.team, enemies: (h, u) => u.team !== h.team, soldiers: (h, u) => u.team === h.team && u.kind !== 'hero', heroes: (h, u) => u.team === h.team && u.kind === 'hero' };

function strike(sim, h, p, c, u, ox, oz, f = 1) {
  if (c.amount) sim.hurt(u, c.amount * (p.amt ?? 1) * f, p.dtype || 'Magic', h, { spell: true });
  if (u.dead) return;
  if (p.stun) sim.addBuff(u, 'stun', p.stun, { stun: 1 }, h);
  if (p.slow) sim.addBuff(u, 'slow', p.slowDur || 2, { spd: p.slow }, h);
  if (p.root) sim.addBuff(u, 'root', p.root, { root: 1 }, h);
  if (p.silence && u.kind === 'hero') sim.addBuff(u, 'silence', p.silence, { silence: 1 }, h);
  if (p.poison) sim.addBuff(u, 'poison', p.poisonDur || 4, { dot: c.amount * p.poison / (p.poisonDur || 4) }, h);
  if (p.debuff) sim.addBuff(u, p.debuff.id, p.debuff.dur, mods(p.debuff.m, c.amount), h);
  if (p.knock && u.radius < 1.3) { let x = u.x - ox, z = u.z - oz; const l = Math.sqrt(x * x + z * z) || 1; sim.shove(u, x / l * p.knock, z / l * p.knock); }
  if (p.tide) { let x = u.x - ox, z = u.z - oz; const l = Math.sqrt(x * x + z * z) || 1, w = p.tide * (u.siege ? 1 / 3 : 1), d = flutBei(sim, h) ? w : -Math.max(0, Math.min(w, l - u.radius - h.radius)); if (d) sim.shove(u, x / l * d, z / l * d); }
  if (p.pull) { const x = ox - u.x, z = oz - u.z, l = Math.sqrt(x * x + z * z) || 1, d = Math.min(l, p.pull); sim.shove(u, x / l * d, z / l * d); }
}
const foes = (sim, h, x, z, r) => sim.query(x, z, r).filter(u => u.team !== h.team);

const flutBei = (sim, h) => !!sim.sonder?.tide[h.team]?.flood; // Gezeiten des Teams; ohne Gezeiten gilt Ebbe
const rundum = (sim, h, p, c, b) => { if (p.rund) for (const u of foes(sim, h, b.x, b.z, p.rund)) if (u !== b) sim.hurt(u, c.amount * p.anteil, 'Magic', h, { spell: true }); }; // Nachbarn des Getroffenen bekommen einen Teil des Schadens, sonst nichts
const luecke = (a, b) => Math.sqrt((a.x - b.x) * (a.x - b.x) + (a.z - b.z) * (a.z - b.z)) - a.radius - b.radius;

export const FX = {
  circle(sim, h, p, c) { // Kreis am Ziel oder um den Helden; leech: Anteil als Heilung
    const x = p.at === 'self' ? h.x : c.tx, z = p.at === 'self' ? h.z : c.tz, l = foes(sim, h, x, z, p.radius || c.radius);
    for (const u of l) strike(sim, h, p, c, u, x, z); if (p.leech && l.length) sim.heal(h, c.amount * p.leech * Math.min(5, l.length), h); return l.map(u => u.id);
  },
  cone(sim, h, p, c) {
    const R = Math.max(c.radius, c.range), l = foes(sim, h, h.x, h.z, R).filter(u => { const x = u.x - h.x, z = u.z - h.z, d = Math.sqrt(x * x + z * z); return d < 1.2 || (x * c.dx + z * c.dz) >= d * (p.cos ?? 0.5); });
    for (const u of l) strike(sim, h, p, c, u, h.x, h.z); return l.map(u => u.id);
  },
  line(sim, h, p, c) {
    const L = c.range, w = p.width || c.radius, l = foes(sim, h, h.x + c.dx * L / 2, h.z + c.dz * L / 2, L / 2 + w).filter(u => { const x = u.x - h.x, z = u.z - h.z, a = x * c.dx + z * c.dz, b = -x * c.dz + z * c.dx; return a > -0.5 && a < L + u.radius && Math.abs(b) < w + u.radius; });
    for (const u of l) strike(sim, h, p, c, u, h.x, h.z); return l.map(u => u.id);
  },
  dash(sim, h, p, c) { h.dash = { fly: true, vx: c.dx * (p.speed || 24), vz: c.dz * (p.speed || 24), left: (c.dist ?? c.range) / (p.speed || 24), hit: [], p, c }; return []; },
  chain(sim, h, p, c) {
    let u = c.target && !c.target.dead ? c.target : sim.nearestEnemy(h.team, c.tx, c.tz, 4), f = 1; const ids = []; c.points = [[h.x, h.z]];
    for (let i = 0; u && i < p.jumps; i++) { ids.push(u.id); c.points.push([u.x, u.z]); const x = u.x, z = u.z; strike(sim, h, p, c, u, x, z, f); f *= p.falloff ?? 0.88; u = null; let b = 1e9; for (const v of foes(sim, h, x, z, p.hop || 6)) if (!ids.includes(v.id)) { const d = (v.x - x) * (v.x - x) + (v.z - z) * (v.z - z); if (d < b) { b = d; u = v; } } }
    return ids;
  },
  heal(sim, h, p, c) { const l = sim.query(c.tx, c.tz, c.radius).filter(u => u.team === h.team && !u.fixed); for (const u of l) { sim.heal(u, c.amount * (p.amt ?? 1), h); if (p.hot) sim.addBuff(u, 'regen', p.hot, { regen: c.amount * 0.5 / p.hot }, h); } return l.map(u => u.id); },
  shield(sim, h, p, c) { const l = sim.query(p.at === 'self' ? h.x : c.tx, p.at === 'self' ? h.z : c.tz, c.radius).filter(u => u.team === h.team); for (const u of l) sim.addBuff(u, 'shield', p.dur || 6, { shield: c.amount }, h); return l.map(u => u.id); },
  dispel(sim, h, p, c) {
    const l = sim.query(c.tx, c.tz, c.radius);
    for (const u of l) { const own = u.team === h.team; for (const b of u.buffs) if (!b.aura && b.bad === own) b.until = 0; u.dirty = true; if (!own && u.kind === 'summon') sim.hurt(u, c.amount, 'Magic', h, { spell: true }); }
    return l.map(u => u.id);
  },
  buff(sim, h, p, c) {
    if (p.who === 'self') { sim.addBuff(h, p.id, p.dur, mods(p.m, c.amount), h); return [h.id]; }
    const x = c.range ? c.tx : h.x, z = c.range ? c.tz : h.z, l = sim.query(x, z, c.radius).filter(u => who[p.who](h, u)); for (const u of l) sim.addBuff(u, p.id, p.dur, mods(p.m, c.amount), h); return l.map(u => u.id);
  },
  leap(sim, h, p, c) { // Sprung zum Zielpunkt; Schaden bei der Landung
    const x = c.tx - h.x, z = c.tz - h.z, l = Math.sqrt(x * x + z * z), d = Math.min(l, c.range), f = p.speed || 18; if (h.m.leash || h.m.root || d < 0.5) { sim.addTask({ left: 1, every: 1, delay: 0.1, h, p, c, fn: 'land' }); return []; }
    h.dash = { fly: true, vx: x / l * f, vz: z / l * f, left: d / f, p: null, c }; sim.addTask({ left: 1, every: 1, delay: d / f + 0.05, h, p, c, fn: 'land' }); return [];
  },
  stamp(sim, h, p, c) { sim.addTask({ left: p.n, every: p.every, h, p, c: { ...c }, fn: 'stampStrike' }); return []; }, // n Schläge um den Helden, danach vielleicht ein Sprung
  blink(sim, h, p, c) { const t = c.target && !c.target.dead ? c.target : null; let x = c.tx, z = c.tz; if (t) { const a = t.x - h.x, b = t.z - h.z, l = Math.sqrt(a * a + b * b) || 1, k = t.radius + h.radius + 0.2; x = t.x + a / l * k; z = t.z + b / l * k; } sim.teleport(h, x, z); if (t) { sim.face(h, t.x, t.z); h.target = t.id; } return t ? [t.id] : []; },
  first(sim, h, p, c) { // erster Getroffener auf der Linie; heroes: fliegt über Soldaten hinweg; hook: zieht heran
    const L = c.range, w = c.radius; let b = null, bd = 1e9; for (const u of foes(sim, h, h.x + c.dx * L / 2, h.z + c.dz * L / 2, L / 2 + 1)) { if ((p.heroes && u.kind !== 'hero') || u.fixed || (u.m.invis && !u.m.marked)) continue; const x = u.x - h.x, z = u.z - h.z, a = x * c.dx + z * c.dz, q = Math.abs(-x * c.dz + z * c.dx); if (a > 0 && a < L + u.radius && q < w + u.radius && a < bd) { bd = a; b = u; } }
    if (p.heroes) { const g = sim.data.abilities[c.hero]?.[c.key]?.Group || 0, e = b ? bd : L; if (g) for (const u of foes(sim, h, h.x + c.dx * L / 2, h.z + c.dz * L / 2, L / 2 + 1)) { if (u.kind === 'hero') continue; const x = u.x - h.x, z = u.z - h.z, a = x * c.dx + z * c.dz, q = Math.abs(-x * c.dz + z * c.dx); if (a > 0 && a < e + u.radius && q < w + u.radius) strike(sim, h, p, c, u, h.x, h.z, g); } } // Fernschuss: durchschlägt Soldaten bis zum Helden
    c.points = [[h.x, h.z], b ? [b.x, b.z] : [h.x + c.dx * L, h.z + c.dz * L]]; if (!b) return []; strike(sim, h, p, c, b, h.x, h.z, p.far && bd >= p.farFrom ? p.far : 1); rundum(sim, h, p, c, b);
    const g = sim.data.abilities[c.hero]?.[c.key]?.Group || 0; if (g && p.hook) for (const u of foes(sim, h, h.x, h.z, 4)) if (u !== b && u.kind !== 'hero') strike(sim, h, p, c, u, h.x, h.z, g); // Kettenwurf: der Schwung trifft auch Soldaten um Morrin
    if (p.hook && !b.dead && !b.siege && !b.m.invul && !b.m.leash) { const d = Math.max(0, Math.sqrt((b.x - h.x) * (b.x - h.x) + (b.z - h.z) * (b.z - h.z)) - h.radius - b.radius - 0.3), l = d + h.radius + b.radius + 0.3 || 1; if (d > 0.5) { b.dash = { vx: (h.x - b.x) / l * 30, vz: (h.z - b.z) / l * 30, left: d / 30, fly: true }; b.swing = -1; b.casting = null; } }
    return [b.id];
  },
  step(sim, h, p, c) { const f = p.speed || 22; h.dash = { vx: -c.dx * f, vz: -c.dz * f, left: (p.dist || 6) / f, face: true, fly: true }; h.order = h.back = null; h.target = 0; h.swing = -1; sim.addBuff(h, p.id, c.amount, { invis: 1 }, h); return []; },
  mark(sim, h, p, c) { const u = c.target; if (!u || u.dead) return []; sim.addBuff(u, p.id, p.dur, mods(p.m, c.amount), h); return [u.id]; },
  cocoon(sim, h, p, c) { const u = c.target && !c.target.dead ? c.target : h; u.casting = null; u.swing = -1; sim.addBuff(u, 'cocoon', p.dur, { invul: 1, stun: 1 }, h); sim.addTask({ left: 1, every: 1, delay: p.dur + 0.05, h, p, c: { ...c, target: u }, fn: 'healTarget' }); return [u.id]; },
  sleep(sim, h, p, c) { const l = foes(sim, h, c.tx, c.tz, c.radius); for (const u of l) sim.addBuff(u, 'sleep', u.kind === 'hero' ? p.heroDur : p.dur, { stun: 1, sleep: c.amount }, h); return l.map(u => u.id); },
  muster(sim, h, p, c) { const ids = [], n = Math.max(1, Math.floor(c.amount + 1e-6)), t = sim.data.race[h.race].units[0]; for (let i = 0; i < n; i++) { const a = i / n * TAU; ids.push(sim.addRaised(h, t, c.tx + cos(a) * 1.2, c.tz + sin(a) * 1.2, p.dur, 1).id); } return ids; },
  wave(sim, h, p, c) { const f = p.speed || 11; sim.addZone({ kind: h.type + '_' + c.key, x: h.x, z: h.z, radius: c.radius, team: h.team, dur: c.range / f, every: 0.05, src: h, p, amount: c.amount, dx: c.dx, dz: c.dz, length: c.range, vx: c.dx * f, vz: c.dz * f, once: [] }); return []; },
  netz(sim, h, p, c) { const u = c.target; if (!u || u.dead) return []; c.points = [[h.x, h.z], [u.x, u.z]]; strike(sim, h, sim.sonder?.preyOf(h.team) === u.id ? { ...p, root: p.prey } : p, c, u, h.x, h.z); return [u.id]; }, // markierte Beute hängt länger fest
  ruecken(sim, h, p, c) { // Satz hinter das Ziel, bei der Landung ein Stoß; angebunden oder festgewurzelt nur der Stoß
    const u = c.target; if (!u || u.dead) return []; const x = u.x - h.x, z = u.z - h.z, l = Math.sqrt(x * x + z * z) || 1, d = l + u.radius + h.radius + 0.2, f = p.speed, still = h.m.leash || h.m.root; h.swing = -1;
    if (!still) h.dash = { fly: true, vx: x / l * f, vz: z / l * f, left: d / f, p: null, c }; sim.addTask({ left: 1, every: 1, delay: still ? 0.05 : d / f + 0.05, h, p, c: { ...c, target: u }, fn: 'rueckenstoss' }); return [];
  },
  stoesse(sim, h, p, c) { if (!c.target || c.target.dead) return []; h.order = { k: 'attack', target: c.target.id, x: c.target.x, z: c.target.z }; sim.addTask({ left: p.n, every: p.every, h, p, c: { ...c }, fn: 'stoss' }); return []; },
  leash(sim, h, p, c) { const u = c.target; if (!u || u.dead) return []; sim.addBuff(u, 'leash', p.dur, { leash: 1 }, h); const b = u.buffs.find(b => b.id === 'leash'); if (b) Object.assign(b, { ax: u.x, az: u.z, r: c.radius, dmg: c.amount, next: 0 }); return [u.id]; },
  bury(sim, h, p, c) { const u = c.target; if (!u || u.dead || u.m.invul) return []; for (const v of [h, u]) { v.casting = null; v.swing = -1; sim.addBuff(v, 'buried', p.dur, { invul: 1, stun: 1 }, h); } sim.addTask({ left: 1, every: 1, delay: p.dur + 0.05, h, p, c: { ...c, target: u }, fn: 'unbury' }); return [u.id]; },
  lure(sim, h, p, c) { const l = foes(sim, h, c.tx, c.tz, c.radius); for (const u of l) { const d = u.kind === 'hero' ? p.heroDur : p.dur; sim.addBuff(u, 'lure', d, { lure: 1 }, h); sim.addTask({ left: 1, every: 1, delay: d, h, p, c: { ...c, target: u }, fn: 'strikeTarget' }); } return l.map(u => u.id); },
  clones(sim, h, p, c) { const ids = []; for (let i = 0; i < p.n; i++) { const a = i / p.n * TAU + 0.8, u = sim.addSummon(h, { type: h.type, x: h.x + cos(a) * 1.8, z: h.z + sin(a) * 1.8, hp: h.hp, take: 2, dmg: h.dmgBase * val(p.dmg, c.amount), dur: p.dur, interval: h.def.AttackInterval, range: h.def.Range, speed: h.def.MoveSpeed, radius: h.radius, armorType: 'Hero', clone: true }); ids.push(u.id); } return ids; },
  summon(sim, h, p, c) {
    const ids = [], n = p.n || 1;
    for (let i = 0; i < n; i++) { const a = i / n * TAU, r = n > 1 ? 1.5 : 0, u = sim.addSummon(h, { type: p.type, x: c.tx + cos(a) * r, z: c.tz + sin(a) * r, hp: p.hpFix ? p.hpFix + p.hpPerLevel * h.level : (p.hp || 300) * sim.power(h), dmg: c.amount * (p.amt ?? 1), dtype: p.dtype, dur: p.dur, interval: p.interval || 1, range: p.fixed ? Math.max(c.radius, 4) : (p.range || 1.8), speed: p.speed || 4.4, radius: p.radius || 0.5, splash: p.splash, fixed: p.fixed, armorType: p.armorType || (p.fixed ? 'Fortified' : 'Medium') }); ids.push(u.id); }
    return ids;
  },
  raise(sim, h, p, c) { // Gefallene der letzten 12 s stehen für den Zauberer auf
    const ids = [], n = Math.round(val(p.n, c.amount) || 3); for (let i = sim.corpses.length - 1; i >= 0 && ids.length < n; i--) { const q = sim.corpses[i]; if (sim.time - q.t > 12 || (q.x - c.tx) * (q.x - c.tx) + (q.z - c.tz) * (q.z - c.tz) > c.radius * c.radius) continue; sim.corpses.splice(i, 1); ids.push(sim.addRaised(h, q.type, q.x, q.z, p.dur || 15, p.frac || 0.6).id); }
    if (p.min) while (ids.length < p.min) ids.push(sim.addRaised(h, sim.data.race[h.race].units[0], c.tx + (ids.length - 1) * 1.2, c.tz, p.dur || 15, p.frac || 0.6).id); return ids;
  },
  mend(sim, h, p, c) { // Heilband: springt vom Ziel zum jeweils am schwersten Verletzten in der Nähe (c.points = Verlauf für die Darstellung)
    const own = (x, z) => sim.query(x, z, c.radius).filter(u => u.team === h.team && !u.fixed); let u = c.target && !c.target.dead ? c.target : null; const ids = [], done = new Set(); c.points = [[h.x, h.z]]; let x = u ? u.x : c.tx, z = u ? u.z : c.tz;
    for (let n = 0; n < p.jumps;) {
      if (u) { done.add(u.id); x = u.x; z = u.z; if (u.hp < u.maxHp) { ids.push(u.id); c.points.push([x, z]); sim.heal(u, c.amount, h); n++; } }
      let b = 0.02; u = null; for (const v of own(x, z)) if (!done.has(v.id)) { const q = (1 - v.hp / v.maxHp) * (v.kind === 'hero' ? 1.5 : 1); if (q > b) { b = q; u = v; } } if (!u) break;
    }
    return ids;
  },
  zone(sim, h, p, c) { const at = p.at === 'self'; sim.addZone({ kind: h.type + '_' + c.key, x: at ? h.x : c.tx, z: at ? h.z : c.tz, radius: c.radius, team: h.team, dur: val(p.dur, c.amount), every: p.every || 0.5, src: h, p, amount: c.amount, dx: c.dx, dz: c.dz, length: 0 }); return []; },
  multi(sim, h, p, c) { sim.addTask({ left: p.n, every: p.every, h, p, c: { ...c }, fn: 'multiStrike' }); return []; },
  flurry(sim, h, p, c) { h.swing = -1; sim.addBuff(h, 'dance', p.n * p.every, { invul: 1 }, h); sim.addTask({ left: p.n, every: p.every, h, p, c: { ...c }, fn: 'flurryStrike' }); return []; },
};
export const TASKS = {
  rueckenstoss(sim, t) { const { h, p, c } = t, u = c.target; if (h.dead || h.m.stun || u.dead || luecke(h, u) > 3) return; sim.face(h, u.x, u.z); h.target = u.id; h.order = { k: 'attack', target: u.id, x: u.x, z: u.z }; strike(sim, h, p, c, u, h.x, h.z); rundum(sim, h, p, c, u); sim.effect(h, c, [u.id], u.x, u.z, c.radius); },
  stoss(sim, t) { // mehrere Stöße auf ein Ziel; fällt es dabei, ist die Fähigkeit sofort wieder bereit
    const { h, p, c } = t, u = c.target; if (h.dead || h.m.stun) { t.left = 0; return; } if (!u.dead) { if (luecke(h, u) > c.range + 1) { t.left = 0; return; } sim.face(h, u.x, u.z); strike(sim, h, p, c, u, h.x, h.z); sim.effect(h, c, [u.id], u.x, u.z, c.radius); }
    if (u.dead) { h.cd[c.key] = 0; t.left = 0; sim.ev({ type: 'bereit', id: h.id, key: c.key }); }
  },
  land(sim, t) { const { h, p, c } = t; if (h.dead) return; const l = FX.circle(sim, h, { ...p, at: 'self' }, c); sim.effect(h, c, l, h.x, h.z, c.radius); },
  stampStrike(sim, t) { const { h, p, c } = t; if (h.dead || h.m.stun) { t.left = 0; return; } const l = FX.circle(sim, h, { ...p, at: 'self', amt: p.share ?? 1 }, c); sim.effect(h, c, l, h.x, h.z, c.radius); if (t.left <= 1 && p.leap) FX.leap(sim, h, p.leap, c); },
  healTarget(sim, t) { sim.heal(t.c.target, t.c.amount, t.h); },
  strikeTarget(sim, t) { if (!t.c.target.dead) strike(sim, t.h, t.p, t.c, t.c.target, t.h.x, t.h.z); },
  unbury(sim, t) { const { h, p, c } = t, u = c.target; if (h.dead || u.dead) return; for (const v of [h, u]) for (const b of v.buffs) if (b.id === 'buried') { b.until = 0; v.dirty = true; } sim.recalc(u); u.m.invul = 0; let d = p.dist; while (d > 0.5 && !walkable(h.x + c.dx * d, h.z + c.dz * d, sim.bridge.c, sim.bridge.s, 0.7)) d -= 0.5; sim.teleport(h, h.x + c.dx * d, h.z + c.dz * d); sim.teleport(u, h.x + c.dx * (h.radius + u.radius), h.z + c.dz * (h.radius + u.radius)); strike(sim, h, p, c, u, h.x, h.z); sim.effect(h, { ...c, key: c.key }, [u.id], h.x, h.z, c.radius); },
  multiStrike(sim, t) { // jeder Einschlag sucht zufällig einen Gegner im Kreis und trifft alle um ihn herum; ohne Gegner geht er in den Boden
    const { h, p, c } = t, near = foes(sim, h, c.tx, c.tz, c.radius).filter(u => !u.m.invul); let x = c.tx, z = c.tz;
    if (near.length) { const u = near[Math.floor(sim.rng.next() * near.length)]; x = u.x; z = u.z; } else if (t.n > 0) { const a = sim.rng.next() * TAU, r = Math.sqrt(sim.rng.next()) * (c.radius - 2); x += cos(a) * r; z += sin(a) * r; }
    const l = foes(sim, h, x, z, p.strike || 4); for (const u of l) strike(sim, h, p, c, u, x, z); sim.effect(h, c, l.map(u => u.id), x, z, p.strike || 4);
  },
  flurryStrike(sim, t) { // springt zu einem zufälligen Gegner im Umkreis und trifft alle direkt um ihn
    const { h, p, c } = t; if (h.dead) { t.left = 0; return; }
    const near = foes(sim, h, h.x, h.z, c.radius).filter(u => !u.m.invul && !u.fixed); if (!near.length) return sim.effect(h, c, [], h.x, h.z, p.strike);
    const u = near[Math.floor(sim.rng.next() * near.length)], x = u.x, z = u.z, k = u.radius + h.radius + 0.1, l = Math.sqrt((x - h.x) * (x - h.x) + (z - h.z) * (z - h.z)) || 1;
    if (!h.m.leash) { const o = h.order; sim.teleport(h, x + (x - h.x) / l * k, z + (z - h.z) / l * k); h.order = o; } sim.face(h, x, z); const hit = foes(sim, h, x, z, p.strike); for (const v of hit) strike(sim, h, p, c, v, x, z); sim.effect(h, c, hit.map(v => v.id), x, z, p.strike);
  },
};
export function dashHit(sim, h) { const d = h.dash, l = foes(sim, h, h.x, h.z, d.c.radius).filter(u => !d.hit.includes(u.id)); for (const u of l) { d.hit.push(u.id); strike(sim, h, d.p, d.c, u, h.x - d.vx * 0.02, h.z - d.vz * 0.02); } }
