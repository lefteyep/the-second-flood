# Orvell, storm mage of the Steelcrown: movements
`orvell.json` + `orvell.bin`: 33 clips, 30 pictures a second, 43 joints in the order of `steelcrown-helden/orvell/fig_orvell.json`. Seen on a plain test body only (orvell-1.jpg, orvell-2.jpg), not on his finished body and not in the running game.
- Attacks 1 to 5: fork lowered like a lance, cut from the left, bolt from the open hand (`left`: 1), two-handed thrust, staff rammed into the ground. The bolt leaves at `hit`.
- `cast` (Q frost circle): the left hand presses down at `hit`. `castw` (W chain lightning): fork snaps down after 9 pictures. `ult` (R): first bolt at `hit`, four more every 27 pictures, each with a pull of the left hand; `hold` is the last one.
- Cape, coat and feather shoulders are calculated into the clips; the shoulders follow the upper arm by 50 %.
- Speeds: walk 1.4, run 4.6, panic 5.4 m/s. `land` in the deaths is in seconds.
- Rebuild: `FIG=orv python orv.py` in `skripte/`.

Changed on 24.12.2026 for the new body and the longer staff (2.15 m): coat strips fitted to the new joint places of fig_orvell.json, `death2` with straighter legs. The staff stays above the ground in every clip except the flood. The three deaths were seen in stills on the finished figure, not in the running game.

Later the same day: in `death` and `death3` the cape lies on top of the coat (`capeover` in fig_orv.json, robes.py takes the coat strips as obstacles for the cape). Only these two clips differ. Picture `orvell-cape.jpg`. Stills only.
