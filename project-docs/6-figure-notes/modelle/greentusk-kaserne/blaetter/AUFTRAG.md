# Order for painting the surfaces of the Greentusk barracks (Codex, English)

Three pictures, one order each: teile-1.png, teile-2.png, teile-3.png. Attach `ganze-kaserne.png` (the finished 3D model), and, once it exists, `bilder/v6/orc-kaserne/ergebnis/orc-kaserne.png` as the look to match. Save the results under the same names, 1672 x 941.

> Paint over the attached texture sheet. It shows flat building surfaces of a savage orc forge, seen exactly from the front. Keep every shape, outline and position pixel for pixel: same rectangles, same stone joints, same rivets, same cracks, same glowing holes. Do not add, move, rotate, crop or rescale anything. Keep the plain grey background. Only improve the painted surface: hand painted, realistic, old, brutal, much used. Basalt: dark grey, chipped, soot in the joints. Iron plates: rough slag iron, hammered, scorched, orange-brown rust, bare metal only at the torn lower edge, never new or shiny. Glowing holes: deep ember orange inside, burnt black around the rim. Cloth: heavy, dirty red wool, frayed and smoke stained, scorched dark at the lower edge. Even flat light, no cast shadows, no highlights, no sun direction. No new symbols, no skulls, faces, animals, tusks, wheels, discs, rays or hands. No text.

What is on them: teile-1 wall and rough stone; teile-2 three iron plates, the third with glowing holes; teile-3 saddle cloth, hanging cloth, anvil and chimney iron, iron spike.

The wall repeats around the model, so its left and right edges should stay as they are. Red is only the painting colour: in the game the cloth takes the team colour.

Back into the game: put the painted pictures in one folder, then in `skripte/`: `python3 blaetter.py ein <folder>` and `python3 -W ignore ausgabe.py`.
