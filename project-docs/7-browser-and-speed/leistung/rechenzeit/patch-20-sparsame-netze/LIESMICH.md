# Patch 20: Netze sparsamer ablegen (gleiche Punkte, gleiche Dreiecke, kleinere Zahlen)
`sparnetz.patch`, `patch -p1` im Quellordner. Grundlage: 084-c + Patch 18 + Patch 19. Neu: `game/js/render/sparnetz.js`.
Vergleich: `?vollenetze` (alles wie früher).

- Figuren: Ort 16 Bit in Bruchteilen von 8 m, Normale 8 Bit, Gelenkgewichte 2 x 16 Bit (das dritte ist der Rest auf 1).
- Schattennetze der Bauten: Ort 16 Bit um die Mitte, Dreiecke 16 Bit, wo es reicht. Kasernenteile, deren Datei schon kleine Zahlen enthält, werden so übernommen.
- Das Flutgitter (rund 16 MB) liegt nur noch im Speicher, solange eine Flut läuft.

**Fürs Zusammenführen:** Code, der nach dem Laden Figurennetze liest, bekommt Orte in Bruchteilen von 8 m (`mal MASS`) und liest Gewichte mit `gewicht(a, i, c)`, beides aus sparnetz.js. Ein eigener Shader für Figuren muss `position * 8.0` rechnen (siehe materials.js). Der Kontaktschatten liest vorher, passt also ohne Änderung: beide zusammen geprüft, Fußstellen gleich.

## Gezählt und geprüft (Cloud)
| | vorher | nachher |
| --- | --- | --- |
| Netze beim Start | 101 MB | 77 MB |
| nach 105 s Schlacht | 127 MB | 97 MB |

148 Shader vorher und nachher, auch nach dem Kampf. Alle 79 Figurendateien: Ort höchstens 0,12 mm daneben, Gewichte genau. In einer angehaltenen Schlacht unterscheiden sich 0,3 % der Bildpunkte, einzelne Punkte in Haaren. Alle 2.864 Bau- und Arenanetze (Kasernen stehend und gefallen, Menschen, Orks, Elfen, Untote) haben dieselbe Lage und Größe wie ohne Patch. Flut an sieben Zeitpunkten gleich.
Nicht geprüft: Windows, Bildzeit, die drei neuen Völker im laufenden Spiel (ihre Dateien nur rechnerisch), Heimatkarten.
Bitte messen: Start ohne Shader-Meldung, Speicher und Bildzeit mit und ohne `?vollenetze`.
