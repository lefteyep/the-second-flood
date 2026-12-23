// Arena: Gelände, Schlucht, Drehbrücke, Quelle, Bewuchs, Nebelmeer.  createWorld({renderer,scene,quality}) -> {group, load, update, setQuality, groundHeight}
import * as THREE from 'three';
import { loadMeshes, loadArray, loadTexture, json } from './world/assets.js';
import { shared, propMaterial, rockMaterial, groundMaterial, leafMaterial, clothMaterial } from './world/materials.js';
import * as FX from './world/effects.js';
import { heightAt } from '../shared/map.js';
const TEAM_CLOTH = [[.045, .13, .50], [.46, .035, .035], [.045, .28, .085], [.60, .33, .035]];

export function createWorld({ renderer, scene, quality = 'high' }) {
  const group = new THREE.Group(); group.name = 'arena'; const bridge = new THREE.Group(); bridge.name = 'bruecke'; group.add(bridge);
  let q = quality, ready = false, runes = null, vent = null, gears = null, gearRows = null, mist = null, seen = -1, a0 = 0, a1 = 0, on = 0, turning = 0, vis = 0; const detail = [], fine = [];
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), P = new THREE.Vector3(), S = new THREE.Vector3(), C = new THREE.Color();
  const mesh = (g, m, { cast = true, parent = group, name = '', still = true } = {}) => { const o = new THREE.Mesh(g, m); o.castShadow = cast; o.receiveShadow = true; o.name = name; o.userData.static = still; if (still) { o.matrixAutoUpdate = false; } parent.add(o); return o; };
  function many(g, m, rows, { cast = true, receive = true, tint = true, name = '', split = rows.length > 14, parent = group } = {}) {
    if (split) { // je Inselseite ein Netz, damit Unsichtbares wegfällt
      const part = [[], [], [], []]; for (const r of rows) part[Math.abs(r[0]) > Math.abs(r[2]) ? (r[0] > 0 ? 0 : 1) : (r[2] > 0 ? 2 : 3)].push(r); const list = part.filter(p => p.length).map((p, i) => many(g, m, p, { cast, receive, tint, name: name + i, split: false })); return { set visible(v) { for (const o of list) o.visible = v; } }; }
    const o = new THREE.InstancedMesh(g, m, rows.length); rows.forEach((r, i) => { E.set(r[6], r[3], 0); M.compose(P.set(r[0], r[1], r[2]), Q.setFromEuler(E), S.set(r[4], r[5], r[4])); o.setMatrixAt(i, M); if (tint) o.setColorAt(i, C.setRGB(r[7], r[8], r[9])); });
    o.castShadow = cast; o.receiveShadow = receive; o.name = name; o.userData.static = true; o.matrixAutoUpdate = false; o.instanceMatrix.setUsage(THREE.StaticDrawUsage); o.computeBoundingSphere(); parent.add(o); return o;
  }
  const world = {
    group, bridge, get ready() { return ready; },
    /** Laufhöhe; identisch mit heightAt (Brücke und Docks liegen auf 0) */
    groundHeight: heightAt,
    async load(onProgress = () => {}) {
      let done = 0; const step = async p => { const r = await p; onProgress(++done / 11); return r; }, low = q === 'low', size = low ? 512 : 1024, an = Math.min(low ? 2 : 8, renderer.capabilities.getMaxAnisotropy());
      const [geo, lay, gc, gn, pc, pn, c1, c2, noise, leaves] = await Promise.all([step(loadMeshes('world.bin')), step(json('layout.json')), step(loadArray('ground_c.webp', 6, { srgb: true, size, aniso: an })), step(loadArray('ground_n.webp', 6, { planes: 3, size, aniso: an })), step(loadArray('prop_c.webp', 8, { srgb: true, size, aniso: an })), step(loadArray('prop_n.webp', 8, { planes: 3, size, aniso: an })),
        step(loadTexture('ctl1.webp')), step(loadTexture('ctl2.webp')), step(loadTexture('noise.webp', { repeat: true })), step(loadTexture('leaves.webp', { srgb: true, aniso: an }))]);
      Object.assign(shared.uGC, { value: gc }); shared.uGN.value = gn; shared.uPC.value = pc; shared.uPN.value = pn; shared.uCtl1.value = c1; shared.uCtl2.value = c2; shared.uNoise.value = noise;
      const prop = propMaterial(), rock = rockMaterial(), rockI = rockMaterial(true), soil = groundMaterial(), leaf = leafMaterial(leaves), cloth = clothMaterial(FX.bannerTexture()), pl = lay.place;
      for (const [n, g] of Object.entries(geo)) {
        if (n.startsWith('terrain')) mesh(g, soil, { name: n, cast: false }); else if (/^(cliff|outer|pillar)/.test(n)) mesh(g, rock, { name: n, cast: !n.startsWith('pillar') }); else if (n.startsWith('build')) mesh(g, prop, { name: n });
      }
      const pk = mesh(geo.peaks, FX.peakMaterial(), { name: 'gipfel', cast: false }); pk.receiveShadow = false;
      mesh(geo.disc, prop, { parent: bridge, name: 'scheibe', still: false });
      const arms = new THREE.InstancedMesh(geo.arm, prop, 4); for (let k = 0; k < 4; k++) arms.setMatrixAt(k, M.makeRotationY(-k * Math.PI / 2)); arms.castShadow = arms.receiveShadow = true; arms.name = 'arme'; bridge.add(arms);
      gearRows = lay.gears; gears = new THREE.InstancedMesh(geo.gear, prop, gearRows.length); gears.castShadow = gears.receiveShadow = true; gears.name = 'zahnraeder'; bridge.add(gears); spin(0);
      const cry = new THREE.Mesh(geo.crystal, FX.crystalMaterial()); cry.castShadow = true; bridge.add(cry, FX.fountainWater(), FX.halo(0, 1.7, 0, 5.2, [.10, .48, .95])); runes = FX.runeRing(); bridge.add(runes.mesh);
      for (const n of ['rock_0', 'rock_1', 'rock_2', 'stone_0', 'stone_1', 'stone_2', 'dead_0', 'dead_1', 'brazier', 'pebble_0', 'pebble_1']) if (pl[n]) { const o = many(geo[n], /rock|stone|pebble/.test(n) ? rockI : prop, pl[n], { name: n, cast: !n.startsWith('pebble') }); if (n.startsWith('pebble')) fine.push(o); }
      for (const n of ['oak0', 'oak1', 'fir0', 'fir1']) if (pl[n]) { many(geo[n + '_trunk'], prop, pl[n], { name: n + '_stamm', tint: false }); many(geo[n + '_leaf'], leaf, pl[n], { name: n + '_laub' }); }
      for (const n of ['wreck_0', 'wreck_1', 'wreck_2']) if (pl[n]) fine.push(many(geo[n], prop, pl[n], { name: n })); many(geo.bush, leaf, pl.bush, { name: 'busch' }); fine.push(many(geo.tuft, leaf, pl.tuft, { name: 'gras', cast: false }));
      const ban = pl.banner; many(geo.bannerpole, prop, ban, { tint: false, name: 'mast' }); many(geo.bannercloth, cloth, ban.map(r => [...r.slice(0, 7), ...TEAM_CLOTH[r[7]]]), { name: 'banner' });
      // Tücher außen an den Brüstungen der Brückenarme, drehen mit. Teamneutral: tiefes Petrol, goldene Borte
      const hang = []; for (let k = 0; k < 4; k++) for (const s of [-1, 1]) for (const x of [21.1, 28.1, 35.1, 41.9]) { const a = k * Math.PI / 2, c = Math.cos(a), d = Math.sin(a), z = s * 7.06; hang.push([c * x - d * z, -3.28, d * x + c * z, s > 0 ? -a : Math.PI - a, 1.08, 1, 0, .030, .105, .150]); }
      fine.push(many(geo.bannercloth, cloth, hang, { parent: bridge, name: 'behang', split: false, cast: false }));
      // Feuer
      const fire = pl.brazier.map((r, i) => [r[0], r[1] + .60 * r[4], r[2], 1.15 * r[4], 1.75 * r[4], i * .37 % 1]), lamp = []; group.add(FX.flames(fire)); const blau = [], blauArm = [];
      for (let k = 0; k < 8; k++) for (const s of [-1, 1]) { const a = k * Math.PI / 4, c = Math.cos(a), d = Math.sin(a); lamp.push([c * 52.6 - d * 6.6 * s, .10, d * 52.6 + c * 6.6 * s, 3.4, .30, k * .3 + s]); blau.push([c * 47.6 - d * 7.45 * s, 2.02, d * 47.6 + c * 7.45 * s, .62, 1.0, k * .23 + s * .1, 1]); lamp.push([c * 47.8 - d * 6.4 * s, .08, d * 47.8 + c * 6.4 * s, 3.0, .22, k, 1]); }
      group.add(FX.flames(blau));
      group.add(FX.glows([...fire.map(r => { const m = Math.max(Math.abs(r[0]), Math.abs(r[2])), k = Math.min(1, 79 / m), x = r[0] * k, z = r[2] * k; return [x, heightAt(x, z) + .10, z, 5.5, .42, r[5] * 9]; }), ...lamp]));
      const arml = []; for (let k = 0; k < 4; k++) { const c = [1, 0, -1, 0][k], d = [0, 1, 0, -1][k]; for (const s of [-1, 1]) { for (const x of [24.6, 38.6]) arml.push([c * x - d * 5.7 * s, .05, d * x + c * 5.7 * s, 3.2, .30, x + s]); for (const x of [17.6, 45.35]) { blauArm.push([c * x - d * 6.62 * s, 1.78, d * x + c * 6.62 * s, .58, .95, x * .1 + k * .2 + s * .1, 1]); } const w = Math.PI / 4 * (2 * k + 1), cx = Math.cos(w), cz = Math.sin(w); arml.push([cx * 19 - cz * 2 * s, .06, cz * 19 + cx * 2 * s, 2.2, .28, k + s]); } }
      bridge.add(FX.flames(blauArm)); const lg = FX.glows(arml); lg.renderOrder = 1; bridge.add(lg);
      const sp = []; fire.forEach((r, i) => { for (let j = 0; j < 4; j++) sp.push([r[0] + (j - 1.5) * .12, r[1] + .3, r[2], .085, .35 + .12 * j, (i * .31 + j * .27) % 1, 2.6, 0]); }); for (let j = 0; j < 34; j++) { const a = j * 2.4, r = .5 + 2 * (j * .37 % 1); sp.push([Math.cos(a) * r, .55, Math.sin(a) * r, .10, .10 + .06 * (j % 5) / 5, j * .618 % 1, 3.4, 1]); } const spk = FX.sparks(sp); group.add(spk); detail.push(spk);
      const pf = []; for (let k = 0; k < 4; k++) { const a = k * Math.PI / 2; for (let j = 0; j < 26; j++) { const s = j % 2 ? 1 : -1, tip = j < 18, u = j * .618 % 1, x = tip ? 44.2 + 2.4 * u : 17 + 2 * u, z = s * (6.0 + 1.3 * (j * .37 % 1)); pf.push([Math.cos(a) * x - Math.sin(a) * z, tip ? .1 : -.5, Math.sin(a) * x + Math.cos(a) * z, 1.9 + 1.5 * (j * .7 % 1), .34 + .16 * (j * .53 % 1), (j * .618 + k * .23) % 1, .8]); } } vent = FX.steam(pf); bridge.add(vent.mesh);
      const sea = FX.cloudSea(); group.add(sea); mist = FX.mistLayers(); group.add(mist); detail.push(mist); group.updateMatrixWorld(true); ready = true; world.setQuality(q); onProgress(1);
    },
    /** zeichnet nichts, bewegt nur; ohne Speicheranforderung */
    update(sim, time, dt, alpha = 1) {
      shared.uTime.value = time; if (!ready) return; const b = sim?.bridge;
      if (b) { if (sim.tickCount !== seen) { a0 = seen < 0 ? b.angle : a1; a1 = b.angle; seen = sim.tickCount; } let d = a1 - a0; if (Math.abs(d) > .5) d = 0; vis = a0 + d * alpha; }
      if (bridge.rotation.y !== -vis) { bridge.rotation.y = -vis; spin(vis); }
      const w = b ? b.state === 'warn' ? 1 : b.state === 'turn' ? 2 : 0 : 0, k = Math.min(1, dt * 3.2); on += ((w === 1 ? .62 + .38 * Math.sin(time * 6.5) : w ? 1 : 0) - on) * Math.min(1, dt * 9); turning += ((w === 2 ? 1 : 0) - turning) * k;
      runes.U.uOn.value = on; runes.U.uTurn.value = turning; const st = Math.max(turning, w === 1 ? .45 : 0); vent.U.uOn.value += (st - vent.U.uOn.value) * k; vent.mesh.visible = vent.U.uOn.value > .01;
    },
    setQuality(n) { q = n; const low = n === 'low'; shared.uWind.value = low ? 0 : 1; for (const o of detail) o.visible = !low; for (const o of fine) o.visible = !low; },
  };
  function spin(a) { for (let i = 0; i < gearRows.length; i++) { const [deg, r, s] = gearRows[i], w = deg * Math.PI / 180; E.set(0, i * .3 - a * 5.2, 0); M.compose(P.set(Math.cos(w) * r, -1.75 - (s > 0 ? .0 : .0), Math.sin(w) * r), Q.setFromEuler(E), S.set(1, 1, 1)); gears.setMatrixAt(i, M); } gears.instanceMatrix.needsUpdate = true; }
  return world;
}
