// Die zweite Flut: gerechnetes Wasser, Gischt, Treibgut, Vögel. Rechnet nur, solange eine Flut läuft.
//   const f = createFlutbild({ renderer, scene, quality, stil, bauten });   bauten() stellt alle Kasernen auf, auch die außerhalb des Bildes
//   f.update(s, dt, ganz, kamera, at)      s = Sekunden seit dem ersten Zeichen (sim/flut.js), -1 = keine Flut
//   f.front, f.licht (0..1 Himmel der Flut), f.nass (0..1 Welle im Bild), f.strom (Wasser am Ort, für alles, was treibt)
import * as THREE from 'three';
import { FLUT, frontZ } from '../../sim/flut.js';
import { uni as umwelt } from '../umwelt/glsl.js';
import { uni, STIL, stilSetzen, backen } from './glsl.js';
import { createBoden } from './boden.js';
import { createFluss, FELD } from './fluss.js';
import { kachelteile, createWasserbild } from './bild.js';
import { inStuecken, luft } from '../luft.js';
import { uebersetzt, flaeche, verkleidet } from '../shader.js';
import { fertig } from '../vorwaermen.js';
import { createStrom, createTruemmer } from './strom.js';
import { createVoegel, createWeiss } from './voegel.js';
const ss = (a, b, v) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const STUFE = { low: { gischt: .35, truemmer: .5 }, medium: { gischt: .65, truemmer: .8 }, high: { gischt: 1, truemmer: 1 } };
const LICHT = .24;                                            // Sonnenstärke der Arena -> Licht im Wasserbild
const VOR = 46;                                               // ab hier steht die Brücke still und das Höhenbild gilt

