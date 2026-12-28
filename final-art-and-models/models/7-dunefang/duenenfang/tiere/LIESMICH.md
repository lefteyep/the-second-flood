# Dunefang beasts: golden wolf, muzzled hyena, war mastodon

Hand built in Blender after the sheets `bilder/v4/dune/paulo/entwuerfe/22-goldwolf-real-2.png`, `21-hyaene-tier-real.png`, `28-kriegsmastodon-real.png`.

| Beast | Game file (`spiel/`) | near / middle / far triangles | Full model (`voll/`) |
|---|---|---|---|
| Golden wolf | `DU_GoldWolf.glb` | 43,199 / 9,202 / 2,868 | `DU_GoldWolf_voll.glb`, 571,499 triangles |
| Muzzled hyena | `DU_Hyena.glb` | 45,499 / 9,874 / 2,806 | `DU_Hyena_voll.glb`, 619,040 triangles |
| War mastodon | `DU_Mastodon.glb` | 48,030 / 9,450 / 2,551 | `DU_Mastodon_voll.glb`, 694,399 triangles |

Each game file is about 5.5 MB, one mesh and one material per level, 2048 textures, 29 movements. The `.json` beside it goes into the game with it (height, length, walking speeds, hit times). Full models have no movements; they stand in the rest pose and have the same joints.

## Third round (2026-12-24, after Gemini's critique; Paulo has not judged it yet)
Game files from before this round: `spiel/vor-der-kritik/`. Points kept are in `kritik/gemini/` (hyena.md, wolf.md, mastodon.md).
- All three: darker coat, extra dark where it faces up, dark ring round brighter eyes (`nach.py`, works on the finished pieces, so no new build of the body is needed).
- Hyena: black-brown mane and tail, dark ear backs, horns thicker and further out, muzzle strap no longer covers the snarl, tail longer. A dark mane still turned blond against the sun: that is the game's warm sun edge, not the colour. A little shade in the occlusion map of the dark hair (0.32 to 0.41) stops it.
- Wolf: four scarf coils that pierced each other baked black specks; they are now one common skin (voxel remesh in `lows`, `spiel_t.py`). Long soft folds, cloak closed along the back, claws grow out of the toes.
- Mastodon: long cracks, dark roots and stains painted on the tusks at texel sharpness (`hauer` in `nach.py`), long tufts on legs, belly and crown, blanket sags between the straps.
- Triangles: mastodon 57,668 / 10,920 / 2,949 (near level up from 48,030), wolf 44,339 / 9,527 / 3,235, hyena 45,937 / 10,002 / 2,841. Textures the same size.
- Checked in a private copy of quellstand-29: four team colours, near and middle zoom, walking, striking, falling. Not checked: frame time, the PC, the packing step.
- The brown square on the floor in some pictures belongs to the arena.

## Woven cloth (2026-12-24, after Paulo's note that the mastodon's green cloth looked smooth and plain; Paulo has not judged it yet)
Before and after: `bilder/tuch-mastodon-vorher-nachher.jpg`, `tuch-mastodon-nah-vorher-nachher.jpg`, `tuch-wolf-hyaene-vorher-nachher.jpg`. Files from before: `spiel/vor-dem-tuch/`, `voll/vor-dem-tuch/`.
- Pattern: visible weave, borders of fang triangles, stripes, sewn hide patches, worn and dirty hems (`weben.py`). Leather straps with rusty iron plates are real shapes (`gurt`, `beschlag` in `tuch.py`); the mastodon has two girth and two lengthwise straps, wolf and hyena one each.
- Why it was plain: the cloth had about 5 % of the texture. It is now laid out flat by its own coordinates (along the back, across from the ridge) in one band of the same 2048 texture, about four times as many texels, and the pattern is painted at texel sharpness after the bake.
- Team colour: pattern, straps and patches have team mask 0, the cloth 1 with a median of about 116 to 125 (sRGB). Blue and green wolves, grey and pale before, now show their colour. The corrected colours from `browser/sieben-voelker/figuren` are not needed on top.
- Triangles near rose by 5 to 10 %, textures are the same size. `fehlerMm`: mastodon 0 / 92.11 / 100, wolf 0 / 37.38 / 100, hyena 0 / 30.03 / 100.
- Checked in a private copy of quellstand-29 with nachtrag-2: four team colours, near to far, walking, striking, falling. Not checked: frame time, the PC, the game's own packing step (`schlank.mjs`).
- Rebuild (`skripte/tuch/`, these replace the older scripts of the same name): `neutuch.py NAME` puts cloth and straps on the finished pieces, `fertig_t.sh NAME ID BANK` makes the game file, `voll_t.sh "NAME"` the full model, `alle_t.sh` all three game files. Then `tools/fehlermm.mjs` from the game source. `tuchschau.mjs` and `fallen.mjs` take the pictures; they need `dev/wucht.js` in the game copy.

