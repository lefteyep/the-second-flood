// Umwelt: die Arena reagiert auf Kampf und Zauber. Eigener Baustein, die Dateien der Arena bleiben unverändert.
//   const u = createUmwelt({ renderer, scene, quality });
//   u.arena(arena, ecken)            nach dem Laden der Arena: Stoffe anbinden, Teilchen je Ecke
//   u.stoffe(objekt, 'bau'|'figur')  weitere Bauten oder Figuren ins Zauberlicht nehmen
//   u.stoss({ art, x, z, dx, dz, kraft, radius, element, nach })   etwas schlägt ein (Felder wie bei wucht.on)
//   u.licht(x, z, reichweite, farbe, stärke, dauer, nach)          Licht für Boden, Wasser, Bauten, Figuren
//   u.ereignis(e, sim, vfx)          leitet Stöße aus Spielereignissen ab, solange kein wucht-Baustein meldet
//   u.update(dt, winkel, at, sim)    einmal je Bild, vor dem Zeichnen
import * as THREE from 'three';
import { heightAt } from '../../shared/map.js';
import { uni, NL, NS } from './glsl.js';
import { patchStoff, patchFlamme } from './stoffe.js';
import { createSpuren } from './spuren.js';
import { createBecken } from './becken.js';
import { LK, STAERKE } from '../lichtkraft/schalter.js';
import { createLichtkarte, jetzt, MAX } from '../lichtkraft/karte.js';
import { Loses, Dunst, ART, createLuft, createNebel } from './teilchen.js';

const STUFE = { low: { luft: 0, dichte: .35, licht: 3, karte: 1024, lk: 256, viele: 12, sch: 0 }, medium: { luft: .55, dichte: .7, licht: 6, karte: 2048, lk: 384, viele: 32, sch: 2 }, high: { luft: 1, dichte: 1, licht: NL, karte: 2048, lk: 512, viele: MAX, sch: 4 } };
const c = (h, k = 1) => new THREE.Color(h).multiplyScalar(k);
// Was ein Element hinterlässt: Ruß, Glut, Reif, Nässe (0..1), Farbe von Glut und Dunst
const EL = {
  feuer: { spur: [.95, 1, 0, 0], glut: c('#ff7a1c', 1.6), dunst: c('#6f5a48') }, blut: { spur: [.55, .55, 0, 0], glut: c('#ff3a14', 1.6), dunst: c('#6a4c40') }, geist: { spur: [.45, .30, 0, 0], glut: c('#ff4a3a', 1.5), dunst: c('#5a4a70') },
  sturm: { spur: [.60, .12, 0, 0], glut: c('#6cc4ff', 1.7), dunst: c('#7f92ab') }, frost: { spur: [0, 0, 1, 0], eis: 1, dunst: c('#a9c4d4') }, licht: { spur: [0, 0, 0, 0], glut: c('#ffc65a', 1.5), dunst: c('#b09a74') },
  natur: { spur: [0, 0, 0, .35], blatt: 1, dunst: c('#7c8a66') }, schatten: { spur: [.75, 0, 0, 0], glut: c('#b070ff', 1.4), dunst: c('#54486c') }, gift: { spur: [.45, 0, 0, .5], glut: c('#a8ff5a', 1.3), dunst: c('#66735a') }, staub: { spur: [0, 0, 0, 0], dunst: c('#8c7a62') },
};
// Was in jeder Ecke lose herumliegt: Art, Farbe, Größe
const LOSE = { Human: [[ART.BLATT, c('#59683a'), .075], [ART.FEDER, c('#cfd6de'), .10], [ART.KORN, c('#6a6455'), .05]], Orc: [[ART.KORN, c('#7a4e2c'), .065], [ART.KORN, c('#3a332e'), .08], [ART.GLUT, c('#ff7a22', 1.4), .035]], Elf: [[ART.BLATT, c('#a8481a'), .10], [ART.BLATT, c('#c98a2c'), .09], [ART.BLATT, c('#59683a'), .07]], Undead: [[ART.KORN, c('#4d4a56'), .06], [ART.BLATT, c('#2f3230'), .08], [ART.FEDER, c('#26242c'), .10]], Tideshell: [[ART.KORN, c('#8d9a98'), .06], [ART.KORN, c('#cfd2c4'), .05]], Bronzehorn: [[ART.BLATT, c('#a08a48'), .08], [ART.KORN, c('#5c5348'), .06]], Dunefang: [[ART.KORN, c('#b48e5c'), .06], [ART.KORN, c('#8a6a42'), .05]], Mitte: [[ART.KORN, c('#8a7a62'), .055], [ART.KORN, c('#5e564a'), .045], [ART.KORN, c('#a08c6c'), .035]] };
const PALETTE = { storm: 'sturm', frostH: 'frost', frost: 'frost', holy: 'licht', steel: 'staub', blood: 'blut', earth: 'feuer', spirit: 'geist', nature: 'natur', moon: 'licht', undead: 'schatten', shadow: 'schatten', arcane: 'schatten' };
const HELL = 6; // gegen die Sonne der Arena (Stärke 8,6) sichtbar
const SANFT = /^(buff|heal|dispel|summon|passive|aura)/; // Wirkungen ohne Einschlag

