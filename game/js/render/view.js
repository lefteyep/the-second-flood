// Ansicht: hält Renderer, Licht, Kamera, Bildnachbearbeitung und verdrahtet Welt, Gebäude, Einheiten, Effekte und Einblendungen.
// Zusätzlich zum Vertrag:
//   view.portrait(name, canvas|size, {team})      -> Promise<canvas>  Heldenbüste, durchsichtiger Rand nicht nötig (dunkler Hintergrund)
//   view.menuScene({race, hero, team, offset})    -> Promise          Held auf Steinsockel; view.frame(0, dt) zeichnet ihn. offset -0.3..0.3 schiebt ihn zur Seite. menuScene(null) beendet.
//   view.bars = 'damaged' | 'always' | 'off'      Lebensbalken der Soldaten
//   view.bridgeAngle, view.muzzle(id, vec3), view.shake(a), view.depthTexture
import { BUEHNENWAHL } from './figurenlicht.js';
import { SANFTWAHL } from './bild/sanft.js';
import { DAZU } from './ersatz.js';
import { T } from '../texte/index.js';
import * as THREE from 'three';
import { filmAt, introPath, endPath, flutFahrt } from './film.js';
import { MAP, heightAt, barracksPos, OBSTACLES, onArm, TEAM_COLORS } from '../shared/map.js';
import { createLighting, createEnvironment } from './lighting.js';
import { createPost, QUALITY } from './post.js';
import { gepackt, kompaktMit, speicher } from './kompakt.js';
import { createCrowd } from './crowd.js';
import { createGround, createHud, SHAPE, barColor } from './overlay.js';
import { TEAM_GLOW, applyLight } from './materials.js';
import { waerme, fertig } from './vorwaermen.js';
import { uebersetzt, vorgezeichnet, flaeche } from './shader.js';
import { hiddenFrom } from '../ui/sicht.js';
import { imStrom } from '../sim/hafen.js';

const clamp = (v, a, b) => v < a ? a : v > b ? b : v, D2R = Math.PI / 180;
const NEUTRAL = new THREE.Color(.95, .88, .70), GOOD = new THREE.Color(.16, 1, .22), BAD = new THREE.Color(1, .07, .03), CASTC = new THREE.Color(.35, .75, 1), BLACK = new THREE.Color(0, 0, 0);
const optional = async (path, load) => { try { return await load(); } catch (e) { console.error('Baustein fehlt: ' + path + ' (' + e.message + ')'); return null; } };
const csv = t => { const [h, ...r] = t.trim().split(/\r?\n/).map(l => l.split(',')); return r.map(v => Object.fromEntries(h.map((k, i) => [k, v[i]]))); };

