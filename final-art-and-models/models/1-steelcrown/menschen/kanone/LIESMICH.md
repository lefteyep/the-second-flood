# Fire cannon with two men, HU_Cannon (Steelcrown), 2026-12-24
Built by hand after bilder/v3/menschen-feuerkanone-modellblatt-2.png (wooden runners, no wheels); colours projected from that sheet. The two men are the Halberdier's body (left rope, linstock) and the crossbowman's body (right rope, rammer) without their weapons. That there are two men at the ropes was the coordinator's suggestion, not a decision of the user.
| File | Use | Triangles |
|---|---|---|
| spielfertig/HU_Cannon.glb | battle, WebP textures 2048, 7 levels, fehlerMm on every level | about 105k to 10k, cannon and men together |
| spielfertig/HU_Cannon_ktx2.glb | the same with KTX2 textures | same |
| spielfertig/HU_Cannon_full.glb | portrait and scenes, colour texture 4096 | 420,000 |
- One mesh, one material, 56 joints: gelenke.json. Movements: bank/crew.json/.bin (24 clips of the animation thread, guide in modelle/bewegungen/feuerkanone/).
- Size: cannon 3.0 m long; the men stand in front of it, about 1.75 m ahead of the middle and .72 m to each side. The rules give the unit a radius of 1.20.
- cannon.json/.bin here are older movements of the cannon alone; not needed.
- Rebuild: game_kanone_m.py (17 min, run it alone, needs 12 GB), spielfarbe.py with STAHL=.04 TUCH=.085 TUCHG=.8 TUCHMAX=2.2 NEUTRAL=1 MASKW=.22 LEDER=1.05 METALL=.7 MATT=.04 SCHWARZ=.030 FUTTER=1 AOMIN=.42, kan_nach.py, ship.sh.
- Not seen: a running match. HU_Cannon.json is not made.
