# Bram Holdfast (HE_Anchor), finished 24 Dec 2026, version 5
Version 5: the anchor rests free of the right shoulder plate in idle, idle2 and idle3 (it cut up to 23 mm into it), the crack in the chest plate is deeper with two iron staples, the pale threads in the cloth stay at the hem, shoulder plates a little darker so they don't burn out from behind. Only those three movements changed.
Version 4 answers Paulo's four points of 24 Dec, 21:12 UTC and is not judged yet either: cape narrower at the shoulders (right plate shows), one loose scarf instead of five rings, rope laid on the cape and moving with it, anchor over the right shoulder in idle, idle2 and idle3, shell plates darker with more relief, barnacle clusters, rough wool. Movements were calculated again: .glb and .json belong together.
Version 2 rated good by Paulo on the dashboard, in 3D and in the game (24 Dec 2026, reported by the coordinator). Look follows bilder/v6/spielbilder/ergebnis/37-hero-bram-armour-b.png.
## Files
- spiel/HE_Anchor.glb + .json: battle file, 33 movements, five levels 159,991 / 88,657 / 49,740 / 27,153 / 14,445 triangles (error 4.2 / 5.0 / 5.9 / 7.1 / 8.3 mm) and a shadow level.
- szene/HE_Anchor.glb: entrance and victory model, 359,936 triangles. voll/HE_Anchor-voll.glb: full model, 2,815,844 triangles.
- bilder/: painting beside 3D, from above, in the game.
- bram-wurf-und-ersatz.patch: two small changes to the game source, tested on state 29 with addendum 1.
- skripte/: build scripts for Bram AND Haldor, movements in skripte/bewegungen/.
## Putting him in the game
1. Copy both files from spiel/ to game/assets/units/, the scene model to the entrance models.
2. Remove the HE_Anchor line from game/js/render/ersatz.js, otherwise the stand-in stays.
3. Suggested: the HE_Anchor_Q line in game/js/render/vfx/voelker.js. In his throw the anchor leaves the hands 0.30 s after the command, lands at 0.43 s and is back in his hands at 1.9 s. With the old line a second anchor flies while he still holds his own.
## Movement marks (share of the clip)
Q cast: hit, release, rope, back. His own anchor waits below the ground between release and back.
## Checked in the cloud
Version 5: standing and entrance. Version 4: standing, striking, throwing, entrance. R only in earlier versions. Not checked on the PC.
## Known
The cape has two long falls at the sides as in the newest picture; the middle of the back stays short as on the older sheet. In one swing (attack) the end of the anchor rope shows through the cape for a moment. Pale shell plates burn white in the game sun, so the game build tones them down (G.schale in bram.py, function SCHALE in skripte/paket.py; .43 of the painted brightness keeps the relief in direct sun, .62 did not). The full model has the same tones.
## Build again
`VOLL=1 python3 bram.py spiel`, movements `FIG=bram python3 bram.py` in bewegungen/, then `fertig.sh bram HE_Anchor 2.2`. The scripts expect the folder layout ~/w/s and ~/w/bew.
