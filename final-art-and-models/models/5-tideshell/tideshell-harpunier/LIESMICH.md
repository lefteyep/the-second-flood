# Tideshell harpoon shooter (built by hand in Blender on the cloud machine)

## Newest state (24 December, 23:00 UTC): points of the Gemini critique
Picture: `bilder/tideshell-harpoon-shooter-comparison-5.jpg`. State before (game file, full model, .fig, textures): `vor-gemini/`.
- `skripte/grau.py SOURCE OUT` (30 s, no new export): shell grey instead of yellow-brown and darker so it holds in the game sun (HELL=.72), dark gaps where plates meet, about 1,480 small barnacles in colour and normal map, bright nose guard, steel tips 35 % broader. SOURCE needs `TI_Harpooner_glatt.fig`, `blatt.npz` from `quelle/` and the .fig and textures from `vor-gemini/quelle/`; running it on its own output would do everything twice.
- `skripte/spielbau.sh` then builds game file and full model. After `harpbau.sh` or `feinschliff.py` run `grau.py` again.
- Movements, joints and .json unchanged. Levels 95,840 / 45,987 / 19,960 / 7,959, shadow 2,542; error 1.8 / 3.4 / 6.8 / 17.6 mm. Seen in state 29 + addenda, blue, standing, three directions; no full match, no other team colour.

As of 24 December 2026. Source picture: `bilder/v4/keel/krieger/entwuerfe/harpunier-final-b.png`. Paulo has not judged this 3D model yet.

## Files
- `spiel/TI_Harpooner.glb` + `.json`: game file, 28 movements, 2048 textures, levels and shadow shape as for the soldier.
- `voll/TI_Harpooner_voll_400k.glb`: full model, 4096 textures. `quelle/`: 4096 textures and `TI_Harpooner.fig` (needed for new colours).
- `skripte/`: `harpun.py` (sculpt), `game_harp.py` (skeleton, weights), `malt_h.py` + `spender.py` (colours), `bau.sh` (game file). They run beside the soldier's scripts in `tideshell-krieger/skripte/`. `skripte/bewegungen/`: `xbow.py`, `xmotion.py` and the finished data `harp.json/.bin`.

## Skeleton
30 joints: the soldier's 27, then 27 string, 28 limbL, 29 limbR. Bow rigid on itemR, the loaded harpoon on itemL. `muzzle` in the json is where the harpoon leaves the bow. The hip plates follow the thighs, because he kneels and lunges deeper than the soldier.

## Colours, and how the painter's sheets replace them
The painter was offline, so the colours come from the painted soldier: the same parts take the nearest painted point, new parts get patches of his painted sheet laid on from three sides (`spender.py`). Face, beard and wood are painted by the sculpt script.
When all four `*-gemalt.png` lie in `vergleich/handgemacht/uebermalen/tideshell-harpunier/auftrag/`: copy them to `/root/w/bl_h`, run `malt_h.py` (it then uses them by itself), `python3 umfaerben.py TI_Harpooner OUTD painted_h.pkl`, then `bau.sh`. Mesh, levels, normals and movements stay, no new export.

## Stronger colours (24 December, 06:40 UTC)
`feinschliff.py NAME OUTD painted.pkl` paints straight on the finished 4096 textures in about a minute, no new export: ochre ridges and pimples on the shell (also in the normal map), rust veins on leather, stitches on wool, brighter team cloth. It always starts from `*_basis.png` (textures before this pass). After every new export or `umfaerben.py` add `neu` as last word, so it takes the current textures as the new start. Then `bau.sh`.
`bau.sh` now makes the lighter levels from the full mesh with `modelle/methode/stufen.mjs` (96,000 / 46,000 / 20,000 / 8,000). `alle4.sh` does all three men, `vergl3.py` the comparisons.
Painted sheets can still replace the colours later: colour script, `umfaerben.py`, `feinschliff.py ... neu` if the ridges are still wanted, `bau.sh`.
The beard is a solid combed body with waved locks and lies over the scarf, which was lowered at the front. The export's own lighter levels blew that body up to a black clump, because it treats every part named beard as thin strands; levels from the full mesh keep it. A few tiny strands touch the scarf when he turns his head to the right.

