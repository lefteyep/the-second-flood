# Tideshell soldier (built by hand in Blender on the cloud machine, painted over by ChatGPT)
As of 24 December 2026, first version. Source picture: `bilder/v4/keel/krieger/entwuerfe/krieger-a-final-b.png` (the spiked crab helmet, chosen by Paulo; he gave no word on this 3D model yet).

## Files
- `spiel/TI_Soldier.glb` + `.json`: game file, 31 movements, 2048 textures. Detail levels carry `fehlerMm` and a last shadow-only shape, like the Orc warrior.
- `voll/TI_Soldier_voll_400k.glb`: full model, 400,000 triangles, 4096 textures, same skeleton.
- `quelle/texturen-4096/`: colour (team mask in the alpha), roughness/metal, normals.
- The four painted sheets lie in `vergleich/handgemacht/uebermalen/tideshell-krieger/auftrag/`.
- `skripte/` everything needed to rebuild him, `skripte/bewegungen/` his movements (`clips.py`) and the finished data `tide.json/.bin`.
- `bilder/`: photos from the game and all poses.

## Putting him into the game
Copy both files from `spiel/` to `game/assets/units/`. His race has no entry in the game yet: rules, barracks and the unit name have to be added by the build thread. Levels 95,998 / 45,932 / 19,969 / 7,987 triangles plus 2,229 for the shadow. Movement names are the Footman's (idle, ready, walk, run, attack to attack6, hit, block, death, victory, awe, panic, brace, swept). Height 1.92 m, walk 1.20 m/s, spear hits at 41 % of the attack. He was tested in a private copy of quellstand-8, where he took the Berserker's place.

## Skeleton
The usual 24 joints, then 24 neck, 25 padL, 26 padR (27). Spear rigid on itemR, shield on itemL, at most 3 joints per point.

## Order of work
`tide.py` sculpts in sheet pixels (1 px = 2.6 mm) -> `flat_t.py` four evenly lit sheets -> painted over -> `malt.py` (`maler_t.py`) lays the paint back, one sheet per plate -> `game_tide.py` mesh, textures, joints, levels -> `setbau.sh` both files with movements -> `tide.mjs` photos in the private game copy, `pruef.py` clay, front, side and back pictures under one fixed light. Sculpt with `V=.85 python3 tide.py`, then `fixarm.py`; everything else follows from it, so the large in-between files are not kept. The scripts expect their folder at `/root/w/t` and use `modelle/bewegungen/fusssoldat/skripte/einbau.mjs` and `modelle/orc-krieger/skripte/stufen.mjs`.

## Colours that hold in the game light
Team colour covers 15 to 20 % of him seen from 50 degrees above. Shell mean value 0.175 linear and half its warmth removed (0.27 burnt out to orange cream). Iron 0.040, shield 0.050, roughness 0.8 and more. Cloth 0.30, the team band on the shield 1.7 times that and without metal. The painted sheets had brown spikes; they are shell-coloured here, a little darker at the tip.

## Second pass (24 December, 03:55 UTC)
Small warts all over the shell plates (`tide.warts`, raised in the surface), ochre plate edges, duller cloth with salt flecks and a dirty hem, overlapping iron plates on the boots. `quelle/teile-gemalt.pkl.gz`: all painted parts before reduction, a list of dicts (name, bone, v in metres, f, col linear, rough, metal, team, glow); cloth colour is grey, multiply by the team colour where team is 1. `skripte/vergl.py` makes the labelled comparison; `HIDE=b13,b20` in `pruef.py` takes shield and spear away.

## Stronger colours (24 December, 06:40 UTC)
`feinschliff.py NAME OUTD painted.pkl` paints straight on the finished 4096 textures in about a minute, no new export: ochre ridges and pimples on the shell (also in the normal map), rust veins on leather, stitches on wool, brighter team cloth. It always starts from `*_basis.png` (textures before this pass). After every new export or `umfaerben.py` add `neu` as last word, so it takes the current textures as the new start. Then `bau.sh`.
`bau.sh` now makes the lighter levels from the full mesh with `modelle/methode/stufen.mjs` (96,000 / 46,000 / 20,000 / 8,000). `alle4.sh` does all three men, `vergl3.py` the comparisons.
Painted sheets can still replace the colours later: colour script, `umfaerben.py`, `feinschliff.py ... neu` if the ridges are still wanted, `bau.sh`.
`setbau.sh` is the old way and writes from another folder; use `bau.sh TI_Soldier DIR OUTD tide.json OR_Ogre '[0.0,1.3,0.9]'`. Newest comparison: `bilder/tideshell-soldier-comparison-3.jpg`.

## Deep scarf folds (24 December, 07:00 UTC)
`falten.py NAME OUTD painted.pkl` shapes thick wound rolls (valleys about 12 mm deep) into the scarf of the finished level 0, in seconds, no new export. It starts from `NAME_glatt.fig` (the export before the folds); after a new export add `neu`. Order: `falten.py`, `feinschliff.py` (paints the same valleys dark, ridges light), `bau.sh`. `probe.sh` gives check pictures without a game file. The full model has a little over 400,000 triangles now because the cloth is finer.
Newest comparison: `bilder/tideshell-soldier-comparison-4.jpg`.

## Traps
- Two photo runs of the private game at the same time crash each other and the old picture stays on disk: delete the picture first, run one after the other.
- The usual unwrapping pressed a large piece of the back cloth to almost no pixels (smeared, grey in the game). `yunfold.py` (from Yrsa) cuts cloth into patches; `pruef.py` from behind shows such faults.
- Blender's simplifier hangs without an error on the thin cloth (two layers) and on triangles that use a point twice. `red.py` takes every n-th row of the cloth grid and uses the Python package fast-simplification for the rest.
- Joining all parts needs up to 10 GB. Never bake two figures at once.
- The mount adds data to PNG files, so checksums differ although the pixels are the same.
- The movement clips have their own copy of the engine (`motion.py`), because of the longer weapon and the neck and shoulder plates.
- Small parts whose faces look inwards (22 of the soldier's barnacles, set on surfaces that slope away) are thrown out by the export together with the surface under them: black holes, no error. `upright()` in `tide.py` turns them; `flipchk.py` lists them.
- The export removes everything hidden in the rest pose; knees in boots then show holes in a crouch. `cull` in `egame.py` now keeps a 4 cm rim.
