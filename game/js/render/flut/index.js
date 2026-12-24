// Die zweite Flut: Welle, Wasser, Gischt, Trümmer. Rechnet nur, solange eine Flut läuft.
//   const f = createFlutbild({ renderer, scene, quality, stil });
//   f.update(s, dt, ganz, kamera, at)      s = Sekunden seit dem ersten Zeichen (sim/flut.js), -1 = keine Flut
//   f.front, f.pegel, f.licht (0..1 Sturmhimmel), f.nass (0..1 Welle im Bild)
import * as THREE from 'three';
import { FLUT, BLITZE, frontZ } from '../../sim/flut.js';
import { barracksPos } from '../../shared/map.js';
import { uni as umwelt } from '../umwelt/glsl.js';
import { uni, STIL, stilSetzen, backen, abstand } from './glsl.js';
import { createWelle, createFlaeche, createFaelle, createBlitz } from './wasser.js';
import { createGischt, createTropfen, createTruemmer, createVoegel, createWeiss } from './gischt.js';
const ss = (a, b, v) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const schlag = s => { let v = 0, k = 0; BLITZE.forEach(([t, h], i) => { const e = s - t; if (e < 0 || e > 1.2) return; const w = h * (Math.exp(-e * 11) + (e > .16 ? .75 * Math.exp(-(e - .16) * 6) : 0)); if (w > v) { v = w; k = i; } }); return [v, k]; };
const STUFE = { low: { fein: 0, gischt: .3, tropfen: 0, truemmer: .5 }, medium: { fein: 0, gischt: .6, tropfen: .5, truemmer: .8 }, high: { fein: 1, gischt: 1, tropfen: 1, truemmer: 1 } };

