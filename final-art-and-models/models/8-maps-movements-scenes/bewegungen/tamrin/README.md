# Tamrin, war priest of the Steelcrown: movements (24.12.2026)

`tamrin.json/.bin`: 33 clips, 2315 pictures, 30 per second, the 39 joints of `modelle/steelcrown-helden/tamrin/fig_tamrin.json` in that order and rest pose. Put in with `write.mjs` as for Maelis. Seen on a plain test body only (`tamrin-1.jpg`, `tamrin-2.jpg`), not yet on the finished body and not in the running game.

- Hammer only on itemR, whole hands only on handL and handR: the shaft slides and rolls in the right fist, so that a striking face leads every blow.
- At rest the hammer head stands on the ground at his right side, his hand on the end of the shaft. In a fight the head hangs low before him (ready), over the shoulder (ready2) or upright (ready3).
- attack from above, attack2 from the right, attack3 from the left, attack4 from below, attack5 short ram.
- cast (Q, healing wave): throws the hammer up with both hands, light starts at `hit`. castw (W, ban of light): sets the head hard on the ground at `hit`. ult (R, holy refuge): drives the hammer down at `hit`, kneels behind it until `hold`.
- walk 1.35, walk2 1.3, run and run2 4.6, panic 5.4 m/s.
- Calculated in, no follow rule needed: coat strips (27 to 38), feather shoulders padL and padR (60 % of the upper arm), blue panels on skirtF and skirtB (they lie on the coat between its two halves). When he is dead the coat sinks to the ground.

Changed on 24.12.2026 for the new body and the longer hammer (1.47 m), seen in stills on the finished figure (`tamrin-neuer-koerper.jpg`), not in the running game:
- The hammer head stands on the ground (it would have been 7 cm deep); only in the flood (`swept`) it goes below 0, on purpose.
- `ult` and `brace`: the hammer stands further ahead (0.88 and 0.78 m) and leans, so the head stays outside the coat; the front of the coat is lifted off the knees (`fp` in tam.py).
- `victory`, `castw`, `ult`: the hand is led to the planted hammer evenly (`strike`), the arm no longer whips round.
- `death2`: legs straighter, under the coat. Coat strips fitted to the new joint places of fig_tamrin.json.
- Left over: narrow dark slits in the blue panel when he kneels, dark lining at the sides of the coat when he lies dead.

Later the same day: the left leg no longer comes through the coat in the five attacks (lower steps, front strips give way on the way back: `home` in tam.py; hips turn less in attack2, attack3 and attack4). Only attack to attack5 differ from before. Stills only.
