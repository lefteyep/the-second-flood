// Zauber und Volksbefehle von Tideshell, Bronzehorn und Dunefang: gerechnetes Wasser, Herden aus Staub, gerissener Boden (natur.js), geworfene Waffen (projectiles.js). Keine runden Zeichen mit Strahlen am Boden.
// zeilen(...) liefert die Zeilen für TABLE in abilities.js, BEFEHLE die Ereignisse der Volksbefehle für combat.js.
import { rnd, heightAt as H, PALETTES as P, WHITE } from './core.js';
import { FX } from './particles.js';
import { TUBE } from './shapes.js';
import { TIER } from './natur.js';
import { zeilenDritte, bereit } from './dritte.js';
const TAU = Math.PI * 2, T = P.tide, B = P.amber, D = P.salt;
/** Aufschlag im Wasser: Krone, Tropfen, Dunst */
function gischt(a, t, x, z, R, k = 1, dx = 0, dz = 0) { const y = H(x, z), s = dx || dz ? .3 : 1; for (let i = 0; i < 6; i++) { const w = i + Math.random(); a.w?.wasser?.(t, x, y + .3, z, 4 * k, s < 1 ? dx : Math.cos(w), s < 1 ? dz : Math.sin(w), 2 + R * .8); } a.p.burst(FX.smoke, x, y + .3, z, 3 * k, T, .8, 0, dx, dz, s, R * .5, t); }
/** Herde aus Staub: n Tiere laufen nebeneinander los */
function herde(a, t, art, x, z, dx, dz, n, breit, v, size, life, pal, alpha = .85, col = STAUB[art]) { for (let i = 0; i < n; i++) { const s = n > 1 ? (i / (n - 1) - .5) * 2 : 0, o = a.n.tier(t + Math.abs(s) * .07 + Math.random() * .04, art, x - dz * s * breit - dx * Math.abs(s) * .8, z + dx * s * breit - dz * Math.abs(s) * .8, dx, dz, v * rnd(.94, 1.06), size * rnd(.92, 1.08), life, col, alpha); if (o) o.pal = pal; } }
const STAUB = [[.70, .52, .33], [.60, .40, .24]];
const forT = (a, c, f, max = 12) => { const l = c.targets; if (l) for (let i = 0; i < l.length && i < max; i++) { const u = c.sim?.units.get(l[i]); if (u && a.visible(u.x, u.z)) f(u, i); } };

