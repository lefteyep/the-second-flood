# Urmok, orc shaman hero (HE_Shaman)

Hand-built in Blender through Python, no image-to-3D service. Body, kettle, chains and cloth follow `bilder/v3/orcs-urmok-v4-modellblatt.png`; face, white war paint and cracks in the kettle (instead of stars) follow the newest hero picture `bilder/v6/menue/einheit/fertig/held_HE_Shaman.webp`.

| Folder | Content |
|---|---|
| `spiel/` | `HE_Shaman.glb/.json`: game set, 145,898 / 62,486 / 27,820 / 11,981 triangles plus a 5,000 shape for shadows, `fehlerMm` per level (0 / 7.7 / 14.4 / 24.8), 2048 textures, 34 movements |
| `spiel/leicht/` | same file name, lighter set from 62,817 triangles |
| `voll/` | full model, 602,821 triangles, 4096 textures, 34 movements |
| `bewegungen/` | movement bank on its own (30 orc joints, 30 pictures per second) |
| `teile/` | painted parts before the reduction |
| `skripte/` | everything needed to rebuild him; `bewegung/` holds the movement engine for two free hands |
| `bilder/` | comparison and game photos |

Into the game: copy both files from `spiel/` to `game/assets/units/`. Team mask in the alpha of the colour texture, meshopt packing, height 2.33, he carries no weapon. Spells: `cast` fire totem (Q), `castw` bloodlust (W), `ult` burning ground (R).

Order of work: `urmok.py` (shape) > `malt_u.py` (colour) > `game_u.py` with TRIS=760000 (textures, about 7 minutes, run it alone) > `hell.py` (cloth brightness) > `bewegung/urm.py` (movements) > `satz_u.sh` (three sets) > `held.mjs` (game photos).
`stufen2.mjs` replaces `stufen.mjs`: it gives the face its own share of triangles and keeps the texture seams on the fine levels. With the older one dark shards appeared in the face.
Known: bones and bells on his chest are mostly hidden by the hair. The staff of the old sheet is not built.

Painted version for 0.8 (2026-12-24): paint of the three sheets on body, head and chest, the even scale pattern on the skin is gone.
Extra steps after `malt_u.py`: `projektion.py urmok painted.pkl gemalt.pkl` lays the sheets from `bilder/v6/orc-helden/ergebnis/` onto the shape; export with PKL=gemalt.pkl; after `hell.py` run `farbton.py` (colour per material for the game's blue shade: greener skin, rust instead of purple iron; `ton.sh` does this and the three sets in under a minute). Delete `T_*_C0.png` and `T_*_C1.png` before each new export. `spiel/vor-malerei/` keeps the game file from before the painting. `teile/gemalt_*.pkl.gz` holds the painted parts.

`szene/`: mesh-only full version for the entrance scenes, made with `szenen/skripte/voll-bau.mjs` from `voll/` and `spiel/`. It only fits the battle file it was built with; after a new `spiel/` file build it again.


Last polish after Paulo's notes (2026-12-24): collar ends at the shoulders and the kettle stands free (`fr` in `mantle_sd`), grey stone instead of brown iron, bells and bones on the shoulders that move with the cloth (`anhang`, `w_schulter` in `game_u.py`), forearms in front of the body in the standing movements (`N1`, `N2` in `bewegung/urm.py`), hotter cracks between the coals, warm light on rim, chains and hair painted into colour and glow at the end of `projektion.py` instead of a real lamp. `urmok_bau.sh` and `ton_u.sh` rebuild him. File from before: `spiel/vor-feinschliff/`.

After the Gemini review (2026-12-24 evening): coals 28 units deeper with a lit inner wall, more and longer tears in all cloth layers (`urmok.py`), cracked war paint, silver crown and lit eyes (end of `projektion.py`). The game file now carries a glow picture (`GLOW=1.1` in `satz_u.sh`, new curve in `orcglb.py`); without it eyes and coals are only coloured. `exp_u.sh` does the whole export. File from before: `spiel/vor-kritik/`. Pictures: `bilder/kritik-vorher-nachher.jpg`.

Eyes and mantle (2026-12-24, late): amber iris with slit pupil and low glow, 26 times texture density for the eyes (they had 7 to 9 pixels before); mantle strips no longer stretch when the arms go up (`tuchgew_u.py`, `tuchgew_u.npz`, preview `dehnbild.py`). New file sizes and triangles: `python3 pruef.py`; full 590,422 triangles. Before: `spiel/vor-umhang/`.
