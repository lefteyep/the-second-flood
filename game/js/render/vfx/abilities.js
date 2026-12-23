// Fähigkeiten: Bausteine (blocks) nach Wirkungsart + Tabelle je Fähigkeit. Unbekannte Helden bekommen den Baustein ihrer Wirkungsart
// in der Farbpalette ihres Volks und sind damit sofort vollständig.
//   c: { t, x,z Held, tx,tz Ziel, dx,dz, R Radius, L Länge, T Vorwarnzeit, foe, targets, points, n Treffer der Serie, pal, sim, style }
import { rnd, heightAt, PALETTES as P, WHITE } from './core.js';
import { FX } from './particles.js';
import { TUBE } from './shapes.js';
const TAU = Math.PI * 2, H = heightAt, STONE = [.105, .092, .080], BURNT = [.045, .038, .034];
const yaw = c => Math.atan2(c.dx, c.dz);

const SHIELD = { ...FX.mote, cell: 61, power: 1.15, add: .55, c1: 'mid', c0: 'core', spin: 0 };
// ---------- wiederverwendbare Handgriffe ----------
/** Brocken fliegen, optional in Richtung dx,dz */
export function rubble(a, t, x, z, n, power, size, pal, glow = .5, dx = 0, dz = 0, col = STONE) { n = Math.ceil(n * a.p.density); for (let i = 0; i < n; i++) { const an = Math.random() * TAU, v = power * rnd(.35, 1); a.s.solid.fly(t, x + Math.cos(an) * .3, H(x, z) + .15, z + Math.sin(an) * .3, Math.cos(an) * v * .6 + dx * power * .6, rnd(.7, 1.35) * power, Math.sin(an) * v * .6 + dz * power * .6, size * rnd(.45, 1.1), col, glow, pal, rnd(1.2, 1.9)); } }
/** Zacken im Kreis, nach außen geneigt */
export function spikes(a, t, x, z, R, n, h, pal, life, lean = .45, wave = .10) { for (let i = 0; i < n; i++) { const an = (i + rnd(-.3, .3)) / n * TAU, r = R * rnd(.86, 1.02), k = rnd(.7, 1.2), c = Math.cos(an), s = Math.sin(an); a.s.solid.spike(t + wave * Math.random(), x + c * r, z + s * r, c * lean * rnd(.6, 1.3) + rnd(-.15, .15), s * lean * rnd(.6, 1.3) + rnd(-.15, .15), h * k, rnd(.8, 1.2), pal, life * rnd(.85, 1)); } }
/** heller, kurzer Kern: Stern + Blitzlicht am Boden */
export function pop(a, t, x, y, z, size, pal, light = 5) { a.p.one(FX.burst, x, y, z, pal, size * .7, size * 1.35, .13, t, Math.random() * 6); a.p.one(FX.core, x, y, z, pal, size, size * .5, .15, t); a.light(t, x, z, size * 5, pal.mid, light, .45); }
const unit = (a, c, id) => { const u = c.sim?.units.get(id); return u && a.visible(u.x, u.z) ? u : null; };
const forTargets = (a, c, f, max = 14) => { const l = c.targets; if (!l) return; const n = Math.min(l.length, max); for (let i = 0; i < n; i++) { const u = unit(a, c, l[i]); if (u) f(u, i); } };

// ---------- Vorwarnung je Form (Rand = exakte Trefferfläche) ----------
export const TELE = {
  circle(a, c) { a.d.circle(c.t, c.tx, c.tz, c.R, c.T, c.pal, c.foe); }, self(a, c) { a.d.circle(c.t, c.x, c.z, c.R, c.T, c.pal, c.foe); },
  cone(a, c) { a.d.cone(c.t, c.x, c.z, yaw(c), c.R, c.half, c.T, c.pal, c.foe); },
  line(a, c) { a.d.line(c.t, c.x, c.z, c.dx, c.dz, c.L, c.half, c.T, c.pal, c.foe); },
  spot(a, c) { a.d.circle(c.t, c.tx, c.tz, Math.min(c.R || 1.2, 1.6), c.T, c.pal, c.foe); },
  gather(a, c) { const y = H(c.x, c.z) + 1.5; for (let i = 0; i < 6; i++) a.p.orbit(FX.ember, c.x, y - .6, c.z, c.pal, 1.6, i / 6 * TAU, 7, 1.2, -1.5 / Math.max(.15, c.T), .10, Math.max(.15, c.T), c.t); a.light(c.t, c.x, c.z, 4, c.pal.mid, 1.4, c.T + .1); },
};

