# Tideshell crab rider (TS_CrabRider)

## Newest state: rider leans forward, own helmet, smaller small claw (24 December, 15:45 UTC)
`spiel/TS_CrabRider.glb` + `.json` replace the older file of the same name: 94,663 / 48,357 / 29,987 / 21,453 triangles, shadow 3,998, fehlerMm 0 / 12.7 / 23.7 / 45.4, 7.5 MB, same 52 joints and same movement names and lengths. `voll/`: 419,997 triangles. The version before lies complete in `vor-anpassung/`.
Changed: lean of the torso, right arm stretched out, lance held nearer its end (rider.py, `pose`, `BACK`); round helmet with blunt knobs, eye slit and pointed visor (helm.py), knobs instead of thorns on the shoulders; small claw at 0.68 of its size (`KLEIN` in rkrab.py, applied in zusammen.py after painting and to the joints in rbau.py). In rbau.py forward leaning in movements counts only 0.45, because the seat already leans.
Order: as below, but do NOT run bemal_r.py again for the lance: `quelle/lanze_g.pkl` and `alt_griff.pkl` belong to the old hand position in which the sheets were painted; zusammen.py moves the painted lance into the new hand. Before sauber.py delete old `out/T_Reiter_*_basis.png`.
Checked: standing in quellstand-28, blue team; stills of walk, both attacks, death, cheer, panic (bilder/poses-leaning.jpg); lance stays at least 13 cm from the big claw. No full match, no other team colours. Comparison before and now: bilder/tideshell-crab-rider-comparison-4.jpg.
Still different from the painting: crab darker brown, big claw a little lower, legs higher in the saddle, blanket stripe covered by the legs, cloak shorter.

## Earlier state: painted sheets laid on (24 December, 15:15 UTC), now in vor-anpassung/
`spiel/TS_CrabRider.glb` + `.json` replace the older file of the same name: 94,906 / 48,480 / 29,731 / 21,416 triangles, shadow 4,002, fehlerMm 0 for level 0 / 12.7 / 23.5 / 40.3, 7.5 MB, same 52 joints and movements. `voll/TS_CrabRider_voll.glb`: 419,996 triangles, 4096 textures. `quelle/`: Reiter.fig and 4096 textures.
Changed against the version before: all five `*-gemalt.png` on crab and lance, deep folds in the blanket, torn front shell plates removed (black slits), 45 overlapping barnacles removed, reins end on the straps instead of inside the shell, cross straps reach the long straps.
Order (about 15 minutes, everything in /root/r, soldier scripts in /root/r/t, `blatt.png` and `sheet.png` = malblaetter/vorlage-scherenreiter.png, `bl/` = the sheets): `Q=1 python3 rkrab.py`, `python3 rider.py`, `bemal_r.py` (paint onto the points, tones per material in SAT), `zusammen.py`, `SIZE=4096 TRIS=420000 python3 rbau.py` (10 minutes, alone on the machine), `sauber.py` (texels whose baked normal points inwards showed as black holes), `paket_g.sh`. Do not run mk.py again, rkrab.py is changed by hand now.
Checked: standing in quellstand-28 from the 50 degree camera (`reiter.mjs`), blue team; walk, both attacks, death and cheer as stills in Blender (`posen.py`, bilder/poses-painted.jpg). No full match, no other team colours. Comparison: bilder/tideshell-crab-rider-comparison-3.jpg.
Still different from the painting: rider sits more upright and wears the soldier's spiked helmet, small claw larger, crab darker brown, blanket stripe covered by the legs.

# Older notes
24 December 2026. Sheet: bilder/v4/keel/einheiten/entwuerfe/scherenreiter.png.
Done: shape of crab, saddle, straps, blanket, lance, reins, compared by eye with the sheet from front, side, back and above. The man is the Tideshell soldier's own body (modelle/tideshell-krieger), set into the saddle by skripte/rider.py, so he takes over the soldier's finished paint.
Differences from the sheet: exactly four walking legs per side; the man wears the soldier's spiked helmet, not the round one; big claw sits lower, so that the lance passes above it.
Build: skripte/rkrab.py (needs the harpoon crab's kit.py, ek.py, blatt.png beside it) writes teile.pkl, then rider.py (needs the soldier's scripts and cache in t/) writes reiter.pkl and alles.pkl. Q=1 for full detail, Q=.6 for a quick look. zr.py: four views. flat_r.py bl: painting sheets (BLATT=12345).

## Third shape (24 December, 04:20 UTC), replaces the first
bilder/painting-vs-3d-model.jpg (side by side), umriss-ueber-blatt.png (red = outline of the model on the sheet). The first shape was judged by eye only and was too far off.
Scale: 1 sheet pixel = 5.3 mm in the scripts. The man fits the sheet at 0.87 of the soldier's size, so EVERYTHING must be multiplied by KR = 1/0.87 = 1.15 when the game file is built; then the man is exactly as tall as the soldier and the crab's shell about 2.9 m long. Cameras of the painting sheets are in the unscaled size.
The man wears the soldier's finished paint (quelle/teile-gemalt.pkl.gz), his cloak is lengthened by 42 % below the shoulders.
Overlap with the sheet includes intended differences: four legs per side, man more upright, claw below the lance; the sheet's four views also contradict each other in places.

Fourth pass (04:35 UTC): small claw thicker and open, clear teeth, four-winged barbed lance head, dark overlapping rim plates with thorns, torn blanket and cloak: bilder/painting-vs-3d-model-2.jpg. Sheets in malblaetter/ rendered again from this shape.

## Game file, first stage (base colours, 05:00 UTC)
- spiel/TS_CrabRider.glb + .json: 159,998 / 86,199 / 48,238 / 29,722 / 21,405 triangles plus a 4,093 shadow shape, fehlerMm on each level (0 / 4.5 / 11.5 / 22.6 / 42 / 1000), textures 2048, packed, 7.3 MB. Crab colours are only a base; the final paint replaces the file under the same name.
- 52 flat joints b0.., 30 pictures a second. Movements: idle, ready, walk (2.97 m/s), attack (lance, hit at 42 %), attack2 (big claw, hit at 50 %), hit1, death, cheer, and for the flood awe, panic (5.45 m/s), brace, swept, swept2.
- Shell about 1.5 m in radius, with legs about 2.1 m; the rules use 1.1 m, so crabs would overlap neighbours.
- Checked: standing feet slip at most 6 cm while walking, loops close, lance stays at least 9 cm away from the big claw in 17 moments per movement (stoss.py). Loaded in a private copy of the game in place of OR_WarBeast, blue and red team, still pictures: bilder/in-game-*.jpg.
- Not checked: speed on the real graphics card, movement in a running match, yellow and violet team.
- Rebuild (scripts expect /root/r): `python3 mk.py`, `Q=1 python3 rkrab.py`, `Q=1 python3 rider.py`, `python3 rbau.py` (`SIZE=2048 ... fast` 4.5 min), `python3 paket_r.py`, then stufen.mjs and pack.mjs from the game folder.

Levels rebuilt 24 December, 05:55 UTC, with the repaired modelle/methode/stufen.mjs: goals 88000,49000,30000,21500 4100. Area with a wrong colour against the finest level: 0.0 / 0.0 / 0.5 / 3.9 %. The old 17,143 level is gone (88 mm off, stripes).