export function createUmwelt({ renderer: R, scene, quality = 'high' }) {
  let q = STUFE[quality] || STUFE.high, ecken = ['Human', 'Human', 'Human', 'Human'], luft = null, nebel = null, zeit = 0, dreh = null, ox = 0, oz = 0, weite = 30, namen = null;
  const wurzel = new THREE.Group(); wurzel.name = 'umwelt'; wurzel.matrixAutoUpdate = false; scene.add(wurzel);
  const spuren = createSpuren(R, q.karte), becken = createBecken(R), lk = LK.karte ? createLichtkarte(R, q.lk) : null, flug = Object.assign([], { n: 0 }), figuren = [], loses = new Loses(wurzel, 1800), dunst = new Dunst(wurzel, 360);
  const lichter = Array.from({ length: LK.karte ? 48 : 24 }, () => ({ t0: 0, bis: -1, x: 0, y: 0, z: 0, r: 1, f: [0, 0, 0], k: 0, jetzt: 0 })), wellen = Array.from({ length: NS }, () => ({ t0: -99, x: 0, z: 0, k: 0, r: 1, dx: 0, dz: 0, g: 0, bis: -99 })), spaeter = [];
  const zahl = n => { n *= q.dichte; const k = Math.floor(n); return k + (Math.random() < n - k ? 1 : 0); };
  const ecke = (x, z) => x * x + z * z < 34 * 34 ? 'Mitte' : ecken[x < 0 ? (z < 0 ? 0 : 3) : (z < 0 ? 1 : 2)] || 'Human';
  const nah = (x, z, r = 0) => Math.abs(x - ox) < weite * 1.15 + r && Math.abs(z - oz) < weite * .95 + r;

  function treffen(s) {
    const k = Math.min(1, s.kraft || 0), r = s.radius || 1 + k * 3, E = EL[s.element] || EL.staub, art = s.art || 'zauber', dx = s.dx || 0, dz = s.dz || 0, g = dx || dz ? .75 : 0, { x, z } = s; if (art === 'sturz' || !(k > 0) || !Number.isFinite(x + z)) return;
    // Spuren gelten auch außerhalb des Bildes, alles andere nur, wo man es sieht
    if (art !== 'huf' && art !== 'aufprall' && art !== 'sturz' && k >= .15 && !s.sanft) { const [a, b, f, n] = E.spur, m = Math.min(1, .45 + k * .7); if (a + b + f + n > 0) spuren.fleck(x, z, Math.min(r * (.55 + .35 * k) + .5, 9), a * m, b * m, f * m, n * m); }
    if (!nah(x, z, r)) return;
    if (k >= .12) { let w = wellen[0]; for (const v of wellen) if (v.bis < w.bis) w = v; w.t0 = zeit; w.bis = zeit + .8 + k * 2.6; w.x = x; w.z = z; w.k = (s.sanft ? .35 : 1) * (.18 + .75 * k); w.r = r * 1.3 + 3 + 9 * k; w.dx = dx; w.dz = dz; w.g = g; }
    const l = Math.hypot(x, z); if (l < 15) wasser(x, z, k * (s.sanft ? .4 : 1), l);
    if (s.sanft) { if (k > .1) for (const [a, f, gr] of [LOSE[ecke(x, z)][0]]) loses.wurf(a, x, z, zahl(4 + 8 * k), { auf: 2.2, weit: 2.4, r: r * .6, gr, farbe: f, dauer: 5 }); return; }
    if (art === 'huf') { if (Math.random() < .5) dunst.ring(x, z, 1, .5, E.dunst, .10, { dauer: 1.8, gross: .7 }); return; }
    if (E.glut && k >= .25) { const m = Math.max(E.glut.r, E.glut.g, E.glut.b); U.licht(x, z, 4 + 7 * k, [E.glut.r / m, E.glut.g / m, E.glut.b / m], .35 + .9 * k, .6 + 1.1 * k, 0, .9); } // Nachglühen
    const auf = 2.2 + 5.5 * k, weit = 1.6 + 4.5 * k, o = { auf, weit, r: r * .3, dx, dz }, nass = l < 2.8;
    if (!nass) for (const [i, [a, f, gr]] of LOSE[ecke(x, z)].entries()) loses.wurf(a, x, z, zahl((i ? 3 : 6) + 16 * k), { ...o, r: r * .55, gr, farbe: f, dauer: 7 + 4 * k, kuehl: 1.4 });
    if (E.glut) loses.wurf(ART.GLUT, x, z, zahl(6 + 60 * k * (E.spur[1] > .4 ? 1 : .55)), { ...o, auf: auf * 1.15, gr: .025 + .010 * k, farbe: E.glut, dauer: 4 + 4 * k, kuehl: 1.1 + 1.6 * k });
    if (E.eis) loses.wurf(ART.EIS, x, z, zahl(6 + 26 * k), { ...o, gr: .07 + .04 * k, farbe: c('#a9d6ec'), dauer: 7 });
    if (E.blatt) loses.wurf(ART.BLATT, x, z, zahl(6 + 22 * k), { ...o, gr: .09, farbe: c('#6f8a34'), dauer: 7 });
    if (k > .1) dunst.ring(x, z, zahl(3 + 9 * k), Math.min(r, 6) * .8 + .6, E.dunst, (E.eis ? .6 : 1) * (.22 + .22 * k), { dauer: 2.6 + 3.6 * k, dx, dz });
  }
  // Beben und Druck treffen das Wasser: Ringe vom zugewandten Rand, bei Treffern im Becken von der Stelle selbst
  function wasser(x, z, k, l) {
    const cw = uni.uUR.value.x, sw = uni.uUR.value.y, n = Math.max(1, l / 2.35), X = (x * cw - z * sw) / n, Z = (x * sw + z * cw) / n, h = .30 * k * Math.exp(-Math.max(0, l - 3) / 6); if (h < .012) return;
    becken.tropfen(X, Z, .34 + .25 * k, h); for (let i = 0; i < 5; i++) { const w = Math.random() * 6.28, e = .9 + Math.random() * 1.6; becken.tropfen(Math.cos(w) * e, Math.sin(w) * e, .13, h * .4); }
    if (h > .06 && l < 7) { const w = Math.atan2(z, x); for (let i = 0; i < zahl(3); i++) loses.wurf(ART.EIS, Math.cos(w + i * .25) * 2.3, Math.sin(w + i * .25) * 2.3, zahl(5 + 12 * k), { auf: 3 + 3 * k, weit: 1.4, r: .5, gr: .05, h: .5, farbe: c('#8fb0b8'), dauer: 1.5 }); spuren.fleck(Math.cos(w) * 3.7, Math.sin(w) * 3.7, 1.5 + k, 0, 0, 0, .8); }
  }

  const wahl = [], FARBE = [[1, .40, .11], [1, .56, .24], [1, .52, .20]], STARK = [1.05, .75, .42], WEIT = [9.5, 7.5, 5.5]; let feuer = null, auge = 1;
  // Alle Lichter des Bildes in die Lichtkarte: Zauber, fliegende Geschosse, Feuer der Arena. Die wichtigsten zuerst, sie bekommen auch die Schatten
  function kraft(dt, at, sim, alpha) {
    const weit = weite * 1.2 + 3, mitte = at.z - weite * .12, U_ = feuer?.U, an = feuer ? U_.fx.value * feuer.AN.feuer : 0; lk.beginn(); figuren.length = 0;
    if (q.sch && LK.schatten && sim?.units) for (const u of sim.units.values()) { if (u.dead || u.kind === 'barracks' || u.kind === 'tower') continue; const x = u.px + (u.x - u.px) * alpha, z = u.pz + (u.z - u.pz) * alpha; if (Math.abs(x - at.x) < weit && Math.abs(z - mitte) < weit) figuren.push(x, z, Math.max(.28, (u.radius || .5) * .72), 1.2 + (u.radius || .5) * 1.3); }
    let summe = 0; for (const l of wahl) { l.rang = l.jetzt * l.r; summe += l.jetzt * l.r * l.r * Math.max(0, 1 - Math.hypot(l.x - at.x, l.z - mitte) / weit); }
    if (an > 0) for (const f of feuer.FEUER) { f.w.copy(f.l).applyMatrix4(f.p.matrixWorld); if (Math.abs(f.w.x - at.x) > weit + 8 || Math.abs(f.w.z - mitte) > weit + 8 || f.w.y < -20) continue; const k = an * STARK[f.art] * (f.k ?? 1) * (feuer.brennt?.(f.w.z) ?? 1) * (f.art === 2 ? 1 : .86 + .10 * Math.sin(zeit * 9 + f.s) * Math.sin(zeit * 5.3 + f.s * 2) + .05 * Math.sin(zeit * 17 + f.s * 3)); if (k > .02) { const o = f.lk ||= { f: FARBE[f.art], r: WEIT[f.art], fest: 1, hof: f.k === undefined ? 1.3 : 0 }; o.x = f.w.x; o.y = f.w.y; o.z = f.w.z; o.jetzt = k; o.rang = k * o.r * .8; wahl.push(o); } }
    for (let i = 0; i < flug.n; i++) { const o = flug[i]; o.rang = o.jetzt * o.r * .7; wahl.push(o); } flug.n = 0;
    wahl.sort((a, b) => b.rang - a.rang); const n = Math.min(q.viele, wahl.length);
    for (let i = 0; i < n; i++) { const l = wahl[i], b = heightAt(l.x, l.z), s = l.jetzt * (l.fest ? HELL : 11) * STAERKE.value; lk.lampe(l.x, l.y, l.z, l.r, l.f[0] * s, l.f[1] * s, l.f[2] * s, l.fest ? l.hof : l.flug ? 1.4 : l.hof, b, i < q.sch ? figuren : null); } lk.male(at.x, mitte, weit);
    // Auge: große Blitze machen das übrige Bild kurz bis zu 10 % dunkler, langsam zurück
    const soll = LK.auge ? 1 - .10 * Math.min(1, Math.max(0, summe * STAERKE.value / (weite * weite) - .25) * 1.1) : 1; auge += (soll - auge) * Math.min(1, dt * (soll < auge ? 14 : 2.5)); jetzt.auge.value = auge;
  }
  const U = {
    /** Licht nur für dieses Bild, für alles was fliegt; f = Farbe */
    fluglicht(x, y, z, r, f, k) { if (!lk || !nah(x, z, r) || flug.n >= 40) return; const o = flug[flug.n] ||= { f: [0, 0, 0], flug: 1 }; flug.n++; const m = Math.max(f[0], f[1], f[2], .001), w = .10; o.x = x; o.y = y; o.z = z; o.r = r; o.jetzt = k; o.f[0] = f[0] / m * .9 + w; o.f[1] = f[1] / m * .9 + w; o.f[2] = f[2] / m * .9 + w; },
    lichtkarte: lk, wurzel, spuren, becken, get lichter() { return uni.uUN.value; }, extern: false,
    /** nach createArena; volk = Volk je Team */
    arena(a, volk) {
      ecken = volk.slice(); dreh = a.raw.dreh; feuer = a.raw; a.raw.welt.traverse(o => { for (const m of [o.material].flat()) { if (!m) continue; if (m.isShaderMaterial) { becken.patch(m); patchFlamme(m); continue; } if (!m.isMeshStandardMaterial) continue; patchStoff(m, m.alphaTest > 0 || /^Korn/.test(o.name) ? 'halm' : m.side === THREE.DoubleSide && /Banner|Tuch|Fahne/i.test(o.name) ? 'tuch' : 'bau'); } });
      luft?.dispose(); nebel?.dispose(); luft = createLuft(wurzel, 1500, ecken); nebel = createNebel(wurzel, 16, ecken); U.setQuality(null); spuren.leeren();
    },
    stoffe(o, art) { o.traverse(k => { for (const m of [k.material].flat()) if (m?.isMeshStandardMaterial) patchStoff(m, art === 'bau' && m.customProgramCacheKey().startsWith('fwFlag') ? 'fahne' : art); }); },
    stoff: patchStoff,
    stoss(s) { if (s.nach > 0) spaeter.push({ ...s, t: zeit + s.nach, nach: 0 }); else treffen(s); },
    licht(x, z, r, f, k, dauer, nach = 0, y = 1.3, hof = .5) { if (!nah(x, z, r)) return; let b = lichter[0]; for (const l of lichter) { if (l.bis < zeit) { b = l; break; } if (l.k < b.k) b = l; } b.t0 = zeit + nach; b.bis = b.t0 + dauer; b.dauer = dauer; b.x = x; b.z = z; b.y = heightAt(x, z) + y; b.r = r; b.k = k; b.hof = hof; /* etwas Weiß, damit der Stein seine Zeichnung behält */ const w = Math.max(f[0], f[1], f[2]) * .10; b.f[0] = f[0] * .9 + w; b.f[1] = f[1] * .9 + w + f[0] * (lk ? -.08 : .10); b.f[2] = f[2] * .9 + w; },
    ereignis(e, sim, vfx) {
      if (U.extern && (e.type === 'impact' || e.type === 'barracksDown' || e.type === 'death' && e.kind !== 'hero')) return; const x = e.x, z = e.z;
      if (e.type === 'effect') {
        const p = vfx?.artVon?.(e.hero, e.key, sim); if (!p || p.kind === 'passive') return; namen ||= new Map(Object.entries(vfx.palettes).map(([n, v]) => [v, PALETTE[n]])); const el = namen.get(p.pal) || 'staub', gross = e.key === 'R', sanft = SANFT.test(p.kind), k = sanft ? .22 : gross ? .85 : .45, rad = e.radius || 2.5; let l = Math.hypot(e.dx || 0, e.dz || 0) || 1; const dx = (e.dx || 0) / l, dz = (e.dz || 0) / l;
        if (e.length > 3) { const n = Math.ceil(e.length / 2.4); for (let i = 0; i <= n; i++) U.stoss({ x: x + dx * e.length * i / n, z: z + dz * e.length * i / n, dx: i === n ? dx : 0, dz: i === n ? dz : 0, kraft: k * (i === n ? 1 : .62), radius: 2.4, element: el, sanft, nach: i * .045 }); return; }
        if (e.points?.length) { e.points.forEach((q, i) => U.stoss({ x: q[0], z: q[1], kraft: .28, radius: 1.3, element: el, sanft, nach: i * .07 })); return; }
        if (p.kind === 'cone') return U.stoss({ x: x + dx * rad * .5, z: z + dz * rad * .5, dx, dz, kraft: k, radius: rad * .6, element: el });
        U.stoss({ x: p.self ? x : e.tx ?? x, z: p.self ? z : e.tz ?? z, kraft: k, radius: rad, element: el, sanft });
      } else if (e.type === 'impact') { if (e.kind === 'cannonball') U.stoss({ x, z, kraft: .55, radius: 3, element: 'feuer' }); else if (e.kind === 'fire') U.stoss({ x, z, kraft: .16, radius: 1.2, element: 'feuer' }); else if (e.kind === 'magic' && Math.random() < .3) U.stoss({ x, z, kraft: .11, radius: 1, element: 'sturm' }); }
      else if (e.type === 'death' && !e.flut) { if (e.kind === 'hero') U.stoss({ x, z, kraft: .5, radius: 4, element: 'licht', nach: .3 }); else if (/Cannon|WarBeast|Siege|Ogre|Knight|Rider/.test(e.utype)) U.stoss({ art: 'aufprall', x, z, kraft: .2, radius: 1.6, element: 'staub', nach: .45 }); }
      else if (e.type === 'barracksDown') { U.stoss({ art: 'einsturz', x, z, kraft: 1, radius: 10, element: 'feuer' }); for (let i = 0; i < 5; i++) U.stoss({ x: x + Math.cos(i * 1.26) * 6, z: z + Math.sin(i * 1.26) * 6, kraft: .45, radius: 4, element: i % 2 ? 'staub' : 'feuer', nach: .15 + i * .13 }); }
      else if (e.type === 'bridge' && e.state === 'turn') U.stoss({ x: .5, z: 1, kraft: .5, radius: 12, element: 'staub', sanft: true });
    },
    update(dt, at, sim, alpha = 1) {
      zeit += dt; ox = at.x; oz = at.z - at.d * .1; weite = at.d;
      if (dreh) { const e = dreh.matrixWorld.elements; uni.uUR.value.set(e[0], e[8]); }
      for (let i = spaeter.length - 1; i >= 0; i--) if (spaeter[i].t <= zeit) { treffen(spaeter[i]); spaeter[i] = spaeter[spaeter.length - 1]; spaeter.pop(); }
      wahl.length = 0; for (const l of lichter) { const k = (zeit - l.t0) / l.dauer; l.jetzt = k < 0 || k >= 1 || l.bis < 0 ? 0 : l.k * Math.min(1, (zeit - l.t0) * 30 + .3) * Math.pow(1 - k, 1.6); if (l.jetzt > .01) wahl.push(l); }
      { if (wahl.length > q.licht) wahl.sort((a, b) => b.jetzt * b.r - a.jetzt * a.r); const n = uni.uUN.value = Math.min(q.licht, wahl.length); for (let i = 0; i < n; i++) { const l = wahl[i], h = l.jetzt * HELL * (lk ? STAERKE.value : 1); uni.uUL.value[i].set(l.x, l.y, l.z, l.r); uni.uUC.value[i].set(l.f[0] * h, l.f[1] * h, l.f[2] * h, 0); } } // Wasser im Becken und Teilchen lesen diese kurze Liste, auch neben der Lichtkarte
      if (lk) kraft(dt, at, sim, alpha);
      let m = 0; for (const w of wellen) if (w.bis > zeit) { uni.uUS.value[m].set(w.x, w.z, zeit - w.t0, w.k); uni.uUD.value[m++].set(w.r, w.dx, w.dz, w.g); } uni.uUM.value = m;
      spuren.update(dt); if (weite < 60 && Math.hypot(ox, oz) < weite * 1.2 + 4) becken.update(dt); luft?.update(at); loses.p.flush(); dunst.p.flush();
    },
    setQuality(n) { if (n && STUFE[n]) q = STUFE[n]; luft?.menge(q.luft); if (nebel) nebel.mesh.visible = q.luft > 0; },
    /** die kleinen Rechenbilder (Spuren, Wasser) einmal laufen lassen, danach wieder leer */
    vorwaermen() { lk?.vorwaermen(); spuren.fleck(0, 0, 1, 0, 0, 0, 0); spuren.update(.2); becken.tropfen(0, 0, .1, 0); becken.update(.02); U.reset(); },
    reset() { auge = jetzt.auge.value = 1; flug.n = 0; for (const l of lichter) l.bis = -1; for (const w of wellen) w.bis = -99; spaeter.length = 0; spuren.leeren(); loses.p.clear(); dunst.p.clear(); },
    dispose() { lk?.dispose(); luft?.dispose(); nebel?.dispose(); spuren.dispose(); becken.dispose(); loses.p.dispose(); dunst.p.dispose(); wurzel.removeFromParent(); },
  };
  return U;
}
