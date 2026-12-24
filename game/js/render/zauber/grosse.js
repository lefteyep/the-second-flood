// Die großen Zauber (Taste R) der sechs Helden, gemalt. Jeder hat ein Zeichen, das kein anderer hat:
// Falkensturm = Flügel aus Stahlfedern, Himmelszorn = Riesenblitze im Wolkenring, Heilige Zuflucht = Sonnenuhr aus zwölf Federn,
// Erdspalter = aufbrechende Erde, Tanz der tausend Schnitte = rote Pinselhiebe, Aschesturm = Aschewirbel mit brüllendem Ahnen.
import { Vector3 } from 'three';
import { rnd, heightAt as H, WHITE, PALETTES } from '../vfx/core.js';
import { FX } from '../vfx/particles.js';
import { BILD } from './malerei.js';
import { walkable } from '../../shared/map.js';
const TAU = Math.PI * 2;
const rand = (a, c, t, x, z, life, n, tempo) => a.d.put(9, x, z, 0, c.R / .96, c.R / .96, t, life, c.foe ? a.ENEMY : a.FRIEND, c.pal.mid, 1.1, n, .1, .5, tempo, WHITE, 0, .08); // Rand = genaue Trefferfläche

export const FALKE = (a, c) => {
  const { t, x, z, dx, dz, L, half, pal } = c, m = a.m, v = 26, T = L / v, y = H(x, z), ex = x + dx * L, ez = z + dz * L;
  for (const s of [-1, 1]) m.fluegel(t - .03, x, y + 1.5, z, dx, dz, s, 6.4, 4.4, v, T, T + .75);
  a.d.path(t, x, z, dx, dz, L, half, T + .7, pal, .55, T); const n = Math.round(L / 1.1);
  for (let i = 0; i < n; i++) { const f = i / n, s = i % 2 ? 1 : -1, px = x + dx * L * f - dz * s * rnd(.6, 2.4), pz = z + dz * L * f + dx * s * rnd(.6, 2.4); m.feder(t + f * T + rnd(0, .1), px, H(px, pz) + rnd(1.2, 2.8), pz, rnd(.34, .6), dx * 2 - dz * s * rnd(.4, 1.6), rnd(.3, 1.4), dz * 2 + dx * s * rnd(.4, 1.6), rnd(1.1, 1.9)); a.w?.dust(t + f * T, px, pz, 1.2, -dz * s, dx * s, 3.4, .8, .5, .3); }
  a.w?.dust(t + T, ex, ez, 6, dx, dz, 4, .95, .55, .5); a.w?.chips(t + T, ex, ez, 6, dx, dz, 3.6, .13); a.w?.burst(t + T, ex, H(ex, ez) + 1.1, ez, 1.9, null, .22); a.d.cracks(t + T, ex, ez, 1.8, 2.5, pal, .8, .08, 3);
  a.light(t, x + dx * L * .5, z + dz * L * .5, L * .55, pal.mid, 2.4, T + .35); a.light(t + T, ex, ez, 8, pal.mid, 5, .5); a.shake(.2, x, z); a.shakeAt(T, .22, ex, ez);
};

export const ZORN = {
  tele(a, c) { const { t, tx: x, tz: z, R, T, pal } = c, m = a.m, life = T + 4.4; rand(a, c, t, x, z, life - .2, 24, .02);
    m.scheibe(t, x, z, BILD.sturm, R * 1.42, .5, life, { spin: .5, a: .9, g: .95, ein: 1.35, zucken: 2.2 }); m.scheibe(t + .1, x, z, BILD.sturm, R * 1.62, 1.7, life - .1, { zweite: true, spin: .85, a: .42, g: 1, ein: 1.4, zucken: 3 });
    for (let i = 0; i < 9; i++) { const an = i * 2.4 + rnd(-.3, .3), r = R * rnd(1, 1.15), px = x + Math.cos(an) * r, pz = z + Math.sin(an) * r; m.blitz(t + .15 + i * (life - .8) / 9 + rnd(0, .2), px, pz, rnd(4.5, 6.5), .75, .2); }
    a.light(t, x, z, R * 1.3, pal.mid, .9, life, 1); },
  hit(a, c) { if (c.R > c.fullR - .1) return; const { t, tx: x, tz: z, R, pal } = c, m = a.m, y = H(x, z); m.blitz(t, x, z, 13.5, 1, .6); if (m.stufe > 1) m.blitz(t + .06, x + rnd(-.4, .4), z, 10, .7, .3);
    a.d.cracks(t, x, z, R * .7, 3, pal, 2, .06, 2.2); a.w?.cracks(t, x, z, 2.6, 6); a.w?.chips(t, x, z, 14, 0, 0, 5, .17); a.w?.dust(t, x, z, 8, 0, 0, 5.5, .95, .5, .8); a.p.burst(FX.sparkBig, x, y + .3, z, 22, pal, 1.2, 0, 0, 0, 1, .3, t); a.p.one(FX.core, x, y + .8, z, pal, 2.4, 1, .16, t); a.light(t, x, z, R * 3, pal.mid, 9, .5); a.shake(.24, x, z); },
};

