# Crossbowman HU_Crossbow (Steelcrown), first finished state, 2026-12-24
Built by hand after bilder/v3/menschen-armbrustschuetze-v2-modellblatt.png; colours projected from that sheet.
| File | Use | Triangles |
|---|---|---|
| spielfertig/HU_Crossbow.glb | battle, WebP textures 2048 | 95,994 / 63,997 / 47,946 / 29,954 / 19,966 / 11,984 / 7,992, fehlerMm on every level |
| spielfertig/HU_Crossbow_ktx2.glb | the same with KTX2 textures (less graphics memory) | same |
| spielfertig/HU_Crossbow_full.glb | portrait, victory scene, colour texture 4096 | 329,996 |
Lighter set: start at level 2 (47,946) or 3 (29,954) of the same file.
- 27 joints: the Footman's 24, then string, limbL, limbR. The bolt hangs on itemL. Height 1.92 m. 28 movements.
- Movements: bank/xbow.json/.bin. It is the bank of the animation thread after skripte/drall.py: the upper arms were turned up to 170 degrees about their own axis, which twisted the sleeves. Shoulder, elbow, wrist and hand stay where they were. Use this bank, not the older one.
- Team colour in the alpha of the colour texture.
Known, not fixed yet: in the first death the trousers are open between the legs (reads as a dark shadow from the game camera) and a small gap shows at the left wrist; feathers a little finer than on the sheet. Not tested in the running game, only in the browser test scene.

## Zweite Fassung (24.12., nach Paulos Kritik)
- Form und Farbe gegen das Modellblatt abgeglichen: `skripte/ortho.py` legt Front, Seite und Rücken neben die Vorlage (`vergleich-vorlage-front-seite-ruecken.jpg`). Umriss deckt sich zu 89 bis 91 % (Arme stehen bei uns etwas anders).
- Armbrust 10 % kleiner als auf dem Blatt; dazu gehört die neue Bewegungsdatei `bank/xbow2.json/.bin`. `bank/xbow.*` ist veraltet.
- Farben für das laufende Spiel: `skripte/spielfarbe.py` (STAHL=.04 TUCH=.085 TUCHG=.8 TUCHMAX=2.2 NEUTRAL=1 MASKW=.22 LEDER=1.35 METALL=.7 MATT=.04 AOMIN=.42). Blattgenaue Farben werden im Spiel durch Randlicht und Himmelsglanz blass; Stoff mit halber Teammaske wird fast weiß.

## Third version, 2026-12-24 07:15 UTC
Hands with veins, knuckles and dirt; darker eyes; narrow dark embroidered border; no gaps inside the thighs. Same joints, same bank.
