# How to build figures: Paulo's tips (24 December 2026, 03:16 UTC)

Paulo wrote these for Yrsa and for all agents that build figures. The notes in brackets are the coordinator's, from what is already measured here.

1. **Scales and armour from single master parts.** Model one clean feather scale with a strong middle rib and sharp edges, then spread it over shoulder and hip shapes with a Geometry Nodes tree built in Python (along curves, or Distribute Points on Faces plus Align Euler to Vector). Breastplate, collar and belt: Solidify, Bevel (limit by weight or angle) and Weighted Normal, instead of only moving points.
   [Turn the instances into real geometry before baking and exporting. The full model still needs at least 300,000 triangles.]
2. **Faces and hands from an anatomically correct base mesh**, shaped with shape keys, lattices or hooks to match the reference (for example MakeHuman/MPFB2). Hands: use a rigged base mesh and pose the bones, don't compute new hands.
   [ICT-FaceKit, MIT licence, is already in use for heads and may do the same job. Check the licence of every asset: it must allow a game that is sold.]
3. **Hair from curves.** Curves along the scalp, a braid from three twisted strands along a guide curve, fine loose hairs at the hairline and along the braid with a little noise per curve. No closed cap.
   [In the battle file a closed surface with modelled locks was calmer and cheaper than thousands of hair cards. So: curves for the full model and for baking, plus a few real loose strands in the nearest battle level.]
4. **Materials.** Metal: bright worn edges from Pointiness or ambient occlusion with a colour ramp, no large rust or noise stains over the whole breastplate. Skin: subsurface weight about 0.35. Eyes: a second, slightly larger clear eyeball as cornea, roughness 0.02, full transmission.
   [Subsurface and transmission don't travel into the game by themselves: bake what can be baked, rebuild the rest in the game's skin and eye material. Pointiness works in Cycles only.]
