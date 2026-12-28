# How to build a figure (read with ../AGENTS.md)

The owner decided: figures are made by hand in Blender and must come very close to the design pictures; Blizzard-like AAA quality.
Work from `Referenz/` (03 humans, 04 orcs, 05 heroes, 07 barracks, 12 model sheet, 02 how it looks in the game). First cut your
figure out of the picture, enlarge it and look at it closely (see `out/ref_footman.png`). List its features, build all of them.

Files: `kit.py` (parts, paint, skeleton, clips, bake), `body.py` (hands, muscles, feet, orc head, `around`, `rim`, `buckle`),
`heraldry.py` (falcon, tusks, `put`). Read all three. Best examples: `fig_footman.py`, `fig_warrior.py`. Your file: `fig_<name>.py`.
Do not edit the shared files. Need something new? Put it in your own file. A real bug: report it, work around it.

Way of working
1. Shape: `bash Tools/figure.sh fig_x high face`, about 30 s. Read the pictures, compare with the reference, improve. Expect 6-10 rounds.
   Judge like an art director: silhouette, proportions, no parts poking through or floating, no smooth plastic areas, no toy look.
2. `bash Tools/figure.sh fig_x fast` once: check `out/<Name>_blatt.png` (finished model) and `_spiel.png` (all movements).
3. Final bake without `fast`. One bake runs at a time on this PC, so wait for the queue. Start slow commands in the background.
Do not import into Unreal, the main thread does that. Never delete files of others in `out/`.

Style: adult proportions (head about 1/7 of the height), grounded, weathered, muted colours, readable from above: bright broad
shoulders, dark boots. Humans: steel feathers, waxed linen, falcon hoods, pale gold. Orcs: slag iron, chain links, anvil shoulders,
grey-green skin, few skulls, menace by weight and posture. No Blizzard designs. The team colour (paints team, team_dark) must be on cloth
or shield, 15-25 % of the view from above, plus the sign of the people.

Technique
- `detail=True` parts are only baked: no triangles, at most 2 cm proud (times kit.SCALE). Use them lavishly: rivets, stitches, engraving, scales, rings.
- Real geometry for everything that shapes the outline. The owner wants high-poly models. Triangles in the game: soldier 40k,
  rider, beast and hero 60k, building 60k (lighter levels for distance are made by themselves). The sculpt itself: 150-600k.
  Textures 2048 for all. `keep` steers where triangles go (face, weapon, shoulders).
- Weight: bone name, list of bones or function. Cloth over legs as in the foot soldier. Nothing may tear when moving.
- Things far larger than a man: `kit.SCALE` after start().
- Heights in metres: soldiers 1.85-2.0, rune guard 2.1, knight on horse 2.8, cannon 2.0; orc warrior 1.9, berserker 2.2, boar rider 2.5,
  ogre 3.2, war beast 4.2; heroes 2.5-2.9 (all sizes of a hero grow alike); barracks 9.5; totem 2.6.
- Movements: subclass Biped (or write a class with rig and frame(clip, t) for other bodies). All seven clips of CLIPS are needed,
  idle, walk and ready must loop, the blow lands at t = .45. Feet must not slide: on the ground a foot moves back evenly over 55 % of
  the walk; `stride` = half the step in metres. Give weight: wind-up, fast blow, slow return. The weapon must fit the grip.
- Name in start()/finish() = asset name: Footman Crossbow Halberdier RuneGuard Knight Cannon Warrior AxeThrower Berserker BoarRider Ogre
  WarBeast Captain StormMage WarPriest Warlord BladeDancer Shaman BarracksHuman1-3 BarracksOrc1-3 Totem.
- Each part is baked only against its own sculpt, so parts that touch do not paint onto each other. Skin under armour (parts with `thick`) sinks
  in by itself. The bake happens in a slightly spread pose; figures with other bones may define `def spread(self)` returning a Pose where
  parts that touch at rest are apart. A soft light from above is painted in, do not add your own.
Report: pictures you judged, what is close to the reference and what is not. Honestly.

Texture layout and skin correction (new at 19:50)
- finish() now unfolds with `unfold()`: a few hundred large pieces instead of thousands of crumbs, about 2.5 times more pixels per metre.
  `DENSITY` (start of the part name -> share) gives faces and hands more. Change it with `kit.DENSITY.update(...)` in your figure.
- Skin, trousers and cloth sink in under armour, also while moving. Metal, bone and wood (see `FIRM`) never sink any more:
  between 18:40 and 19:50 knee and elbow caps could vanish. A figure baked in that time must be baked once more.
