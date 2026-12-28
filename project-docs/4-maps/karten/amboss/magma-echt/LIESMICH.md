# Amboss: echtes, zähes Magma (24.12.2026)

Paulo zur alten Fassung: Farbe, Bewegung und fehlende Dicke und Hitze stören, "make it look real and high quality".

## Einbau (auf quellstand-29 + nachtrag-1 + nachtrag-2 + lichtkraft/lichtkraft.patch)
1. Im Ordner über `game/`: `patch -p1 < magma-echt.patch` (drei Dateien: render/arena/amboss.js, render/arena/index.js, render/umwelt/index.js).
2. `dateien/magma.json` und `dateien/kruste.bin` nach `game/assets/amboss/` (magma.json ersetzt die alte, kruste.bin ist neu; eine Datei mehr, 4,3 MB zusammen).
Der Packschritt muss `kruste.bin` mitnehmen. Ohne den Lichtkraft-Patch fehlt in umwelt/index.js die Stelle, dann diese Datei auslassen: Das Magma bleibt gleich, nur sein Licht auf Figuren und Boden ist schwächer.

## Was neu ist
- Nur Bild. Regel, Radius, Warnzeit und Schwenk sind unverändert, js/sim ist nicht angefasst.
- `skripte/strom.py`: der zähe Strom wie bisher, feiner (176 statt 128), dicker (höhere Fließgrenze, mehr Menge), 44 Zeitpunkte. Im Spiel läuft er 1,6-mal langsamer ab (k0 = 1.6 in magma.json).
- `skripte/platten.py`: Kruste auf dem Strom. Haut erstarrt (am Rand zuerst) zu starren Schollen, die mittreiben, aufreißen, sich überschieben und wieder zusammenwachsen; in den Rissen liegt frische Glut, die abkühlt. Rund 1 Minute.
- `skripte/packen.py`: je Zeitpunkt ein graues Bild 768 x 768 (Glut) + 768 x 768 (Relief), alles in kruste.bin.
- Spiel: Glut und Relief werden abgelesen und zwischen zwei Zeitpunkten mit dem Strom verschoben. Farbe nach Hitze, gelb nur in ganz frischen Rissen. Sauberer Rand, am Ende bröckelt die Schlacke vom Rand her weg (46 bis 72 s).
- Licht: Schein auf dem Boden aus der sichtbaren Glut; sechs Einträge in der Feuerliste der Arena geben der Lichtkarte warmes Licht für Figuren (Stärke `f.k`, ohne Lichthof).

## Aufwand
- Höchstens 14 Bildlesungen je Bildpunkt des Magmas, die alte Fassung hatte mehr als 20. 208 statt 144 Teilungen im Netz, nur wo Magma hinkommt.
- Grafikspeicher (gerechnet): 31 MB für die Kruste, nur auf dieser Karte, Grafik Niedrig 8 MB (erste Fassung: 69 und 17). Gespart durch gepackte Blöcke (RGTC, beim Laden in dichtPacken erzeugt, rund 30 ms je Bild, 39 Bilder, in der Cloud) und 39 statt 44 Zeitpunkte, weil sich danach nichts Sichtbares mehr ändert. Kann eine Grafikkarte kein RGTC, bleibt es ungepackt (62 MB). Mittlerer Packfehler 0,6 von 255, im Spielbild kein Unterschied zu sehen.
- **Zeit auf der RX 5700 XT nicht gemessen.** Zum Messen `karten/amboss/malfassung/messen/amboss-messen.js`, Sparstufe 6 schaltet das Magma ganz ab. Auch auf Windows noch nicht gestartet.

## Geprüft (Cloud, ohne Grafikkarte)
Laufende Partie mit Kampf, 0,5 bis 72 s nach dem Schlag, Grafik Hoch und Niedrig, mit Lichtkraft und mit `?ohnelichtkraft`: keine Shaderfehler, Bilder in Ordnung. Der Patch geht auf den oben genannten Stand ohne Versatz auf. Tests in tests/sim nicht neu gelaufen, weil js/sim unverändert ist. Vorher/Nachher: bilder/magma-before-after.jpg, Film: film/magma-new.mp4.
Falle beim Prüfen: Wird nur sim.hammer.fiel verstellt, braucht das Bild rund eine Sekunde weitere Schritte, sonst glüht das Sterneisen in der Mitte noch und ragt rot durch die Kruste.
Zwischen zwei Zeitpunkten wird die Helligkeit gemischt (vierte Potenz des Bildwerts), nicht die Hitze: Sonst sackt die Glut dazwischen um rund 18 % ab und pulsiert etwa dreimal je Sekunde. Nachmessen: skripte/puls.py. Niedrig wurde nach der letzten Änderung noch einmal geprüft, `?ohnelichtkraft` nur kurz davor.
