// Effekte. createVfx({ scene, camera, quality, shake?, muzzle? }) -> { load(), handle(event, sim), update(sim, alpha, time, dt), setLocalTeam(team), ... }
//   load()                Texturen laden (assets/fx) und Shader anlegen; danach renderer.compile möglich
//   setLocalTeam(team)    eigene Seite: bestimmt Randfarbe der Gefahrenflächen (ohne Aufruf: Team des ersten Spielers ohne KI)
//   addFire(x,y,z,size,seconds) -> id, removeFire(id)   Flammen an Fackeln, Ruinen, brennenden Kasernen
//   play(kind, x, z, {race, team, radius, tx, tz})      eine Wirkung von Hand auslösen (Menü, Heldenvorschau)
//   reset(), setQuality('low'|'medium'|'high'), stats, dispose()
import { LK } from './lichtkraft/schalter.js';
import { hiddenFrom } from '../ui/sicht.js';
import * as THREE from 'three';
import { kompaktIn } from './kompakt.js';
import { bildIn } from './bilder.js';
import { gain, clock, arms, PALETTES, paletteForRace, Pool, FRIEND, ENEMY, WHITE, TEAM, quad, heightAt, rnd } from './vfx/core.js';
import { Particles, FX } from './vfx/particles.js';
import { Decals, Marks, Lights } from './vfx/decals.js';
import { Shapes } from './vfx/shapes.js';
import { Projectiles } from './vfx/projectiles.js';
import { TABLE, KIND, TELE, HIT, ZONE, kindFromText } from './vfx/abilities.js';
import { EVENTS, BUFFS, beam } from './vfx/combat.js';
import { dauerzeichen } from './vfx/voelker.js';
import { Malerei } from './zauber/malerei.js';
import { Natur } from './vfx/natur.js';
export { PALETTES } from './vfx/core.js';

const ASSETS = new URL('../../assets/fx/', import.meta.url).href, CAP = { low: 1400, medium: 2600, high: 4200 }, DENS = { low: .5, medium: .8, high: 1 }, HITS = { low: 6, medium: 11, high: 16 }, LAMPS = { low: 0, medium: 0, high: 3 };
const mixPal = (base, c) => { const m = (k, w) => new Float32Array([base[0] * k + c[0] * w, base[1] * k + c[1] * w, base[2] * k + c[2] * w]); return { core: m(.65, .5), hot: m(.10, 1.1), mid: m(0, 1), deep: m(0, .18), dust: PALETTES.steel.dust, circle: 0, rune: 72, runes: 3, mote: 51, emblem: 49 }; };

