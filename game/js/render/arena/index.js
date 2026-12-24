// Verbindet den Arena-Baustein (arena-modul.js, kommt unverändert aus modelle/probe-arena/browser/) mit dem Spiel:
// Welt (Brücke, Mulden, Ecken je Volk), Licht für Einheiten und Kasernen, Nachbearbeitung mit selbsttätiger Auflösung.
import * as THREE from 'three';
import { ladeArena } from './arena-modul.js';
import { QUALITY } from '../post.js';
import { createHochrechnen } from '../hochrechnen.js';
import { createUhr } from '../uhr.js';

const BASIS = new URL('../../../assets/arena/', import.meta.url).href;
const ECKE = { Human: 'menschen', Orc: 'orcs', Undead: 'untote', Elf: 'elfen' };
const STUNDE = { Human: '#ffe3b0', Orc: '#ffd27a', Elf: '#ff9a5c', Undead: '#8fb4ff' };
export const arenaKey = (corners, races = []) => corners.join() + '|' + [...new Set([...corners, ...races])].sort().join();
const STEPS = [1, .92, .85, .78, .72, .67, .62, .58, .54, .5], ZIEL_MS = 13.2;   // feine Stufen fallen beim Wechsel kaum auf

/** corners = Volk je Team (Blau, Rot, Grün, Gelb), races = alle Völker der Partie (für ihre Kasernen) */
export async function createArena({ renderer, scene, quality, corners, races = [], teamColors, onProgress = () => {} }) {
  const before = new Set(scene.children), ecken = corners.map(r => ECKE[r] || 'menschen'), voelker = [...new Set([...corners, ...races])].filter(r => ECKE[r]);
  for (const r of voelker) if (!ecken.includes(ECKE[r])) ecken.push(ECKE[r]);
  const a = await ladeArena({ R: renderer, scene, lite: quality === 'low', ecken, basis: BASIS, fortschritt: onProgress });
  const added = scene.children.filter(c => !before.has(c));
  a.sun.shadow.camera.layers.enable(1);                    // Ebene 1 = nur Schatten (Einheiten)
  a.AN.sonne = 0;                                          // der Tag steht still: das Licht bleibt beim Drehen gleich
  let q = QUALITY[quality], W = 0, H = 0, rw = 0, rh = 0, step = 0, fov = 38, shown = null, tick = 0, warn = 0;
  let avg = 16.6, hold = 0, ok = 0, need = 6, skip = 0; const hoch = createHochrechnen(renderer), uhr = createUhr(renderer); a.ZIEL.t = hoch.ziel;
  const size = () => { const s = q.scale * STEPS[step], w = Math.max(16, Math.round(W * s)), h = Math.max(16, Math.round(H * s)); if (w === rw && h === rh) return; rw = w; rh = h; a.groesse(w, h, fov); hoch.groesse(w, h, W, H); hoch.schaerfe = q.sharpen + (1 - s) * .5; uhr.leer(); };
  const start = () => { step = 0; while (step < STEPS.length - 1 && W * H * (q.scale * STEPS[step]) ** 2 > q.pixel) step++; };   // nicht erst in voller 4K-Auflösung ruckeln
  const turn = angle => { const w = Math.PI / 4 - angle; if (w !== shown) { shown = w; a.winkel(w); } };  // Spiel: 45 Grad = Arme in die Ecken, Arena: 0
  // Himmel: nur in Kamerafahrten zu sehen. Warmer Dunst am Horizont, nach oben kühler, hinter der Sonne heller
  const himmel = new THREE.Mesh(new THREE.SphereGeometry(230, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { s: { value: a.sun.position.clone().sub(a.sun.target.position).normalize() } },
    vertexShader: 'varying vec3 v; void main(){ v=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: 'varying vec3 v; uniform vec3 s; float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5); } float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); } void main(){ vec3 d=normalize(v); float y=max(d.y,0.); vec2 q=d.xz/(y+.18)*1.6; float w=n(q)*.5+n(q*2.1)*.3+n(q*4.3)*.2; vec3 c=mix(vec3(.36,.27,.19),vec3(.075,.095,.13),smoothstep(0.,.55,y)); c+=vec3(.16,.11,.07)*smoothstep(.45,.8,w)*smoothstep(.02,.2,y); vec2 g=normalize(s.xz); float k=max(dot(normalize(d.xz+1e-4),g),0.); c+=vec3(.5,.3,.14)*pow(k,6.)*exp(-y*4.); gl_FragColor=vec4(c,1.); }' }));
  himmel.renderOrder = -10; himmel.frustumCulled = false; a.root.add(himmel);
  const tag = a.sun.color.clone(), ziel = new THREE.Color(); let sieg = 0;   // Licht zum Sieg
  const arena = {
    raw: a, key: arenaKey(corners, races), env: a.T.env, dynamic: true, group: a.root,
    get scale() { return q.scale * STEPS[step]; }, get height() { return rh; }, get width() { return rw; },
    setSize(w, h, f = 38) { const neu = Math.abs(w * h - W * H) > W * H * .1; W = w; H = h; fov = f; rw = 0; if (neu) start(); size(); },
    setQuality(n) { q = QUALITY[n] || QUALITY.high; start(); a.U.fx.value = n === 'low' ? 0 : 1; a.AN.funken = n === 'low' ? 0 : 1; a.AN.feuer = n === 'low' ? 0 : 1; if (W) { rw = 0; size(); } },
    setMatch() { sieg = 0; a.sun.color.copy(tag); for (let i = 0; i < 4; i++) a.mulde(i, false); a.neu(); },
    /** Mulde füllt sich, wenn ein Team ausscheidet */
    teamOut(team) { a.mulde(team, true, STUNDE[corners[team]] || '#ffe3b0', teamColors[team]); },
    triumph(team) { for (let i = 0; i < 4; i++) arena.teamOut(i); ziel.set(STUNDE[corners[team]] || '#ffe3b0').lerp(tag, .35); sieg = 1e-3; },
    update(sim, angle, dt) {
      if (sieg > 0 && sieg < 1) { sieg = Math.min(1, sieg + dt / 4); a.sun.color.lerpColors(tag, ziel, sieg); }
      const b = sim?.bridge; turn(angle); const goal = b?.state === 'warn' ? .6 + .4 * Math.sin(sim.time * 5) : b?.state === 'turn' ? .9 : 0;
      warn += (goal - warn) * Math.min(1, dt * 4); a.warnung(warn < .003 ? 0 : warn);
    },
    /** zeichnet Szene samt Einheiten; at = { x, z, d } */
    render(camera, dt, at) { if (++tick % 2 === 0 || dt === 0) a.schatten(); uhr.an(); a.bild(dt, camera, at); hoch.zeige(); uhr.aus(); },
    /** Rechenzeit der Grafikkarte je Bild in ms, 0 = unbekannt */
    get gpu() { return uhr.ms; },
    /** ms = Abstand zweier Bilder, cpu = eigene Rechenzeit */
    adapt(ms, cpu) {
      if (!arena.dynamic || !(ms > 0) || ms > 250) { skip = 5; return; } if (skip-- > 0) return; skip = 0;
      if (uhr.ms) {                                        // die Karte misst selbst: die passende Stufe lässt sich ausrechnen
        avg += (ms - avg) * .06; if ((hold += ms / 1000) < .7 || uhr.n < 12) return; const jetzt = STEPS[step], bei = s => uhr.ms * (.25 + .75 * (s / jetzt) ** 2); let z = step;
        // Bei wenig Last taktet die Karte herunter und misst zu lange Zeiten. Darum sinkt die Auflösung nur, wenn wirklich Bilder zu spät kommen, und steigt auch auf Probe
        const spaet = avg > 17.7; if (uhr.ms > ZIEL_MS && spaet) { z = Math.min(z + 1, STEPS.length - 1); while (z < STEPS.length - 1 && bei(STEPS[z]) > ZIEL_MS) z++; ok = 0; } else if (step && !spaet) { ok += hold; if (ok > (bei(STEPS[step - 1]) < ZIEL_MS ? need / 2 : need * 2)) { z--; ok = 0; } } else ok = 0;
        hold = 0; if (z !== step) { if (z > step) need = Math.min(40, need * 1.6); avg = 16.6; step = z; size(); } return;
      }
      avg += (ms - avg) * .06; hold += ms / 1000; if (hold < 1.2) return;
      if (avg > 18.6 && cpu < 12 && step < STEPS.length - 1) { step++; size(); hold = 0; avg = 16.6; ok = 0; need = Math.min(60, need * 1.8); return; }
      ok = avg < 17.4 ? ok + ms / 1000 : 0; if (ok > need && step > 0) { step--; size(); hold = 0; ok = 0; avg = 16.6; }
    },
    /** Kaserne als Gruppe; stage '1' | '2' | '3' | 'ruin' */
    halle: (race, stage, team) => ECKE[race] ? a.baue(ECKE[race] + (stage === 'ruin' ? '_ruine' : '_halle' + stage), teamColors[team]) : null,
    light(root, k = 1) { root.traverse(o => { for (const m of [o.material].flat()) if (m?.isMeshStandardMaterial) { m.envMap = a.T.env; m.envMapIntensity = k; m.needsUpdate = true; } }); },
    dispose() { hoch.dispose(); if (a.weg) return a.weg(); for (const o of added) { o.removeFromParent(); o.traverse(m => { m.geometry?.dispose(); m.shadow?.dispose?.(); for (const x of [m.material].flat()) if (x) { for (const t of Object.values(x)) t?.isTexture && t.dispose(); x.dispose(); } }); } },
  };
  arena.setQuality(quality); return arena;
}
