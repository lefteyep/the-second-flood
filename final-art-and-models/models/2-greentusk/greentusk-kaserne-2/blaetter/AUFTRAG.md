# Order for painting the surfaces of the Greentusk barracks, new version (Codex, English)

Four pictures, one order each: teile-1.png to teile-4.png (new since 10:25 UTC on 24 December; the three older sheets no longer fit). Attach `ganze-kaserne.png` (the finished 3D model, only to show where the surfaces go) and `../../../bilder/v6/orc-kaserne/ergebnis/orc-kaserne.png` (the painting, the look to match). Save the results under the same names, 1672 x 941.

> Paint over the attached texture sheet. It shows flat building surfaces of a savage orc forge, seen exactly from the front. Keep every shape, outline and position pixel for pixel: same rectangles, same stone joints, same rivets, same cracks, same woven band. Do not add, move, rotate, crop or rescale anything. Keep the plain grey background. Only improve the painted surface so that it looks like the attached painting of the barracks: hand painted, realistic, old, brutal, much used. Basalt: small, almost black stones, chipped edges, soot in the joints. Iron: dark brown-grey slag iron, hammered, scorched, orange-brown rust, bare metal only at the lower edge and on the rivets, never new or shiny. Cloth: heavy, dirty red wool in one piece, matted threads that hang straight down, a few darker folds, no holes. Woven band: two thick black corded ropes that wind around each other without a break. Even flat light, no cast shadows, no highlights, no sun direction. No new symbols, no skulls, faces, animals, tusks, wheels, discs, rays or hands. No text.

What is on them: teile-1 wall and rough stone; teile-2 two iron plates and chimney iron; teile-3 the anvil (top and side) and the gate pillars; teile-4 wool cloth, woven band, riveted iron strap, iron spike.

The wall and the band repeat around the model, so their left and right edges should stay as they are. Red is only the painting colour: in the game the cloth takes the team colour, the black band stays black.

Back into the game: put the painted pictures in one folder, then in `skripte/`: `python3 blaetter.py ein <folder>` and `python3 -W ignore ausgabe.py`, then restore the "neu" lines of stufen.json.