export const ZUFLUCHT = {
  start(a, c, life) { const { t, x, z, R, pal } = c, m = a.m, y = H(x, z), e = a.camera.matrixWorld.elements; m.scheibe(t, x, z, BILD.siegel, R * 1.02, .05, life + .4, { rot: 0, a: .8, g: 1.15, add: .55, zeiger: .5, aus: .12 }); rand(a, c, t, x, z, life, 1, 0);
    for (let i = 0; i < 12; i++) { const an = i / 12 * TAU, px = x + Math.sin(an) * R * .97, pz = z + Math.cos(an) * R * .97, d = i / 12 * .5, b = c.sim?.bridge; if (b && !walkable(px, pz, b.c, b.s, 0)) continue; m.steckfeder(t + d, px, pz, i % 3 ? 2.5 : 3.2, life - d + .25, ((px - x) * e[0] + (pz - z) * e[2]) / R * .2 + rnd(-.05, .05)); a.w?.cracks(t + d + .16, px, pz, .85, life - d, 0); a.w?.dust(t + d + .16, px, pz, 2, 0, 0, 2.6, .6, .5, .2); a.w?.chips(t + d + .16, px, pz, 1.5, 0, 0, 2.6, .09); a.light(t + d + .16, px, pz, 2.6, pal.mid, 2.6, .35); }
    a.light(t, x, z, R * 1.3, pal.mid, 1, life, 1); a.p.burst(FX.mote, x, y + .2, z, 14, pal, .8, .2, 0, 0, 1, R * .9, t); a.shakeAt(.16, .14, x, z); },
  run(a, c, k, dt) { const { t, x, z, R, pal } = c; for (let i = a.count(9, dt); i--;) { const an = Math.random() * TAU, r = R * Math.sqrt(Math.random()), px = x + Math.cos(an) * r, pz = z + Math.sin(an) * r; a.p.burst(FX.mote, px, H(px, pz) + .2, pz, 1, pal, .6, 0, 0, 0, 1, 0, t); } },
};

export const TANZ = (a, c) => {
  const { t, x, z, R, pal, n } = c, m = a.m, y = H(x, z), w = n * 2.4, s = n % 2 ? 1 : -1; if (n === 0) rand(a, c, t, x, z, 2.1, 20, .05);
  m.sichel(t, x, y + 1 + (n % 3) * .3, z, R * .86, w, s, rnd(-.2, .2), rnd(-.2, .2), .36); m.sichel(t + .07, x, y + .8, z, R * .55, w + 2.6, -s, rnd(-.35, .35), rnd(-.35, .35), .28, 1.3);
  const l = c.targets; if (l) for (let i = 0; i < l.length && i < 6; i++) { const u = c.sim?.units.get(l[i]); if (!u || !a.visible(u.x, u.z)) continue; const g = H(u.x, u.z) + 1.1; m.schnitt(t + i * .02, u.x, g, u.z, rnd(1.2, 1.6), rnd(-1, 1) + (n % 2 ? .8 : 2.3)); a.w?.sparks(t + i * .02, u.x, g, u.z, 5, u.x - x, u.z - z, 6); a.light(t, u.x, u.z, 2.6, pal.mid, 3, .25); }
  a.w?.dust(t, x, z, 3, Math.sin(w), Math.cos(w), 4, .8, .45, R * .5); if (n % 3 === 0) a.w?.burst(t, x, y + 1.2, z, 1.4, null, .16); a.shake(.08, x, z);
};

