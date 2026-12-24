// Verbindet den Arena-Baustein (arena-modul.js, kommt unverändert aus modelle/probe-arena/browser/) mit dem Spiel:
// Welt (Brücke, Mulden, Ecken je Volk), Licht für Einheiten und Kasernen, Nachbearbeitung mit selbsttätiger Auflösung.
import * as THREE from 'three';
import { ladeArena } from './arena-modul.js';
import { createAmboss, ladeAmboss } from './amboss.js';
import { createHafenBild } from './hafen.js';
import { createHirschBild } from './hirsch.js';
import { createOchseBild } from './ochse.js';
import { createGlockeBild } from './glocke.js';
import { createKieferBild } from './kiefer.js';
import { createFalkeBild } from './falke.js';
import * as SCHNELL from './schnell.js';
import { QUALITY } from '../post.js';
import { createSchatten, SPAR } from '../lichtsparen.js';
import { kompakt } from '../kompakt.js';
import { createUhr } from '../uhr.js';
import { createRegler } from '../regler.js';
import { entpackt } from '../luft.js';

const BASIS = new URL('../../../assets/arena/', import.meta.url).href;
const form = async n => { const r = await fetch(BASIS + 'form/' + n + '.bin'); if (!r.ok) throw new Error(n + ' ' + r.status); return entpackt(r); };      // große Körper der Heimatkarten, nur für die gewählte Karte
const ECKE = { Human: 'menschen', Orc: 'orcs', Undead: 'untote', Elf: 'elfen', Tideshell: 'see', Bronzehorn: 'bronzehorn', Dunefang: 'duene' };
const OHNE_HALLE = new Set(['Tideshell']);   // ihre Kasernen kommen als GLB über buildings.js
const STUNDE = { Human: '#ffe3b0', Orc: '#ffd27a', Elf: '#ff9a5c', Undead: '#8fb4ff', Tideshell: '#c4e8ff', Bronzehorn: '#ffc27a', Dunefang: '#ffcf7a' };
export const arenaKey = (corners, races = [], karte = '') => corners.join() + '|' + [...new Set([...corners, ...races])].sort().join() + (karte ? '|' + karte : '');
const STEPS = [1, .92, .84, .76, .71, .66, .6, .56, .52, .5];   // feine Stufen fallen beim Wechsel kaum auf

