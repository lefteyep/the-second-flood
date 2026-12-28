# Batur, third Bronzehorn hero, in 3D (24 Dec 2026)

Built after bilder/v6/dritte-helden/ergebnis/bronzehorn-batur-modellblatt-b.png and KORREKTUREN-3D.md. Paulo has seen the first comparison (bilder/batur-vergleich-1.jpg) and has not judged him yet; his answer decides, so these files can still change.

| File | What |
|---|---|
| spiel/HE_Batur.glb, .json | battle figure as delivered: about 133,900 / 64,000 / 32,000 / 14,000 / 7,000 triangles, 2,999 for the shadow. Import with tools/voelker.mjs (packs to about 8 MB). The .json is needed beside it (doppelseitig: true) |
| szene/HE_Batur.glb | entrance version for game/assets/units/voll/ (363,064 triangles, built with skripte/voll-bau-s.mjs, STRAEHNE=.8: strands stay whole, only the solid part is thinned). VOLL table in game/js/szenen/voll-lader.js: HE_Batur: 6.0 |
| voll/HE_Batur-voll.glb | full model, 1.26 million triangles, 4096 images |

A new battle file needs a new entrance version.

- Movements (17): idle, idle2, ready, ready2, walk, run, attack (stab), attack2 (sweep), attack3 (thrust), cast (throws a stake, lets go at 0.5), hit1, hit2, hithard, block1, death (falls back onto his bedroll), death2 (on his knees, then forward), victory.
- Measured against Tarek: chest 1.10 against 1.11 m wide, standing width 1.35 against 1.26 m; the body radius 1.04 m fits. Since the third round the horns reach about 3.4 m (3.2 before), so the health bar has to sit above that.

## Building
In skripte/, on top of the kit in modelle/bronzehorn/skripte/ (the changed kit files egame.py, spiel.py, tracht.py, verdeckt.py, fertig.sh lie here):
`BCACHE=kfein V=1.05 FQ=1 bash bau.sh` (40 s), `SIZE=4096 python3 spiel.py batur_spiel backen` (9 min, alone), `python3 ton.py` (calms fur and bronze for the game sun, no new bake), `python3 spiel.py batur_spiel glb out.glb 2048`, `... voll out.glb 4096`, then AB=1.45 fertig.sh (nothing of the coat below that height is dropped as hidden, otherwise slits show when it swings).
posen.py shows 12 poses as points in 16 s; bat.html/bat.mjs photograph him in the real game (about 3 minutes, needs a test row HE_Batur in heroes.csv).

## Second round, after Paulo's notes on the entrance pictures (24 Dec 2026)
Before and after: bilder/fell-vorher-nachher.jpg. The files before this round lie in vor-fell/. Fur, beard and polished bronze; movements, size and names are unchanged.
- Fur and beard (skripte/spiel.py, values in batur_spiel.py): WEICH=.055 takes each strand's normals from the body normals smoothed over 5.5 cm (88 % of them, 12 % the strand's own), so the mantle shades as one volume. SPITZE makes roots dark and tips light and smoother. grade() polishes the bronze and horn bands to about 0.40 as the game shades it.
- `AB=1.45 bash mach.sh` builds battle and entrance file in under a minute; paths at the top are for a local copy.
- raender/ruhige-raender.patch changes only game/js/render/materials.js of state 29 with both addenda and works for every figure, inside the existing fwUnitHero and fwUnit programs: no new shader, no larger images. Switch for comparing: ?ohnerand . The white dots on horns, knitwear and strand tips were the sun's glint at flat viewing angles; it now fades out there, and "centroid" keeps edge pixels inside their triangle.
- Alpha-to-coverage: no use here, figures are solid without transparent edges.
- Tested in a local copy of state 29: entrance at four times, battle camera beside Tarek, Bronzehorn and Dunefang figures. Not tested: a whole match, frame rate on the PC, the other races.

## Third round, after Paulo's notes painting against 3D (24 Dec 2026)
Painting, before and now: bilder/batur-malerei-vorher-jetzt.jpg; in the game: bilder/batur-im-spiel-2.jpg. The files before this round lie in vor-malerei/. Names, movements, body radius and picture sizes are unchanged; battle and entrance file only work as a pair.
- Bedroll: no leather caps; both ends show an uneven, squashed wool roll with a loose outer edge (Paulo asked for the visible roll; the layers stay irregular so it doesn't read as a wheel). It sits closer to the head, held by two straps with buckles in front of the posts.
- Horn tips higher and inward. Fur collar narrower. Braid rounder with tighter rings.
- Hip stakes 16 % shorter, bare iron in short leather sleeves, bright bevels. Arms with veins, texture roughness .51 (about .57 as the game shades it). Knit about 14 % finer.
- Tested: 12 poses (walk, run, strikes, block, both falls), entrance and battle camera in a local copy of state 29, blue team. Not tested: a whole match, frame rate on the PC, other team colours.
