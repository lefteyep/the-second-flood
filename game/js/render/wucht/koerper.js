// Was ein Schlag mit einem Körper macht. Nur Anzeige: die Regeln sehen davon nichts, Online-Partien bleiben gleich.
// Lebende: Halt der Bewegung (hold), Oberkörper gibt nach (bx, bz), kleiner Versatz (ox, oz). Tote: rutschen oder fliegen, prallen auf, bleiben liegen.
import { MAP, BODEN, OBSTACLES, CORNERS, barracksPos, onArm } from '../../shared/map.js';

const PI2 = Math.PI * 2, wrap = a => a - Math.round(a / PI2) * PI2, clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const BEND = .8, STIFF = 150, DAMP = 10.5, STEP = 1 / 120;          // Feder des Oberkörpers: ein sichtbarer Nachschwinger, dann Ruhe
const POSTS = CORNERS.flatMap((_, t) => [0, 1, 2].map(i => barracksPos(t, i)));
export const MASS = r => clamp(.45 / (r.u?.radius || .5), .22, 1.05) * (r.kind === 'hero' ? .6 : 1); // schwere Gegner wanken weniger

/** Felder am Datensatz einer Figur zurücksetzen */
export function rest(r) { r.hold = r.lag = r.bx = r.bz = r.vbx = r.vbz = r.ox = r.oz = r.vox = r.voz = r.tw = r.shiver = 0; r.hx = r.hz = r.hf = 0; r.ht = -9; r.cy = r.vy = r.vx = r.vz = r.turn = 0; r.landed = false; r.landAt = 0; r.sink = -1; r.drop = false; }

/** Schlag trifft lebende Figur. dx,dz = Stoßrichtung (Einheitsvektor), force 0..1, hold in Sekunden */
export function push(r, dx, dz, force, hold) {
  const f = force * MASS(r), J = 7.5 + 12 * f, limp = r.act === 1 && r.e < r.hitAt ? .55 : 1; // mitten im eigenen Schlag bleibt der Körper fester
  r.vbx += dx * J * limp; r.vbz += dz * J * limp; r.bx = clamp(r.bx + dx * (.05 + .16 * f), -BEND, BEND); r.bz = clamp(r.bz + dz * (.05 + .16 * f), -BEND, BEND);
  r.vox += dx * (2 + 4.5 * f * f); r.voz += dz * (2 + 4.5 * f * f); hold *= Math.min(1, MASS(r) + .25); if (hold > r.hold) r.hold = hold; r.shiver = f > .45 ? .035 * f : 0; r.hx = dx; r.hz = dz;
}
/** Angreifer: Klinge sitzt fest, bei geblocktem Schlag federt er zurück */
export function bite(r, dx, dz, hold, back) { if (hold > r.hold) r.hold = hold; if (back) { r.vbx -= dx * back; r.vbz -= dz * back; } }

/** Zeit für die Bewegung dieser Figur: steht beim Halt still und holt danach auf, damit der nächste Schlag wieder genau sitzt */
export function clipTime(r, dt) {
  let d = dt; if (r.hold > 0) { const s = Math.min(r.hold, dt); r.hold -= s; r.lag += s; d -= s; if (r.hold < 1e-4) r.hold = 0; }
  if (d > 0 && r.lag > 0) { const c = Math.min(r.lag, d * .7); r.lag -= c; d += c; } return d;
}
export function spring(r, dt) {
  if (r.hold > 0) return; if (!(r.bx || r.bz || r.vbx || r.vbz || r.ox || r.oz || r.vox || r.voz)) return;
  for (let t = Math.min(dt, .1); t > 0; t -= STEP) { const h = Math.min(t, STEP), k = Math.exp(-DAMP * h), q = Math.exp(-16 * h);
    r.vbx = (r.vbx - r.bx * STIFF * h) * k; r.vbz = (r.vbz - r.bz * STIFF * h) * k; r.bx += r.vbx * h; r.bz += r.vbz * h;
    r.vox = (r.vox - r.ox * 70 * h) * q; r.voz = (r.voz - r.oz * 70 * h) * q; r.ox += r.vox * h; r.oz += r.voz * h; }
  const l = Math.hypot(r.bx, r.bz); if (l > BEND) { r.bx *= BEND / l; r.bz *= BEND / l; } else if (l < 1e-3 && Math.abs(r.vbx) + Math.abs(r.vbz) + Math.abs(r.vox) + Math.abs(r.voz) < .02) r.bx = r.bz = r.vbx = r.vbz = r.ox = r.oz = r.vox = r.voz = 0;
}