export const ASCHE = {
  start(a, c, life) { const { t, x, z, R, pal } = c, m = a.m, y = H(x, z), e = a.camera.matrixWorld.elements, l = Math.hypot(e[8], e[10]) || 1, fx = -e[8] / l, fz = -e[10] / l; a.d.scorch(t, x, z, R * .92, life + 1, pal, .5, .25); a.d.cracks(t, x, z, R * .5, life + .5, pal, 1.1, .4, .45); rand(a, c, t, x, z, life, 28, .012);
    m.scheibe(t, x, z, BILD.asche, R * 1.35, .45, life + .3, { spin: .75, a: .8, g: 1, ein: .5 }); m.scheibe(t + .1, x, z, BILD.asche, R * 1.55, 1.6, life, { zweite: true, spin: 1.15, a: .45, g: 1.1, ein: .45 });
    for (let i = 0; i < (m.stufe > 1 ? 2 : 1); i++) m.maske(t + .1 + i * life * .5, x + fx * R * .4, y + 2.8, z + fz * R * .4, 3.9, Math.min(2.9, life * .5), .65);
    a.w?.cracks(t, x, z, 3.2, life + 1); a.w?.chips(t, x, z, 16, 0, 0, 5.5, .19); a.w?.dust(t, x, z, 10, 0, 0, 7, 1.2, .55, 1.5); a.light(t, x, z, R * 1.35, pal.mid, 1.5, life, 1); a.light(t + .75, x + fx * R * .5, z + fz * R * .5, 7, pal.mid, 5, .8); a.shake(.3, x, z); a.shakeAt(.75, .18, x, z); },
  run(a, c, k, dt) { const { t, x, z, R, pal } = c;
    for (let i = a.count(34, dt); i--;) { const an = Math.random() * TAU, r = R * rnd(.86, .99), px = x + Math.cos(an) * r, pz = z + Math.sin(an) * r, s = rnd(.8, 1.4); a.p.one(FX.flame, px, H(px, pz), pz, pal, s, s * .8, rnd(.45, .75), t); }
    for (let i = a.count(8, dt); i--;) { const an = Math.random() * TAU, r = R * Math.sqrt(Math.random()) * .8, px = x + Math.cos(an) * r, pz = z + Math.sin(an) * r, s = rnd(.4, .75); a.p.one(FX.flame, px, H(px, pz), pz, pal, s, s * .7, rnd(.35, .55), t); }
    for (let i = a.count(34, dt); i--;) a.p.orbit(FX.ember, x, H(x, z) + rnd(.1, .8), z, pal, R * rnd(.3, 1.05), Math.random() * TAU, rnd(-1.5, -.8), rnd(.8, 2.6), -.4, rnd(.04, .10), rnd(.8, 1.5), t); },
};

// ---------- Elfen und Untote ----------
const KERZE = PALETTES.holy;
/** Herz des Waldes: hinter dem Hüter wächst eine große Silberweide auf, junge Stämme und Dornen schließen den Kreis */
export const HERZ = (a, c) => { const { t, x, z, R, pal } = c, m = a.m, life = 5, e = a.camera.matrixWorld.elements, l = Math.hypot(e[8], e[10]) || 1, bx = x - e[8] / l * 1.5, bz = z - e[10] / l * 1.5; rand(a, c, t, x, z, life, 12, .02);
  if (m.platz(t, life)) m.put(m.hoch, t, bx, H(bx, bz), bz, life, BILD.weide, 8, 2.95, 2.95, { rot: 0, f0: .7, g: 1.12 }); m.scheibe(t, x, z, BILD.kranz, R * 1.04, .06, life, { voll: true, spin: .05, a: .95, g: 1.15, ein: .5 });
  const n = m.stufe > 1 ? 14 : 9; for (let i = 0; i < n; i++) { const an = (i + rnd(-.2, .2)) / n * TAU, r = R * rnd(.88, .97), px = x + Math.cos(an) * r, pz = z + Math.sin(an) * r; m.wachse(t + .1 + rnd(0, .25), px, pz, 'ranke', rnd(1.7, 2.5), life - rnd(.1, .5), -((px - x) * e[0] + (pz - z) * e[2]) / R * .2, .45); a.w?.dust(t + .05, px, pz, 1, 0, 0, 1.4, .5, .4, .2); }
  for (let i = 0; i < 12; i++) { const an = Math.random() * TAU, r = 3.2 * Math.sqrt(Math.random()); m.blatt(t + rnd(.6, 3.2), bx + Math.cos(an) * r, H(bx, bz) + rnd(3, 4.6), bz + Math.sin(an) * r, rnd(.16, .26), rnd(-.3, .3), rnd(-.8, -.4), rnd(-.3, .3), rnd(1.8, 2.6)); }
  a.w?.cracks(t, x, z, 2.6, life + 1); a.light(t, x, z, R, pal.mid, 2.4, 1.2); a.light(t, x, z, R * .7, pal.mid, 1, life, 1); a.shake(.2, x, z); };
