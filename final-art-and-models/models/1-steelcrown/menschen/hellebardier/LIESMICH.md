# Halberdier HU_Halberdier (Steelcrown), 2026-12-24
Built by hand after bilder/v3/menschen-hellebardier-modellblatt-2.png; colours projected from that sheet. Outline against the sheet: 89 to 91 %.
| File | Use | Triangles |
|---|---|---|
| spielfertig/HU_Halberdier.glb | battle, WebP textures 2048, 7 levels, fehlerMm on every level | 96k to 8k |
| spielfertig/HU_Halberdier_ktx2.glb | the same with KTX2 textures | same |
| spielfertig/HU_Halberdier_full.glb | portrait and scenes, colour texture 4096 | 359,997 |
- The Footman's 24 joints. The whole halberd hangs on itemR. Movements: bank/halb2.json/.bin (31 clips of the animation thread).
- Seen in the light of quellstand-11: idle, ready, attack, camera 5 to 14. Not seen: the other clips, a running match. HU_Halberdier.json is not made.
- Bake: skripte/game_hal.py, then spielfarbe.py with STAHL=.04 TUCH=.085 TUCHG=.8 TUCHMAX=2.2 NEUTRAL=1 MASKW=.22 LEDER=1.05 METALL=.7 MATT=.04 SCHWARZ=.030 FUTTER=1 AOMIN=.42, then ship.sh.

## Battle distance pass, 2026-12-24
skripte/foot_fern.py SCHULTER=.036 HELM=.062 SCHUPPEN=.026 KANTE=1.7 REST=.05 (AOMIN=.42), last step on the textures: clearer feather edges, calmer faces, lighter shoulders against a darker skirt.

## Outline and metal, 2026-12-24 22:45 UTC (feedback on Brushed / Painted / Artwork)
Painted look, body, skeleton, clip names, lengths and walking speeds stay; the unit .json still fits. No new shader, no larger texture, same number of levels, fehlerMm on every level.
- glanz.py AUS=.68 KLINGE=.17 (halberd blade), fetzen.py amp .085 (coat hem). Movements then unchanged (bank/halb).

## Wider stance and small mending, 2026-12-24 23:23 UTC
- Movements now bank/halb2 (scripts skripte/bewegung, started with lauf.sh halb): halberd farther to the right and flat, broad side of the axe up, in ready, walk, run. Same clips, lengths and speeds. bank/halb is the old set.
- Closest allowed distance .90 m, weapon touches a neighbour, old to new: ready 10 to 14 %, walk 5 to 9 %, run 5 to 8 %, attack 8 to 9 %; bodies 0 %. Reach to the right .34 to .64 m.
- glanz.py AUS=.68 KLINGE=.17 HELM=.75 ARME=.8; saum.py (tan frayed hem edge) width .045 tone .33.
- Seen in still pictures of state 29 in the cloud only.
