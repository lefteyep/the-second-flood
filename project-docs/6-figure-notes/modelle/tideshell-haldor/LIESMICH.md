# Haldor Deepcall (HE_Haldor), finished 24 Dec 2026, version 3 (face, hands and horn up close)
Version 1 rated good by Paulo on the dashboard, in 3D and in the game (24 Dec 2026, reported by the coordinator). Version 2 answers Paulo's note on the entrance picture, version 3 the Gemini notes (kritik/gemini/haldor.md); both are not judged yet.
## Files
- spiel/HE_Haldor.glb + .json: battle file, 33 movements, five levels 143,937 / 91,385 / 41,263 / 26,279 / 20,411 triangles (error 4.4 / 4.7 / 6.0 / 28.0 / 28.6 mm, the last two thin out hair and beard) and a shadow level.
- szene/HE_Haldor.glb: entrance and victory model, 356,064 triangles. voll/HE_Haldor-voll.glb: full model, 4,246,906 triangles.
- bilder/: painting beside 3D, from above, in the game.
- Build scripts: ../tideshell-bram/skripte/ (haldor.py, bewegungen/haldor.py).
## Putting him in the game
1. Copy both files from spiel/ to game/assets/units/, the scene model to the entrance models.
2. Remove the HE_Haldor line from game/js/render/ersatz.js. He only appears with dritteHelden: true.
## New in version 3
A real split in the horn with wider staples, milky eyes with a veiled iris (he is blind in the painting, the missing pupil is on purpose), grey hair and thin grey brows instead of black bars, hands with creases, veins and nails, moustache parted at the mouthpiece, no gap at the shoulder plate, calmer shell plates. Movements are unchanged.
## New in version 2
The blow pipe reaches the lips from the front, the right hand is a closed fist around the horn's neck below the wide part, the horn tilts 10 degrees lower in every blowing movement (MUND and TIEF in bewegungen/haldor.py), the lower shoulder plate is narrower, the mail shinier. Hand and horn joints moved: .glb, .json and entrance model must be replaced together.
## Weapons and movement marks
Horn in the right hand (itemR), blade in the left (itemL). R ult: hit, wave2, wave3 lie 0.8 s apart like the three waves in the rules, hold is the end of the last blast.
## Size
Body 0.99 m wide, 0.65 m deep, 2.00 m high, horn tip 2.59 m. Radius 0.83 m in the rules fits, no change needed.
## Checked in the cloud
Version 3 on state 29 with addenda 1 and 2: entrance scene, standing, Q in a real battle. Version 1: also striking and R. Not checked on the PC.
## Known
Two barnacles on the chest and on the knee plate can read as eyes up close, the mail is very regular, the horn band sits slightly low.
## Build again
`VOLL=1 python3 haldor.py spiel`, movements `FIG=haldor python3 haldor.py` in bewegungen/, then `fertig.sh haldor HE_Haldor 2.1`. Without VOLL=1 the old full model stays and the entrance model comes out with the old shape, without an error.