export async function createView(canvas, { quality = 'high', standins = false } = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance' });
  kompaktMit(renderer); renderer.toneMapping = THREE.NoToneMapping; renderer.info.autoReset = false; renderer.setClearColor(0x0a0d12, 1);
  const scene = new THREE.Scene(); scene.matrixWorldAutoUpdate = true;
  const camera = new THREE.PerspectiveCamera(38, 16 / 9, 1, 260);
  let light = null, arena = null;      // arena = neue Welt samt Licht und Bildnachbearbeitung; light nur im Ersatzfall
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false;
  const post = createPost(renderer, { quality }), crowd = createCrowd({ scene, renderer, camera, heightAt, quality }), ground = createGround({ scene }), hud = createHud(); crowd.stoff = m => umwelt?.stoff(m, 'figur');
  let world = null, buildings = null, vfx = null, umwelt = null, wucht = null, flut = null, sim = null, localSlot = 0, W = 1, H = 1, dpr = 1, time = 0, mode = 'match', menu = null, abilities = null, abilitySpec = null, q = quality;
  const base = new URL('../../', import.meta.url), text = p => fetch(new URL(p, base)).then(r => { if (!r.ok) throw new Error(p); return r.text(); });

  // ---------- Kamera ----------
  const cam = { x: 0, z: 0, height: 13.5, tx: 0, tz: 0, th: 13.5, trauma: 0, kx: 0, kz: 0, kvx: 0, kvz: 0, min: 8, max: 48, pitch: 50, flat: 0, bounds: { x0: -72, x1: 72, z0: -72, z1: 76 },
    focus(x, z, instant) { cam.tx = x; cam.tz = z; limit(); if (instant) { cam.x = cam.tx; cam.z = cam.tz; place(0); } },
    pan(dx, dz) { cam.tx += dx; cam.tz += dz; limit(); },
    /** delta in Radrasten, + = weiter weg */
    zoom(delta) { cam.th = clamp(cam.th * Math.exp(delta * .09), cam.min, cam.max); },
    /** Blickpunkt am Boden und Abstand für Licht, Schatten und Teilchen */
    at() { return film ? { x: shot.x, z: shot.z, d: Math.max(cam.min, shot.d) } : { x: cam.x, z: cam.z, d: cam.height }; },
    /** Stoß in Richtung dx,dz (m), federt zurück */
    kick(dx, dz, k) { cam.kvx += dx * k * 16; cam.kvz += dz * k * 16; },
    shake(a) { cam.trauma = Math.min(1, cam.trauma + a); } };
  let film = null; const shot = { x: 0, z: 0, d: 12, p: 50, w: 0, h: 0 }; camera.rotation.order = 'YXZ';
  const pitchAt = d => { const near = 1 - clamp((d - cam.min) / 13, 0, 1); return cam.pitch - near * near * cam.flat; };
  function limit() { const b = cam.bounds; cam.tx = clamp(cam.tx, b.x0, b.x1); cam.tz = clamp(cam.tz, b.z0, b.z1); }
  function place(dt) {
    const k = dt ? 1 - Math.exp(-dt * 13) : 1, kz = dt ? 1 - Math.exp(-dt * 8) : 1;
    cam.x += (cam.tx - cam.x) * k; cam.z += (cam.tz - cam.z) * k; cam.height += (cam.th - cam.height) * kz;
    let p = pitchAt(cam.height), w = 0, x = cam.x, z = cam.z, d = cam.height, up = heightAt(x, z) * .8;
    if (film) { film.t += dt; if (film.bild) film.bild(shot); else filmAt(film.path, film.t, shot); ({ x, z, d, p, w } = shot); w *= D2R; up = heightAt(x, z) * .8 + shot.h; if (film?.path && film.t >= film.path.at(-1).t) { const f = film; film = null; weit(false); f.done?.(); } }
    const fov = film && shot.f || 38; if (camera.fov !== fov) { camera.fov = fov; camera.updateProjectionMatrix(); }   // Szenen dürfen eine andere Brennweite nehmen
    const pitch = p * D2R, flat = Math.cos(pitch) * d; camera.position.set(x + Math.sin(w) * flat, up + Math.sin(pitch) * d, z + Math.cos(w) * flat); camera.rotation.set(-pitch, w, 0);
    if (dt && (cam.kx || cam.kz || cam.kvx || cam.kvz)) { for (let t = Math.min(dt, .1); t > 0; t -= .008) { const h = Math.min(t, .008), q = Math.exp(-15 * h); cam.kvx = (cam.kvx - cam.kx * 260 * h) * q; cam.kvz = (cam.kvz - cam.kz * 260 * h) * q; cam.kx += cam.kvx * h; cam.kz += cam.kvz * h; } if (Math.abs(cam.kx) + Math.abs(cam.kz) + Math.abs(cam.kvx) + Math.abs(cam.kvz) < .004) cam.kx = cam.kz = cam.kvx = cam.kvz = 0; camera.position.x += cam.kx; camera.position.z += cam.kz; }
    if (cam.trauma > 0) { cam.trauma = Math.max(0, cam.trauma - dt * 1.5); const s = cam.trauma * cam.trauma, t = time * 34; camera.position.x += Math.sin(t * 1.13) * s * .55; camera.position.y += Math.sin(t * 1.71 + 1) * s * .4; camera.rotation.z = Math.sin(t * .97 + 2) * s * .012; }
    arena?.ochse?.kippe(camera, x, up, z);
    camera.updateMatrixWorld(); camera.updateMatrixWorld(true);
    VP.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
  }
  const VP = new THREE.Matrix4(), tmp = { x: 0, y: 0, visible: false }, ro = new THREE.Vector3(), rd = new THREE.Vector3(), v = new THREE.Vector3();
  /** Weltpunkt -> Gerätepixel */
  function proj(x, y, z, out) { const e = VP.elements, w = e[3] * x + e[7] * y + e[11] * z + e[15], iw = 1 / w; out.x = (e[0] * x + e[4] * y + e[8] * z + e[12]) * iw * .5 * W + W * .5; out.y = H * .5 - (e[1] * x + e[5] * y + e[9] * z + e[13]) * iw * .5 * H; out.visible = w > 0 && out.x > -80 && out.x < W + 80 && out.y > -80 && out.y < H + 80; return out; }
  function ray(px, py) { rd.set(px * dpr / W * 2 - 1, 1 - py * dpr / H * 2, .5).unproject(camera).sub(camera.position).normalize(); ro.copy(camera.position); }
  function groundHit() { let h = 1.2; for (let i = 0; i < 7; i++) { const t = (h - ro.y) / Math.min(rd.y, -.02); v.copy(ro).addScaledVector(rd, t); h = heightAt(v.x, v.z); } return v; }

  // ---------- Auswahl und Vorschau ----------
  const selected = new Set(); let hoverId = null, aim = null; const orders = Array.from({ length: 12 }, () => ({ t: 9, x: 0, z: 0, kind: 'move' })); let oi = 0;
  const ORDER = { move: GOOD, attack: BAD, cast: CASTC };

  const view = {
    renderer, scene, camera, cam, crowd, post, THREE, bars: 'damaged', kontakt: true, sanft: SANFTWAHL, auftrittlicht: BUEHNENWAHL, bridgeAngle: 0, hud, ground,
    stats: { fps: 60, cpu: 0, calls: 0, tris: 0, scale: 1, units: 0, drawn: 0 },
    get depthTexture() { return post.target?.depthTexture; }, get world() { return world; }, get light() { return light; }, get arena() { return arena; }, get buildings() { return buildings; }, get vfx() { return vfx; }, get umwelt() { return umwelt; }, get wucht() { return wucht; }, get flut() { return flut; },
    /** races/heroes aus den CSV; ohne Angabe alles. */
    async load({ races = null, heroes = null, corners = null, karte = '', warmlauf = true, mitFlut = false, onProgress = () => {} } = {}) {
      const [u, h, a] = await Promise.all([text('data/units.csv'), text('data/heroes.csv'), text('data/abilities.csv')]);
      abilities ||= csv(a); abilitySpec ||= (await optional('../sim/abilities.js', () => import('../sim/abilities.js')))?.abilitySpec;
      const names = [...csv(u).filter(r => !races || races.includes(r.Race)).map(r => r.Name), ...csv(h).filter(r => heroes ? heroes.includes(r.Name) : !races || races.includes(r.Race)).map(r => r.Name)];
      for (const n of [...names]) names.push(...(DAZU[n] || []));
      const spaeter = csv(u).filter(r => +r.Tier >= 2).sort((a, b) => a.Tier - b.Tier).flatMap(r => [r.Name, ...(DAZU[r.Name] || [])]);      // ab Kasernenstufe 2, frühestens nach zwei Minuten
      spaetHelden = csv(h).filter(r => (!races || races.includes(r.Race)) && !names.includes(r.Name)).flatMap(r => [r.Name, ...(DAZU[r.Name] || [])]);      // zweite Helden: ihre Shader entstehen schon beim Laden
      const part = [0, 0, 0], tell = l => onProgress(Math.min(1, part[0] * .45 + part[1] * .2 + part[2] * .35), l);
      if (!menu) crowd.behalte(names.filter(n => !spaeter.includes(n))); const jobs = [];
      const want = corners || ['Human', 'Human', 'Human', 'Human'], key = want.join() + '|' + [...new Set([...want, ...(races || [])])].sort().join() + (karte ? '|' + karte : ''); let boden = null;
      if (!standins && (arena ? arena.key !== key : !world)) jobs.push(boden = (async () => {
        try { const m = await import('./arena/index.js'); buildings?.setArena?.(null); arena?.dispose(); arena = null; arena = await m.createArena({ renderer, scene, quality: q, corners: want, races: races || [], karte, teamColors: TEAM_COLORS, onProgress: f => { part[0] = f; tell(T('Arena')); } }); crowd.setEnv(arena.env, arena.hafen ? .85 : .5); ground.gain = .5; W = 0; }
        catch (e) { console.error('Arena: ', e); arena = null; await oldWorld(); } part[0] = 1; tell(T('Arena'));
      })()); else if (!arena && !world) jobs.push(oldWorld()); else part[0] = 1;
      async function oldWorld() {
        light ||= createLighting({ renderer, scene, quality: q });
        const m = standins ? null : await optional('./world.js', () => import('./world.js'));
        try { if (m) { world = m.createWorld({ renderer, scene, quality: q, camera, applyLight }); if (world.group && !world.group.parent) scene.add(world.group); await world.load?.(f => { part[0] = f || 0; tell(T('Arena')); }); } } catch (e) { console.error('Welt: ', e); world?.group?.removeFromParent(); world = null; }
        world ||= standinWorld(scene); part[0] = 1; tell(T('Arena'));
      }
      if (!buildings) jobs.push((async () => {
        const m = standins ? null : await optional('./buildings.js', () => import('./buildings.js'));
        try { if (m) { buildings = m.createBuildings({ renderer, scene, quality: q, camera, applyLight }); if (buildings.group && !buildings.group.parent) scene.add(buildings.group); await boden; buildings.setArena?.(arena); await buildings.load?.({ races, onProgress: f => { part[1] = f || 0; tell(T('Kasernen')); } }); } } catch (e) { console.error('Gebäude: ', e); buildings?.group?.removeFromParent(); buildings = null; }
        buildings ||= standinBuildings(scene); part[1] = 1; tell(T('Kasernen'));
      })());
      else { jobs.push((async () => { await boden; buildings.setArena?.(arena); await buildings.load?.({ races, onProgress() {} }); })().catch(e => console.error(e))); part[1] = 1; }
      if (!vfx) jobs.push((async () => { const m = standins ? null : await optional('./vfx.js', () => import('./vfx.js')); try { if (m) { vfx = m.createVfx({ renderer, scene, camera, quality: q, shake: cam.shake, muzzle: crowd.muzzle, crowd, heightAt }); await vfx.load?.(); } } catch (e) { console.error('Effekte: ', e); vfx = null; } })());
      jobs.push(crowd.load(names, (f, n) => { part[2] = f; tell(T('Truppen')); }, spaeter));
      await Promise.all(jobs); if (!wucht && !standins) { const m = await optional('./wucht/wucht.js', () => import('./wucht/wucht.js')); try { if (m) { const w = m.createWucht({ scene, camera, crowd, cam, vfx, quality: q }); await w.load(); wucht = w; vfx?.setWucht?.(true, w.teilchen); } } catch (e) { console.error('Wucht: ', e); } }
      if (arena) { if (buildings?.group) arena.light(buildings.group, 1); vfx?.setGain?.(.45); await umgebung(want); }
      if (wucht && umwelt && !umwelt.extern) { umwelt.extern = true; wucht.on(s => umwelt.stoss(s)); }
      if (arena && !flut && mitFlut) try { flut = await (await import('./flut/index.js')).createFlutbild({ renderer, scene, quality: q, stil: arena.flutstil, bauten: () => buildings?.alleBauen(sim, time) }); } catch (e) { console.error('Flut: ', e); flut = null; }
      if (arena) { ruhen(arena.raw); for (const k of ['ochse', 'amboss', 'hafen', 'hirsch', 'glocke', 'kiefer', 'falke', 'falke-dreh']) { arena[k]?.gruppe?.traverse(o => { o.matrixAutoUpdate = true; }); arena[k]?.ferne?.traverse(o => { o.matrixAutoUpdate = true; }); }; } if (warmlauf || !arena) { await gepackt(); if (warmlauf) warm(); } onProgress(1, T('Bereit'));
    },
    /** nach load, noch hinter dem Ladebildschirm: baut die Partie auf und zeichnet jedes Netz einmal, damit im Spiel nichts zum ersten Mal übersetzt oder hochgeladen wird. false = abgebrochen */
    async vorwaermen(s, slot, { onProgress = () => {}, weiter = () => true } = {}) {
      view.setMatch(s, slot); if (!arena) { warm(); aufgebaut = s; return true; }
      view.resize(); place(0); arena.setSize(320, 180, camera.fov);
      try {
        crowd.fassungen([...crowd.rest, ...spaetHelden]); if (umwelt) await vorgezeichnet(renderer, () => umwelt.vorwaermen(), { weiter }); await flut?.vorwaermen(weiter); hud.begin(W, H, dpr); for (const p of s.players || []) if (p) hud.hero(-999, -999, 9, { hp: 1, maxHp: 1, mana: 0, maxMana: 1, level: 1 }, 1, barColor[p.team], p.name, false); await vorgezeichnet(renderer, () => hud.draw(renderer), { weiter });
        const D = arena.raw.BILD.durchgaenge, durch = Promise.all([false, true].map(schirm => uebersetzt(renderer, D.filter(d => d[1] === schirm).map(d => flaeche(d[0])), { schirm, weiter })));      // die Nachbearbeitung liegt in keiner Szene, waerme() findet sie nicht
        await waerme({ renderer, scene, camera, zeichne: () => arena.render(camera, 0, cam.at()), schon: warmes, weiter, fortschritt: onProgress, vorher: async () => { await durch; await arena.raw.werferVorab?.(); } }); crowd.vorab(); crowd.fassungenFertig(); flut?.ruhen();
      } catch (e) { console.warn('Vorwärmen: ', e); } finally { sizes(); }
      if (!weiter()) return false; try { arena.render(camera, 0, cam.at()); } catch (e) { console.warn('Vorwärmen, erstes Bild:', e); } await fertig(renderer); aufgebaut = s; return weiter();
    },
    setMatch(s, slot) {
      if (s && s === aufgebaut) { aufgebaut = null; return; } aufgebaut = null;   // steht schon seit dem Vorwärmen
      sim = s; localSlot = slot ?? 0; mode = 'match'; film = null; sizes(); crowd.clear(); selected.clear(); hoverId = null; aim = null; lastTick = -1; vfx?.reset?.(); flut?.reset(); arena?.flut?.(0, 0, 0, false); crowd.flut = null; ganz = 0; wucht?.reset(); wucht?.setLocal(slot ?? 0); umwelt?.reset(); vfx?.setLocalTeam?.((slot ?? 0) / 3 | 0); buildings?.setMatch?.(s, localSlot); if (buildings?.group) umwelt?.stoffe(buildings.group, 'bau'); world?.setMatch?.(s, localSlot); arena?.setMatch();
      const pl = s?.players?.[localSlot], t = pl ? pl.team : localSlot / 3 | 0, b = barracksPos(t, localSlot % 3); cam.focus(b.x * .88, b.z * .88 + 3, true);
      const sicht = pl && !pl.ai ? pl.team : -1; crowd.verborgen = sicht < 0 ? null : u => hiddenFrom(u, sicht); if (arena?.hirsch) arena.hirsch.team = sicht; // Zuschauer sehen alles
    },
    frame(alpha = 1, dt = 1 / 60, events = []) {
      const t0 = performance.now(); const rdt = lastFrame ? t0 - lastFrame : 16; lastFrame = t0;
      view.resize(); dt = Math.min(dt, .1); time += dt; renderer.info.reset();
      if (mode === 'menu' && menu) { menu.update(dt, time); renderer.shadowMap.needsUpdate = true; view.stats.cpu = performance.now() - t0; post.render(menu.scene, menu.camera); view.stats.calls = renderer.info.render.calls; return; }
      place(dt); crowd.film = !!film; flutbild(alpha, dt);      // in Kamerafilmen leuchtet kein Held durch Mauern
      wucht?.events(events, sim); for (let i = 0; i < events.length; i++) react(events[i]);
      const turn = bridge(alpha);
      const spielt = view.buehne || sim; crowd.fein.hoechst = arena?.hoechst || 0; crowd.update(spielt, alpha, dt, camera, arena ? arena.height : post.height, turn);
      if (sim) { arena?.update(sim, view.bridgeAngle, dt); world?.update?.(sim, time, dt, alpha); buildings?.update?.(sim, time, dt, alpha); vfx?.update?.(spielt, alpha, time, dt); wucht?.update(sim, dt); }
      umwelt?.update(dt, cam.at(), spielt, alpha);
      decorate(alpha, dt); light?.fit(camera);
      const cpu = performance.now() - t0; view.stats.cpu += (cpu - view.stats.cpu) * .1; view.stats.cpuLast = cpu;
      view.vorBild?.(); if (arena) arena.render(camera, dt, film?.flut && flut?.weit ? { ...cam.at(), d: Math.max(46, shot.d) } : cam.at()); else post.render(scene, camera); if (!film && !(ganz && ganz < 2)) hud.draw(renderer);
      const total = performance.now() - t0; view.stats.submit = total - cpu; const p = arena || post; if (dt > 0) p.adapt(rdt, total);
      const s = view.stats; s.fps += (1000 / Math.max(rdt, 1) - s.fps) * .05; s.calls = renderer.info.render.calls; s.tris = renderer.info.render.triangles; s.scale = p.scale; s.gpu = p.gpu || 0; s.bilder = speicher; s.units = crowd.stats.units; s.drawn = crowd.stats.drawn0 + crowd.stats.drawn1;
    },
    /** Bildschirmpunkt (CSS-Pixel relativ zur Leinwand) -> Welt */
    pick(px, py) {
      ray(px, py); let best = null, bs = 1e9;
      const f = r => { if (!r.u || r.weg >= 1) return; // Abstand Sichtstrahl <-> senkrechte Kapsel
        const hgt = r.t.height * r.scale, rad = Math.max(r.u.radius * 1.25, .55), wx = ro.x - r.x, wy = ro.y - r.y, wz = ro.z - r.z, b = rd.y, d = rd.x * wx + rd.y * wy + rd.z * wz, D = 1 - b * b;
        let sc = D > 1e-6 ? (wy - b * d) / D : wy; sc = clamp(sc, rad * .5, hgt - rad * .4); const t = b * sc - d, ex = wx + rd.x * t, ey = wy + rd.y * t - sc, ez = wz + rd.z * t, dist = Math.sqrt(ex * ex + ey * ey + ez * ez);
        if (dist < rad) { const s = dist / rad + t * .02 - (r.kind === 'hero' ? .5 : 0); if (s < bs) { bs = s; best = r.id; } } };
      crowd.recs.forEach(f);
      let bid = null; if (best === null && sim) for (const b of sim.barracks) { if (!b.alive) continue; const by = heightAt(b.x, b.z), tier = b.tier >= 4 ? 10 : b.tier >= 2 ? 7.5 : 5.5; // Zylinder
        for (let h = 0; h <= tier; h += 1.5) { const t = (by + h - ro.y) / rd.y, x = ro.x + rd.x * t - b.x, z = ro.z + rd.z * t - b.z, R = MAP.barracksRadius * (h > 5 ? .6 : .95); if (x * x + z * z < R * R) { bid = b.id; break; } } if (bid !== null) break; }
      const p = groundHit(); return { x: p.x, z: p.z, unitId: best, barracksId: bid };
    },
    unitsInRect(x0, y0, x1, y1) {
      if (x0 > x1) [x0, x1] = [x1, x0]; if (y0 > y1) [y0, y1] = [y1, y0]; const out = []; x0 *= dpr; x1 *= dpr; y0 *= dpr; y1 *= dpr;
      crowd.recs.forEach(r => { proj(r.x, r.y + r.t.height * .45, r.z, tmp); if (tmp.x >= x0 && tmp.x <= x1 && tmp.y >= y0 && tmp.y <= y1) out.push(r.id); }); return out;
    },
    setSelection(ids) { selected.clear(); for (const i of ids || []) selected.add(i); }, setHover(id) { hoverId = id; },
    orderMarker(x, z, kind = 'move') { const o = orders[oi++ % orders.length]; o.t = 0; o.x = x; o.z = z; o.kind = kind; },
    aim(a) { aim = a; },
    /** Kamerafahrten. kind: 'intro' (Held, dann Spielkamera) oder 'end' (umkreist den Punkt); null bricht ab */
    film(kind, at, done) {
      const end = { x: cam.tx, z: cam.tz, d: cam.th, p: pitchAt(cam.th) }, from = film ? { ...shot } : { x: cam.x, z: cam.z, d: cam.height, p: pitchAt(cam.height) };
      shot.f = 0; film = !kind ? null : typeof kind === 'function' ? { t: 0, bild: kind } : kind === 'flut' ? { t: 0, done, flut: 1, path: flutFahrt(end, 42.4) } : { t: 0, done, path: kind === 'intro' ? auftakt(introPath(at, end)) : endPath(at, from) }; if (!film) weit(false); place(0);
    },
    /** Heimatkarten: der Anfang der Kamerafahrt über ihr Wahrzeichen, { weg, plus } oder null. Die Sicht reicht bis zum Ende der Fahrt weiter */
    auftakt() { const A = (arena?.hirsch || arena?.ochse || arena?.glocke || arena?.kiefer || arena?.falke)?.auftakt?.(); if (A) weit(true); return A || null; },
    get filming() { return !!film; },
    get flutfilm() { return !!film?.flut; },
    /** Szenen (szenen/regie.js): statt der Simulation zeigt das Bild diese Bühne, null = die Simulation */
    buehne: null, vorBild: null,   // vorBild: letzter Handgriff vor dem Zeichnen (Licht der Szenen)
    /** Sieg: alle Mulden leuchten, das Licht wechselt zur Stunde des Siegers */
    triumph(team) { arena?.triumph?.(team); },
    muzzle: (id, out) => crowd.muzzle(id, out), shake: a => cam.shake(a),
    project(x, y, z) { const o = proj(x, y, z, { x: 0, y: 0, visible: false }); o.x /= dpr; o.y /= dpr; return o; },
    setQuality(n) { if (!QUALITY[n]) return; q = n; post.setQuality(n); light?.setQuality(n); arena?.setQuality(n); crowd.setQuality(n); world?.setQuality?.(n); buildings?.setQuality?.(n); vfx?.setQuality?.(n); umwelt?.setQuality(n); wucht?.setQuality(n); flut?.setQuality(n); W = 0; view.resize(); },
    get quality() { return q; },
    resize() {
      const cw = canvas.clientWidth || canvas.width, ch = canvas.clientHeight || canvas.height, d = Math.min(globalThis.devicePixelRatio || 1, QUALITY[q].maxDpr), w = Math.max(1, Math.round(cw * d)), h = Math.max(1, Math.round(ch * d));
      if (w === W && h === H) return; W = w; H = h; dpr = w / cw; renderer.setPixelRatio(1); renderer.setSize(w, h, false); sizes(); camera.aspect = w / h; camera.updateProjectionMatrix(); if (menu) menu.resize(w / h);
    },
    async menuScene(o) {
      if (!o) { mode = 'match'; sizes(); menu?.dispose(); menu = null; return null; }
      const ticket = ++menuTicket; const m = await createMenuScene(renderer, crowd, o); if (ticket !== menuTicket) { m.dispose(); return null; }
      menu?.dispose(); menu = m; mode = 'menu'; sizes(); view.resize(); m.resize(W / H); return m;
    },
    portrait: (name, target = 256, opt = {}) => (portraitQueue = portraitQueue.catch(() => {}).then(() => renderPortrait(renderer, crowd, name, target, opt))),
    dispose() { menu?.dispose(); post.dispose(); renderer.dispose(); },
  };
  /** Arena reagiert auf Kampf und Zauber (umwelt/); fehlt der Baustein, läuft das Spiel ohne */
  let umweltFuer = null;
  async function umgebung(ecken) {
    try {
      umwelt ||= (await import('./umwelt/index.js')).createUmwelt({ renderer, scene, quality: q }); if (umweltFuer !== arena) { umweltFuer = arena; umwelt.arena(arena, ecken); }
      if (buildings?.group) umwelt.stoffe(buildings.group, 'bau'); for (const t of crowd.types.values()) umwelt.stoff(t.material, 'figur'); if (vfx) { vfx.onLight = umwelt.licht; vfx.onFluglicht = umwelt.fluglicht; vfx.ohneLampen?.(); }
    } catch (e) { console.error('Umwelt: ', e); umwelt = null; if (vfx) vfx.onLight = vfx.onFluglicht = null; }
  }
  let aufgebaut = null, spaetHelden = []; const warmes = new WeakSet();
  // ---------- Die zweite Flut ----------
  let ganz = 0;                                             // Sekunden, seit die Welle die Kamera genommen hat; 0 = noch nicht
  function auftakt(weg) { const A = view.auftakt(); return !A ? weg : [...A.weg, ...weg.slice(A.ab).map(q => ({ ...q, t: q.t + A.plus }))]; }
  function weit(an) { const f = an || arena?.ochse ? 950 : 260; if (camera.far !== f) { camera.far = f; camera.updateProjectionMatrix(); } }
  function flutbild(alpha, dt) {
    if (!flut) return; const F = sim?.flut, s = F && F.t0 >= 0 ? sim.time - .05 * (1 - alpha) - F.t0 : -1; if (s < 0 || s > 100) { if (crowd.flut) { crowd.flut = null; arena.flut(0, 0, 0, false); flut.update(-1, 0); } return; }
    if (film?.flut && !film.gestellt) { film.gestellt = 1; film.t = Math.max(film.t, s - flut.ZEIT.stille); weit(true); place(0); }
    const front = flut.frontZ(s); if (!ganz && front > -90 && camera.position.y < 9 && camera.position.z - front < 5) ganz = 1e-3; else if (ganz) ganz += dt;
    const nah = front > -200 && front < 120 ? clamp(1 - Math.abs(camera.position.z - front) / 150, 0, 1) : 0; if (nah > 0) cam.trauma = Math.max(cam.trauma, .10 + .42 * nah * nah);
    arena.messen(); flut.update(s, dt, ganz, camera, cam.at()); arena.flut(flut.licht, flut.nass, dt, s > flut.ZEIT.kante + 6 && s < flut.ZEIT.ende + 1, flut.blitz, flut.front); flut.sonne(arena.raw.sun); crowd.flut = flut;
  }
  let lastFrame = 0, menuTicket = 0, portraitQueue = Promise.resolve();

  /** Feste Teile der Arena rechnen ihre Lage nicht mehr in jedem Bild neu. Beweglich bleiben Lichter und das Ziel der Sonne; die Drehscheibe meldet sich in arena/index.js selbst */
  function ruhen(a) { a.welt.traverse(o => { if (o.isLight || o === a.sun.target || !o.matrixAutoUpdate) return; o.updateMatrix(); o.matrixAutoUpdate = false; }); }

  /** Menü und Partie brauchen nie gleichzeitig große Bildpuffer */
  function sizes() { const m = mode === 'menu' || !arena; post.setSize(m ? W : 16, m ? H : 16); arena?.setSize(m ? 16 : W, m ? 16 : H, camera.fov); }

  // ---------- Brücke: Winkel zwischen zwei Sim-Schritten ----------
  let lastTick = -1, a0 = 0, a1 = 0;
  function bridge(alpha) { const b = sim?.bridge; if (!b) return 0; if (sim.tickCount !== lastTick) { a0 = lastTick < 0 ? b.angle : a1; a1 = b.angle; lastTick = sim.tickCount; } let d = a1 - a0; if (Math.abs(d) > .5) d = 0; const n = a0 + d * alpha, turn = n - view.bridgeAngle; view.bridgeAngle = n; return Math.abs(turn) > .5 ? 0 : turn; }

  // ---------- Ereignisse ----------
  function near(x, z) { const dx = x - cam.x, dz = z - cam.z; return Math.max(0, 1 - Math.sqrt(dx * dx + dz * dz) / 34); }
  function react(e) {
    const r = e.target !== undefined ? crowd.get(e.target) : null;
    if (e.type === 'gold') { if (e.slot === localSlot && e.x !== undefined && e.amount >= 5 && e.reason !== 'income') hud.float(hud.FLOAT.GOLD, e.amount, e.x, heightAt(e.x, e.z) + 2, e.z); }
    else if (e.type === 'hit' && e.crit && r && !(r.weg >= 1)) hud.float(hud.FLOAT.CRIT, e.dmg, r.x, r.y + r.t.height + .3, r.z);
    else if (e.type === 'heal' && r && r.kind === 'hero' && !(r.weg >= 1) && e.amount >= 15) hud.float(hud.FLOAT.HEAL, e.amount, r.x, r.y + r.t.height + .3, r.z);
    else if (e.type === 'effect' && e.key === 'R') cam.shake(.42 * near(e.x, e.z)); else if (e.type === 'barracksDown') cam.shake(.35 + .6 * near(e.x, e.z)); else if (e.type === 'strom' && e.state === 'bruch') cam.shake(.45); else if (e.type === 'glocke' && e.state === 'blick') cam.shake(.25 + .3 * near(0, 0)); else if (e.type === 'kiefer' && e.state !== 'auf') cam.shake(e.state === 'zu' ? .35 + .6 * near(0, 0) : .2); else if (e.type === 'schwinge' && e.state !== 'rasseln') cam.shake(e.state === 'ruf' ? .18 : .3 + .35 * Math.max(near(28, 0), near(-28, 0))); else if (e.type === 'ochse' && e.state !== 'steht') cam.shake(e.state === 'kippt' ? .55 : .3); else if (e.type === 'hammer' && e.state === 'schlag') cam.shake(.3 + .7 * near(0, 0));
    if (e.type === 'teamOut') arena?.teamOut(e.team); crowd.handle(e); vfx?.handle?.(e, sim); umwelt?.ereignis(e, sim, vfx); buildings?.handle?.(e, sim); world?.handle?.(e, sim);
  }

  // ---------- Ringe, Balken ----------
  const vis = { x: 0, y: 0, visible: false };
  let ppm = 30, dtNow = 0, plates = 0; const plate = new Float32Array(48);
  function decorate(alpha, dt) {
    dtNow = dt; plates = 0; ground.begin(time); hud.begin(W, H, dpr); ppm = H / (2 * cam.height * Math.tan(19 * D2R));
    crowd.recs.forEach(blob); for (const c of crowd.corpses) if (c.vis && c.dead < .8 && !c.drop) ground.add(SHAPE.BLOB, c.x, c.z, c.t.height * .42, BLACK, 1 - c.dead / .8), tritt(c, 1 - c.dead / .8, 0);
    if (!film) crowd.recs.forEach(rings); crowd.recs.forEach(bar); crowd.recs.forEach(heroBar);
    if (sim) for (const b of sim.barracks) { if (!b.alive || b.hp >= b.maxHp && hoverId !== b.id && !selected.has(b.id)) continue; const top = buildings?.top?.(b.id) || (b.tier >= 4 ? 12.5 : b.tier >= 2 ? 9.5 : 6.5);
      proj(b.x, top > heightAt(b.x, b.z) + 3 ? top : top + 2.5, b.z, vis); if (vis.visible) hud.barracks(vis.x, Math.max(vis.y, 60 * dpr), Math.max(130 * dpr, Math.min(ppm * 7, 230 * dpr)), b.hp / b.maxHp, barColor[b.team]); }
    for (const o of orders) { o.t += dt * 2.1; if (o.t < 1) ground.add(SHAPE.ORDER, o.x, o.z, .95, ORDER[o.kind] || GOOD, 1, o.t, 0, .08); }
    if (aim && sim) aimPreview();
    hud.floats(dt, proj, vis); ground.end();
  }
  // Kontaktschatten: ein kleiner dunkler Fleck unter jedem Fuß (standfuss.js). Verblasst, wenn der Fuß sich hebt, die Figur springt oder stürzt; im Wasser keiner
  const trittAuf = { x: 0, y: 0, z: 0, g: 1 };
  function tritt(r, a, hoch) { const S = r.t.fuss; if (!S || !view.kontakt || !r.vis || a <= 0 || hoch > .5 || ground.count > 2000) return;
    for (let i = 0; i < S.n; i++) { const p = crowd.fuss(r, i, trittAuf), h = Math.max(0, p.y + hoch), k = 1 - h / .45; if (k <= 0) continue;
      if (crowd.flut && flut.nass > .05 && p.z < flut.front + 1 || sim?.hafen && imStrom(sim.hafen, p.x, p.z)) continue;
      const w = 1 + h * .8, hx = (S.hx[i] * p.g + .27) * w; ground.add(SHAPE.FUSS, p.x, p.z, hx, BLACK, a * k * k, (S.hz[i] * p.g + .27) * w / hx, r.yaw + r.look, .035); } }
  function blob(r) { const hoch = r.sp || 0, luft = Math.max(0, 1 - hoch / 2.2); if (r.vis && r.weg < .6 && luft > 0) ground.add(SHAPE.BLOB, r.x, r.z, Math.max(r.u.radius * 1.75, r.t.height * .40), TEAM_GLOW[r.team], .9 * luft, 1, 0, .03); tritt(r, Math.max(0, 1 - r.weg * 1.7), hoch);
    if (arena?.hafen && r.vis && !(r.weg >= .6)) ground.add(SHAPE.BLOB, r.x, r.z, Math.max(r.u.radius * 2.5, r.t.height * .6), BLACK, .46, 0, 0, .03); } // breiter weicher Schatten: Truppen stehen fest auf dem hellen Boden
  function rings(r) { if (!r.vis || r.weg > .6) return; const sel = selected.has(r.id), R = r.u.radius * 1.28 + .18;
    if (r.kind === 'hero') ground.add(SHAPE.HERO, r.x, r.z, Math.max(R * .96, .98), TEAM_GLOW[r.team], sel ? .8 : .5, 0, 0, .07);
    else if (sel) ground.add(SHAPE.SELECT, r.x, r.z, R, TEAM_GLOW[r.team], 1, 0, 0, .07);
    if (hoverId === r.id && !sel) ground.add(SHAPE.HOVER, r.x, r.z, R + (r.kind === 'hero' ? .55 : .05), r.slot === localSlot ? NEUTRAL : TEAM_GLOW[r.team], 1, 0, 0, .07); }
  function lag(r, u) { const h = Math.max(0, u.hp / u.maxHp); if (h > r.hpShow) r.hpShow = h; else r.hpShow += (h - r.hpShow) * Math.min(1, dtNow * 4.5); return h; }
  function bar(r) { if (r.kind === 'hero' || !r.vis || r.weg > .4) return; const u = r.u, h = lag(r, u); if (view.bars === 'off') return; if (view.bars === 'damaged' && h >= .999 && !selected.has(r.id) && hoverId !== r.id) return;
    proj(r.x, r.y + r.t.schild * r.scale + .10, r.z, vis); if (vis.visible) hud.soldier(vis.x, vis.y, Math.max(22 * dpr, Math.min(64 * dpr, ppm * (r.t.height > 2.4 ? 1.1 : .66))), h, r.hpShow, barColor[r.team], 1, r.t.height > 2.4); }
  function heroBar(r) { if (r.kind !== 'hero') return; const u = r.u, h = lag(r, u); if (!r.vis || r.weg > .4 || h < 0) return; proj(r.x, r.y + r.t.schild * r.scale + .14, r.z, vis); if (!vis.visible) return;
    // Schilder weichen nach oben aus, statt sich zu überdecken
    const w = Math.max(84 * dpr, Math.min(ppm * 3.1, 132 * dpr)), hh = 36 * dpr; for (let k = 0; k < 4; k++) { let moved = false; for (let i = 0; i < plates; i++) if (Math.abs(plate[i * 2] - vis.x) < w * 1.2 && Math.abs(plate[i * 2 + 1] - vis.y) < hh) { vis.y = plate[i * 2 + 1] - hh; moved = true; } if (!moved) break; }
    if (plates < 24) { plate[plates * 2] = vis.x; plate[plates * 2 + 1] = vis.y; plates++; }
    hud.hero(vis.x, vis.y, w, u, r.hpShow, barColor[r.team], sim.players?.[r.slot]?.name, r.slot === localSlot); }
  function aimPreview() {
    const p = sim.players?.[localSlot], r = p && crowd.get(aim.id ?? p.heroId); if (!r) return; const hero = aim.hero || p.hero; let kind = 'area', rad = 0, rng = 0, half = 50 * D2R, self = false;
    if (sim.data && abilitySpec) { // Form kommt aus derselben Tabelle wie die Wirkung
      const row = sim.data.abilities[hero]?.[aim.key]; if (!row) return; const sp = abilitySpec(sim.data, hero, aim.key); if (!sp || sp.aim === 'passive') return;
      rad = +row.Radius || 0; rng = +row.Range || 0; self = sp.aim === 'self';
      for (const f of sp.fx || []) { if (f.k === 'cone') { kind = 'cone'; half = Math.acos(f.cos ?? .5); } else if (f.k === 'line' || f.k === 'dash') { kind = 'line'; rad = f.width || rad; } else if (sp.aim === 'unit') kind = 'unit'; }
    } else { const a = abilities?.find(x => x.Hero === hero && x.Key === aim.key); if (!a) return; rad = +a.Radius; rng = +a.Range; self = !rng; if (/Kegel/.test(a.Effect)) kind = 'cone'; else if (/Linie|auf dem Weg/.test(a.Effect)) kind = 'line'; }
    const col = TEAM_GLOW[r.team], dx = aim.x - r.x, dz = aim.z - r.z, d = Math.sqrt(dx * dx + dz * dz) || 1, yaw = Math.atan2(dx, dz);
    if (kind === 'cone') ground.add(SHAPE.CONE, r.x, r.z, rng || rad, col, 1, half, yaw, .09);
    else if (kind === 'line') ground.add(SHAPE.LINE, r.x, r.z, rng, col, 1, rad, yaw, .09);
    else if (self) ground.add(SHAPE.AREA, r.x, r.z, rad || 2, col, 1, 0, 0, .09);
    else { ground.add(SHAPE.RANGE, r.x, r.z, rng, col, .9, 0, 0, .08); const k = Math.min(1, rng / d); ground.add(kind === 'unit' ? SHAPE.HERO : SHAPE.AREA, r.x + dx * k, r.z + dz * k, kind === 'unit' ? .9 : rad || 1, col, 1, 0, 0, .09); }
  }
  function warm() { // Texturen und Programme vorab zur Grafikkarte, damit im Spiel nichts ruckelt
    for (const t of crowd.types.values()) { const m = t.material; for (const x of [t.bones, m.map, m.normalMap, m.roughnessMap, m.emissiveMap]) if (x) renderer.initTexture(x); t.layers.forEach(l => { l.mesh.visible = l.da; }); }
    view.resize(); place(0); light?.fit(camera); renderer.shadowMap.needsUpdate = true; if (arena) { arena.setSize(320, 180, camera.fov); flut?.warm(true); arena.render(camera, 0, cam.at()); flut?.warm(false); sizes(); } else post.render(scene, camera); for (const t of crowd.types.values()) t.layers.forEach(l => { l.mesh.visible = l.n > 0; });
  }
  view.resize(); cam.focus(0, 0, true);
  return view;
}

