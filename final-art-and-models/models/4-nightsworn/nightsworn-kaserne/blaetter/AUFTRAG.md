# Order for painting the surfaces of the Nightsworn barracks (Codex, English)

Three pictures, one order each: teile-1.png, teile-2.png, teile-3.png. Attach `ganze-kaserne.png` (the finished 3D model) and `bilder/v2/vorschau/untote-kaserne.jpg` as the look to match. Save the results under the same names, 1672 x 941.

> Paint over the attached texture sheet. It shows flat building surfaces of an undead crypt barracks, seen exactly from the front. Keep every shape, outline and position pixel for pixel: same rectangles, same stone joints, same slates, same cracks, same holes. Do not add, move, rotate, crop or rescale anything. Keep the plain grey background. Only improve the painted surface: hand painted, realistic, old, cold and frightening, never clean. Stone: near black, chipped, wet, soot and pale lime runs. Trim: worn bone grey. Slate and lead: dull, scratched. Iron: old and rusty. Oak: black with age. Cloth: heavy dark red wool, rotten and frayed, with the holes that are there. Even flat light, no cast shadows, no highlights, no sun direction. No new symbols, no skulls, faces, animals, wheels, discs, rays or hands. No text.

What is on them: teile-1 wall and trim stone; teile-2 rough stone, slates, door, grave slab; teile-3 roof cloth, banner, coat plate, lead. One slate and one lead plate per cell. The wall repeats around the model, so its left and right edges stay as they are. Red is only the painting colour: in the game the cloth takes the team colour.

Back into the game: put the painted pictures in one folder, then in `skripte/`: `python3 tex.py`, `python3 blaetter.py ein <folder>` and `python3 -W ignore ausgabe.py`.
