# Scenes: hero entrance, barracks fall, victory, defeat (for state 25)
State 26 and later already contain all of this. Newer fixes, for state 28: `patch-stand28/` `patch-shezra/`, `patch-tamrin/` `patch-sprung/`; for state 29: `patch-regie/`.

Display only, `sim/` is untouched. Picture sheet of all 18 heroes: `bilder/hero-faces.jpg`. The older versions for states 8 and 9 are in `alt-stand9/`.

## Installing
1. Copy the content of `neu/` into the root folder: `game/js/szenen/` (4 files), `game/assets/units/voll/` (16 models, 80 MB), `tools/szenen*.mjs` (3 test tools).
2. In the root folder: `patch -p1 < szenen.patch`. It changes main.js, render/view.js, render/crowd.js, ui/settings.js, ui/widgets.js, texte/de.js, texte/en.js, css/ui.css and tools/dist.mjs.
3. Shezra: take her newest battle file `modelle/shezra/spiel/HE_BladeDancer.glb` (md5 0d21bba7...). Her full model only fits that one. With the file of state 25 the game simply shows her battle model in the scenes.
4. If the page has a file list, add `game/js/szenen/` and `units/voll/`.

`?szenen=alt` shows the old camera flights. If the folder `szenen/` is missing, they keep running by themselves.

## Full models
| File | Triangles | MB in source | MB in the built version | MB on the graphics card | fits battle file (md5) |
|---|---|---|---|---|---|
| HE_BladeDancer.glb | 307,236 | 5.5 | not measured | not measured | 609c2bfd (new battle file) |
| HE_Gaoler.glb | 360,000 | 4.0 | 2.7 | 12.5 | c402f9a6 |
| HE_GraveKing.glb | 359,995 | 4.0 | 2.7 | 12.4 | ee7fc071 |
| HE_Hekka.glb | 359,980 | 7.0 | - | 17.9 | d5546367 |
| HE_Huntress.glb | 359,489 | 3.7 | 2.3 | 11.5 | 60c3354c |
| HE_Iva.glb | 360,000 | 4.4 | - | 13.4 | c3479d84 |
| HE_MothSeer.glb | 329,974 | 4.1 | 2.8 | 11.9 | 7bc9dd97 |
| HE_Mourner.glb | 351,996 | 4.3 | 2.9 | 12.7 | ded3bc0e |
| HE_Rauk.glb | 359,941 | 6.8 | - | 17.1 | 01bae855 |
| HE_Shaman.glb | 600,257 | 9.6 | not measured | not measured | 25918010 (new battle file) |
| HE_StormMage.glb | 343,299 | 3.5 | 2.3 | 10.9 | 45d0ec3c (new battle file) |
| HE_Tarek.glb | 359,933 | 5.9 | - | 16.1 | edaa9114 |
| HE_WarPriest.glb | 342,575 | 3.5 | 2.4 | 11.1 | 59eaa1d8 (new battle file) |
| HE_Warden.glb | 359,997 | 4.3 | 2.1 | 12.8 | a5c85d25 |
| HE_Warlord.glb | 359,997 | 6.4 | 4.4 | 16.9 | f6b31175 |
| OR_Warrior.glb | 360,000 | 6.1 | 4.2 | 16.7 | f8b49b10 |

No full model: Yrsa (her battle file already has 300,745 triangles), Nara (her battle file has 247,055; her full model has other joints), Anchor Man (stand-in figure). They play with the battle file.

## How they load
- Only the mesh is loaded. Joints, movements, material and images come from the battle model that is already on the card: no new shader, no new texture.
- Only heroes in the match, and only for a scene: the player's own hero during the loading picture, a second hero when it is bought, the winner's hero when the last barracks falls (for orcs also the orc warrior). At most two at a time, 34 MB measured for an orc victory. After the scene the memory is freed at once (measured: 0 MB).
- One small step per picture, at most 768 KB of upload. 27 to 35 steps per model, longest step 5 to 9 ms on the cloud processor. Until it is complete, the scene shows the battle model.
- If a file is missing, slow, or belongs to another battle file, the scene plays with the battle model.
- The built version packs figures again (schlank.mjs). The loader can read that, and the check compares triangles instead of points, because packing changes the number of points. dist.mjs leaves out the full models of races that are switched off.
- **A new battle file needs its full model built again**: `SPIEL=<root> node skripte/voll-bau.mjs <full.glb|.roh> <battle.glb> <out.glb> --hoechstens 360000`. For .npz and .fig sources first `python3 skripte/voll-roh.py <source> <out.roh>`. The tool checks joints, rest pose, size and texture layout.

## What plays when
| Occasion | Scene | Camera |
|---|---|---|
| start | flight, on home maps their own opening, then the hero's entrance on the beat of the race's music | yes |
| second hero bought, playing alone | entrance, a good 5 s, the match stands still | yes |
| hero bought back, or online | dust and light only | no |
| last barracks of the own team, others play on | collapse, 2.5 s | yes |
| end | collapse 2.5 s, then victory 6.2 s or defeat 6.6 s, then the end screen | yes |

Any key, click or the wheel ends a scene. Setting "Filmszenen": all, start and end, off.

## Faces
The camera reads the head position and direction from the movement and places itself in front of the face, for a bowed head lower down. Exceptions per hero (other movements, light) are in the table `HELD` in `drehbuch.js`: they avoid raised open hands and hidden faces. Fallen heroes are laid on the ground in the defeat scene.

## Checked (without a graphics card)
- Entrance of all 18 heroes, victory of all seven races, defeat with eight different fallen heroes, openings of the maps hirsch, glocke and ochse: pictures looked at. The other home maps were not looked at with an entrance.
- `node tools/szenen-ablauf.mjs ablauf|sieg|ohne` (one at a time, memory): start, skipping, second hero through the real rules, online state (imitated), victory in full, defeat skipped, missing models, low graphics. All good. "sieg" and the entrances of elves, orcs and Nightsworn also on the built version.
- The number of shaders stays the same during the scenes. 0.5 to 3.0 million triangles per picture, the flight over the Nightsworn home map up to 4.7 million and 553 draw calls.

## Open
- Measured on the RX 5700 XT at 4K High (states 26 and 27, through the coordinator): entrances, purchase, victory and defeat at 10.6 to 12.0 ms on average. The gap of 83 ms at the start is addressed in `patch-stand28/`, not timed again yet.
- A real online match.

## Pictures again
`node tools/szenen-helden.mjs <race> 1.9,3.0 640 [team] [&karte=hirsch]` and `node tools/szenen.mjs <auftritt|kauf|sieg|niederlage|einsturz> <race> 1,3 640 <team>` (HELD=HE_Shaman picks another hero) write to `shots/szenen/`.