/** Zeichen der Jägerin: ein Speer aus Abendlicht fällt neben dem Ziel nieder; solange das Zeichen hält, schwebt eine Weidenkrone über ihm (BUFFS.mark) */
export const SPEERMAL = (a, c) => { const { t, tx: x, tz: z, pal } = c, m = a.m, y = H(x, z), e = a.camera.matrixWorld.elements, l = Math.hypot(e[8], e[10]) || 1, px = x - e[8] / l * .7, pz = z - e[10] / l * .7; m.speer(t, px, pz, 5.6, 1.9);
  m.schwebt(t + .16, px, y + 1.7, pz, BILD.wehen, 1.25, 1.5, { vy: .9, a: .9, g: 1.4 }); for (let i = 0; i < 10; i++) { const an = i / 10 * TAU + rnd(-.2, .2), v = rnd(1.4, 2.6); m.blatt(t + .17 + rnd(0, .08), px, y + .5, pz, rnd(.18, .28), Math.cos(an) * v, rnd(1.6, 2.8), Math.sin(an) * v, rnd(1.1, 1.7)); }
  a.d.shock(t + .16, x, z, 3, .45, pal, 1, .7); a.w?.cracks(t + .16, px, pz, 1.7, 5); a.w?.dust(t + .16, px, pz, 5, 0, 0, 3, .5, .45, .3); a.light(t + .15, x, z, 5.5, pal.mid, 3.4, .9); a.shake(.16, x, z); };
/** Fernschuss: ein silberner Pfeil zieht eine schmale Lichtbahn, Weidenblätter treiben hinterher */
export const FERNSCHUSS = (a, c) => { const { t, x, z, dx, dz, L, pal } = c, m = a.m, v = 27, T = L / v, y = H(x, z) + 1.4; m.pfeil(t, x + dx * .8, y, z + dz * .8, dx, dz, v, 4.6, T); a.d.path(t, x, z, dx, dz, L, .22, T + .55, pal, .5, T);
  const n = Math.round(L * (m.stufe > 1 ? .9 : .5)); for (let i = 0; i < n; i++) { const f = (i + Math.random()) / n, s = Math.random() < .5 ? 1 : -1; m.blatt(t + f * T, x + dx * L * f, y + rnd(-.3, .3), z + dz * L * f, rnd(.13, .2), dx * 2 - dz * s * rnd(.3, 1), rnd(.2, .9), dz * 2 + dx * s * rnd(.3, 1), rnd(.7, 1.2)); }
  a.light(t, x + dx * L * .5, z + dz * L * .5, L * .4, pal.mid, 1.6, T + .3); };
