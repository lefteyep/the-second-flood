// Wucht: macht aus den Ereignissen hit, impact und death einen Schlag, den man spürt. Nur Anzeige, die Simulation wird nie berührt.
//   const wucht = createWucht({ scene, camera, crowd, cam, vfx, quality }); await wucht.load();
//   wucht.events(list, sim)   alle Ereignisse eines Bildes, bevor crowd.handle sie bekommt      wucht.update(sim, dt)   nach crowd.update
//   wucht.on(fn)              meldet starke Wirkungen an die Umgebung: { art, x, y, z, dx, dz, kraft, radius, farbe, licht, dauer, held, taste, element }, Objekt wird wiederverwendet
//   e.wucht = { kraft 0..1, stoff: 'schild'|'stahl'|'leder'|'stein', schwer } hängt danach am Ereignis, zum Beispiel für den Ton
import * as THREE from 'three';
import { kompaktIn } from '../kompakt.js';
import { clock, heightAt, rnd } from '../vfx/core.js';
import { Teilchen } from './teilchen.js';
import { push, bite, MASS } from './koerper.js';

const URL_ATLAS = new URL('../../../assets/fx/wucht.webp', import.meta.url).href, clamp = (v, a, b) => v < a ? a : v > b ? b : v;
// je Stufe: Dichte der Teilchen, kleine Treffer je Sekunde, liegende Körper
const FIRE = [1, .42, .10], KALT = [.78, .90, .92];
const Q = { low: [.45, 16, 22], medium: [.75, 36, 44], high: [1, 64, 72] };
// Woraus eine Figur außen besteht: Anteil der Treffer auf Metall, sonst was abplatzt. Waffen ohne Metall schlagen nie Funken
const METALL = [[/Footman|RuneGuard|Knight/, .85], [/Halberdier|BarkGuard|GraveGuard|ShieldSoldier/, .65], [/BladeRunner|StagRider|MaskWarrior|Axeman|OxRider|CrabRider|Cannon/, .4], [/^HE_/, .5], [/Berserker|BoarRider|Warrior|Ogre|WolfBlade|ShearFighter/, .22]], STUMPF = /Ghoul|JawHyena|WarBeast|RootRam|Mastodon|TentOx|HarpoonCrab|Colossus|ThornWeaver/;
const HOLZ = /RootRam|Coffin|Cannon/, FLEISCH = /Ghoul|Colossus/, metallVon = type => { for (const [r, n] of METALL) if (r.test(type)) return n; return .08; };
const SHIELD = /Footman|Warrior|BarkGuard|GraveGuard|ShieldSoldier/, RIDER = /Knight|Rider|WarBeast|RootRam/, SHOT = { bolt: .16, arrow: .16, towerbolt: .24, axe: .32, magic: .28, fire: .28, cannonball: 1 };

/** Kraft eines Schlags 0..1 aus Größe des Angreifers, Waffe und Volltreffer */
export function kraft(a, e) { const u = a?.u; let k = .3; if (u) { k = u.kind === 'hero' ? .64 : .3 + clamp((u.radius - .45) / .6, 0, 1) * .56; if (u.kind !== 'hero' && (u.def?.Damage || 0) >= 40 && u.radius < .8) k += .1; } return clamp(k + (e.crit ? .3 : 0), 0, 1); }

