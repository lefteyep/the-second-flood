# Sunnive, huntress of the Silentwing: movements (24.12.2026)

`sunnive.json/.bin`: 31 clips, 2071 pictures, 30 per second, the 36 joints of `modelle/elfen/sunnive/fig_sunnive.json` in that order and rest pose. Put in with `write.mjs` as for Maelis. Upper arms are untwisted. Seen on a plain test body only (`pruefkoerper.glb`, two pictures), not yet on the finished body and not in the running game.

- Bow, limbs, string, arrow, cape points, braid and hood are calculated in. No follow rule for joints 6, 7 and 24 to 35.
- `string` sits exactly on the fingers while an arrow is on it, `limbT` and `limbB` bend with the draw (full draw 0.76 m behind the grip, long shot 0.81). String mesh: ends fully on limbT and limbB, middle point fully on `string`, straight between.
- `release` (= `hit`): the arrow leaves. From there until `draw` the arrow waits 6 m under the ground; the game draws the flying one.
- attack to attack4: four shots, each with the grip to the quiver. cast: long shot on one knee. castw: leaf step, hit at once, `land` when she touches down; the clip jumps on the spot and turns once, the game moves her back. ult: twilight mark, points with the arrow at the hero, `hold` until she lowers it.
- walk 1.45, walk2 1.4 (stalking), run and run2 5.1, panic 6.0 m/s.
- The whole hands belong to handL and handR, the bow only to itemL (with string and limbs), the arrow only to itemR.
- The cape lies over the quiver: quiver line and radius stand in `fig_sunn.json` ("quiver"). Free ends of cape and braid there ("tips") are measured from the sheet.
