# Nightsworn figures for the browser game
Nine figures, .glb + .json, seven levels each, made with modelle/methode/stufen.mjs (soldiers about 90,000 / 62,000 / 40,000 / 24,000 / 14,000 / 8,000, heroes about 135,000 / 90,000 / 60,000 / 36,000 / 20,000 / 11,000, the last one only for the shadow), 2048 textures, `fehlerMm` written.
Checked in quellstand-13 (battle view, 50 degrees; walking and attacks looked at for Rib Archer, Selka and Executioner), not in quellstand-15.

| File | Name in the game | Movements | Colours |
|---|---|---|---|
| UN_GraveGuard | Grave Guard | 31 | painted |
| UN_GraveGhoul | Grave Ghoul | 31 | painted |
| UN_Necromancer | Necromancer | 31 | painted |
| UN_RibArcher | Rib Archer | 30 | painted |
| UN_CryptColossus | Crypt Colossus | 31 | painted |
| UN_CoffinThrower | Coffin Thrower | 30 | painted |
| HE_GraveKing | Hadrek | 34 | painted |
| HE_Gaoler | Executioner (ID stays Gaoler) | 34 | painted |
| HE_Mourner | Selka | 32 | painted |

What the game has to do itself:
- Executioner, `cast`: draw the flying chain.
- Coffin Thrower: draw the flying burning coffin from the event `release` on; the coffin on the arm is hidden until `draw`.
- Rib Archer: start the bolt at `release`; the bolt in the hand is hidden until `draw`.
- Selka: `cast` = Q, `castw` = W, `ult` = R; launch the sound at `release`; `death2` pulls her into the ground on purpose. 27 joints (sleeves).
- Settings for a new import: ../../skripte/browser/import_figs-nightsworn.patch (against tools/blender/import_figs.py of quellstand-15), then the movements with einbau.mjs, then stufen.mjs last (not fehlermm.mjs).
- No wheels, no hand signs, no moths on any of them.
Painted sheets laid back on 2026-12-24, 09:57 UTC.

## voll/ : full models for scenes (entrances, victory, portraits)
All nine, 351,000 to 379,000 triangles, 4 to 5 MB each, 12 to 14 MB on the card. They go to `assets/units/voll/` and are only the mesh; pictures, joints and movements come from the battle file of the same name (szenen/LIESMICH.md). They fit exactly the .glb files here: when a battle file changes, run `skripte/voll.sh <Name> <UN|HE>` again, else the game falls back to the battle model.
Executioner with `FEST=augenglimmen=.02`, Selka with `SKULPTUR=.../selka-kopf/bau/Mourner_skulptur.pkl FEST=neu_haar=.004`.
The three heroes were tried in the entrance scene (quellstand-9 with szenen.patch): they load (12.4 to 12.7 MB, longest step 3.6 ms in the cloud) and look clean. The six units only as close-up renders in rest pose. Camera to do: it was set for Yrsa, at 4.6 s the Executioner and Selka turn their faces out of view.
