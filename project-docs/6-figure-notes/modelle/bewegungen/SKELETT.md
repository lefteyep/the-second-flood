# Skeleton and weights for every figure of the browser game

**Weights: at most 3 joints per vertex.**
- The game files (.glb) and the game's shader can take 4 (`skinIndex` and `skinWeight` are vec4 in `game/js/render/materials.js`).
- Our own .fig format (`egame.py`) keeps only 3, so a fourth weight is lost on the way. The Footman in game version 0.2 uses 3 at most.
- 3 therefore works everywhere. A figure that never passes through .fig may use 4. The movements work with either.

**Joints: the first 24 are always the same, new ones go at the end.** Bind pose: metres, Z up, facing +X, left is +Y.

0 root, 1 hips, 2 spine, 3 chest, 4 head, 5 jaw, 6 capeA, 7 capeB, 8 skirtF, 9 skirtB, 10 armL, 11 foreL, 12 handL, 13 itemL, 14 thighL, 15 shinL, 16 footL, 17 armR, 18 foreR, 19 handR, 20 itemR, 21 thighR, 22 shinR, 23 footR

| Figure | added joints |
|---|---|
| Footman | none (24) |
| Orc warrior | 24 neck, 25 toesL, 26 toesR, 27 clawL, 28 clawR, 29 belly (30) |
| Yrsa | 24 neck, 25 capeC, 26 capeL, 27 capeR, 28 braid, 29 padL, 30 padR, 31 braid2 (32) |
| Grave Guard | 24 neck (25) |
| Grave Ghoul | 24 neck, 25 toesL, 26 toesR, 27 lamp (28) |
| Executioner | 24 neck, 25 toesL, 26 toesR, 27 chain1, 28 chain2, 29 chain3 (30) |
| Necromancer | 24 neck, 25 clawL, 26 book (27) |
| Tideshell soldier | 24 neck, 25 padL, 26 padR (27) |
| Tideshell harpoon shooter (`../tideshell-harpunier/`) | 24 neck, 25 padL, 26 padR, 27 string, 28 limbL, 29 limbR; bow on itemR, loaded harpoon on itemL (30) |
| Tideshell claw fighter (`../tideshell-scherenkaempfer/`) | 24 neck, 25 padL, 26 padR; itemR and itemL are the movable claw fingers (27) |
| Crossbowman (movements: armbrustschuetze/) | 24 string, 25 limbL, 26 limbR; crossbow on itemR, bolt on itemL (27) |
| Knight (movements ready: `ritter/`) | 0 to 23 rider, 24 to 56 horse: hHips, hSpine, hChest, hHead, hJaw, pennant1, pennant2, clothL, clothR, hArmL, hForeL, hKneeL, bladeL, hThighL, hShinL, hHockL, hArmR, hForeR, hKneeR, bladeR, hThighR, hShinR, hHockR, neck1, neck2, hoofFL, hoofFR, hoofHL, hoofHR, tail1, tail2, earL, earR (57) |
| Orc axe thrower (`orc-axtwerfer/`) | as Orc warrior (30) |
| Orc berserker (movements ready: `orc-berserker/`) | 24 to 29 as the orc warrior: neck, toesL, toesR, clawL, clawR, belly (30); second weapon on itemL |
| Tideshell harpoon heroine (`tideshell-heldin/`) | 24 neck, 25 padL, 26 padR, 27 skirtL, 28 skirtR, 29 sash1, 30 sash2, 31 hair (32) |
| Halberdier (movements ready: `hellebardier/`) | the Footman's 24; the whole halberd on itemR, nothing of the hand there, because the shaft slides and rolls in the fist; axe edge direction in its LIESMICH.md |
| Undead Crypt Colossus (movements ready: `untote/fertig/CryptColossus`) | 24 neck (25) |
| Undead Coffin Thrower (movements ready: `untote/fertig/CoffinThrower`, with a joint of its own for the coffin `CoffinThrower_26`) | arm/fore/hand = legs of the front bearer, 24 neck (25), 25 coffin in the second version |
| Undead heroine Selka, Mourner (movements ready: `untote/fertig/Mourner`, body with the two extra joints `Mourner_27.fig`) | 24 neck (25), 25 sleeveL, 26 sleeveR (elbows; the wide sleeves hang and swing by themselves). No feet: thigh, shin and skirts are the robe |
| Undead Rib Archer (movements ready: `untote/fertig/RibArcher`) | 24 neck (25), itemR = whole crossbow with string, itemL = the bolt (leaves the weapon at `release`, back at `draw`) |
| Human Rune Guard (movements ready: `runenwache/`) | none (24, as the Footman) |
| Human fire cannon with two men (movements ready: `feuerkanone/`) | own list of 56: `menschen/kanone/gelenke.json`; linstock on a_itemL, rammer on b_itemR, ropes in a_itemR and b_itemL |
| Human priest Tamrin (movements ready: `tamrin/`) | 24 neck, 25 padL, 26 padR, 27 to 38 coat rFL uFL rSL uSL rBL uBL and the same for R (39) |
| Human storm mage Orvell (movements ready: `orvell/`) | as Tamrin, then 39 capeSL, 40 capeTL, 41 capeSR, 42 capeTR (43) |
| Elf warden Thessar (movements ready: `thessar/`) | 24 neck, 25 to 32 loincloth strips rFL uFL rSL uSL rFR uFR rSR uSR, 33 to 36 cape sides, 37 and 38 hair, 39 beard (40) |
| Elf huntress Sunnive (movements ready: `sunnive/`) | 24 neck, 25 to 28 cape sides, 29 hood, 30 to 32 braid, 33 string, 34 limbT, 35 limbB (36) |
| Elf queen Maelis (`maelis/`) | 24 neck, 25 to 36 split coat (r/u, F/S/B, L then R), 37 to 40 cape sides, 41, 42 hair, 43 to 48 braids, 49 sleeveL, 50 sleeveR (51) |
| Hyena warrior | 24 neck, 25 toesL, 26 toesR, 27 clawL, 28 clawR, 29 tail1, 30 tail2, 31 earL, 32 earR, 33 ball (34) |
| Rauk | the same without ball (33); hammer rigid on itemL |
| Tusk thrower, salt caller (Dunefang; movements in use for all five upright Dunefang: `../duenenfang/bewegungen-gerade/`) | the hyena warrior without ball (33); spear or staff rigid on itemR, quiver on chest |
| Blade wolf (movements ready: `../duenenfang/bewegungen-gerade/kling_u`) | as Tusk thrower (33); sabre rigid on itemR |
| Varga (Dunefang hero; movements and scripts: `../varga/skripte/bewegungen/`) | 24 to 32 as the hyena warrior, 33 to 38 trailing net net1 to net6 (39); spear rigid on itemR, net bundle on itemL |
| Skull hyena | 24 to 32 the same, 33 chain1, 34 chain2, 35 ball (36) |
| Shezra, Urmok (movements made by their own thread: `shezra/bewegungen/`, `urmok/bewegungen/` in modelle/) | the orc warrior's 30; joint places in joints.json there |

Weapons are rigid on itemR, shields on itemL. In the game file the joints are named b0, b1, ... in this order and lie flat side by side.

**Movements:** 30 frames per second, in place, loops with equal first and last frame, no shape keys, under 4,096 frames per figure. Names and guide: `fusssoldat/LIESMICH.md`.
