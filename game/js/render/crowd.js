// Menge: jede Einheitenart = eine Bewegungstextur + je ein Zeichenaufruf für LOD0, LOD1 und Schatten.
// Pro Bild entsteht kein Speichermüll: alle Datensätze sind wiederverwendet.
import { KONTAKT, fuesse } from './standfuss.js';
import { gepackt, kompakt } from './kompakt.js';
import * as THREE from 'three';
import { gltfLoader } from './gltf.js';
import { createUnitMaterial, createUnitDepthMaterial, createUnitOutlineMaterial, createUnitGhostMaterial, geistZeit, TEAM_CLOTH } from './materials.js';
import { onTurntable } from '../shared/map.js';
import { dummyModel } from './dummy.js';
import { gelenke, schattenNetz, schattenNetzTeile, kurz } from './schattennetz.js';
import { figurKlein, figurKleinSofort } from './sparnetz.js';
import { amStueck, entpackt, inStuecken, istSanft, naechstesBild } from './luft.js';
import { ERSATZ, WECHSEL, createMarken } from './ersatz.js';
import { rest, clipTime, spring, fall, slide } from './wucht/koerper.js';

const UMRISS = false; // Umriss hinter Pfeilern: ruht, bis nur noch die Landschaft als Deckung zählt (jetzt scheint er auch durch den Helden selbst und durch Figuren davor)
const FPS = 30, STRIDE = 20, CAP = 448, TICK = 1 / 20;
const LOOP = /^(idle|ready|walk|run|victory|awe|panic|brace|swept)\d*$/;
// ?orc=alt holt den bisherigen Orc-Krieger zurück (Datei OR_Warrior_alt)
const FILES = new URLSearchParams(globalThis.location?.search ?? '').get('orc') === 'alt' ? { OR_Warrior: 'OR_Warrior_alt' } : {};
const LANG = /Rider|Knight|RootRam|WarBeast|_Ox$|TentOx|Zeltochse|JawHyena|GoldWolf|Mastodon|HarpoonCrab/; // Reiter, Vierbeiner und Krabben: der Treffer-Ruck dreht alles über der Hüfte, bei ihnen wäre das der ganze Leib
const FLACKERN = { HE_Mourner: .55 }; let glutZeit = 0;      // Figuren mit Kerzen: wie stark ihr Leuchten schwankt
const HEIGHTS = { HU_Knight: 2.7, HU_Cannon: 1.9, OR_BoarRider: 2.5, OR_Ogre: 3.0, OR_WarBeast: 4.2, OR_Warrior: 2.0, SU_FireTotem: 1.9, BH_OxRider: 2.7, BH_TentOx: 2.7, SU_Zeltochse: 2.7, TS_CrabRider: 2.4, TS_HarpoonCrab: 4.4, DF_JawHyena: 1.4, DF_GoldWolf: 1.4, DF_WarMastodon: 3.0 };
const LIE = 26, SINK = 2.2;      // Körper bleiben liegen; vorher sinken nur die ältesten, wenn es zu viele werden (crowd.maxBodies)
// Farbe und Stärke der Tönung je Buff (überschreibbar über crowd.buffTints)
const pack = (r, g, b) => r * 65536 + g * 256 + b;
// Scheitelhöhe für Name und Lebensbalken (m, vor der Heldengröße), wo die Gesamthöhe nicht passt: Banner, Waffe oder Geweih ragen darüber (dann tiefer), oder ein langer Rücken und eine Rückenlast liegen im Bild höher als der Kopf (dann höher). Gemessen an den Punkten der Figur in Ruhehaltung; wer hier fehlt, nimmt seine Gesamthöhe
const SCHILD = { HE_Batur: 2.45, HE_Gaoler: 3.0, HE_GraveKing: 3.0, HE_Warlord: 2.3, HE_Huntress: 1.9, HU_Knight: 2.56, EL_StagRider: 2.8, OR_Ogre: 2.75, OR_WarBeast: 3.7, UN_CoffinThrower: 3.5, UN_CryptColossus: 3.75, BH_Ox: 2.6, DF_WarMastodon: 3.9, DF_JawHyena: 1.65 };
export const BUFF_TINTS = {
  stampede: [pack(255, 170, 60), .24], shieldwall: [pack(110, 220, 215), .34], rudel: [pack(255, 130, 60), .12], tau: [pack(110, 220, 215), .16],
  sanctuary: [pack(255, 214, 120), .62], frozen: [pack(110, 190, 255), .6], slow: [pack(90, 165, 255), .42], stun: [pack(255, 226, 130), .28], bloodlust: [pack(255, 60, 26), .46],
  warcry: [pack(255, 110, 30), .10], haste: [pack(120, 190, 255), .10], weaken: [pack(150, 70, 190), .07], undying: [pack(90, 255, 190), .55], raised: [pack(110, 235, 160), .3], poison: [pack(120, 230, 60), .34], root: [pack(80, 200, 90), .3], shield: [pack(150, 205, 255), .32], silence: [pack(190, 120, 255), .22], dance: [pack(255, 70, 50), .4], clone: [pack(150, 110, 255), .42],
};

/** Sprunghöhe eines Helden (u.dash.fly mit c): Bogen über die ganze Strecke; ein herangezogener Gegner (ohne c) schleift am Boden */
function sprung(r, u, dt) { const d = u.dash; if (!d?.fly || !d.c) { if (!r.sp) return 0; r.sp = Math.max(0, r.sp - dt * 14); return r.sp; } if (r.spD !== d) { r.spD = d; r.spN = Math.max(.1, d.left); } const k = 1 - Math.min(1, d.left / r.spN); return r.sp = 4 * k * (1 - k) * Math.min(3.4, 1 + r.spN * 3.6); }

/** Backt alle Clips in eine Halbfloat-Textur: 3 Texel je Knochen (3x4-Matrix), eine Zeile je Bild. Zwischen Zeilen filtert die Grafikkarte. */
const bake = (...a) => amStueck(bakeTeile(...a));
function* bakeTeile(root, skeleton, bind, animations, stab) {
  const bones = skeleton.bones, n = bones.length, clips = {}; let rows = 0;
  for (const c of animations) { const name = c.name.split('|').pop().toLowerCase(); if (clips[name]) continue; const frames = Math.max(1, Math.round(c.duration * FPS)); clips[name] = { name, clip: c, start: rows, frames, dur: Math.max(c.duration, 1 / FPS), loop: LOOP.test(name), fall: 0, fallLen: 0, land: null }; rows += frames + 1; }
  if (!rows) { clips.idle = { name: 'idle', clip: null, start: 0, frames: 1, dur: 1, loop: true }; rows = 2; }
  const data = new Uint16Array(n * 3 * rows * 4), H = THREE.DataUtils.toHalfFloat, m = new THREE.Matrix4(), mixer = new THREE.AnimationMixer(root);
  const tip = new THREE.Vector3(), at0 = new THREE.Vector3(); let top = 0; root.updateMatrixWorld(true); bones.forEach((b, i) => { if (b.getWorldPosition(tip).y > at0.y) { at0.copy(tip); top = i; } }); // höchster Knochen: zeigt, wohin eine Todesbewegung fällt
  // Ursprung der Zauber: fester Punkt an einem Knochen (stab = { joint: Nummer oder Name, punkt: [x, y, z] in der Bauhaltung, m; ohne punkt der Knochen selbst }), je Bild mitgerechnet. stab.hand = { joint, punkt, clips: [...] }: in diesen Bewegungen kommt der Zauber aus der freien Hand
  const quelle = q => { const b = q && (typeof q.joint === 'number' ? bones[q.joint] : bones.find(b => b.name === q.joint)); return b ? { b, p: q.punkt ? new THREE.Vector3(...q.punkt).applyMatrix4(m.copy(b.matrixWorld).invert()) : new THREE.Vector3() } : null; };
  const amStab = quelle(stab), hand = quelle(stab?.hand), spur = amStab ? new Float32Array(rows * 3) : null;
  for (const k in clips) { const c = clips[k], von = hand && stab.hand.clips?.includes(k) ? hand : amStab; let act = null;
    if (c.clip) { act = mixer.clipAction(c.clip); act.setLoop(THREE.LoopOnce, 1); act.clampWhenFinished = true; act.play(); }
    for (let i = 0; i <= c.frames; i++) { yield;
      if (act) { act.paused = false; act.enabled = true; act.time = Math.min(c.dur * i / c.frames, c.clip.duration); mixer.update(0); }
      root.updateMatrixWorld(true); if (spur) tip.copy(von.p).applyMatrix4(von.b.matrixWorld).toArray(spur, (c.start + i) * 3);
      for (let j = 0; j < n; j++) { m.multiplyMatrices(bones[j].matrixWorld, skeleton.boneInverses[j]).multiply(bind); const e = m.elements, o = ((c.start + i) * n * 3 + j * 3) * 4;
        for (let r = 0; r < 3; r++) for (let q = 0; q < 4; q++) data[o + r * 4 + q] = H(e[q * 4 + r]); }
    }
    if (/^death/.test(k)) { bones[top].getWorldPosition(tip); c.fall = Math.atan2(tip.x - at0.x, tip.z - at0.z); c.fallLen = Math.hypot(tip.x - at0.x, tip.z - at0.z); }
    if (act) { act.stop(); mixer.uncacheClip(c.clip); }
  }
  const fuss = KONTAKT ? yield* fuesse(root, skeleton, data, clips, n, rows) : null;
  const t = new THREE.DataTexture(data, n * 3, rows, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true;
  return { texture: t, clips, spur, fuss, inv: new THREE.Vector2(1 / (n * 3), 1 / rows) };
}

// Weniger Schärfe gibt je Bildpunkt Zeit frei, aber keine zusätzlichen Dreiecke: Sonst fräße die feinere Stufe wieder auf, was der Regler im schweren Kampf gerade gespart hat. ?ohnedreieckdeckel = wie früher
const OHNEDECKEL = /[?&]ohnedreieckdeckel\b/.test(globalThis.location?.search || '');
const VORN = -2;      // Figuren vor der Arena (0 und höher) zeichnen: Boden hinter ihnen wird verworfen, bevor er berechnet ist. Je Bild zwischen -2 und -1, nahe Netze zuerst
const KEEP = ['position', 'normal', 'uv', 'skinIndex', 'skinWeight'];
const KUGEL = new THREE.Sphere(new THREE.Vector3(0, 1, 0), 3);
class Layer { // ein Zeichenaufruf
  constructor(geo, material, cap, shadow, depth) {
    const g = new THREE.InstancedBufferGeometry(); for (const k of KEEP) if (geo.attributes[k] && !(shadow && (k === 'normal' || k === 'uv'))) /* Schatten ohne Normalen: sonst baut three dafür einen zweiten Shader */ g.setAttribute(k, k === 'skinIndex' ? gelenke(geo.attributes[k]) : geo.attributes[k]); g.setIndex(geo.index);
    this.data = new Float32Array(cap * STRIDE); this.buf = new THREE.InstancedInterleavedBuffer(this.data, STRIDE, 1); this.buf.setUsage(THREE.DynamicDrawUsage);
    ['iA', 'iB', 'iC', 'iD', 'iE'].forEach((k, i) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(this.buf, 4, i * 4)));
    g.boundingSphere = KUGEL;      // three.js will sie beim ersten Zeichnen zum Sortieren und rechnet sie sonst aus allen Punkten, 5 bis 15 ms je Netz. Ausgesiebt wird hier nichts, die Reihenfolge macht renderOrder
    g.instanceCount = 0; this.range = { start: 0, count: 0 }; this.cap = cap; this.n = 0; this.da = true;      // da = liegt auf der Karte und darf gezeichnet werden; feine Figuren legen ihre Stufen erst bei Bedarf hoch
    const mesh = this.mesh = new THREE.Mesh(g, material); mesh.userData.schicht = this; mesh.renderOrder = VORN; mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; mesh.visible = false;
    if (shadow) { mesh.layers.set(1); mesh.castShadow = true; mesh.customDepthMaterial = depth; } else { mesh.receiveShadow = true; }
  }
  flush() {
    const g = this.mesh.geometry; g.instanceCount = this.n; this.mesh.visible = this.n > 0;
    if (this.n) { this.range.start = 0; this.range.count = this.n * STRIDE; this.buf.updateRanges.length = 0; this.buf.updateRanges.push(this.range); this.buf.version++; }
  }
  dispose() { this.mesh.removeFromParent(); this.mesh.geometry.dispose(); }
}
const shadowBase = new THREE.MeshBasicMaterial({ shadowSide: THREE.DoubleSide });

