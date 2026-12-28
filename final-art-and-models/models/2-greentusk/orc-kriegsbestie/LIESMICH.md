# Greentusk war beast (OR_WarBeast)
Hand built in Blender by code after `bilder/v3/orcs-kriegsbestie-v4-modellblatt.png`: iron block on the forehead, bone crest, six back plates, a furnace door on each flank (hinge, latch and slots, so it does not read as a wheel), torn shackles.

| File | Triangles |
|---|---|
| `spiel/OR_WarBeast.glb` + `.json` | 82,503 / 32,765 / 13,282 / 5,120 (`fehlerMm` 0 / 32.23 / 54.69 / 99) |
| `voll/OR_WarBeast_voll.glb` | 1,108,489 (no movements, rest pose, same joints) |

One mesh, one material, the 35 joints of the other four-legged figures. 29 movements (`bewegung/`): a heavy walk with one foot at a time in the air, never a gallop; it hammers with the forehead (attack), swings it sideways (attack2) and drops its whole weight from the hind legs (attack3, attack4). Height 3.27 m, length 4.44 m; use `height` from the .json. The old figure was 4.77 m high.

## Second round (2026-12-24, after Gemini's critique, `kritik/gemini/war-beast.md`; Paulo has not judged it yet)
Files from before: `spiel/vor-der-kritik/`, `voll/vor-der-kritik/`.
- Back plates are new: six peaked scales, narrow in front, wider behind, points at the corners and in the middle, one hole each, every one over the next (in `bestie_dress.py`).
- Ram block thicker and deeper, brow crest darker, mane swept back instead of straight up.
- Mane, plates and block turned pale against the sun because of the game's warm sun edge; lower values in the occlusion map (`spiel_o.py`) keep them dark.
- The holes and points of the plates now show in the game; the remarks about them further down are out of date.

## What the game needs
- Hit jolt off, slow turning, an oval shadow. The furnace doors do not glow; a glow would be an extra effect.
- The team colour lies on the cloth only. The cloth texture is grey on purpose, the game multiplies it.

## Checked
- Side, front and back beside the painted sheet: `bilder/vergleich.jpg`.
- In state 17 beside the new orc warrior, 50 degree camera, blue, red, green and yellow team (standing only): `bilder/im-spiel.jpg`.
- State 18: a running match with computer players (crowd, attack, seat of the rider), and walk, blow and fall one by one in the real game view (`partie.mjs`, `fallen.mjs`).
- Lighter levels from the nearest to the farthest zoom, same size side by side: `bilder/nah-bis-fern.jpg` (`fern.mjs`). No pale lines left.
- Feet end up to about 2 cm above or below the ground.
- Differences to the sheet: back plates end straight instead of in a point, fur pokes a little through two of them in the detailed pieces (not seen in the game), holes in the plates hardly visible, face dark below the iron block. Comparison pictures show the detailed pieces before the iron is darkened and rusted for the game sun; game file and full model have the dark iron.
Not checked: frame time with many of them on a real graphics card, a match played to the end.

## Rebuild
`skripte/` and `bewegung/`; the paths inside (`/root/w/...`) must be adapted. One run at a time, each needs 7 to 9 GB of memory.
1. `python3 tier.py NAME side front back` builds the detailed pieces (`NAME.pkl`) and pictures; `vergleich.py NAME out.jpg` puts them beside the sheet.
2. `python3 bewegung/NAME.py` writes the movements (`out/NAME.json/.bin`), `punkte.py` shows them as quick point pictures.
3. `python3 spiel_o.py NAME spiel` makes the game file, `... voll` the full model; `einbau.mjs` puts the movements in; `tools/fehlermm.mjs` of the game source adds `fehlerMm`.
4. `orcs2.mjs`, `orcs.mjs` photographs four teams in the arena of a local game copy.

## Traps found here
- The game file keeps only the outer layer of a cloth and expects its points in the first half. A cloth cut after it was made broke that and came out in shards; `aussen` in the dress files cuts the outer layer first and gives it a new back.
- Pale lines in team cloth came from hundreds of small texture pieces. Laying out the texture on an ironed-out copy of the cloth (`glatt` in `spiel_o.py`) leaves few large ones.
- `pieces` in `blattwerk.py` drops parts smaller than a share of the whole surface: four of six back plates vanished without an error.
- Skin under a blanket is pushed through it when the legs move. `lows` in `spiel_o.py` removes the skin that lies well under the cloth.
- Pale lines in team cloth from afar had two causes. Reducing with Blender moves the texture seams; `naht.mjs` (meshoptimizer) keeps them. And gaps between the cloth pieces in the texture had no team mask; now the cloth has a band of its own and the gaps carry the mask.

Movement check of the second round (24 Dec, private copy of state 29): walking, striking and falling looked right. Frame time and the PC were not checked.

Left open after the second Gemini look: mane tips of the war beast break up into single dots above the back (also before the rework).
