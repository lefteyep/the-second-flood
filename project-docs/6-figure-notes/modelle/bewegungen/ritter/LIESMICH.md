# Knight movements (HU_Knight, rider and horse in one figure)
30 clips, 1815 pictures, 30 a second, in place, loops closed. Calculated for the finished figure's joint table (`modelle/menschen/ritter/gelenke.json`), first looked at on a simple test body; idle, one attack and all three deaths then also in stills on the finished `HU_Knight.glb` (`bilder/tode-am-koerper.jpg`), nothing to correct. Not seen in the running game. Film: `bilder/knight-moves.mp4`. Bank: `bank/knight.json` + `knight.bin`.

- 57 joints: 0 to 23 rider in the Footman's order, 24 to 56 horse, names in the bank file and in `../SKELETT.md`.
- Speeds in m/s: walk 1.45, walk2 1.30, run 5.0 (lance level), run2 4.8, panic 7.6 (flood). At another speed play the clip at (wanted / this).
- Five blows (`attack` to `attack5`): thrust along the neck, stab down, across to the left, the horse rears and strikes, sweep. Each 45 pictures, `hit` 0.3864 (picture 17 of 44).
- Deaths: the horse falls, the rider leaves the saddle and the lance leaves his hand. `land` is the second in which the body hits the ground: 0.8, 0.6, 1.1.
- **Reins and stirrup straps** are stretched between horse and rider. In the three deaths rider and horse part by up to several metres, so these straps would stretch like rubber. Hide them there or weight them to the horse alone.
- Known small gaps: left hand 11 cm from its goal while he pats the horse (`idle2`) and 10 cm early in `death3`; the rider's thighs and skirt turn fast at picture 27 of `death2`.

## Run again
`run.sh` (about 20 s) with `OMP_NUM_THREADS=1`. Another joint table: replace `measured.json`. The scripts expect `tmotion.py` in `../tier/`, `motion.py`, `clips.py`, `jumpsall.py` and `write.mjs` one folder higher, and the Footman bank in `../out/footman.bin`. `write.mjs IN.glb OUT.glb knight.json` puts the bank into a skinned file with the same 57 joints.