export async function createFlutbild({ renderer, scene, quality = 'high', stil = {}, bauten = null }) {
  const S = { ...STIL, ...stil }; stilSetzen(S); const kacheln = await inStuecken(kachelteile()), karte = await backen(renderer); await luft();
  const wurzel = new THREE.Group(); wurzel.name = 'flut'; wurzel.visible = false; wurzel.matrixAutoUpdate = false; scene.add(wurzel);
  const boden = createBoden(renderer), fluss = createFluss(renderer, boden.texture), strom = createStrom(renderer, fluss);
  const licht = { sonne: uni.uSun, sonnenfarbe: { value: new THREE.Color() }, oben: { value: new THREE.Color(S.himmel[1]) }, horizont: { value: new THREE.Color(S.himmel[0]) }, sonnenkarte: { value: null }, sonnenort: { value: new THREE.Matrix4() }, sonnenwerte: { value: new THREE.Vector4() } };
  const wasser = createWasserbild(fluss, kacheln, licht), truemmer = createTruemmer(300, S.truemmer, strom), voegel = createVoegel(S.voegel), weiss = createWeiss(), tropfen = wasser.gischt.geometry.instanceCount, blick = new THREE.Vector3();
  wurzel.add(wasser.flaeche, wasser.gischt, truemmer, voegel, weiss); let salz = 0, bereit = false;
  // Die Felder der Rechnung belegen über 40 MB, und die meisten Partien haben keine Flut. Sie entstehen darum erst ab dem ersten Zeichen, eines je Bild; bis zur Welle sind es 46 Sekunden.
  let schlaeft = false, wecke = null;
  function ruhen() { if (schlaeft) return; schlaeft = true; wecke = null; boden.ruhen(); fluss.ruhen(); wasser.ruhen(); }
  function wecken() { schlaeft = false; wecke ||= [...boden.felder, ...fluss.felder]; const t = wecke.pop(); if (t) renderer.initRenderTarget(t); }
  function vorbereiten() { bauten?.(); boden.neu(scene); fluss.neuerGrund(boden.texture); strom.reset(); truemmer.neu(); fluss.bis(-1); bereit = true; }
  /** Gischt entsteht nur, wo die Kamera hinsieht */
  function schaut(k) { k.getWorldDirection(blick); const steil = Math.max(.25, -blick.y), d = Math.min(260, Math.max(8, k.position.y / steil)), h = d * Math.tan(k.fov * .00873); fluss.blick.set(k.position.x + blick.x * d, k.position.z + blick.z * d, h * k.aspect * 1.25, h / steil * 1.35); }
  // Wächter: Schafft der Rechner die Wasserrechnung nicht, wird jedes Bild langsamer, und online warten alle auf ihn. Darum schaltet er bei 0,7 s Rückstand
  // auf die nächste Sparstufe (fluss.js), für den Rest dieser Flut. Nur das Bild ändert sich, die Regeln stehen in sim/flut.js.
  const LAHM = 1000 / 28; let zuletzt = 0, lahm = 0, zahl = 0, gnade = 0;
  const wieder = () => { gnade = performance.now() + 2000; lahm = zahl = 0; }; document.addEventListener('visibilitychange', wieder);   // nach verdecktem Fenster holt die Rechnung kurz auf
  function wache(s, dt) {
    const jetzt = performance.now(), ms = jetzt - zuletzt; zuletzt = jetzt; if (!F.wacht || jetzt < gnade) return; const n = fluss.stufe;
    if (ms <= LAHM || dt * 1000 > Math.min(ms, 95) * .7) { lahm = Math.max(0, lahm + Math.min(ms, 600) - LAHM); if (ms > LAHM) zahl++; if (!lahm) zahl = 0; }   // Rückstand gegen 28 Bilder je Sekunde; ein einzelner Stocker reicht nie. Von Hand gesetzte Schritte (Prüfung, Film) zählen nicht
    const weiter = lahm > 700 && zahl > 1; if (n > 1 || !weiter || (n && s < FELD.START)) return;
    fluss.sparen(n + 1); lahm = zahl = 0; gnade = jetzt + 150;
  }
  const F = {
    wacht: true, get sparstufe() { return fluss.stufe; },   // zum Messen: wacht = false hält die volle Rechnung
    wurzel, stil: S, front: -999, uni, wasser, fluss, boden, strom, ZEIT: FLUT, frontZ, licht: 0, nass: 0, blitz: 0, schatten: true, weit: true,   // zum Messen: Schattenkarte auf dem Wasser; Schatten im Flutfilm über die ganze Karte (sonst nur um die Spielkamera)
    /** ganz = Sekunden, seit die Welle die Kamera genommen hat (0 = noch nicht) */
    update(s, dt, ganz = 0, kamera = null, at = null) {
      if (s < 0) { wurzel.visible = false; bereit = false; ruhen(); lahm = zahl = 0; F.front = -999; F.licht = F.nass = 0; umwelt.uFlut.value.set(-999, 0, 0, salz); return; }
      if (schlaeft || wecke?.length) wecken(); uni.uT.value += dt; const fr = F.front = frontZ(s); wurzel.visible = s < FLUT.ende + 4; if (s > VOR && s < FLUT.ende && !bereit) vorbereiten();
      if (kamera) schaut(kamera); const laeuft = bereit && s < FLUT.ende + 2; if (laeuft && s > VOR + 1) wache(s, dt); else { zuletzt = performance.now(); lahm = zahl = 0; } if (laeuft && s > FELD.START) { fluss.bis(s, 40); strom.lesen(); } else fluss.uni.s.value = Math.min(s, FELD.START);
      F.licht = (.62 * ss(2, 40, s) + .38 * ss(FLUT.stille, FLUT.kante, s)) * (1 - ss(FLUT.sinkt + 4, FLUT.ende + 9, s)); F.nass = ss(FLUT.stille, FLUT.stille + 2, s) * (1 - ss(FLUT.sinkt + 5, FLUT.sinkt + 8, s));
      wasser.flaeche.visible = laeuft; wasser.gischt.visible = laeuft && s > FELD.START; truemmer.visible = laeuft && fr > -95; if (truemmer.visible) truemmer.zieht(Math.min(dt, .1), fr, ss(FLUT.ende - 1, FLUT.ende + 1.5, s));
      voegel.visible = s > 1 && s < 22; if (at) uni.uMitte.value.set(at.x, at.z, s, Math.max(10, at.d)); uni.uWeiss.value = ganz ? Math.min(1, ganz / .3) * (1 - ss(.75, 2.1, ganz)) : 0; weiss.visible = uni.uWeiss.value > .003;
      if (s > FLUT.steht) salz = 1; umwelt.uFlut.value.set(fr, .25 * ss(FLUT.stille, FLUT.kante, s) * (fr < 90 ? 1 : 0), s > FLUT.kante + 4 ? 1 - .85 * ss(FLUT.sinkt + 8, 100, s) - .15 * ss(96, 100, s) : 0, salz);
    },
    /** Licht der Arena übernehmen */
    sonne(l) { const h = l.shadow, o = h.camera; licht.sonnenkarte.value = h.map?.depthTexture || null; licht.sonnenort.value = h.matrix;   // dieselbe Schattenkarte wie die Arena; die Werte gelten beim Zeichnen
      licht.sonnenwerte.value.set(F.schatten && h.map?.depthTexture && l.castShadow ? 1 : 0, h.bias - .12 / (o.far - o.near), .45 / Math.max(1, o.right - o.left), 0);
      const c = l.color, k = l.intensity * LICHT, m = (c.r + c.g + c.b) / 3 * .5; licht.sonnenfarbe.value.setRGB((c.r * .5 + m) * k, (c.g * .5 + m) * k, (c.b * .5 + m) * k); uni.uSonne.value.set(c.r, c.g, c.b).multiplyScalar(l.intensity / 8.6); },
    reset() { salz = 0; F.update(-1, 0); },
    setQuality(n) { const q = STUFE[n] || STUFE.high; wasser.gischt.geometry.instanceCount = Math.round(tropfen * q.gischt); for (const o of truemmer.children) o.count = Math.max(1, Math.round(o.userData.n * q.truemmer)); },
    /** Höhenbild und Rechnung einmal laufen lassen, damit ihre Shader vor dem Spiel gebaut sind (die Netze baut view.vorwaermen) */
    async vorwaermen(weiter = () => true) {
      schlaeft = false; bauten?.(); await luft(); const b = boden.muster(scene); await uebersetzt(renderer, b.netze.map(o => verkleidet(o, b.stoff)), { scene, camera: b.kamera, weiter }); await uebersetzt(renderer, [...fluss.stoffe, strom.stoff, b.filter].map(flaeche), { weiter });
      const s = FELD.START + .04; for (const f of [() => boden.neu(scene), () => fluss.neuerGrund(boden.texture), () => fluss.bis(s), () => { fluss.sparen(1); fluss.bis(s + .04); }, () => { fluss.sparen(2); fluss.bis(s + .08); }, () => { strom.lesen(); strom.reset(); fluss.bis(-1); }]) { if (!weiter()) return; f(); await fertig(renderer, 4000); }
      bereit = false;
    },
    /** dasselbe in einem Zug, für den Weg ohne Vorwärmen */
    rechneEinmal() { schlaeft = false; bauten?.(); boden.neu(scene); fluss.neuerGrund(boden.texture); fluss.bis(FELD.START + .04); for (const n of [1, 2]) { fluss.sparen(n); fluss.bis(FELD.START + .04 + .04 * n); } strom.lesen(); strom.reset(); fluss.bis(-1); bereit = false; },
    warm(an) { if (an) schlaeft = false; wurzel.visible = an; for (const o of wurzel.children) o.visible = an; if (an) F.rechneEinmal(); else ruhen(); },
    ruhen,
    dispose() { document.removeEventListener('visibilitychange', wieder); wurzel.removeFromParent(); wurzel.traverse(o => { o.geometry?.dispose(); o.material?.dispose?.(); }); karte.dispose(); boden.dispose(); fluss.dispose(); strom.dispose(); wasser.dispose(); for (const t of Object.values(kacheln)) t.dispose(); },
  };
  F.setQuality(quality); return F;
}
