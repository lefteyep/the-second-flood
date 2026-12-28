# Harpoon heroine of the Tideshell (Iva): 34 own movements
`iva.json` + `iva.bin`, 32 joints as in modelle/tideshell-heldin (`fig_iva.json`), made for `spiel/TS_Harpooner.glb` and looked at on it in still pictures from 45 degrees (`bilder/poses.jpg`); not yet in the running game. Put in with `write.mjs IN.glb OUT.glb iva.json`.

The three painted poses of heldin-kampf-final-c: `idle` (harpoon planted, fist on the hip, eyes to the right), `ready` (low lunge with both hands), `cast` and `attack2` (throw, free arm at the target).

| Clips | What she does |
|---|---|
| idle, idle2, idle3 | planted harpoon; both hands on it, looks over the sea; weighs it and looks along the point |
| ready, ready2, ready3 | low lunge, point low; higher; shifts forward and back |
| walk 1.5, walk2 1.35, run 4.7, run2 4.7, panic 5.6 (m/s) | walk with the harpoon like a staff, run2 is the charge with both hands |
| attack to attack6 | long thrust; stab from above; wide cut; foot of the shaft, then point; from below; two quick stabs |
| cast (Q) | throws the harpoon and hauls it in hand over hand. `release` = `hit`: the flying one starts at itemR. `rope`: from here the pull begins. `back`: it is in her hand again. In between the harpoon waits under the ground, the rope to the flying one has to be drawn by the game, from handL |
| castw (W) | one full turn with the harpoon at arm's length, `hit` when it starts to sweep, the turn lasts 0.77 s |
| ult (R) | lifts the sea, thrusts, holds until `hold` while the wave runs. `hit` = 0.6 s, start of the wave |
| hits, blocks, deaths, victories, awe, brace, swept, swept2 | usual names, `land` in the deaths |

Shoulder plates, skirt sides, sash and hair are already calculated in (rule of irig.py, with a little lag). Arms are free of twist (`../werkzeug/untwist.py`), after that the hand bones may turn up to 176 degrees against the forearm for a moment in block2, ult and the deaths.
Seen: at raised arms one can look into the hollow shoulder plates; in deep lunges the back sash stands nearly level behind her.
Run again: `FIG=iva python3 iva.py` (47 s), then `untwist.py`.
