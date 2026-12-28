# Flood movements (great wave)

Five extra movements per figure, 30 pictures per second, in place, all loops. Names:

| name | length | use |
|---|---|---|
| awe | 3 s | stops, stares up at the wave, shifts back a little |
| panic | 1.6 to 2.1 s | flees, looks back once; speed is in the .json under `speed.panic` |
| brace | 2 s | crouched behind shield or weapon, trembling |
| swept, swept2 | 2 s and 2.33 s | tumbles with loose limbs around a centre about 1 m above the origin; the code moves the origin |

`panic` speeds in m/s: Footman 5.96, orc warrior 4.27, Yrsa 5.17, hyena 5.8, wolf 6.8, bear 5.2. At another speed play the clip at (wanted speed / this speed); up to about 1.3 times looks fine by calculation, not looked at in the game.

- `spiel/`: finished game files with ALL movements, old ones unchanged: HU_Footman, OR_Warrior (painted body), HE_Captain (Yrsa's final body of 24 December).
- `tiere/`: movement banks for hyena, wolf and bear. There are no bodies yet.
- `bilder/flood-moves.mp4`: film. The beige animals are test dolls.

`swept` goes below the origin (heads and limbs reach about 0.5 m under it, bear 0.8 m). Raise the origin or let the water hide it.
Start every figure at its own time in the loop and with its own heading, otherwise neighbours tumble alike.

Sources: `clips.py` (fusssoldat), `orc.py` (orc-krieger), `yrsa.py` (yrsa), `beast.py` (duenenfang), each in `../<figure>/skripte/`; `tumble` and `tremble` at the end of `motion.py`. `duenenfang/skripte/jumpsall.py` lists joints that flip within one picture.

Not tested in the running game.