/** corners = Volk je Team (Blau, Rot, Grün, Gelb), races = alle Völker der Partie (für ihre Kasernen) */
export async function createArena({ renderer, scene, quality, corners, races = [], karte = '', teamColors, onProgress = () => {} }) {
  const before = new Set(scene.children), ecken = corners.map(r => ECKE[r] || 'menschen'), voelker = [...new Set([...corners, ...races])].filter(r => ECKE[r]);
  for (const r of voelker) if (!ecken.includes(ECKE[r])) ecken.push(ECKE[r]);
  const a = await ladeArena({ R: renderer, scene, lite: quality === 'low', ecken, basis: BASIS, fortschritt: onProgress, packen: (t, n) => kompakt(renderer, t, 512, /_n$/.test(n) ? 'normal' : 'farbe') });
  const amboss = karte === 'amboss' ? createAmboss(a, { lite: quality === 'low', daten: await ladeAmboss(new URL('../../../assets/amboss/', import.meta.url).href, renderer, quality === 'low') }) : null;
  const hafen = karte === 'hafen' ? createHafenBild(a, { lite: quality === 'low' }) : null;
  const hirsch = karte === 'hirsch' ? createHirschBild(a, { lite: quality === 'low', formBytes: await form('hirschform') }) : null;
  const glocke = karte === 'glocke' ? createGlockeBild(a, { lite: quality === 'low', formBytes: await form('koenigform') }) : null;
  const kiefer = karte === 'kiefer' ? createKieferBild(a, { lite: quality === 'low', formBytes: await form('kieferform') }) : null;
  const falke = karte === 'falke' ? createFalkeBild(a, { lite: quality === 'low', formBytes: await form('falkenform') }) : null;
  const ochse = karte === 'ochse' ? createOchseBild(a, { lite: quality === 'low', formBytes: await form('ochsenform') }) : null;
  const added = scene.children.filter(c => !before.has(c));
  a.sun.shadow.camera.layers.enable(1);                    // Ebene 1 = nur Schatten (Einheiten)
  a.schattenVon(createSchatten({ R: renderer, scene, sun: a.sun, richtung: a.SUN, lite: quality === 'low' }));
  a.AN.sonne = 0;                                          // der Tag steht still: das Licht bleibt beim Drehen gleich
  let q = QUALITY[quality], W = 0, H = 0, rw = 0, rh = 0, step = 0, fov = 38, shown = null, tick = 0, warn = 0, blind = 0, fx = 1, q0 = quality, geloescht = false, warAus = false;
  const regler = createRegler(STEPS), uhr = createUhr(renderer), hoch = a.BILD.hoch;
  let vorrat = 99;   // Stufe, für die Bildpuffer bereitliegen: erst zwei unter der obersten, beim ersten Aufstieg darüber einmal alle
  const mass = i => [W, H].map(v => Math.max(16, Math.round(v * q.scale * STEPS[i])));
  const size = () => { const [w, h] = mass(step); if (w === rw && h === rh) return; rw = w; rh = h; a.groesse(w, h, fov, W, H, ...mass(vorrat = Math.min(vorrat, step < regler.oben + 2 ? regler.oben : regler.oben + 2))); hoch.schaerfe = Math.min(1, Math.max(.25, q.scharf + (.76 - q.scale * STEPS[step]) * 2));   // weniger Auflösung, mehr Schärfe: so bleibt der Eindruck beim Stufenwechsel gleich
    uhr.leer(); };
  const start = () => { const passt = p => { const i = STEPS.findIndex(s => W * H * (q.scale * s) ** 2 <= p); return i < 0 ? STEPS.length - 1 : i; }; const tief = STEPS.findLastIndex(s => q.scale * s >= (q.boden || 0)); regler.start(Math.min(passt(q.pixel), tief), Math.min(passt(q.decke), tief), tief); step = regler.stufe; vorrat = 99; };   // nicht erst in voller 4K-Auflösung ruckeln
  const turn = angle => { const w = Math.PI / 4 - angle; if (w !== shown) { shown = w; a.winkel(w); a.dreh.updateMatrix(); } };  // Spiel: 45 Grad = Arme in die Ecken, Arena: 0
  // Himmel: nur in Kamerafahrten zu sehen. Warmer Dunst am Horizont, nach oben kühler, hinter der Sonne heller
  const himmel = new THREE.Mesh(new THREE.SphereGeometry(230, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { bl: { value: 0 }, fl: { value: 0 }, ft: { value: 0 }, s: { value: a.sun.position.clone().sub(a.sun.target.position).normalize() } },
    vertexShader: 'varying vec3 v; void main(){ v=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: 'varying vec3 v; uniform vec3 s; uniform float fl,ft,bl; float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5); } float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); } void main(){ vec3 d=normalize(v); float y=max(d.y,0.); vec2 q=d.xz/(y+.18)*1.6; float w=n(q)*.5+n(q*2.1)*.3+n(q*4.3)*.2; vec3 c=mix(vec3(.36,.27,.19),vec3(.075,.095,.13),smoothstep(0.,.55,y)); c+=vec3(.16,.11,.07)*smoothstep(.45,.8,w)*smoothstep(.02,.2,y); vec2 g=normalize(s.xz); float k=max(dot(normalize(d.xz+1e-4),g),0.); c+=vec3(.5,.3,.14)*pow(k,6.)*exp(-y*4.)*(1.-.6*fl); if(fl>0.){ vec2 e=d.xz/(y+.13)*1.1+vec2(0.,ft*.02); float o=n(e*.8+n(e*1.7)*.9)*.55+n(e*2.3+5.)*.28+n(e*5.1)*.17; vec3 f=mix(vec3(.58,.60,.58),vec3(.15,.20,.25),smoothstep(-.02,.42,y)); f*=.66+.72*smoothstep(.28,.78,o); f+=vec3(.42,.36,.27)*pow(k,5.)*exp(-y*9.)*.6; f+=vec3(.42,.48,.56)*bl*smoothstep(.25,.8,o)*exp(-y*2.5)*(.35+.65*smoothstep(.2,-1.,d.z)); c=mix(c,f,fl); } gl_FragColor=vec4(c,1.); }' }));
  himmel.renderOrder = SCHNELL.AN.ordnung ? SCHNELL.STUFE.himmel : -10; himmel.frustumCulled = false; a.root.add(himmel);
  const hell = a.sun.intensity, hell2 = a.sky.intensity, kon = a.U.kontur.value, sturm = new THREE.Color('#d8c9ae'), oben = a.sky.color.clone(), grau = new THREE.Color('#8f9084'), basis = new THREE.Color();
  const flammen = []; a.welt.traverse(o => { if (o.isMesh && /feuer|LaternenLicht/i.test(o.name + ' ' + (o.material?.name || ''))) flammen.push(o); });
  const tag = a.sun.color.clone(), ziel = new THREE.Color(); let sieg = 0;   // Licht zum Sieg
  const arena = {
    raw: a, amboss, hafen, hirsch, ochse, glocke, kiefer, falke, key: arenaKey(corners, races, karte), env: a.T.env, dynamic: true, group: a.root,
    get scale() { return q.scale * STEPS[step]; }, get height() { return rh; }, get width() { return rw; },
    setSize(w, h, f = 38) { const neu = Math.abs(w * h - W * H) > W * H * .1; W = w; H = h; fov = f; rw = 0; if (neu) start(); size(); },
    setQuality(n) { q0 = n; q = QUALITY[n] || QUALITY.high; start(); fx = a.U.fx.value = n === 'low' ? 0 : 1; a.AN.funken = n === 'low' ? 0 : 1; a.AN.feuer = n === 'low' ? 0 : 1; if (W) { rw = 0; size(); } },
    setMatch() { sieg = 0; regler.ruhig(); a.sun.color.copy(tag); for (let i = 0; i < 4; i++) a.mulde(i, false); a.neu(); },
    /** Mulde füllt sich, wenn ein Team ausscheidet */
    /** Die zweite Flut zieht auf: k 0..1 Himmel und Licht, nass 0..1 Welle im Bild (spart Raumlicht und Konturen) */
    flut(k, nass, dt, aus, blitz = 0, front = -999) { const gl = a.U.glut.value; if (front <= -95) { gl.set(-999, 0); warAus = false; } else { warAus ||= aus; gl.x = front; gl.y = aus || !warAus ? 1 : Math.max(0, gl.y - dt / 2.5); } const weg = gl.y >= 1 && front > 95; if (weg !== geloescht) { geloescht = weg; for (const o of flammen) o.visible = !weg; }   // jede Flamme erlischt an ihrem Ort (gluht im Shader); erst wenn alle aus sind, werden sie nicht mehr gezeichnet
      himmel.material.uniforms.fl.value = k; himmel.material.uniforms.ft.value += dt; a.sun.intensity = hell * (1 - .10 * k); a.sky.intensity = hell2 * (1 + .12 * k + .8 * blitz); himmel.material.uniforms.bl.value = blitz; a.sky.color.copy(oben).lerp(grau, k * .5); if (sieg === 0) a.sun.color.copy(basis.copy(tag).lerp(sturm, k * .35)); a.U.kontur.value = kon * (1 - nass); if (a.U.himmel) a.U.himmel.value = 1 - nass; a.U.fx.value = nass > .5 ? 0 : fx; },
    teamOut(team) { a.mulde(team, true, STUNDE[corners[team]] || '#ffe3b0', teamColors[team]); },
    triumph(team) { for (let i = 0; i < 4; i++) arena.teamOut(i); ziel.set(STUNDE[corners[team]] || '#ffe3b0').lerp(tag, .35); sieg = 1e-3; },
    update(sim, angle, dt) {
      if (sieg > 0 && sieg < 1) { sieg = Math.min(1, sieg + dt / 4); a.sun.color.lerpColors(tag, ziel, sieg); }
      amboss?.update(sim, dt); hafen?.update(sim, dt); hirsch?.update(sim, dt); ochse?.update(sim, dt); if (ochse) { himmel.visible = false; } glocke?.update(sim, dt); kiefer?.update(sim, dt); falke?.update(sim, dt); const b = sim?.bridge; turn(angle); const goal = b?.state === 'warn' ? .6 + .4 * Math.sin(sim.time * 5) : b?.state === 'turn' ? .9 : 0;
      warn += (goal - warn) * Math.min(1, dt * 4); a.warnung(warn < .003 ? 0 : warn);
    },
    /** zeichnet Szene samt Einheiten; at = { x, z, d } */
    render(camera, dt, at) { if (dt === 0 || !SPAR.verteilt && ++tick % 2 === 0) a.schatten(); uhr.an(); a.bild(dt, camera, at); uhr.aus(); },
    /** Messung des Bildes schon vor render() beginnen, wenn vorher auf der Karte gerechnet wird (Flut); render() beendet sie */
    messen() { uhr.an(); },
    /** Rechenzeit der Grafikkarte je Bild in ms, 0 = unbekannt */
    get gpu() { return uhr.ms; }, regler,
    /** innere Bildhöhe bei der höchsten Schärfe, die der Regler hier zulässt */
    get hoechst() { return mass(regler.oben)[1]; },
    /** ms = Abstand zweier Bilder; entscheidet nach der Zeit der Karte (regler.js) */
    adapt(ms) { if (!arena.dynamic) return; blind = uhr.n < 12 ? blind + 1 : 0; if (regler.melde(ms, blind ? 0 : uhr.hoch, uhr.da && blind < 600)) { step = regler.stufe; size(); } },
    /** Kaserne als Gruppe; stage '1' | '2' | '3' | 'ruin' */
    hatHalle: race => !!ECKE[race] && (race === 'Tideshell' || !OHNE_HALLE.has(race)),
    halle: (race, stage, team) => arena.hatHalle(race) ? a.baue(ECKE[race] + (stage === 'ruin' ? '_ruine' : '_halle' + stage), teamColors[team]) : null,
    light(root, k = 1) { root.traverse(o => { for (const m of [o.material].flat()) if (m?.isMeshStandardMaterial) { m.envMap = a.T.env; m.envMapIntensity = k; m.needsUpdate = true; } }); },
    dispose() { amboss?.weg(); hafen?.weg(); hirsch?.weg(); ochse?.weg(); glocke?.weg(); kiefer?.weg(); falke?.weg(); if (a.weg) return a.weg(); for (const o of added) { o.removeFromParent(); o.traverse(m => { m.geometry?.dispose(); m.shadow?.dispose?.(); for (const x of [m.material].flat()) if (x) { for (const t of Object.values(x)) t?.isTexture && t.dispose(); x.dispose(); } }); } },
  };
  arena.setQuality(quality); return arena;
}
