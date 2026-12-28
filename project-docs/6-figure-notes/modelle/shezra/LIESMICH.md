# Shezra, orc heroine (HE_BladeDancer)

Hand-built in Blender through Python, no image-to-3D service. The upright female body follows the newest hero picture (`bilder/v6/menue/einheit/fertig/held_HE_BladeDancer.webp`); legs, claws, mane blades and iron follow the older sheet (`bilder/v3/orcs-shezra-v4-modellblatt.png`), which still showed a hunched body.

| Folder | Content |
|---|---|
| `spiel/` | `HE_BladeDancer.glb/.json`: game set, 145,726 / 63,765 / 28,056 / 11,833 triangles plus a 5,000 shape for shadows, `fehlerMm` per level, 2048 textures, 34 movements |
| `spiel/leicht/` | same file name, lighter set from 63,640 triangles |
| `voll/` | full model, 312,217 triangles, 4096 textures, 34 movements |
| `bewegungen/` | movement bank on its own (30 orc joints, 30 pictures per second) |
| `teile/` | painted parts before the reduction |
| `skripte/` | everything needed to rebuild her; `bewegung/` holds the two-handed movement engine |
| `bilder/` | comparison and game photos |

Into the game: copy both files from `spiel/` to `game/assets/units/`. Team mask in the alpha of the colour texture, meshopt packing, height 2.45. Spells: `cast` leap (Q), `castw` mirror images (W), `ult` dance with eight cuts (R).

Order of work: `shezra.py` (shape) > `malt_s.py` (colour) > `game_shezra.py` with TRIS=720000 (textures, about 6 minutes, run it alone) > `bewegung/shez.py` (movements) > `hell.py` (cloth brightness, bronze ear rings) > `satz_s.sh` (three sets, with `stufen2.mjs`) > `held.mjs` (game photos).
Known: in some fast moments (attack6, cast, idle3, death2, swept) a wrist bends more than a real one would. The hole pattern of the arm guards is rougher than in the painting.

Second version (2026-12-24): coarse weave with big folds, soaked hems, pores, age spots, warmer knuckles, war paint, relaxed free hand, visible ear rings, clearer team colour. `shezra_v2.py` is the shape script of the first version.

Painted version for 0.8 (2026-12-24): paint of the four sheets on body, head, chest and glaive, calmer sleeve folds.
Extra steps after `malt_s.py`: `projektion.py shezra painted.pkl gemalt.pkl` lays the sheets from `bilder/v6/orc-helden/ergebnis/` onto the shape; export with PKL=gemalt.pkl; after `hell.py` run `farbton.py` (colour per material for the game's blue shade: greener skin, rust instead of purple iron; `ton.sh` does this and the three sets in under a minute). Delete `T_*_C0.png` and `T_*_C1.png` before each new export. `spiel/vor-malerei/` keeps the game file from before the painting. `teile/gemalt_*.pkl.gz` holds the painted parts.

New glaive (2026-12-24): `klinge.py` traces outline, bevel, drips and holes of the blade from the hero picture and sets its colour; `malt_s.py` and `projektion.py` leave it alone (attribute `fest`), because the painted glaive sheet still shows the old lumpy shape. `farbton.py` gives everything on joint 20 more contrast, so the edge stays bright. `glefe.sh` rebuilds blade, paint and export (about 8 minutes), `ton_s.sh` makes the three sets. `spiel/vor-glefe/` keeps the game file with the old blade.

The seven hair blades come from `klinge.py` too (C1 the big front one, C2 the six behind it), placed by `crest()` in `shezra.py`.

`szene/`: mesh-only full version for the entrance scenes, made with `szenen/skripte/voll-bau.mjs` from `voll/` and `spiel/`. It only fits the battle file it was built with; after a new `spiel/` file build it again.


Last polish after Paulo's notes (2026-12-24): thicker hair blades with a wedge at the root (`fuss` in `klinge.py`), slanting bands on the breast cloth and grooves under the chains (`bahnen`, `kettendruck` in `shezra.py`, which reads `ketten.npy`), braids behind the ears, dark contact under the chains (end of `projektion.py`), shinier and lighter raised muscles (`musk` in `malt_s.py`, roughness step at the end of `farbton.py`), glaive held further out in the standing movements (`N1` in `bewegung/shez.py`). Delete `T_*_O1.png` too before a new export. File from before: `spiel/vor-feinschliff/`. Before and after: `bilder/vorher-nachher.jpg` (`punkte.py`).

After the Gemini review (2026-12-24 evening): open V neck, torn layered sleeves and longer hem tears (`shawl_sd`, `bust_sd`, `skirt_sd`), forearm guard close to the arm (`bracers`), crest as brown bone and darker olive skin (`farbton.py`, material 5 and 1), cloth brightness `HELL=142`. `exp_s.sh` does the whole export. File from before: `spiel/vor-kritik/`. Pictures: `bilder/kritik-vorher-nachher.jpg`.

Sleeve fix (2026-12-24, late): the torn sleeve strips stretched into spikes when an arm went up. `tuchgew.py` gives every strip the joint share of the cloth it hangs on (`tuchgew.npz`, read by `game_shezra.py`); run it again after a new `shawl`. `dehn.py` measures the stretch over all movements. Triangles now 145,787 / 63,742 / 28,115 / 11,840, full 312,162. Before: `spiel/vor-aermel/`.
