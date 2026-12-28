# Orc berserker: 31 own movements
`bers.json` + `bers.bin`, 30 joints as in `game_bers.py`, 1878 pictures, 30 a second, in place. Made for `modelle/orc-berserker/roh/OR_Berserker_roh.glb` and looked at on it in still pictures, front and back, 45 to 50 degrees; not yet in the running game. Put in with `write.mjs IN.glb OUT.glb bers.json`.

| Clips | What he does |
|---|---|
| idle, idle2, idle3 | rocks and breathes like a bull; clashes the blades and roars; leans on his fists, sniffs, shakes the mane |
| ready, ready2, ready3 | blades raised; stamps from foot to foot; arms wide, screams |
| walk 1.4, walk2 1.45, run 4.7, run2 4.7, panic 5.4 (m/s) | rolling heavy steps; run2 on all fours, the fists pound the ground |
| attack | cleaver from above |
| attack2 | sickle hooks round from the left |
| attack3 | both together from over the mane |
| attack4 | leap, lands with both blades (hit at 51 %) |
| attack5 | right, left, right; `hit` is the last and deepest cut (55 %) |
| attack6 | whirls once round himself |
| hit1, hit2, hithard, block1, block2, death to death3, victory, victory2, awe, brace, swept, swept2 | as for the warrior |

Head 30 degrees higher and trunk 11 degrees more upright than in the build pose. Jaw: closed at rest (22 degrees under the build pose), the roar of the sheet when he screams. The mane does not count when he lies: hair may sink into the ground, otherwise it holds the dead body in the air. Arms are free of twist.
If proportions change: put the new places into `fig_bers.json`, run `FIG=bers python bers.py`, then `../werkzeug/untwist.py`.
