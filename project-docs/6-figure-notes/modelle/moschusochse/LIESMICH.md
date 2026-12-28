# Musk oxen of the Bronzehorn (hand-built, browser game)
- reitochse/BH_Ox.glb + .json: riding ox, three levels (about 115,000 / 32,000 / 8,700 triangles), 2048 textures, 30 movements. Tested only in a private copy of the game (quellstand-8), not in the live game.
- Skeleton: the 35 joints of the four-legged figures plus joint 35 `sattel` (seat at x -0.13, y 0, height 1.685 m; X forward, Y left, Z up). It moves with spine .83 and chest .17. A rider is merged into the same mesh and material and hangs on `sattel`, because the game draws one mesh and one material per level.
- The hit jolt in the figure shader turns everything above 36 % of the height. On an ox that is the whole body: switch it off for four-legged types.
- Wool: skripte/wool.py (guides grow on a distance field, `layback` lays them on the coat, `cutshort` ends them before horns and plate), skripte/glb.py `locks` (flat locks, 9 points long, normals mostly from the body).
- Build: skripte/all.sh (ox.py -> glb.py -> bewegung/run.sh), textures: game.py SIZE. One 2048 bake takes about 20 minutes and up to 4 GB; two at once do not fit in memory.
- bilder/: comparison beside the drawings. sattel/: saddle shape for whoever builds riders.


## Second version of the riding ox (24 December, after Paulo's list)
- Hump about 0.25 m higher (wool top about 2.1 m), curled tufts, long belly wool, horns down past the cheeks then forward and up, deeper brow plate, larger glowing ambers, larger blanket (hem about 0.25 m lower).
- 120,549 triangles near. Same file name, clips, joints, axes. Seat unchanged: joint 35 `sattel`, x -0.13, y 0, z 1.687 m.
- New: a fourth, small picture (512) for the glow of the ambers (emissiveTexture). A merge script must keep it or merge its own into it.
- Colours changed again on 24 December, 05:10 UTC (shape, clips and joints the same): warm beige wool, warm red blanket with a knitted weave.
- Colours for the game light, linear, before occlusion: wool strip median about (.22, .16, .11); red cloth .36 x (1.15, .92, .80) with team mask 1; cream in the weave (.611, .407, .246) x .74. Wool twice as bright burns out to white in the evening sun of quellstand-8. Neutral grey .235 under the team mask looked purple in the shade.
- Not measured on the PC.

## Second version of the giant ox (24 December)
- zeltochse/BH_TentOx.glb + .json: 161,369 / 51,244 / 15,895 triangles, 10 MB, 23 movements, fourth picture (1024) for the glow. Walk and attack looked at in still frames (bilder/zeltochse-2-bewegung.jpg), the other movements not since the rebuild.
- Rounded felt roofs, unbroken zigzag, higher hump, new wool. (Archers: see third version.)
- The side banners are darker than on the drawing on the shaded side. Not measured on the PC.

## Third version of both oxen (24 December, tuned in the light of quellstand-15-zwischen)
- Use these. spiel-0.8/ holds the files as tools/voelker.mjs wrote them (coarse levels and fehlerMm included), ready for game/assets/units/. reitochse/ and zeltochse/ hold the same oxen before that step, for merging a rider.
- Triangles: riding ox 120,539 / 39,541 / 9,991 / 3,000. Giant ox 181,628 / 71,513 / 15,900 / 8,000 / 5,083. Shape, seat, clips, joints and names unchanged.
- Wool: strands that run together in clumps (`clump` in skripte/glb.py), brown between them. Giant ox: four archers on the platform (skripte/archer.py, the mask warrior from the waist up with a bow, a third of his size, in the near and middle level). They move with the saddle and have no shooting movement of their own.
- Quellstand-15 lights figures bluer than quellstand-8 and lays a pale rim on every surface that looks upwards; colours tuned in quellstand-8 look pinkish white and purple there. Values now, linear, before occlusion: wool colour ratio 1.46 : .92 : .43 at level .150; red cloth .44 x (1.45, .86, .66) on the riding ox, .40 x on the giant ox, team mask 1; cream in the weave (.611, .407, .246) x .74.
- Walk and attack looked at in still frames shortly before the last change to the crown wool; other movements not. Not measured on the PC.

## Fourth version of both oxen (24 December, about 07:15 UTC): softer wool
- Replaces the third version under the same names. The third had a dark bald patch behind the brow plate, visible close up.
- Hump: slim strands (about 3 cm) over a painted wool coat (skripte/coat.py with wolle.py from modelle/methode/wolle/). The coat has its own quarter-width piece of the picture, about 3 mm per texel, both sides mirrored; the strips for the locks are half as long for it. Strand weights are taken point by point, so the wool follows the neck.
- Triangles: riding ox 141,664 / 41,006 / 10,307 / 3,000. Giant ox 194,868 / 75,435 / 16,114 / 8,000 / 5,095. Seat, clips, joints unchanged.
- Colour: wool ratio 1.48 : .895 : .42 at level .172, cloth unchanged.
- reitochse/BH_Ox_ohne_Decke.glb + .json: riding ox without blanket, its fur strip and hem, for the heroine Nara. Dark coat closed underneath, saddle kept. 153,922 / 41,521 / 10,102 triangles. In a few walking frames a small dark slit shows on the thigh. Not a game unit by itself, only for merging (build: skripte/bare.sh).
- Seen in still frames: walk and attack of the ox without blanket, walk of the giant ox. Not measured on the PC.

## Ram ox (24 December, about 20:00 UTC): the siege beast BH_TentOx
- spiel-0.8/BH_RamOx.glb + .json, ready for game/assets/units/. Line in ersatz.js: `BH_TentOx: { datei: 'BH_RamOx', groesse: 1 },` (whole file as tested: rammochse/ersatz.js, based on browser/sieben-voelker/ersatz.js). BH_TentOx.glb stays the camp ox SU_Zeltochse.
- No saddle, no tent. Stepped bronze forehead plate with nose strip, bronze horn shoes, five bronze back plates over a woven cloth, ambers.
- Size in the game: 5.05 m long, 2.41 m wide, 3.82 m high. Triangles 167,267 / 52,660 / 13,752 / 8,000 / 3,682. 7.9 MB. 36 joints, 23 movements.
- Own blow (attack, attack3): gathers back, charges about 1.1 m with the head down, tears the horns up; hit at .40. Script: skripte/bewegung-ram/. The hit jolt is already off, the game tests the unit name.
- Bronze lies at .44 of its studio tone, rough (.70 to .92), little metal; brighter bronze burned out to cream in the sun of state 29.
- Tested in a private copy of quellstand-29: game light beside the other oxen, walk, run, attack, death in still frames. Not tested in a whole match, not measured on the PC.
- Build: ram.py, game.py (bake), ram.sh.
