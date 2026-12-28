# State 20 (in-between state of 0.8, commit 6991fae)
Two archives, unpack both into the same folder:
`tar xzf quellstand-20-zwischen-teil1.tar.gz -C DIR && tar xzf quellstand-20-zwischen-teil2-figuren.tar.gz -C DIR`

## New since state 19, visible in a normal match
- Rule package 17: fighters keep room and form a ring around their target; new balance values for all races (Normal).
- Nightsworn barracks rebuilt (three stages, ruin).
- Sunnive: third head, narrower face.
- Upgrading barracks grow out of the ground, so no roof or chimney hangs in the air any more.
- Falling barracks: no thin outlines drawn over the smoke, broken angular stones instead of round balls. Outlines are also off inside the dust of an upgrade.
- Dust clouds of barracks are no longer cut in a straight line by the ground.
- Cannon ball about half as big as before.
- Patch 8 (smaller first start): the built version is 286 instead of 456 MB. On slow lines the match starts without the units from stage 2 on, they follow in the first minute. `?nachladen=ja` and `?nachladen=nein` force either way.
## Behind the switch (?voelker=neu, from source)
- Better surfaces for the Tideshell and Bronzehorn barracks.
## Traps
- tools/dist.mjs reads PLAYABLE as one line from main.js and packs figures and arena data itself (tools/schlank.mjs). There is no fallback view any more if the arena does not load.
## Waiting for state 21
- Renewed Steelcrown soldiers (six files) and renewed Bronzehorn figures (seven files).
## Known and open
- "Your team is out" appears 2.8 s after the fall in real time; in fast-forwarded tests it looks immediate.
- Silentwing barracks: no team colour from behind, stages hard to tell apart. HE_Anchor is a stand-in.
- Not timed on the PC: this whole state, above all Nightsworn barracks (up to 125k near triangles), Greentusk barracks 2, giant ox, boar rider and war beast in numbers, and late units arriving during a match.
