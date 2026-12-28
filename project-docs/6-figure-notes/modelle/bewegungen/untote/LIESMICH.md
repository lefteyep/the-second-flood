# Undead movements
All built from own key poses, 30 pictures a second, in place, loops closed. **So far only on simple test bodies**, not on the finished figures and not in the running game.

| Figure | Bank (`bank/`) | Clips | Pictures | Joints | Extra joints from 24 |
|---|---|---|---|---|---|
| Grave Guard | guard | 31 | 1758 | 25 | neck |
| Grave Ghoul | ghoul | 31 | 1935 | 28 | neck, toesL, toesR, lamp |
| Executioner | henker | 34 | 2168 | 30 | neck, toesL, toesR, chain1, chain2, chain3 |
| Necromancer | nekro | 31 | 1923 | 27 | neck, clawL, book |

Joints 0 to 23 as in `../SKELETT.md`. Joint positions used: `skripte/fig_<name>.json` (`names`, `heads`, metres, Z up, facing +X, left +Y).
Clip names are the usual ones; the Executioner also has `cast` (Q, hook throw), `castw` (W, shackle), `ult` (R, buried alive). The Necromancer's `attack` clips are spells, `hit` is the moment of release.

## What the finished figure must respect
- Same joint order; positions may differ by a few centimetres, then the clips are recalculated (change `heads`, run again).
- Executioner: axe rigid on itemR, gauntlet and first ring on handL/itemL, each chain link on exactly one chain joint, candle cage rigid on chest.
- Necromancer: whole staff rigid on itemR (grip 1.40 m above its foot), coffins and front of the robe on chest, only the back of the robe on capeA/capeB, book on `book`.
- Ghoul: shovels on itemR/itemL, coffin on chest, lantern on `lamp`.

## Doing it again
`cd skripte; FIG=henker python3 henker.py [clip ...]` writes `out/henker.json/.bin` (4 clips at a time, set `OMP_NUM_THREADS=1`, else ten times slower). `doll.py` builds the test body, `go.sh`, `unfilm.sh` pictures and film (paths point to /root/anim). `../fusssoldat/skripte/einbau.mjs` puts a bank into a .glb. The folder expects `basis_clips.py` as `../clips.py` and the Footman's `motion.py` beside it.
- `regrip`: turns a weapon round its shaft so the wrist stays possible. `hanging`: chain, lantern, book as simulation, baked in. `drape`: cloth of the falling and lying body.
