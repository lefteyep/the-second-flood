# State 26 of version 0.8 (commit 97101b4), 24 Dec 2026
Unpack teil1 and teil2-figuren into the same empty folder. Start as before.
## New since state 25, in a normal match
- Less graphics memory (patch 10, speicher.patch): second heroes load only shortly before the computer or player can buy them. New: js/vorausschau.js; changed sim/ai.js, so a match with the same seed differs from state 25.
- Hero entrances at the start and on a purchase, fall of a barracks, victory and defeat (footmen/szenen). Skip with a key or click; a setting turns them off; online matches run without them.
- Bowed stone rim of the arena (arena-modul.js), Greentusk barracks with free pillar feet, Shezra's final file.
- Yellow team: cloth is golden instead of brown (materials.js, fwGelb).
- Version shows 0.8.0.
## Behind a switch
- Flood (?flut=60), unchanged since 25, match.flut.an false. The better patch flut-fuer-stand-25 is NOT in, it comes with state 27.
- ?karte=hafen, ?karte=glocke: white streaks and eyes fixed, candles on the bell map go out in the flood.
- Three new races (?voelker=neu).
## Checked in the cloud
- 42 of 42 rule tests; forecast test (shortest lead 10.4 s).
- Scenes in the game flow: entrance, skip by key, bought second hero, skip by click, online without camera, barracks fall, defeat skipped. All good. Pictures seen: the three Silentwing entrances, Greentusk victory.
- Whole matches without page errors: four races 784 s and 1054 s on the built version, new races 1104 s from source.
- Texture loader tests packen and sanft: ok.
## Not checked
- PC: frame time, graphics memory, frame time of the scenes, freezes when a second hero loads.
- Win rates after the change in sim/ai.js. An online match.
- Entrances of the other races one by one, a whole victory scene with sound.