/** Seidenband aus Mondlicht von a nach b: breite blasse Bahn, darin zwei feine Fäden; läuft in T Sekunden durch */
function band(a, t, life, ax, ay, az, bx, by, bz, pal, T, w = .5) {
  const r = a.s.rib, q = r.tmp, L = Math.hypot(bx - ax, bz - az) || .01, nx = -(bz - az) / L, nz = (bx - ax) / L, n = 14, ph = Math.random() * TAU, auf = .5 + L * .09, seite = Math.min(.9, .2 + L * .1) * (Math.random() < .5 ? -1 : 1);
  const F = [2, 3, 5][a.m.stufe];
  for (let k = 0; k < F; k++) { const u = k ? (k / (F - 1) - .5) * 2 : 0; // k = 0 ist die breite Bahn, der Rest sind Fäden, die sich in der Mitte auffächern und an den Enden zusammenlaufen
    for (let i = 0; i < n; i++) { const e = i / (n - 1), o = Math.sin(e * Math.PI), v = k ? u * .34 * Math.cos(e * 5 + ph) : 0, s = o * (seite + v); q[i * 3] = ax + (bx - ax) * e + nx * s; q[i * 3 + 1] = ay + (by - ay) * e + o * (auf + (k ? u * .26 * Math.sin(e * 5 + ph) : 0)); q[i * 3 + 2] = az + (bz - az) * e + nz * s; }
    r.poly(t, life, n, k ? .035 : w * .7, k ? .035 : w, pal, k ? .8 : .62, 1, T); }
  for (let i = [2, 4, 7][a.m.stufe]; i--;) { const e = Math.random(), o = Math.sin(e * Math.PI); a.m.blatt(t + e * T, ax + (bx - ax) * e + nx * o * seite, ay + (by - ay) * e + o * auf, az + (bz - az) * e + nz * o * seite, rnd(.13, .2), (bx - ax) * .25, rnd(-.2, .4), (bz - az) * .25, rnd(.8, 1.3)); }
}
/** Lichtfaden, der sich um eine Figur nach oben windet */
function winde(a, t, x, y, z, R, h, life, pal, I = .6, w = .07) { const q = a.s.rib.tmp, n = 40, ph = Math.random() * TAU; for (let i = 0; i < n; i++) { const e = i / (n - 1), an = ph + e * 10, r = R * (1 - e * .45); q[i * 3] = x + Math.cos(an) * r; q[i * 3 + 1] = y + .15 + e * h; q[i * 3 + 2] = z + Math.sin(an) * r; } a.s.rib.poly(t, life, n, w * 1.3, w * .4, pal, I, 1, life * .45); }
const spitze = new Vector3(), stab = (a, c) => a.stab(c.id, spitze) ? [spitze.x, spitze.y, spitze.z] : [c.x + c.dx * 1.3, H(c.x, c.z) + 2.2, c.z + c.dz * 1.3]; // Stabspitze in der jetzigen Bewegung; ohne Angabe in der Figur geschätzt
/** Silberband: das Mondlicht springt vom Stab zu jedem geheilten Verbündeten, in der Reihenfolge der Simulation (c.points) */
export const SILBERBAND = (a, c) => { const { t, pal, points: p } = c, m = a.m; let [x, y, z] = stab(a, c), d = 0; a.light(t, x, z, 4, pal.mid, 1.8, .5);
  for (let i = 1; i < (p?.length || 0); i++) { const [bx, bz] = p[i], g = H(bx, bz), T = .16, selbst = Math.hypot(bx - x, bz - z) < .5; if (!selbst) band(a, t + d, 1.15, x, y, z, bx, g + 1.3, bz, pal, T); d += selbst ? .05 : T;
    m.scheibe(t + d, bx, bz, BILD.kranz, 1.4, .06, 1.7, { voll: true, spin: .5, a: 1, g: 1.7, ein: .5, aus: .4 }); winde(a, t + d, bx, g, bz, .75, 2.5, 1.2, pal); a.light(t + d, bx, bz, 3.2, pal.mid, 1.7, .8);
    for (let k = [3, 5, 8][m.stufe]; k--;) { const w = Math.random() * TAU, r = rnd(.4, .8); m.blatt(t + d + k * .05, bx + Math.cos(w) * r, g + rnd(.1, .6), bz + Math.sin(w) * r, rnd(.13, .2), -Math.sin(w) * 1.1, rnd(1.6, 2.4), Math.cos(w) * 1.1, rnd(.9, 1.3)); }
    x = bx; y = g + 1.3; z = bz; } };
/** Dämmersturm: Lichtfaden vom Stab zum Ziel, dort beginnen die Blätter zu kreisen (danach BUFFS.swarm) */
export const DAEMMERSTURM = (a, c) => { const { t, tx: x, tz: z, pal } = c, m = a.m, [sx, sy, sz] = stab(a, c), y = H(x, z); band(a, t, .7, sx, sy, sz, x, y + 1.4, z, pal, .14, .3); a.light(t + .14, x, z, 4, pal.mid, 2, .6); winde(a, t + .12, x, y, z, 1.15, 2.4, 1.3, pal, .75, .09); if (m.stufe > 0) winde(a, t + .3, x, y, z, .9, 2.8, 1.3, pal, .6);
  for (let k = [8, 14, 22][m.stufe]; k--;) { const w = k * .9, r = rnd(.6, 1.1); m.blatt(t + .14 + k * .012, x + Math.cos(w) * r, y + rnd(.3, 2.2), z + Math.sin(w) * r, rnd(.14, .22), -Math.sin(w) * 3.2, rnd(.3, 1.2), Math.cos(w) * 3.2, rnd(.5, .9)); } };