// ---------- Ersatz, solange die echten Teile fehlen ----------
/** eine Kachel (1024 x 1024) aus den Kachelstreifen in assets/world */
async function tile(file, layer, repeat, srgb) {
  const b = await createImageBitmap(await (await fetch(new URL('../../assets/world/' + file, import.meta.url))).blob(), 0, layer * 1024, 1024, 1024, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
  const t = new THREE.Texture(b); t.flipY = false; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeat, repeat); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t;
}
const dress = (m, file, layer, rep, bump) => Promise.all([tile(file, layer, rep, true), tile(file, layer, rep)]).then(([a, b]) => { m.map = a; m.bumpMap = b; m.bumpScale = bump; m.needsUpdate = true; }).catch(() => {});
function standinWorld(scene) {
  const g = new THREE.Group();
  const geo = new THREE.PlaneGeometry(200, 200, 200, 200).rotateX(-Math.PI / 2), p = geo.attributes.position, c = Math.SQRT1_2;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), r = Math.hypot(x, z); p.setY(i, r > MAP.discRadius + .4 && r < MAP.canyonOuter - .4 && !onArm(x, z, c, c, -.4) ? -26 : heightAt(x, z)); }
  geo.computeVertexNormals(); const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ roughness: .92, color: 0x9a958c })); dress(m.material, 'ground_c.webp', 0, 34, 2); m.receiveShadow = m.castShadow = true; g.add(m);
  const rock = new THREE.MeshStandardMaterial({ color: 0x6b675f, roughness: .9 }); for (const o of OBSTACLES) { const b = new THREE.Mesh(new THREE.DodecahedronGeometry(o.r), rock); b.position.set(o.x, heightAt(o.x, o.z) + o.r * .3, o.z); b.castShadow = b.receiveShadow = true; g.add(b); }
  scene.add(g); return { group: g, update() {}, setQuality() {} };
}
function standinBuildings(scene) {
  const g = new THREE.Group(), list = new Map(); scene.add(g);
  return { group: g, update(sim) { for (const b of sim.barracks) { let m = list.get(b.id); if (!m) { m = new THREE.Mesh(new THREE.CylinderGeometry(3.6, 5, 6, 8).translate(0, 3, 0), applyLight(new THREE.MeshStandardMaterial({ color: 0x8d8a84, roughness: .8 }), {})); m.castShadow = m.receiveShadow = true; m.position.set(b.x, heightAt(b.x, b.z), b.z); g.add(m); list.set(b.id, m); } m.scale.y = b.alive ? 1 + (b.tier >> 1) * .4 : .2; } } };
}

