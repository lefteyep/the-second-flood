# Greentusk ogre

Hand-built in Blender (Python), no image-to-3D service. Reference: `bilder/v3/orcs-oger-v4-modellblatt.png`.

## Files
| Folder | Content |
|---|---|
| `spiel/` | `OR_Ogre.glb/.json`: game set, 153,000 / 58,000 / 26,000 / 11,000 triangles plus a 4,500 shape for shadows, 2048 textures, 30 movements |
| `spiel/leicht/` | same file name, lighter set from about 62,000 triangles |
| `voll/` | full model, about 476,000 triangles, 4096 textures, 30 movements |
| `bewegungen/` | movement bank on its own (30 joints, 30 pictures per second) |
| `teile/` | sculpted parts of the shape and the painted sheet (`gemalt.pkl` comes from `malt_o.py`) |
| `skripte/` | everything needed to rebuild him |
| `bilder/` | comparison with the painting and game photos |

## Into the game
Copy `OR_Ogre.glb` and `.json` from `spiel/` to `game/assets/units/`. Same format as `OR_Warrior`: team mask in the alpha of the colour texture, meshopt packing, `fehlerMm` per level, shadow shape. Coals, cracks and eyes use an emissive texture. He stands 3.05 m to the rim of the chimney (`HEIGHTS` in `crowd.js` has 3.0). His arms reach about 1.1 m to each side, the rules give him a radius of 0.90.

## Movements
idle to idle3, ready to ready3, walk, walk2, run, run2, attack (two-handed blow into the ground), attack2 (sweep), attack3 (free paw), attack4 (belly ram), attack5 (stomp), attack6 (two-handed, upwards), hit1, hit2, hithard, block1, block2, death to death3, victory, victory2, awe, panic, brace, swept, swept2. New in the engine: `gr` puts the left hand on the haft (`skripte/bewegung/omotion.py`).

## Order of work
`oger.py` (shape, 2 minutes with V=1.5) > `malt_o.py` (colour and fine structure from the sheet, 90 s) > `game_oger.py` (skeleton, weights, 4096 textures, about 13 minutes, run it alone with `RAND=.0004 bash bake.sh`, otherwise the hair eats the texture) > `bewegung/meshleicht.py`, `bewegung/lauf.py` (movements) > `ende_o.sh` (cloth brightness, last touches in `nach.py`, all three sets with `satz_o.sh`, comparison), `oger.mjs` with `oger.html` (game photos).

The scripts expect their folders under `/root/o` and `/root/w`.

## Not checked
Frame rate with a full army, and the lighter set in the running game. `loch.py` closes small open rings in the iron; `stufen2.mjs` (from Urmok) makes the lighter levels and keeps the texture seams.

## Second version
Skin tone, torn cloak and scars follow the painting: `HAUT` and the tint in `malt_o.py` (skin), `fetzen()` and `risse()` in `oger.py` (cloak), `narben()` in `malt_o.py` (scars, traced from the reddish strokes of the sheet). `loch.loeschen()` moves hair locks away from glowing spots of the texture, which otherwise bleed into them.

## Version 3 (24 December, after the Gemini critique)
Changed: belly grate smaller and flush in the skin, longer shaggy mane, muted grey-olive skin, no single long cloth strips at the armpits, skin beside hems kept. Levels 155,600 / 55,600 / 25,600 / 10,600 triangles plus shadow shape. Movements, joints and file names are the same.
- The version before, with the large grate, lies in `vor-gemini/`.
- Build: RAND=.0004 TRIS=490000 `bake.sh`, alone (14 minutes), then `ende_o.sh`. Tones and coal glow on the finished texture: `nach.py`.
