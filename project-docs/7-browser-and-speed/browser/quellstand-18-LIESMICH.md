# State 18 (in-between state of 0.8, commit 92341c0)
Two archives, unpack both into the same folder:
`tar xzf quellstand-18-zwischen-teil1.tar.gz -C DIR && tar xzf quellstand-18-zwischen-teil2-figuren.tar.gz -C DIR`

## New since state 17, visible in a normal match
- Silentwing and Nightsworn can be chosen (PLAYABLE in game/js/main.js), with race, hero and ability texts in English and German.
- Sounds volkston-16. Cannon with two men (muzzle point is an estimate). Willow ram, berserker, better heads for Thessar and Sunnive.
- Rebuilt Greentusk barracks, all five stages.
- Close fight: calmer ground, cool light left and warm right, brighter steel, stronger team cloth at distance; hero cloth in red, green and yellow no longer glows.
- Dust animals see-through, ash flakes no longer three-lobed. Warning triangles over borrowed figures only with ?marken.

## Behind the switch (?voelker=neu, from source, not from a dist)
- Three newest Tideshell men, five taller Dunefang figures, new Bronzehorn riding ox and giant ox, real tusk spear in flight.
- Stand-in left: HE_Anchor.

## Checked
Rule tests 41 of 41, network test, 260 packing cases. Three whole matches finished without page errors: two with all four races on the built version (before the new oxen and the last hero cloth change), one with the three new races from this state.
Not timed on the PC. Please time first: Greentusk barracks, giant ox (194,868 triangles near), all four races together.

## Not in
Calmer floor pictures (modelle/probe-arena/ruhiger-boden), new flood water, scenes, further maps, painted colours for five Nightsworn figures.
