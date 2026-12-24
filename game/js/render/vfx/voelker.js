// Zauber und Volksbefehle von Tideshell, Bronzehorn und Dunefang. Nur Ringe, Risse, Staub, Brocken, Gischt: keine runden Zeichen mit Strahlen am Boden.
// zeilen(...) liefert die Zeilen für TABLE in abilities.js, BEFEHLE die Ereignisse der Volksbefehle für combat.js.
import { rnd, heightAt as H, PALETTES as P, WHITE } from './core.js';
import { FX } from './particles.js';
import { TUBE } from './shapes.js';
const TAU = Math.PI * 2, T = P.tide, B = P.amber, D = P.salt;
/** Gischt: Tropfen, Dunst und ein heller Ring */
function gischt(a, t, x, z, R, k = 1, dx = 0, dz = 0) { const y = H(x, z), s = dx || dz ? .3 : 1; a.p.burst(FX.shard, x, y + .4, z, 12 * k, T, .8, 0, dx, dz, s, R * .4, t); a.p.burst(FX.smoke, x, y + .3, z, 4 * k, T, .8, 0, dx, dz, s, R * .5, t); a.p.burst(FX.mote, x, y + .3, z, 10 * k, T, .9, 0, dx, dz, s, R * .7, t); }
const forT = (a, c, f, max = 12) => { const l = c.targets; if (l) for (let i = 0; i < l.length && i < max; i++) { const u = c.sim?.units.get(l[i]); if (u && a.visible(u.x, u.z)) f(u, i); } };
/** Glieder einer Kette zwischen zwei Punkten, die mit der Kugel hinaus- und zurücklaufen */
function kette(a, t, x, z, dx, dz, L, pal) { const y = H(x, z) + 1.3; for (let i = 1; i < 12; i++) { const f = i / 12; a.p.one(FX.chip, x + dx * L * f, y, z + dz * L * f, P.steel, .11, .11, .34 - .16 * f, t + .10 * f, i * .8); } a.s.rib.arc(t, .3, x, y, z, x + dx * L, y - .3, z + dz * L, .3, .07, .05, pal, .5, .5); }

