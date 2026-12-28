# Orc axe thrower: 30 own movements
`axt.json` + `axt.bin`, 30 joints as in `skripte/game_werfer.py`, made for `roh/OR_AxeThrower_roh.glb` and looked at on it in still pictures from 40 to 45 degrees; not yet in the running game. Put in with `write.mjs IN.glb OUT.glb axt.json`.

| Clips | What he does |
|---|---|
| idle, idle2, idle3 | waits on his toes; shades his eyes and searches; tosses the axe up and catches it |
| ready, ready2, ready3 | axe cocked; hops from foot to foot; aims along the left arm |
| walk 1.5, walk2 1.35, run 4.4, run2 4.4, panic 5.4 (m/s) | long springy strides, run2 with the axe already cocked |
| attack, attack2, attack3, attack4 | throws: overhand, flat from the side, out of a spin, from a leap |
| strike | close blow with the axe, then the claws. NOT called attack, so the game does not pick it for a throw |
| hit1, hit2, hithard, block1, block2, death to death3, victory, victory2, awe, brace, swept, swept2 | as for the warrior |

**The axe:** in each throw `hit` = `release` is the picture in which the flying axe has to start, at the hand (itemR). Until `draw` the axe in the hand waits 6 m under the ground, then he pulls the next one from the rack. The five axes in the rack never get fewer.
The head is carried 28 degrees higher than in the build pose, so `kopfhoch.py` is not needed. Arms are free of twist (`../werkzeug/untwist.py`).

Second version after Paulo's verdict of 2026-12-24 (old data in `vor-verdict/`): in idle, ready and walk the axe is held raised beside the shoulder, blade lying nearly flat, so that its broad side shows from the 50 degree camera; the loincloth (skirtF, skirtB) swings towards the forward knee and never hangs quite still. It is one stiff joint, a curve in the cloth has to be modelled.