// ---------- Menü: Held auf Steinsockel ----------
async function stoneMaterial(layer, rep) {
  const m = new THREE.MeshStandardMaterial({ color: 0x9d968c, roughness: .8 }); await dress(m, 'prop_c.webp', layer, rep, 2.5);
  return applyLight(m, { wrap: .2, rim: .3, gradient: null });
}
async function createMenuScene(renderer, crowd, { hero = 'HE_Captain', team = 0, offset = 0 } = {}) {
  const solo = await crowd.solo(hero, team), scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, 16 / 9, .1, 80), glow = TEAM_GLOW[team], h = solo.height;
  scene.environment = createEnvironment(renderer); scene.environmentIntensity = .34;
  const key = new THREE.SpotLight(new THREE.Color(1, .82, .62), 330, 0, .42, .75, 2), rim = new THREE.SpotLight(new THREE.Color(1, .50, .20), 900, 0, .5, .8, 2), low = new THREE.PointLight(new THREE.Color(.40, .62, 1), 26, 0, 2), fill = new THREE.HemisphereLight(new THREE.Color(.34, .42, .72), new THREE.Color(.24, .13, .07), .7);
  key.position.set(-4.2, 7.2, 5.4); key.target.position.set(0, h * .5, 0); rim.position.set(4.6, 4.6, -5.6); rim.target.position.set(0, h * .55, 0); low.position.set(-3.6, 2.2, -2.2);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0004; key.shadow.normalBias = .02; key.shadow.radius = 1.6; key.shadow.camera.near = 2; key.shadow.camera.far = 22; key.shadow.camera.layers.enable(1);
  scene.add(key, key.target, rim, rim.target, low, fill, solo.group);
  const [stone, paving] = await Promise.all([stoneMaterial(0, 2), stoneMaterial(1, 1)]), R = Math.max(1.35, h * .56), pts = [[0, 0], [R, 0], [R * 1.02, -.05], [R * 1.02, -.24], [R * .97, -.30], [R * 1.16, -.36], [R * 1.18, -.42], [R * 1.18, -.72], [R * 1.42, -.80], [R * 1.44, -1.3]].map(p => new THREE.Vector2(p[0] || 1e-3, p[1]));
  const lathe = new THREE.LatheGeometry(pts.reverse(), 72); { const p = lathe.attributes.position, n = lathe.attributes.normal, u = lathe.attributes.uv; for (let i = 0; i < p.count; i++) if (n.getY(i) > .6) u.setXY(i, p.getX(i) * .32, p.getZ(i) * .32); else u.setXY(i, u.getX(i) * 4, p.getY(i) * .6); }
  const pod = new THREE.Mesh(lathe, stone); pod.castShadow = pod.receiveShadow = true; scene.add(pod);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(30, 48)  .rotateX(-Math.PI / 2), paving); floor.position.y = -1.28; floor.receiveShadow = true; scene.add(floor); { const u = floor.geometry.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * 9, u.getY(i) * 9); }
  // Brüstung am Rand der Terrasse
  { const wall = new THREE.Mesh(new THREE.BoxGeometry(1.9, .8, .55), paving), cap = new THREE.Mesh(new THREE.BoxGeometry(2.0, .16, .72), stone), post = new THREE.Mesh(new THREE.BoxGeometry(.7, 1.5, .8), paving), top = new THREE.Mesh(new THREE.BoxGeometry(.86, .2, .96), stone);
    for (let i = -7; i <= 7; i++) { const a = i * .165, x = Math.sin(a) * 13, z = -Math.cos(a) * 13 + 3.5; for (const [m, y, big] of i % 3 === 0 ? [[wall, .4, 1], [cap, .88, 1], [post, .75], [top, 1.6]] : [[wall, .4], [cap, .88]]) { const c = m.clone(); c.position.set(x, y - 1.28, z); c.rotation.y = -a; c.receiveShadow = true; if (i % 3 || big) c.scale.x = 1.16; scene.add(c); } } }
  // leuchtende Rune im Sockel
  const rune = new THREE.Mesh(new THREE.RingGeometry(R * .84, R * .89, 96).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: glow.clone().multiplyScalar(1.25), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); rune.position.y = .006; scene.add(rune);
  // Hintergrund: Abendhimmel mit Wolken und gestaffelten Bergkämmen
  const back = new THREE.Mesh(new THREE.SphereGeometry(40, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { t: { value: 0 }, c: { value: glow } }, vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
    fragmentShader: `varying vec3 d; uniform float t; uniform vec3 c; float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
      float fbm(vec2 p){ float f=0., a=.5; for(int i=0;i<5;i++){ f+=a*n(p); p=mat2(1.6,1.2,-1.2,1.6)*p+3.1; a*=.5; } return f; }
      float ridge(float x, float s){ float f=0., a=.5; vec2 p=vec2(x,s); for(int i=0;i<5;i++){ f+=a*(1.-abs(2.*n(p)-1.)); p=p*2.1+vec2(7.3,1.9); a*=.48; } return f; }
      void main(){ vec3 v = normalize(d); float x = atan(v.x,-v.z), y = v.y; vec2 sun = vec2(-.34,.10);
        float g = exp(-dot((vec2(x,y)-sun)*vec2(1.3,3.4),(vec2(x,y)-sun)*vec2(1.3,3.4))*2.2);
        vec3 k = mix(vec3(.30,.115,.045), vec3(.030,.034,.062), smoothstep(-.02,.30,y)) ; k += vec3(.95,.36,.085)*g*.75;
        float cl = fbm(vec2(x*2.2+t*.006, y*9.-t*.002)); float w = smoothstep(.40,.66,cl); k = mix(k, mix(vec3(.045,.036,.055), vec3(.62,.215,.075), g*.9 + .10), w*.92*smoothstep(-.02,.08,y));
        for (int i=0;i<3;i++){ float fi=float(i); float r = .105 - fi*.060 + (ridge(x*(2.1+fi*1.1)+fi*4.7, 1.7+fi*3.) - .52)*(.46-fi*.10); float e = smoothstep(.004,-.004,y-r);
          vec3 m = mix(vec3(.17,.082,.058)+vec3(.34,.13,.04)*g, vec3(.018,.019,.028), (fi+1.)/3.4); m = mix(m, vec3(.20,.092,.055)+vec3(.30,.11,.03)*g, smoothstep(.01,-.16,y-r)*(.62-fi*.10)); k = mix(k, m, e); }
        k *= .74; gl_FragColor = vec4(k,1.); }` })); scene.add(back); scene.fog = new THREE.FogExp2(new THREE.Color(.105, .050, .034), .075);
  // Funken
  const N = 110, pos = new Float32Array(N * 3); for (let i = 0; i < N; i++) { pos[i * 3] = Math.random(); pos[i * 3 + 1] = Math.random(); pos[i * 3 + 2] = Math.random(); }
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); const pm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, s: { value: 1 } },
    vertexShader: 'uniform float t, s; varying float a; void main(){ float l = fract(position.y + t*(.03+.05*position.z)); vec3 p = vec3((position.x-.5)*11. + sin(t*.7+position.z*40.)*.25, -1.2 + l*6., (position.z-.62)*8.); a = smoothstep(0.,.1,l)*(1.-l)*(.4+.6*sin(t*5.+position.x*90.)*.5+.3); vec4 m = modelViewMatrix*vec4(p,1.); gl_Position = projectionMatrix*m; gl_PointSize = s*(.018+.03*position.x)/-m.z; }',
    fragmentShader: 'varying float a; void main(){ float d = length(gl_PointCoord-.5)*2.; gl_FragColor = vec4(vec3(1.9,.72,.18)*a*smoothstep(1.,0.,d), 1.); }' }); const sparks = new THREE.Points(pg, pm); sparks.frustumCulled = false; scene.add(sparks);
  let t0 = 0, next = 7;
  return { scene, camera, solo, play: n => solo.play(n),
    resize(a) { camera.aspect = a; const d = h * 2.55 / Math.min(1, a / 1.2); camera.position.set(.0, h * .60, d); camera.lookAt(0, h * .47, 0); camera.clearViewOffset(); if (offset) camera.setViewOffset(1000 * a, 1000, -offset * 1000 * a, 0, 1000 * a, 1000); camera.updateProjectionMatrix(); camera.updateMatrixWorld(); pm.uniforms.s.value = renderer.domElement.height * 1.9; },
    update(dt, t) { t0 += dt; solo.yaw = -.22 + Math.sin(t0 * .21) * .20; if (t0 > next) { solo.play('attack'); next = t0 + 14; } solo.update(dt); pm.uniforms.t.value = back.material.uniforms.t.value = t0; const fl = 1 + .16 * Math.sin(t0 * 9.1) * Math.sin(t0 * 5.3); low.intensity = 26 * fl; rune.material.opacity = .75 + .25 * Math.sin(t0 * 1.3); },
    dispose() { solo.dispose(); scene.environment.dispose(); key.shadow.map?.dispose(); scene.traverse(o => { if (o.isMesh || o.isPoints) { o.geometry.dispose?.(); if (!o.isSkinnedMesh && !solo.group.children.includes(o)) o.material.dispose?.(); } }); } };
}

