// Alles außer Fähigkeiten: Treffer, Schüsse, Einschläge, Tod, Heilung, Aufstieg, Kaserne, Brücke, Mitte, Verstärkungen an Einheiten.
import { rnd, heightAt as H, PALETTES as P, paletteForRace, WHITE } from './core.js';
import { BILD } from '../zauber/malerei.js';
import { FX } from './particles.js';
import { TUBE } from './shapes.js';
import { pop, rubble, HIT } from './abilities.js';
import { BEFEHLE } from './voelker.js';
const TAU = Math.PI * 2, WOODCOL = [.13, .085, .05];

export const EVENTS = {
  ...BEFEHLE,
  hit(a, e, sim) { // Metallfunken im Nahkampf; Fernkampf macht 'impact', Zauber machen ihre eigene Wirkung
    if (a.wucht && e.dtype !== 'Magic' || e.spell || !a.visible(e.x, e.z)) return; const u = sim.units.get(e.id), v = sim.units.get(e.target); if (!u) return; const dx = u.x - e.x, dz = u.z - e.z, l = Math.hypot(dx, dz); if (l > 3.6 + u.radius) return;
    const big = u.radius >= .8 || u.kind === 'hero', cost = big ? 1.6 : 1; if (!a.spend(cost, big || e.crit)) return; const k = (v?.radius ?? .5) / (l || 1), x = e.x + dx * k, z = e.z + dz * k, y = H(x, z) + (u.kind === 'hero' ? 1.35 : 1.15) + rnd(-.15, .25), magic = e.dtype === 'Magic', pal = magic ? a.palOf(u.type, u.team) : P.steel, t = a.t;
    a.p.one(FX.hit, x, y, z, pal, big ? .34 : .2, big ? .75 : .46, .10, t, Math.random() * 6); a.p.burst(FX.spark, x, y, z, big ? 7 : 4, pal, big ? 1.15 : .8, 0, -dx, -dz, .45, .05, t);
    if (e.crit) { a.p.one(FX.flare, x, y + .1, z, P.blood, 1.0, .25, .17, t); a.p.one(FX.slash, x, y, z, P.blood, .5, 1.7, .15, t, rnd(-1, 1)); a.light(t, x, z, 3, P.blood.mid, 3, .25); }
    if (big && u.radius >= .8 && u.kind !== 'hero') { a.p.burst(FX.dust, x, H(x, z) + .2, z, 3, P.steel, 1, 0, 0, 0, 1, .4, t); if (u.radius > 1.1) { a.d.shock(t, x, z, 2.2, .3, P.steel, .7, .8); a.d.cracks(t, x, z, 1.4, 3, P.steel, .3); rubble(a, t, x, z, 4, 5, .12, P.steel, 0); a.shake(.08, x, z); } }
    else if (Math.random() < .18) a.p.burst(FX.dust, x, H(x, z) + .1, z, 1, P.steel, .7, 0, 0, 0, 1, .3, t);
  },
  swing(a, e, sim) { // Schwungbogen nur bei Helden im Nahkampf
    if (a.wucht) return; const u = sim.units.get(e.id); if (!u || u.kind !== 'hero' || !a.visible(u.x, u.z)) return; const def = sim.data?.heroes?.[u.type]; if ((def?.Range ?? 2) > 4) return; const pal = a.heroPal(u), s = u.attackSeq % 2 ? 1 : -1, x = u.x, z = u.z, y = H(x, z) + 1.25, d = Math.max(0, (u.attackHit || .4) - .13);
    a.s.arcs.add(a.t + d, x, y, z, Math.atan2(u.dx, u.dz), .12, 2.25, .62, -1.35 * s, 2.7 * s, .26, pal, .9, .38 * s, .05);
  },
  shoot(a, e, sim) {
    const q = a.proj.launched(e, sim); if (!q || !a.visible(q.x, q.z)) return; const v = a.proj.v, t = a.t, l = Math.hypot(q.tx - q.x, q.tz - q.z) || 1, dx = (q.tx - q.x) / l, dz = (q.tz - q.z) / l, pal = a.palOf(q.type, q.team, q.kind);
    if (q.kind === 'cannonball') { a.p.one(FX.burst, v.x + dx * .4, v.y, v.z + dz * .4, P.earth, .5, 1.15, .11, t, Math.random() * 6); a.p.burst(FX.fire, v.x + dx * .5, v.y, v.z + dz * .5, 2, P.earth, .55, 0, dx, dz, .1, .1, t); a.p.burst(FX.smoke, v.x + dx * .6, v.y, v.z + dz * .6, 4, P.earth, .9, .02, dx, dz, .2, .15, t); a.p.burst(FX.sparkBig, v.x, v.y, v.z, 8, P.earth, .9, 0, dx, dz, .12, .05, t); a.light(t, v.x + dx, v.z + dz, 6, P.earth.mid, 5, .3); a.p.burst(FX.dust, q.x, H(q.x, q.z) + .2, q.z, 3, P.steel, 1, 0, 0, 0, 1, .8, t); a.shake(.05, q.x, q.z); }
    else if (q.kind === 'magic' || q.kind === 'fire') { if (a.spend(.6)) a.p.one(FX.burst, v.x, v.y, v.z, pal, .15, .5, .1, t, Math.random() * 6); }
    else if (q.kind === 'towerbolt') a.p.one(FX.burst, v.x, v.y, v.z, a.teamPal[q.team] || pal, .25, .7, .1, t, Math.random() * 6);
  },
  impact(a, e, sim) {
    const { x, z } = e; if (!a.visible(x, z)) return; const q = sim.projectiles.get(e.proj), t = a.t, dx = q ? q.x - (q.sx ?? q.px) : 0, dz = q ? q.z - (q.sz ?? q.pz) : 0, l = Math.hypot(dx, dz) || 1, g = H(x, z), y = g + 1.15, pal = a.palOf(q?.type, q?.team, e.kind);
    if (a.wucht && e.kind !== 'cannonball' && e.kind !== 'magic' && e.kind !== 'fire') return;
    if (e.kind === 'cannonball') { const E = P.earth, yy = g + .6; a.p.one(FX.burst, x, yy, z, E, .7, 1.9, .12, t, Math.random() * 6); a.p.burst(FX.fire, x, yy, z, 3, E, 1.05, 0, 0, 0, 1, .4, t); a.p.burst(FX.sparkBig, x, g + .3, z, a.wucht ? 6 : 14, E, 1.1, 0, 0, 0, 1, .3, t); if (a.wucht) { a.d.scorch(t, x, z, 2.1, 9, E, 1.4, 1); a.light(t, x, z, 7, E.mid, 7, .5); return; } a.p.burst(FX.blackSmoke, x, yy + .4, z, 2, E, .85, .08, 0, 0, 1, .4, t); a.p.burst(FX.dust, x, g + .2, z, 7, E, 1.3, 0, 0, 0, 1, .6, t); rubble(a, t, x, z, 8, 7, .16, E, .9); a.d.shock(t, x, z, 2.7, .3, E, 1.2, .9); a.d.scorch(t, x, z, 2.1, 9, E, 1.4, 1); a.d.cracks(t, x, z, 1.9, 6, E, 1.6, .08, 1.6); a.light(t, x, z, 7, E.mid, 7, .5); a.shake(.13, x, z); return; }
    if (!a.spend(.8)) return;
    if (e.kind === 'magic' || e.kind === 'fire') { a.p.one(FX.burst, x, y, z, pal, .3, .95, .12, t, Math.random() * 6); a.p.burst(e.kind === 'fire' ? FX.ember : FX.spark, x, y, z, 7, pal, .9, 0, 0, 0, 1, .1, t); a.light(t, x, z, 3, pal.mid, 3, .28); a.d.shock(t, x, z, 1.1, .25, pal, .8, .5); if (e.kind === 'fire') a.p.burst(FX.fire, x, y, z, 1, pal, .6, 0, 0, 0, 1, 0, t); }
    else { a.p.one(FX.hit, x, y, z, P.steel, .18, .42, .1, t, Math.random() * 6); a.p.burst(FX.spark, x, y, z, e.kind === 'axe' ? 5 : 3, P.steel, .8, 0, -dx / l, -dz / l, .4, .05, t); if (e.kind === 'axe' || e.kind === 'towerbolt') a.p.burst(FX.dust, x, g + .2, z, 1, P.steel, .7, 0, 0, 0, 1, .2, t); }
  },
  death(a, e) {
    if (e.flut) return; // wen die Flut holt, der versinkt: keine Lichtsäule und kein Staub über dem Wasser
    const { x, z } = e; if (!a.visible(x, z)) return; const g = H(x, z), t = a.t; if (e.kind === 'summon' || e.clone) { const pal = e.clone ? P.spirit : a.palOf(e.utype, e.team); a.p.burst(FX.wisp, x, g + .7, z, 4, pal, 1, 0, 0, 0, 1, .3, t); a.p.burst(FX.ember, x, g + .6, z, 8, pal, 1, 0, 0, 0, 1, .4, t); a.p.burst(FX.smoke, x, g + .6, z, 2, pal, .7, 0, 0, 0, 1, .2, t); return; }
    if (e.kind === 'hero') { const T = a.teamPal[e.team]; a.d.shock(t, x, z, 5.5, .6, T, 1.4, 1.8); a.s.tubes.add(TUBE.BEAM, t + .1, x, z, 1.1, .5, 11, .9, T, 1.3); a.d.rune(t, x, z, 2.2, 1.6, a.raceP(e.race), 1.4, .5, .15, .6, .5); a.p.burst(FX.ember, x, g + .8, z, 24, T, 1.3, 0, 0, 0, 1, .7, t); a.p.burst(FX.dust, x, g + .2, z, 9, T, 1.4, 0, 0, 0, 1, .5, t); a.p.one(FX.flare, x, g + 1.4, z, T, 1.8, .4, .25, t); a.light(t, x, z, 9, T.mid, 5, .8); a.shake(.2, x, z); return; }
    const big = /Cannon|WarBeast|Siege|Ogre|Knight|Rider|TentOx|HarpoonCrab|Mastodon|WolfBlade/.test(e.utype); const d = big ? .45 : .30; if (!a.spend(.7, big)) return; // Staub, wenn der Körper aufschlägt
    if (!a.wucht) a.p.burst(FX.dust, x, g + .15, z, big ? 6 : 3, P.steel, big ? 1.4 : .85, d, 0, 0, 1, big ? .8 : .35, t); if (big && !a.wucht) { a.d.dustRing(t + d, x, z, 1.6, 2.5); a.p.burst(FX.chip, x, g + .2, z, 5, P.steel, 1, d, 0, 0, 1, .5, t); } if (/Cannon/.test(e.utype)) { a.p.burst(FX.fire, x, g + .7, z, 2, P.earth, .9, .05, 0, 0, 1, .3, t); a.p.burst(FX.blackSmoke, x, g + 1, z, 3, P.earth, .9, .1, 0, 0, 1, .4, t); }
  },
  spawn(a, e, sim) {
    const u = sim.units.get(e.id); if (!u || !a.visible(u.x, u.z)) return; const T = a.teamPal[u.team], g = H(u.x, u.z), t = a.t; if (u.kind === 'hero') return a.beam(u.x, u.z, u.team, u.race, 1); if (u.kind !== 'soldier') return; if (!a.spend(1)) return;
    a.p.burst(FX.dust, u.x, g + .2, u.z, 3, T, .9, 0, 0, 0, 1, .4, t); a.d.shock(t, u.x, u.z, 1.3, .35, T, .9, .5); a.p.burst(FX.mote, u.x, g + .2, u.z, 2, T, .7, 0, 0, 0, 1, .5, t);
  },
  respawn(a, e, sim) { const u = sim.units.get(e.id); if (u) a.beam(u.x, u.z, u.team, u.race, 1.25); },
  levelup(a, e, sim) { const u = sim.units.get(e.id); if (!u || !a.visible(u.x, u.z)) return; const { x, z } = u, g = H(x, z), t = a.t, G = P.holy; a.m.scheibe(t, x, z, BILD.siegel, 1.9, .05, 1.2, { rot: 0, a: .8, g: 1.2, add: .6, zeiger: .25, aus: .45 }); a.s.tubes.add(TUBE.BEAM, t, x, z, 1.05, .8, 6.5, .75, G, 1.05); a.d.shock(t, x, z, 3, .45, G, 1.1, 1.0); a.p.burst(FX.mote, x, g + .2, z, 14, G, 1.1, 0, 0, 0, 1, 1, t); a.p.one(FX.mote, x, g + 2.8, z, G, .4, .55, .8, t, 0, 0, 0, .9, 0, 55); a.light(t, x, z, 5, G.mid, 2.6, .8); },
  gold(a, e, sim) { if (e.x === undefined || !a.isMine(e.slot, sim) || e.amount < 5 || !a.visible(e.x, e.z) || !a.spend(.6)) return; const g = H(e.x, e.z), t = a.t, n = e.amount > 150 ? 6 : e.amount > 60 ? 2 : 1; a.p.burst(FX.coin, e.x, g + 1.2, e.z, n, P.holy, n > 3 ? 1.3 : 1, .1, 0, 0, 1, .1, t); a.p.one(FX.flare, e.x, g + 2.1, e.z, P.holy, .32, .1, .2, t + .34, Math.random()); },
  heal(a, e, sim) { const u = sim.units.get(e.target); if (!u || !a.visible(u.x, u.z) || !a.spend(.8)) return; const g = H(u.x, u.z), n = a.palOf(u.type, u.team); a.p.burst(FX.mote, u.x, g + .7, u.z, 2, P.holy, .75, 0, 0, 0, 1, .4, a.t); },
  upgrade(a, e, sim) { const p = sim.players[e.slot], b = p && sim.barracks.find(q => q.slot === e.slot); if (!b || !a.visible(b.x, b.z)) return; const T = a.teamPal[b.team], t = a.t, tier = e.what === 'Tier', g = H(b.x, b.z); a.d.shock(t, b.x, b.z, tier ? 10 : 7.5, .6, T, 1.2, 2); a.p.burst(FX.mote, b.x, g + 1, b.z, tier ? 26 : 12, P.holy, 1.6, 0, 0, 0, 1, 5, t); if (tier) { a.s.tubes.add(TUBE.BEAM, t, b.x, b.z, 5.5, 4.5, 12, 1.0, P.holy, .9); a.p.burst(FX.dust, b.x, g + .5, b.z, 14, P.steel, 2.2, 0, 0, 0, 1, 6, t); a.light(t, b.x, b.z, 14, P.holy.mid, 3, .9); } },
  barracksHit(a, e, sim) { // x,z ist der Angreifer: Treffer sitzt auf der Mauer
    const b = sim.get?.(e.id) ?? sim.barracks.find(q => q.id === e.id); if (!b || !a.visible(b.x, b.z) || !a.spend(1.1)) return; const dx = e.x - b.x, dz = e.z - b.z, l = Math.hypot(dx, dz) || 1, r = 5.2, an = Math.atan2(dz, dx) + rnd(-.12, .12), x = b.x + Math.cos(an) * r, z = b.z + Math.sin(an) * r, y = H(x, z) + rnd(.9, 2.6), t = a.t, heavy = e.dmg > 90; a.p.one(FX.hit, x, y, z, P.steel, .25, .6, .1, t, Math.random() * 6); a.p.burst(FX.chip, x, y, z, heavy ? 8 : 3, P.steel, 1.1, 0, dx, dz, .3, .1, t); a.p.burst(FX.dust, x, y, z, heavy ? 4 : 1, P.steel, heavy ? 1.2 : .8, 0, dx, dz, .4, .2, t); if (heavy) { a.p.burst(FX.fire, x, y, z, 1, P.earth, .8, 0, 0, 0, 1, .2, t); a.shake(.05, x, z); }
  },
  barracksDown(a, e) { const { x, z } = e, g = H(x, z), t = a.t, E = P.earth; // Einsturz in mehreren Schlägen
    for (let i = 0; i < 7; i++) { const an = i * 2.4, r = i ? rnd(1.5, 4.8) : 0, px = x + Math.cos(an) * r, pz = z + Math.sin(an) * r, d = i * .13; a.p.burst(FX.fireBig, px, g + rnd(1, 3.5), pz, 2, E, 1.05, d, 0, 0, 1, .5, t); a.p.one(FX.burst, px, g + 1.8, pz, E, 1.2, 3.2, .13, t + d, i); a.light(t + d, px, pz, 13, E.mid, 7, .6); a.p.burst(FX.sparkBig, px, g + 1.5, pz, 10, E, 1.5, d, 0, 0, 1, .5, t); rubble(a, t + d, px, pz, 9, 11, .38, E, 1.2, Math.cos(an) * .3, Math.sin(an) * .3, i % 2 ? undefined : WOODCOL); a.shakeAt(d, .3, x, z); }
    a.d.shock(t, x, z, 15, .7, E, 1.6, 4); a.d.shock(t + .4, x, z, 11, .6, E, .9, 3); a.d.cracks(t, x, z, 9.5, 24, E, 2.2, .3, .5); a.d.scorch(t, x, z, 9, 60, E, 1.2, 1.1); a.p.burst(FX.blackSmoke, x, g + 2, z, 12, E, 2.4, .3, 0, 0, 1, 4, t); a.p.burst(FX.dust, x, g + .5, z, 22, E, 2.8, .1, 0, 0, 1, 5, t); a.addFire(x - 2, g + .3, z + 1, 1.7, 20); a.addFire(x + 2.4, g + .3, z - .6, 1.4, 24); a.addFire(x + .4, g + .3, z + 2.8, 1.1, 16); },
  bridge(a, e) { const t = a.t, S = P.storm; if (e.state === 'warn') { for (let i = 0; i < 10; i++) { a.d.shock(t + i, 0, 0, 16, .8, S, i > 6 ? 1.3 : .8, 2, .75); a.light(t + i, 0, 0, 18, S.mid, i > 6 ? 1.6 : .9, .8); } } else if (e.state === 'turn') { a.d.shock(t, 0, 0, 17, .7, S, 1.4, 4); for (let i = 0; i < 16; i++) { const an = i / 16 * TAU; a.p.burst(FX.dust, Math.cos(an) * 15.8, .2, Math.sin(an) * 15.8, 2, P.steel, 1.6, rnd(0, 1.2), 0, 0, 1, .4, t); } a.shake(.25, 0, 0); } else { a.d.shock(t, 0, 0, 16, .5, S, 1.1, 2, .6); a.shake(.18, 0, 0); } },
  center(a, e) { if (e.team < 0) return; const T = a.teamPal[e.team], t = a.t; a.d.shock(t, 0, 0, 14, .9, T, 1.5, 4, .2); a.d.shock(t + .18, 0, 0, 14, .9, T, .9, 3, .2); a.d.put(9, 0, 0, 0, 14 / .96, 14 / .96, t, 2.0, T.hot, T.mid, .9, 48, .2, 1.2, .01, WHITE, 0, .07); a.s.tubes.add(TUBE.BEAM, t, 0, 0, 1.7, 1.2, 9, .9, T, .5); a.light(t, 0, 0, 11, T.mid, .8, .8); } /* war 3,3 breit und dreimal so hell: färbte bei naher Kamera alle Kämpfer gelb */,
  siege(a, e, sim) { const u = sim.units.get(e.id); if (!u) return; const T = a.teamPal[u.team], g = H(u.x, u.z), t = a.t; a.p.burst(FX.dust, u.x, g + .2, u.z, 9, T, 1.6, 0, 0, 0, 1, 1, t); a.d.shock(t, u.x, u.z, 4, .5, T, 1.3, 1.4); },
  streak(a, e, sim) { const u = sim.units.get(sim.players[e.slot]?.heroId); if (!u || !a.visible(u.x, u.z)) return; const T = a.teamPal[u.team]; a.p.burst(FX.ember, u.x, H(u.x, u.z) + .4, u.z, 16, T, 1.1, 0, 0, 0, 1, .7, a.t); a.d.shock(a.t, u.x, u.z, 3.2, .4, T, 1.3, 1.1, .1, 1); },
  finalPhase(a) { a.d.shock(a.t, 0, 0, 40, 1.4, P.blood, 1.4, 9); a.shake(.25, 0, 0); },
};
/** Rückkehr des Helden: Lichtsäule mit Volkszeichen */
export function beam(a, x, z, team, race, k) { if (!a.visible(x, z)) return; const T = a.teamPal[team], R = a.raceP(race), g = H(x, z), t = a.t; a.d.rune(t, x, z, 2.7 * k, 1.9, R, 1.6, .7, .15, .6, .5); a.s.tubes.add(TUBE.BEAM, t, x, z, 1.4 * k, 1.1 * k, 13, 1.0, T, 1.3); a.s.tubes.add(TUBE.BEAM, t + .05, x, z, .7, .4, 14, .7, R, 1.5); a.d.shock(t + .1, x, z, 5 * k, .55, T, 1.4, 1.6); pop(a, t + .06, x, g + .8, z, 1.7, R, 5); a.p.burst(FX.mote, x, g + .2, z, 18, R, 1.2, .1, 0, 0, 1, 1.4, t); a.p.burst(FX.rune, x, g + .4, z, 5, R, 1, .1, 0, 0, 1, 1.3, t); a.light(t, x, z, 8, T.mid, 3.6, 1); }

