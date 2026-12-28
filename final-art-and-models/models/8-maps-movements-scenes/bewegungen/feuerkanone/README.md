# Human fire cannon with its two men: movements
`feuerkanone.json` + `.bin`: 24 clips, 1846 pictures, 30 per second, 56 joints in the order of `modelle/menschen/kanone/gelenke.json` (0-7 cannon, 8-31 man A on the left, 32-55 man B on the right). Same format as all other banks.

- **Outer hands hold tools**: man A a linstock (burning match on a pole) on `a_itemL`, man B a rammer on `b_itemR`. They are simple straight poles through the closed fist, along the fist's grip line: at rest direction (x .619, y +.200, z -.759) for A and (x .619, y -.200, z -.759) for B, both starting from the item joint. Linstock: .95 m ahead of the fist (match at the end), .45 m behind it, about 3 cm thick. Rammer: 1.05 m ahead (head about 11 cm thick, it must fit the bore), .85 m behind.
- **Inner fists hold the ropes** (A `a_itemR`, B `b_itemL`), as agreed. The rope joints `seilL` and `seilR` look at the fist in every picture. Rope length: .5 to 1.15 m standing and pulling, up to 2.0 m for moments while one man lights the vent and the other stands before the muzzle, 1.75 m when they lie dead (.83 m at rest).
- **attack, attack2, attack3** (4.0 s, `hit` = `release` at picture 24): A steps to the vent and lays the match on, B covers up; shot, sled kicks back .32 m, the barrel slides in its bed, feathers ruffle; A drags the sled forward again in two heaves while B walks round to the muzzle, rams the new charge (two strokes, one, three) and goes back. attack3: B gives the sign to fire with the rammer. If the game cuts the clip off after the shot, nothing breaks, only the loading is missing.
- walk, walk2 (1.4 m/s), run, run2 (2.8 m/s): both hang in the ropes, not in step. panic (3.6 m/s): they drag the gun away at a run.
- death, death2: one man is thrown on his back, the other goes down on his knees and falls; the barrel sinks out of its bed. `land` in seconds.
- idle, idle2, idle3, ready, ready2, hit1, hit2, hithard, victory, victory2, awe, brace, swept, swept2.

Checked: all numbers finite, loops close, standing feet do not slide in idle, ready and the attacks (victory up to 3 cm per picture), seen as still pictures on a plain test body only. Largest turn of a joint within one picture: 79 degrees (forearms, attacks). Legs come out up to 16 cm short for a few pictures while they walk to their places.
Rebuild: `skripte/crew.sh` (needs the untwist tool from `bewegungen/werkzeug/`).

Later on 24.12.2026, stills on the finished figure `HU_Cannon.glb`: loading (the rammer goes into the bore), both deaths, brace, victory and walk look right. Corrected there: the wrists of the rope hands (man A right, man B left) were bent up to 175 degrees; now at most 71, in the deaths 40 (`wrist` in kanone.py). Not seen in the running game.