export function createWucht({ scene, camera, crowd, cam, vfx = null, quality = 'high' }) {
  const root = new THREE.Group(); root.name = 'wucht'; root.matrixAutoUpdate = false; scene.add(root);
  const p = new Teilchen(root), calm = globalThis.matchMedia?.('(prefers-reduced-motion: reduce)').matches ? 0 : 1; let ready = false, tokens = 8, rate = 40, camRest = 0, blitz = 0, local = -1, hoof = 0, elf = false;
  const blasts = new Map(), hear = [], sag = { art: '', x: 0, y: 0, z: 0, dx: 0, dz: 0, kraft: 0, radius: 1, farbe: [1, .46, .20], licht: 0, dauer: .2, held: '', taste: '', element: '' }, WARM = [1, .46, .20], stat = { schlaege: 0, schwer: 0, gezeigt: 0 };
  const near = (x, z) => { const at = cam.at(), dx = x - at.x, dz = z - at.z; return clamp(1.15 - Math.sqrt(dx * dx + dz * dz) / (at.d * .8), 0, 1); };
  /** Kamera gibt in Schlagrichtung nach. Selten und nur nahe am Blickpunkt, damit große Schlachten ruhig bleiben */
  function jolt(x, z, dx, dz, k, shake = 0) { k *= near(x, z) * calm; if (k < .02 || camRest > 0) return; camRest = .22; cam.kick?.(dx, dz, k); if (shake) cam.shake(shake * near(x, z) * calm); }
  const screenAngle = (dx, dz) => { const e = camera.matrixWorldInverse.elements; return Math.atan2(e[1] * dx + e[9] * dz, e[0] * dx + e[8] * dz); };
  function tell(art, x, z, dx, dz, k, radius, licht = 0, farbe = WARM, dauer = .25, held = '', taste = '', element = '') { if (!hear.length) return; sag.art = art; sag.x = x; sag.y = heightAt(x, z); sag.z = z; sag.dx = dx; sag.dz = dz; sag.kraft = k; sag.radius = radius; sag.licht = licht; sag.farbe[0] = farbe[0]; sag.farbe[1] = farbe[1]; sag.farbe[2] = farbe[2]; sag.dauer = dauer; sag.held = held; sag.taste = taste; sag.element = element; for (const f of hear) f(sag); }
  const spend = (n, wichtig) => { if (tokens < n && !(wichtig && tokens > -8)) return false; tokens -= n; return true; };

  function smash(t, x, z, dx, dz, k) { // schwerer Schlag, der auch den Boden trifft
    const m = camera.matrixWorld.elements; p.cracks(t, x, z, 1.2 + 1.6 * k, 7, Math.atan2(-m[8], -m[10])); p.chips(t, x, z, 4 + 8 * k, dx, dz, 2.6 + 1.8 * k, .10 + .09 * k); p.dust(t, x, z, 5 + 4 * k, dx * .3, dz * .3, 5.2, .42 + .34 * k, .42, .6 + .4 * k);
  }
  function hit(e, sim) {
    const v = crowd.get(e.target), a = crowd.get(e.id); if (!v || !v.u) return; const t = clock.value; let dx, dz, k, melee = false;
    if (e.spell) { const b = blasts.get(e.id); dx = v.x - (b ? b.x : a?.x ?? v.x); dz = v.z - (b ? b.z : a?.z ?? v.z); k = clamp((b?.ult ? .72 : .34) + e.dmg / v.u.maxHp * .5, .2, 1); if (e.dmg < v.u.maxHp * .03) k = .08; }
    else { dx = v.x - (a?.x ?? v.x); dz = v.z - (a?.z ?? v.z); k = kraft(a, e); }
    const d = Math.hypot(dx, dz); if (d > .01) { dx /= d; dz /= d; } else { dx = Math.sin(v.yaw) * -1; dz = Math.cos(v.yaw) * -1; }
    melee = !e.spell && a && a.u && a.u.melee !== false; if (!melee && !e.spell) k = Math.max(SHOT[sim.projectiles?.get?.(e.proj)?.kind] ?? 0, a?.u?.siege ? 1 : a?.u?.dtype === 'Magic' ? .28 : .2) + (e.crit ? .2 : 0);
    const u = v.u, armor = u.def?.ArmorType || u.armorType, facing = -(dx * Math.sin(v.yaw) + dz * Math.cos(v.yaw)), shield = !e.spell && k < .72 && facing > .35 && SHIELD.test(u.type) && Math.random() < .5;
    const klinge = !a?.u || !STUMPF.test(a.u.type), stoff = shield ? 'schild' : armor === 'Fortified' ? 'stein' : Math.random() < metallVon(u.type) ? 'stahl' : 'leder', schwer = k * Math.min(1, MASS(v) + .35) >= .55; e.wucht = { kraft: k, stoff, schwer }; stat.schlaege++; if (schwer) stat.schwer++;
    v.hf = k; v.ht = t; const hold = k < .15 ? 0 : melee ? .034 + .1 * k * k + (e.crit ? .03 : 0) : schwer ? .06 : .02; push(v, dx, dz, k * (shield ? .6 : 1), hold); v.flash = Math.max(v.flash, schwer ? .55 : shield ? .12 : .28);
    if (melee) bite(a, dx, dz, hold, shield ? 1.6 : 0);
    if (u.hp > 0 && k >= .15) crowd.reactClip(v, shield ? 'block' : schwer ? 'hithard' : 'hit');
    if (!v.vis || e.spell) return; const mine = a && a.slot === local && a.kind === 'hero' || v.slot === local && v.kind === 'hero'; if (!melee) return; // Einschläge der Geschosse kommen über impact
    if (!spend(schwer ? 1.5 : 1, schwer || mine)) return; stat.gezeigt++;
    const rv = u.radius * .8, x = v.x - dx * rv, z = v.z - dz * rv, y = v.y + v.t.height * v.scale * (shield ? .56 : rnd(.55, .72)), metal = klinge && (shield || stoff === 'stahl'), wx = shield ? -dx : dx, wz = shield ? -dz : dz, g = clamp((k - .25) / .6, 0, 1) * (mine ? 1.15 : 1);
    if (metal) { // Metall auf Metall: Fächer in Schlagrichtung, vom Schild springt er zurück. Schwere Schläge deutlich größer
      p.kern(t, x, y, z, .12 + .20 * g, screenAngle(wx, wz)); p.sparks(t, x, y, z, 12 + 24 * g, wx, wz, 4.2 + 5 * g, .019 + .006 * g, .7 + .3 * g, .06 + .12 * g); p.fetzen(t, x, y, z, 1.6 + 4 * g, wx, wz, 2.6 + 2.4 * g, .024 + .018 * g, 3); p.wolke(t, x, y, z, wx * .6, wz * .6, .26 + .26 * g);
      if (!schwer && blitz <= t && p.density > .7) { blitz = t + .09; vfx?.api?.light?.(t, x, z, 1.25, elf ? KALT : WARM, 2.4, .07); } // Schildrand und Arm der Nachbarn leuchten kurz auf; nie mehr als ein, zwei zugleich
    } else if (HOLZ.test(u.type)) { p.fetzen(t, x, y, z, 4 + 8 * g, -dx, -dz, 2.6 + 2 * g, .10 + .05 * g, 1); p.wolke(t, x, y, z, dx, dz, .4 + .3 * g); }
    else { const knochen = u.race === 'Undead' && !FLEISCH.test(u.type); p.wolke(t, x, y, z, dx, dz, .34 + .3 * g); if (klinge) p.cut(t, x, y, z, .42 + .2 * g, screenAngle(-dz, dx) + rnd(-.7, .7), .12);
      if (knochen) p.fetzen(t, x, y, z, 3 + 5 * g, dx, dz, 2.4 + 2 * g, .055 + .03 * g, 2); else { p.spritzer(t, x, y, z, 6 + 12 * g, dx, dz, 3.2 + 2.6 * g); p.fetzen(t, x, y, z, 1.6 + 3 * g, dx, dz, 2 + 1.6 * g, .075 + .03 * g, Math.random() < .6 ? 4 + (u.team & 3) : 0); } }
    if (k >= .55 && a.u.dtype !== 'Siege') p.cut(t, x, y, z, .45 + .45 * k, screenAngle(-dz, dx) + (a.u.attackSeq & 1 ? .5 : -.5));
    if (stoff === 'stein' && !HOLZ.test(u.type)) p.chips(t, x, z, 2 + 3 * k, -dx, -dz, 2.4, .1);
    if (schwer) { p.dust(t, v.x, v.z, 1.5 + 2 * k, dx, dz, 3, .46 + .26 * k, .45); vfx?.api?.light?.(t, x, z, 2.6 + 2 * k, elf ? KALT : WARM, 2.2 + 2.5 * k, .2); if (k >= .72 && !shield) smash(t, v.x - dx * rv * .4, v.z - dz * rv * .4, dx, dz, k); tell('schlag', x, z, dx, dz, k, 1 + 1.5 * k, .35 + .5 * k); jolt(x, z, dx, dz, mine ? .34 * k : k >= .72 ? .30 * k : 0, k >= .72 ? .12 : 0); }
    else p.dust(t, v.x + dx * .3, v.z + dz * .3, 1.5, dx, dz, 1.9, .58, .5); // jeder Treffer wirbelt an den Füßen etwas Staub auf
  }
  function swing(e, sim) { // Bogen nur bei Helden und schweren Kämpfern, kurz vor dem Treffer
    const r = crowd.get(e.id), u = sim.units.get(e.id); if (!r || !u || u.melee === false || !r.vis) return; const k = kraft({ u }, e); if (k < .55 || RIDER.test(r.t.name) && u.kind !== 'hero' || !spend(.4, true)) return; const s = u.attackSeq & 1 ? 1 : -1, H = r.t.height * r.scale;
    p.swing(clock.value + Math.max(0, (u.attackHit || .4) - .10), r.x, r.y + H * .56, r.z, 1.0 + H * .62, Math.atan2(u.dx, u.dz), s, .28 * s, .26, .55);
  }
  function impact(e, sim) { // Geschoss schlägt ein
    const q = sim.projectiles?.get?.(e.proj), t = clock.value, r = crowd.get(e.target), x = r ? r.x : e.x, z = r ? r.z : e.z; let dx = q ? e.x - (q.sx ?? q.px) : 0, dz = q ? e.z - (q.sz ?? q.pz) : 0; const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l; const k = SHOT[e.kind] ?? .2; e.wucht = { kraft: k, stoff: 'leder', schwer: k > .55 }; if (r && !r.vis) return;
    if (e.kind === 'cannonball') { if (!r && !onScreen(e.x, e.z)) return; smash(t, e.x, e.z, dx * .5, dz * .5, 1); p.dust(t, e.x, e.z, 4, 0, 0, 3, 1.5, .6, .6); tell('einschlag', e.x, e.z, dx, dz, .7, 3, 1, FIRE, .45, '', '', 'feuer'); jolt(e.x, e.z, dx, dz, .3, .14); return; }
    if (e.kind === 'magic' || e.kind === 'fire' || !spend(.7)) return; const y = heightAt(x, z) + (r ? r.t.height * .62 : .3); if (r?.u && Math.random() < metallVon(r.u.type)) { p.kern(t, x - dx * .3, y, z - dz * .3, .13, screenAngle(-dx, -dz)); p.sparks(t, x - dx * .3, y, z - dz * .3, 5, -dx, -dz, 4); } else p.dust(t, x, z, 1, dx, dz, 1.2, .36, .4, .1);
  }
  const V = new THREE.Vector3(), onScreen = (x, z) => { V.set(x, 1, z).project(camera); return V.z < 1 && Math.abs(V.x) < 1.2 && Math.abs(V.y) < 1.25; };
  /** Körper schlägt auf (ruft crowd auf) */
  function land(r) {
    if (!r.vis) return; const big = r.t.height > 2.4 || r.kind === 'hero', l = Math.hypot(r.hx, r.hz) || 1, dx = r.hx / l, dz = r.hz / l, t = clock.value, f = r.hf || .3; if (!spend(big ? 1 : .6, big || f > .6)) return;
    const x = r.x + dx * .35, z = r.z + dz * .35; p.dust(t, x, z, big ? 5 : 1.6 + 2 * f, dx * .6, dz * .6, big ? 2.4 : 1.5, big ? 1.2 : .62, .5, big ? .8 : .45); if (big) { p.chips(t, x, z, 4, 0, 0, 2, .11); tell('aufprall', x, z, dx, dz, .5, 1.6); jolt(x, z, 0, 0, .12, .06); }
  }
  crowd.autoReact = false; crowd.onLand = land; crowd.onDrop = r => tell('sturz', r.x, r.z, r.hx, r.hz, .4, 1);
  const riders = r => { if (r.speed > 3 && r.vis && RIDER.test(r.t.name) && Math.random() < .55 && spend(.35)) { const s = Math.sin(r.yaw), c = Math.cos(r.yaw); p.dust(clock.value, r.x - s * .8, r.z - c * .8, 1, -s * .5, -c * .5, 1.3, .6, .34, .35); tell('huf', r.x, r.z, s, c, .25, 1); } };

  return {
    group: root, teilchen: p, stat, kraft,
    async load() { await p.load(URL_ATLAS); p.tex = kompaktIn(root, p.tex); ready = true; this.setQuality(quality); return this; },
    setLocal(slot) { local = slot; }, setQuality(n) { const q = Q[n] || Q.high; p.density = q[0]; p.staub.max = 110 * q[0]; rate = q[1]; crowd.maxBodies = q[2]; },
    on(fn) { hear.push(fn); return () => hear.splice(hear.indexOf(fn), 1); }, tell,
    events(list, sim) {
      if (!ready) return; blasts.clear(); // die Wirkung steht hinter ihren Treffern in der Liste, darum erst alle Mittelpunkte sammeln
      for (const e of list) if (e.type === 'effect') { const self = e.tx === undefined || e.length > 0; blasts.set(e.id, { x: self ? e.x : e.tx, z: self ? e.z : e.tz, ult: e.key === 'R' }); }
      for (const e of list) { if (e.type !== 'hit' && e.type !== 'swing' && e.type !== 'impact') { if (e.type === 'barracksDown') tell('einsturz', e.x, e.z, 0, 0, 1, 10, 1, FIRE, 1.2, '', '', 'feuer'); continue; }
        elf = (sim.units.get(e.id) || crowd.get(e.id)?.u || sim.projectiles?.get?.(e.proj))?.race === 'Elf'; p.kalt = elf ? .3 : 0; if (e.type === 'hit') hit(e, sim); else if (e.type === 'swing') swing(e, sim); else if (e.type === 'impact') impact(e, sim); }
      p.kalt = 0;
    },
    update(sim, dt) { if (!ready) return; tokens = Math.min(rate * .22, tokens + rate * dt); camRest -= dt; if ((hoof += dt) > .16) { hoof = 0; crowd.recs.forEach(riders); } p.flush(); },
    reset() { p.clear(); tokens = 8; }, dispose() { p.dispose(); root.removeFromParent(); crowd.onLand = crowd.onDrop = null; },
  };
}
