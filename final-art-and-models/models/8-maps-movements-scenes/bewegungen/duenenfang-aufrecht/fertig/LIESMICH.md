# Rauk, movements for his finished body
`rauk.json` + `rauk.bin`: 34 clips calculated for `modelle/rauk/gelenke.json` ("stand 2", narrower shoulders) and the weighted file `probe/DU_Rauk_probe.glb`. Ten of them looked at on that body in still pictures (idle, walk, run, ready, attack, attack2, attack4, cast, death, victory); not yet in the running game.
Names, `hit`, `speed` and `land` as in `../LIESMICH.md`. He carries his head 17 degrees higher than on the test body, so the face shows from the 50 degree camera.
Put in with `write.mjs IN.glb OUT.glb rauk.json`. Joint positions used: `fig_rauk.json`.

# Hyena warrior, movements for the finished body
`hyaene-krieger.json` + `.bin`: 31 clips on joints b0 to b33 of `modelle/duenenfang/masse/gelenke.json`. Looked at on `hyaene-krieger/spiel/DF_Hyena.glb` from 50 degrees, front and back: idle, idle2, ready, ready2, walk, run, attack; the others checked by numbers only, none in the running game. At rest the ball hangs low beside his right knee, clear of the face.

# Arms
Both files went through `../../werkzeug/untwist.py`: upper arms no longer turn round their own axis (Rauk up to 176 degrees before, 49 after), so shoulder armour stays on the shoulder. Hands and weapons are where they were.

# Tusk thrower, salt caller, Hekka (skull hyena): made for the final joints in `modelle/duenenfang/masse/gelenke.json`
Looked at on test bodies only (`stosszahnwerfer.jpg`, `salzrufer.jpg`, `salzhyaene.jpg`), not yet on the finished bodies nor in the running game. Scripts: `skripte/` (`FIG=stoss`, `rufer`, `salz`). All values from 0 to 1 are parts of the clip.
- `stosszahnwerfer.json/.bin`: 30 clips, 1827 frames, 33 joints. attack to attack4 are throws, `strike` is a stab for enemies at arm's length. `hit` = `release`: the spear leaves the hand. Until `draw` the joint itemR waits 6 m under the ground, the game has to draw the flying spear. From `draw` to `take` the spear is in the LEFT claw (pulled out of the quiver over the left shoulder), then the right hand has it.
- `salzrufer.json/.bin`: 30 clips, 1898 frames, 33 joints. Fist 1.43 m above the staff's foot; the foot stands on the ground in idle, ready and walk. `release` = the salt leaves; `left: 1` = from the left claw (attack, attack3, cast), otherwise from the head of the staff (attack2, attack4).
- `salzhyaene.json/.bin`: 34 clips, 2322 frames, 36 joints. The three spells follow `regeln/neue-voelker.md`: cast (Q) ball flies after 0.4 s, `back` = she tears it back; castw (W) full turn, hit after 0.3 s; ult (R) three turns with blows after 0.4, 0.8 and 1.2 s, then leap, landing at frame 55. The game plays everything after `hit` 1.15 times faster (startCast in js/render/crowd.js), so the blows lie 14 pictures apart. The forward way of the leap comes from the game, the clip stays in place. The turning lies in the clip: do not turn the figure as well.

# Rauk's three spells follow the rules now
cast (Q) howl at 0.3 s, castw (W) ram at 0.2 s, ult (R): `hit` is now the moment he leaps off (0.4 s), `land` = 1.3 s in the clip, when the hammer strikes. Before, `hit` was the landing, so the hammer would have struck at take-off. All other clips are unchanged; the former files are in `vor-regeln/`.

# Blade wolf
`klingenwolf.json/.bin`: 31 clips, 1946 frames, the 33 joints of `gelenke.json` entry `klingenwolf`. Seen on a test body only (`klingenwolf.jpg`). Six attacks: falling cut, double cut (first cut is `hit`), left claw then thrust (`left: 1`), pounce, low cut at the legs, rising cut. The cutting edge is taken as the direction (.24, .59, .20) made square to the blade in the rest pose ("forward and up"); if the finished sabre has its edge elsewhere, say so. Script `skripte/kling.py` (`FIG=kling`).

# Hyena warrior stalks
idle, ready and both walks are deeper, back nearly level, head hangs lower; every other clip starts and ends in the new stance. Same joints and clip names. Seen on `DF_Hyena.glb` in still pictures (`hyaene-krieger-schleicht.jpg`). Before: `vor-schleichen/`.
