# Tamrin (HE_WarPriest) and Orvell (HE_StormMage)

Built in Blender through Python after the painted sheets in `bilder/v6/steelcrown-helden-blaetter/ergebnis/`: `tamrin-modellblatt-b.png`, `orvell-modellblatt.png` (staff from `orvell-modellblatt-b.png`), `tamrin-koepfe.png`, `orvell-koepfe.png`. Emblem: `stil/wappen/menschen-fluegel-geschlossen.svg`.

## Files
- `tamrin/`, `orvell/`: `fig_*.json` (joints, weapon), `spiel/` (game file .glb and .json, ready for `assets/units/`), `voll/` (full model with at least 300,000 triangles, .fig and textures)
- `bilder/`: comparisons "Painting" and "3D model", game photos
- `skripte/`: everything needed to build both again

## Building again (cloud machine, about 6 minutes per hero)
Put `skripte/` beside the head method files (`modelle/probe-gesicht/`, ICT-FaceKit) and the figure method (`kit.py`, `ek.py`, `foot.py` from `modelle/methode/` and `modelle/elfen/skripte/`). The sheets lie in `bl/`.
1. Head shape: `python3 ges/kfit.py lm tam`, then `fit tam` (or `orv`). Result `ges/*k_fit.npz`.
2. `python3 sexport.py tam /root/w/ex_tam`: final mesh and 4096 textures. Run nothing else beside it: about 10 GB of memory at the end, otherwise it is ended without a message.
   Write into a new, empty folder, then the repairs, in this order. Copy the three textures to `*.png.vor` first.
   Tamrin: `texflick.py tam`, `nach_tam.py`, `flecken.py`, `loecher.py tam` (small holes in long cloth), `glatze.py neu` (bump on the crown), `stirn.py` (blue rim light on the crown), `falten.py tam neu` (dark spots deep in folds).
   Orvell: `kragenstreif.py`, `loecher.py orv`, `falten.py orv neu`, `nackenhaar.py` (skin showing through the hair behind one ear).
   Heads: `ges/form2.py`, `ges/schaedel.py`, for Tamrin also `ges/kuppe.py tam` (skull outline); check with `kb2.py`.
3. `SPIEL=/root/q FW=/root/q bash bau.sh tam` (both paths point to a folder with the game's node_modules; without FW the old file stays in place): packs six levels and a shadow level with `fehlerMm`, puts the movements in, copies it into the test game.
4. `node tools/steel.mjs OUT HE_WarPriest "ga:9:0.6::.5,gb:4.8:0.6::.2:1.15"`: ga is the normal game camera, gb is zoomed in. About 2 minutes in state 22.

5. Hero entrance: `voll-roh.py` and `voll-bau.mjs` from `szenen/skripte/` with the .fig from `voll/` and the finished game file; result in `szene/`. Needed again after every new game file.

Tamrin's game file needs `"doppelseitig": true` in its .json, otherwise the ground shows through the open coat.

Checks: `pose.mjs` (one hero frozen at chosen moments of its movements, any team colour, about 1 minute), `zauber1.mjs` (real spell in a running battle, humans only, so that the cloud machine can carry it), `blatt.py` (figure beside the sheet, outline in cm), `oben.py` (enlarged part), `kbild.py` (head beside the head sheet), `bank.py` (full model in one frame of a movement), `loch2.py tam itemR` (gaps in the shaft), `glbsicht.py` (the packed game file, one-sided as in the game, optional movement frame), `zeig2.py` (result pictures).

## Joints and weapons
24 Footman joints, 24 neck, 25 padL, 26 padR, 27 to 38 coat; Orvell also 39 to 42 cape. skirtF and skirtB carry nothing. Movements: `modelle/bewegungen/tamrin/` and `orvell/`, unchanged.
Grips are unchanged. Hammer 1.47 m long, grip .52 m above the foot, head .33 m long and .092 m radius. Staff 2.15 m long, grip 1.30 m above the foot, spark .63 m above the grip.

## Traps
- Dark spots on cloth in motion came from the baked shadow at its lowest value deep in folds, not from holes or legs. `falten.py` lifts it.
- A game photo beside a Blender render runs out of memory; run them one after the other.
- Tamrin's hand slides along the shaft and the arms bend out of the feathers. Faces hidden there in the rest pose must stay (`cull` in `segame.py`).
- Colours for the game light are set in `spaket.py` (cloth, team mask, steel), not in the figure; only the light wool is also set in `tam.py`.