// ---------- Porträt ----------
let studio = null;
async function renderPortrait(renderer, crowd, name, target, { team = 0, yaw = .42 } = {}) {
  const out = typeof target === 'number' ? Object.assign(document.createElement('canvas'), { width: target, height: target }) : target, w = out.width, h = out.height;
  if (!studio) {
    const scene = new THREE.Scene(); scene.environment = createEnvironment(renderer); scene.environmentIntensity = .55;
    const key = new THREE.DirectionalLight(new THREE.Color(1, .84, .64), 3.6), rim = new THREE.DirectionalLight(new THREE.Color(.45, .66, 1), 3.4), fill = new THREE.HemisphereLight(new THREE.Color(.45, .55, .85), new THREE.Color(.25, .17, .10), .8); key.position.set(-3, 5, 5); rim.position.set(4, 3.5, -4);
    const back = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { c: { value: new THREE.Color() } }, vertexShader: 'varying vec2 u; void main(){ u = position.xy; gl_Position = vec4(position.xy, .99999, 1.); }', fragmentShader: 'varying vec2 u; uniform vec3 c; void main(){ float d = length(u - vec2(-.15,.25)); gl_FragColor = vec4(mix(c*.16 + vec3(.05,.055,.07), vec3(.008,.009,.012), smoothstep(0.,1.5,d)), 1.); }' })); back.frustumCulled = false; back.renderOrder = -100;
    scene.add(key, rim, fill, back); studio = { scene, back, camera: new THREE.PerspectiveCamera(24, 1, .1, 60), post: createPost(renderer, { quality: 'medium' }) };
  }
  const s = await crowd.solo(name, team), { scene, camera, post, back } = studio, H = s.height; scene.add(s.group); s.yaw = yaw; s.pose('idle', .1); s.update(0); back.material.uniforms.c.value.copy(TEAM_GLOW[team]);
  // Kopf suchen: Knochenname, sonst oberes Achtel
  const top = s.type.headY || H * .84; camera.aspect = w / h; const d = H * 1.28; camera.position.set(0, top + H * .06, d); camera.lookAt(0, top - H * .06, 0); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  post.setSize(w / .92, h / .92); post.dynamic = false; const rt = new THREE.WebGLRenderTarget(w, h, { depthBuffer: false }), px = new Uint8Array(w * h * 4);
  post.render(scene, camera, rt); renderer.readRenderTargetPixels(rt, 0, 0, w, h, px); renderer.setRenderTarget(null); rt.dispose(); s.dispose();
  const cx = out.getContext('2d'), im = cx.createImageData(w, h); for (let y = 0; y < h; y++) im.data.set(px.subarray((h - 1 - y) * w * 4, (h - y) * w * 4), y * w * 4); for (let i = 3; i < im.data.length; i += 4) im.data[i] = 255; cx.putImageData(im, 0, 0);
  return out;
}