const FLAMME = [1, .40, .11];
/** Blaues und blasses Zauberlicht kommt auf dem warmen Stein der Arena kaum an: reines Blau etwas ins Eisblau, dunkle Farben bis 1,6-mal heller. Feuer bleibt, wie es ist */
const kalt = l => { const b = l[2]; if (b > l[0]) l[1] += .18 * b * Math.max(0, 1 - l[0] / b * 6); const h = .30 * l[0] + .55 * l[1] + .15 * b, k = Math.min(1.6, Math.max(1, Math.sqrt(.36 / Math.max(h, .01)))); if (b > l[0] * .6) for (let i = 0; i < 3; i++) l[i] *= k; };
export function createVfx({ scene, camera, quality = 'high', renderer = null, shake = null, muzzle = null, crowd = null }) {
  const root = new THREE.Group(); root.name = 'effekte'; root.matrixAutoUpdate = false; scene.add(root);
  const tex = n => { const t = new THREE.Texture(); t.colorSpace = THREE.NoColorSpace; t.name = n; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; t.premultiplyAlpha = false; return t; };
  const T = { particles: tex('particles'), decals: tex('decals'), shapes: tex('shapes') }; let ready = false, specOf = null, q = quality, budget = 0, localTeam = -1, autoTeam = -1;
  const p = new Particles(root, T.particles, 4200), d = new Decals(root, T.decals, 200), marks = new Marks(root, 700), lights = new Lights(root, 64), s = new Shapes(root, T.shapes, 1), m2 = new Malerei(root), nat = new Natur(root);
  const icons = new Pool(root, { name: 'zeichen', geometry: quad(), capacity: 360, live: true, order: 42, layout: [['iA', 4], ['iB', 4], ['iC', 2]], uniforms: { uAtlas: { value: T.particles } },
    vert: 'varying vec2 vUv; varying vec4 vC; void main(){ vec4 mv = viewMatrix * vec4(iA.xyz, 1.); mv.xy += rot2(iC.y) * position.xy * iA.w; mv.z += .3; gl_Position = projectionMatrix * mv; vUv = (vec2(mod(iC.x, 8.), 9. - floor(iC.x / 8.)) + clamp(position.xy * .5 + .5, .004, .996)) / vec2(8., 10.); vC = iB; }',
    frag: 'uniform sampler2D uAtlas; varying vec2 vUv; varying vec4 vC; void main(){ vec4 t = texture2D(uAtlas, vUv); float a = t.a * vC.a; if (a < .004) discard; vec3 c = mix(vC.rgb * .55, mix(vC.rgb, vec3(1.), .55), t.r) * 1.5; gl_FragColor = vec4(c * a, a * .7);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  const pools = [...m2.pools, ...nat.pools, p.backP, p.front, d.p, d.ring, lights.p, ...s.pools]; let proj;
  // echte Lichter (nur hoch): bleiben immer in der Szene, damit kein Shader neu übersetzt wird
  const lamps = []; for (let i = 0; i < LAMPS[quality]; i++) { const l = new THREE.PointLight(0xffffff, 0, 12, 1.6); l.position.set(0, 2.5, 0); root.add(l); lamps.push({ l, t0: -9, life: 0, I: 0 }); }

  const vp = new THREE.Matrix4(); let m = vp.elements;
  const lamp = new Float32Array(3), quakes = Array.from({ length: 12 }, () => ({ t: 1e9, k: 0, x: 0, z: 0 })), fires = [], teamPal = TEAM.map(c => mixPal(WHITE, c)), palCache = new Map(), specCache = new Map(), auras = new Map(), series = new Map(), zones = [], fireId = { n: 1 }, dauer = [];
  const c = { t: 0, x: 0, z: 0, tx: 0, tz: 0, dx: 0, dz: 1, R: 1, fullR: 1, L: 0, T: .3, half: .5, foe: false, targets: null, points: null, n: 0, pal: PALETTES.storm, sim: null, style: null, team: 0, from: null, cell: 55 };
  let curSim = null, curAlpha = 0, dtNow = 0;

  const a = {
    p, d, s, m: m2, n: nat, stahl: PALETTES.steel.dust, w: null, camera, teamPal, ENEMY, FRIEND, get t() { return clock.value; }, muzzle, stab: (id, out) => crowd?.stab?.(id, out) || null, proj: null,
    visible(x, z) { const y = 1, w = m[3] * x + m[7] * y + m[11] * z + m[15]; if (w <= 0) return false; const X = (m[0] * x + m[4] * y + m[8] * z + m[12]) / w, Y = (m[1] * x + m[5] * y + m[9] * z + m[13]) / w; return X > -1.18 && X < 1.18 && Y > -1.25 && Y < 1.3; },
    /** Budget je Bild für Kleinkram; wichtige Treffer dürfen leicht überziehen */
    spend(n, vip) { if (budget < n && !(vip && budget > -4)) return false; budget -= n; return true; },
    count(rate, dt) { const n = rate * dt * p.density; let k = Math.floor(n); if (Math.random() < n - k) k++; return k > 12 ? 12 : k; },
    // Umwelt beleuchtet Boden und Figuren schon, eine zweite Lichtscheibe wäre doppelt
    light(t, x, z, R, col, I, life, steady = 0) { lamp[0] = col[0]; lamp[1] = col[1] + .13 * col[0]; lamp[2] = col[2]; if (api.onLight && LK.karte) kalt(lamp); if (api.onLight) { if (steady) api.onLight(x, z, R * 1.1, lamp, Math.min(.6, I * .4), life, t - clock.value); else api.onLight(x, z, R * 1.5, lamp, Math.min(2.6, I * .42), life * 1.5, t - clock.value); return; } if (steady) { for (let i = dauer.length; i--;) if (dauer[i] < t) dauer.splice(i, 1); if (dauer.length > 1) return; dauer.push(t + life); R = Math.min(R, 9); } lights.flash(t, x, z, R, lamp, Math.min(1.25, I * .24), life, steady); if (steady || !lamps.length || I < 3) return; let b = lamps[0]; for (let i = 1; i < lamps.length; i++) if (lamps[i].t0 + lamps[i].life < b.t0 + b.life) b = lamps[i]; b.t0 = t; b.life = life; b.I = I * R * 1.1; b.l.color.setRGB(col[0], col[1], col[2]); b.l.position.set(x, heightAt(x, z) + 2.6, z); b.l.distance = R * 1.7; },
    /** Licht, das nur in diesem Bild brennt und mitfliegt */
    fluglicht(x, y, z, r, f, k) { api.onFluglicht?.(x, y, z, r, f, k); },
    /** Stehendes Eis leuchtet, solange es steht: drei Lichter im Kranz der Kristalle */
    eislicht(t, x, z, R, life, pal) { if (!LK.karte || !api.onLight) return; const f = [0, 1, 2].map(i => (pal.hot[i] + pal.mid[i]) * .5); for (let i = 0; i < 3; i++) { const w = i * 2.094 + .5; api.onLight(x + Math.cos(w) * R * .9, z + Math.sin(w) * R * .9, R * 1.2 + 2, f, 2.2, life, t - clock.value, 1.3, .12); } },
    shake(k, x, z) { if (shake && a.visible(x, z)) shake(k); }, shakeAt(delay, k, x, z) { for (let i = 0; i < quakes.length; i++) if (quakes[i].t > 1e8) { const o = quakes[i]; o.t = clock.value + delay; o.k = k; o.x = x; o.z = z; return; } },
    icon(x, y, z, size, col, alpha, cell, rot) { const D = icons.d, o = icons.alloc(0); D[o] = x; D[o + 1] = y; D[o + 2] = z; D[o + 3] = size; D[o + 4] = col[0]; D[o + 5] = col[1]; D[o + 6] = col[2]; D[o + 7] = alpha; D[o + 8] = cell; D[o + 9] = rot; },
    raceP: r => paletteForRace(r), heroPal(u) { return TABLE[u.type + '_Q'] ? (u.race === 'Human' ? PALETTES.steel : PALETTES.blood) : paletteForRace(u.race); },
    palOf(type, team, kind) {
      if (kind === 'fire' || kind === 'cannonball') return PALETTES.earth; if (!type) return PALETTES.steel; let r = palCache.get(type); if (r) return r;
      r = type === 'HU_RuneGuard' || type === 'HE_StormMage' ? PALETTES.storm : type === 'HE_Shaman' ? PALETTES.spirit : type === 'tower' ? PALETTES.steel : /FireTotem/.test(type) ? PALETTES.earth : null; if (!r) { const u = curSim?.data?.units?.[type] || curSim?.data?.heroes?.[type]; r = /^SU_/.test(type) && !u ? PALETTES.spirit : u?.Race ? paletteForRace(u.Race) : PALETTES.steel; } palCache.set(type, r); return r;
    },
    isMine: (slot, sim) => { const P = sim.players[slot]; return P && !P.ai && P.team === team(sim); }, beam: (x, z, tm, race, k) => beam(a, x, z, tm, race, k),
    addFire: (x, y, z, size = 1, sec = 1e9) => { const f = { id: fireId.n++, x, y, z, size, until: clock.value + sec }; fires.push(f); return f.id; },
  };
  proj = a.proj = new Projectiles(root, a); a.icons = icons;
  const zuschauer = sim => !sim.players.some(P => P && !P.ai);
  const team = sim => { if (localTeam >= 0) return localTeam; if (autoTeam < 0) { autoTeam = 0; for (const P of sim.players) if (P && !P.ai) { autoTeam = P.team; break; } } return autoTeam; };

  /** Beschreibung einer Fähigkeit: eigene Zeile oder Baustein nach Wirkungsart in Volksfarbe */
  function spec(hero, key, sim) {
    const id = hero + '_' + key; let r = specCache.get(id); if (r) return r; const own = TABLE[id], row = sim?.data?.abilities?.[hero]?.[key], sp = sim?.data && specOf ? specOf(sim.data, hero, key) : null, fx = sp?.fx?.find(f => KIND[f.k]) || null; let kind = fx?.k || (sp?.aim === 'passive' ? 'passive' : kindFromText(row?.Effect, key));
    const race = sim?.data?.heroes?.[hero]?.Race || '', [tele, hit] = KIND[kind] || KIND.circle, self = sp ? sp.aim === 'self' || fx?.at === 'self' : row ? !+row.Range : false;
    const text = String(row?.Effect || '') + String(row?.DisplayDE || ''), pal = own?.pal || (/mond|stern/i.test(text) ? PALETTES.moon : /frost|\beis|kält|kaelt/i.test(text) ? PALETTES.frost : /gift|seuche|fäul|faeul/i.test(text) ? PALETTES.undead : /schatten|fluch|seele/i.test(text) ? PALETTES.shadow : /feuer|brenn/i.test(text) ? PALETTES.earth : paletteForRace(race));
    r = { id, kind, pal, tele: own ? own.tele : (kind === 'passive' ? null : self && tele === TELE.circle ? TELE.self : tele), hit: own ? own.hit : (kind === 'passive' ? null : hit), zone: own?.zone || (kind === 'zone' ? (pal === PALETTES.frost ? ZONE.frost : pal === PALETTES.earth ? ZONE.burn : /unverwund|schutz/i.test(text) ? ZONE.sanctuary : ZONE.magic) : null), cell: own?.cell ?? pal.mote, style: pal.circle > 2 ? 'spikes' : null, fullR: +row?.Radius || 0,
      half: kind === 'cone' ? Math.acos(fx?.cos ?? .5) : kind === 'line' ? (fx?.width || (+row?.Radius || 3) / 2 + .6) + .3 : (+row?.Radius || 3), aura: own?.aura, laub: own?.laub || 0, self, reach: kind === 'cone' ? Math.max(+row?.Radius || 0, +row?.Range || 0) : 0 }; specCache.set(id, r); return r;
  }
  function fill(e, sim, sp) {
    c.t = clock.value; c.x = e.x; c.z = e.z; c.tx = e.tx ?? e.x; c.tz = e.tz ?? e.z; c.dx = e.dx ?? 0; c.dz = e.dz ?? 1; const l = Math.hypot(c.dx, c.dz) || 1; c.dx /= l; c.dz /= l; c.R = sp.reach || e.radius || 2; c.fullR = sp.fullR || c.R; c.L = e.length || Math.hypot(c.tx - c.x, c.tz - c.z); c.half = sp.half; c.T = e.telegraph || .25;
    c.id = e.id; c.targets = e.targets; c.points = e.points; c.pal = sp.pal; c.sim = sim; c.style = sp.style; c.cell = sp.cell; const u = sim?.units?.get(e.id); c.team = u ? u.team : e.team ?? 0; c.foe = sim ? c.team !== team(sim) : !!e.foe; if (sp.self) { c.tx = c.x; c.tz = c.z; }
  }
  function cast(e, sim) { const sp = spec(e.hero, e.key, sim); let r = series.get(e.id); if (!r) series.set(e.id, r = { key: '', n: 0, x: 0, z: 0 }); r.key = e.key; r.n = 0; r.x = e.x; r.z = e.z; if (!sp.tele || !a.visible(e.x, e.z) && !a.visible(e.tx ?? e.x, e.tz ?? e.z)) return; fill(e, sim, sp); sp.tele(a, c); }
  function effect(e, sim) { const sp = spec(e.hero, e.key, sim), r = series.get(e.id); if (!sp.hit) return; fill(e, sim, sp); c.n = r ? r.n++ : 0; c.from = r; if (!a.visible(c.x, c.z) && !a.visible(c.tx, c.tz)) return; if (sp.kind === 'multi' && !TABLE[sp.id] && c.R > c.fullR - .1) return; sp.hit(a, c); }

  function handle(e, sim) { if (!ready) return; curSim = sim; if (e.type === 'cast') cast(e, sim); else if (e.type === 'effect') effect(e, sim); else EVENTS[e.type]?.(a, e, sim); }

  // ---------- Flächen aus sim.zones ----------
  function setZone(z, zn) { c.t = clock.value; c.x = c.tx = zn.x; c.z = c.tz = zn.z; c.R = zn.radius; c.pal = z.sp.pal; c.team = zn.team; c.foe = z.foe; c.sim = curSim; c.n = 0; c.dx = zn.dx || 0; c.dz = zn.dz || 1; c.v = Math.hypot(zn.vx || 0, zn.vz || 0); }
  function updateZones(sim, dt) {
    const Z = sim.zones; if (!Z) return; for (let i = 0; i < zones.length; i++) zones[i].live = false;
    for (let i = 0; i < Z.length; i++) { const zn = Z[i]; let z = null; for (let j = 0; j < zones.length; j++) if (zones[j].id === zn.id) { z = zones[j]; break; }
      if (!z) { const k = zn.kind, cut = k.lastIndexOf('_'), sp = spec(k.slice(0, cut), k.slice(cut + 1), sim); z = { id: zn.id, sp, live: true, foe: zn.team !== team(sim), z: sp.zone || ZONE.magic }; zones.push(z); setZone(z, zn); z.z.start(a, c, Math.max(.2, zn.until - sim.time)); }
      z.live = true; if (dt > 0 && a.visible(zn.x, zn.z) && zn.until - sim.time > .35) { setZone(z, zn); z.z.run(a, c, 0, dt); } }
    for (let i = zones.length - 1; i >= 0; i--) if (!zones[i].live) { zones[i] = zones[zones.length - 1]; zones.length--; }
  }

  // ---------- Marken an Einheiten ----------
  const eachUnit = u => {
    if (!zuschauer(curSim) && hiddenFrom(u, team(curSim))) return;
    const B = u.buffs, hero = u.kind === 'hero', totem = u.kind === 'summon' && u.fixed; if (!hero && !totem && (!B || !B.length)) return; const x = u.px + (u.x - u.px) * curAlpha, z = u.pz + (u.z - u.pz) * curAlpha; if (!a.visible(x, z)) return;
    const g = heightAt(x, z), t = clock.value, r = Math.max(.72, u.radius * 1.45), top = g + (hero ? 3.3 : u.radius > 1.1 ? 3.7 : u.radius > .7 ? 3.0 : 2.35); let row = 0, forms = 0;
    if (hero) { let sp = auras.get(u.type); if (!sp) auras.set(u.type, sp = spec(u.type, 'E', curSim)); const lv = u.abilityLevel?.E; if (lv && (sp.aura ?? 9)) marks.add(0, x, z, 1.75, sp.pal.hot, .2, .35, sp.aura ?? 9, .012, .045); if (lv && sp.laub) for (let i = a.count(sp.laub, dtNow); i--;) { const w = Math.random() * 6.283, r = rnd(1.2, 2.4); m2.blatt(t, x + Math.cos(w) * r, g + rnd(.3, 2.4), z + Math.sin(w) * r, .15, -Math.sin(w) * .8, .15, Math.cos(w) * .8, 2.2); } } // Mondblende: ein paar Blätter kreisen still um die Priesterin
    if (totem) { const pal = a.palOf(u.type, u.team); if (/Fire|Feuer|Totem/.test(u.type)) { for (let i = a.count(9, dtNow); i--;) p.one(FX.flame, x + rnd(-.12, .12), g + 2.0, z + rnd(-.1, .1), pal, rnd(.5, .7), .45, rnd(.4, .6), t); for (let i = a.count(5, dtNow); i--;) p.burst(FX.ember, x, g + 2.4, z, 1, pal, 1, 0, 0, 0, 1, .2, t); } marks.add(0, x, z, 1.35, pal.hot, .8, .8, 5, .03, .045); }
    if (!B) return; const now = curSim.time;
    for (let i = 0; i < B.length; i++) { const b = B[i], k = BUFFS[b.id]; if (!k || b.until < now) continue; const left = Math.min(1, (b.until - now) * 3 + .1);
      if (k.stars) { const R = r * .5, Y = top - .3; for (let j = 0; j < 2; j++) for (let i = 0; i < 4; i++) { const a0 = t * 6 + j * 3.142 - i * .3, a1 = a0 - .3, w = .5 * (1 - i / 4); a.s.rib.streak(x + Math.cos(a1) * R, Y + Math.sin(a1 * 2) * .05, z + Math.sin(a1) * R, x + Math.cos(a0) * R, Y + Math.sin(a0 * 2) * .05, z + Math.sin(a0) * R, .1 * (.3 + w), k.pal.mid, k.pal.hot, w * left); } continue; }      // zwei kreisende Lichtbögen über dem Kopf
      if (k.form && forms < 2) { marks.add(k.form, x, z, r * (1.12 + forms * .3), b.id === 'sanctuary' ? k.pal.hot : k.pal.mid, (hero ? .6 : .3) * left, k.spin || 0, 0, 0, .055 + forms * .01); forms++; }
      if (k.fx && Math.random() < k.rate * dtNow * p.density) p.burst(k.fx, x, g + .5, z, 1, k.pal, .8, 0, 0, 0, 1, u.radius, t);
      if (k.krone && hero) m2.krone(x, top + .85, z, k.krone, left);
      if (k.blatt && Math.random() < k.blatt * dtNow) { const w = Math.random() * 6.283, v = k.blatt > 1 ? 1.5 : .2; m2.blatt(t, x + Math.cos(w) * v * .5, g + (v > 1 ? 1.2 + Math.random() : 2.6), z + Math.sin(w) * v * .5, v > 1 ? .27 : .2, -Math.sin(w) * v, v > 1 ? .3 : -.7, Math.cos(w) * v, v > 1 ? .9 : 2); }
      if (k.icon && hero) { a.icon(x - .5 + row * .5, top + .62, z, .24, k.pal.hot, left, k.icon, 0); row++; } }
  };

  const api = {
    /** true: Funken, Staub und Einschläge gewöhnlicher Treffer macht wucht/ */
    setWucht(on, teilchen = null) { a.wucht = on; a.w = p.w = teilchen; },
    /** Leuchtkraft aller Effekte (1 = alte Welt) */
    setGain(k) { gain.value = k; },
    group: root, palettes: PALETTES, teamPalettes: teamPal, abilities: TABLE, kinds: KIND,
    async load() {
      const url = n => ASSETS + n + '.webp'; await Promise.all(Object.keys(T).map(async n => { const half = q === 'low'; if (!half) { await bildIn(T[n], url(n)); if (n !== 'shapes') T[n] = kompaktIn(root, T[n]); renderer?.initTexture(T[n]); return; } const im = new Image(); im.src = url(n); await im.decode(); let src = im; if (half) { const cv = document.createElement('canvas'); cv.width = im.naturalWidth >> 1; cv.height = im.naturalHeight >> 1; cv.getContext('2d').drawImage(im, 0, 0, cv.width, cv.height); src = cv; } T[n].image = src; T[n].needsUpdate = true; if (n === 'particles') T[n] = kompaktIn(root, T[n]); renderer?.initTexture(T[n]); }));
      await m2.load(ASSETS + 'zauber.webp', q === 'low'); if (m2.bereit) m2.tex = kompaktIn(root, m2.tex);
      try { specOf = (await import('../sim/abilities.js')).abilitySpec || null; } catch { specOf = null; } api.setQuality(q); ready = true; return api;
    },
    setLocalTeam(t) { localTeam = t ?? -1; },
    setQuality(n) { if (!CAP[n]) return; q = n; m2.setQuality(n); nat.setQuality(n); d.konto.max = n === 'low' ? 140 : n === 'medium' ? 260 : 420; p.density = DENS[n]; p.front.cap = CAP[n]; p.backP.cap = CAP[n] >> 1; for (const o of [p.front, p.backP]) { o.geometry.instanceCount = o.cap; if (o.head >= o.cap) o.head = 0; o.first = o.head; o.n = 0; } },
    handle,
    /** Empfänger für Lichtblitze (Umwelt): (x, z, reichweite, farbe, stärke, dauer, verzögerung) */
    onLight: null, onFluglicht: null,
    /** Lampen entfernen, wenn die Umwelt das Zauberlicht übernimmt: sie blieben dunkel, kosteten aber in jedem Bildpunkt. Vor dem Vorwärmen rufen */
    ohneLampen() { for (const b of lamps) b.l.removeFromParent(); lamps.length = 0; },
    /** Art, Palette und Reichweite einer Fähigkeit */
    artVon: (hero, key, sim) => spec(hero, key, sim),
    update(sim, alpha = 1, time = 0, dt = 0) {
      if (!ready) return; clock.value += dt; dtNow = dt; const br = sim?.bridge; if (br && br.c !== undefined && !sim.hafen?.R.an && !sim.ochse?.R.an && !sim.nacht?.R.an) arms.value.set(br.c, br.s, 1); else arms.value.z = 0; budget = Math.min(HITS[q], budget + HITS[q] * Math.min(1, dt * 60)); camera.updateMatrixWorld(); vp.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); m = vp.elements; const t = clock.value;
      s.rib.l.begin(); marks.p.begin(); icons.begin(); m2.marke.begin(); nat.begin();
      if (sim) { curSim = sim; curAlpha = alpha; updateZones(sim, dt); sim.units.forEach(eachUnit); if (sim.sonder) { if (!nat.stand && sim.players.some(p => p && (p.sonder === 'lager' || p.sonder === 'beute'))) nat.laden(ASSETS + 'herde.webp', renderer); dauerzeichen(a, sim.sonder, sim, marks, alpha, teamPal); } nat.update(a, dt, FX, PALETTES); proj.update(sim, alpha, dt); }
      for (let i = 0; i < quakes.length; i++) if (quakes[i].t <= t) { a.shake(quakes[i].k, quakes[i].x, quakes[i].z); quakes[i].t = 1e9; }
      for (let i = fires.length - 1; i >= 0; i--) { const f = fires[i]; if (t > f.until) { fires[i] = fires[fires.length - 1]; fires.length--; continue; } if (!a.visible(f.x, f.z)) continue; const S = f.size; a.fluglicht(f.x, f.y + 1.2, f.z, 5 + 3 * S, FLAMME, (.55 + .1 * Math.sin(t * 11 + f.id * 2)) * Math.min(1.4, S)); if (dt <= 0) continue; for (let k = a.count(7, dt); k--;) p.one(FX.flame, f.x + rnd(-.22, .22) * S, f.y, f.z + rnd(-.18, .18) * S, PALETTES.earth, S * rnd(.75, 1.05), S * .7, rnd(.5, .8), t); for (let k = a.count(1.8 * S, dt); k--;) p.burst(FX.ember, f.x, f.y + S, f.z, 1, PALETTES.earth, 1, 0, 0, 0, 1, .3 * S, t); if (S > 1) for (let k = a.count(1.4, dt); k--;) p.burst(FX.blackSmoke, f.x, f.y + S * 1.6, f.z, 1, PALETTES.earth, S * .8, 0, 0, 0, 1, .2, t); }
      for (let i = 0; i < lamps.length; i++) { const b = lamps[i], k = (t - b.t0) / b.life; b.l.intensity = k < 0 || k >= 1 ? 0 : b.I * Math.pow(1 - k, 1.8); }
      for (let i = 0; i < pools.length; i++) pools[i].flush(); s.rib.l.flush(); marks.p.flush(); icons.flush();
    },
    addFire: a.addFire, removeFire(id) { const i = fires.findIndex(f => f.id === id); if (i >= 0) fires.splice(i, 1); },
    /** Wirkung von Hand: kind = Schlüssel aus KIND oder Fähigkeits-id */
    play(kind, x, z, o = {}) { const own = TABLE[kind]; c.t = clock.value; c.x = o.x ?? x; c.z = o.z ?? z; c.tx = x; c.tz = z; c.dx = o.dx ?? 0; c.dz = o.dz ?? 1; c.R = o.radius || 4; c.fullR = 99; c.L = o.length || 8; c.half = o.half || 1.05; c.T = .3; c.foe = false; c.team = o.team || 0; c.targets = o.targets || null; c.points = o.points || null; c.pal = PALETTES[o.palette] || own?.pal || paletteForRace(o.race); c.style = c.pal.circle > 2 ? 'spikes' : null; c.sim = curSim; c.n = o.n || 0; c.from = null; c.cell = own?.cell ?? c.pal.mote; if (o.telegraph) { c.T = o.telegraph; (own?.tele || KIND[kind]?.[0])?.(a, c); } else (own?.hit || KIND[kind]?.[1])?.(a, c); },
    beam: (x, z, tm, race) => beam(a, x, z, tm, race, 1),
    reset() { for (const o of pools) o.clear(); m2.leer(); nat.leer(); proj.wuerfe.length = proj.steht.length = 0; d.konto.leer(); dauer.length = 0; for (const o of quakes) o.t = 1e9; fires.length = 0; zones.length = 0; series.clear(); specCache.clear(); auras.clear(); palCache.clear(); autoTeam = -1; for (const b of lamps) b.l.intensity = 0; },
    get stats() { let n = 0; root.children.forEach(o => { if (o.isMesh && o.visible) n++; }); return { drawCalls: n, pools: root.children.length }; },
    api: a, dispose() { root.removeFromParent(); for (const o of [...pools, s.rib.l, marks.p, icons, ...proj.pools]) o.dispose(); for (const k in T) T[k].dispose(); },
  };
  return api;
}
