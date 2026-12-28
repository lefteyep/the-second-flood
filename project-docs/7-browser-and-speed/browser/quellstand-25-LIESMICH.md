# State 25 of version 0.8 (commit 8a762f3), 24 Dec 2026
Unpack teil1 and teil2-figuren into the same empty folder. Start as before.
## New since state 24, in a normal match
- Sunnive's last file (md5 ca7ea4db...) and Shezra with the clean glaive blade (10:49 UTC files).
- Slow connection: a unit whose figure is still loading shows the foot soldier of its own race instead of a white doll, a second hero shows the player's first hero. It changes to its own figure once that has loaded. Only game/js/render/crowd.js (leihe, zurueck, umziehen, ERSTE).
## Behind a switch
- ?flut=60: the cheaper flood (flut-fuer-stand-23.patch, md5 f7a19e83...). match.flut.an stays false until it is timed on the PC.
## Checked
- Whole matches without page errors: four races 1037 s and 1458 s on the built version of exactly this state, the three new races 666 s from source.
- Flood on the sundial map looked at in seconds 57, 66 and 77 (wave, high water, draining).
- Borrowed figures: Human and Elf units tested by holding their files back, then releasing them; afterwards none was left on a borrowed figure.
## Not checked
- Nothing timed on the PC. Graphics memory is not reduced yet (2,749 MB measured on state 23).
- The borrowed second hero was not tested. The new Shezra was not looked at up close.
- The 42 rule tests were last run on state 23; no rule file changed since.
- In the cloud, one of the two parallel matches logged 58 times "Bilder: kein Platz wurde frei" (an image waited 60 s for its turn, then loaded anyway). Probably the slow software drawing; if it ever shows on the PC, please tell me.