export function zeilen({ TELE, HIT, pop, rubble }) {
  const schlag = (a, c, x, z, R, pal) => { const { t } = c, y = H(x, z); pop(a, t, x, y + .5, z, 1.7, pal, 7); a.d.shock(t, x, z, R, .42, pal, 1.4, R * .32); a.d.cracks(t, x, z, R * .8, 4, pal, .75, .1, 1.4); a.w?.cracks(t, x, z, R * .6, 5); rubble(a, t, x, z, 9, 7.5, .19, pal, .3); a.p.burst(FX.dust, x, y + .2, z, 14, pal, 1.5, 0, 0, 0, 1, R * .5, t); a.p.burst(FX.sparkBig, x, y + .4, z, 12, pal, 1, 0, 0, 0, 1, .4, t); a.shake(.26, x, z); };
  /** Hekkas Kugel an der Kette: eine volle Drehung, Staub wird mitgerissen */
  const schleuder = (a, c, hoch) => { const { t, x, z, R } = c, y = H(x, z), w = Math.atan2(c.dz, c.dx); a.proj.wurf({ art: 'ball', t, x, z, tx: x, tz: z, ty: hoch, dauer: .40, halt: .05, von: c.id, s: 1.6, dreh: 14, kette: .075, kreis: R * .88, w }); a.d.shock(t + .05, x, z, R, .45, P.steel, .5, R * .2); for (let i = 0; i < 12; i++) { const q = w + i / 12 * TAU, u = Math.cos(q), v = Math.sin(q); a.p.burst(FX.dust, x + u * R * .8, y + .25, z + v * R * .8, 2, D, 1.25, i / 12 * .36, -v, u, .3, .3, t); } a.shake(.16, x, z); };
  const ruf = (a, c, pal) => { const { t, x, z, R } = c, y = H(x, z); a.d.shock(t, x, z, R, .5, pal, .8, R * .12, .06, .6); a.p.burst(FX.dust, x, y + .2, z, 8, pal, 1.2, 0, 0, 0, 1, 1.2, t); a.light(t, x, z, R * .8, pal.mid, 2.2, .5); };
  const stern = (a, c, art, n, size, pal) => { const w0 = Math.atan2(c.dz, c.dx); for (let i = 0; i < n; i++) { const w = w0 + (i + rnd(-.2, .2)) / n * TAU, dx = Math.cos(w), dz = Math.sin(w), o = a.n.tier(c.t + rnd(0, .1), art, c.x + dx * .8, c.z + dz * .8, dx, dz, c.R / 1.0, size * rnd(.9, 1.1), 1.05, STAUB[art], .85); if (o) o.pal = pal; } };
  const welle = { // läuft mit sim.zones mit
    start(a, c, life) { const { t, x, z, R, dx, dz } = c; a.n.front(t, x, z, dx, dz, c.v || 12, R * 1.12, 2.1, life + .3, 4.2); gischt(a, t, x, z, R, 1); a.light(t, x, z, R * 1.6, T.mid, .8, life, 1); a.shake(.24, x, z); },
    run() {}, // Gischt vom Kamm wirft natur.js
  };
  return {
    ...zeilenDritte({ TELE, rubble, gischt, herde }),
    HE_Iva_Q: { pal: T, tele: TELE.line, hit(a, c) { const u = c.sim?.units.get(c.targets?.[0]), x = u ? u.x : c.x + c.dx * c.L, z = u ? u.z : c.z + c.dz * c.L, { t } = c; a.proj.wurf({ art: 'harpune', t, x: c.x, z: c.z, tx: x, tz: z, dauer: .10, halt: u ? .55 : .3, ziel: u?.id, von: c.id, s: 1.5, tau: .028, zurueck: !u }); if (u) { pop(a, t + .10, x, H(x, z) + 1.1, z, .8, T, 4); gischt(a, t + .10, x, z, 1, .8, -c.dx, -c.dz); a.shake(.1, x, z); } } },
    HE_Iva_W: { pal: T, tele: TELE.self, hit(a, c) { a.n.ring(c.t, c.x, c.z, 1.1, c.R, .95, .55, 1.3); gischt(a, c.t, c.x, c.z, c.R, .7); a.light(c.t, c.x, c.z, c.R, T.mid, 1.4, .4); a.shake(.14, c.x, c.z); } },
    HE_Iva_E: { pal: T, aura: 0 },
    HE_Iva_R: { pal: T, tele: TELE.line, zone: welle },
    HE_Anchor_Q: { pal: T, tele(a, c) { TELE.circle(a, c); a.proj.wurf({ art: 'anker', t: c.t + Math.max(0, c.T - .15), x: c.x, z: c.z, tx: c.tx, tz: c.tz, ty: .55, dauer: .15, halt: 1.35, zurueck: true, von: c.id, s: 1.5, arc: 1.4, dreh: 5, tau: .05 }); }, hit(a, c) { schlag(a, c, c.tx, c.tz, c.R, T); a.n.krone(c.t, c.tx, c.tz, c.R * .62, 2.3, .8); a.n.ring(c.t + .05, c.tx, c.tz, .8, c.R * 1.1, .5, .6, 1.2); gischt(a, c.t, c.tx, c.tz, c.R, 1); } },
    HE_Anchor_W: { pal: T, tele: TELE.gather, hit(a, c) { ruf(a, c, T); a.n.ring(c.t, c.x, c.z, 1, c.R, .45, .8, 1.6, .9); forT(a, c, u => a.n.krone(c.t + Math.hypot(u.x - c.x, u.z - c.z) / c.R * .5, u.x, u.z, .95, 1.0, .7, .85), 7); } },
    HE_Anchor_E: { pal: T, aura: 0 },
    HE_Anchor_R: { pal: T, tele: TELE.self, hit(a, c) { const { t, x, z, R } = c; for (let i = 0; i < 3; i++) a.n.ring(t + i * .16, x, z, R * (1 - i * .12), 1.1, 1.0 - i * .18, .62, 2.8); a.n.krone(t + .56, x, z, 2.2, 3.2, .85); a.d.path && gischt(a, t + .56, x, z, 2.4, 1.4); a.light(t, x, z, R * 1.2, T.mid, 1.8, .7); a.shake(.24, x, z); } },
    HE_Tarek_Q: { pal: B, tele: TELE.cone, hit(a, c) { const { t, x, z, dx, dz, R, half } = c, y = H(x, z), w0 = Math.atan2(dx, dz); for (let i = -1; i < 2; i++) { const w = w0 + i * half * .62, sx = Math.sin(w), sz = Math.cos(w); herde(a, t, TIER.OCHSE, x + sx * .5, z + sz * .5, sx, sz, 1, 0, R * 1.5, 1.0, .72, B); a.p.burst(FX.dust, x + sx * R * .5, y + .2, z + sz * R * .5, 4, B, 1.4, .05, sx, sz, .3, .5, t); } rubble(a, t, x + dx * R * .5, z + dz * R * .5, 5, 5, .13, B, .2); a.shake(.18, x, z); } },
    HE_Tarek_W: { pal: B, tele: TELE.gather, hit(a, c) { ruf(a, c, B); stern(a, c, TIER.OCHSE, 6, 1.1, B); forT(a, c, u => a.s.tubes.add(TUBE.WALL, c.t, u.x, u.z, .8, .7, 1.5, .8, B, .6)); a.shake(.2, c.x, c.z); } },
    HE_Tarek_E: { pal: B, aura: 0 },
    HE_Tarek_R: { pal: B, tele: TELE.line, hit(a, c) { const { t, x, z, dx, dz, L } = c; a.d.rift(t, x, z, dx, dz, L, c.half * .6, 5, B, .95, .28, 1.6); for (let i = 0; i < 6; i++) { const f = L * (i + .5) / 6, px = x + dx * f, pz = z + dz * f, d = i * .045; a.w?.cracks(t + d, px, pz, 1.7, 3); rubble(a, t + d, px, pz, 3, 6, .20, B, .3); a.p.burst(FX.dust, px, H(px, pz) + .2, pz, 5, B, 1.6, d, 0, 0, 1, .8, t); } a.light(t, x + dx * L * .4, z + dz * L * .4, L * .6, B.mid, 1.8, .5); a.shake(.42, x + dx * 3, z + dz * 3); } },
    HE_Nara_Q: { pal: B, tele: TELE.line, hit(a, c) { const { t, x, z, dx, dz, L } = c; herde(a, t, TIER.OCHSE, x - dx, z - dz, dx, dz, 3, 1.5, L / .55, 1.15, .95, B); a.n.spur(t, x, z, dx, dz, L, 1.25, 3.2); for (let i = 0; i < 5; i++) { const f = i / 4; a.p.burst(FX.dust, x + dx * L * f, H(x + dx * L * f, z + dz * L * f) + .2, z + dz * L * f, 4, B, 1.4, f * .5, dx, dz, .4, .8, t); } rubble(a, t + .3, x + dx * L * .7, z + dz * L * .7, 5, 5, .14, B, .4); a.shake(.24, x + dx * L * .5, z + dz * L * .5); } },
    HE_Nara_W: { pal: B, tele: TELE.line, hit(a, c) { const { t, x, z, dx, dz, L } = c, y = H(x, z) + 1.6; a.s.rib.arc(t, .2, x, y, z, x + dx * L, y - .5, z + dz * L, .1, .3, .05, B, 1.6, .04); for (let i = 1; i < 5; i++) a.p.burst(FX.sparkBig, x + dx * L * i / 5, y - .3, z + dz * L * i / 5, 4, B, .8, i * .015, dx, dz, .2, .15, t); a.d.path(t, x, z, dx, dz, L, c.half * .5, .5, B, .8, .1); a.shake(.1, x, z); } },
    HE_Nara_E: { pal: B, aura: 0 },
    HE_Nara_R: { pal: B, tele: TELE.self, hit(a, c) { if (!c.n && !c.targets?.length) return; schlag(a, c, c.x, c.z, c.R, B); a.p.burst(FX.smoke, c.x, H(c.x, c.z) + 1.8, c.z, 3, P.steel, .6, 0, c.dx, c.dz, .2, .2, c.t); } },
    HE_Rauk_Q: { pal: D, tele: TELE.gather, hit(a, c) { ruf(a, c, D); stern(a, c, TIER.HYAENE, 8, 1.15, D); } },
    HE_Rauk_W: { pal: D, tele: TELE.line, hit(a, c) { const { t, x, z, dx, dz, L } = c; herde(a, t, TIER.HYAENE, x - dx * .5, z - dz * .5, dx, dz, 4, 1.7, L / .42, 1.2, .8, D); for (let i = 0; i < 2; i++) { const f = L * (.35 + i * .5); a.n.kratzer(t + .1 + i * .12, x + dx * f, z + dz * f, Math.atan2(dx, dz), 1.5, 3); } for (let i = 0; i < 4; i++) { const f = L * i / 3; a.p.burst(FX.dust, x + dx * f, H(x + dx * f, z + dz * f) + .2, z + dz * f, 4, D, 1.3, i * .1, dx, dz, .4, .7, t); } a.shake(.2, x, z); } },
    HE_Rauk_E: { pal: D, aura: 0 },
    HE_Rauk_R: { pal: D, tele: TELE.circle, hit(a, c) { if (!c.n) { absprung(a, c); return; } schlag(a, c, c.x, c.z, c.R, D); a.d.cracks(c.t, c.x, c.z, c.R * 1.05, 7, D, .95, .14, 1.8); a.n.kratzer(c.t, c.x, c.z, Math.atan2(c.dx, c.dz), c.R * .62, 3.5); a.shake(.4, c.x, c.z); } },
    HE_Hekka_Q: { pal: D, tele: TELE.line, hit(a, c) { const { t, x, z, dx, dz, L } = c, ex = x + dx * L, ez = z + dz * L; a.proj.wurf({ art: 'ball', t, x, z, tx: ex, tz: ez, ty: .8, dauer: .13, halt: .30, von: c.id, s: 1.45, dreh: 14, kette: .075, zurueck: true }); for (let i = 1; i < 5; i++) a.p.burst(FX.dust, x + dx * L * i / 5, H(x, z) + .3, z + dz * L * i / 5, 2, D, 1, i * .025, dx, dz, .3, .3, t); pop(a, t + .12, ex, H(ex, ez) + .8, ez, 1.1, D, 5); a.p.burst(FX.dust, ex, H(ex, ez) + .2, ez, 6, D, 1.2, .12, dx, dz, .5, .4, t); rubble(a, t + .12, ex, ez, 4, 5, .13, D, .2); a.shake(.14, ex, ez); } },
    HE_Hekka_W: { pal: D, tele: TELE.self, hit(a, c) { schleuder(a, c, 1.1); } },
    HE_Hekka_E: { pal: D, aura: 0 },
    HE_Hekka_R: { pal: D, tele: TELE.self, hit(a, c) { if (!c.targets?.length && !c.n) return; if (c.n < 4) schleuder(a, c, .8 + (c.n % 3) * .3); else { schlag(a, c, c.x, c.z, c.R, D); a.shake(.36, c.x, c.z); } } },
  };
  function absprung(a, c) { const o = c.from ?? c, y = H(o.x, o.z); a.d.dustRing(c.t, o.x, o.z, 1.8, 1.2); a.p.burst(FX.dust, o.x, y + .2, o.z, 8, D, 1.3, 0, 0, 0, 1, .6, c.t); }
}

