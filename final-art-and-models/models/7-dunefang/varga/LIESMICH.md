# Varga, Dunefang hero (net huntress)

State 5 (arms, eyes, snarl, scarf, net; see the last section). State 3 (fangs on the belt in front of the skirt): skirt with wide torn strips and a long front point, back cloth torn at the sides and end. Both glb files changed together.

Built from `bilder/v6/dritte-helden/ergebnis/dunefang-varga-modellblatt-b.png` and `KORREKTUREN-3D.md`. Paulo has seen the first comparison (18:23 UTC), no verdict yet.

| File | What | Goes to |
|---|---|---|
| `spiel/HE_Varga.glb` + `.json` | battle file, 150,000 / 90,000 / 50,000 / 27,000 / 15,000 triangles + shadow 3,200, 2048 pictures, 34 movements, md5 baadef0a | `game/assets/units/` |
| `szene/HE_Varga.glb` | full model for the scenes, 373,884 triangles, only the mesh, fits exactly the battle file above | `game/assets/units/voll/` |
| `voll/HE_Varga_voll_4096.glb` | full model with 4096 pictures and all movements, for portraits | not in the game |

## Putting her into the game (tested in a local copy of state 29 + addendum 1)
1. Copy the two files. `groesse` is 0.96 in the .json (heroes are drawn 1.26 times larger on top).
2. `game/js/render/ersatz.js`: delete the line with the stand-in for HE_Varga, or the game keeps showing the stand-in.
3. `game/js/szenen/voll-lader.js`, table VOLL: add `HE_Varga: 5.4`.
4. `game/js/szenen/drehbuch.js`, table HELD: add `HE_Varga: { ton: 1.3 }` (she is dark in the shade of the gate otherwise; entrance looked at with 1.3).
5. Her switch `dritteHelden` stays as it is; only the coordinator turns it on.

## Movements
- Spell clips match the windup times in abilities.csv: `cast` hook net, `castw` leap, `ult` five stabs 0.25 s apart, then a howl.
- The trailing net has six joints of its own (net1 to net6); its movement is calculated into the clips, the game needs no physics. The net shows about one body height on the ground.
- Joints: 39, order in `skripte/rigv.py` (NAMES). Joint 4 is the head.
- Width of the body without net and cloth about 2.0 to 2.1 m when standing, so the 0.9 m body radius in the rules fits.

## Checked
- In the real game light: team cloth in full blue (no yellow-green fault), spear blade dark, fur sand-grey. Other team colours not looked at.
- Beside Rauk and the blade wolf from the 50 degree camera; entrance scene with the full model.
- Not checked: speed on the PC, victory and defeat scenes, the built (packed) version.

## Building again
`skripte/bau.py` bakes (100 s), `skripte/fertig.sh voll` makes all files (30 s), `skripte/bewegungen/alle.sh` calculates the movements. Paths in the scripts point to `/root/v`. Fast contact sheets of movements without Blender: `skripte/blitz.py`; stretched places in a movement: `skripte/dehn.py`.

## Softer fur (24 Dec, state 4)
After the bake, `V=.95 python3 skripte/fellweich.py ../aus/voll ../aus/vollw` (1 min) repaints the coat along the hair direction and replaces the leaf-shaped locks by slim ribbons whose normals come from a smoothed body field (5.5 cm); then `QUELLE=vollw bash fertig.sh voll`. No alpha, no shader change, same picture sizes. Before and after: `bilder/varga-fell-vorher-nachher.jpg`. State 3 lies in `alt-3/`.

## Arms, eyes, scarf, net (24 Dec, state 5)
- Arms: muscle furrows in the sculpt, more picture room for the arms (`DENS`, `KEEP` in `bau.py`), short real ribbons on top (`fellweich.py`). Picture sizes unchanged.
- Eyes: iris and pupil painted (right amber, left ice blue). New small emissive picture (512) in the glb: the eyes and a soft glow on the lids, so they can be read from the play camera (`SCHEIN` in `spiel.py`). The game already supports emissive pictures on heroes, no shader change.
- Snarl: folds limited to the bridge and upper lip (`rkopf.py`). Driven by depth alone they made hard terraces on brow and cheek.
- Scarf slimmer, bone plates larger, net with wider meshes, 16 hooks and 17 weights.
- Commands: `V=.95 python3 varga.py head body net scarf pad; python3 vpelz.py; python3 bau.py 4096 236000 ../aus/neu; python3 fellweich.py ../aus/neu ../aus/neuw; QUELLE=neuw bash fertig.sh voll` (about 6 min).
- Looked at in a local copy of state 29 with addenda: entrance (0.5, 1.7, 3.2, 4.0 s), standing, walking, attack. Run and fall one step earlier, before the glow on the lids. Not checked: speed on the PC, other team colours, packed version.
- Painting, before, now: `bilder/varga-gemaelde-vorher-jetzt.jpg`. State 4 lies in `alt-4/`.