// ---------- Einschlag je Wirkungsart ----------
export const HIT = {
  nova(a, c, x = c.tx, z = c.tz, R = c.R) {
    const { t, pal } = c, y = H(x, z); pop(a, t, x, y + .7, z, 1.3 + R * .16, pal, 6); a.d.shock(t, x, z, R, .42, pal, 1.3, R * .30); a.s.tubes.add(TUBE.GUST, t, x, z, R * .35, R * .92, 1.3, .38, pal, 1.1);
    a.d.rune(t, x, z, R, .75, pal, 1.2, .8, .10, .4, .4); a.d.scorch(t, x, z, R * .75, 3.5, pal, .8, .7);
    if (c.style === 'spikes') spikes(a, t, x, z, R * .72, Math.round(R * 2.6), 1.5, pal, .85); else rubble(a, t, x, z, 6, 6, .16, pal, .4);
    a.p.burst(FX.sparkBig, x, y + .5, z, 16, pal, 1, 0, 0, 0, 1, .3, t); a.p.burst(FX.mote, x, y + .2, z, 12, pal, 1, .05, 0, 0, 1, R * .8, t); a.p.burst(FX.dust, x, y + .25, z, 8, pal, 1.2, 0, 0, 0, 1, R * .5, t); a.shake(.16, x, z);
  },
  cone(a, c) {
    const { t, x, z, pal, R, half } = c, y = H(x, z), w = yaw(c); a.d.shock(t, x + c.dx * .3, z + c.dz * .3, .1, .05, pal, 0);
    for (let i = 0; i < 3; i++) a.s.arcs.add(t + i * .045, x + c.dx * (.1 + i * .2), y + .55 + i * .25, z + c.dz * (.1 + i * .2), w, 0, R * (.62 + i * .06), R * (.30 - i * .05), -half * .98, half * 1.96, .30, pal, 1.5 - i * .3, 0, .55);
    const px = x + c.dx * R * .55, pz = z + c.dz * R * .55; pop(a, t, x + c.dx * 1.1, y + 1.1, z + c.dz * 1.1, 1.15, pal, 6); a.p.burst(FX.sparkBig, x + c.dx, y + 1, z + c.dz, 16, pal, 1.1, 0, c.dx, c.dz, half / Math.PI, .2, t); a.p.burst(FX.dust, x + c.dx, y + .25, z + c.dz, 12, pal, 1.2, .02, c.dx, c.dz, half / Math.PI, .4, t); a.light(t, px, pz, R * 1.5, pal.mid, 3, .4); a.shake(.18, x, z);
  },
  line(a, c) {
    const { t, x, z, dx, dz, L, half, pal } = c; a.d.rift(t, x, z, dx, dz, L, Math.max(half, L * .20), 4, pal, 1.8, .28, 1.0); const n = Math.round(L / 1.3);
    for (let i = 0; i < n; i++) { const f = (i + .5) / n, d = t + f * .26, px = x + dx * L * f, pz = z + dz * L * f, s = i % 2 ? 1 : -1, w = half * rnd(.25, .6); if (c.style === 'spikes') a.s.solid.spike(d, px - dz * s * w, pz + dx * s * w, -dz * s * .5 + dx * .3, dx * s * .5 + dz * .3, rnd(1.2, 2), 1, pal, 1); else a.s.solid.slab(d, px - dz * s * w, pz + dx * s * w, rnd(.4, .7), dz * s, -dx * s, rnd(.3, .7), STONE, .8, pal, rnd(.7, .95)); a.p.burst(FX.dust, px, H(px, pz) + .3, pz, 1, pal, 1.3, d - t, 0, 0, 1, half * .5, t); a.p.burst(FX.sparkBig, px, H(px, pz) + .3, pz, 2, pal, 1, d - t, 0, 0, 1, half * .4, t); if (i % 3 === 0) a.light(d, px, pz, 5, pal.mid, 4, .6); } a.shake(.3, x, z);
  },
  dash(a, c) {
    const { t, x, z, dx, dz, L, half, pal } = c, dur = L / 26; a.d.path(t, x, z, dx, dz, L, half, dur + .9, pal, 1.1, dur); const n = Math.round(L / 1.2);
    for (let i = 0; i < n; i++) { const f = i / n, px = x + dx * L * f, pz = z + dz * L * f, y = H(px, pz); a.p.burst(FX.dust, px, y + .25, pz, 1, pal, 1.25, f * dur, 0, 0, 1, half * .6, t); a.p.burst(FX.mote, px, y + .5, pz, 2, pal, 1, f * dur, dx, dz, .35, half * .6, t); }
    a.light(t, x + dx * L * .5, z + dz * L * .5, L * .55, pal.mid, 2.2, dur + .35); a.shake(.2, x, z);
  },
  chain(a, c) {
    const { t, pal, points: q } = c; if (!q?.length) return; let ax = c.x, ay = H(c.x, c.z) + 1.9, az = c.z, d = 0; const first = q.length > 1 && Math.hypot(q[0][0] - c.x, q[0][1] - c.z) < 1 ? 1 : 0;
    for (let i = first; i < q.length; i++) { const bx = q[i][0], bz = q[i][1], by = H(bx, bz) + 1.2; a.s.rib.bolt(t + d, ax, ay, az, bx, by, bz, .34 - .025 * i, pal, 1.5 - i * .08, .13, 5, 3, .15); a.p.burst(FX.sparkBig, bx, by, bz, 8, pal, .8, d, 0, 0, 1, .1, t); a.p.one(FX.burst, bx, by, bz, pal, .5, 1.0, .12, t + d, Math.random() * 6); a.light(t + d, bx, bz, 4.5, pal.mid, 5, .4); a.d.scorch(t + d, bx, bz, .9, 2.4, pal, 1.2, .8); a.d.shock(t + d, bx, bz, 1.5, .28, pal, .9, .6); ax = bx; ay = by; az = bz; d += .055; }
  },
  heal(a, c) {
    const { t, tx, tz, R, pal } = c, y = H(tx, tz); a.d.shock(t, tx, tz, R, .62, pal, 1.2, R * .42, .05); a.d.shock(t + .12, tx, tz, R * .8, .5, pal, .6, R * .2, .05); a.d.rune(t, tx, tz, R * .55, .95, pal, 1.35, .5, .12, .45, .25); a.s.tubes.add(TUBE.BEAM, t, tx, tz, .95, .75, 7, .55, pal, 1.0); a.light(t, tx, tz, R * 1.2, pal.mid, 2.4, .7); a.p.burst(FX.mote, tx, y + .2, tz, 20, pal, 1.1, .04, 0, 0, 1, R * .8, t);
    forTargets(a, c, u => { const g = H(u.x, u.z), d = Math.hypot(u.x - tx, u.z - tz) / R * .3; a.s.tubes.add(TUBE.BEAM, t + d, u.x, u.z, .42, .30, 3.2, .42, pal, .9); a.p.burst(FX.mote, u.x, g + .5, u.z, 3, pal, 1, d, 0, 0, 1, .4, t); a.d.shock(t + d, u.x, u.z, .95, .35, pal, 1, .4); });
  },
  buff(a, c, x = c.tx, z = c.tz) {
    const { t, R, pal } = c, y = H(x, z); a.d.shock(t, x, z, R, .55, pal, 1.15, R * .22); a.d.shock(t + .1, x, z, R * .72, .45, pal, .7, R * .15); a.d.rune(t, x, z, Math.min(3, R * .4), .8, pal, 1.4, .8, .08, .4, .4); a.p.one(FX.flare, x, y + 2.6, z, pal, 1.2, .3, .2, t); a.light(t, x, z, R * .8, pal.mid, 2.4, .5); a.s.tubes.add(TUBE.GUST, t, x, z, .8, R * .45, 1.4, .4, pal, 1);
    forTargets(a, c, u => { const d = Math.hypot(u.x - x, u.z - z) / R * .3, g = H(u.x, u.z); a.p.one(FX.mote, u.x, g + 1.2, u.z, pal, .34, .26, .55, t + d, 0, 0, 0, 2.4, 0, c.cell ?? 55); a.d.shock(t + d, u.x, u.z, .9, .3, pal, .9, .4); });
  },
  strike(a, c) {
    const { t, tx: x, tz: z, R, pal } = c, y = H(x, z); a.s.rib.bolt(t, x + rnd(-2, 2), y + 13, z - 3 + rnd(-1, 1), x, y, z, .42, pal, 1.8, .075, 7, 3, .14); a.s.tubes.add(TUBE.BEAM, t, x, z, 1.0, .5, 9, .38, pal, 1.4); pop(a, t, x, y + .5, z, 1.9, pal, 9);
    a.d.shock(t, x, z, R, .36, pal, 1.35, R * .35); a.d.cracks(t, x, z, R * .72, 3.2, pal, 2.4, .10, 1.7); a.d.scorch(t, x, z, R * .6, 4, pal, 1.2, 1); a.p.burst(FX.sparkBig, x, y + .3, z, 18, pal, 1.1, 0, 0, 0, 1, .3, t); rubble(a, t, x, z, 5, 7, .17, pal, .6); a.p.burst(FX.dust, x, y + .2, z, 7, pal, 1.2, .03, 0, 0, 1, 1, t); a.shake(.2, x, z);
  },
  summon(a, c) {
    const { t, tx: x, tz: z, pal } = c, y = H(x, z); a.d.rune(t, x, z, 2.3, 1.6, pal, 1.7, .9, .12, .6, .7); a.d.shock(t, x, z, 3, .38, pal, 1.2, 1.1); a.s.tubes.add(TUBE.BEAM, t, x, z, .9, .6, 5, .45, pal, 1.2); pop(a, t, x, y + .5, z, 1.3, pal, 6); rubble(a, t, x, z, 7, 5.5, .15, pal, .6); a.d.cracks(t, x, z, 1.9, 4, pal, 2, .1, .8); a.p.burst(FX.dust, x, y + .2, z, 8, pal, 1, 0, 0, 0, 1, .6, t); a.p.burst(FX.rune, x, y + .3, z, 5, pal, 1, .05, 0, 0, 1, 1.2, t);
  },
  blink(a, c) {
    const { t, x, z, pal } = c, R = Math.max(c.R, 1.5), o = c.from, y = H(x, z); if (o && Math.hypot(o.x - x, o.z - z) > 1) { a.s.rib.arc(t - .02, .34, o.x, H(o.x, o.z) + 1.1, o.z, x, y + 1.1, z, 1.7, .05, .34, pal, 1.5, .10); a.p.burst(FX.smoke, o.x, H(o.x, o.z) + .8, o.z, 3, pal, .7, 0, 0, 0, 1, .3, t); a.d.dustRing(t, o.x, o.z, 1.3, .8); }
    const w = Math.random() * 6; a.s.arcs.add(t + .04, x, y + 1.1, z, w, .5, R * .95, .55, -1.5, 3.0, .24, pal, 1.9, .5, .1); a.s.arcs.add(t + .11, x, y + 1.1, z, w + .4, -.5, R * .95, .55, 1.5, -3.0, .24, pal, 1.9, -.5, .1); for (const k of [-1, 1]) { a.p.one(FX.slash, x, y + 1.2, z, pal, 1.5, 3.7, .2, t + .06 + (k > 0 ? .07 : 0), k * .72); } a.d.shock(t + .05, x, z, Math.max(2.4, R), .38, pal, 1.5, R * .5); a.d.cracks(t + .08, x, z, 1.8, 1.6, pal, 1.8, .06, 2.4); pop(a, t + .05, x, y + 1, z, .9, pal, 5); a.p.burst(FX.sparkBig, x, y + 1, z, 12, pal, .9, .05, 0, 0, 1, .2, t); a.p.burst(FX.dust, x, y + .2, z, 6, pal, 1, .05, 0, 0, 1, .5, t); a.shake(.1, x, z);
  },
  clones(a, c) { const { t, pal } = c; const puff = (x, z) => { const y = H(x, z); a.p.burst(FX.wisp, x, y + .9, z, 5, pal, 1, 0, 0, 0, 1, .4, t); a.p.burst(FX.smoke, x, y + .7, z, 3, pal, .75, 0, 0, 0, 1, .3, t); a.d.rune(t, x, z, 1.9, .95, pal, 1.8, 2.4, .08, .4, .5); a.d.shock(t, x, z, 2.6, .4, pal, 1.4, 1); a.s.tubes.add(TUBE.BEAM, t, x, z, .75, .35, 3.6, .42, pal, 1.2); for (const k of [-1, 1]) a.p.one(FX.slash, x, y + 1.2, z, pal, .8, 2.6, .18, t + .04, k * 1.1); a.p.burst(FX.ember, x, y + .6, z, 6, pal, 1, 0, 0, 0, 1, .4, t); }; puff(c.x, c.z); if (c.sim) for (const u of c.sim.units.values()) if (u.clone && u.team === c.team && Math.hypot(u.x - c.x, u.z - c.z) < 6) { puff(u.x, u.z); const g = H(c.x, c.z) + 1; a.s.rib.arc(t - .02, .26, c.x, g, c.z, u.x, g, u.z, .5, .05, .3, pal, 1.3, .08); } a.light(t, c.x, c.z, 5, pal.mid, 3, .5); },
  flurry(a, c) {
    const { t, x, z, R, pal, n } = c, y = H(x, z), w = n * 2.4; a.s.arcs.add(t, x, y + .9 + (n % 3) * .3, z, w, rnd(-.12, .12), R * .86, R * .26, 0, (n % 2 ? 1 : -1) * 3.6, .32, pal, 1.35, rnd(-.12, .12), .10);
    forTargets(a, c, (u, i) => { const g = H(u.x, u.z) + 1.1, r = rnd(-1, 1) + (n % 2 ? .8 : 2.3); a.p.one(FX.slash, u.x, g, u.z, pal, .5, 1.9, .15, t + i * .02, r); a.p.one(FX.slash, u.x, g, u.z, pal, .3, 1.2, .14, t + .05 + i * .02, r + 1.5); a.p.burst(FX.spark, u.x, g, u.z, 6, pal, 1.2, i * .02, 0, 0, 1, .1, t); a.light(t, u.x, u.z, 2.6, pal.mid, 3.4, .25); }, 5);
    if (!(n % 4)) a.p.burst(FX.dust, x, y + .2, z, 5, pal, 1, 0, 0, 0, 1, R * .6, t); a.shake(.06, x, z);
  },
  dispel(a, c) {
    const { t, tx: x, tz: z, R, pal } = c, y = H(x, z); a.d.rune(t, x, z, R, .8, pal, 1.25, -.7, .10, .4, .3); a.s.tubes.add(TUBE.BEAM, t, x, z, R * .40, R * .30, 9, .5, pal, .95); a.s.tubes.add(TUBE.BEAM, t, x, z, .8, .3, 11, .42, pal, 1.6); pop(a, t, x, y + .6, z, 1.6, pal, 7); a.d.shock(t, x, z, R, .4, pal, 1.2, R * .3); a.p.burst(FX.mote, x, y + .3, z, 16, pal, 1.2, .03, 0, 0, 1, R * .8, t); a.p.one(FX.flare, x, y + 1.2, z, pal, 2.4, .6, .22, t);
    forTargets(a, c, u => { const g = H(u.x, u.z); a.p.one(FX.flare, u.x, g + 1.4, u.z, pal, .8, .2, .22, t + .06); a.p.burst(FX.mote, u.x, g + .8, u.z, 2, pal, 1, .06, 0, 0, 1, .3, t); });
  },
  zoneStart() {}, // Flächen laufen über sim.zones
  shield(a, c) { HIT.buff(a, { ...c, cell: 61 }); },
};