export function createFlutbild({ renderer, scene, quality = 'high', stil = {} }) {
  const S = { ...STIL, ...stil }; stilSetzen(S);
  const wurzel = new THREE.Group(); wurzel.name = 'flut'; wurzel.visible = false; wurzel.matrixAutoUpdate = false; scene.add(wurzel);
  const karte = backen(renderer), orte = []; for (let t = 0; t < 4; t++) for (let i = 0; i < 3; i++) { const b = barracksPos(t, i); orte.push([b.x, b.z, 5.5]); }
  const weit = [[-88, -64, 4], [-64, -88, 4], [88, -64, 4], [64, -88, 4], [88, 64, 4], [64, 88, 4], [-88, 64, 4], [-64, 88, 4]], bruecke = [[-40, -40, 5], [40, -40, 5], [0, -4, 4], [0, -16, 7], [-30, 30, 5], [30, 30, 5]]; const abst = abstand([...orte, ...weit, [0, 0, 2.4]]);
  const fein = quality !== 'low', welle = createWelle(fein), flaeche = createFlaeche(fein), faelle = createFaelle(fein), gischt = createGischt(1900, [...orte, ...orte, ...weit, ...bruecke], karte.dicht), tropfen = createTropfen(2600, [...orte, ...bruecke]), truemmer = createTruemmer(300, S.truemmer), voegel = createVoegel(S.voegel), weiss = createWeiss(), blitz = createBlitz();
  wurzel.add(welle, flaeche, faelle, truemmer, gischt, tropfen, voegel, weiss, blitz); let q = STUFE.high, salz = 0;
  const F = {
    wurzel, stil: S, front: -999, pegel: -99, uni,
    ZEIT: FLUT, frontZ, licht: 0, nass: 0, blitz: 0,
    /** ganz = Sekunden, seit die Welle die Kamera genommen hat (0 = noch nicht) */
    update(s, dt, ganz = 0, kamera = null, at = null) {
      if (s < 0) { wurzel.visible = false; F.front = -999; F.pegel = -99; F.licht = F.nass = F.blitz = 0; umwelt.uFlut.value.set(-999, 0, 0, salz); return; }
      uni.uT.value += dt; const fr = frontZ(s), ab = s - FLUT.sinkt; F.front = uni.uFront.value = fr; wurzel.visible = s < FLUT.ende + 4;
      F.licht = (.62 * ss(2, 40, s) + .38 * ss(FLUT.stille, FLUT.kante, s)) * (1 - ss(FLUT.sinkt + 4, FLUT.ende + 9, s)); F.nass = ss(FLUT.stille, FLUT.stille + 2, s) * (1 - ss(FLUT.sinkt + 5, FLUT.sinkt + 8, s));
      const p = ab < 0 ? S.pegel : ab < 4.5 ? S.pegel * (1 - Math.pow(ab / 4.5, 1.25)) - .25 : -.25 - 27 * Math.pow((ab - 4.5) / 9.5, 1.15); F.pegel = uni.uPegel.value = p;
      uni.uSee.value = Math.max(.10, 1 - .72 * ss(FLUT.kante + 9, FLUT.sinkt + 1, s) - .3 * ss(FLUT.sinkt, FLUT.sinkt + 4, s)); uni.uKipp.value = .30 * ss(FLUT.stille - 4, FLUT.kante - 4, s) + .70 * ss(FLUT.kante - 6, FLUT.kante + 5, s); { const [v, k] = schlag(s); F.blitz = uni.uBlitz.value = v < .01 ? 0 : v; uni.uBOrt.value.set(BLITZE[k][2], fr - 95, k + 1); blitz.visible = F.blitz > 0 && s > FLUT.horizont; } uni.uFluss.value = ss(FLUT.sinkt + 1, FLUT.sinkt + 4, s) * (1 - ss(FLUT.ende - 3, FLUT.ende + 3, s));
      welle.visible = s > FLUT.horizont && fr < 330; flaeche.visible = s > FLUT.horizont && p > -26; faelle.visible = uni.uFluss.value > .01 && p < 0; gischt.visible = fr > -330 && fr < 230; tropfen.visible = q.tropfen > 0 && fr > -200 && fr < 180; truemmer.visible = fr > -95 && s < FLUT.ende + 2;
      voegel.visible = s > 1 && s < 22; if (at) uni.uMitte.value.set(at.x, at.z, s, Math.max(10, at.d)); uni.uWeiss.value = ganz ? Math.min(1, ganz / .3) * (1 - ss(.75, 2.1, ganz)) : 0; weiss.visible = uni.uWeiss.value > .003;
      if (s > FLUT.steht) salz = 1; umwelt.uFlut.value.set(fr, ss(FLUT.stille, FLUT.kante, s) * (fr < 90 ? 1 : 0), s > FLUT.kante + 4 ? 1 - .85 * ss(FLUT.sinkt + 8, 100, s) - .15 * ss(96, 100, s) : 0, salz);
    },
    /** Licht der Arena übernehmen */
    sonne(l) { const c = l.color, m = (c.r + c.g + c.b) / 3, k = .55; uni.uSonne.value.set(c.r + (m - c.r) * k, c.g + (m - c.g) * k, c.b + (m - c.b) * k).multiplyScalar(l.intensity / 8.6); }, // unter Sturmwolken blasser
    reset() { salz = 0; F.update(-1, 0); },
    setQuality(n) { q = STUFE[n] || STUFE.high; for (const [o, k] of [[gischt, q.gischt], [tropfen, q.tropfen], ...truemmer.children.map(c => [c, q.truemmer])]) o.geometry.instanceCount = Math.max(1, Math.round(o.userData.n * k)); },
    /** alles sichtbar, damit warm() jeden Shader baut */
    warm(an) { wurzel.visible = an; wurzel.traverse(o => { if (o !== wurzel && (o.parent === wurzel)) o.visible = an; }); },
    dispose() { wurzel.removeFromParent(); wurzel.traverse(o => { o.geometry?.dispose(); o.material?.dispose?.(); }); karte.dispose(); abst.dispose(); },
  };
  F.setQuality(quality); return F;
}
