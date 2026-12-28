# The flood for 0.8

**Newest: `flut-fuer-stand-25.patch` (24 Dec, 11:45 UTC, md5 33881ede7b5ea3946802acf5dd11a91a). In the unpacked quellstand-25-zwischen: `patch -p1 < flut-fuer-stand-25.patch`.** Five files: arena/arena-modul.js, arena/index.js, flut/bild.js, flut/fluss.js, flut/boden.js. The switch `match.flut.an` is not touched.
- Foam: the regular net and the smooth patches at seconds 65 to 72 are gone. Foam now comes only from the calculation: at the breaking front, at walls, and in torn bursts where the current crosses bridge sides and gorge edges; it drifts off as streaks and fades unevenly. Until second 72 the water is cloudier, so sunken railings no longer show through.
- Every flame, lantern, window, candle and its light on the floor goes out where the wave has passed, not all at once at second 63, and comes back within 2.5 s after the flood.
- The dark dry wedge beside the northern barracks: low ground under 1.6 m was pressed flat for the calculation, the ramps too, so the water lay below them. Now only walls and stones are pressed flat.
- Cost: one term less in the water surface, no extra texture read there; four more reads in the foam pass of the calculation (768 x 768). Not timed.
- Seen without a graphics card: sundial at 62, 65.7, 67.2, 70, 73, 74.5, 79, 85.5, 91 (fires, lanterns and candles burning again), harbour at 62, 67, 74.5, 80. Pictures: `bilder-25/`. The other home maps were not looked at again.
- Zoom: the flood film is the widest view (84 to 103 m); a player who skips it gets at most 48 m. But nearer than 45 m the water surface reads two more textures per pixel.
- `werkzeug/`: keeps one game page open and swaps the water shaders in it, about 3 minutes per try (paths point to /tmp/q25).

Everything below is older and already in state 25.

**State 23 already holds the first flood. On top of it use only `flut-fuer-stand-23.patch` (24 Dec, 10:40 UTC, md5 f7a19e83e23e3a4c8b08f050f7573e1d): `patch -p1 < flut-fuer-stand-23.patch` in the unpacked state. `flut-0.8.patch` is for state 21 and is not needed any more.**
What it changes, five files (view.js, arena/index.js, arena/arena-modul.js, flut/bild.js, flut/fluss.js):
- Draining on maps without a gorge (harbour, stag, ox, jaw) no longer leaves a curved strip.
- Water surface cheaper: split into tiles so that only corners inside the picture are worked out; 17 instead of 26 texture reads per pixel far away, 19 near; anisotropy 2 instead of 4. Not timed yet.
- `arena.messen()` starts the card timer before the water calculation, so the sharpness control sees it.
- Fire bowls and lava in the corners go out behind the wave and glow again within 2.5 s when the units return. The special lava of the Anvil map is not covered.
- Thin remaining water fades out at its edge.

After it, apply `dazu-kerzen-glocke.patch` (one file, arena/glocke.js): on the bell map the candles go out behind the wave.

The patch of 10:18 UTC is valid; the first one (09:37 UTC) drained wrongly on open-floor maps. md5: d76f0195127e7e9459f2e2bdc95274ca
Paulo released the look on 2026-12-24, 09:17 UTC, in the flood thread ("good enough for now"). It stays behind the switch until the PC has timed it.

## Build it in
1. In the unpacked quellstand-21: `patch -p1 < flut-0.8.patch`. State 21 still holds the OLD flood picture; the patch replaces it. Rules, texts, sounds and numbers stay as they are in state 21.
2. Delete `game/js/render/flut/gischt.js` and `wasser.js` if patch leaves them behind (empty files).
3. Switch: `match.flut.an` in `game/data/browser_tuning.json`. Leave it `false` until the PC timing is in, then set it `true` (chance 0.11, about one match in 15).

## What changes
- New: `render/flut/fluss.js` (water calculation), `bild.js` (look), `boden.js` (height picture of the arena), `strom.js` (wreckage and bodies on the current), `voegel.js`.
- Replaced: `render/flut/index.js`, `glsl.js`.
- Small edits: `view.js` (3 places: `bauten` when creating the flood, `flut?.vorwaermen()` after `umwelt?.vorwaermen()`, `flutFahrt` for the camera), `film.js`, `crowd.js` (bodies swim), `buildings.js` (`alleBauen`), `arena/index.js`, `arena/arena-modul.js` (torches go out).
- `flut?.vorwaermen()` must stay: without it the game freezes for half a second just before the wave.

## Home maps
The water takes its ground from a height picture of whatever stands in the scene at second 46, so no map needs its own code. On maps without a gorge (`BODEN.offen`: harbour, stag, ox, jaw) the water comes to rest and sinks into the ground unevenly instead of running off. The map rules already pause during the flood (sim files of each map).

Seen in still pictures from the real game, without a graphics card:
- With the state 23 patch: sundial (seconds 61, 69, 76, 79, 85.5), compared with the old pictures: same look, bowls out, soft edge.
- With the same draining, before the cheaper surface: stag, harbour, ox, jaw (69 to 85.5): good, dry at 85.5. Small flaw: around second 74 a dry patch with a thick water edge shows beside the northern barracks. On the ox map the glowing amber in the middle shines through the water.
- With the state 23 patch: bell and Anvil (61, 69, 76, 79, 85.5): good. Candles out with the second patch (seconds 69 and 76). The Anvil's lava glows through the water; left like that on purpose.
- Falcon before both changes: good.
- Not seen: candles, bowls and lava lighting up again after the flood.

Not checked: time on the RX 5700 XT, medium and low quality, Firefox, an online match with a flood.

## Test
- Any map: `index.html?roh&flut=60&karte=hafen` (first signs after 60 s, only against the computer).
- Pictures per map: `node tools/flut-karten.mjs OUT hafen`. One at a time, each needs about 9 GB of memory.