// ---------- dauernde Flächen ----------
export const ZONE = {
  burn: {
    start(a, c, life) { const { t, x, z, R, pal } = c, y = H(x, z); a.d.floor(t, x, z, R, life, pal, .9); a.d.put(9, x, z, 0, R / .96, R / .96, t, life, c.foe ? a.ENEMY : a.FRIEND, pal.mid, 1.2, 28, .2, .5, .012, WHITE, 0, .07); a.d.shock(t, x, z, R, .5, pal, 1.4, R * .3); pop(a, t, x, y + .6, z, 2, pal, 7); a.s.tubes.add(TUBE.GUST, t, x, z, R * .3, R * .95, 1.8, .45, pal, 1.2); a.d.cracks(t, x, z, R * .6, life + 2, pal, 1.2, .3, .5); a.light(t, x, z, R * 1.35, pal.mid, 1.5, life, 1); rubble(a, t, x, z, 8, 7, .2, pal, 1, 0, 0, BURNT); a.p.burst(FX.fire, x, y + .8, z, 4, pal, 1.2, 0, 0, 0, 1, R * .4, t); a.shake(.3, x, z); },
    run(a, c, k, dt) { const { t, x, z, R, pal } = c; // Flammensaum am Rand, Mitte bleibt frei
      for (let i = a.count(58, dt); i--;) { const an = Math.random() * TAU, r = R * rnd(.92, .99), px = x + Math.cos(an) * r, pz = z + Math.sin(an) * r, s = rnd(.7, 1.25); a.p.one(FX.flame, px, H(px, pz), pz, pal, s, s * .8, rnd(.45, .75), t); }
      for (let i = a.count(7, dt); i--;) { const an = Math.random() * TAU, r = R * Math.sqrt(Math.random()) * .8, px = x + Math.cos(an) * r, pz = z + Math.sin(an) * r, s = rnd(.35, .6); a.p.one(FX.flame, px, H(px, pz), pz, pal, s, s * .7, rnd(.35, .55), t); }
      for (let i = a.count(26, dt); i--;) a.p.orbit(FX.ember, x, H(x, z) + rnd(.1, .8), z, pal, R * rnd(.3, .95), Math.random() * TAU, rnd(.8, 1.5), rnd(.8, 2.2), -.5, rnd(.04, .09), rnd(.8, 1.4), t);
      for (let i = a.count(3, dt); i--;) a.p.burst(FX.blackSmoke, x, H(x, z) + 1.4, z, 1, pal, .8, 0, 0, 0, 1, R * .8, t); },
  },
  sanctuary: {
    start(a, c, life) { const { t, x, z, R, pal } = c, y = H(x, z); a.d.rune(t, x, z, R, life, pal, 1.0, .12, .28, .5, .22); a.d.put(9, x, z, 0, R / .96, R / .96, t, life, c.foe ? a.ENEMY : a.FRIEND, pal.mid, 1.1, 1, .2, .5, 0, WHITE, 0, .08); a.s.tubes.add(TUBE.WALL, t, x, z, R, R, 2.9, life, pal, 1.7); a.d.shock(t, x, z, R, .5, pal, 1.3, R * .3); a.s.tubes.add(TUBE.BEAM, t, x, z, 1.6, 1.1, 10, .6, pal, 1.5); pop(a, t, x, y + .8, z, 2.2, pal, 7); a.light(t, x, z, R * 1.3, pal.mid, .9, life, 1); a.p.burst(FX.mote, x, y + .2, z, 26, pal, 1.2, .05, 0, 0, 1, R * .9, t); for (let i = 1; i < life - .8; i++) a.d.shock(t + i, x, z, R, .9, pal, .45, R * .08, .05); },
    run(a, c, k, dt) { const { t, x, z, R, pal } = c; for (let i = a.count(20, dt); i--;) { const an = Math.random() * TAU, r = R * rnd(.94, 1.0), px = x + Math.cos(an) * r, pz = z + Math.sin(an) * r; a.p.burst(FX.mote, px, H(px, pz) + .2, pz, 1, pal, .8, 0, 0, 0, 1, 0, t); } },
  },
  frost: {
    start(a, c, life) { const { t, x, z, R, pal } = c; a.d.ice(t, x, z, R, life, pal, 1); a.d.rune(t, x, z, R, life, pal, .8, .15, .25, .5, .2); a.d.shock(t, x, z, R, .5, pal, 1.2, R * .3); spikes(a, t, x, z, R * .95, Math.round(R * 2.5), .9, pal, life, .6, .3); a.light(t, x, z, R * 1.2, pal.mid, .9, life, 1); },
    run(a, c, k, dt) { const { t, x, z, R, pal } = c; for (let i = a.count(18, dt); i--;) a.p.orbit(FX.mote, x, H(x, z) + rnd(.2, 1.6), z, pal, R * rnd(.4, 1), Math.random() * TAU, rnd(.7, 1.3), rnd(-.2, .5), 0, rnd(.06, .12), rnd(.9, 1.5), t); },
  },
  magic: {
    start(a, c, life) { const { t, x, z, R, pal } = c; a.d.rune(t, x, z, R, life, pal, 1.1, .2, .25, .5, .35); a.d.put(9, x, z, 0, R / .96, R / .96, t, life, c.foe ? a.ENEMY : a.FRIEND, pal.mid, 1.1, 24, .2, .5, .02, WHITE, 0, .07); a.d.shock(t, x, z, R, .5, pal, 1.2, R * .3); a.light(t, x, z, R * 1.2, pal.mid, 1.1, life, 1); pop(a, t, x, H(x, z) + .7, z, 1.8, pal, 6); },
    run(a, c, k, dt) { const { t, x, z, R, pal } = c; for (let i = a.count(20, dt); i--;) a.p.orbit(FX.mote, x, H(x, z) + rnd(.1, .6), z, pal, R * rnd(.3, .95), Math.random() * TAU, rnd(.6, 1.2), rnd(.6, 1.6), -.3, rnd(.08, .15), rnd(.8, 1.4), t); for (let i = a.count(3.5, dt); i--;) a.p.burst(FX.rune, x, H(x, z) + .2, z, 1, pal, 1, 0, 0, 0, 1, R * .8, t); for (let i = a.count(3, dt); i--;) { const an = Math.random() * TAU, r = R * .8 * Math.sqrt(Math.random()); a.p.burst(FX.wisp, x + Math.cos(an) * r, H(x, z) + .4, z + Math.sin(an) * r, 1, pal, .8, 0, 0, 0, 1, 0, t); } },
  },
};

