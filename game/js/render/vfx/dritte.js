// Zauber der dritten Helden: Haldor (Tideshell), Batur (Bronzehorn), Varga (Dunefang).
// Alles Verstellbare steht oben in WERTE; die Modelle (Pflock, Netz, Lagerseite, Speer) stehen in stuecke.js und werden mit den Geschossen angelegt und vorgewärmt.
// zeilenDritte(...) liefert die Zeilen für TABLE in abilities.js. Ein anderer Entwurf eines Helden braucht nur seine Zeilen hier.
import { rnd, heightAt as H, PALETTES as P } from './core.js';
import { FX } from './particles.js';
import { TIER } from './natur.js';
const TAU = Math.PI * 2, T = P.tide, B = P.amber, D = P.salt, SCHNEE = { ...P.amber, dust: new Float32Array([.62, .67, .72]) };

export const WERTE = {
  hornstoss: { hoehe: 1.45, dauer: .62, tropfen: 9 },                       // Kegelwelle: Höhe, Laufzeit, Tropfen je Strahl
  springflut: { hoehe: .62, steigt: .55, faellt: .7, spritzer: 5 },          // stehendes Wasser: Höhe in m, Sekunden zum Steigen und Ablaufen, Spritzer je Sekunde
  tieferRuf: { hoehe: [1.05, 1.3, 1.6], dauer: .72 },                        // drei Ringe, jeder höher
  pflock: { flug: .11, groesse: 1.25, haelt: 1.5, daneben: .8 },             // haelt = Festnageln in regeln
  lager: { pflock: 1.35, seil: .95, glut: 14 },                               // Größe der vier Pflöcke, Höhe der Tuchseile, Funken je Sekunde
  herde: { reihen: [[0, 3, .74], [-3.4, 2, .42]], groesse: 1.4, fell: [.46, .31, .19], schnee: 12 }, // [Abstand zur Spitze, Tiere, Anteil der Breite], Fellfarbe, Staub je Sekunde
  netz: { flug: .15, groesse: .82, haelt: 1.2, beute: 2 },                  // Sekunden wie in regeln
  sprung: { schwung: 2.7 },                                                  // Halbmesser des Rundschlags bei der Landung
  speer: { zeigen: true, laenge: 1.15, vor: .05, zurueck: .13, steckt: .38 },              // Stoß: Sekunden vor und zurück; steckt = so lange bleibt der letzte im Ziel; zeigen: false = nur Strich und Spritzer, falls ihre eigene Bewegung den Stoß zeigt
};
const V = WERTE, flut = c => !!c.sim?.sonder?.tide?.[c.team]?.flood; // wie im Regelwerk: ohne Gezeiten gilt Ebbe
const einheit = (c, i = 0) => c.sim?.units.get(c.targets?.[i]);

