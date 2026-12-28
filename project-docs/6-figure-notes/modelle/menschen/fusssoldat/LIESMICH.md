# Footman HU_Footman, readable in battle, 2026-12-24 07:45 UTC
Same body, skeleton and movements as before (modelle/probe-figur/entwurf-2-stahlfedern/). Changed after the coordinator's comparison of build 16 with the battle painting:
- shield 22 % larger around its grip (fig_schild.py);
- foot_fern.py with SCHULTER=.034 HELM=.072 TUCHZ=.110 KANTE=1.8 LACK=1 LACKHELL=.9: light helmet and shoulder feathers, bright upper edges, dark gaps, calmer feather faces, full team colour on cloth, and the scales of the skirt in worn team lacquer with steel edges. The model sheet shows bare steel scales; without LACK=1 they are steel again.
Files: spielfertig/HU_Footman.glb (WebP, 7 levels, fehlerMm), HU_Footman_ktx2.glb, HU_Footman_full.glb. The old .json of the unit still fits.

## Outline and metal, 2026-12-24 22:45 UTC (feedback on Brushed / Painted / Artwork)
Painted look, body, skeleton, clip names, lengths and walking speeds stay; the unit .json still fits. No new shader, no larger texture, same number of levels, fehlerMm on every level.
- movements bank/footman5 (scripts skripte/bewegung): sword arm farther out, blade laid flat across the body, shield forward and outward in ready, walk, run, idle. Closest allowed distance .90 m: shield touches a neighbour in 5 to 6 % of pairs (ready, walk), before 0 to 1 %; bodies 0 %.
- klinge.py: blade 1.4 x wider, 1.08 x longer. glanz.py with AUS=.44 KLINGE=.17: steel shield rim (roughness .28, metal .90), crisp blade, deep gaps between the shoulder feathers, feathers darker.
- fetzen.py amp .065: ragged skirt hem.

## Wider stance and small mending, 2026-12-24 23:23 UTC
- glanz.py now also HELM=.55 ARME=.6: helmet and arm guards darker steel. Everything else as above. The golden beak on the visor is on the model sheet and stays.
- Seen in still pictures of state 29 in the cloud only.
