# Leichte Elfen für den Browser (vorläufig)
- Eine `.glb` je Figur: Skelett, sieben Bewegungen (`idle`, `walk`, `attack`, `attack2`, `cast`, `death`, `ready`), eingebettete JPEG-Texturen. Etwa 2 bis 3 MB.
- 1 Einheit = 1 Meter, Y nach oben, Blick nach +Z, Ursprung am Boden. Heldengröße ist schon eingerechnet.
- Soldaten etwa 8.000 Dreiecke, Reittier, Ramme, Helden und Gebäude etwa 12.000. 22 bis 41 Knochen, höchstens 3 je Punkt.
- Schlag trifft bei 45 % von `attack`, `attack2` und `cast`. `idle`, `walk`, `ready` laufen in Schleife. `death` bleibt am Ende stehen.
- Laufgeschwindigkeit, bei der die Füße nicht rutschen: zweite Zahl in `../<Name>/<Name>.txt` (Meter je Sekunde).
- **Teamfarbe:** Stoff ist in der Grundtextur grau. `material.extras.teamMask` (three.js: `material.userData.teamMask`) ist die Nummer der Maskentextur, zu laden mit `gltf.parser.getDependency('texture', nr)`; die Maske ist linear, nicht sRGB, und braucht `flipY = false`.
  Farbe = Grundfarbe * mix(vec3(1), min(vec3(3), team * 2.6), maske), `team` in linearen Werten.
- Andere Feinheit: `python fig2glb.py <Name|all> <Stufe 0-3> <Texturgröße>` in `../skripte/`, liest jede `.fig` nach der Unreal-Methode, also auch die der Untoten. Mit `FIG_OUT=<Ordner>` wählt man den Ordner mit `.fig` und Texturen.
- Geprüft: Einlesen und Bewegung in Blender. Noch nicht geprüft: three.js.