## Deep scarf folds (24 December, 07:00 UTC)
`falten.py NAME OUTD painted.pkl` shapes thick wound rolls (valleys about 12 mm deep) into the scarf of the finished level 0, in seconds, no new export. It starts from `NAME_glatt.fig` (the export before the folds); after a new export add `neu`. Order: `falten.py`, `feinschliff.py` (paints the same valleys dark, ridges light), `bau.sh`. `probe.sh` gives check pictures without a game file. The full model has a little over 400,000 triangles now because the cloth is finer.
Newest comparison: `bilder/tideshell-harpoon-shooter-comparison-2.jpg`.

## Painted sheets laid on (24 December, 09:50 UTC) - this is the state for 0.8
The four painted sheets (`gemalt/`) are projected onto the finished texture, no new export. Order: `blatt.py` (40 s, writes `quelle/blatt.npz`), `falten.py`, `feinschliff.py`, `bau.sh`. `OHNEBLATT=1` leaves the sheets out.
- Used: sheets 1, 3 and 4 in the recommended version (3 scaled from 1671 to 1672 px), sheet 2 in the -b version without the extra rivet.
- Places no sheet shows keep the drawn pattern in the painted hue. Brightness per material is the one that holds in the game sun, so the shell is darker than on the sheets. Scarf and loin cloth take only the knit, because their folds differ from the sheets.
- `pocken.py` closes 73 of 128 barnacles to flat domes and leaves only the biggest of each group open, so that no pair reads as eyes.
- To test in the game: copy `spiel/TI_Harpooner.glb` and `.json` over `game/assets/units/TS_Harpooner.*`, then `node tools/harp22.mjs h` (three views in the sun beside soldier and claw fighter). Seen in quellstand-22.
Comparison: `bilder/tideshell-harpoon-shooter-comparison-3.jpg`.

## Slim body, five spare harpoons, brighter colours (24 December, 10:15 UTC) - newest state for 0.8
`skripte/harpbau.sh` runs the whole chain in about 5 minutes (`kurz` keeps the movements).
- `schlank.py` (seconds, after `falten.py`) scales every joint group across its own bone to the widths measured on the painting: shoulders 0.86 -> 0.70 m, helmet, trunk depth, arms, legs and boots 16 to 24 % slimmer. Weapon and harpoons keep their thickness. Arms and weapon sit 4 cm further in, so `game_harp.py` moves those joints too (set `SCHLANK=0` for a new export from the sculpt).
- Movements were made again for the narrower shoulders (`bewegungen/mkrig_schlank.py`, then `xbow.py`). The left hand now holds the stock 8 cm further back and touches it better than before. Names, lengths and speeds are the same.
- The five spare harpoons were always there but hid each other; they now stand in a falling row.
- `feinschliff.py`: cloth, iron, leather, mail and shell brighter, beard as dark as painted, black contact shadows in the harpoon bundle lifted.
Comparison: `bilder/tideshell-harpoon-shooter-comparison-4.jpg`.

## In the game
quellstand-22 holds an older version as `TS_Harpooner`. Same joints and the same 28 movements, but the movements in the file are new: replace .glb and .json together.

## Checked
Levels 95,840 / 45,912 / 19,968 / 7,962 triangles, shadow 2,530; error 1.8 / 3.4 / 6.9 / 17.6 mm. Shooting, loading, kneeling and standing looked at as pictures; standing in quellstand-22. No full match. Team colour was 17 % from the 50 degree camera on the wider body, not measured again.
Still different from the painting: he holds the bow level instead of pointing down, spare harpoon tips are darker, boots a little bigger. One tiny dark splinter at the harpoon rope, visible only very close.
