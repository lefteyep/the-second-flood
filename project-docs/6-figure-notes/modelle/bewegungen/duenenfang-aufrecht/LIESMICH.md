# Upright Dunefang movements
Own key poses, 30 pictures a second, in place, loops closed. **So far only on simple test bodies** built round `../../duenenfang/masse/gelenke.json`, not on finished figures and not in the running game. Film: `bilder/dunefang-moves.mp4`.

| Figure | Bank (`bank/`) | Clips | Pictures | Joints | Extra joints from 24 |
|---|---|---|---|---|---|
| Hyena warrior | hyk | 31 | 1846 | 34 | neck, toesL, toesR, clawL, clawR, tail1, tail2, earL, earR, ball |
| Rauk | rauk | 34 | 2344 | 33 | neck, toesL, toesR, clawL, clawR, tail1, tail2, earL, earR |
| Skull hyena | salz | 34 | 2346 | 36 | like the warrior, then chain1, chain2, ball |

Clip names are the usual ones; both heroes also have `cast` (Q), `castw` (W), `ult` (R). Their spells have no rules yet, so the meaning is a proposal:
- Rauk: Q howl that calls the pack, W ram with the shoulder, R leap that splits the ground.
- Skull hyena: Q one turn overhead and the ball thrown out in a line, W full turn that mows everything round him, R three turns, leap, both fists on the ground.

`hit` is the moment the ball or hammer head arrives, not the hand.

## What the finished figures must respect
- Same joint order and names; positions may differ by some centimetres. Change `heads` in `fig_<name>.json` and run again.
- Chain and ball are a baked pendulum. Hyena warrior: links and ball stiff on `ball`, pivot at the ring. Skull hyena: links on chain1, chain2, the last links and the ball on `ball`. The whole shaft rigid on itemR.
- Rauk: whole hammer rigid on itemL, handle straight, 1.107 m from grip to the middle of the head. In the great blows his right hand slides along the shaft in front of the left one; shaft radius near 3.6 cm fits.
- Tail on tail1/tail2, ears on earL/earR, the raised heel belongs to foot, the pads to toes.

## Doing it again
`cd skripte; OMP_NUM_THREADS=1 FIG=rauk python3 rauk.py [clip ...]` writes `out/rauk.json/.bin`. `salz.py` takes the warrior's blows and deaths larger and slower (`scale`, `slow` in its fig file) and has its own walks, stands and spells. The folder expects `basis_clips.py` as `../clips.py`, `motion.py` from the Footman folder beside it and the folder `../untote/skripte` for the rest. Checks: `ball.py salz ball`, `ham.py`.