## Paulo's corrections (2026-12-24, 04:22 Berlin time), built in
Pictures beside the sheets with every point: `bilder/vergleich-wolf.jpg`, `vergleich-hyaene.jpg`, `vergleich-mastodon.jpg`.
- Fur (`tufts` in `skripte/bau.py`): short dense undercoat, over it tufts of about ten strands that run together at the tip. One strand of each tuft is marked as its guide; the game locks are taken from the guides. Own code, not Blender's hair system, because the game needs solid locks.
- Spots: a whole tuft takes the colour of its root, so the edges fray by themselves.
- Cloth and scarf are formed by code on the finished body, not by a cloth simulation.
- Chest and shoulders are built fuller before the fur goes on.
- Colour: `skripte/blattfarbe.py` lays the painted side view's colour changes onto every strand (the mean colour stays), for the wolf's face also the painted front view. `farbmass.py` compares the median fur colour with the sheet.
- The wolf's face got a second round: eyes closer together under a lower brow, thinner lips, longer and finer fur on the muzzle (`FACE` in `wolf.py`).

## Second round (2026-12-24, after the coordinator's look; not Paulo's verdict)
- Wolf: belly drawn up, slimmer lower legs (chest, shoulders and paws stay strong, as Paulo asked), taller pointed ears with dark tips, dark brows, tail carried 24 degrees higher in all movements but the deaths. The raised tail made the biggest difference from the game camera.
- Hyena: painted front view on forehead and eye region, larger eyes, rounder upright ears, belly and thighs higher so the hind legs read longer.
- Cloth (`cloth` in `tuch.py`): hangs straight down from the widest place of the body, few wide folds, narrow notches leave long strips (`strip`, `ab`), thinner. Over the mastodon's rump it hangs down behind and leaves the tail free (`ende`, `mitte`).
- Team colour: the game multiplies the cloth by the team colour. Ochre cloth under the yellow team turned orange, so the game texture of the cloth is pale and only slightly warm (`main` in `spiel.py`). The full models keep the painted ochre.

## What the game needs for long four-legged bodies
- The hit jolt in the figure shader turns everything above 36 % of the height, on a beast the whole trunk: switch it off for these three.
- One collision circle is not enough. Two circles 0.6 m before and behind the middle, radius 0.50, worked for wolf and hyena in test fights (not in the live game). The mastodon was not tested; it is far bigger and needs its own values.
- Turn slowly, about 6 rad/s for wolf and hyena, and use an oval shadow.
- `height` in the `.json` must be used as it is; do not scale the beasts to a human height.
- The team colour lies on the cloth only.

## Checked
- All three in the real arena of a private copy of quellstand-8 (`bilder/im-spiel.jpg`), wolf against hyena in a duel. Not in the live game. Frame time was not measured.

## Known weak points
- The hyena's muzzle is a little slimmer than on the sheet.
- In the arena sun pale fur turns orange; `tone()` in `spiel.py` balances the wolf's coat for that light.
- Lying dead, the mastodon's tusks sink a few centimetres into the ground.

## Rebuild
Scripts are in `skripte/`; the paths inside (`/root/w/...`) must be adapted.
1. `python3 tier.py wolf|hyaene|mastodon` builds the detailed pieces and pictures (about 1.5 minutes). It needs about 7 GB of memory: one animal at a time, otherwise the run is killed and an older file stays in place. `blick.py` and `punkte.py` put it beside the sheet. It needs about 7 GB of memory: one animal at a time, otherwise the run is killed and an older file stays in place. `blick.py` and `punkte.py` put it beside the sheet.
2. `python3 masse_neu.py` writes the joint measurements for the movement engine (`modelle/bewegungen/duenenfang/LIESMICH.md`); `bewegung/mammut.py` makes the mastodon's movements.
3. `sh fertig.sh wolf DU_GoldWolf wolf` makes the game file with movements; `python3 spiel.py wolf voll` makes the full model (about 2 minutes).
4. `rudel.mjs` photographs all three in the arena of a local copy (it replaces three unit files there), `tierschau.mjs` shows single movements.

## Names in the game (from the thread that makes the new races playable, 24 December)
DU_GoldWolf = DF_GoldWolf, DU_Hyena = DF_JawHyena, DU_Mastodon = DF_WarMastodon; no lines in ersatz.js. `fehlerMm` is in the files since the woven cloth.

Left open after the second Gemini look, all optional: shoulder horns of the hyena smooth and plain; small shoulder spikes of the mastodon smooth beside its cracked tusks, its yellow blanket pale in the sun; yellow scarf of the wolf close to the colour of its neck fur.
