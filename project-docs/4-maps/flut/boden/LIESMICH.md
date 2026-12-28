# Höhenbild der Arena für die Wasserrechnung
- `boden-512.f32`: 512 x 512 float32, little endian, Zeile = z (Nord zuerst), Spalte = x (West zuerst), Fläche -110..110 m, Zelle 0,43 m. Wert = Höhe in Metern, -30 = dort ist nichts (offene Schlucht, Land außerhalb der Karte: im Spiel als Meeresboden behandeln).
- Boden 0, Ecken 2,5, Kasernen rund 8 bis 10 m, Randfelsen bis 9 m. Brücken und Mitte sind von oben gesehen, die Schlucht darunter ist nicht enthalten.
- Stand: Arena aus quellstand-9-zwischen, Menschen und Orcs, Brücke in Ruhestellung mit den Armen in die Ecken. In einer Schlacht kann sie auch zu den Seiten zeigen.
- `boden.js`: so entsteht das Bild im Spiel (`createBoden(renderer).neu(scene)`), einmal zu Beginn jeder Flut, damit gefallene Kasernen und die Brückenstellung stimmen. Vorher `buildings.alleBauen(sim, t)`, sonst fehlen Kasernen außerhalb des Bildes.