// ---------- Tabelle ----------
export const TABLE = {
  HE_Captain_Q: { pal: P.steel, tele: TELE.cone, hit(a, c) { HIT.cone(a, c); const y = H(c.x, c.z); a.p.one(SHIELD, c.x + c.dx * 1.2, y + 1.3, c.z + c.dz * 1.2, P.holy, .8, 1.7, .26, c.t, 0, 0, c.dx * 8, .3, c.dz * 8); } }, // Schildbild fliegt mit
  HE_Captain_W: { pal: P.holy, tele: TELE.gather, cell: 55, hit(a, c) { HIT.buff(a, c, c.x, c.z); a.s.falcon.add(c.t, c.x - c.dx * 1.2, c.z - c.dz * 1.2, c.dx, c.dz, 3.1, 2.6, .8, 5.2, c.pal, 1.25); a.p.burst(FX.mote, c.x, H(c.x, c.z) + 1, c.z, 12, c.pal, 1.2, 0, 0, 0, 1, 1.2, c.t); } },
  HE_Captain_E: { pal: P.holy, aura: 6 },
  HE_Captain_R: { pal: P.holy, tele: TELE.line, hit(a, c) { HIT.dash(a, c); const { t, x, z, dx, dz, L, pal } = c, dur = L / 26; a.s.falcon.add(t - .04, x - dx * .5, z - dz * .5, dx, dz, 1.9, L + 1.5, dur + .34, 7.6, pal, 1.7); for (const s of [-1, 1]) { a.s.falcon.add(t + .07, x - dz * s * 2 - dx, z + dx * s * 2 - dz, dx, dz, 1.2, L, dur + .30, 3, pal, 1.0); a.s.rib.arc(t, dur + .3, x - dz * s * 2.6, H(x, z) + .9, z + dx * s * 2.6, x + dx * L - dz * s * 2.6, H(x + dx * L, z + dz * L) + .9, z + dz * L + dx * s * 2.6, .5, .03, .16, pal, .9, dur); } const ex = x + dx * L, ez = z + dz * L; a.d.shock(t + dur, ex, ez, 4.2, .4, pal, 1.3, 1.4); a.p.burst(FX.sparkBig, ex, H(ex, ez) + .8, ez, 16, pal, 1.1, dur, dx, dz, .4, .3, t); a.light(t + dur, ex, ez, 8, pal.mid, 5, .5); a.p.one(FX.burst, ex, H(ex, ez) + 1, ez, pal, .7, 1.7, .13, t + dur, 1); } },
  HE_StormMage_Q: { pal: P.frostH, tele: TELE.circle, hit(a, c) { const { t, tx: x, tz: z, R, pal } = c, y = H(x, z); pop(a, t, x, y + .6, z, 1.8, pal, 7); a.d.ice(t, x, z, R, 3, pal, 1.1); a.d.shock(t, x, z, R, .38, pal, 1.5, R * .3); a.d.rune(t, x, z, R, .6, pal, .9, .9, .10, .4, .1); spikes(a, t, x, z, R * .86, 17, 2.5, pal, .95, .42, .07); spikes(a, t, x, z, R * .80, 12, 1.4, pal, .85, .7, .07); spikes(a, t, x, z, R * .30, 5, 1.7, pal, .55, .3, .04); a.p.burst(FX.shard, x, y + .5, z, 22, pal, 1.15, .02, 0, 0, 1, R * .5, t); a.p.burst(FX.smoke, x, y + .3, z, 5, pal, .8, .05, 0, 0, 1, R * .6, t); a.p.burst(FX.mote, x, y + .2, z, 12, pal, .8, .1, 0, 0, 1, R * .8, t); a.shake(.16, x, z); } },
  HE_StormMage_W: { pal: P.storm, tele: TELE.gather, hit(a, c) { HIT.chain(a, c); } },
  HE_StormMage_E: { pal: P.storm, aura: 8 },
  HE_StormMage_R: { pal: P.storm, tele(a, c) { TELE.circle(a, c); a.d.rune(c.t, c.tx, c.tz, c.R, c.T + 4.1, c.pal, .52, .16, c.T, .6, .32); a.d.put(9, c.tx, c.tz, 0, c.R / .96, c.R / .96, c.t + c.T, 4, c.foe ? a.ENEMY : a.FRIEND, c.pal.mid, 1.2, 24, .05, .5, .02, WHITE, 0, .08); a.light(c.t, c.tx, c.tz, c.R * 1.2, c.pal.mid, .9, c.T + 4, 1); a.p.burst(FX.rune, c.tx, H(c.tx, c.tz) + .3, c.tz, 12, c.pal, 1.2, .3, 0, 0, 1, c.R * .8, c.t); },
    hit(a, c) { if (c.R > c.fullR - .1) return; HIT.strike(a, c); } },
  HE_WarPriest_Q: { pal: P.holy, tele: TELE.circle, hit: HIT.heal },
  HE_WarPriest_W: { pal: P.holy, tele: TELE.circle, hit: HIT.dispel },
  HE_WarPriest_E: { pal: P.holy, aura: 10 },
  HE_WarPriest_R: { pal: P.holy, tele: TELE.circle, zone: ZONE.sanctuary },
  HE_Warlord_Q: { pal: P.blood, tele: TELE.self, hit(a, c) { const { t, x, z, R, pal } = c, y = H(x, z); a.d.spiral(t, x, z, R, .42, pal, .55, 5, -9); // fünf Sicheln wie im Konzeptbild
      for (let i = 0; i < 5; i++) { a.s.arcs.add(t + i * .012, x, y + .75, z, i / 5 * TAU, 0, R * .99, R * .24, 0, 1.75, .46, pal, 1.35, 0, .03, .62); if (i < 2) a.s.arcs.add(t + .05, x, y + 1.35, z, i * Math.PI + .5, 0, R * .55, R * .13, 0, 1.9, .30, pal, .8, 0, .12, .3); const an = i / 5 * TAU; a.p.burst(FX.sparkBig, x + Math.sin(an) * R * .9, y + .8, z + Math.cos(an) * R * .9, 5, pal, 1, .05 + i * .02, Math.cos(an), -Math.sin(an), .22, .1, t); }
      a.d.shock(t + .05, x, z, R, .34, pal, 1.2, R * .22); a.p.burst(FX.dust, x, y + .2, z, 9, pal, 1.1, .04, 0, 0, 1, R * .7, t); a.light(t, x, z, R * 1.5, pal.mid, 2.2, .45); a.shake(.16, x, z); } },
  HE_Warlord_W: { pal: P.blood, tele: TELE.gather, cell: 68, hit(a, c) { const { t, x, z, R, pal } = c, y = H(x, z); for (let i = 0; i < 3; i++) a.d.shock(t + i * .09, x, z, R * (1 - i * .16), .5, pal, 1.35 - i * .3, R * .16, .06, 1); a.d.rune(t, x, z, 3.4, 1, pal, 1.6, .5, .08, .45, .55); a.s.tubes.add(TUBE.GUST, t, x, z, .7, R * .55, 2.2, .42, pal, 1.5); a.p.one(FX.mote, x, y + 3.2, z, pal, .7, 1.7, .5, t, 0, 0, 0, .7, 0, 68); a.p.burst(FX.dust, x, y + .25, z, 12, pal, 1.4, .02, 0, 0, 1, 1.2, t); a.p.burst(FX.ember, x, y + .6, z, 14, pal, 1.2, 0, 0, 0, 1, 1.2, t); a.light(t, x, z, R * .9, pal.mid, 4, .5); a.shake(.2, x, z);
      forTargets(a, c, u => { if (u.team !== c.team) return; const d = Math.hypot(u.x - x, u.z - z) / R * .3; a.p.one(FX.mote, u.x, H(u.x, u.z) + 1.4, u.z, pal, .32, .26, .5, t + d, 0, 0, 0, 2, 0, 55); a.d.shock(t + d, u.x, u.z, .9, .3, pal, 1, .4); }); } },
  HE_Warlord_E: { pal: P.blood, aura: 0 },
  HE_Warlord_R: { pal: P.earth, tele: TELE.line, hit(a, c) { // Erdspalter: Riss läuft los, Platten brechen auf, Glut kühlt ab
      const { t, x, z, dx, dz, L, half, pal } = c, run = .30; a.d.rift(t, x, z, dx, dz, L, L * .22, 6.5, pal, 1.25, run, .8); a.d.rift(t + .03, x, z, dx, dz, L, half * 1.3, 6, pal, .55, run, .9); const n = Math.round(L * 1.05);
      for (let i = 0; i < n; i++) { const f = (i + .4) / n, d = f * run, s = i % 2 ? 1 : -1, w = rnd(.45, .95) * half, px = x + dx * (L * f + .4), pz = z + dz * (L * f + .4), qx = px - dz * s * w, qz = pz + dx * s * w, big = .55 + .5 * Math.sin(f * 2.8);
        a.s.solid.slab(t + d, qx, qz, big * rnd(.75, 1.15), dz * s, -dx * s, rnd(.45, .85), STONE, 1.5, pal, rnd(.75, 1.1)); if (i % 2) a.s.solid.slab(t + d + .02, px - dz * s * .15, pz + dx * s * .15, big * rnd(.45, .7), rnd(-1, 1), rnd(-1, 1), rnd(.2, .5), BURNT, 2.4, pal, rnd(.55, .8));
        rubble(a, t + d, px, pz, 2, 7.5, .19, pal, 1.6, dx * .35, dz * .35); a.p.burst(FX.sparkBig, px, H(px, pz) + .3, pz, 3, pal, 1.15, d, dx, dz, .7, .3, t); if (i % 2 === 0) { a.p.burst(FX.dust, qx, H(px, pz) + .35, qz, 2, pal, 1.7, d + .02, -dz * s, dx * s, .4, .2, t); a.p.burst(FX.fire, px, H(px, pz) + .5, pz, 1, pal, .8, d, 0, 0, 1, .2, t); a.p.burst(FX.ember, px, H(px, pz) + .4, pz, 3, pal, 1.1, d + .1, 0, 0, 1, .6, t); } if (i % 3 === 0) a.light(t + d, px, pz, 5.5, pal.mid, 3.2, 1.0); }
      a.p.one(FX.burst, x + dx * 1.2, H(x, z) + .6, z + dz * 1.2, pal, .8, 2, .13, t, 1); a.shake(.45, x, z); a.shakeAt(run, .3, x + dx * L, z + dz * L); } },
  HE_BladeDancer_Q: { pal: P.blood, tele: TELE.spot, hit: HIT.blink },
  HE_BladeDancer_W: { pal: P.spirit, tele: TELE.gather, hit: HIT.clones },
  HE_BladeDancer_E: { pal: P.blood, aura: 0 },
  HE_BladeDancer_R: { pal: P.blood, tele: TELE.self, hit(a, c) { if (c.n === 0) { a.d.rune(c.t, c.x, c.z, c.R, 2.2, c.pal, .9, .9, .1, .5, .3); a.d.put(9, c.x, c.z, 0, c.R / .96, c.R / .96, c.t, 2.1, c.foe ? a.ENEMY : a.FRIEND, c.pal.mid, 1.2, 20, .05, .4, .05, WHITE, 0, .08); } HIT.flurry(a, c); } },
  HE_Shaman_Q: { pal: P.earth, tele: TELE.spot, hit(a, c) { HIT.summon(a, c); const { t, tx: x, tz: z, pal } = c; a.p.burst(FX.fire, x, H(x, z) + 1, z, 2, pal, 1, .02, 0, 0, 1, .2, t); a.p.burst(FX.ember, x, H(x, z) + 1, z, 14, pal, 1.2, 0, 0, 0, 1, .5, t); a.d.put(9, x, z, 0, c.R / .96, c.R / .96, t, 1.4, c.foe ? a.ENEMY : a.FRIEND, pal.mid, .55, 32, .15, .7, .03, WHITE, 0, .06); } },
  HE_Shaman_W: { pal: P.spirit, tele: TELE.circle, cell: 65, hit(a, c) { const { t, tx: x, tz: z, R, pal } = c, y = H(x, z); // drei Ahnenmasken kreisen im Rauch (Konzeptbild)
      a.d.rune(t, x, z, Math.min(3.6, R * .52), 1.25, pal, 1.7, .9, .10, .5, .6); a.d.shock(t, x, z, R, .5, pal, 1.2, R * .24); a.d.shock(t + .15, x, z, R * .7, .5, pal, .8, R * .15); for (let i = 0; i < 3; i++) { a.p.orbit(FX.mask, x, y + 1.5, z, pal, 1.9, i / 3 * TAU + .5, 3.4, .75, .35, .85, 1.15, t, 56); for (let j = 1; j < 5; j++) a.p.orbit(FX.ember, x, y + 1.3, z, pal, 1.7, i / 3 * TAU + .5 - j * .16, 3.4, .75, .35, .16 - j * .02, .95, t); }
      a.s.arcs.add(t, x, y + 1.5, z, 0, 0, 1.95, .14, 0, 6.2, .9, pal, 1.2, 0, .2); a.s.arcs.add(t + .05, x, y + .7, z, 2, 0, 2.4, .16, 0, 6.2, .8, pal, .9, 0, .2); a.p.burst(FX.wisp, x, y + .8, z, 7, pal, 1.35, 0, 0, 0, 1, .4, t); a.p.burst(FX.blackSmoke, x, y + .6, z, 3, pal, .7, 0, 0, 0, 1, .4, t); a.light(t, x, z, R, pal.mid, 3.4, .9);
      forTargets(a, c, u => { const d = Math.hypot(u.x - x, u.z - z) / R * .3, g = H(u.x, u.z); a.p.one(FX.mote, u.x, g + 2.3, u.z, pal, .42, .3, .5, t + d, 0, 0, 0, .8, 0, 65); a.p.burst(FX.wisp, u.x, g + .6, u.z, 1, pal, .7, d, 0, 0, 1, .1, t); a.d.shock(t + d, u.x, u.z, 1, .3, pal, 1, .4); }); } },
  HE_Shaman_E: { pal: P.spirit, aura: 7 },
  HE_Shaman_R: { pal: P.earth, tele: TELE.circle, zone: ZONE.burn },
};

