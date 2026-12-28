# Tideshell claw fighter (built by hand in Blender on the cloud machine)
As of 24 December 2026. Source picture: `bilder/v4/keel/einheiten/entwuerfe/scherenkaempfer.png`. Paulo has not judged this 3D model yet.

## Files
- `spiel/TI_ClawFighter.glb` + `.json`: game file, 31 movements, 2048 textures, levels and shadow shape as for the soldier.
- `voll/TI_ClawFighter_voll_400k.glb`: full model, 4096 textures. `quelle/`: 4096 textures and `TI_ClawFighter.fig` (needed for new colours).
- `skripte/`: `kralle.py` (sculpt), `game_kralle.py` (skeleton, weights), `malt_k.py` + `spender.py` (colours), `flat_k.py`, `orders_k.py` (sheets for the painter), `bau.sh` (game file). They run beside the soldier's scripts in `tideshell-krieger/skripte/`. `skripte/bewegungen/`: `clips.py`, `motion.py` and the finished data `kralle.json/.bin`.

## Painted sheets laid on (24 December, 14:25 UTC), newest state
All four `*-gemalt.png` are on the figure (52 % of the surface; the rest keeps the earlier colours). One command, 2 to 4 minutes: `klaubau.sh`. Order inside: `blatt.py kralle` (sheets onto the texture), `falten.py` (scarf folds; `pocken.py` closes 53 of 159 barnacles so pairs no longer read as eyes, the crust on the great claw stays open), `breit.py` (right shoulder plate with thorns about 28 % larger), `feinschliff.py` (tones for the game sun), `bau.sh`. This replaces the older colour steps below.
Game file: 95,964 / 45,925 / 19,957 / 7,969 triangles, shadow 2,703, fehlerMm included, same skeleton and movements. It replaces `TS_ShearFighter.glb` and `.json` in the game.
Checked: standing in quellstand-28 from the 50 degree camera (`klaue.mjs`), two attacks and the run in Blender. No full match. Newest comparison (`vglk.py`): `bilder/tideshell-claw-fighter-comparison-3.jpg`.
Still different from the painting: narrower arm bands without red-brown straps, shorter back cloth, shell a little greyer, shin plates smaller.

## Skeleton
The soldier's 27 joints, same names and order. handR = palm of the great claw, itemR = its movable finger, handL and itemL the small claw. The mail skirt has no joint, it follows hips and thighs. Shut is about -19 degrees, wide open +26 (key `op` in the movements).

## Movements
All his own: wide low crouch, the great claw in front. Its open side is turned up, so it can be read from the 50 degree camera; upright (finger above) it is only a stick from there. attack bites, attack2 sweeps the shut claw, attack3 hammers down, attack4 pinches with the small claw, attack5 rams with the thorny shoulder, attack6 digs in and tears upwards. Hit time per blow in the json.

## Colours, and how the painter's sheets replace them
Body from the painted soldier, claw surface straight from the close-up on his own sheet, laid on with 18 matching points (`spender.py`).
When all four `*-gemalt.png` lie in `vergleich/handgemacht/uebermalen/tideshell-scherenkaempfer/auftrag/`: copy them to `/root/w/bl_k`, run `malt_k.py` (it then uses them by itself), `python3 umfaerben.py TI_ClawFighter OUTD painted_k.pkl`, then `bau.sh`. Mesh, levels, normals and movements stay, no new export.

## Stronger colours (24 December, 06:40 UTC)
`feinschliff.py NAME OUTD painted.pkl` paints straight on the finished 4096 textures in about a minute, no new export: ochre ridges and pimples on the shell (also in the normal map), rust veins on leather, stitches on wool, brighter team cloth. It always starts from `*_basis.png` (textures before this pass). After every new export or `umfaerben.py` add `neu` as last word, so it takes the current textures as the new start. Then `bau.sh`.
`bau.sh` now makes the lighter levels from the full mesh with `modelle/methode/stufen.mjs` (96,000 / 46,000 / 20,000 / 8,000). `alle4.sh` does all three men, `vergl3.py` the comparisons.
Painted sheets can still replace the colours later: colour script, `umfaerben.py`, `feinschliff.py ... neu` if the ridges are still wanted, `bau.sh`.

## Deep scarf folds (24 December, 07:00 UTC)
`falten.py NAME OUTD painted.pkl` shapes thick wound rolls (valleys about 12 mm deep) into the scarf of the finished level 0, in seconds, no new export. It starts from `NAME_glatt.fig` (the export before the folds); after a new export add `neu`. Order: `falten.py`, `feinschliff.py` (paints the same valleys dark, ridges light), `bau.sh`. `probe.sh` gives check pictures without a game file. The full model has a little over 400,000 triangles now because the cloth is finer.
The shoulder cloth got wide arcs and follows the left upper arm (joint 10); before, the lifted arm came through it. Claws in `feinschliff.py`: taupe facets at the wrist, honey in the middle, gold at the tip, underside darker. Newest comparison: `bilder/tideshell-claw-fighter-comparison-2.jpg`.

## First test
Tested only in a private copy of quellstand-8, where he took the Berserker's place. Rules, unit name and barracks entry belong to the build thread.

## Checked
`bilder/tideshell-claw-fighter-comparison.jpg`: painting, model, game. Team colour 20 % from the 50 degree camera (measured before the colour pass, which only enlarged that area).