export function zeilenDritte({ TELE, rubble, gischt, herde }) {
  /** Stoß mit dem rostigen Speer: schnellt vor, durchs Ziel, und zurück; halt = so lange steckt er. Dunkle Spritzer dahinter */
  const stoss = (a, t, x, z, u, seit, hoch, halt, n) => { const w = V.speer, dx0 = u.x - x, dz0 = u.z - z, l = Math.hypot(dx0, dz0) || 1, dx = dx0 / l, dz = dz0 / l, ax = x - dz * seit, az = z + dx * seit, bx = u.x - dz * seit * .35, bz = u.z + dx * seit * .35, ya = H(x, z) + 1.45, yb = H(u.x, u.z) + hoch, m = Math.hypot(bx - ax, yb - ya, bz - az) || 1, fx = (bx - ax) / m, fy = (yb - ya) / m, fz = (bz - az) / m;
    a.proj.stelle({ t, dauer: w.vor + halt + w.zurueck, zeig(s, p) { const k = s < w.vor ? s / w.vor : Math.min(1, 1 - (s - w.vor - halt) / w.zurueck), g = m * (.35 + .65 * k) + .35 * k - 1.05 * w.laenge; if (w.zeigen) p.setz(p.speer, ax + fx * g, ya + fy * g, az + fz * g, .4, fx, fy, fz, w.laenge, 0); if (s < w.vor + .05) { const h = Math.max(.2, g - 1.6); a.s.rib.streak(ax + fx * h, ya + fy * h, az + fz * h, ax + fx * (g + .8), ya + fy * (g + .8), az + fz * (g + .8), .12, D.dust, D.dust, .35); } } });
    a.w?.spritzer?.(t + w.vor, u.x, yb, u.z, n, dx, dz, 5.5); a.w?.cut?.(t + w.vor, u.x, yb, u.z, .5, Math.atan2(-dz, dx) + rnd(-.3, .3)); return [dx, dz]; };
  const spiegel = { // Haldors Springflut: Wasser steht im Kreis
    start(a, c, life) { const { t, x, z, R } = c, w = V.springflut; a.n.teich(t, x, z, R, w.hoehe, life, w.steigt, w.faellt); a.n.ring(t, x, z, .8, R * .97, .5, .6, 1.4, .9); gischt(a, t, x, z, R * .7, .8); a.light(t, x, z, R * 1.2, T.mid, .3, life, 1); a.shake(.14, x, z); },
    run(a, c, _, dt) { const { t, x, z, R } = c; for (let i = a.count(V.springflut.spritzer, dt); i--;) { const w = Math.random() * TAU, r = R * Math.sqrt(Math.random()) * .9; a.n.tropfen(a, t, x + Math.cos(w) * r, H(x, z) + V.springflut.hoehe, z + Math.sin(w) * r, 2, Math.cos(w), Math.sin(w), 1); } },
  };
  const lager = { // Baturs Lagerplatz: vier Pflöcke, dazwischen Seile mit rotem Tuch; die Seile stehen genau auf der Grenze der Heilung
    start(a, c, life) { const { t, x, z, R, dx, dz } = c, w = V.lager, E = [[1, 1], [-1, 1], [-1, -1], [1, -1]].map(([p, q]) => [x + dx * R * p - dz * R * q, z + dz * R * p + dx * R * q]);
      for (let i = 0; i < 4; i++) { const [ex, ez] = E[i], [nx, nz] = E[(i + 1) % 4], t0 = t + i * .07, y = H(ex, ez), ny = H(nx, nz), l = Math.hypot(nx - ex, nz - ez), qx = (nx - ex) / l, qz = (nz - ez) / l, qy = (ny - y) / l;
        a.proj.stelle({ t: t0, dauer: life - i * .07, zeig(s, p) { const rein = Math.min(1, s / .13), raus = Math.max(0, 1 - (this.dauer - s) / .35), h = y + .62 * w.pflock + 2.6 * (1 - rein) * (1 - rein) - 1.6 * raus; p.setz(p.pflock, ex, h, ez, i * 1.3, .05, -1, .04, w.pflock, 0); } });
        a.proj.stelle({ t: t + .34 + i * .05, dauer: life - .34 - i * .05, zeig(s, p) { const auf = Math.min(1, s / .22), ab = Math.min(1, (this.dauer - s) / .3), k = auf * (2 - auf) * ab; p.setz(p.seite, ex, y + w.seil * k + .02, ez, 0, qx, qy, qz, .25 + .75 * k + .03 * Math.sin(a.t * 2.3 + i * 2), 2 + l); } });
        a.p.burst(FX.dust, ex, y + .15, ez, 4, B, 1.1, .12 + i * .07, 0, 0, 1, .3, t); a.w?.cracks(t0 + .12, ex, ez, .8, 5); rubble(a, t0 + .12, ex, ez, 2, 3.5, .10, B, .2); }
      a.light(t + .2, x, z, R * 1.25, B.mid, 2, life, 1); a.shake(.16, x, z); },
    run(a, c, _, dt) { const { t, x, z, R, dx, dz } = c; for (let i = a.count(V.lager.glut, dt); i--;) { const p = rnd(-.9, .9) * R, q = rnd(-.9, .9) * R, px = x + dx * p - dz * q, pz = z + dz * p + dx * q; a.p.burst(FX.ember, px, H(px, pz) + .2, pz, 1, B, 1.1, 0, 0, 0, 1, .2, t); } },
  };
  const herdeR = { // Baturs Herde: läuft mit sim.zones mit
    start(a, c, life) { const { t, x, z, dx, dz, R, v } = c; for (const [ab, n, b] of V.herde.reihen) herde(a, t, TIER.OCHSE, x + dx * (ab + 1), z + dz * (ab + 1), dx, dz, n, R * b, v, V.herde.groesse, life + .35, B, 1, V.herde.fell); a.n.spur(t, x, z, dx, dz, v * life, R * .8, 4.5); a.p.burst(FX.dust, x, H(x, z) + .3, z, 14, SCHNEE, 1.8, 0, dx, dz, .5, R * .6, t); a.shake(.38, x, z); },
    run(a, c, _, dt) { const { t, x, z, dx, dz, R } = c; for (let i = a.count(V.herde.schnee, dt); i--;) { const s = rnd(-.95, .95) * R, px = x - dz * s, pz = z + dx * s; a.p.burst(FX.dust, px, H(px, pz) + .25, pz, 1, Math.random() < .55 ? SCHNEE : B, 1.7, 0, dx, dz, .5, .4, t); if (Math.random() < .4) rubble(a, t, px, pz, 1.5, 5, .14, B, .1, dx, dz); } if (Math.random() < dt * 5) a.shake(.16, x, z); },
  };
  return {
    // ---------- Haldor, Tideshell ----------
    HE_Haldor_Q: { pal: T, tele: TELE.cone, hit(a, c) { // Flut: Welle läuft hinaus. Ebbe: sie läuft vom Rand auf ihn zu
      const { t, x, z, dx, dz, R, half } = c, f = flut(c), w = V.hornstoss, y = H(x, z), v = R * .82 / w.dauer, b = R * Math.sin(half) * .86, k = f ? 1 : -1;
      const o = a.n.front(t, x + dx * (f ? .9 : R * .98), z + dz * (f ? .9 : R * .98), dx * k, dz * k, v, b, w.hoehe, w.dauer + .25, 2.6); if (o) o.eng = f ? 0 : .40;
      for (let i = -2; i < 3; i++) { const q = Math.atan2(dz, dx) + i * half * .4, sx = Math.cos(q), sz = Math.sin(q), r = f ? 1.1 : R * .8; a.n.tropfen(a, t, x + sx * r, y + (f ? 1.5 : .6), z + sz * r, w.tropfen, sx * k, sz * k, f ? 9 : 6); a.p.burst(FX.smoke, x + sx * r, y + (f ? 1.1 : .4), z + sz * r, 1, T, .8, i === 0 ? 0 : .04, sx * k, sz * k, .15, .3, t); }
      a.light(t, x + dx * R * .5, z + dz * R * .5, R, T.mid, 1.2, .45); a.shake(.18, x, z); } },
    HE_Haldor_W: { pal: T, tele: TELE.circle, zone: spiegel },
    HE_Haldor_E: { pal: T, aura: 0 },
    HE_Haldor_R: { pal: T, tele: TELE.self, hit(a, c) { const { t, x, z, R, n } = c; if (!n && !c.targets?.length) return; const f = flut(c), i = Math.min(2, Math.max(0, n - 1)), w = V.tieferRuf, h = w.hoehe[i];
      if (f) { a.n.ring(t, x, z, 1, R, h, w.dauer, 2.8); a.n.krone(t, x, z, 1.5, 1.5 + i * .4, .6, .85); } else { a.n.ring(t, x, z, R, 1.3, h, w.dauer, 3); a.n.krone(t + w.dauer * .92, x, z, 1.5, 1.7 + i * .4, .6, .85); }
      gischt(a, t + (f ? 0 : w.dauer * .85), x, z, 2 + i, .6 + i * .2); a.light(t, x, z, R * 1.1, T.mid, 1.2 + i * .3, .55); a.shake(.16 + i * .06, x, z); } },
    // ---------- Batur, Bronzehorn ----------
    HE_Batur_Q: { pal: B, tele: TELE.line, hit(a, c) { const { t, x, z, dx, dz, L } = c, w = V.pflock, u = einheit(c), q = c.points?.[1], ex = u ? u.x : q ? q[0] : x + dx * L, ez = u ? u.z : q ? q[1] : z + dz * L, r = u ? u.radius + .55 : 0, fx = ex - dx * r + dz * r * .5, fz = ez - dz * r - dx * r * .5, y0 = H(x, z) + 1.5, y1 = H(fx, fz) + .50 * w.groesse;
      a.proj.stelle({ t, dauer: w.flug + (u ? w.haelt : w.daneben), zeig(s, p, sim, al) { const k = Math.min(1, s / w.flug), px = x + dx * .8 + (fx - x - dx * .8) * k, pz = z + dz * .8 + (fz - z - dz * .8) * k, weg = Math.max(0, 1 - (this.dauer - s) / .25), y = y0 + (y1 - y0) * k - weg * 1.3; if (k < 1) p.setz(p.pflock, px, y, pz, s * 20, dx, (y1 - y0) / Math.max(2, L), dz, w.groesse, 0); else p.setz(p.pflock, px, y, pz, .4, dx * .5, -.82, dz * .5, w.groesse, 0);
        const v = u && sim.units.get(u.id); if (k === 1 && v && !v.dead && !weg) { const vx = v.px + (v.x - v.px) * al, vz = v.pz + (v.z - v.pz) * al; p.seil(px - dx * .3, y + .55 * w.groesse, pz - dz * .3, vx, H(vx, vz) + .75, vz, .030, .04); } } }); // Seil vom Ring zum Festgenagelten
      a.s.rib.arc(t, .16, x + dx, y0, z + dz, fx, y1 + .3, fz, .05, .05, .16, B, .8, .05); const t1 = t + w.flug; a.w?.cracks(t1, fx, fz, u ? 1.5 : 1, 4); rubble(a, t1, fx, fz, 6, 5.5, .15, B, .2, dx * .3, dz * .3); a.p.burst(FX.dust, fx, H(fx, fz) + .2, fz, 7, B, 1.3, w.flug, dx, dz, .6, .4, t); a.shake(u ? .2 : .1, fx, fz); if (u) a.d.shock(t1, fx, fz, 3, .34, B, .55, .7); } }, // Ring: 3 m, so weit reicht der halbe Schaden
    HE_Batur_W: { pal: B, tele(a, c) { a.d.line(c.t, c.tx - c.dx * c.R, c.tz - c.dz * c.R, c.dx, c.dz, c.R * 2, c.R, c.T, B, c.foe); }, zone: lager },
    HE_Batur_E: { pal: B, aura: 0 },
    HE_Batur_R: { pal: B, tele: TELE.line, zone: herdeR },
    // ---------- Varga, Dunefang ----------
    HE_Varga_Q: { pal: D, tele: null, hit(a, c) { const u = einheit(c); if (!u) return; const { t, x, z } = c, w = V.netz, l = Math.hypot(u.x - x, u.z - z) || 1, dx = (u.x - x) / l, dz = (u.z - z) / l, S = w.groesse * Math.max(1, u.radius * 1.55 + .15), beute = c.sim.sonder?.preyOf?.(c.team) === u.id, id = u.id, y0 = H(x, z) + 1.7, dreh = rnd(-.4, .4);
      a.proj.stelle({ t, dauer: w.flug + (beute ? w.beute : w.haelt), zeig(s, p, sim, al) { const v = sim.units.get(id); let vx = this.vx ?? u.x, vz = this.vz ?? u.z; if (v && !v.dead) { vx = this.vx = v.px + (v.x - v.px) * al; vz = this.vz = v.pz + (v.z - v.pz) * al; } const k = Math.min(1, s / w.flug), g = H(vx, vz), tot = !v || v.dead ? this.tot ??= s : null, faellt = tot === null ? 0 : Math.min(1, (s - tot) / .3), weg = Math.max(0, 1 - (this.dauer - s) / .25), kipp = Math.min(1, s / w.flug * k + Math.max(0, s - w.flug) / .06), y = y0 + (g + 1.15 * S - y0) * k + .8 * k * (1 - k) - (faellt * .75 + weg) * 1.15 * S;
          const zuck = k < 1 ? 0 : .06 * Math.sin(s * 19) * Math.max(0, 1 - s * .7), fx = dx * (1 - kipp) + zuck, fz = dz * (1 - kipp) + zuck * .6, fy = -kipp - .001, n = Math.hypot(fx, fy, fz); p.setz(p.netz, x + (vx - x) * k, y, z + (vz - z) * k, dreh, fx / n, fy / n, fz / n, S * (.45 + .55 * k), 0); } });
      const y = H(u.x, u.z); a.p.burst(FX.dust, u.x, y + .2, u.z, 8, D, 1.2, w.flug, dx, dz, .7, .8, t); a.w?.spritzer?.(t + w.flug, u.x, y + 1.1, u.z, 5, dx, dz, 3); rubble(a, t + w.flug, u.x, u.z, 2, 3.5, .1, D, .1); a.shake(.1, u.x, u.z); } },
    HE_Varga_W: { pal: D, tele: null, hit(a, c) { const { t, x, z, dx, dz } = c, u = einheit(c);
      if (!u) { a.d.dustRing(t, x, z, 1.7, 1.1); a.p.burst(FX.dust, x, H(x, z) + .2, z, 9, D, 1.4, 0, -dx, -dz, .5, .4, t); const l = Math.hypot(c.tx - x, c.tz - z); for (let i = 1; i < 5; i++) { const f = l * i / 5; a.p.burst(FX.dust, x + dx * f, H(x, z) + .5, z + dz * f, 1, D, 1, i * .05, -dx, -dz, .3, .2, t); } return; } // Absprung
      const y = H(u.x, u.z), [sx, sz] = stoss(a, t, x, z, u, 0, 1.25, .12, 12); a.w?.swing?.(t, x, H(x, z) + 1.1, z, V.sprung.schwung, Math.atan2(sx, sz), Math.random() < .5 ? 1 : -1, .15); a.d.dustRing(t, x, z, 1.9, 1.3); a.p.burst(FX.dust, x, H(x, z) + .2, z, 9, D, 1.4, 0, 0, 0, 1, .7, t); rubble(a, t, x, z, 4, 5, .12, D, .2); a.shake(.2, x, z); } },
    HE_Varga_E: { pal: D, aura: 0 },
    HE_Varga_R: { pal: D, tele: null, hit(a, c) { const u = einheit(c), { t, x, z, n } = c; if (!u) return; const i = Math.max(1, n), ende = i > 4 || u.dead, s = [0, .34, -.30, .12, -.38, 0][Math.min(5, i)], [dx, dz] = stoss(a, t, x, z, u, s, [0, 1.45, 1.05, 1.6, .9, 1.25][Math.min(5, i)], ende ? V.speer.steckt : 0, ende ? 16 : 7);
      a.p.burst(FX.dust, x, H(x, z) + .15, z, 2, D, 1, 0, -dx, -dz, .3, .3, t); if (ende) { a.light(t, u.x, u.z, 4.5, D.mid, 1.6, .35); a.d.dustRing(t, u.x, u.z, 2.1, 1.4); a.p.burst(FX.dust, u.x, H(u.x, u.z) + .2, u.z, 9, D, 1.4, 0, dx, dz, .6, .5, t); rubble(a, t, u.x, u.z, 5, 5, .13, D, .2, dx * .3, dz * .3); } a.shake(ende ? .26 : .09, u.x, u.z); } },
  };
}
/** Beute gefallen, Vargas letzte Fähigkeit ist sofort wieder bereit: Staub wirbelt um sie auf */
export function bereit(a, e, sim) { const u = sim.units.get(e.id); if (!u || !a.visible(u.x, u.z)) return; const t = a.t, y = H(u.x, u.z); a.d.shock(t, u.x, u.z, 2.6, .5, D, 1.1, .5); for (let i = 0; i < 10; i++) a.p.orbit(FX.ember, u.x, y + .2, u.z, D, 1.4, i / 10 * TAU, 5, 1.6, -.6, .09, .7, t); a.light(t, u.x, u.z, 5, D.mid, 1.8, .5); }