// Wirkungsart (sim/abilities.js, Feld k) -> Vorwarnung und Einschlag
export const KIND = {
  circle: [TELE.circle, HIT.nova], cone: [TELE.cone, HIT.cone], line: [TELE.line, HIT.line], dash: [TELE.line, HIT.dash], chain: [TELE.gather, HIT.chain], heal: [TELE.circle, HIT.heal], buff: [TELE.circle, HIT.buff], shield: [TELE.circle, HIT.shield],
  dispel: [TELE.circle, HIT.dispel], blink: [TELE.spot, HIT.blink], clones: [TELE.gather, HIT.clones], summon: [TELE.spot, HIT.summon], raise: [TELE.circle, HIT.summon], zone: [TELE.circle, HIT.zoneStart], multi: [TELE.circle, HIT.strike], flurry: [TELE.self, HIT.flurry],
};
/** Notlösung ohne Sim-Tabelle: Art aus dem deutschen Text der CSV lesen */
export function kindFromText(txt = '', key = 'Q') { const t = txt.toLowerCase(); return /passiv/.test(t) ? 'passive' : /unverwund|pro sekunde|brenn/.test(t) ? 'zone' : /einschl/.test(t) ? 'multi' : /heil/.test(t) ? 'heal' : /kette|springt auf/.test(t) ? 'chain' : /springt zu|blink/.test(t) ? 'blink' : /sturmlauf|ansturm/.test(t) ? 'dash' : /linie|strahl/.test(t) ? 'line' : /kegel/.test(t) ? 'cone' : /doppelg/.test(t) ? 'clones' : /totem|ruft|beschw/.test(t) ? 'summon' : /schild|schutz/.test(t) ? 'shield' : /verb(ue|ü)ndete/.test(t) ? 'buff' : 'circle'; }