/** Was der Bau einer Figur an Rechenarbeit braucht, in Stücken vorab (inStuecken). UnitType findet dann alles fertig vor; ohne Vorbereitung rechnet es dasselbe am Stück.
 *  Am Stück hält eine Heldenfigur das Spiel 140 bis 180 ms an */
const DUNKEL = new WeakMap(), eckig = new THREE.Vector4(), punkt = new THREE.Vector3();
function* vorbereiten(gltf, meta) {
  const root = gltf.scene, netze = []; root.updateMatrixWorld(true); root.traverse(o => { if (o.isSkinnedMesh) netze.push(o); }); if (!netze.length) return;
  const l0 = netze.find(o => !/LOD[12]/.test(o.name) && !/LOD[12]/.test(o.parent?.name)); if (!l0) return;
  for (const o of netze) { const w = o.geometry.attributes.skinWeight; if (!w || !(w.array instanceof Float32Array) || w.isInterleavedBufferAttribute || o.geometry.userData.fwGewogen || !/LOD[012]/.test(o.name + ' ' + (o.parent?.name || ''))) continue;
    for (let i = 0; i < w.count; i++) { if (!(i % 8000)) yield; eckig.fromBufferAttribute(w, i); const k = 1 / eckig.manhattanLength(); if (k !== Infinity) eckig.multiplyScalar(k); else eckig.set(1, 0, 0, 0); w.setXYZW(i, eckig.x, eckig.y, eckig.z, eckig.w); } o.geometry.userData.fwGewogen = true; }
  gltf.fwBewegung ||= yield* bakeTeile(root, l0.skeleton, l0.bindMatrix, gltf.animations, meta.stab); yield; root.updateMatrixWorld(true);
  for (const o of netze) { const p = o.geometry.attributes.position, b = new THREE.Box3(); for (let i = 0; i < p.count; i++) { if (!(i % 4000)) yield; b.expandByPoint(o.getVertexPosition(i, punkt)); } o.boundingBox = b; }
  for (const o of netze) { const g = o.geometry; yield; kurz(g); if (g.index && g.index.count < 6e4 && !DUNKEL.has(g)) DUNKEL.set(g, yield* schattenNetzTeile(g)); }
  for (const o of netze) { yield* figurKlein(o.geometry); if (DUNKEL.has(o.geometry)) yield* figurKlein(DUNKEL.get(o.geometry)); }
}
class UnitType {
  constructor(name, gltf, meta) {
    this.name = name; this.ersatz = ERSATZ[name] || null; this.datei = this.ersatz?.datei || name; this.groesse = this.ersatz?.groesse || meta?.groesse || 1; this.dummy = !!gltf.dummy; this.hero = name.startsWith('HE_'); this.meta = meta;
    const root = gltf.scene; root.updateMatrixWorld(true); let l0 = null, l1 = null, l2 = null, geist = null;
    root.traverse(o => { if (!o.isSkinnedMesh) return; if (o.name === 'GEIST' || o.parent?.name === 'GEIST') { geist = o; return; } if (/LOD2/.test(o.name) || /LOD2/.test(o.parent?.name)) l2 ||= o; else if (/LOD1/.test(o.name) || /LOD1/.test(o.parent?.name)) l1 ||= o; else l0 ||= o; });
    if (!l0) throw new Error(name + ': kein Mesh LOD0 mit Knochen'); l1 ||= l0; l2 ||= l1;
    // Sicherheitsnetz: Gewichte normieren
    for (const m of new Set([l0, l1, l2])) { const w = m.geometry.attributes.skinWeight; if (w && !m.geometry.userData.fwGewogen && w.array instanceof Float32Array && !w.isInterleavedBufferAttribute) m.normalizeSkinWeights(); if (!m.geometry.attributes.normal) m.geometry.computeVertexNormals(); }
    const b = gltf.fwBewegung ||= bake(root, l0.skeleton, l0.bindMatrix, gltf.animations, meta.stab); this.spur = b.spur; this.fuss = b.fuss; this.clips = b.clips; this.bones = b.texture;
    const c = b.clips, pick = (...k) => { for (const x of k) if (c[x]) return c[x]; return Object.values(c)[0]; };
    this.idle = pick('idle'); this.walk = pick('walk', 'idle'); this.attack = pick('attack', 'idle'); 
    // Spielarten: attack, attack2, attack3 ... Fehlt eine Gruppe, gilt die nächstliegende; alte Figuren laufen also unverändert
    const all = (n, or) => { const l = []; for (let i = 1; i < 10; i++) { const x = c[n + (i > 1 ? i : '')]; if (x) l.push(x); } return l.length ? l : or; };
    this.idles = all('idle', [this.idle]); this.readies = all('ready', null); this.walks = all('walk', [this.walk]); this.runs = all('run', null); this.swings = all('attack', [this.attack]); this.deaths = all('death', [this.idle]); this.death = this.deaths[0]; this.cheers = all('victory', null);
    const sp = meta.speed || {}, hf = meta.hit || {}, ws = meta.walkSpeed || c.walk?.clip?.userData?.speed || 2; for (const k in c) { c[k].speed = sp[k] || ws; c[k].hit = hf[k] || meta.hitFrac || .4; }
    this.runFrom = this.runs ? (this.walks[0].speed + this.runs[0].speed) * .5 : 1e9;
    this.react = { hit: all('hit', []), hithard: all('hithard', []), block: all('block', []) }; for (const k in meta.deathLand) if (c[k]) c[k].land = meta.deathLand[k];
    this.cast = pick('cast', 'attack', 'idle'); this.ult = pick('ult', 'cast', 'attack', 'idle');
    const box = new THREE.Box3().setFromObject(root); this.height = meta.height || Math.max(.5, box.max.y); this.schild = SCHILD[this.datei] || this.height; this.radius = Math.max(this.height * .75, .9, -box.min.x, box.max.x, -box.min.z, box.max.z);      // lange Körper (Reiter, Vierbeiner) verschwinden sonst am Bildrand
    this.lang = LANG.test(name); this.walkSpeed = meta.walkSpeed || c.walk?.clip?.userData?.speed || 2; this.maxRate = meta.maxRate || 9; this.hitFrac = meta.hitFrac || .4; this.muzzle = meta.muzzle || [0, this.height * .7, .5];
    const src = Array.isArray(l0.material) ? l0.material[0] : l0.material;
    if (!src.userData.fwKompakt) { src.userData.fwKompakt = true; const neu = new Map(); for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap']) { const t = src[k]; if (!t) continue; t.anisotropy = 4; if (!neu.has(t)) neu.set(t, kompakt(null, t, 512, k === 'normalMap' ? 'normal' : GLANZ_HALB && /^(rough|metal)/.test(k) ? 'glanz' : 'farbe')); src[k] = neu.get(t); } }
    this.uniforms = { uBones: { value: b.texture }, uBonesInv: { value: b.inv }, uUnitH: { value: this.height }, uGlut: { value: new THREE.Vector2(0, FLACKERN[name] ?? 0) } };
    this.material = createUnitMaterial({ map: src.map, normalMap: src.normalMap, ormMap: src.roughnessMap || src.metalnessMap, emissiveMap: src.emissiveMap, uniforms: this.uniforms, roughness: src.roughness, metalness: src.metalness, doubleSided: src.side === THREE.DoubleSide, hero: this.hero, federn: { HU_Footman: .7, HU_Crossbow: 2 }[name] ?? (/^HU_/.test(name) ? 1.3 : 0) });
    if (src.normalScale) this.material.normalScale.copy(src.normalScale);
    this.depth = createUnitDepthMaterial(this.uniforms);
    this.geo = [l0.geometry, l1.geometry, l2.geometry]; this.fine = l2 !== l1;      // fine = neue Figur mit drei Stufen
    this.tris = this.geo.map(g => (g.index ? g.index.count : g.attributes.position.count) / 3);
    const cap = this.hero ? 24 : CAP, netze = new Map(), dunkel = g => { if (!netze.has(g)) { let d = DUNKEL.get(g); if (!d) { d = schattenNetz(g); if (g.userData.fwKlein) d.userData.fwKlein = true; } figurKleinSofort(d); netze.set(g, d); } return netze.get(g); }; for (const g of new Set(this.geo)) kurz(g); root.traverse(o => { if (o.isSkinnedMesh) figurKleinSofort(o.geometry); });
    // Feine Figur: beliebig viele Stufen mit bekannter Abweichung (extras.fehlerMm, in mm; ab 100 nur für den Schatten, tools/fehlermm.mjs schreibt sie). Gewählt wird nach Bildpunkten, nicht nach fester Entfernung
    const f = []; root.traverse(o => { const n = o.isSkinnedMesh ? [o.userData.fehlerMm, o.geometry.userData.fehlerMm].filter(v => v !== undefined) : [], e = n.length ? Math.max(...n) : undefined; /* stehen zwei Werte in der Datei, gilt der größere */ if (e !== undefined) f.push({ geo: o.geometry, err: e < 100 ? e / 1000 : Infinity, tri: o.geometry.index.count / 3 }); });
    this.lod = null; if (f.length > 1) { f.sort((a, b) => b.tri - a.tri); for (const x of f) { kurz(x.geo); x.bild = new Layer(x.geo, this.material, cap); x.schatten = new Layer(x.tri < 2e4 ? dunkel(x.geo) : x.geo, shadowBase, cap, true, this.depth); } this.lod = f; this.sh = f.length - 1; if (!meta.doppelseitig) this.material.side = THREE.FrontSide; this.layers = f.flatMap(x => [x.bild, x.schatten]); }
    else this.layers = [new Layer(l0.geometry, this.material, cap), new Layer(l1.geometry, this.material, cap), new Layer(dunkel(l2.geometry), shadowBase, cap, true, this.depth), ...(this.fine ? [new Layer(l2.geometry, this.material, cap)] : [])];      // alte Figuren mit festen Stufen
    if (UMRISS && this.hero) { this.umrissStoff = createUnitOutlineMaterial(this.uniforms); const g = this.lod ? this.lod.findLast(x => x.err < Infinity).geo : l1.geometry; this.umriss = new Layer(g, this.umrissStoff, cap); this.umriss.mesh.renderOrder = 20; this.umriss.mesh.receiveShadow = false; this.layers.push(this.umriss); }
    // Durchscheinende Teile (Geisterbänder): ein kleines eigenes Netz, nach der Arena weich darüber gezeichnet, ohne Schatten
    if (geist) { this.geistStoff = createUnitGhostMaterial(this.uniforms, src.map, src.roughnessMap || src.metalnessMap); this.geist = new Layer(geist.geometry, this.geistStoff, cap); this.geist.mesh.renderOrder = 6; this.geist.mesh.receiveShadow = false; this.layers.push(this.geist); }
    for (const l of this.layers) l.mesh.userData.reichweite = Math.max(this.height * 1.15, this.radius);      // so weit kann ein Schatten vom Standort reichen (m), für lichtsparen.js
  }
  dispose() { this.layers.forEach(l => l.dispose()); this.material.dispose(); this.umrissStoff?.dispose(); this.geistStoff?.dispose(); this.depth.dispose(); this.bones.dispose(); this.geo.forEach(g => g.dispose()); for (const k of ['map', 'normalMap', 'roughnessMap', 'emissiveMap']) this.material[k]?.dispose(); }
}

// Shader-Fassung einer Figur: h Held, l mit Leuchtbild, d doppelseitig, f Federn. Die Fassungen der Figuren, die erst im Lauf der Partie laden, entstehen schon hinter dem Ladebild (crowd.fassungen),
// sonst hält ihr erstes Bild die Partie rund 50 ms an. tests/render/fassungen.mjs vergleicht die beiden Listen mit den Dateien.
export const LEUCHTET = /^(BH_.*|TS_TidePriestess|EL_(RootRam|ThornWeaver)|OR_(Berserker|Ogre)|SU_FireTotem|UN_(CoffinThrower|CryptColossus|GraveGhoul|Necromancer)|HE_(Batur|Gaoler|GraveKing|Mourner|StormMage|Warlord|MothSeer|Nara|Tarek|WarPriest))$/;
export const DOPPELT = /^(BH_(AmberCaller|Axeman|HornArcher|MaskWarrior|OxRider)|DF_(HyenaWarrior|SaltCaller|TuskThrower|WolfBlade)|HE_(Anchor|Batur|Haldor|Hekka|Iva|Rauk|MothSeer|Nara|Tarek|Varga|WarPriest)|HU_Cannon)$/;
export const GEISTER = /^UN_CoffinThrower$/;      // Figuren mit dem durchscheinenden Netz GEIST
const kennung = (name, l, d) => (name.startsWith('HE_') ? 'h' : '') + (l ? 'l' : '') + (d ? 'd' : '') + (name.startsWith('HU_') ? 'f' : '');
const ERSTE = { HU_: 'HU_Footman', OR_: 'OR_Warrior', EL_: 'EL_BarkGuard', UN_: 'UN_GraveGuard', BH_: 'BH_MaskWarrior', TS_: 'TS_ShieldSoldier', DF_: 'DF_HyenaWarrior' };      // der Fußsoldat jedes Volks, springt ein, solange eine Figur noch lädt
const WAR = 4;      // so lange bleibt nach dem letzten Schlag die Kampfhaltung (s)
const row = (c, t) => { let u = t / c.dur; u = c.loop ? u - Math.floor(u) : u < 0 ? 0 : u > 1 ? 1 : u; return c.start + u * c.frames; };
const wuchs = r => { if (r.age >= .3 || r.dead >= 0) return 1; const k = r.age / .3; return .4 + .6 * k * (2 - k); };      // neu Erschienene wachsen in 0,3 s auf
const hash = i => { const x = Math.imul(i ^ 0x9e3779b9, 0x85ebca6b); return ((x ^ (x >>> 13)) >>> 0) / 4294967296; };

class Rec {
  reset(id, type, u) {
    this.id = id; this.t = type; this.team = u.team; this.slot = u.slot; this.kind = u.kind; this.x = u.x; this.z = u.z; this.y = 0; this.yaw = Math.atan2(u.dx, u.dz); this.speed = 0;
    const h = hash(id), h2 = hash(id * 7 + 3); this.a = type.idles[Math.floor(hash(id * 19 + 1) * type.idles.length)]; this.ta = h * this.a.dur; this.b = null; this.tb = 0; this.blend = 0; this.fade = 1; this.rate = 1;
    this.v = hash(id * 31 + 11); this.war = 0; this.scan = hash(id * 23 + 5) * .4; this.rest = 0; this.last = null; this.wait = hash(id * 17 + 9) * .45; this.pose = null; this.gait = null;
    this.seq = u.attackSeq; this.cseq = u.castSeq || 0; this.act = 0; this.e = 0; this.hitAt = .4; this.r2 = 1;
    this.flash = 0; this.age = 0; this.dead = -1; this.scale = (type.hero ? 1.26 : .93 + h2 * .14) * type.groesse; this.tone = type.hero ? 1.04 : .87 + h * .23; this.pace = .9 + h2 * .2; this.lean = type.hero ? 0 : (hash(id * 13 + 5) - .5) * .6; this.look = this.lean; this.swing = id & 1; this.fern = this.wy = this.sp = 0; this.spD = null; this.dark = 1;      // nie zwei im gleichen Takt, Blick bis 17 Grad versetzt
    // fester Platz neben dem Rasterpunkt der Regeln (nur Anzeige): löst Reihen auf, höchstens 0,55 Radien, damit Ring, Lebensbalken und Treffer passen
    { const w = hash(id * 37 + 13) * 6.2832, d = type.hero ? 0 : (.25 + .3 * hash(id * 41 + 7)) * (u.radius || .5); this.dx = Math.cos(w) * d; this.dz = Math.sin(w) * d; } this.gegner = 0; this.nahe = 99; this.aus = 1;      // aus: wie lange er ausholt, bevor der Schlag fällt; der Treffer bleibt auf die Millisekunde gleich
   
    this.taumel = 0; this.flut = null; this.tint = 0; this.tintS = 0; this.tintT = 0; this.stamp = 0; this.sel = false; this.sx = this.sy = 0; this.vis = false; this.hpShow = u.hp / u.maxHp; this.lastHp = u.hp; this.t0 = 0; this.r1 = 1; this.hitT = 0; this.weg = 0; this.u = u; this.end = null; rest(this); this.cheer = false; this.running = false; this.warPose = false;
    return this;
  }
  play(clip, fade) { if (this.a === clip && clip.loop) return; this.b = this.a; this.tb = this.ta; this.blend = 1; this.fade = 1 / fade; this.a = clip; this.ta = 0; }
}

// ?nachladen=nein lädt alle Figuren vor dem Spiel
// ?volleglanzbilder: Rauheit und Metall in voller Größe, zum Vergleichen
const GLANZ_HALB = !/[?&]volleglanzbilder\b/.test(globalThis.location?.search || '');
const WAHL = /[?&]nachladen=(ja|nein)/.exec(globalThis.location?.search || '')?.[1];
export function createCrowd({ scene, renderer = null, camera = null, heightAt, base = new URL('../../assets/units/', import.meta.url).href, quality = 'high' }) {
  const types = new Map(), loading = new Map(), recs = new Map(), corpses = [], pool = [];
  const group = new THREE.Group(); group.name = 'einheiten'; group.matrixAutoUpdate = false; scene.add(group);
  const loader = gltfLoader(), dateien = new Map();      // Figuren, die mehrere Einheiten zeigen, liegen nur einmal im Speicher
  const vorrat = new Map(), ausVorrat = f => { const b = vorrat.get(f); vorrat.delete(f); return b && entpackt(new Response(b)).then(d => loader.parseAsync(d, base)).catch(() => loader.loadAsync(base + f + '.glb')); };      // vorgeholte, noch gepackte Dateien
  const marken = /[?&]marken\b/.test(location.search) ? createMarken(scene) : null;   // Warndreieck über geliehenen Figuren, nur zum Prüfen
  const proben = new Map(), weiss = new THREE.DataTexture(new Uint8Array(4), 1, 1); weiss.colorSpace = THREE.SRGBColorSpace; weiss.needsUpdate = true;
  let stamp = 0, lodPx = 125;
  const PL = new Float32Array(20), M = new THREE.Matrix4(), LI = new Float32Array(5), sicht = [], nah = (a, b) => a.fern - b.fern; let sonne = null;
  const dress = t => { t.material.envMap = crowd.env; t.material.envMapIntensity = crowd.env ? crowd.envK : 1.15; t.material.needsUpdate = true; };
  const register = (name, gltf, meta) => { const t = new UnitType(name, gltf, meta); t.layers.forEach(l => group.add(l.mesh)); types.set(name, t); if (crowd?.env) dress(t); return t; };
  // Scheitert ein Laden (Leitung weg, Datei hängt), darf die Figur nicht für den Rest der Partie fehlen: nach 4, 8, 16 ... höchstens 60 Sekunden noch einmal, bis sie da ist.
  // Nach acht Versuchen fragt nur noch jede neue Einheit nach. Eine neue Partie beginnt von vorn.
  const FRIST = 90000, fehl = new Map(); let runde = 0;
  // Zum Messen: welche Figur lädt gerade, seit wann und wie weit (crowd.laedt), und wie viele Sekunden eine geliehene Figur höchstens stand (crowd.stats.leihe je Einheit)
  const laedt = new Map(), stand = (n, w) => { const a = laedt.get(n); if (a) a.wo = w; };
  const frist = p => { let uhr; return Promise.race([p, new Promise((_, no) => { uhr = setTimeout(() => no(new Error('Zeit um beim Laden')), FRIST); })]).finally(() => clearTimeout(uhr)); };
  function nochmal(name) { const n = (fehl.get(name)?.n || 0) + 1, w = Math.min(60000, 2000 * 2 ** n), da = runde; loading.delete(name); fehl.set(name, { n, ab: performance.now() + w - 50 }); if (n < 9) setTimeout(() => da === runde && istSanft() && crowd.loadType(name), w); }
  const dummy = name => { const d = dummyModel(name, HEIGHTS[name] || (name.startsWith('HE_') ? 2.45 : 1.9)); return register(name, d, d.meta); };
  // Netze, Bewegungstafel und kleine Bilder einer Figur auf die Karte legen, ein Teil je Bild. Sonst geschieht das beim ersten Auftritt, alles auf einmal
  let boden = null;
  function buehne() {
    if (boden) return boden; const s = new THREE.Scene(), c = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); c.layers.enableAll();
    s.overrideMaterial = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, vertexShader: 'attribute vec4 skinIndex, skinWeight, iA, iB, iC, iD, iE; void main(){ gl_Position = vec4(2., 2., 2., 1.) + 1e-9 * (vec4(position, 1.) + vec4(normal, 0.) + vec4(uv, 0., 0.) + skinIndex + skinWeight + iA + iB + iC + iD + iE); }', fragmentShader: 'void main(){ gl_FragColor = vec4(0.); }' });
    return boden = { s, c, rt: new THREE.WebGLRenderTarget(4, 4) };
  }
  // ---------- Netzstufen erst bei Bedarf ----------
  // Eine feine Figur hat bis zu 14 Netze, gebraucht werden meist drei. Vorab kommen nur die Stufen der Spielkamera und ein Schattennetz auf die Karte.
  // Fehlt eine Stufe, zeichnet die nächstliegende ein oder zwei Bilder lang mit, währenddessen geht die richtige hoch.
  const wunsch = new Set(), JE_BILD = 3e6, da = l => l.da, groesse = l => { let s = 0; const g = l.mesh.geometry; for (const a of [g.index, g.attributes.position]) if (a) s += a.array.byteLength * (a === g.index ? 1 : 2.4); return s; };
  function sparsam(t, spaet) {
    if (!t.lod || !renderer) return; const l = t.lod, F = crowd.fein, k = stufeBei(t, renderer.domElement.height * 1.45 / 30), n = stufeBei(t, renderer.domElement.height * 1.45 / 16); for (const x of t.layers) x.da = false;
    if (spaet) (l.find(x => x.tri < 35000 && x.err < Infinity) || l[0]).bild.da = true; else for (let i = n; i <= k; i++) l[i].bild.da = true;
    (l.find(x => x.tri <= F.schattenMax) || l.at(-1)).schatten.da = true;
    for (const x of t.layers) x.bleibt = x.da;
  }
  /** die gewünschte Schicht, oder die nächstliegende, die schon da ist */
  let takt = 0;      // zählt die Aufrufe von crowd.raeume, etwa einer je Sekunde
  function vorhanden(t, i, art) {
    const l = t.lod, x = l[i][art]; x.takt = takt; if (x.da) return x; if (!istSanft()) { x.da = true; return x; } wunsch.add(x);
    for (let d = 1; d < l.length; d++) for (const y of [l[i + d], l[i - d]]) if (y?.[art].da && (y.err < Infinity || art === 'schatten')) { y[art].takt = takt; return y[art]; } x.da = true; return x;
  }
  function erfuelle() { let s = 0; for (const l of wunsch) { const n = groesse(l); if (s && s + n > JE_BILD) break; s += n; wunsch.delete(l); if (!l.mesh.parent) continue; anlegen(l); l.da = true; } }
  const RUHE = 25;      // so viele Sekunden muss etwas ungenutzt sein, bevor es von der Karte geht
  /** Netzstufen, die lange niemand gezeichnet hat (meist die ganz feinen nach dem Heranzoomen), wieder von der Karte nehmen. Sie bleiben im Arbeitsspeicher und kommen bei Bedarf zurück.
   *  Schichten, die sich Punkte teilen, gehen nur zusammen: three.js löscht mit einem Netz alle seine Puffer */
  function duenne(t) {
    if (!t.lod || t.nutzer) return 0; const fest = l => l.bleibt || l === t.umriss || takt - (l.takt ?? -1e9) < RUHE, teile = l => { const g = l.mesh.geometry; return [g.index, ...KEEP.map(k => g.attributes[k])].filter(Boolean).map(a => a.isInterleavedBufferAttribute ? a.data : a); };
    let weg = t.layers.filter(l => l.da && l.takt !== undefined && !fest(l)); if (!weg.length) return 0;
    for (let n = -1; n !== weg.length;) { n = weg.length; const belegt = new Set(t.layers.filter(l => l.da && !weg.includes(l)).flatMap(teile)); weg = weg.filter(l => !teile(l).some(a => belegt.has(a))); }
    for (const l of weg) { l.da = false; l.mesh.visible = false; l.mesh.geometry.dispose(); } return weg.length;
  }
  const auf = f => { const vor = renderer.getRenderTarget(); try { renderer.setRenderTarget(buehne().rt); return f(); } finally { renderer.setRenderTarget(vor); } };
  /** zeichnet eine Schicht einmal ins Nichts: danach liegt ihr Netz auf der Karte */
  function anlegen(l) { const m = l.mesh, g = m.geometry, n = g.instanceCount, s = m.visible, b = buehne(); g.instanceCount = 1; m.visible = true; b.s.children = [m]; try { auf(() => renderer.render(b.s, b.c)); } finally { b.s.children = []; g.instanceCount = n; m.visible = s; } }
  async function hochladen(t) {
    const R = renderer; if (!R || !camera) return; const weg = () => !istSanft() || R.getContext().isContextLost();
    // Shader: gleiche wie bei den anderen Figuren kosten nichts, eine neue Fassung wird nebenher gebaut
    const stoffe = auf(() => R.compile({ traverse(f) { t.layers.forEach(l => f(l.mesh)); }, traverseVisible() {} }, camera, scene)), t0 = performance.now();
    for (const m of stoffe) while (!weg() && performance.now() - t0 < 5000 && R.properties.get(m).currentProgram?.isReady() === false) await naechstesBild();
    for (const b of [t.bones, t.material.map, t.material.normalMap, t.material.roughnessMap, t.material.emissiveMap]) if (b?.version > 0 && b.image) { await naechstesBild(); if (weg()) return; R.initTexture(b); }
    for (const l of t.layers.filter(da)) { await naechstesBild(); if (weg()) return; anlegen(l); }
  }
  const crowd = {
    group, types, recs, corpses, laedt, buffTints: BUFF_TINTS, missing: [], useDummies: false, env: null, autoReact: true,      // false, sobald ein anderes Modul die Trefferreaktionen auslöst (crowd.react)
    /** Spiegelungen aus der Arena für alle Figuren, auch für später geladene */
    setEnv(tex, k = 1) { crowd.env = tex; crowd.envK = k; for (const t of types.values()) dress(t); },
    /** Feine Figuren: fehlerPx = erlaubte Abweichung in Bildpunkten, budget = Dreiecke je Bild für alle Figuren, budgetSchatten = je Schattenbild, tol = zurzeit benutzte Abweichung */
    fein: { fehlerPx: .5, budget: 5e6, budgetSchatten: 1.5e6, schattenMax: 8800, tol: .5, bild: 0, schatten: 0, fest: -1, festSchatten: -1, hoechst: 0 },
    stats: { leihe: {}, units: 0, drawn0: 0, drawn1: 0, shadow: 0, tris: 0 },
    /** lädt eine Einheitenart; fehlt die Datei, steht sofort eine Ersatzfigur bereit */
    loadType(name) {
      if (types.has(name) && !types.get(name).dummy) return Promise.resolve(types.get(name));
      if (loading.has(name)) return loading.get(name); if (fehl.get(name)?.ab > performance.now()) return Promise.resolve(types.get(name) || dummy(name));
      laedt.set(name, { seit: performance.now(), wo: 'Datei' });
      const p = (async () => {
        let meta = {}, g = null;
        if (!crowd.useDummies) try {
          const f = ERSATZ[name]?.datei || FILES[name] || name; if (!dateien.has(f)) dateien.set(f, Promise.all([ausVorrat(f) || loader.loadAsync(base + f + '.glb'), fetch(base + f + '.json').then(r => r.ok ? r.json() : {}).catch(() => ({}))]));
          const [gl, r] = await frist(dateien.get(f)); g = gl; meta = r[name] || r;
        } catch (e) { dateien.delete(ERSATZ[name]?.datei || FILES[name] || name); if (!/404|fetch|load/i.test(e.message)) console.warn(name + ': ' + e.message); }
        let old = types.get(name);
        if (g) { try { stand(name, 'Netze'); await (g.fwVor ||= inStuecken(vorbereiten(g, meta))); const t = new UnitType(name, g, meta); crowd.stoff?.(t.material); sparsam(t, istSanft()); if (istSanft()) { if (crowd.env) dress(t); stand(name, 'Bilder'); await gepackt(); stand(name, 'Hochladen'); await hochladen(t).catch(e => console.warn('Hochladen ' + name + ': ' + e.message)); old = types.get(name); } t.layers.forEach(l => group.add(l.mesh)); types.set(name, t); if (crowd.env) dress(t); if (istSanft()) t.neu = 6; zurueck(name, t); fehl.delete(name); if (old) { swapType(old, t); old.dispose(); } return t; } catch (e) { dateien.delete(ERSATZ[name]?.datei || FILES[name] || name); console.warn('Modell ' + name + ' unbrauchbar: ' + e.message); } }
        if (!crowd.useDummies) nochmal(name); if (!crowd.missing.includes(name)) crowd.missing.push(name); return old || dummy(name);
      })();
      loading.set(name, p); p.finally(() => laedt.delete(name)).catch(() => {}); return p;
    },
    /** Lädt alle Einheiten. spaeter = Namen, die frühestens nach zwei Minuten auf dem Feld stehen: Sie belegen je Stück 20 bis 30 MB auf der Grafikkarte, und viele treten nie auf.
     *  Der Start wartet nicht auf sie; sie kommen in crowd.rest, und nachladen() in main.js baut sie, sobald der Ausbau absehbar ist. ?nachladen=nein lädt alles vor dem Spiel (für Bildvergleiche). */
    async load(names, onProgress, spaeter = []) {
      const alle = [...new Set(names)], da = n => types.has(n) && !types.get(n).dummy, spaet = spaeter.filter(n => alle.includes(n) && !da(n)), frueh = alle.filter(n => !spaet.includes(n)); let done = 0; crowd.rest = [];
      const hole = async list => { const next = async () => { while (list.length) { const n = list.shift(); await crowd.loadType(n); done++; onProgress?.(done / alle.length, n); await new Promise(r => setTimeout(r)); } }; await Promise.all([next(), next(), next()]); };
      await hole(frueh); if (!spaet.length) return;
      if (WAHL !== 'nein') { crowd.rest = spaet; onProgress?.(1, ''); } else await hole(spaet);
    },
    rest: [],
    /** holt die Dateien einer Figur schon in den Arbeitsspeicher, ohne sie auszupacken oder auf die Karte zu legen: später geht das Laden dann schnell */
    async vorholen(name) { const f = ERSATZ[name]?.datei || FILES[name] || name; if (loading.has(name) || dateien.has(f) || vorrat.has(f)) return; try { const r = await fetch(base + f + '.glb', { priority: 'low' }); if (r.ok) vorrat.set(f, await r.arrayBuffer()); } catch { /* lädt später wie immer */ } },
    /** vor dem Vorwärmen: für jede Fassung, die später kommt und noch niemand trägt, ein leeres Netz mit diesem Werkstoff. Es wird hinter dem Ladebild einmal gezeichnet und bleibt danach unsichtbar */
    fassungen(namen) {
      const da = new Set([...types].filter(([, t]) => !t.dummy).map(([n, t]) => kennung(n, !!t.material.emissiveMap, t.material.side === THREE.DoubleSide)));
      for (const n of namen) {
        const l = LEUCHTET.test(n), d = DOPPELT.test(n), k = kennung(n, l, d); if (da.has(k) || proben.has(k)) continue;
        const held = n.startsWith('HE_'), v = [...types].find(([m, t]) => !t.dummy && t.hero === held && m.slice(0, 3) === n.slice(0, 3)) || [...types].find(([, t]) => !t.dummy && t.hero === held); if (!v) continue;
        const t = v[1], a = t.material, s = createUnitMaterial({ map: a.map, normalMap: a.normalMap, ormMap: a.roughnessMap, emissiveMap: l ? weiss : null, uniforms: t.uniforms, roughness: a.roughness, metalness: a.metalness, doubleSided: d, hero: held, federn: n.startsWith('HU_') ? 1.3 : 0 });
        crowd.stoff?.(s); const p = { material: s }; if (crowd.env) dress(p);
        const m = new THREE.Mesh((t.layers.find(x => x.da && !x.mesh.castShadow) || t.layers[0]).mesh.geometry, s); m.name = 'probe-' + k; m.renderOrder = VORN; m.frustumCulled = false; m.matrixAutoUpdate = false; m.visible = false; m.receiveShadow = true; group.add(m); proben.set(k, m);
      }
      if (!proben.has('geist') && namen.some(n => GEISTER.test(n)) && ![...types.values()].some(t => t.geist)) {
        const t = [...types.values()].find(t => !t.dummy); if (!t) return;
        const m = new THREE.Mesh((t.layers.find(x => x.da && !x.mesh.castShadow) || t.layers[0]).mesh.geometry, createUnitGhostMaterial(t.uniforms, t.material.map, t.material.roughnessMap)); m.name = 'probe-geist'; m.renderOrder = 6; m.frustumCulled = false; m.matrixAutoUpdate = false; m.visible = false; group.add(m); proben.set('geist', m);
      }
    },
    /** nach dem Vorwärmen: die leeren Netze gehen, ihre Werkstoffe bleiben ohne Bilder zurück und halten nur das fertige Programm fest */
    fassungenFertig() { for (const m of proben.values()) if (m.parent) { m.removeFromParent(); const s = m.material; s.map = s.normalMap = s.roughnessMap = s.metalnessMap = s.aoMap = null; m.geometry = new THREE.BufferGeometry(); } },
    /** noch hinter dem Ladebild: der kleine Shader zum Hochladen soll nicht erst mitten in der Partie entstehen */
    vorab() { const t = types.values().next().value; if (t && renderer) for (const schatten of [false, true]) { const l = t.layers.find(l => l.da && l.mesh.castShadow === schatten); if (l) anlegen(l); } },
    /** kleidet den Werkstoff jeder neuen Figur ein (Zauberlicht der Umwelt), gesetzt von view.js */
    stoff: null,
    setQuality(q) { const F = crowd.fein, u = q === 'ultra'; F.ohneBild = u; F.budget = u ? 8e6 : q === 'high' ? 5e6 : q === 'medium' ? 3e6 : 1.5e6; F.schattenMax = u ? 17000 : 8800; F.budgetSchatten = u || q === 'high' ? 1.5e6 : .8e6; if (u) q = 'high'; lodPx = q === 'high' ? 125 : q === 'medium' ? 155 : 220; },
    /** Figuren, die in der nächsten Partie fehlen, ganz freigeben (Netze, Bilder, Knochen). Erst nach dem Ende der alten Partie rufen */
    behalte(names) {
      runde++; fehl.clear(); const soll = new Set(names), da = new Set(names.map(n => ERSATZ[n]?.datei || FILES[n] || n)); crowd.clear(); for (const f of vorrat.keys()) if (!da.has(f)) vorrat.delete(f);
      for (const t of types.values()) if (t.nutzer) da.add(t.datei);
      for (const [n, t] of types) if (!soll.has(n) && !da.has(t.datei)) { types.delete(n); loading.delete(n); dateien.delete(FILES[n] || t.datei); t.dispose(); }
    },
    /** Einmal je Sekunde: gibt frei, was in dieser Partie nicht mehr gebraucht wird. `kommt` = Namen aller Figuren, die noch auftreten können (vorausschau.js).
     *  Eine Figur geht erst, wenn RUHE Sekunden lang keine mehr stand oder lag, und höchstens eine je Aufruf. Fehlt sie wider Erwarten doch, lädt loadType sie neu wie jede späte Figur */
    raeume(kommt) {
      takt++; const da = new Set(); for (const r of recs.values()) da.add(r.t); for (const r of corpses) da.add(r.t);
      const datei = new Map(); for (const t of types.values()) datei.set(t.datei, (datei.get(t.datei) || 0) + 1);
      for (const [n, t] of types) {
        if (da.has(t) || kommt.has(n) || t.dummy || t.nutzer || t.neu || datei.get(t.datei) > 1) { t.leer = 0; continue; }
        if ((t.leer = (t.leer || 0) + 1) < RUHE) continue;
        types.delete(n); loading.delete(n); dateien.delete(ERSATZ[n]?.datei || FILES[n] || n); t.dispose(); return n;
      }
      for (const t of types.values()) if (duenne(t)) return ''; return '';
    },
    clear() { recs.clear(); wunsch.clear(); corpses.length = 0; for (const t of types.values()) for (const l of t.layers) { l.n = 0; l.flush(); } },
    get: id => recs.get(id),
    /** Trefferreaktion von außen: name = hit1, hit2, hithard, block1, block2. Läuft nur, wenn die Figur gerade nicht schlägt und nicht geht; liefert true, wenn sie spielt */
    react(id, name, rate = 1) { const r = recs.get(id), c = r?.t.clips[name]; if (!c || r.act || r.speed > .7) return false; r.play(c, .02); r.act = 3; r.rate = rate; r.war = WAR; return true; },
    /** Ursprung der Zauber (Stab oder Hand) in der jetzigen Bewegung (nur Figuren mit "stab" in ihrer .json), sonst null */
    stab(id, out) {
      const r = recs.get(id), S = r?.t.spur; if (!S) return null; const lies = (c, t, k) => { const u = row(c, t), i = Math.min(Math.floor(u), c.start + c.frames - 1), f = u - i; return S[i * 3 + k] + (S[i * 3 + 3 + k] - S[i * 3 + k]) * f; }, b = r.b ? r.blend : 0;
      const p = [0, 1, 2].map(k => { const a = lies(r.a, r.ta, k); return b > 0 ? a + (lies(r.b, r.tb, k) - a) * b : a; }), s = Math.sin(r.yaw), c = Math.cos(r.yaw); return out.set(r.x + (p[0] * c + p[2] * s) * r.scale, r.y + p[1] * r.scale, r.z + (p[2] * c - p[0] * s) * r.scale);
    },
    /** Stelle i, an der die Figur den Boden berührt, in der jetzigen Bewegung: x, z in der Welt, y Höhe über dem Stand (standfuss.js) */
    fuss(r, i, out) {
      const S = r.t.fuss, p = S.p, K = S.n, m = r.b && r.blend > 0 ? r.blend * r.blend * (3 - 2 * r.blend) : 0; let u = row(r.a, r.ta), z = Math.min(Math.floor(u), r.a.start + r.a.frames - 1), f = u - z, o = (z * K + i) * 3, q = o + K * 3;
      let x = p[o] + (p[q] - p[o]) * f, y = p[o + 1] + (p[q + 1] - p[o + 1]) * f, t = p[o + 2] + (p[q + 2] - p[o + 2]) * f;
      if (m > 0) { u = row(r.b, r.tb); z = Math.min(Math.floor(u), r.b.start + r.b.frames - 1); f = u - z; o = (z * K + i) * 3; q = o + K * 3; x += (p[o] + (p[q] - p[o]) * f - x) * m; y += (p[o + 1] + (p[q + 1] - p[o + 1]) * f - y) * m; t += (p[o + 2] + (p[q + 2] - p[o + 2]) * f - t) * m; }
      const w = r.yaw + r.look, s = Math.sin(w), c = Math.cos(w), g = out.g = r.scale * wuchs(r); out.x = r.x + r.ox + (x * c + t * s) * g; out.y = y * g; out.z = r.z + r.oz + (t * c - x * s) * g; return out;
    },
    /** Startpunkt eines Geschosses in der Welt */
    muzzle(id, out) { const r = recs.get(id); if (!r) return null; if (r.t.spur) return crowd.stab(id, out); const m = r.t.muzzle, s = Math.sin(r.yaw), c = Math.cos(r.yaw); return out.set(r.x + (m[0] * c + m[2] * s) * r.scale, r.y + m[1] * r.scale, r.z + (m[2] * c - m[0] * s) * r.scale); },
    /** Höhe und Abstand zur Front, auf der die Flut eine Figur trägt; setzt view.js, solange Wasser da ist: { front, pegel } */
    flut: null,
    handle(e) {
      switch (e.type) {
        case 'hit': { const r = recs.get(e.target); if (r) { if (!e.wucht) r.flash = Math.max(r.flash, e.crit ? 1 : .55); if (crowd.autoReact && r.t.readies) { const q = Math.random(); if (e.crit) crowd.react(e.target, 'hithard'); else if (q < .7) crowd.react(e.target, q < .2 ? 'block1' : q < .4 ? 'block2' : q < .55 ? 'hit1' : 'hit2', .9 + q * .3); } } break; }
        case 'heal': break;
        case 'cast': { const r = recs.get(e.id); if (r) startCast(r, e.key, e.telegraph || .25); break; }
        case 'death': { let r = recs.get(e.id); if (!r) return; if (e.flut) { recs.delete(e.id); if (crowd.flut) fortgespuelt(r); else release(r); break; } recs.delete(e.id); r.dead = 0; if (e.x !== undefined) { r.x = e.x + r.dx; r.z = e.z + r.dz; } { const c = fall(r, r.t.deaths, r.hf || .3); r.end = c; r.play(c, .08); } r.act = 0; r.rate = .92 + Math.random() * .16; r.tintT = 0; r.u = null; corpses.push(r); if (corpses.length > 130) release(corpses.shift()); break; }
      }
    },
    maxBodies: 72, onLand: null, onDrop: null,
    /** Trefferbewegung, wenn das Modell eine hat und die Figur gerade steht. Nie über einen eigenen laufenden Schlag. */
    reactClip(r, name) { const l = r.t.react[name].length ? r.t.react[name] : r.t.react.hit; if (!l.length || r.act >= 2 || r.act === 1 && r.e < r.hitAt + .12 || r.speed > .6) return; r.play(l[(Math.random() * l.length) | 0], .05); r.act = 3; r.e = 0; r.rate = 1; r.war = WAR; },
    /** ein Bild: Sim-Zustand -> Instanzdaten. bridgeTurn = Drehung der Scheibe seit dem letzten Bild (rad) */
    update(sim, alpha, dt, camera, pxH, bridgeTurn = 0) { geistZeit.value += dt;
      stamp++; A.alpha = alpha; A.dt = dt; A.sim = sim;
      M.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); const e = M.elements;
      for (let i = 0; i < 5; i++) { const s = i & 1 ? 1 : -1, w = i >> 1, a = e[3] + s * e[w], b = e[7] + s * e[4 + w], c = e[11] + s * e[8 + w], d = e[15] + s * e[12 + w]; const l = Math.sqrt(a * a + b * b + c * c); PL[i * 4] = a / l; PL[i * 4 + 1] = b / l; PL[i * 4 + 2] = c / l; PL[i * 4 + 3] = d / l; }
      if (!sonne?.parent) { sonne = null; scene.traverse(o => { if (!sonne && o.isDirectionalLight && o.castShadow) sonne = o; }); }
      // Wie weit ein Schatten in Richtung jeder Bildkante wandert, je Meter Höhe des Werfers
      if (sonne) { const a = sonne.position, b = sonne.target.position, y = Math.max(a.y - b.y, 1e-3), lx = (b.x - a.x) / y, lz = (b.z - a.z) / y; for (let i = 0; i < 5; i++) LI[i] = Math.max(0, PL[i * 4] * lx - PL[i * 4 + 1] + PL[i * 4 + 2] * lz); }
      A.cx = camera.position.x; A.cy = camera.position.y; A.cz = camera.position.z; A.px = pxH * camera.projectionMatrix.elements[5] * .5;
      glutZeit = (glutZeit + dt) % 3600;
      for (const t of types.values()) { for (const l of t.layers) l.n = 0; t.uniforms.uGlut.value.x = glutZeit; }
      crowd.stats.units = 0;
      { const F = crowd.fein, B = F.jetzt = F.budget * (F.ohneBild ? 1 : Math.min(1, Math.pow(1080 / Math.max(pxH, OHNEDECKEL ? 0 : F.hoechst), 1.65))); F.tol = Math.min(16, Math.max(F.fehlerPx, F.bild > B ? F.tol * Math.min(1.5, F.bild / B) : F.bild < B * .75 ? F.tol * .985 : F.tol));      // zu viel: sofort gröber, Platz frei: langsam feiner
        for (const t of types.values()) if (t.lod) { const n = t.shN || 0; let k = 0; if (t.lod.at(-1).err === Infinity && F.schattenMax < 1e4) k = t.lod.length - 1; while (k + 1 < t.lod.length && (t.lod[k].tri > F.schattenMax || t.lod[k].tri * F.nS > F.budgetSchatten)) k++; if (k > t.sh || k + 1 < t.sh || !n) t.sh = n ? k : t.lod.length - 1; if (F.festSchatten >= 0) t.sh = Math.min(F.festSchatten, t.lod.length - 1); } }
      if (sim) sim.units.forEach(each);
      recs.forEach(sweep);
      const c = bridgeTurn ? Math.cos(bridgeTurn) : 1, s = bridgeTurn ? Math.sin(bridgeTurn) : 0, br = sim?.bridge;
      let lying = 0, oldest = null; for (const r of corpses) if (r.sink < 0) { lying++; if (!oldest || r.dead > oldest.dead) oldest = r; } if (lying > crowd.maxBodies && oldest.dead > 2) oldest.sink = 0;
      for (let i = 0; i < corpses.length; i++) { const r = corpses[i]; r.dead += dt; if (r.flut || crowd.flut && r.z < crowd.flut.front - 2) { if (!treibt(r, dt)) { corpses[i] = corpses[corpses.length - 1]; corpses.pop(); i--; release(r); } continue; } if (r.sink >= 0) r.sink += dt; else if (r.dead > r.end.dur + LIE) r.sink = 0;
        if (r.sink > SINK || r.cy < -24) { corpses[i] = corpses[corpses.length - 1]; corpses.pop(); i--; release(r); continue; }
        if (bridgeTurn && br && onTurntable(r.x, r.z, br.c, br.s)) { const x = r.x * c - r.z * s; r.z = r.x * s + r.z * c; r.x = x; r.yaw -= bridgeTurn; }
        const was = r.drop; if (slide(r, dt, br)) crowd.onLand?.(r); if (r.drop && !was) crowd.onDrop?.(r); spring(r, dt); advance(r, dt); const k = Math.max(0, r.sink) / SINK; r.y = r.drop ? r.cy : heightAt(r.x, r.z) + r.cy; write(r, r.y - k * k * r.t.height * .34, 1 - .28 * Math.min(1, r.dead / 5) - k * .35); }
      marken?.leer(); sicht.sort(nah); for (const r of sicht) fill(r); sicht.length = 0; if (wunsch.size) erfuelle();
      // Eine neue Figur wirft einige Bilder lang einen Schatten der Größe null: so entsteht ihr Schattenstoff jetzt und nicht erst bei ihrem Auftritt im Gefecht
      for (const t of types.values()) if (t.neu > 0) { t.neu--; const l = t.layers.find(x => x.mesh.castShadow && x.da); if (l && !l.n) { l.data.fill(0, 0, STRIDE); l.data[1] = -1e4; l.n = 1; } }
      if (marken) { marken.fertig(); if (crowd.film) marken.mesh.visible = false; }
      const st = crowd.stats; st.drawn0 = st.drawn1 = st.shadow = st.tris = 0; const F = crowd.fein; F.bild = F.schatten = F.nS = 0;
      for (const t of types.values()) { const L = t.layers; for (const l of L) l.flush();
        if (t.lod) { t.shN = 0; t.lod.forEach((x, i) => { F.bild += x.bild.n * x.tri; F.schatten += x.schatten.n * x.tri; t.shN += x.schatten.n; if (i) st.drawn1 += x.bild.n; else st.drawn0 += x.bild.n; st.tris += (x.bild.n + x.schatten.n) * x.tri; }); st.shadow += t.shN; F.nS += t.shN; continue; }
        st.drawn0 += L[0].n; st.drawn1 += L[1].n + (L[3]?.n || 0); st.shadow += L[2].n; st.tris += L[0].n * t.tris[0] + L[1].n * t.tris[1] + (L[2].n + (L[3]?.n || 0)) * t.tris[2]; }
    },
    /** einzelne Figur für Porträt und Menü: { mesh, height, play(name), update(dt) } */
    async solo(name, team = 0) {
      const t = await crowd.loadType(name); await gepackt(); t.nutzer = (t.nutzer || 0) + 1; const l = new Layer(t.geo[0], t.material, 1), sh = new Layer(t.geo[0], shadowBase, 1, true, t.depth), d = l.data;
      let clip = t.idle, tt = 0, b = null, tb = 0, blend = 0; const c = TEAM_CLOTH[team];
      const o = { type: t, group: new THREE.Group(), height: t.height, yaw: 0, x: 0, y: 0, z: 0, speed: 1, flash: 0,
        play(n) { b = clip; tb = tt; blend = 1; clip = t.clips[n] || t.idle; tt = 0; },
        pose(n, u) { clip = t.clips[n] || t.idle; tt = u * clip.dur; blend = 0; },
        update(dt) { tt += dt * o.speed; if (!clip.loop && tt >= clip.dur) o.play('idle'); blend = Math.max(0, blend - dt * 4);
          d[0] = o.x; d[1] = o.y; d[2] = o.z; d[3] = o.yaw; d[4] = row(clip, tt); d[5] = b ? row(b, tb) : 0; d[6] = blend * blend * (3 - 2 * blend); d[7] = 1; d[8] = c.r; d[9] = c.g; d[10] = c.b; d[11] = o.flash; d[12] = 0; d[13] = 0; d[14] = 1.04; d[15] = 1; d[16] = d[17] = d[18] = d[19] = 0; sh.data.set(d); l.n = sh.n = 1; l.flush(); sh.flush(); },
        dispose() { if (!o.weg) { o.weg = true; t.nutzer--; } l.dispose(); sh.dispose(); } };
      o.group.add(l.mesh, sh.mesh); o.update(0); return o;
    },
  };
  const A = { alpha: 1, dt: 0, sim: null, cx: 0, cy: 0, cz: 0, px: 1 };
  function release(r) { r.u = null; pool.push(r); }
  function umziehen(r, b) { r.scale *= b.groesse / r.t.groesse; r.t = b; r.a = b.clips[r.a.name] || b.idle; if (r.end) r.end = b.clips[r.end.name] || b.death; r.b = null; r.blend = 0; r.gait = r.pose = r.last = null; }
  function swapType(a, b) { const f = r => { if (r.t === a) umziehen(r, b); }; recs.forEach(f); corpses.forEach(f); }
  /** Figur noch unterwegs: solange eine schon geladene DESSELBEN Volks zeigen, beim Helden den ersten Helden des Spielers. null, wenn keine da ist */
  function leihe(u, sim) {
    const gut = t => t && !t.dummy ? t : null; if (u.kind === 'hero') return gut(types.get(sim?.players?.[u.slot]?.hero));
    const volk = u.type.slice(0, 3); let l = gut(types.get(ERSTE[volk])); if (!l) for (const [n, t] of types) if (n.startsWith(volk) && gut(t)) { l = t; break; } return l;
  }
  /** die eigene Figur ist da: alle, die ihretwegen eine geliehene zeigen, ziehen um */
  function zurueck(name, b) { const w = r => { if (r.leih === name) { umziehen(r, b); r.leih = null; } }; recs.forEach(w); corpses.forEach(w); }
  function sweep(r) { if (r.stamp !== stamp) { recs.delete(r.id); release(r); } }
  function startCast(r, key, tele) { const c = key === 'R' ? r.t.ult : r.t.clips?.['cast' + String(key).toLowerCase()] || r.t.cast; r.play(c, .07); r.act = 2; r.e = 0; const hit = c.dur * c.hit; r.hitAt = Math.max(tele, .12); r.ta = Math.max(0, hit - r.hitAt * 2.2); r.t0 = r.ta; r.r1 = (hit - r.ta) / r.hitAt; r.r2 = 1.15; r.hitT = hit; }
  const pickOf = (l, x) => l[Math.floor(x * l.length) % l.length];
  function startSwing(r, u) { const S = r.t.swings, n = S.length; let k = n > 2 ? Math.floor(hash(r.id * 131 + u.attackSeq * 17) * n) : (u.attackSeq + r.swing) % n; if (n > 2 && S[k] === r.last) k = (k + 1) % n; r.hold = r.lag = 0; const c = r.last = S[k]; r.war = WAR; r.play(c, .09); r.act = 1; r.e = 0; r.hitAt = Math.max(u.attackHit || .4, .05); const hit = c.dur * c.hit, rest = Math.max(.12, (u.attackInterval || 1.4) - r.hitAt); r.t0 = 0; r.aus = 1 + .9 * hash(r.id * 29 + u.attackSeq * 53); r.r1 = hit / r.hitAt; r.r2 = Math.max(1, (c.dur - hit) / rest) * (1 + .22 * hash(r.id * 43 + u.attackSeq)); r.hitT = hit; }
  function advance(r, dt) {
    if (r.act === 3) r.ta += dt * r.rate; else if (r.act) { r.e += dt; r.ta = r.e < r.hitAt ? r.act === 1 ? r.t0 + (r.hitT - r.t0) * Math.pow(r.e / r.hitAt, r.aus) : r.t0 + r.e * r.r1 : r.hitT + (r.e - r.hitAt) * r.r2; } else r.ta += dt * r.rate;
    if (r.blend > 0) { r.blend -= dt * r.fade; if (r.b.loop) r.tb += dt; if (r.blend < 0) r.blend = 0; }
    if (r.flash > 0) { r.flash -= dt * 6.5; if (r.flash < 0) r.flash = 0; }
    r.tintS += (r.tintT - r.tintS) * Math.min(1, dt * 8);
  }
  // ---------- Die zweite Flut: staunen, fliehen, sich stemmen, fortgespült werden
  function staunt(r, u) {
    const c = r.t.clips, L = r.t, weg = r.speed > .6; r.pose = null; r.gait = null; const s = A.sim.time - A.sim.flut.t0;
    const k = weg ? c.panic || (L.runs ? pickOf(L.runs, r.v) : L.walk) : (s > 53.5 + r.v * 2 && (c.brace || c.block1)) || c.awe || pickOf(L.readies || L.idles, r.v);
    if (r.a !== k) { r.play(k, weg ? .14 : .4); r.ta = r.v * k.dur; } r.rate = weg ? Math.min(1.6, r.speed / ((k.speed || 4) * r.scale)) : k.loop ? r.pace : 0;
  }
  function fortgespuelt(r) {
    const c = r.t.clips, k = c.swept2 && r.v > .5 ? c.swept2 : c.swept || r.t.death; r.play(k, .1); r.ta = c.swept ? r.v * k.dur : 0; r.rate = .8 + r.v * .5; r.act = 0; r.tintT = 0; r.u = null; r.dead = 0; r.end = k; r.sink = -1;
    r.flut = { t: 0, D: 4 + r.v * 3, x: r.x, y: r.y, z: r.z, vx: (hash(r.id * 5) - .5) * 5, vy: 3 + 4 * hash(r.id * 7), vz: 9, spin: c.swept ? 0 : 3 + 3 * r.v, dreh: (hash(r.id * 11) - .5) * 5 }; corpses.push(r);
  }
  /** erst die Wand hinauf, dann im Wasser vor der nächsten Woge, dann weg */
  function treibt(r, dt) {
    const f = r.flut, W = crowd.flut; if (!f || !W) return false; f.t += dt; const sinkt = Math.max(0, f.t - f.D), h = r.t.height * r.scale; W.strom.schwimmt(f, Math.min(dt, .1), h * .45 + sinkt * 2.2); if (sinkt > 1.6 || f.y < -24) return false;
    r.x = f.x; r.y = f.y; r.z = f.z; r.yaw += f.dreh * dt * (f.nass ? 1 : .2); if (f.nass) r.taumel += f.spin * dt; r.age += dt; advance(r, dt); write(r, r.y, 1 - .25 * Math.min(1, f.t / f.D)); return true;
  }
  function each(u) {
    let r = recs.get(u.id); const dt = A.dt, al = A.alpha; crowd.stats.units++; const sim = A.sim;
    if (!r) {
      let t = types.get(WECHSEL[u.type] && !globalThis.FW_SCHAU && u.id % 3 === 0 && types.has(WECHSEL[u.type]) ? WECHSEL[u.type] : u.type), leih = null; if (!t || t.dummy) { crowd.loadType(u.type); leih = leihe(u, sim); t = leih || t || dummy(u.type); }
      r = (pool.pop() || new Rec()).reset(u.id, t, u); r.leih = leih ? u.type : null; r.leihS = 0; recs.set(u.id, r);
    }
    r.stamp = stamp; r.u = u; r.age += dt; if (r.leih) { r.leihS += dt; if (!(crowd.stats.leihe[r.leih] > r.leihS)) crowd.stats.leihe[r.leih] = r.leihS; }
    const nx = u.px + (u.x - u.px) * al, nz = u.pz + (u.z - u.pz) * al; r.x = nx + r.dx; r.z = nz + r.dz; r.y = heightAt(nx, nz) + sprung(r, u, dt);
    const mx = u.x - u.px, mz = u.z - u.pz, sp = Math.sqrt(mx * mx + mz * mz) / TICK; r.speed += ((sp > 14 ? 0 : sp) - r.speed) * Math.min(1, dt * 14);
    // weich drehen
    let d = Math.atan2(u.dx, u.dz) - r.yaw; d -= Math.round(d / 6.283185307) * 6.283185307; const mt = dt * 11; d *= 1 - Math.exp(-dt * 13); r.yaw += d > mt ? mt : d < -mt ? -mt : d;
    // Bewegung wählen
    if (u.castSeq !== undefined && u.castSeq !== r.cseq) { r.cseq = u.castSeq; if (r.act !== 2 || r.e > .1) startCast(r, u.castKey, .25); }
    else if (u.attackSeq !== r.seq) { r.seq = u.attackSeq; startSwing(r, u); }
    if (r.act && (r.ta >= r.a.dur || r.act === 3 && r.speed > .7 || (r.e > r.hitAt + .08 && r.speed > .7) || (u.state === 'stun' && r.act === 1))) r.act = 0;
    if (!r.act) {
      // jeder hat seine eigene Gangart, Haltung und Pause; im Gefecht tiefe Haltung mit Schild vorn
      const t = r.t; if (sim && sim.over && t.cheers && u.team === sim.winner) { if (!r.cheer) { r.wait -= dt; if (r.wait <= 0) { r.cheer = true; r.play(pickOf(t.cheers, r.v), .3); r.ta = r.v * r.a.dur * .3; r.rate = r.pace; } } }
      else if (sim && sim.flut?.ruhe) staunt(r, u);
      else if (r.speed > (r.gait ? .25 : .5)) {
        const run = r.speed / r.scale > t.runFrom * (r.running ? .85 : 1.08); if (!r.gait || run !== r.running) { const p = r.gait ? r.ta / r.a.dur : r.v; r.running = run; r.gait = pickOf(run ? t.runs : t.walks, run ? r.v : r.v * 7 % 1); r.play(r.gait, .16); r.ta = p * r.gait.dur; } else r.play(r.gait, .16);
        r.pose = null; r.rate = Math.min(t.maxRate, Math.max(.35, r.speed / (r.gait.speed * r.scale))); }
      else { r.gait = null; const war = r.war > 0 && t.readies, L = war ? t.readies : t.idles; r.rest -= dt;
        if (!r.pose || r.pose !== r.a || (r.rest <= 0 && L.length > 1) || (r.warPose !== !!war)) { const first = !r.pose; r.warPose = !!war; const q = Math.random(), ruf = war && !first && r.kind !== 'hero' && r.nahe > 3.2 && r.nahe < 9 && q < .2 && t.cheers;      // wer hinten wartet, ruft auch einmal mit erhobener Waffe
          r.pose = pickOf(ruf || L, first ? r.v * 3 % 1 : Math.random()); if (r.pose !== r.a) { r.play(r.pose, first ? .22 : .5); r.ta = first && war ? 0 : Math.random() * r.pose.dur; } r.rest = ruf ? r.pose.dur * .8 : war ? 1.4 + Math.random() * 3 : 2.5 + Math.random() * 5; if (ruf) r.ta = 0; }
        r.rate = u.state === 'stun' ? .15 : r.pace; }
    }
    // Gegner in der Nähe: Kampfhaltung schon vor dem ersten Schlag (Prüfung versetzt, jede Figur etwa zweimal je Sekunde)
    if (r.t.readies && (r.scan -= dt) <= 0) { r.scan = .4 + r.v * .2; let b = 81, n = null; for (const o of sim.units.values()) if (o.team !== u.team && o.hp > 0) { const ex = o.x - u.x, ez = o.z - u.z, q = ex * ex + ez * ez; if (q < b) { b = q; n = o; } } r.nahe = n ? Math.sqrt(b) : 99; r.gegner = n ? Math.atan2(n.x - u.x, n.z - u.z) : 0; if (b < 49) r.war = WAR; }
    if (r.war > 0) r.war -= dt; if (u.state === 'attack' || u.hp < r.lastHp - .5) r.war = WAR;
    // Zustände
    if (r.flash === 0 && u.hp < r.lastHp - .5) r.flash = .4; r.lastHp = u.hp;
    r.tintT = 0; if (u.clone) { r.tintT = .42; r.tint = crowd.buffTints.clone[0]; } const bf = u.buffs; if (bf && bf.length) for (let i = 0; i < bf.length; i++) { const b = crowd.buffTints[bf[i].id]; if (b && b[1] > r.tintT) { r.tintT = b[1]; r.tint = b[0]; } }
    // wer gerade nicht schlägt und steht, wendet sich seinem eigenen nächsten Gegner zu, höchstens 50 Grad
    let ziel = r.act === 1 || r.act === 2 ? r.lean * .4 : r.lean; if (!r.act && r.nahe < 8 && r.speed < .25 && r.kind !== 'hero') { let w = r.gegner - r.yaw; w -= Math.round(w / 6.283185307) * 6.283185307; if (w > -1.6 && w < 1.6) ziel = r.lean * .6 + Math.max(-.87, Math.min(.87, w)); }
    r.look += (ziel - r.look) * Math.min(1, dt * (r.act ? 9 : 4));
    spring(r, dt); advance(r, clipTime(r, dt));
    const fort = crowd.verborgen?.(u) ? 1 : 0; r.weg = r.age <= dt ? fort : fort ? Math.min(1, r.weg + dt * 5) : Math.max(0, r.weg - dt * 7); if (r.weg >= 1) { r.vis = false; return; }
    write(r, r.y, 1 - r.weg * .9);
  }
  function stufeBei(t, ppm) { const F = crowd.fein, l = t.lod; if (F.fest >= 0) return Math.min(F.fest, l.length - 1); const zul = (t.hero ? Math.min(F.tol, F.fehlerPx * 2) * .5 : F.tol) / ppm; let k = 0; while (k + 1 < l.length && l[k + 1].err <= zul) k++; return k; }
  const stufe = (t, ppm) => vorhanden(t, stufeBei(t, ppm), 'bild');
  /** Merkt vor, was im Bild ist oder einen Schatten ins Bild wirft */
  function write(r, y, dark) {
    if (crowd.ausblenden?.(r)) { r.vis = false; return; }   // von einer Szene ausgeblendet. Gefragt wird beim Zeichnen, damit auch Figuren fehlen, die erst in diesem Bild entstehen
    const t = r.t, rad = t.radius, cy = y + t.height * .5, x = r.x, z = r.z, fall = t.height + 2; let near = 1e9, wurf = 1e9;
    for (let i = 0; i < 5; i++) { const q = PL[i * 4] * x + PL[i * 4 + 1] * cy + PL[i * 4 + 2] * z + PL[i * 4 + 3] + rad, s = q + (sonne ? LI[i] * fall : 5); if (q < near) near = q; if (s < wurf) wurf = s; }
    r.vis = near > 0; if (wurf < 0) return;
    const dx = x - A.cx, dy = cy - A.cy, dz = z - A.cz; r.fern = Math.sqrt(dx * dx + dy * dy + dz * dz); r.wy = y; r.dark = dark; sicht.push(r);
  }
  /** schreibt die Datensätze, nahe Figuren zuerst: was sie verdecken, muss die Grafikkarte nicht berechnen */
  function fill(r) {
    const t = r.t, x = r.x, z = r.z, y = r.wy, dark = r.dark, L = t.layers;
    const sc = r.scale * wuchs(r);
    if (marken && t.ersatz && r.vis && r.dead < 0) marken.setze(x, y + t.height * sc + (t.hero ? 1.15 : .55), z, .26);
    let px = A.px * t.height / r.fern;
    const col = TEAM_CLOTH[r.team], ra = row(r.a, r.ta), rb = r.b && r.blend > 0 ? row(r.b, r.tb) : 0, bl = r.blend * r.blend * (3 - 2 * r.blend);
    const q = r.hold > 0 && r.shiver ? Math.sin(stamp * 2.6) * r.shiver : 0, wx = x + r.ox + r.hx * q, wz = z + r.oz + r.hz * q; if (r.dead >= 0) px *= .6;      // Zittern im Augenblick des schweren Schlags
    const lod = t.lod ? stufe(t, px / t.height * sc) : t.fine ? L[px >= lodPx * 2.4 ? 0 : px >= lodPx * .72 ? 1 : 3] : L[px >= (t.hero ? lodPx * .55 : lodPx) ? 0 : 1], sh = t.lod ? vorhanden(t, t.sh, 'schatten') : L[2], yaw = r.yaw + r.look;
    for (let pass = r.vis ? 0 : 1; pass < 4; pass++) { if (pass === 2 && !(r.vis && t.umriss && r.dead < 0 && !crowd.film) || pass === 3 && !(r.vis && t.geist && r.dead < 0)) continue;
      const l = pass === 3 ? t.geist : pass === 2 ? t.umriss : pass ? sh : lod; if (l.n >= l.cap) continue; if (!pass && !l.n) l.mesh.renderOrder = VORN + Math.min(r.fern, 300) * .003; const o = l.n++ * STRIDE, D = l.data;
      D[o] = wx; D[o + 1] = y; D[o + 2] = wz; D[o + 3] = yaw; D[o + 4] = ra; D[o + 5] = rb; D[o + 6] = bl; D[o + 7] = sc;
      D[o + 8] = col.r; D[o + 9] = col.g; D[o + 10] = col.b; D[o + 11] = r.flash; D[o + 12] = r.tint; D[o + 13] = r.tintS; D[o + 14] = r.tone; D[o + 15] = dark; const w = r.t.lang ? 0 : 1; D[o + 16] = r.bx * w; D[o + 17] = r.bz * w; D[o + 18] = r.tw * w; D[o + 19] = r.taumel;
    }
  }
  crowd.setQuality(quality);
  return crowd;
}