// ---------- Dauerzeichen an Einheiten ----------
// form: Bodenzeichen (Marks), icon: Zelle über Helden, all: Zeichen auch über Soldaten, pal, fx(Teilchen je Sekunde)
export const BUFFS = {
  mark:      { form: 2, pal: P.nature, spin: .8, krone: .7 }, sleep: { form: 1, pal: P.nature, spin: -.5, blatt: .35 }, swarm: { form: 1, pal: P.nature, spin: .4, blatt: 7 }, lure: { form: 2, pal: P.undead, spin: -.8 }, taunt: { form: 2, pal: P.nature, spin: .3 },
  haste:     { form: 1, pal: P.holy, icon: 55, spin: 1.2, fx: FX.mote, rate: .7 },
  warcry:    { form: 1, pal: P.blood, icon: 68, spin: 1.2, fx: FX.ember, rate: 1 },
  bloodlust: { form: 1, pal: P.spirit, icon: 65, spin: 3.0, fx: FX.ember, rate: 2.2 },
  weaken:    { form: 2, pal: P.shadow, icon: 66, spin: .5 },
  slow:      { form: 3, pal: P.frostH, icon: 60 },
  stun:      { stars: true, pal: P.holy },
  sanctuary: { form: 4, pal: P.holy, icon: 61, spin: .4 },
  shield:    { form: 4, pal: P.frost, icon: 61, spin: .4 },
  regen:     { form: 1, pal: P.nature, icon: 54, spin: .6, fx: FX.mote, rate: .8 },
  root:      { form: 5, pal: P.nature, icon: 53, fx: FX.dust, rate: .5 },
  silence:   { form: 2, pal: P.shadow, icon: 70, spin: 0 },
  poison:    { form: 2, pal: P.undead, icon: 59, spin: .8, fx: FX.ember, rate: 2 },
  stampede:  { form: 1, pal: P.amber, icon: 68, spin: 1.6, fx: FX.dust, rate: 2.4 },
  shieldwall:{ form: 4, pal: P.tide, icon: 61, spin: 0 },
  rudel:     { form: 1, pal: P.salt, spin: 1.2, fx: FX.mote, rate: .5 },
  flutkraft: { form: 1, pal: P.tide, spin: .5 }, // Haldor: nach dem Wechsel der Gezeiten
  witterung: { pal: P.salt, fx: FX.dust, rate: 7 }, // Varga läuft auf einen verletzten Helden zu
  tau:       { form: 4, pal: P.tide, icon: 61, spin: .3 },
  dance:     { form: 1, pal: P.blood, spin: 9 },
};