/** Schlafzauber: ein stiller Vorhang aus Weidenzweigen senkt sich um den Kreis, schmale Blätter sinken auf die Schlafenden */
export const VORHANG = (a, c) => { const { t, tx: x, tz: z, R, pal } = c, m = a.m, y = H(x, z), n = [7, 11, 17][m.stufe], life = 4.2, e = a.camera.matrixWorld.elements; m.scheibe(t, x, z, BILD.kranz, R * 1.05, .06, life, { voll: true, spin: .07, a: .95, g: 1.15, ein: .5, aus: .3 });
  for (let i = 0; i < n; i++) { const an = (i + rnd(-.25, .25)) / n * TAU, r = R * rnd(.86, .98), px = x + Math.cos(an) * r, pz = z + Math.sin(an) * r; const vor = ((px - x) * e[8] + (pz - z) * e[10]) / R; if (vor > .3) continue; /* vorn bleibt der Blick auf die Schlafenden frei */ m.zweig(t + rnd(0, .35), px, H(px, pz) + rnd(4.6, 5.4), pz, rnd(3.4, 4.2), life - rnd(0, .5), .92); }
  for (let i = m.stufe > 1 ? 22 : 14; i--;) { const an = Math.random() * TAU, r = R * .9 * Math.sqrt(Math.random()); m.blatt(t + rnd(.2, 1.6), x + Math.cos(an) * r, y + rnd(3, 5), z + Math.sin(an) * r, rnd(.16, .26), rnd(-.3, .3), rnd(-1, -.5), rnd(-.3, .3), rnd(2.2, 3.2)); }
  a.light(t, x, z, R * 1.1, pal.mid, 1.8, 1.2); a.light(t, x, z, R * .8, pal.mid, .8, 3.6, 1); };
/** Totenzug: drei Geisterreiter ziehen die Bahn entlang, Kerzen säumen den Weg */
export const TOTENZUG = {
  start(a, c, life) { const { t, x, z, dx, dz, R, pal } = c, m = a.m, e = a.camera.matrixWorld.elements, s = dx * e[0] + dz * e[2] < 0 ? -1 : 1, v = 11, y = H(x, z);
    for (let i = 0; i < 3; i++) { const o = (i - 1) * R * .7, b = i === 1 ? .8 : -.6; m.geist(t + i * .04, x - dz * o + dx * b, y + 2.2, z + dx * o + dz * b, BILD.reiter, i === 1 ? 3.6 : 2.9, life + .5, { vx: dx * v, vz: dz * v, seite: s, a: .9, g: .95 }); }
    const n = Math.round(life * v / 3); for (let i = 1; i <= n; i++) for (const k of [-1, 1]) { const f = i * 3, px = x + dx * f - dz * k * R * .95, pz = z + dz * f + dx * k * R * .95; m.wachse(t + f / v, px, pz, 'kerze', rnd(1.6, 2.1), 2.6, 0, .2, 1.4); a.light(t + f / v, px, pz, 2.4, KERZE.mid, 1.6, 1.6); }
    a.light(t, x, z, 6, pal.mid, 3, .8); a.shake(.2, x, z); },
  run(a, c, k, dt) { const { t, x, z, dx, dz, R } = c; for (let i = a.count(9, dt); i--;) a.w?.dust(t, x + rnd(-R, R) * .6, z + rnd(-R, R) * .6, 1, -dx, -dz, 2.6, .8, .5, .3); },
};
/** Lebendig begraben: Arme greifen zu, der Sargdeckel schlägt über dem Opfer zu */
export const BEGRABEN = (a, c) => { const { t, tx: x, tz: z, pal } = c, m = a.m, e = a.camera.matrixWorld.elements, l = Math.hypot(e[8], e[10]) || 1, fx = -e[8] / l, fz = -e[10] / l; a.w?.cracks(t, x, z, 2.3, 5); a.w?.chips(t, x, z, 14, 0, 0, 4.4, .16); a.w?.dust(t, x, z, 7, 0, 0, 4, 1, .55, .6);
  m.wachse(t, x - fx * .9, z - fz * .9, 'deckel', 3.4, 1.6, 0, .16, 1.3); m.wachse(t, c.x - fx * .9, c.z - fz * .9, 'deckel', 3, 1.6, 0, .2, 1.2); for (let i = 0; i < 8; i++) { const an = (i + rnd(-.2, .2)) / 8 * TAU, r = rnd(1.7, 2.4), px = x + Math.cos(an) * r, pz = z + Math.sin(an) * r; m.wachse(t + rnd(0, .15), px, pz, i % 4 === 3 ? 'kette' : 'kerze', i % 4 === 3 ? rnd(2, 2.6) : rnd(1.4, 2), 1.6, -((px - x) * e[0] + (pz - z) * e[2]) * .16, .16); }
  a.light(t, x, z, 5, pal.mid, 3.4, .7); a.shake(.24, x, z); a.shakeAt(1.45, .2, x, z); };
