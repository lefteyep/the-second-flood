// Verbindet den Arena-Baustein (arena-modul.js, kommt unverändert aus modelle/probe-arena/browser/) mit dem Spiel:
// Welt (Brücke, Mulden, Ecken je Volk), Licht für Einheiten und Kasernen, Nachbearbeitung mit selbsttätiger Auflösung.
import * as THREE from 'three';
import { ladeArena } from './arena-modul.js';
import { QUALITY } from '../post.js';

const BASIS = new URL('../../../assets/arena/', import.meta.url).href;
const ECKE = { Human: 'menschen', Orc: 'orcs', Undead: 'untote' };          // Völker ohne eigene Ecke bekommen die der Menschen
const STUNDE = { Human: '#ffe3b0', Orc: '#ffd27a', Elf: '#ff9a5c', Undead: '#8fb4ff' };
const STEPS = [1, .88, .76, .66, .56];

/** corners = Volk je Team (Blau, Rot, Grün, Gelb) */
export async function createArena({ renderer, scene, quality, corners, teamColors, onProgress = () => {} }) {
  const before = new Set(scene.children), ecken = corners.map(r => ECKE[r] || 'menschen');
  const a = await ladeArena({ R: renderer, scene, lite: quality === 'low', ecken, basis: BASIS, fortschritt: onProgress });
  const added = scene.children.filter(c => !before.has(c));
  a.sun.shadow.camera.layers.enable(1);                    // Ebene 1 = nur Schatten (Einheiten)
  a.AN.sonne = 0;                                          // der Tag steht still: das Licht bleibt beim Drehen gleich
  let q = QUALITY[quality], W = 0, H = 0, rw = 0, rh = 0, step = 0, fov = 38, shown = null, tick = 0, warn = 0;
  let avg = 16.6, hold = 0, ok = 0, need = 6, skip = 0;
  const size = () => { const s = q.scale * STEPS[step], w = Math.max(16, Math.round(W * s)), h = Math.max(16, Math.round(H * s)); if (w === rw && h === rh) return; rw = w; rh = h; a.groesse(w, h, fov); };
  const turn = angle => { const w = Math.PI / 4 - angle; if (w !== shown) { shown = w; a.winkel(w); } };  // Spiel: 45 Grad = Arme in die Ecken, Arena: 0
  const arena = {
    raw: a, key: corners.join(), env: a.T.env, dynamic: true, group: a.root,
    get scale() { return q.scale * STEPS[step]; }, get height() { return rh; }, get width() { return rw; },
    setSize(w, h, f = 38) { W = w; H = h; fov = f; rw = 0; size(); },
    setQuality(n) { q = QUALITY[n] || QUALITY.high; step = 0; a.U.fx.value = n === 'low' ? 0 : 1; a.AN.funken = n === 'low' ? 0 : 1; a.AN.feuer = n === 'low' ? 0 : 1; if (W) { rw = 0; size(); } },
    setMatch() { for (let i = 0; i < 4; i++) a.mulde(i, false); a.neu(); },
    /** Mulde füllt sich, wenn ein Team ausscheidet */
    teamOut(team) { a.mulde(team, true, STUNDE[corners[team]] || '#ffe3b0', teamColors[team]); },
    update(sim, angle, dt) {
      const b = sim?.bridge; turn(angle); const goal = b?.state === 'warn' ? .6 + .4 * Math.sin(sim.time * 5) : b?.state === 'turn' ? .9 : 0;
      warn += (goal - warn) * Math.min(1, dt * 4); a.warnung(warn < .003 ? 0 : warn);
    },
    /** zeichnet Szene samt Einheiten; at = { x, z, d } */
    render(camera, dt, at) { if (++tick % 2 === 0 || dt === 0) a.schatten(); a.bild(dt, camera, at); },
    /** ms = Abstand zweier Bilder, cpu = eigene Rechenzeit */
    adapt(ms, cpu) {
      if (!arena.dynamic || !(ms > 0) || ms > 250) { skip = 5; return; } if (skip-- > 0) return; skip = 0;
      avg += (ms - avg) * .06; hold += ms / 1000; if (hold < 1.2) return;
      if (avg > 18.6 && cpu < 12 && step < STEPS.length - 1) { step++; size(); hold = 0; avg = 16.6; ok = 0; need = Math.min(60, need * 1.8); return; }
      ok = avg < 17.4 ? ok + ms / 1000 : 0; if (ok > need && step > 0) { step--; size(); hold = 0; ok = 0; avg = 16.6; }
    },
    light(root, k = 1) { root.traverse(o => { for (const m of [o.material].flat()) if (m?.isMeshStandardMaterial) { m.envMap = a.T.env; m.envMapIntensity = k; m.needsUpdate = true; } }); },
    dispose() { if (a.weg) return a.weg(); for (const o of added) { o.removeFromParent(); o.traverse(m => { m.geometry?.dispose(); m.shadow?.dispose?.(); for (const x of [m.material].flat()) if (x) { for (const t of Object.values(x)) t?.isTexture && t.dispose(); x.dispose(); } }); } },
  };
  arena.setQuality(quality); return arena;
}
