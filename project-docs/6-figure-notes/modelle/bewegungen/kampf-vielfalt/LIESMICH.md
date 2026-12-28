# vielfalt.patch: soldiers no longer look like copies (on quellstand-11, display only)
`patch -p1 < vielfalt.patch` in the source folder. Changes only game/js/render/crowd.js, js/sim is untouched.
- place: fixed shift per soldier, 0.25 to 0.55 of his radius. It is added to rec.x / rec.z, so ring, life bar, selection, shadow and projectiles start go along.
- turn: up to 17 degrees fixed; a soldier who stands and is not striking turns to his own nearest enemy (at most 50 degrees from the direction of the rules).
- blows: everyone draws back for a different time before the blow (curve `aus`), the hit falls at exactly the same moment as before; the way back is up to 22 % faster.
- between blows: battle poses change every 1.4 to 4.4 s instead of 2.5 to 7.5 s; those waiting behind sometimes raise the weapon and shout (victory clip).
- size +-7 % instead of +-4 %, brightness 0.87 to 1.10.
Heroes keep place, size and direction. Tried in one seeded match (3:50, twelve corners human/orc), picture: top left before, the others after, each about half a second later. Not measured on the PC; extra work is one full pass over the units about twice a second per soldier.
