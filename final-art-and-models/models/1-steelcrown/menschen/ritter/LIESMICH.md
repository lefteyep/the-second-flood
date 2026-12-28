# Knight on his war horse, HU_Knight (Steelcrown), 2026-12-24
Built by hand after bilder/v3/menschen-ritter-modellblatt.png, colours projected from that sheet. Spurs left out (their rowels are rayed discs).
| File | Use | Triangles |
|---|---|---|
| spielfertig/HU_Knight.glb | battle, WebP textures 2048, 7 levels, fehlerMm on every level | 96k to 8k |
| spielfertig/HU_Knight_ktx2.glb | the same with KTX2 textures | same |
| spielfertig/HU_Knight_full.glb | portrait and scenes, colour texture 4096 | 419,999 |
- One figure, 57 joints: 0-23 rider, 24-56 horse. Movements: bank/knight.json/.bin of the animation thread.
- Outline of the rider against the sheet: 85 to 86 %.
- Seen in the light of quellstand-11 (dev/orcs.html): camera 7.5, 9.5 and 17, four team colours, idle, attack, run. Not seen yet: deaths, frontal view, a running match. HU_Knight.json for the game is not made.
- Bake: skripte/game_ritter.py, then spielfarbe.py with STAHL=.04 TUCH=.085 TUCHG=.8 TUCHMAX=2.2 NEUTRAL=1 MASKW=.22 LEDER=1.2 METALL=.7 MATT=.04, then ship.sh.
- Second colour pass (05:15): blanket with weave, tan flecks and dirty hem, tail in strands, lighter back: skripte/ritter_nach.py, painted straight on the finished texture with a place map (texkarte.py), no new bake.

## Battle distance pass, 2026-12-24
skripte/foot_fern.py SCHULTER=.038 HELM=.066 SCHUPPEN=.03 KANTE=1.7 REST=.05 (AOMIN=.42), last step on the textures: clearer feather edges, calmer faces, lighter shoulders against a darker skirt.

## Outline and metal, 2026-12-24 22:45 UTC (feedback on Brushed / Painted / Artwork)
Painted look, body, skeleton, clip names, lengths and walking speeds stay; the unit .json still fits. No new shader, no larger texture, same number of levels, fehlerMm on every level.
- umhang.py: torn blue cape from the battle painting (not on the knight sheet) as part of the figure, on all levels; joints 6 and 7, free until now, carry it. kapbank.py writes its swing into all 30 clips (bank/knightk). Without it: Knight.fig from the archive of state 29 and bank/knight.
- glanz.py AUS=.8 KLINGE=0.

## Wider stance and small mending, 2026-12-24 23:23 UTC
- Feathers on the horse's neck in pale steel with dark gaps, helmet a little darker: glanz.py AUS=.8 KLINGE=0 HELM=.8 ROSS=1.5.
- spielfertig/ohne-umhang/: the same Knight without the cape (bank/knight), until Paulo has decided. Same file names; use one or the other.
- Seen in still pictures of state 29 in the cloud only.
