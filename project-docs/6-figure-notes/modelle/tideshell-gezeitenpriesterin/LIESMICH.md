# Tideshell tide priestess (TS_TidePriestess)
24 December 2026. Sheet: bilder/v4/keel/einheiten/entwuerfe/gezeitenpriesterin.png. Skirt, face, ropes and shells are modelled; colours come straight from the sheet.

| File | What |
|---|---|
| spiel/TS_TidePriestess.glb + .json | 147,801 / 79,126 / 41,513 / 25,664 / 19,672 triangles plus a 16,401 shadow shape, fehlerMm on each (0 / 4.2 / 7.6 / 12.4 / 19.2 / 1000), textures 2048, 9 MB, already through kleiner.mjs |
| bilder/ | painting-vs-3d-model-2.jpg, in-the-game.jpg, poses.jpg |
| skripte/ | everything to rebuild |

**Movements (14, 30 pictures a second):** idle, walk, ready, attack, attack2, cast, hit1, death, awe, panic, brace, swept, swept2, cheer. Hits: attack .46, attack2 .5, cast .5 of the clip. Walk 1.24 m/s, panic 3.04 m/s.

**Joints for effects:** `handL` is the free hand; the painted water ribbon belongs there as a spell effect during cast. `staff` is the staff, `wasser` the water in its shell. The rig has 36 joints.

**To show her in the game:** put both files in game/assets/units and remove her line from ERSATZ in game/js/render/ersatz.js.

**Checked:** loads, stands, walks, casts and braces in a private copy of the game, blue and red team. Far versions: 0.3 % or less of the area in a wrong colour. Loops close. Legs stay inside the skirt while walking and fighting (durch.py); up to 24 mm shows for a moment in panic and 72 mm at the knee in brace.
**Not checked / limits:** speed on a graphics card. The shadow shape is heavier than on other figures because smaller ones lose head and back shells. In the fall of death the skirt front dips below the floor for a moment.

**Rebuild (scripts expect /root/p):** `Q=.6 python3 prist.py`, `python3 malen.py`, `SIZE=2048 python3 pbau.py fast` (5 min), `python3 paket_p.py`, then from the game folder `OHNE0=1 node stufen.mjs roh.glb out.glb 150000,80000,42000,26000,20000 16500`, `ruhig.mjs`, `kleiner.mjs`, `pack.mjs`, in this order. A change of movements needs only paket_p.py and what follows. The levels are made from the full mesh; Blender's reducer crushed hand and back shells.

## Second version (24 Dec, after the Gemini review): spiel-2/
The first version in spiel/ is unchanged. spiel-2/ replaces it only after Paulo has said yes.
- Changed: glass ball with a light inside (new glow image, 512 px), pale ruffled back shells, long hair down the back, pointed shoulder scales, chest plate close to the neck, softer skirt in "brace" and "cast".
- 147,766 / 79,124 / 41,124 / 25,347 / 19,931 triangles, shadow shape 16,410, 14 movements, 9.6 MB. Wrong colour in the lighter versions: 0.0 / 0.0 / 0.1 / 0.1 %.
- In the game: copy both files to game/assets/units and add TS_TidePriestess to the list LEUCHTET in game/js/render/crowd.js, because the figure now has a glow image. Without it her shader is prepared too late.
- Tested in a private copy of quellstand-29 (blue and red, idle, cast, brace). Speed on the graphics card is not measured.
- Pictures: bilder/before-after.jpg, bilder/painting-vs-3d-model-3.jpg. Scripts: skripte-2/ (the other parts are in skripte/). Order: prist.py, malen.py, klein.py, pbau.py, paket_p.py, stufen2.mjs, ruhig.mjs, kleiner.mjs, pack.mjs.
