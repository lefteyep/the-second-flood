# Gorrak Boarskull, orc hero

Hand-built in Blender (Python), no image-to-3D service. References: `bilder/v3/orcs-gorrak-v4-modellblatt.png` and `bilder/v3/koepfe-gorrak-b.png`.

## Files
| Folder | Content |
|---|---|
| `spiel/` | `HE_Warlord.glb/.json`: game set, levels 145,400 / 64,000 / 28,000 / 12,000 triangles (values of the newest build in the file) plus a 5,000 shape for shadows, 2048 textures, 34 movements |
| `spiel/leicht/` | same file name, lighter set from about 64,000 triangles |
| `voll/` | full model, about 490,000 triangles, 4096 textures, 34 movements |
| `bewegungen/` | movement bank on its own (30 joints, 30 pictures per second) |
| `teile/` | sculpted parts, about 6.8 million points, and the painted sheets |
| `skripte/` | everything needed to rebuild him |
| `bilder/` | comparisons and game photos |

## Into the game
Copy `HE_Warlord.glb` and `.json` from `spiel/` to `game/assets/units/`. Same format as `OR_Warrior`: team mask in the alpha of the colour texture, meshopt packing, `fehlerMm` per level, shadow shape. The coals use an emissive texture. Spell clips: `cast` whirl (Q), `castw` war roar (W), `ult` ground splitter (R).

## Order of work
`gorrak.py` (shape) > `capetausch.py`, `kopftausch.py` (paint moves to the new cape and head) > `gesicht.py` (helmet tilted back, eyes open, nose narrow) > `runde2.py` (new cloak and anvil, calmer skin, scars, nose, feet) > `malt_g.py` with `blattfarbe.py` (colour and fine structure straight from the paintings) > `game_gorrak.py` (4096 textures, about 10 minutes, run it alone: 6 to 11 GB of memory) > `satz_g.sh` (all three sets, about 1 minute) > `blatt_glb.py`, `vorlage_modell.py` (comparison pictures), `gorrak.mjs` (game photos).

The scripts expect their folders under `/root/g` and `/root/w`.

## Team cloth
The game mixes `colour * team * 1.32` by the mask. Cloth needs a mask near 1 and a darker base (about 0.20); a mask of 0.4 to 0.8 turns to pastel. Dirt is dark brown with a mask of about 0.7.

## Version 5 (24 December, after the Gemini critique)
Changed: furnace door glows through every hole and on its inner rim (texture glow, no lamp), cloak in five overlapping torn layers and deeper red, shoulder iron with flat faces, torn bright edges and drips, mane swept back with heavy locks at the root, skull in darker ivory with cracks, skin a little greyer, no more holes in the upper arms. Movements, joints and file names are the same.
- The version before lies in `vor-gemini/`.
- Rebuild: `gorrak.py cape cape2 tier0 tier1 tier2 anvil shard hatch hair chains` > `runde3.py` > `malt_g.py` (OWN, ROH as in runde3.py) > `game_gorrak.py` (RAND=.0004, TRIS=500000, alone, about 11 minutes) > `nach_g.py` (tones on the finished texture, 10 s) > `satz_g3.sh`.
- Pictures: `game-before-and-now.jpg`, `game-four-teams.jpg` in the light of state 29.
