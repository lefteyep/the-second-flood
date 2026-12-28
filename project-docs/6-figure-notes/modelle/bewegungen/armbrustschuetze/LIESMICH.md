# Crossbowman movements (HU_Crossbow)
**Newest bank: `bank/xbow2.json` + `xbow2.bin`** (crossbow at 90 %, points in `skripte/measured.json`). Crossbow level in front of the belly in idle and walk, left fist exactly on the front hand point in every clip where he holds it with both hands (in the first pictures of death and death2 up to 5 cm off while he collapses), arms free of twist. Looked at on the finished body with the crossbow scaled in the file: `bilder/xbow2.jpg`. `xbow.json` is the older one for the larger crossbow.

28 clips, 1655 pictures, 30 a second, in place, loops closed. **So far only on a simple test body**, not on the finished figure and not in the running game. Film: `bilder/crossbow-moves.mp4`. Bank: `bank/xbow.json` + `xbow.bin`.

Usual clip names, but three shots instead of six: `attack` loads with the foot in the stirrup, `attack2` stays upright and draws by hand at the hip, `attack3` kneels down to load.

- `hit` = 0.2745 (picture 14 of 52) is the moment the bolt leaves. Start the flying bolt there, from the front end of the groove. The clip is made for 1.70 s interval and 0.45 s to the hit.
- 27 joints: 0 to 23 as the Footman, 24 `string`, 25 `limbL`, 26 `limbR`. Crossbow rigid on `itemR`, bolt rigid on `itemL`, string modelled drawn. Measurements used are in the line `P = dict(...)` of `skripte/xmotion.py`.
- After the shot the bolt joint sits inside the quiver at the right hip until the hand takes the next bolt. The bolt must be hidden by the quiver there.
- In the deaths the crossbow leaves the hand and lands beside him.
- Known: a fast turn of the right forearm in `victory` at picture 54. To be corrected on the finished body.

## Run again
`OMP_NUM_THREADS=1 python3 xbow.py` (about 9 s). If the finished model differs, put the measured points in `measured.json` beside the script. `write.mjs IN.glb OUT.glb xbow.json` puts the bank into a skinned file with the same 27 joints. The scripts expect `clips.py`, `jumpsall.py` and `write.mjs` one folder higher (`~/anim/`).
