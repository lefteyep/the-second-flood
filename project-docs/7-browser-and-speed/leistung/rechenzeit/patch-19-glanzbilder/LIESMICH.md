# Patch 19: Glanzbilder der Figuren in halber Kantenlänge (früher „wahl-glanzbilder“)
Eine Stelle in `game/js/render/crowd.js`, passt auf 084-c: `patch -p1 < glanzbilder.patch`. Mit `?volleglanzbilder` in der Adresse bleiben die Bilder voll, zum Vergleichen. Farbe, Normalen und Netze bleiben immer voll, nur Rauheit und Metall werden halbiert.
- Gezählt auf 084-c bei 4K, vier alte Völker, gepackte Bilder: 1.109 gegen 1.061 MB beim Start, also 48 MB. Dazu etwa 4 MB je Figur, die später kommt (Zahl von Patch 10), am Ende einer Partie geschätzt 70 bis 90 MB.
- Früher standen hier 130 MB: Das war Stand 22, damals lagen mehr Figuren von Anfang an auf der Karte.
- Derselbe eingefrorene Nahkampf auf 4K, Schärfe 0,84: 0,03 % der Bildpunkte weichen um mehr als 16 von 255 ab, keiner um mehr als 53. Der Bildvergleich zeigt die Stelle mit der größten Abweichung.
Nicht geprüft: Kamera ganz nah, Heldenauftritt, die drei neuen Völker, der PC.