const dreh = new Float32Array(2);
export const BEFEHLE = {
  bereit,
  campPitch(a, e) { const { x, z } = e, t = a.t; if (!a.visible(x, z)) return; a.d.shock(t, x, z, 9, .7, B, 1.2, 2); a.d.dustRing(t, x, z, 3.4, 2); a.p.burst(FX.dust, x, H(x, z) + .3, z, 16, B, 1.8, 0, 0, 0, 1, 2, t); a.light(t, x, z, 8, B.mid, 2.4, .8); },
  campPack(a, e, sim) { const u = sim.units.get(e.id); if (u && a.visible(u.x, u.z)) a.p.burst(FX.dust, u.x, H(u.x, u.z) + .3, u.z, 10, B, 1.5, 0, 0, 0, 1, 2, a.t); },
  stampede(a, e, sim) { const { x, z } = e, t = a.t; let n = 0, mx = 0, mz = 0; for (const id of e.ids || []) { const u = sim.units.get(id); if (!u) continue; mx += u.dx; mz += u.dz; } const l = Math.hypot(mx, mz) || 1; mx /= l; mz /= l; // gemeinsame Richtung, damit es eine Herde wird
    if (a.visible(x, z)) { a.shake(.34, x, z); herde(a, t, TIER.OCHSE, x + mx * 1.5, z + mz * 1.5, mx, mz, 5, 4.4, 8, 1.4, 1.7, B, .98); a.n.spur(t, x, z, mx, mz, 11, 3.2, 4.5); }
    for (const id of e.ids || []) { const u = sim.units.get(id); if (!u || !a.visible(u.x, u.z)) continue; if (n++ < 7) herde(a, t + rnd(.05, .25), TIER.OCHSE, u.x - mx, u.z - mz, (u.dx + mx) / 2 || mx, (u.dz + mz) / 2 || mz, 1, 0, 7.5, 1.1, 1.7, B, .8); if (n < 13) a.p.burst(FX.dust, u.x, H(u.x, u.z) + .2, u.z, 2, B, 1.2, 0, -mx, -mz, .4, .4, t); } },
  shieldwall(a, e, sim) { const { x, z } = e, t = a.t; if (a.visible(x, z)) { a.n.ring(t, x, z, 1, 6.5, .5, .7, 1.4); a.light(t, x, z, 8, T.mid, 1.4, .5); } let n = 0; for (const id of e.ids || []) { const u = sim.units.get(id); if (u && a.visible(u.x, u.z) && n++ < 9) a.n.krone(t + Math.hypot(u.x - x, u.z - z) * .07, u.x + u.dx * .4, u.z + u.dz * .4, .9, 1.15, .75, .9); } },
  tide(a, e, sim) { // Welle durch die Reihen der Seeleute: nach außen bei Flut, nach innen bei Ebbe
    const t = a.t; let n = 0; for (const u of sim.units.values()) { if (u.team !== e.team || u.dead || u.race !== 'Tideshell' || !a.visible(u.x, u.z)) continue; if (u.kind === 'hero') { if (e.flood) { a.n.ring(t, u.x, u.z, 1, 8, 1.35, 1.15, 3); a.n.krone(t, u.x, u.z, 1.6, 2.2, .8); } else { a.n.ring(t, u.x, u.z, 8.5, 1.2, 1.1, 1.1, 3.4); a.n.krone(t + 1.02, u.x, u.z, 1.3, 1.8, .7); } gischt(a, t + (e.flood ? 0 : 1), u.x, u.z, 2, 1); a.light(t, u.x, u.z, 8, T.mid, 1.2, .8); a.shake(.16, u.x, u.z); } else if (n++ < 8) { if (e.flood) a.n.ring(t + rnd(.1, .5), u.x, u.z, .4, 1.9, .4, .6, .8, .8); else a.n.ring(t + rnd(.1, .5), u.x, u.z, 2.1, .4, .35, .6, .9, .8); } } },
  prey(a, e, sim) { const u = sim.units.get(e.target); if (!u || !a.visible(u.x, u.z)) return; const t = a.t, y = H(u.x, u.z), w = Math.random() * TAU; for (let i = 0; i < 5; i++) { const q = w + i / 5 * TAU, dx = -Math.cos(q), dz = -Math.sin(q); herde(a, t, TIER.HYAENE, u.x - dx * 6.5, u.z - dz * 6.5, dx, dz, 1, 0, 8.5, 1.1, .8, D); } a.p.burst(FX.dust, u.x, y + .2, u.z, 8, D, 1.3, .45, 0, 0, 1, .8, t); a.shake(.1, u.x, u.z); },
};
/** Dauerzeichen: Beute mit einem Bogen je umstellter Seite, Umkreis des Lagers, Gezeiten unter den Helden */
export function dauerzeichen(a, S, sim, marks, alpha, teamPal) {
  const ort = u => { dreh[0] = u.px + (u.x - u.px) * alpha; dreh[1] = u.pz + (u.z - u.pz) * alpha; return a.visible(dreh[0], dreh[1]); };
  for (const t in S.prey) { const q = S.prey[t], u = q && sim.units.get(q.id); if (!u || u.dead || sim.hidden?.(u) || !ort(u)) continue; const x = dreh[0], z = dreh[1], g = H(x, z), r = Math.max(1.1, u.radius * 1.8), k = Math.min(1, (q.until - sim.time) * 2), voll = Math.min(1, q.bonus / S.P.beute.bonus), n = Math.min(5, q.sides);
    a.n.marke(x, z, u.id * 1.7, r * 1.45, .95 * k, u.id, Math.min(1, S.P.beute.time - (q.until - sim.time))); // Krallenspuren unter der Beute; je umstellter Seite läuft ein Tier mehr im Kreis
    for (let i = 0; i < n; i++) { const w = a.t * (1.9 + .5 * voll) + i / n * TAU, c = Math.cos(w), d = Math.sin(w), R = r + 1.7; a.n.zeichne(TIER.HYAENE, x + c * R, H(x + c * R, z + d * R), z + d * R, -d, c, 1.0 + .15 * voll, STAUB[1], (.55 + .35 * voll) * k, .10, a.t, i * 1.7, a.n.rx, a.n.rz); }
    a.proj.marken.push(x, g + (u.kind === 'hero' ? 5.3 : u.radius > 1.1 ? 4.6 : 2.9) + .12 * Math.sin(a.t * 4), z, .8 * Math.min(1, k)); } // ein Stoßzahn, Spitze nach unten, schwebt über der Beute
  for (const s in S.camps) { const c = S.camps[s]; if (!c || c.dead || !a.visible(c.x, c.z)) continue; const R = S.P.lager.healRadius, p = teamPal[c.team]; marks.add(0, c.x, c.z, R, p.hot, .55, 0, 0, .012, .05); }
  for (const p of sim.players) if (p?.sonder === 'flut' && p.heroAlive) { const u = sim.units.get(p.heroId); if (!u || sim.hidden?.(u) || !ort(u)) continue; const f = (a.t * .7) % 1, k = S.tide[p.team].flood ? f : 1 - f; marks.add(0, dreh[0], dreh[1], 1.3 + .9 * k, T.hot, .42 * Math.sin(f * 3.14159), 0, 0, .03, .06); }
}
