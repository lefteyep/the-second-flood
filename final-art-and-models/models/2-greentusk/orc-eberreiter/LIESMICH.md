# Greentusk boar rider (OR_BoarRider)
Hand built in Blender by code after `bilder/v3/orcs-eberreiter-v4-modellblatt.png`. Rider's head and skin recipe come from the new orc warrior (`modelle/orc-krieger/`).

| File | Triangles |
|---|---|
| `spiel/OR_BoarRider.glb` + `.json` | 98,280 / 38,879 / 16,009 / 7,122 (`fehlerMm` 0 / 26.97 / 40.78 / 63.02) |
| `voll/OR_BoarRider_voll.glb` | 1,178,349 (no movements, rest pose, same joints) |

Boar, rider, spear and shawl are one mesh with one material, 48 joints: the 35 of the other four-legged figures, then rhip rspine rchest rhead rjaw rarmL rforeL rhandL rarmR rforeR rhandR spear rcape. 29 movements (`bewegung/`). Height 2.70 m, length 2.41 m; use `height` from the .json.

## Second round (2026-12-24, after Gemini's critique, `kritik/gemini/boar-rider.md`; Paulo has not judged it yet)
Files from before: `spiel/vor-der-kritik/`, `voll/vor-der-kritik/`.
- The cloth starts further back, ends higher and opens wider at the tail, so boar, legs and tail show from the play camera.
- Snout with a clear raised disc in front of a narrower muzzle.
- The rider's back mane is narrower and shorter, so the shawl in team colour shows from behind.
- Left as it was: one tusk with iron band on each side. The second pair in the painted side view is the far side's tusk, the painted front view shows one on each side.

## What the game needs
- Hit jolt off for this figure (it turns everything above 36 % of the height). State 17 already does that for riders and four-legged figures.
- The team colour lies on blanket, shawl and the wrap of the spear. The cloth texture is grey on purpose, the game multiplies it.
- The spear is part of the mesh; there is no separate weapon.

## Checked
- Side, front and back beside the painted sheet: `bilder/vergleich.jpg`.
- In state 17 beside the new orc warrior, 50 degree camera, blue, red, green and yellow team (standing only): `bilder/im-spiel.jpg`.
- State 18: a running match with computer players (crowd, attack, seat of the rider), and walk, blow and fall one by one in the real game view (`partie.mjs`, `fallen.mjs`).
- Lighter levels from the nearest to the farthest zoom, same size side by side: `bilder/nah-bis-fern.jpg` (`fern.mjs`). No pale lines left.
- Feet end up to about 2 cm above or below the ground.
- Differences to the sheet: simple hooves, flatter face of the rider in the side view, knot of the shawl hidden.
Not checked: frame time with many of them on a real graphics card, a match played to the end.

## Rebuild
`skripte/` and `bewegung/`; the paths inside (`/root/w/...`) must be adapted. One run at a time, each needs 7 to 9 GB of memory.
1. `python3 tier.py NAME side front back` builds the detailed pieces (`NAME.pkl`) and pictures; `vergleich.py NAME out.jpg` puts them beside the sheet.
2. `python3 bewegung/NAME.py` writes the movements (`out/NAME.json/.bin`), `punkte.py` shows them as quick point pictures.
3. `python3 spiel_o.py NAME spiel` makes the game file, `... voll` the full model; `einbau.mjs` puts the movements in; `tools/fehlermm.mjs` of the game source adds `fehlerMm`.
4. `orcs.mjs` photographs four teams in the arena of a local game copy.

## Traps found here
- The game file keeps only the outer layer of a cloth and expects its points in the first half. A cloth cut after it was made broke that and came out in shards; `aussen` in the dress files cuts the outer layer first and gives it a new back.
- Pale lines in team cloth came from hundreds of small texture pieces. Laying out the texture on an ironed-out copy of the cloth (`glatt` in `spiel_o.py`) leaves few large ones.
- `pieces` in `blattwerk.py` drops parts smaller than a share of the whole surface: four of six back plates vanished without an error.
- Skin under a blanket is pushed through it when the legs move. `lows` in `spiel_o.py` removes the skin that lies well under the cloth.
- Pale lines in team cloth from afar had two causes. Reducing with Blender moves the texture seams; `naht.mjs` (meshoptimizer) keeps them. And gaps between the cloth pieces in the texture had no team mask; now the cloth has a band of its own and the gaps carry the mask.

Movement check of the second round (24 Dec, private copy of state 29): walking, striking and falling looked right. Frame time and the PC were not checked.
