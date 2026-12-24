# Footmen browser version: contract for everyone who builds a part

Goal: a browser game in the spirit of Footmen Wars / Footmen Frenzy that looks as close as possible to Dota 2 / Warcraft
and is above all fun. The owner's words: "extremely high quality", style is ok but "not childish and not generic".
All text the player sees is GERMAN, plain, with real umlauts. Own names and designs only, nothing from Blizzard/Valve.

Read first: game/data/kernregeln.md (rules), game/data/*.csv and match.json (values), ref/qualitaetscheck.md (art checklist),
ref/*.jpg (concept art = the benchmark; LOOK at the ones for your part), game/js/shared/map.js (arena geometry).

## Ground rules
- Repo /root/fw. `game/` is exactly what gets published: static files, plain ES modules, no bundler, no minifying, relative URLs only.
  Three.js r188 is vendored: import map maps "three" -> ./vendor/three.module.js and "three/addons/" -> ./vendor/jsm/.
- No network requests except the game's own files. No alert/confirm/prompt, no service worker, no WebRTC. Page runs in a sandboxed iframe: localStorage may throw (try/catch); fullscreen, pointer lock and audio only from a click.
- WebGL2 (WebGLRenderer). Target 60 fps at 1080p on a mid-range GPU (RX 5700 XT) with 288 soldiers + 12 heroes; must also run on laptops via quality levels low/medium/high.
- Total size of game/assets under 45 MB, units about 250-450 KB each. Textures WebP. Audio MP3.
- Allowed hosts from this machine: pypi, npm registry, raw.githubusercontent. Third-party assets only if CC0 and recorded in docs/CREDITS.md; prefer making our own.
- Edit ONLY the files you own. Need a change elsewhere? Do it through the interface below or say so in your final report. Do not run git commit/checkout/reset (the lead commits).
- The machine has 4 CPU cores, no GPU, and about ten agents share it. Chrome uses SwiftShader (slow): stop the render loop in tests and render single frames; 1280x720 is enough while iterating. Run at most one Blender or Chrome process at a time per agent, and never `pkill`/`killall`: stop only processes you started, by pid.
- tools/browser.mjs opens a page with a private server on a random port. Put your own test pages in game/dev/<part>.html and screenshots in shots/<part>/. LOOK at your screenshots with the Read tool, compare with ref/, fix, repeat. Three honest look-and-fix rounds at least for anything visual.
- Blender: /root/fw/.venv/bin/python with `import bpy` (5.3.1, Cycles CPU via addon_utils.enable('cycles'), glTF exporter). Call `bpy.ops.wm.read_factory_settings(use_empty=True)` first, then set the engine.
- Final report: under 250 words. What exists, what you verified and how, what is weak or unfinished (honest), and any interface change.

## World
Metres. three.js axes: x east, y up, z south. Origin = arena centre. Models face +Z, feet at y=0, real size in metres (human soldier about 1.9 m incl. helmet; readability allows slightly heavy heads, hands, weapons).
`dir` in the sim is a unit vector (dx,dz); render yaw = atan2(dx,dz).
Teams 0 blue NW, 1 red NE, 2 green SE, 3 yellow SW. Slot = team*3+index (0..11).

## Simulation: game/js/sim/ (deterministic, 20 ticks per second)
```js
import { loadData } from './data.js'      // loadData(fetchText) -> data (parses CSV/JSON; races, units, heroes discovered from files, never hard-coded lists)
import { createSim, TICK } from './sim.js' // TICK = 1/20
const sim = createSim({ data, seed, teamSize:1|2|3, bridge:true, players:[{slot, race:'Human', hero:'HE_Captain', name, ai:null|'easy'|'normal'|'hard'}] })
sim.tick(commands)   // advances one tick; fills sim.events (array, replaced each tick)
sim.hash()           // uint32 of the state, for desync checks
```
Lockstep multiplayer runs this on every client, so: no Math.random, no Date, no Math.sin/cos/tan/atan2/pow/exp/log/hypot (engines differ) - use js/sim/detmath.js; + - * / Math.sqrt/floor/abs/min/max are fine. No iteration order that depends on anything but insertion order.

Readable state (render/UI only read):
```
sim.tickCount, sim.time (s), sim.over, sim.winner (team)
sim.players[slot] | undefined = { slot, team, index, race, hero, name, ai, gold, tier, weapon, armor, racial, items, kills, deaths, heroKills, goldEarned,
   unitCount, unitCap, heroId, heroAlive, heroRespawnAt, barracksId, alive, costs:{Tier,Weapon,Armor,Racial,HeroItem,Hero}(null = maxed) , nextTierUnit }
sim.barracks[] = { id, slot, team, race, x, z, hp, maxHp, tier, alive, invulnerable }
sim.units  Map id -> unit { id, kind:'soldier'|'hero'|'summon', type (Name in csv; summons e.g. 'SU_FireTotem'), race, slot, team, x, z, px, pz (previous tick, for interpolation), dx, dz, radius,
   hp, maxHp, mana, maxMana, state:'idle'|'move'|'attack'|'cast'|'stun', attackSeq (counts up at every swing start), attackInterval, attackHit (s from swing start to hit), castKey, castSeq, order,
   level, xp, xpNext, cd:{Q,W,E,R} (s left), cdMax, abilityLevel:{..}, buffs:[{id,until}] (ids: haste, warcry, weaken, stun, slow, bless, sanctuary, bloodlust, ... documented in js/sim/README.md) }
sim.projectiles Map id -> { id, kind:'bolt'|'axe'|'cannonball'|'magic'|..., x,z,px,pz, h (0..1 progress), arc (m), tx,tz, team, type }
sim.zones[] = { id, kind (ability id e.g. 'HE_Shaman_R'), x, z, radius, team, start, until, dx, dz, length }
sim.bridge = { angle (rad), c, s, state:'idle'|'warn'|'turn', nextAt, warnAt, enabled }
sim.center = { team (holder or -1), share:[4] }
```
Hero abilities: heroes learn automatically (Q,W,E at 1-3, R at 6, then level ups alternate) unless the player spends points himself; keep it simple: auto.
Death: the unit leaves sim.units in that tick; the renderer plays the corpse from the event.

Events: `{type, ...}`:
spawn{id} · swing{id,target} · hit{id,target,x,z,dmg,dtype,crit} · shoot{proj,id} · impact{proj,kind,x,z,target} · death{id,utype,race,team,slot,kind,x,z,dx,dz,killer} · gold{slot,amount,x,z,reason} ·
cast{id,hero,key,x,z,tx,tz,dx,dz,radius,length,telegraph} (telegraph start) · effect{id,hero,key,x,z,tx,tz,dx,dz,radius,length,targets:[ids],points:[[x,z]..]} (the moment it lands; also each strike of multi-hit ultimates) ·
heal{target,amount} · buff{target,buff,until} · levelup{id,level} · respawn{id} · upgrade{slot,what,level} · bridge{state} · center{team} · barracksHit{id,x,z} · barracksDown{id,slot,team,x,z,by} · teamOut{team} · siege{slot,id} · finalPhase{} · streak{slot,count} · firstBlood{slot,victim} · over{winner} · denied{slot,reason} · flut{phase:'zeichen'|'horn'|'horizont'|'stille'|'panik'|'welle'|'steht'|'sinkt'|'vorbei'} (die zweite Flut, siehe game/js/sim/flut.js; `death.flut` = von der Welle genommen)

Commands `{p:slot, t, ...}`: move{ids,x,z} · amove{ids,x,z} · attack{ids,target} · stop{ids} · hold{ids} · cast{key,x,z,target} · buy{item:'Hero'|'Tier'|'Weapon'|'Armor'|'Racial'|'HeroItem'} · rally{x,z}. ids:'all' = everything the player owns, 'army' = soldiers only. Invalid commands are ignored (or `denied`).
Soldiers without orders attack-move to the centre and then toward the nearest enemy barracks on their own. Player orders win; after an order is done, soldiers left idle for 6 s rejoin the automatic push (so the game plays itself if you only watch the hero).

## Session (who drives the ticks): game/js/net/
```js
new LocalSession({sim, localSlot})     // .submit(cmd) .update(dtMs) -> runs due ticks, collects events; .alpha (0..1 interpolation); .takeEvents(); .pause(b)
new NetSession({...})                  // same interface + .status {ping, waitingFor:[names], desync}
```
Multiplayer transport is the artifact `room` capability (docs/room.d.ts); a BroadcastChannel transport with the same shape is used for local tests.

## Rendering: game/js/render/
```js
const view = await createView(canvas, { quality:'high' })            // view.js owns renderer, lights, camera, post
await view.load({ races:[...], heroes:[...], onProgress(f,label) })
view.setMatch(sim, localSlot); view.frame(alpha, dtSeconds, events)   // draws one frame
view.pick(px,py) -> { x,z, unitId|null, barracksId|null }             // screen px -> world
view.unitsInRect(x0,y0,x1,y1) -> ids
view.setSelection(ids); view.setHover(id); view.orderMarker(x,z,'move'|'attack'|'cast'); view.aim({key,hero,x,z}|null)  // ground preview of an ability
view.cam: { focus(x,z,instant), pan(dx,dz), zoom(delta), x, z, height, bounds, shake(a) }
view.project(x,y,z) -> {x,y,visible}; view.setQuality(q); view.resize(); view.stats
```
Parts: crowd.js (instanced skinned units), world.js (`createWorld({renderer,scene,quality}) -> { group, load(onProgress), update(sim,time,dt), setQuality }` arena, bridge, sky, water, props), buildings.js (barracks), vfx.js (`createVfx({scene,camera,quality}) -> { handle(event,sim), update(sim,alpha,time,dt), ring helpers }`).
Camera: FOV 38, pitch -56 deg, distance ~26-46 m, looks north (-z). Sun from upper left (direction to the light about (-0.45,0.8,0.35)), warm; cool sky fill; ACES or AgX with fixed exposure; bloom subtle.

## Unit GLB: game/assets/units/<Name>.glb   (Name from units.csv / heroes.csv, summons SU_*.glb)
- One skinned mesh node `LOD0` (soldiers about 5-8k tris, heroes 10-16k, big beasts up to 12k) and `LOD1` (about 30%), same skeleton (max 64 joints, max 4 weights), one material.
- Material textures: baseColor WebP 1024 (heroes 2048 is allowed) whose ALPHA channel is the TEAM MASK (0 = own colour, 1 = team coloured; the base colour under the mask is a neutral light grey painting, mean about 0.7, so shader does base*teamColor), normal map, ORM (R AO, G rough, B metal), optional emissive. Material name = unit name.
- Clips (30 fps, in place, names exact): idle (loop ~2 s), walk (loop, one stride cycle; extras.speed on the scene or the clip name table assets/units/manifest.json gives m/s it was authored for), attack (one swing, hit moment at 40% of the clip), death (falls and stays down, ~1.2 s), heroes also cast, ult; ranged units' attack = shot. Renderer time-stretches attack to attackInterval.
- manifest.json entry per unit (one file per unit to avoid conflicts: assets/units/<Name>.json): { "walkSpeed":m/s, "height":m, "hitFrac":0.4, "muzzle":[x,y,z] (projectile start, model space), "clips":{name:seconds} }.
- Light is not baked in, except a gentle top-bright/bottom-dark gradient and AO/curvature painting in baseColor.

## Building GLB: game/assets/buildings/<Race>_<1|2|3>.glb  (stage 1 = tier 0-1, 2 = tier 2-3, 3 = tier 4-5) and <Race>_ruin.glb
Static, footprint radius 5.5 m (stage 3 up to 6.5 m incl. rocks), height ~6 / 9 / 12 m, front (gate) toward +Z, same material layout (alpha = team mask), empties named `fire_*` (flames), `flag_*` (cloth flags attach here), `muzzle_*` (tower shot origin). 6-14k tris. Race names as in units.csv column Race.

## Style (to avoid childish or generic)
Heroic but believable proportions (7 to 7.5 heads, broad shoulders, big hands and weapons), NOT chibi. Worn steel with darkened recesses and bright edges, dents, oiled leather, heavy cloth with folds and frayed hems. Asymmetry. A few large readable forms, then medium detail, then little. No saturated plastic colours, no smooth blobs, no pure primitives visible, no outlines, no cel shading. Ground calmer and darker than every figure.
Heraldry: Humans = silver falcon with spread wings; Orcs = two crossed tusks. Humans straight and smooth, Orcs crooked and jagged.
