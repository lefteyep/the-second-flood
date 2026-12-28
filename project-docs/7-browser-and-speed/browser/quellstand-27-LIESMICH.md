# State 27 of version 0.8 (commit f1f1b3b), 24 Dec 2026
Unpack teil1 and teil2-figuren into the same empty folder. Start as before.
## Exactly what changed since state 26: 11 files
In a normal match only these four figure files:
- game/assets/units/HE_WarPriest.glb and HE_StormMage.glb: Tamrin and Orvell rebuilt after the painted sheets. Joints, movements, weapon points and the .json files are the same.
- game/assets/units/voll/HE_WarPriest.glb and HE_StormMage.glb: their full models for the entrances, built again to fit.
Flood patch flut-fuer-stand-25 (md5 33881ede...), acts only during a flood (?flut=60, match.flut.an stays false):
- render/flut/bild.js, boden.js, fluss.js, and the lamp and fire parts in render/arena/arena-modul.js and index.js. These last two files also run in a normal match.
Behind ?karte=:
- render/arena/falke.js (fire bowls stand on their pillars), render/arena/ochse.js (amber block, basalt, musk oxen, less work per picture).
No rule file changed.
## To check again after 26
- Entrance of Tamrin and Orvell, one normal Human match for frame time.
- Flood on the PC, when wanted.
## Checked in the cloud
- Two whole matches of the four races on the built version, 997 s and 830 s, no page errors.
- Tamrin and Orvell: entrance with the full model at two moments each, and standing in the arena in the green team.
- Flood on the sundial map at seconds 62, 67, 74.5 and 85: no foam net, no dry wedge seen.
- Falcon map at 1:32, ox map at 2:21 and 2:37: middle of the map only, no errors.
## Not checked
- PC. The 42 rule tests were last run on state 26 (no rule file changed). The three new races were not played again.