/** Ruf der Gruft: eine klagende Geisterfrau erhebt sich, Arme und Kerzen brechen rings um den Kreis aus dem Boden */
export const GRUFT = (a, c) => { const { t, x, z, tx, tz, R, pal } = c, m = a.m, e = a.camera.matrixWorld.elements, l = Math.hypot(e[8], e[10]) || 1; m.geist(t, x - e[8] / l * .8, H(x, z) + 2.5, z - e[10] / l * .8, BILD.klage, 2.7, 3.2, { vy: .3, a: .9, g: 1 }); rand(a, c, t, tx, tz, 3, 16, -.03);
  const n = m.stufe > 1 ? 18 : 11; for (let i = 0; i < n; i++) { const an = i / n * TAU, r = R * (i % 3 ? rnd(.35, .85) : .95), px = tx + Math.cos(an) * r, pz = tz + Math.sin(an) * r; m.wachse(t + rnd(0, .35), px, pz, i % 3 === 1 ? 'deckel' : 'kerze', i % 3 === 1 ? rnd(1.7, 2.2) : rnd(1.3, 2.1), 2.8, i % 3 === 1 ? rnd(-.14, .14) : 0, .25, 1.35); a.w?.dust(t + .1, px, pz, 1, 0, 0, 1.6, .6, .5, .2); if (i % 3 === 0) a.light(t + .2, px, pz, 2.4, KERZE.mid, 1.4, 2.4); }
  for (let i = 0; i < 3; i++) a.d.shock(t + i * .35, x, z, R * .9, .8, pal, .8, R * .5); a.light(t, x, z, R, pal.mid, 2.6, 1.2); a.shake(.2, x, z); };

/** Erdspalter: gemalte Schlackeplatten stoßen entlang des Risses auf, breite Schollen kippen zur Seite, Brocken fliegen */
export const SPALTER = (a, c) => { const { t, x, z, dx, dz, L, half, pal } = c, run = .30, m = a.m, e = a.camera.matrixWorld.elements; a.d.rift(t, x, z, dx, dz, L, L * .22, 6.5, pal, 1.25, run, .8); a.d.rift(t + .03, x, z, dx, dz, L, half * 1.3, 6, pal, .55, run, .9);
  const n = Math.round(L * (m.stufe > 1 ? .8 : .5)); for (let i = 0; i < n; i++) { const f = (i + .5) / n, d = f * run, s = i % 2 ? 1 : -1, w = rnd(.35, .85) * half, px = x + dx * (L * f + .4), pz = z + dz * (L * f + .4), qx = px - dz * s * w, qz = pz + dx * s * w, big = .6 + .5 * Math.sin(f * 2.8), flach = i % 3 === 2;
    m.wachse(t + d, qx, qz, flach ? 'scholle' : 'schlacke', big * (flach ? rnd(1.1, 1.4) : rnd(2.2, 3.1)), rnd(1.5, 2), (-dz * s * e[0] + dx * s * e[2]) * rnd(.1, .28), .11); if (i % 2) m.brocken(t + d, px, H(px, pz) + .4, pz, rnd(.22, .42), dx * 2 + rnd(-3, 3), rnd(5, 9), dz * 2 + rnd(-3, 3), 1.15);
    a.w?.chips(t + d, px, pz, 2.6, dx * .35, dz * .35, 5.6, .18); a.w?.dust(t + d, qx, qz, 1, -dz * s, dx * s, 2.4, .9, .5, .4); if (i % 2 === 0) { a.p.burst(FX.sparkBig, px, H(px, pz) + .3, pz, 5, pal, 1.15, d, dx, dz, .7, .3, t); a.p.burst(FX.ember, px, H(px, pz) + .4, pz, 5, pal, 1.1, d + .1, 0, 0, 1, .6, t); } if (i % 4 === 0) a.light(t + d, px, pz, 5.5, pal.mid, 3.2, 1.0); }
  a.p.one(FX.burst, x + dx * 1.2, H(x, z) + .6, z + dz * 1.2, pal, .8, 2, .13, t, 1); a.shake(.45, x, z); a.shakeAt(run, .3, x + dx * L, z + dz * L); };

