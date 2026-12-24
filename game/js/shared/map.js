// Arena-Geometrie. Meter, Ursprung = Mitte, x nach Osten, z nach Süden (Kamera schaut nach Norden, -z).
// Von Simulation UND Darstellung benutzt. Rein, ohne Math.sin/cos (Determinismus im Online-Spiel).
export const MAP = {
  half: 80, walkHalf: 78,
  centerRadius: 14,          // feste Fläche "Mitte halten"
  discRadius: 16,            // drehende Mittelscheibe (begehbar)
  canyonInner: 16, canyonOuter: 45,
  armHalfWidth: 6, armOuter: 46,
  fountainRadius: 3.4,       // Manaquelle, blockiert
  sideRoad: 72, roadHalfWidth: 5,
  plateau: { c: 62, r: 24, ramp: 12, h: 2.5 },
  barracksRadius: 5.5,
  becken: { d: 15.75, r: 1.45 },   // vier Steinbecken am Rand der Scheibe, mitten zwischen den Armen, drehen mit
};
// Offener Boden ohne Schlucht, Säule und Hindernisse (Karte „Hafen“). Jede Simulation stellt ihn zu Beginn jedes Takts selbst ein.
export const BODEN = { offen: false, steine: null, schwingen: false, fluegel: false }; // steine: Hindernisse {x, z, r} auf offenem Boden (Karte „Kiefer“)
// Team 0 Blau NW, 1 Rot NO, 2 Grün SO, 3 Gelb SW
export const CORNERS = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
export const TEAM_COLORS = ['#3F7BE0', '#D8383D', '#3FAE5A', '#E3B53A'];
import { T } from '../texte/index.js';
export const TEAM_NAMES = [T('Blau'), T('Rot'), T('Grün'), T('Gelb')];
// index 0..2 = Spieler im Team
export function barracksPos(team, index) {
  const [sx, sz] = CORNERS[team];
  const p = [[68, 68], [54, 68], [68, 54]][index];
  return { x: sx * p[0], z: sz * p[1] };
}
// Hindernisse eines Sektors (Norden), per 90-Grad-Drehung auf alle vier Seiten kopiert -> fair.
// [x, z, radius, art]  art: 0 Baumgruppe, 1 Fels
const SECTOR = [
  [12, -52, 1.6, 0], [17, -55, 2.2, 0], [23, -60, 2.4, 0], [30, -64, 2.0, 0], [15, -63, 1.8, 1], [24, -51, 1.7, 1], [33, -58, 1.5, 0],
  [-13, -53, 2.0, 1], [-19, -58, 2.4, 0], [-26, -54, 1.8, 0], [-31, -62, 2.2, 0], [-14, -64, 1.7, 0], [-23, -65, 1.6, 1], [-34, -56, 1.4, 0],
];
export const OBSTACLES = [];
for (let q = 0; q < 4; q++) for (const [x, z, r, kind] of SECTOR) {
  let a = x, b = z; for (let i = 0; i < q; i++) { const t = a; a = -b; b = t; }
  OBSTACLES.push({ x: a, z: b, r, kind, side: q });
}
// Vier Marktstände auf der Mittelscheibe (drehen mit): Winkelversatz 22.5 Grad neben den Armen, blockieren nicht.
// c, s = cos/sin des Brückenwinkels. Winkel 0: Arme zeigen in die Himmelsrichtungen (Stellung B). 45 Grad: in die Ecken (Stellung A, Start).
export function onArm(x, z, c, s, margin = 0) {
  const u = x * c + z * s, v = -x * s + z * c;
  const au = u < 0 ? -u : u, av = v < 0 ? -v : v, w = MAP.armHalfWidth - margin;
  return (au <= w && av <= MAP.armOuter) || (av <= w && au <= MAP.armOuter);
}
/** Karte „Falke“: zwei Federflächen über der Schlucht im Westen und Osten, nur über Körper und Hals des Falken (|x| < ab) bleibt der Abgrund offen */
export const FLUEGEL = { ab: 13 };
export function aufFluegel(x, z, margin = 0) {
  const ax = x < 0 ? -x : x, r2 = x * x + z * z; return ax >= FLUEGEL.ab + margin && r2 > MAP.discRadius * MAP.discRadius && r2 < MAP.canyonOuter * MAP.canyonOuter;
}
const imFluegelfeld = (x, z, m) => (x < 0 ? -x : x) >= FLUEGEL.ab + m; // ohne Prüfung des Rings
export function onTurntable(x, z, c, s) { // fährt bei Drehung mit
  if (BODEN.offen) return false; const r2 = x * x + z * z;
  return r2 <= MAP.discRadius * MAP.discRadius || (r2 < MAP.canyonOuter * MAP.canyonOuter && onArm(x, z, c, s));
}
const BK = MAP.becken.d * Math.sqrt(0.5);
/** Steht der Punkt in einem der vier Becken? */
export function imBecken(x, z, c, s, margin = 0) {
  const u = x * c + z * s, v = -x * s + z * c, du = (u < 0 ? -u : u) - BK, dv = (v < 0 ? -v : v) - BK, r = MAP.becken.r + margin;
  return du * du + dv * dv < r * r;
}
/** schiebt p aus dem Becken heraus, höchstens bis zum Radius innen */
export function ausBecken(p, c, s, margin, innen) {
  const u = p.x * c + p.z * s, v = -p.x * s + p.z * c, su = u < 0 ? -1 : 1, sv = v < 0 ? -1 : 1, r = MAP.becken.r + margin; let a = u * su, b = v * sv, da = a - BK, db = b - BK, q = da * da + db * db;
  if (q >= r * r) return false;
  if (q < 1e-9) { da = db = -1; q = 2; } q = r / Math.sqrt(q); a = BK + da * q; b = BK + db * q;
  if (a * a + b * b > innen * innen) { // außen wäre die Schlucht: an den Schnittpunkt von Rand und Becken
    const D = MAP.becken.d, cos = (innen * innen + D * D - r * r) / (2 * innen * D), h = innen * cos, w = innen * Math.sqrt(1 - cos * cos) * (da > db ? 1 : -1), S = Math.sqrt(0.5); a = (h + w) * S; b = (h - w) * S;
  }
  a *= su; b *= sv; p.x = a * c - b * s; p.z = a * s + b * c; return true;
}
export function walkable(x, z, c, s, margin = 0) {
  if (x < -MAP.walkHalf || x > MAP.walkHalf || z < -MAP.walkHalf || z > MAP.walkHalf) return false;
  if (BODEN.offen) { if (BODEN.steine) for (const o of BODEN.steine) { const dx = x - o.x, dz = z - o.z, rr = o.r + margin; if (dx * dx + dz * dz < rr * rr) return false; } return true; } const r2 = x * x + z * z, f = MAP.fountainRadius + margin;
  if (r2 < f * f) return false;
  const inner = MAP.discRadius - margin, outer = MAP.canyonOuter + margin;
  if (r2 > inner * inner && r2 < outer * outer) return onArm(x, z, c, s, margin) || BODEN.fluegel && imFluegelfeld(x, z, margin);
  if (r2 <= inner * inner && r2 > 121) return !imBecken(x, z, c, s, margin);
  for (const o of OBSTACLES) { const dx = x - o.x, dz = z - o.z, rr = o.r + margin; if (dx * dx + dz * dz < rr * rr) return false; }
  return true;
}
export function heightAt(x, z) { // nur Optik
  const P = MAP.plateau, dx = Math.abs(x) - P.c, dz = Math.abs(z) - P.c;
  let d = Math.sqrt(dx * dx + dz * dz);
  if (dx > 0 && dz > 0) d = 0;
  let t = 1 - (d - P.r) / P.ramp; t = t < 0 ? 0 : t > 1 ? 1 : t;
  return P.h * t * t * (3 - 2 * t);
}