5. **One fixed light set for test pictures:** large soft key light from the front left, cool fill light from the right, strong rim light from behind above.
6. **Check pictures every round:** front, side (90 degrees), face close up, and a clay picture without textures. Clay shows wrong shapes best: a jaw too wide, missing parts, bad hands.
   [Plus, as before, the picture from the 50 degree game camera in the game's own light.]

Also from Paulo, for Yrsa: jaw and chin narrower and female as in the reference, waist finer and slimmer.

# More tips, written for the crossbowman (03:19 UTC), useful for every figure

7. **Orthographic check before posing:** render the figure in the same neutral pose as the model sheet from front, side and back, orthographic camera, plain grey ground, and compare outline, positions and colours one to one with the sheet. Correct first, then pose.
8. **Keep materials apart.** Oiled leather (boots, belts, bracers): roughness about 0.35 to 0.45, warmer reddish brown. Cloth (tunic, trousers): about 0.75 to 0.85, finer texture. No uniform brown-black mass.
9. **Colours as on the sheet, not brighter:** measure saturation and value against the reference (the crossbowman's blue was too bright). Dirt and wear in the folds through ambient occlusion and a mask.
   [Team colour must still be recognised at once in the game picture.]
10. **Hoods and cloth:** soft deep folds, pinned at the shoulder edge, low bending stiffness, shape the back of the hood on purpose. Frayed hems with an alpha mask, embroidery as fine relief.
11. **Hands lock onto fixed sockets on the weapon** (Child Of or IK) before the pose is baked, so nothing floats or cuts through clothing. Check weapon size against the sheet.
12. **Small gear matters:** quiver, bolts, pouches from the sheet as own parts on the hip bone.
13. **Faces under hoods stay readable:** less dense shadow or a weak warm light at face height.
    [In the game this has to be done in the baked shadow or skin material; a Light Path trick works in Cycles only.]

# More tips, written for the Bronzehorn chief (03:20 UTC), useful for every figure

14. **Gear checklist before modelling:** list every object on the reference sheet and check the model against it. Add nothing that no reference shows. If a weapon or part comes from another approved picture, show that picture beside the model and say so.
15. **Fur:** soft, dense, curled and grown together, never stiff cones, icicles or straw. Dense guide curves with interpolation, frizz and curl, tips tapering to about 0.001. Hems of coats: short dense pile instead of long jagged fringes.
    [Curves for the full model; bake them for the game levels. See also modelle fur notes and the measured hair rules in STAND.md.]
16. **Hair:** flows out of the headband or hairline and lies on the body. No helmet-like cap with braids stuck on.
17. **Proportions:** compare head size, neck, hip height and leg length with the sheet. Frequent fault: head too small and too low between massive shoulders.
18. **Patterns on cloth follow the folds:** clean UV layout first, then folds; high-resolution mask; fine weave relief on top. Do not simplify complex borders to plain rings.
19. **Cast or embossed metal needs real depth:** ornaments displaced into the full model, dark patina in the recesses. No smooth cylinders with rings.
20. **Horns:** open curve outwards as on the sheet, growth rings and scratches at the base.

# More tips, written for the ox rider (03:21 UTC), for mounts and larger scenes

21. **Three stages:** the animal alone (front, side, back, top against the sheet), the rider alone in a sitting pose, then both joined at a fixed saddle point. Final cloth, reins and collisions only after both pass.
22. **Layers of cloth** are simulated separately with collisions, large enough and softly folded; cloak and blanket flow into each other.
23. **Amber and other clear stones:** transmission about 0.85, roughness about 0.12, warm gold orange, faint inner glow (0.3 to 0.5) stronger at the edge.
    [Transmission is for the full model; in the game bake the glow, it has no real transmission.]
24. **Animals:** height of the hump, curve of the horns and length of the belly hair decide the outline; measure them first.

# More tips, written for the Dunefang beasts (03:22 UTC), for all animals and furred figures (Rauk, hyenas, oxen, stag)

25. **Body mass before fur:** build chest and shoulders 15 to 20 percent more massive than the drawing suggests, or the animal looks starved. Legs and paws strong.
    [The finished outline with fur must still match the sheet; check it after grooming.]
26. **Fur as real tufts:** dense undercoat plus longer guide strands at neck, chest, shoulders and tail; long clumped strands on belly and legs. No felt or carpet look, no wet smooth look.
27. **Spots and markings** have frayed edges: disturb the mask with fine noise and colour the hair itself.
28. **Heads:** wide cheekbones, deep strong jaw, muzzle not too long. Mouth open only about 18 to 22 degrees, not torn open.
29. **Straps, muzzles, spikes** lie tight on the body and have real thickness.
30. **Tusks and horns:** first far outwards, then down, then in and up. Check from the front.
31. **Scarves** wound several times and soft, enough subdivision and self-collision.

# Comparison pictures for Paulo (coordinator, 03:25 UTC)

32. **Always the painting on top, our 3D model below, both labelled in the picture** ("Painting", "3D model"), same scale, same plain ground, similar light. On the Elf warrior the rows were the other way round without labels, and Paulo took the painting for the model.

# More tips, written for the Bronzehorn barracks (03:37 UTC), for all buildings

33. **Bands on cones and cylinders:** make polar UVs first (u = angle / 2 pi, v = height), then draw the pattern in the texture as one unbroken, sharp band. No separate zigzag pieces lying on the cloth like stickers.
    [Our limit stays: from the 50 degree camera no roof may read as a wheel or star. So muted colours, band follows the sagging cloth, covered here and there by ropes, seams and fur; check from above.]
34. **No bare primitives:** stones get subdivision, noise displacement (about 0.15), bevel and weighted normals, so they read as broken rock and not as smooth cylinders.
    [Do this on the full model and bake it for the game levels.]
35. **Felt and cloth roofs sag** between the poles, never a rigid cone.
36. **Fur trims** on buildings: overlapping curled tufts, no thin rings or flat strips.
37. **Stage list before building:** write down as JSON what each upgrade stage adds against the sheet, and check the finished pictures against that list.
38. **Repeated figures** (guards, resting animals) come from the finished figure files at named sockets, never rebuilt inside a building script.
39. **Amber on buildings:** deep orange-gold with inner light that varies through noise (0.4 to 1.8), like backlit carved amber, not brass and not burnt out to yellow.