// ---------- kleine Zauber in derselben Malweise ----------
/** Sturmruf: die Flügel öffnen sich über dem Hauptmann, Federn sinken herab */
export const RUF = (a, c) => { const { t, x, z, dx, dz, R, pal } = c, m = a.m, y = H(x, z); for (const s of [-1, 1]) m.fluegel(t, x, y + 1.6, z, dx, dz, s, 4.2, 3, 0, 1, 1.1, 1.3);
  for (let i = 0; i < 10; i++) { const an = i / 10 * TAU, r = rnd(1.2, 3.2); m.feder(t + rnd(.1, .4), x + Math.cos(an) * r, y + rnd(2, 3.2), z + Math.sin(an) * r, rnd(.3, .5), rnd(-.4, .4), rnd(0, .8), rnd(-.4, .4), rnd(1.2, 1.9)); }
  a.d.shock(t, x, z, R, .55, pal, .9, R * .2); };
/** ruhiges Sonnenuhr-Siegel statt Runenkreis */
export const SIEGEL = (a, c, x, z, R, life) => a.m.scheibe(c.t, x, z, BILD.siegel, R, .05, life, { rot: 0, a: .75, g: 1.2, add: .6, zeiger: .22, aus: .45 });
/** Wirbelhieb: fünf gemalte Sicheln im Kreis */
export const WIRBEL = (a, c) => { const { t, x, z, R, pal } = c, m = a.m, y = H(x, z); for (let i = 0; i < 5; i++) { const an = i / 5 * TAU; m.sichel(t + i * .025, x + Math.sin(an) * R * .42, y + .8 + (i % 2) * .25, z + Math.cos(an) * R * .42, R * .72, -an, 1, rnd(-.12, .12), rnd(-.12, .12), .38, 1.5); a.w?.sparks(t + .05, x + Math.sin(an) * R * .85, y + .8, z + Math.cos(an) * R * .85, 4, Math.cos(an), -Math.sin(an), 7); }
  a.w?.dust(t + .04, x, z, 7, 0, 0, 5, .85, .5, R * .5); a.d.shock(t + .05, x, z, R, .34, pal, .6, R * .2); a.light(t, x, z, R * 1.5, pal.mid, 2.2, .45); a.shake(.16, x, z); };
/** Schattensprung: Rauch am alten Ort, zwei gekreuzte Hiebe am neuen */
export const SPRUNG = (a, c) => { const { t, x, z, pal } = c, m = a.m, R = Math.max(c.R, 1.5), o = c.from, y = H(x, z); if (o && Math.hypot(o.x - x, o.z - z) > 1) { a.w?.dust(t, o.x, o.z, 5, 0, 0, 2.2, .9, .55, .3); a.s.rib.arc(t - .02, .34, o.x, H(o.x, o.z) + 1.1, o.z, x, y + 1.1, z, 1.7, .05, .34, pal, 1.0, .10); }
  m.schnitt(t + .04, x, y + 1.2, z, R * 1.35, .75, .26); m.schnitt(t + .12, x, y + 1.2, z, R * 1.35, -.75, .26); m.sichel(t + .04, x, y + .9, z, R * 1.1, Math.random() * 6, 1, .15, 0, .3); a.w?.burst(t + .06, x, y + 1.1, z, 1.3, null, .2); a.w?.sparks(t + .06, x, y + 1, z, 8, 0, 1, 6); a.w?.dust(t + .05, x, z, 4, 0, 0, 3, .7, .5, .4); a.light(t + .05, x, z, 4.5, pal.mid, 4, .4); a.shake(.1, x, z); };
/** Ahnenruf: ein Rauchgesicht steigt aus dem Boden und brüllt */
export const AHNEN = (a, c) => { const { t, tx: x, tz: z, R, pal } = c, m = a.m, y = H(x, z); m.scheibe(t, x, z, BILD.asche, R * 1.05, .4, 1.3, { spin: 1.8, a: .7, g: 1.2, ein: .3, aus: .5 }); m.maske(t, x, y + 1.6, z, 2.6, 1.5, .28, .92); a.d.shock(t + .28, x, z, R, .5, pal, 1, R * .24); a.w?.dust(t, x, z, 6, 0, 0, 4, .9, .5, .8); a.p.burst(FX.ember, x, y + .8, z, 14, pal, 1.2, 0, 0, 0, 1, 1.2, t); a.light(t + .28, x, z, R, pal.mid, 3.4, .7); a.shakeAt(.28, .12, x, z); };
