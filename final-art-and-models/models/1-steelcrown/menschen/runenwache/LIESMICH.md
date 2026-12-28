# Rune Guard HU_RuneGuard (Steelcrown), 2026-12-24
Built by hand after bilder/v3/menschen-runenwache-modellblatt-2.png; colours projected from that sheet. Outline against the sheet: 88 to 91 %.
| File | Use | Triangles |
|---|---|---|
| spielfertig/HU_RuneGuard.glb | battle, WebP textures 2048, 7 levels, fehlerMm on every level | 96k to 8k |
| spielfertig/HU_RuneGuard_ktx2.glb | the same with KTX2 textures | same |
| spielfertig/HU_RuneGuard_full.glb | portrait and scenes, colour texture 4096 | about 360,000 |
- The Footman's 24 joints. The rune hammer hangs on itemR. Movements: bank/rune2.json/.bin (31 clips of the animation thread).
- Seen in the light of quellstand-11: idle, ready, walk, attack, camera 5 to 14. Not seen: the other clips, a running match. HU_RuneGuard.json is not made.
- Bake: skripte/game_wache.py, then spielfarbe.py with STAHL=.04 TUCH=.085 TUCHG=.8 TUCHMAX=2.2 NEUTRAL=1 MASKW=.22 LEDER=1.05 METALL=.7 MATT=.04 SCHWARZ=.030 FUTTER=1 AOMIN=.42, then ship.sh.

## Battle distance pass, 2026-12-24
skripte/foot_fern.py SCHULTER=.036 HELM=.062 SCHUPPEN=.028 KANTE=1.7 REST=.05 (AOMIN=.42), last step on the textures: clearer feather edges, calmer faces, lighter shoulders against a darker skirt.

## Outline and metal, 2026-12-24 22:45 UTC (feedback on Brushed / Painted / Artwork)
Painted look, body, skeleton, clip names, lengths and walking speeds stay; the unit .json still fits. No new shader, no larger texture, same number of levels, fehlerMm on every level.
- glanz.py AUS=.68 KLINGE=0, fetzen.py amp .09 (coat hem). Movements then unchanged (bank/rune).

## Wider stance and small mending, 2026-12-24 23:23 UTC
- Movements now bank/rune2 (scripts skripte/bewegung, started with lauf.sh rune): hammer held out to the right in ready, walk, run. Same clips, lengths and speeds. bank/rune is the old set.
- Closest allowed distance .90 m, weapon touches a neighbour, old to new: ready 0 to 10 %, walk 0 to 6 %, run 6 to 6 %, attack 4 to 8 %; bodies 0 %. Reach to the right .57 to .83 m.
- beine.py: legs above the boots slimmer inside the coat; share of leg points outside the coat in ready 16 to 7 %, run 19 to 11 %.
- glanz.py AUS=.68 KLINGE=0 HELM=.75; saum.py (tan frayed hem edge) width .045 tone 1.
- Seen in still pictures of state 29 in the cloud only.
