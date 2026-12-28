# State 23 of version 0.8 (commit d0ad30c), 24 Dec 2026
Unpack teil1 and teil2-figuren into the same empty folder. Start as before.
## New since state 22, in a normal match
- Short freezes (patch 9 of the performance thread): second heroes and late units are prepared in small pieces and are on the card before they first appear. They now also catch spell light.
- Newly painted: Hadrek, Executioner (HE_Gaoler), Grave Guard, Rib Archer, Coffin Thrower, Crypt Colossus; second version of the Greentusk ogre.
- Yrsa's falcon charge (R): the glow on the ground runs forward as a soft torn front, no straight line.
- Hero faces in scoreboard and team list come from the same painted heads as everywhere else.
- Shader warning X4000 (f_ort) in vfx/natur.js: start value set.
- Rule package 18: balance for Easy and Hard.
## Behind a switch
- The great flood with the new calculated water. Off (match.flut.an is false in game/data/browser_tuning.json) until it is timed on the PC. Call it with ?flut=60 (starts after 60 s).
- ?voelker=neu: painted Tideshell harpooner, new balance numbers for the three new races.
- ?karte=...: balance numbers per home map.
## Known
- Flood on maps without a gorge (harbour, stag, probably ox and jaw): a curved strip of water with a speckled edge while it drains. The flood thread is fixing it.
- Small map is a grey or brown area on harbour, stag and ox. Next state.
- The rebuilt Greentusk barracks (modelle/greentusk-kaserne-2) came too late for this state. Next state.
## Checked
42 rule tests. Whole matches without page errors: all four races 727 s and 1049 s on the built version, the three new races 802 s from source. Flood on the sundial map looked at from start to end from source, and up to the drowned map on the built version. Packer tests packen.mjs and sanft.mjs pass.
The Executioner's last colour change came after the matches.
## Not checked
Patch 9 was timed on the PC on state 21 (big freeze 50 instead of 460 ms, 2 instead of 12 gaps over 40 ms), not on this state. The flood and graphics memory of this state are not timed. No match in real time (the test runs fast forward, so second heroes there do not load the way they do in play). In one earlier run on a build before patch 9 the page logged 54 times that no place for unpacking pictures became free; the match still ran to its end, and the runs since then are clean.