/** Tod: Bewegung wählen, die in Stoßrichtung fällt, Körper drehen und anstoßen. Liefert die Bewegung. */
export function fall(r, clips, force) {
  const f = clamp(force * MASS(r) * 1.1, 0, 1.1), l = Math.hypot(r.hx, r.hz); let best = clips[0], turn = 0, score = 1e9;
  if (l > .01) { const dir = Math.atan2(r.hx, r.hz); for (const c of clips) { const a = c.fallLen > .3 ? wrap(dir - c.fall - r.yaw) : 0, s = Math.abs(a) + Math.random() * .9; if (s < score) { score = s; best = c; turn = a; } } }
  else best = clips[(Math.random() * clips.length) | 0];
  r.turn = clamp(turn, -1.35, 1.35); const air = f > .62, v = air ? 1.4 + 2.6 * f : .5 + 3.6 * f; r.vx = r.hx * v; r.vz = r.hz * v; r.vy = air ? 2 + 3.2 * f : 0; r.cy = 0; r.landed = false; r.landAt = best.land ?? best.dur * .52; r.hold = 0; r.lag = 0; r.sink = -1; r.drop = false; return best;
}
const solid = (x, z, br) => { if (BODEN.offen) return true; const q = x * x + z * z; return q <= (MAP.discRadius + .1) ** 2 || q >= (MAP.canyonOuter - .1) ** 2 || !br || onArm(x, z, br.c, br.s, -.15); };
function blocked(x, z) { if (BODEN.offen) return false; const q = x * x + z * z; if (q < (MAP.fountainRadius + .5) ** 2) return true; if (q < 1600) return false; for (const o of OBSTACLES) if ((x - o.x) ** 2 + (z - o.z) ** 2 < (o.r + .3) ** 2) return true; for (const p of POSTS) if ((x - p.x) ** 2 + (z - p.z) ** 2 < 26) return true; return false; }
/** Toter Körper für ein Bild. Liefert true in dem Bild, in dem er aufschlägt. */
export function slide(r, dt, br) {
  if (r.turn) { const s = r.turn * Math.min(1, dt * 11); r.yaw += s; r.turn -= s; if (Math.abs(r.turn) < .004) r.turn = 0; }
  if (r.drop) { r.vy -= 17 * dt; r.cy += r.vy * dt; r.x += r.vx * dt; r.z += r.vz * dt; r.yaw += dt * 1.4; return false; }
  const air = r.cy > 0 || r.vy > 0; if (r.vx || r.vz) { const x = r.x + r.vx * dt, z = r.z + r.vz * dt; if (blocked(x, z)) r.vx = r.vz = 0; else { r.x = x; r.z = z; } const k = Math.exp(-(air ? .4 : 5.5) * dt); r.vx *= k; r.vz *= k; if (Math.abs(r.vx) + Math.abs(r.vz) < .04) r.vx = r.vz = 0; }
  if (air) { r.vy -= 17 * dt; r.cy += r.vy * dt; if (r.cy <= 0) { r.cy = 0; r.vy = 0; } }
  if (r.cy === 0 && !solid(r.x, r.z, br)) { r.drop = true; r.vy = 0; r.vx = r.vx * 1 + r.hx * .8; r.vz = r.vz * 1 + r.hz * .8; return false; } // über die Kante: in die Schlucht
  if (!r.landed && r.cy === 0 && r.dead >= r.landAt) { r.landed = true; return true; } return false;
}