export function zeilen({ TELE, HIT, pop, rubble }) {
  const schlag = (a, c, x, z, R, pal) => { const { t } = c, y = H(x, z); pop(a, t, x, y + .5, z, 1.7, pal, 7); a.d.shock(t, x, z, R, .42, pal, 1.4, R * .32); a.d.cracks(t, x, z, R * .8, 4, pal, 1.6, .1, 1.4); a.w?.cracks(t, x, z, R * .6, 5); rubble(a, t, x, z, 9, 7.5, .19, pal, .3); a.p.burst(FX.dust, x, y + .2, z, 14, pal, 1.5, 0, 0, 0, 1, R * .5, t); a.p.burst(FX.sparkBig, x, y + .4, z, 12, pal, 1, 0, 0, 0, 1, .4, t); a.shake(.26, x, z); };
  const rund = (a, c, pal, hoch = 1.0) => { const { t, x, z, R } = c, y = H(x, z), w = Math.random() * 6; for (let i = 0; i < 2; i++) a.s.arcs.add(t + i * .09, x, y + hoch + i * .2, z, w + i * 3.1, rnd(-.08, .08), R * .84, R * .3, 0, 5.2, .36, pal, 1.35 - i * .3, 0, .12); a.d.shock(t, x, z, R, .4, pal, 1.1, R * .24); a.p.burst(FX.dust, x, y + .2, z, 10, pal, 1.2, 0, 0, 0, 1, R * .6, t); a.light(t, x, z, R * 1.2, pal.mid, 2.6, .4); a.shake(.14, x, z); };
  const ruf = (a, c, pal, cell) => { const { t, x, z, R } = c, y = H(x, z); for (let i = 0; i < 3; i++) a.d.shock(t + i * .1, x, z, R * (1 - i * .16), .55, pal, 1.2 - i * .3, R * .14, .06, .6); a.p.burst(FX.dust, x, y + .2, z, 8, pal, 1.2, 0, 0, 0, 1, 1.2, t); a.light(t, x, z, R * .8, pal.mid, 2.6, .5); forT(a, c, u => { const d = Math.hypot(u.x - x, u.z - z) / R * .3; a.p.one(FX.mote, u.x, H(u.x, u.z) + 1.5, u.z, pal, .34, .28, .6, t + d, 0, 0, 0, 1.8, 0, cell); a.d.shock(t + d, u.x, u.z, .9, .3, pal, .9, .4); }); };
  const welle = { // läuft mit sim.zones mit
    start(a, c, life) { const { t, x, z, R } = c; a.d.shock(t, x, z, R, .4, T, 1.3, R * .3); gischt(a, t, x, z, R, 1); a.light(t, x, z, R * 1.6, T.mid, 1.2, life, 1); a.shake(.24, x, z); },
    run(a, c, k, dt) { const { t, x, z, R, dx, dz } = c, qx = -dz, qz = dx; for (let i = a.count(110, dt); i--;) { const s = rnd(-1, 1) * R, h = 1 - (s / R) * (s / R) * .6, px = x + qx * s, pz = z + qz * s, y = H(px, pz); a.p.one(FX.smoke, px, y + rnd(.2, 1.5) * h, pz, T, .55, 1.1, .5, t, Math.random() * 6, 0, dx * 5, rnd(.5, 2), dz * 5); } for (let i = a.count(75, dt); i--;) { const s = rnd(-1, 1) * R, px = x + qx * s, pz = z + qz * s; a.p.burst(FX.shard, px, H(px, pz) + rnd(.8, 1.7), pz, 1, T, .7, 0, dx, dz, .25, .2, t); } if (Math.random() < dt * 9) { a.d.shock(t, x, z, R * 1.1, .5, T, .8, R * .3, .4); a.d.dustRing(t, x, z, R * .7, 1.2); } },
  };
  return {
    HE_Iva_Q: { pal: T, tele: TELE.line, hit(a, c) { const u = c.sim?.units.get(c.targets?.[0]), x = u ? u.x : c.x + c.dx * c.L, z = u ? u.z : c.z + c.dz * c.L, y = H(c.x, c.z) + 1.4, { t } = c; a.s.rib.arc(t, .34, c.x, y, c.z, x, H(x, z) + 1.1, z, .25, .09, .05, P.steel, .9, .06); a.p.one(FX.slash, x, H(x, z) + 1.1, z, T, .5, 1.6, .16, t + .05, Math.atan2(c.dz, c.dx)); if (u) { pop(a, t + .05, x, H(x, z) + 1.1, z, .8, T, 4); gischt(a, t, x, z, 1, .6, -c.dx, -c.dz); a.shake(.1, x, z); } } },
    HE_Iva_W: { pal: T, tele: TELE.self, hit(a, c) { rund(a, c, T); gischt(a, c.t, c.x, c.z, c.R, .8); } },
    HE_Iva_E: { pal: T, aura: 0 },
    HE_Iva_R: { pal: T, tele: TELE.line, zone: welle },
    HE_Anchor_Q: { pal: T, tele: TELE.circle, hit(a, c) { schlag(a, c, c.tx, c.tz, c.R, T); gischt(a, c.t, c.tx, c.tz, c.R, .8); } },
    HE_Anchor_W: { pal: T, tele: TELE.gather, hit(a, c) { ruf(a, c, T, 71); } },
    HE_Anchor_E: { pal: T, aura: 0 },
    HE_Anchor_R: { pal: T, tele: TELE.self, hit(a, c) { const { t, x, z, R } = c; a.d.spiral(t, x, z, R, 1.1, T, 1.3, 3, .5); for (let i = 0; i < 3; i++) a.d.shock(t + i * .12, x, z, R * (1 - i * .25), .4, T, 1.1, R * .2, .8); for (let i = 0; i < 26; i++) { const an = Math.random() * TAU, r = R * rnd(.5, 1); a.p.one(FX.smoke, x + Math.cos(an) * r, H(x, z) + rnd(.2, .8), z + Math.sin(an) * r, T, .5, .9, .55, t, 0, 0, -Math.cos(an) * r * 1.5, .4, -Math.sin(an) * r * 1.5); } gischt(a, t + .2, x, z, 1.6, 1.4); a.light(t, x, z, R * 1.2, T.mid, 3, .6); a.shake(.24, x, z); } },
    HE_Tarek_Q: { pal: B, tele: TELE.cone, hit: HIT.cone },
    HE_Tarek_W: { pal: B, tele: TELE.gather, hit(a, c) { ruf(a, c, B, 62); forT(a, c, u => a.s.tubes.add(TUBE.WALL, c.t, u.x, u.z, .8, .7, 1.5, .8, B, .8)); } },
    HE_Tarek_E: { pal: B, aura: 0 },
    HE_Tarek_R: { pal: B, tele: TELE.line, hit(a, c) { HIT.line(a, c); a.d.rift(c.t, c.x, c.z, c.dx, c.dz, c.L, c.half * .55, 5, B, 2.6, .28, 1.6); a.w?.cracks(c.t, c.x + c.dx * 2, c.z + c.dz * 2, 2.6, 6); } },
    HE_Nara_Q: { pal: B, tele: TELE.line, hit: HIT.dash },
    HE_Nara_W: { pal: B, tele: TELE.line, hit(a, c) { const { t, x, z, dx, dz, L } = c, y = H(x, z) + 1.6; a.s.rib.arc(t, .2, x, y, z, x + dx * L, y - .5, z + dz * L, .1, .3, .05, B, 1.6, .04); for (let i = 1; i < 5; i++) a.p.burst(FX.sparkBig, x + dx * L * i / 5, y - .3, z + dz * L * i / 5, 4, B, .8, i * .015, dx, dz, .2, .15, t); a.d.path(t, x, z, dx, dz, L, c.half * .5, .5, B, .8, .1); a.shake(.1, x, z); } },
    HE_Nara_E: { pal: B, aura: 0 },
    HE_Nara_R: { pal: B, tele: TELE.self, hit(a, c) { if (!c.n && !c.targets?.length) return; schlag(a, c, c.x, c.z, c.R, B); a.p.burst(FX.smoke, c.x, H(c.x, c.z) + 1.8, c.z, 3, P.steel, .6, 0, c.dx, c.dz, .2, .2, c.t); } },
    HE_Rauk_Q: { pal: D, tele: TELE.gather, hit(a, c) { ruf(a, c, D, 65); } },
    HE_Rauk_W: { pal: D, tele: TELE.line, hit: HIT.dash },
    HE_Rauk_E: { pal: D, aura: 0 },
    HE_Rauk_R: { pal: D, tele: TELE.circle, hit(a, c) { if (!c.n) { absprung(a, c); return; } schlag(a, c, c.x, c.z, c.R, D); a.d.cracks(c.t, c.x, c.z, c.R * 1.05, 7, D, 2.4, .14, 1.8); a.shake(.4, c.x, c.z); } },
    HE_Hekka_Q: { pal: D, tele: TELE.line, hit(a, c) { const { t, x, z, dx, dz, L } = c, ex = x + dx * L, ez = z + dz * L; kette(a, t, x, z, dx, dz, L, P.steel); a.d.path(t, x, z, dx, dz, L, c.half * .6, .55, D, .7, .12); pop(a, t + .12, ex, H(ex, ez) + .8, ez, 1.1, D, 5); a.p.burst(FX.dust, ex, H(ex, ez) + .2, ez, 6, D, 1.2, .12, dx, dz, .5, .4, t); rubble(a, t + .12, ex, ez, 4, 5, .13, D, .2); a.shake(.14, ex, ez); } },
    HE_Hekka_W: { pal: D, tele: TELE.self, hit(a, c) { rund(a, c, D); kette(a, c.t, c.x, c.z, c.dx, c.dz, c.R * .85, P.steel); } },
    HE_Hekka_E: { pal: D, aura: 0 },
    HE_Hekka_R: { pal: D, tele: TELE.self, hit(a, c) { if (!c.targets?.length && !c.n) return; if (c.n < 4) rund(a, c, D, .8 + (c.n % 3) * .25); else { schlag(a, c, c.x, c.z, c.R, D); a.shake(.36, c.x, c.z); } } },
  };
  function absprung(a, c) { const o = c.from ?? c, y = H(o.x, o.z); a.d.dustRing(c.t, o.x, o.z, 1.8, 1.2); a.p.burst(FX.dust, o.x, y + .2, o.z, 8, D, 1.3, 0, 0, 0, 1, .6, c.t); }
}

