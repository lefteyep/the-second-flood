# Steel, skin, leather and cloth of the crowd, against bilder/v5/schlacht-sonnenuhr-v6.png
figuren.patch changes only createUnitMaterial in game/js/render/materials.js (from quellstand-8-zwischen): `patch -p1 < figuren.patch`. No new files or textures; each pixel gets one more texture read and a few sums. Applies to every race.

What the painting does and the game did not:
- Steel: bright sky on top, a dark band at the horizon, a warm glow from the ground below. The patch adds these three to metal by the direction of reflection.
- Folds and creases: darker and richer in colour, not just greyer. The patch uses the baked corner shadow (red channel of the ORM texture).
- Cloth: 16 % less colourful.
- Form instead of glow: softer rim light (0.30 instead of 0.72), light wraps less around the body (0.22 instead of 0.34).
- Bright painted emblems no longer look lit from inside (colour capped at 0.62).
- Very bright points are capped before edge smoothing, highlights on fine edges are calmed.

What the patch cannot do, it belongs into the painted textures and shapes:
- Large calm areas with one clear light-to-dark run each; small detail only at head, chest and weapon.
- Skin: dark, saturated creases between the muscles, slightly redder at knuckles, elbows, ears and nose; roughness about 0.45 to 0.6, leather 0.6 to 0.8 with paler worn edges (my starting values, not measured).
- Orcs in the painting live from the black mane and the torn red cloth; helmets and brown leather make them look like the humans.
- Baked corner shadows must be strong enough: everything above 0.92 counts as open, below 0.35 as deepest crease.

## Open
- Checked in software rendering at 1280x720 with Humans and Orcs only. Heroes of other races not looked at.
- Time on the RX 5700 XT not measured.
- The outline drawing in bild/bild.js (kontur) uses unsmoothed depth and makes silhouettes slightly jagged at 1280x720; whether it shows at 4K is not checked.
