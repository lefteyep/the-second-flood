// Eine Figur für die Szenen: spielt die gebackenen Bewegungen ihrer Einheitenart und trägt, sobald es geladen ist, das volle Netz.
// Stoff, Bilder und Knochentextur gehören der Einheitenart (crowd.js), hier entsteht also kein neuer Shader und kein neues Bild.
import * as THREE from 'three';
import { TEAM_CLOTH } from '../render/materials.js';
import { gelenke } from '../render/schattennetz.js';
import { MASS, gewicht } from '../render/sparnetz.js';

const SCHRITT = 20, SCHATTEN = new THREE.MeshBasicMaterial({ shadowSide: THREE.DoubleSide }), FELDER = ['position', 'normal', 'uv', 'skinIndex', 'skinWeight'];
const KUGEL = new THREE.Sphere(new THREE.Vector3(0, 1.2, 0), 3), weich = x => x * x * (3 - 2 * x);

function schicht(geo, stoff) {
  const g = new THREE.InstancedBufferGeometry(), daten = new Float32Array(SCHRITT), puffer = new THREE.InstancedInterleavedBuffer(daten, SCHRITT, 1); puffer.setUsage(THREE.DynamicDrawUsage);
  ['iA', 'iB', 'iC', 'iD', 'iE'].forEach((k, i) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(puffer, 4, i * 4))); g.instanceCount = 1; g.boundingSphere = KUGEL;
  const netz = new THREE.Mesh(g, stoff); netz.frustumCulled = false; netz.matrixAutoUpdate = false; const s = { netz, g, daten, puffer }; kleide(s, geo.attributes, geo.index); return s;
}
function kleide(s, attribute, index) { const wurf = s.netz.material === SCHATTEN;      // Schatten ohne Normalen und Bild, wie in crowd.js: sonst baut three beim ersten Auftritt einen zweiten Schattenshader (50 ms)
  for (const k of FELDER) { if (attribute[k] && !(wurf && (k === 'normal' || k === 'uv'))) s.g.setAttribute(k, k === 'skinIndex' ? gelenke(attribute[k]) : attribute[k]); else s.g.deleteAttribute(k); } s.g.setIndex(index); }