const dreh = new Float32Array(2);
export const BEFEHLE = {
  campPitch(a, e) { const { x, z } = e, t = a.t; if (!a.visible(x, z)) return; a.d.shock(t, x, z, 9, .7, B, 1.2, 2); a.d.dustRing(t, x, z, 3.4, 2); a.p.burst(FX.dust, x, H(x, z) + .3, z, 16, B, 1.8, 0, 0, 0, 1, 2, t); a.light(t, x, z, 8, B.mid, 2.4, .8); },
  campPack(a, e, sim) { const u = sim.units.get(e.id); if (u && a.visible(u.x, u.z)) a.p.burst(FX.dust, u.x, H(u.x, u.z) + .3, u.z, 10, B, 1.5, 0, 0, 0, 1, 2, a.t); },
  stampede(a, e, sim) { const { x, z } = e, t = a.t; if (a.visible(x, z)) { for (let i = 0; i < 2; i++) a.d.shock(t + i * .12, x, z, 10 - i * 2, .5, B, 1.1, 1.6, .1, .8); a.shake(.2, x, z); } for (const id of e.ids || []) { const u = sim.units.get(id); if (u && a.visible(u.x, u.z)) a.p.burst(FX.dust, u.x, H(u.x, u.z) + .2, u.z, 3, B, 1.2, 0, -u.dx, -u.dz, .3, .3, t); } },
  shieldwall(a, e, sim) { const { x, z } = e, t = a.t; if (a.visible(x, z)) { a.d.shock(t, x, z, 9, .55, T, 1.2, 2); a.light(t, x, z, 8, T.mid, 2, .5); } for (const id of e.ids || []) { const u = sim.units.get(id); if (u && a.visible(u.x, u.z)) { a.d.shock(t, u.x, u.z, 1, .35, T, 1, .4); a.p.one(FX.mote, u.x, H(u.x, u.z) + 2, u.z, T, .3, .5, .5, t, 0, 0, 0, .6, 0, 61); } } },
  tide(a, e, sim) { // Welle durch die Reihen der Seeleute: nach außen bei Flut, nach innen bei Ebbe
    const t = a.t; let n = 0; for (const u of sim.units.values()) { if (u.team !== e.team || u.dead || u.race !== 'Tideshell' || !a.visible(u.x, u.z)) continue; if (u.kind === 'hero') { a.d.shock(t, u.x, u.z, 7, .8, T, 1.1, 1.8, e.flood ? .1 : .9); gischt(a, t, u.x, u.z, 2, 1); } else if (n++ < 24) a.d.shock(t + rnd(0, .25), u.x, u.z, 1.6, .5, T, .8, .5, e.flood ? .1 : .9); } },
  prey(a, e, sim) { const u = sim.units.get(e.target); if (!u || !a.visible(u.x, u.z)) return; const t = a.t, y = H(u.x, u.z); a.d.shock(t, u.x, u.z, 4.5, .5, D, 1.4, 1, .9); a.p.one(FX.mote, u.x, y + 2.6, u.z, D, 1.6, .7, .45, t, 0, 0, 0, 0, 0, 65); },
};
/** Dauerzeichen: Beute mit einem Bogen je umstellter Seite, Umkreis des Lagers, Gezeiten unter den Helden */
export function dauerzeichen(a, S, sim, marks, alpha, teamPal) {
  const ort = u => { dreh[0] = u.px + (u.x - u.px) * alpha; dreh[1] = u.pz + (u.z - u.pz) * alpha; return a.visible(dreh[0], dreh[1]); };
  for (const t in S.prey) { const q = S.prey[t], u = q && sim.units.get(q.id); if (!u || u.dead || sim.hidden?.(u) || !ort(u)) continue; const x = dreh[0], z = dreh[1], g = H(x, z), r = Math.max(1.1, u.radius * 1.8), k = Math.min(1, (q.until - sim.time) * 2); marks.add(0, x, z, r, D.hot, .95 * k, 0, 0, .05, .07); marks.add(0, x, z, r * 1.22, D.mid, (.25 + .75 * Math.min(1, q.bonus / S.P.beute.bonus)) * k, 0, 0, .04 + .10 * q.bonus / S.P.beute.bonus, .065); a.icon(x, g + (u.kind === 'hero' ? 4.1 : u.radius > 1.1 ? 5 : 3.1), z, .5, D.hot, k, 65, 0); }
  for (const s in S.camps) { const c = S.camps[s]; if (!c || c.dead || !a.visible(c.x, c.z)) continue; const R = S.P.lager.healRadius, p = teamPal[c.team]; marks.add(0, c.x, c.z, R, p.hot, .55, 0, 0, .012, .05); }
  for (const p of sim.players) if (p?.sonder === 'flut' && p.heroAlive) { const u = sim.units.get(p.heroId); if (!u || sim.hidden?.(u) || !ort(u)) continue; const f = (a.t * .7) % 1, k = S.tide[p.team].flood ? f : 1 - f; marks.add(0, dreh[0], dreh[1], 1.3 + .9 * k, T.hot, .42 * Math.sin(f * 3.14159), 0, 0, .03, .06); }
}
