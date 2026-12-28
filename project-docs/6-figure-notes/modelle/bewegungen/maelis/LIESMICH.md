# Maelis, queen of the Silentwing: 31 own movements
`maelis.json` + `maelis.bin`, 51 joints as in `modelle/elfen/maelis/skripte/fig_maelis.json` (with sleeveL, sleeveR). Put in with `write.mjs IN.glb OUT.glb maelis.json`.
Looked at only on a test body made of simple panels (`bilder/`), not on her real body and not in the game.

| Clips | What she does |
|---|---|
| idle, idle2, idle3 | staff planted, breathes; hand before the waist, looks slowly over the field; opens the hand and looks at the light in it |
| ready, ready2, ready3 | open hand before her; palm forward; draws a slow line in the air |
| walk 1.35, walk2 1.2, run 4.7, run2 4.7, panic 5.4 (m/s) | the staff walks with her and its foot stands still on the ground; walk2 with the raised hand; coat parts for the legs |
| attack, attack2 (staff points), attack3 (open hand) | magic bolt. `release` = `hit`. Bolt starts at the bud of the staff (itemR + 1.17 m along the staff); where `left` is 1 it starts at the open left hand (itemL) |
| cast (Q) | throws the whirl with the left hand, `release` 0.37 s |
| castw (W) | open hand gives the moonlight forward, `release` 0.30 s, then rises with it while cape and hair lift |
| ult (R) | staff and arms to the sky, strikes the staff on the ground at `hit` = 0.6 s, sleep runs out until `hold` |
| hit1, hit2, hithard, block1, block2, death to death3 (`land`), victory, victory2, awe, panic, brace, swept, swept2 | usual names |

Coat, cape, wide sleeves, hair and braids are already calculated in: they hang straight down, lag, fly back when she runs, are pushed aside by legs and trunk and stay above the ground (`skripte/robes.py`). Please add no follow rule for joints 6 to 9 and 25 to 50.
Exception: skirtF and skirtB (8, 9) follow the hips by the usual rule of the engine.
Run again: `FIG=mael python3 mael.py` (30 s), then `../werkzeug/untwist.py`.