/** crowd = Menge, art = Name der Einheit, team 0..3, gruppe = wohin gezeichnet wird, lader = voll-lader (oder null) */
export function createFigur({ crowd, art, team = 0, gruppe, lader = null, groesse = null, kopfNr = 4 }) {
  const t = crowd.types.get(art); if (!t || t.dummy) return null;
  // Nahaufnahme: das feinste Kampfnetz, bis das volle da ist. Der Schatten nimmt die mittlere Stufe, der Unterschied ist nicht zu sehen
  const bild = schicht(t.geo[0], t.material), wurf = schicht(t.geo[1], SCHATTEN); bild.netz.receiveShadow = true; wurf.netz.layers.set(1); wurf.netz.castShadow = true; wurf.netz.customDepthMaterial = t.depth; gruppe.add(bild.netz, wurf.netz);
  let voll = null, fremd = false, jetzt = t.idle, zeit = 0, alt = null, altZeit = 0, misch = 0, blende = 5, tempo = 1, danach = null; const f = TEAM_CLOTH[team];
  const zeile = (c, z) => { let u = z / c.dur; u = c.loop ? u - Math.floor(u) : Math.min(1, Math.max(0, u)); return c.start + u * c.frames; };
  const finde = namen => { for (const n of [namen].flat()) if (t.clips[n]) return t.clips[n]; return t.idle; };
  // Wo ist der Kopf, wohin schaut er? Aus den gebackenen Bewegungen gelesen (Knochentextur liegt als Feld vor), Ruhelage aus dem leichtesten Netz
  let ruhe = null; const KJ = kopfNr;
  const ruhelage = () => { if (ruhe) return ruhe; const g = (t.lod ? t.lod.at(-1).geo : t.geo[2]).attributes, a = [9, 9, 9], b = [-9, -9, -9]; for (let i = 0, s = Math.max(1, Math.floor(g.position.count / 30000)); i < g.position.count; i += s) { if (g.skinIndex.getX(i) !== KJ || g.skinWeight.getX(i) < .7) continue; const v = [g.position.getX(i) * MASS, g.position.getY(i) * MASS, g.position.getZ(i) * MASS]; for (let k = 0; k < 3; k++) { a[k] = Math.min(a[k], v[k]); b[k] = Math.max(b[k], v[k]); } } return ruhe = a[0] > b[0] ? [0, t.height * .88, .05] : a.map((x, k) => (x + b[k]) / 2); };
  const o = {
    art, team, typ: t, x: 0, y: 0, z: 0, yaw: 0, groesse: groesse ?? (t.hero ? 1.26 : 1) * (t.groesse || 1), leuchten: 0, dunkel: 1, ton: .74,   // in der Schlacht 1.04: dort hellt es Figuren gegen den Boden auf, aus der Nähe brennt helle Haut damit aus
    neigX: 0, neigZ: 0,
    get voll() { return !!voll; }, get hoehe() { return t.height * o.groesse; }, get bewegung() { return jetzt.name; }, dauer: n => finde(n).dur, hat: n => !!t.clips[n],
    /** Ort des Kopfes [seit, hoch, vor] in Metern vor der Figur, dazu Blickrichtung w (rechts herum) und p (nach unten) in Grad, gemittelt von Sekunde t0 bis t1 der Bewegung */
    kopf(namen, t0 = 0, t1 = t0) {
      const c = finde(namen), T = t.bones.image, D = T.data, B = T.width, H = THREE.DataUtils.fromHalfFloat, r = ruhelage(), s = [0, 0, 0], v = [0, 0, 0];
      for (let i = 0; i < 5; i++) { const y = Math.round(zeile(c, t0 + (t1 - t0) * i / 4)), q = (y * B + KJ * 3) * 4; for (let k = 0; k < 3; k++) { const e = q + k * 4; s[k] += (H(D[e]) * r[0] + H(D[e + 1]) * r[1] + H(D[e + 2]) * r[2] + H(D[e + 3])) / 5; v[k] += H(D[e + 2]) / 5; } }
      return { ort: s.map(x => x * o.groesse), w: Math.atan2(v[0], v[2]) * 180 / Math.PI, p: -Math.atan2(v[1], Math.hypot(v[0], v[2])) * 180 / Math.PI };
    },
    /** Welche Todesbewegung liegt am flachsten? Dazu, wie weit der Körper dabei über dem Boden bleibt (Meter) und wo seine Mitte liegt [seit, vor]. Gelesen am leichtesten Netz im letzten Bild */
    liegt(namen) {
      const g = (t.lod ? t.lod.at(-1).geo : t.geo[2]).attributes, T = t.bones.image, D = T.data, B = T.width, H = THREE.DataUtils.fromHalfFloat, n = g.position.count, schritt = Math.max(1, Math.floor(n / 700)); let best = null;
      for (const name of namen) { const c = t.clips[name]; if (!c) continue; const reihe = Math.round(zeile(c, c.dur)), hoch = []; let mx = 0, mz = 0;
        for (let i = 0; i < n; i += schritt) { const v = [0, 0, 0]; for (let j = 0; j < 4; j++) { const w = gewicht(g.skinWeight, i, j); if (!w) continue; const q = (reihe * B + g.skinIndex.getComponent(i, j) * 3) * 4; for (let k = 0; k < 3; k++) { const e = q + k * 4; v[k] += w * ((H(D[e]) * g.position.getX(i) + H(D[e + 1]) * g.position.getY(i) + H(D[e + 2]) * g.position.getZ(i)) * MASS + H(D[e + 3])); } } hoch.push(v[1]); mx += v[0]; mz += v[2]; }
        const k = hoch.length; hoch.sort((a, b) => a - b); const wert = hoch[k >> 1] + Math.max(0, -.5 - hoch[0]) * 2; if (!best || wert < best.wert) best = { name, wert, ueber: Math.max(0, hoch[Math.floor(k * .1)]) * o.groesse, mitte: [mx / k * o.groesse, mz / k * o.groesse] }; }
      return best;
    },
    /** namen = Wunschbewegung oder Liste nach Vorliebe; ab = Sekunde, bei der sie beginnt; dann = Bewegung danach (sonst bleibt das letzte Bild stehen) */
    spiele(namen, { ab = 0, blende: b = .2, tempo: v = 1, dann = null } = {}) { const c = finde(namen); alt = jetzt; altZeit = zeit; misch = b > 0 ? 1 : 0; blende = 1 / Math.max(b, 1e-3); jetzt = c; zeit = ab; tempo = v; danach = dann; return c; },
    update(dt) {
      if (!voll && lader) { const n = lader.da(t.datei); if (n && n.fuer && n.fuer !== t.geo[0].index.count / 3) { if (!fremd) console.warn('Volles Modell ' + art + ' gehört zu einem anderen Kampfmodell'); fremd = true; } else if (n) { voll = n; kleide(bild, n.attribute, n.index); } } else if (voll && voll.weg) { voll = null; kleide(bild, t.geo[0].attributes, t.geo[0].index); }
      zeit += dt * tempo; if (alt?.loop) altZeit += dt; if (danach && !jetzt.loop && zeit >= jetzt.dur - .12) { const d = danach; o.spiele(d, { blende: .3 }); } misch = Math.max(0, misch - dt * blende);
      const d = bild.daten; d[0] = o.x; d[1] = o.y; d[2] = o.z; d[3] = o.yaw; d[4] = zeile(jetzt, zeit); d[5] = alt ? zeile(alt, altZeit) : 0; d[6] = weich(misch); d[7] = o.groesse;
      d[8] = f.r; d[9] = f.g; d[10] = f.b; d[11] = o.leuchten; d[12] = d[13] = 0; d[14] = o.ton; d[15] = o.dunkel; d[16] = o.neigX; d[17] = o.neigZ; d[18] = d[19] = 0; wurf.daten.set(d); bild.puffer.needsUpdate = wurf.puffer.needsUpdate = true;
    },
    set sichtbar(b) { bild.netz.visible = wurf.netz.visible = b; }, get sichtbar() { return bild.netz.visible; },
    // Die Puffer gehören dem Kampfmodell oder dem Lader: vor dem Freigeben abhängen, sonst löscht three.js sie der Schlacht weg
    weg() { for (const s of [bild, wurf]) { s.netz.removeFromParent(); for (const k of FELDER) s.g.deleteAttribute(k); s.g.setIndex(null); s.g.dispose(); } },
  };
  o.update(0); return o;
}
